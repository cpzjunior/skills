"""Append-only audit log: one JSON line per message, wire form and translation side by side."""

import json
from datetime import datetime, timezone


def append(path, raw, detection, verbose=None, text=None):
    entry = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": detection["status"],
        "auditable": detection["auditable"],
        "raw": raw,
        "verbose": verbose,
        "text": text,
        "reasons": detection.get("reasons", []),
        "errors": detection.get("errors", []),
        "warnings": detection.get("warnings", []),
    }
    if detection.get("version"):
        entry["version"] = detection["version"]
    if detection.get("unverified_content") is not None:
        entry["unverified_content"] = detection["unverified_content"]
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


# ---------------------------------------------------------------- conversation flow

REQUEST_INTENTS = ("REQUEST", "QUERY")
REPLY_TO_REQUEST = ("ACCEPT", "REFUSE", "DONE", "FAIL", "CANCEL")


def expected_sender(intent, target):
    """Who may send this reply, by the flow in references/spec.md, as (agent, role), or None.

    The receiver of a request (its `to`) accepts, refuses, finishes, fails, informs and asks;
    the requester (its `from`) cancels; an ASK is answered or refused by the agent it was sent
    to, the requester. An ERROR may come from anyone, and an INFORM that answers no QUERY is a
    note, so neither is checked.
    """
    t_intent = target.get("intent")
    if t_intent in REQUEST_INTENTS:
        if intent == "CANCEL":
            return target.get("from"), "requester"
        if intent in ("ACCEPT", "REFUSE", "DONE", "FAIL") or (intent == "INFORM" and t_intent == "QUERY") \
                or (intent == "ASK" and t_intent == "REQUEST"):
            return target.get("to"), "receiver"
    if t_intent == "ASK" and intent in ("ANSWER", "REFUSE"):
        return target.get("to"), "receiver"
    return None


def expected_recipient(intent, target):
    """Who this reply goes to, as (agent, role), or None: the other side of what it answers.

    A reply from the receiver of a request goes back to its requester (its `from`), a CANCEL
    goes to the receiver (its `to`), and the ANSWER or REFUSE of an ASK goes back to the agent
    that asked. The spec draws replies between the two sides and never to a third agent.
    Checked only where the sender is checked, so ERROR and notes are left out.
    """
    if expected_sender(intent, target) is None:
        return None
    if intent == "CANCEL":
        return target.get("to"), "receiver"
    return target.get("from"), "sender"


# Findings that do not make `flow` fail: the spec implies them but older logs may break them.
WARNING_KINDS = ("wrong-recipient",)


def read_log(path, decode=None):
    """Read a JSONL log into (messages, skipped).

    Each line may be an audit entry (with "verbose" or "raw"), a verbose message (with
    "intent"), a version 1 compact message, or a JSON string holding a wire message.
    `decode` turns a raw message into its verbose dict; lines it cannot read are skipped and
    reported, never guessed. Messages keep the log's order, which is the order checked.
    """
    messages, skipped = [], []
    with open(path, encoding="utf-8") as fh:
        for number, line in enumerate(fh, 1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except ValueError as exc:
                skipped.append({"line": number, "why": f"not JSON: {exc}"})
                continue
            verbose = None
            try:
                if isinstance(item, dict) and isinstance(item.get("verbose"), dict):
                    verbose = item["verbose"]
                elif isinstance(item, dict) and "raw" in item:
                    verbose = decode(item["raw"]) if decode else None
                elif isinstance(item, dict) and "intent" in item:
                    verbose = item
                elif decode is not None:
                    verbose = decode(item)
            except Exception as exc:  # a message the tools refuse is reported, not guessed
                skipped.append({"line": number, "why": f"cannot decode: {exc}"})
                continue
            if not isinstance(verbose, dict) or not verbose.get("intent"):
                skipped.append({"line": number, "why": "no decodable message"})
                continue
            messages.append({"line": number, "message": verbose})
    return messages, skipped


def check_flow(messages):
    """Check a whole conversation against the flow in references/spec.md.

    `messages` is a list of {"line": n, "message": verbose} in log order. Returns findings,
    each {"line", "id", "kind", "message"}. The kinds:

    - repeated-id: two different messages share an id, so a reply to it is ambiguous.
    - wrong-sender: a reply comes from the wrong side of the request, such as a CANCEL from
      its receiver or an ACCEPT from its requester (checked only when both carry `from`/`to`).
    - wrong-recipient (a warning): a reply goes to an agent other than the other side, such as
      a DONE sent to a third agent instead of the requester (checked only when both carry
      `from`/`to`, and not reported again for a message already reported as wrong-sender).
    - logged-twice: the same message appears twice; only the first counts.
    - unknown-reference: `re` names an id that is not in the log.
    - wrong-target: a reply that needs a request (or an ANSWER that needs an ASK) names
      another kind of message.
    - done-without-accept: DONE or FAIL for a request that was never accepted.
    - after-close: a message for a request or ASK that was already closed (DONE, FAIL,
      REFUSE, ERROR, CANCEL, or a second ACCEPT).
    - no-reply: at the end of the log a REQ, QUERY or ASK has no reply.
    - not-finished: at the end of the log an accepted request has no DONE, FAIL or CANCEL.
    """
    findings = []
    by_id, first_line = {}, {}
    state = {}      # id -> "open" | "accepted" | "closed", for REQ, QUERY and ASK
    closed_by = {}  # id -> line of the message that closed it
    ask_of = {}     # ASK id -> request id

    def report(entry, kind, text):
        findings.append({"line": entry["line"], "id": entry["message"].get("id"), "kind": kind,
                         "level": "warning" if kind in WARNING_KINDS else "error", "message": text})

    def close(target_id, entry):
        state[target_id] = "closed"
        closed_by[target_id] = entry["line"]

    later = {}  # id -> first line where it appears, to tell "later in the log" from "missing"
    for entry in messages:
        later.setdefault(entry["message"].get("id"), entry["line"])

    for entry in messages:
        msg = entry["message"]
        mid, intent, ref = msg.get("id"), msg.get("intent"), msg.get("reply_to")
        if mid is not None:
            if mid in by_id:
                if by_id[mid] == msg:
                    report(entry, "logged-twice", f"message '{mid}' is the same as on line {first_line[mid]}; counted once")
                    continue
                report(entry, "repeated-id", f"id '{mid}' was already used on line {first_line[mid]} by another message")
            else:
                by_id[mid], first_line[mid] = msg, entry["line"]
                if intent in REQUEST_INTENTS or intent == "ASK":
                    state[mid] = "open"
        if ref is None:
            continue
        target = by_id.get(ref)
        if target is None:
            if ref in later:
                report(entry, "unknown-reference", f"{intent} '{mid}' answers '{ref}', which appears only later, "
                                                   f"on line {later[ref]}: the log is out of order")
            else:
                report(entry, "unknown-reference", f"{intent} '{mid}' answers '{ref}', which is not in the log")
            continue
        t_intent = target.get("intent")
        rule = expected_sender(intent, target)
        wrong_side = False
        if rule is not None:
            allowed, role = rule
            sender = msg.get("from")
            if allowed is not None and sender is not None and sender != allowed:
                # reported once; the message still counts for the flow, so one mistake is one finding
                report(entry, "wrong-sender", f"{intent} '{mid}' comes from '{sender}', but only the {role} "
                                              f"of {t_intent} '{ref}', '{allowed}', sends it")
                wrong_side = True
        rule = expected_recipient(intent, target)
        if rule is not None and not wrong_side:
            expected, role = rule
            recipient = msg.get("to")
            if expected is not None and recipient is not None and recipient != expected:
                report(entry, "wrong-recipient", f"{intent} '{mid}' goes to '{recipient}', but it answers "
                                                 f"{t_intent} '{ref}', whose {role} is '{expected}'")

        if intent == "ANSWER":
            if t_intent != "ASK":
                report(entry, "wrong-target", f"ANSWER '{mid}' answers '{ref}', a {t_intent}; an ANSWER answers an ASK")
            elif state.get(ref) == "closed":
                report(entry, "after-close", f"ANSWER '{mid}' answers ASK '{ref}', already answered on line {closed_by[ref]}")
            elif state.get(ask_of.get(ref)) == "closed":
                report(entry, "after-close", f"ANSWER '{mid}' answers ASK '{ref}' of request '{ask_of[ref]}', closed on line {closed_by[ask_of[ref]]}")
                close(ref, entry)
            else:
                close(ref, entry)
            continue

        if intent == "ASK":
            flagged = True
            if t_intent != "REQUEST":
                report(entry, "wrong-target", f"ASK '{mid}' names '{ref}', a {t_intent}; an ASK names the request it needs to continue")
            elif state.get(ref) == "closed":
                report(entry, "after-close", f"ASK '{mid}' is about request '{ref}', closed on line {closed_by[ref]}")
            else:
                flagged = False
            if flagged and state.get(mid) == "open":
                del state[mid]  # already reported; do not report it again as unanswered
            if mid is not None:
                ask_of[mid] = ref
            continue

        if intent in ("REFUSE", "ERROR") and t_intent == "ASK":
            if state.get(ref) == "closed":
                report(entry, "after-close", f"{intent} '{mid}' answers ASK '{ref}', already answered on line {closed_by[ref]}")
            else:
                close(ref, entry)
            continue

        if intent == "INFORM":
            if state.get(ref) == "closed":
                report(entry, "after-close", f"INFORM '{mid}' is for {t_intent} '{ref}', closed on line {closed_by[ref]}")
            elif t_intent == "QUERY":
                close(ref, entry)
            continue

        if intent == "ERROR" and t_intent not in REQUEST_INTENTS:
            continue  # an ERROR may name any message that broke the protocol

        if intent in REPLY_TO_REQUEST or intent == "ERROR":
            if t_intent not in REQUEST_INTENTS:
                report(entry, "wrong-target", f"{intent} '{mid}' answers '{ref}', a {t_intent}; it must answer a REQ or QUERY")
                continue
            current = state.get(ref)
            if current == "closed":
                report(entry, "after-close", f"{intent} '{mid}' is for {t_intent} '{ref}', closed on line {closed_by[ref]}")
                continue
            if t_intent == "QUERY" and intent in ("ACCEPT", "DONE", "FAIL"):
                report(entry, "wrong-target", f"{intent} '{mid}' answers QUERY '{ref}'; a QUERY is answered with INFORM, REFUSE or ERROR")
                continue
            if intent == "ACCEPT":
                if current == "accepted":
                    report(entry, "after-close", f"ACCEPT '{mid}' accepts request '{ref}' a second time")
                state[ref] = "accepted"
            elif intent in ("DONE", "FAIL"):
                if current != "accepted":
                    report(entry, "done-without-accept", f"{intent} '{mid}' finishes request '{ref}', which was never accepted")
                close(ref, entry)
            else:  # REFUSE, ERROR, CANCEL
                close(ref, entry)

    for mid, current in state.items():
        if current == "closed":
            continue
        msg = by_id[mid]
        entry = {"line": first_line[mid], "message": msg}
        intent = msg.get("intent")
        if current == "accepted":
            report(entry, "not-finished", f"request '{mid}' was accepted but has no DONE, FAIL or CANCEL")
        elif intent == "ASK":
            report(entry, "no-reply", f"ASK '{mid}' has no ANSWER, REFUSE or ERROR")
        elif intent == "QUERY":
            report(entry, "no-reply", f"QUERY '{mid}' has no INFORM, REFUSE or ERROR")
        else:
            report(entry, "no-reply", f"request '{mid}' has no ACCEPT, REFUSE or ERROR")
    findings.sort(key=lambda f: f["line"])
    return findings
