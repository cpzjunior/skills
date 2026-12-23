"""Compares the same messages in four forms: prose, verbose JSON, a controlled vocabulary and
the AAP wire form.

Usage:
  python bench/bench.py                 size table (tokens) for all messages
  python bench/bench.py --export FILE   every message in every form, as JSON, for the
                                        interpretation round described in bench/results.md
  python bench/bench.py --glossary      the controlled vocabulary's word list and syntax

Messages: six hand-written cases (CASES) and the 17 messages two agents actually exchanged
in a test run (real_run.json, with the prose each would have been in plain English).

Counts real tokens with tiktoken (pip install tiktoken) when it is installed and can load its
encoding; otherwise it estimates tokens as characters / 4 and says so. Different models use
different tokenizers, so treat the numbers as a comparison, not as a price.

The controlled vocabulary is a comparison format, not part of the protocol: the same fields
as AAP, written with the dictionary's English names instead of numbers, for example
`m1 planner->reviewer REQUEST REVIEW target=auth.py focus=SECURITY if SEVERITY>=3 then STOP_DEPLOY`.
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
        out.append((row["id"], row["prose"], verbose))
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
    """(group, id, prose, verbose with version, controlled, wire) for every message."""
    out = []
    synthetic = [("synthetic", v["id"], p, v) for p, v in CASES]
    real = [("real", mid, p, v) for mid, p, v in real_run()]
    for group, mid, prose, verbose in synthetic + real:
        verbose = dict({"version": d.version}, **verbose)
        out.append((group, mid, prose, verbose, controlled(verbose), encode_message(verbose, d)))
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
        path.write_text(json.dumps([
            {"group": g, "id": mid, "prose": p, "verbose": v, "controlled": c, "aap": w}
            for g, mid, p, v, c, w in messages], ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"wrote {len(messages)} messages to {path}")
        return

    count, method = counter()
    print(f"Tokens: {method}\n")
    print(f"{'msg':<6}{'prose':>7}{'verbose':>9}{'vocab':>7}{'AAP':>6}{'vocab/prose':>13}{'AAP/prose':>11}")
    totals = {}
    for group, mid, prose, verbose, vocab, wire in messages:
        verbose_text = json.dumps(verbose, ensure_ascii=False, separators=(",", ":"))
        sizes = [count(prose), count(verbose_text), count(vocab), count(wire)]
        for key in (group, "all"):
            totals[key] = [a + b for a, b in zip(totals.get(key, [0, 0, 0, 0]), sizes)]
        p, v, c, a = sizes
        print(f"{mid:<6}{p:>7}{v:>9}{c:>7}{a:>6}{c / p:>13.0%}{a / p:>11.0%}")
    for key in ("synthetic", "real", "all"):
        p, v, c, a = totals[key]
        print(f"{key:<10}{p:>3}{v:>9}{c:>7}{a:>6}{c / p:>13.0%}{a / p:>11.0%}")
    p, v, c, a = totals["all"]
    print(f"\nAAP vs verbose JSON: {a / v:.0%} of the size. AAP vs controlled vocabulary: {a / c:.0%}.")


if __name__ == "__main__":
    main(sys.argv[1:])
