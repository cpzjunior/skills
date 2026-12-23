"""Compares the same messages as prose, verbose JSON, AAP version 1 (JSON with numeric codes)
and AAP/2 (one line of dictionary words).

Usage:
  python bench/bench.py                 size table (tokens) for all messages
  python bench/bench.py --export FILE   every message in every form, as JSON
  python bench/bench.py --glossary      the phase 1 controlled vocabulary's word list

Messages: six hand-written cases (CASES) and the 17 messages two agents actually exchanged
in a test run (real_run.json, with the prose each would have been in plain English). For
the real run there are two AAP/2 columns: the same 17 messages converted one to one, and the
conversation rewritten with the words version 2 added (APPLY, ASK, ANSWER), which needs 16.

Counts real tokens with tiktoken (pip install tiktoken) when it is installed and can load its
encoding; otherwise it estimates tokens as characters / 4 and says so. Different models use
different tokenizers, so treat the numbers as a comparison, not as a price.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from aap import Dictionary, decode_message, encode_message  # noqa: E402

HERE = Path(__file__).resolve().parent

CASES = [
    (
        "Please review auth.py with a focus on security. If you find anything high severity or "
        "worse, block the deployment of auth.py until someone approves it.",
        {"id": "m1", "intent": "REQUEST", "action": "REVIEW",
         "params": {"target": "auth.py", "focus": ["SECURITY"]},
         "conditions": [{"when": ["SEVERITY", ">=", 3], "do": "STOP_DEPLOY"}]},
    ),
    (
        "OK, I accept your request m1 and will start reviewing auth.py now.",
        {"id": "m2", "reply_to": "m1", "intent": "ACCEPT", "action": "REVIEW"},
    ),
    (
        "I finished the review of auth.py. I found 2 issues and the worst one is high severity. "
        "See lines 42 and 88. I am about 90% confident in this result.",
        {"id": "m3", "reply_to": "m1", "intent": "DONE", "action": "REVIEW",
         "params": {"target": "auth.py", "results": {"SEVERITY": 3, "FINDINGS_COUNT": 2, "CONFIDENCE": 90},
                    "evidence": ["auth.py:42", "auth.py:88"]}},
    ),
    (
        "Sorry, I can't do that: deploying is outside my role as a reviewer.",
        {"id": "m4", "reply_to": "m9", "intent": "REFUSE", "reason": "OUT_OF_SCOPE"},
    ),
    (
        "Run the tests for the payments service and, if any of them fail, roll the service back "
        "to the previous version.",
        {"id": "m5", "intent": "REQUEST", "action": "TEST", "params": {"target": "payments-service"},
         "conditions": [{"when": ["FAILED_COUNT", ">", 0], "do": "ROLLBACK"}]},
    ),
    (
        "What is your current status?",
        {"id": "m6", "intent": "QUERY", "action": "REPORT_STATUS"},
    ),
]


def real_run():
    """The 17 messages of the test run: (id, prose, verbose without version)."""
    rows = json.loads((HERE / "real_run.json").read_text(encoding="utf-8"))
    out = []
    for row in rows:
        verbose = decode_message(row["wire"])["verbose"]
        verbose.pop("version", None)
        out.append((row["id"], row["prose"], verbose, row.get("aap2")))
    return out


def _value(text):
    return json.dumps(text, ensure_ascii=False) if any(c.isspace() for c in text) or '"' in text else text


def controlled(verbose):
    """Renders a verbose message in the controlled vocabulary (one line, English names)."""
    parts = [verbose.get("id", "-")]
    if "from" in verbose or "to" in verbose:
        parts[0] += f" {verbose.get('from', '?')}->{verbose.get('to', '?')}"
    parts.append(verbose["intent"])
    if "action" in verbose:
        parts.append(verbose["action"])
    p = verbose.get("params", {})
    if "target" in p:
        parts.append("target=" + _value(p["target"]))
    if "focus" in p:
        parts.append("focus=" + ",".join(p["focus"]))
    for name, value in p.get("results", {}).items():
        parts.append(f"{name}={value}")
    for item in p.get("evidence", []):
        parts.append("evidence=" + _value(item))
    for cond in verbose.get("conditions", []):
        field, op, value = cond["when"]
        parts.append(f"if {field}{op}{value} then {cond['do']}")
    if "reply_to" in verbose:
        parts.append("reply_to=" + verbose["reply_to"])
    if "reason" in verbose:
        parts.append("reason=" + verbose["reason"])
    if "note" in verbose:
        parts.append("note=" + json.dumps(verbose["note"], ensure_ascii=False))
    return " ".join(parts)


def glossary(d):
    lines = [
        "Controlled vocabulary: one message per line.",
        "Syntax: <id> <from>-><to> <INTENT> [<ACTION>] [target=...] [focus=A,B] [<FIELD>=<number> ...]",
        "        [evidence=... ...] [if <FIELD><op><number> then <ACTION> ...] [reply_to=<id>] [reason=<REASON>]",
        '        [note="free text outside the vocabulary"]',
        "A condition means: after doing the action, if the result field compares true, also do the",
        "second action on the same target. Values with spaces are in double quotes.",
        "",
    ]
    for code, entry in sorted(d.by_code.items()):
        lines.append(f"{entry['name']} ({entry['category']}): {entry['definition']}")
    return "\n".join(lines)


def all_messages(d):
    """Every message as a dict: group, id, prose, verbose, controlled, aap1, aap2, and for
    the real run aap2_rewritten (None for a message the rewrite does not need)."""
    out = []
    synthetic = [("synthetic", v["id"], p, v, None) for p, v in CASES]
    real = [("real", mid, p, v, rewritten) for mid, p, v, rewritten in real_run()]
    for group, mid, prose, verbose, rewritten in synthetic + real:
        verbose = dict({"version": 1}, **verbose)
        out.append({"group": group, "id": mid, "prose": prose, "verbose": verbose,
                    "controlled": controlled(verbose), "aap1": encode_message(verbose, d, 1),
                    "aap2": encode_message(verbose, d, 2),
                    "aap2_rewritten": rewritten if group == "real" else None})
    return out


def counter():
    try:
        import tiktoken
        enc = tiktoken.get_encoding("o200k_base")
        return (lambda s: len(enc.encode(s))), "tiktoken o200k_base"
    except Exception:
        return (lambda s: max(1, round(len(s) / 4))), "ESTIMATE (characters / 4): install tiktoken for real counts"


def main(argv):
    d = Dictionary.load()
    if "--glossary" in argv:
        print(glossary(d))
        return
    messages = all_messages(d)
    if "--export" in argv:
        path = Path(argv[argv.index("--export") + 1])
        path.write_text(json.dumps(messages, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"wrote {len(messages)} messages to {path}")
        return

    count, method = counter()
    print(f"Tokens: {method}\n")
    print(f"{'msg':<10}{'prose':>7}{'verbose':>9}{'AAP/1':>7}{'AAP/2':>7}{'AAP/2 rewritten':>17}")
    totals = {}
    for m in messages:
        verbose_text = json.dumps(m["verbose"], ensure_ascii=False, separators=(",", ":"))
        rewritten = m["aap2_rewritten"]
        sizes = [count(m["prose"]), count(verbose_text), count(m["aap1"]), count(m["aap2"]),
                 count(rewritten) if rewritten else 0]
        for key in (m["group"], "all"):
            totals[key] = [a + b for a, b in zip(totals.get(key, [0] * 5), sizes)]
        shown = str(sizes[4]) if rewritten else ("-" if m["group"] == "real" else "")
        print(f"{m['id']:<10}{sizes[0]:>7}{sizes[1]:>9}{sizes[2]:>7}{sizes[3]:>7}{shown:>17}")
    print()
    for key in ("synthetic", "real", "all"):
        p, v, a1, a2, rw = totals[key]
        extra = f"{rw:>17}" if key == "real" else ""
        print(f"{key:<10}{p:>7}{v:>9}{a1:>7}{a2:>7}{extra}")
    print("\nShare of prose:")
    for key in ("synthetic", "real"):
        p, v, a1, a2, rw = totals[key]
        line = f"  {key:<10} AAP/1 {a1 / p:.0%}   AAP/2 {a2 / p:.0%}"
        if key == "real":
            line += f"   AAP/2 rewritten {rw / p:.0%}"
        print(line)


if __name__ == "__main__":
    main(sys.argv[1:])
