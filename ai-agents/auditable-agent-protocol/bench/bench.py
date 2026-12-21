"""Compares the size of the same messages as prose, verbose JSON and AAP wire.

Usage: python bench/bench.py
Counts real tokens with tiktoken (pip install tiktoken) when it is installed and can load its
encoding; otherwise it estimates tokens as characters / 4 and says so. Different models use
different tokenizers, so treat the numbers as a comparison, not as a price.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from aap import Dictionary, encode_message  # noqa: E402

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


def counter():
    try:
        import tiktoken
        enc = tiktoken.get_encoding("o200k_base")
        return (lambda s: len(enc.encode(s))), "tiktoken o200k_base"
    except Exception:
        return (lambda s: max(1, round(len(s) / 4))), "ESTIMATE (characters / 4): install tiktoken for real counts"


def main():
    d = Dictionary.load()
    count, method = counter()
    rows, totals = [], [0, 0, 0]
    for prose, verbose in CASES:
        verbose_text = json.dumps(dict({"version": d.version}, **verbose), ensure_ascii=False, separators=(",", ":"))
        wire = encode_message(verbose, d)
        sizes = [count(prose), count(verbose_text), count(wire)]
        totals = [a + b for a, b in zip(totals, sizes)]
        rows.append((verbose["id"], *sizes))

    print(f"Tokens: {method}\n")
    print(f"{'msg':<5}{'prose':>8}{'verbose':>9}{'AAP':>7}{'AAP/prose':>11}")
    for mid, p, v, a in rows:
        print(f"{mid:<5}{p:>8}{v:>9}{a:>7}{a / p:>11.0%}")
    p, v, a = totals
    print(f"{'total':<5}{p:>8}{v:>9}{a:>7}{a / p:>11.0%}")
    print("\nAAP vs verbose JSON: {:.0%} of the size.".format(a / v))


if __name__ == "__main__":
    main()
