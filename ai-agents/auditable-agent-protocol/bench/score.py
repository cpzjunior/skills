"""Totals of the interpretation round in bench/interpretation (see bench/results.md).

Usage: python bench/score.py
"""

import json
from collections import Counter
from pathlib import Path

DIR = Path(__file__).resolve().parent / "interpretation"
FORMATS = ("prose", "aap", "vocab")


def main():
    keys = json.loads((DIR / "keys.json").read_text(encoding="utf-8"))
    grades = json.loads((DIR / "grades.json").read_text(encoding="utf-8"))
    totals = {f: Counter() for f in FORMATS}
    for grade in grades:
        fmt = keys[grade["key"]]["format"]
        totals[fmt].update(grade["verdicts"])
        totals[fmt]["added"] += grade["added"]
    unsure = {}
    for fmt in FORMATS:
        rows = json.loads((DIR / f"reconstructions-{fmt}.json").read_text(encoding="utf-8"))
        unsure[fmt] = sum(1 for r in rows if r["unsure"].strip())
    print(f"{'format':<8}{'correct':>9}{'wrong':>7}{'missing':>9}{'added':>7}{'unsure msgs':>13}")
    for fmt in FORMATS:
        t = totals[fmt]
        print(f"{fmt:<8}{t['correct']:>9}{t['wrong']:>7}{t['missing']:>9}{t['added']:>7}{unsure[fmt]:>13}")


if __name__ == "__main__":
    main()
