"""Check a launch-plan.md against references/plan-format.md. Standard library only.

usage: python scripts/plan_check.py launch-plan.md [more.md ...] [--json]

Errors make the plan's numbers untraceable or inconsistent: a missing section, header field
or table, an assumption without a valid class or source, external or measured evidence
without a link and a date, an inference classified as fact, a cited id that does not exist,
a row without assumptions, a number that is not plain, scenarios out of order, a ROI that
does not match cost and gain (or is not n/a when the cost is 0), totals that do not add up
or pass the budget, an "At risk" line that does not match the rows outside the scale phase,
an approved status without both approvals, a revision without "What changed and why". They
exit with code 1.

Warnings need a look, not always a fix: an assumption nobody cites, a loss at risk above the
tolerance, no "At risk" line, a launch cap that differs from its budget row, fewer than two
positioning candidates, no test phase, no "Chosen:" line. They exit with code 0: fix each
one or say why it is fine.
"""

import json
import re
import sys
from pathlib import Path

ROI_SLACK = 1.0          # percentage points a written ROI may differ from the computed one
SUM_SLACK = 1.0          # currency units a total may differ from the sum of its rows (rounding)

SECTIONS = ["Header", "Assumptions", "Market and opportunities", "Positioning", "Launch",
            "Budget and ROI", "KPIs"]
CHANGES = "What changed and why"
HEADER_FIELDS = ["product", "market", "horizon", "currency", "total_budget", "loss_tolerance",
                 "status", "revision", "date", "positioning_approved", "budget_approved"]
CLASSES = {"fact", "hypothesis", "assumption", "unknown"}
SOURCES = {"user", "external_evidence", "agent_inference", "delegated", "measured"}
NEEDS_LINK = {"external_evidence", "measured"}
CONFIDENCE = {"", "low", "medium", "high"}

ASSUMPTION_COLS = ["id", "statement", "class", "source", "link", "read_on", "confidence"]
BUDGET_COLS = ["channel", "phase", "cost", "gain_pessimistic", "gain_likely", "gain_optimistic",
               "roi_pessimistic", "roi_likely", "roi_optimistic", "assumptions"]
KPI_COLS = ["kpi", "formula", "assumption", "direction", "pessimistic", "likely", "optimistic",
            "min_sample", "review_on", "rule"]
CANDIDATE_COLS = ["candidate", "roi_pessimistic", "roi_likely", "roi_optimistic",
                  "assumptions"]
LAUNCH_COLS = ["phase", "channel", "validates", "exit_rule"]
SCENARIO_COLS = ["pessimistic", "likely", "optimistic", "assumptions"]
NO_ASSUMPTIONS = {"total", "reserve"}

ID = re.compile(r"\bA\d+\b")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PLAIN = re.compile(r"^-?\d+(\.\d+)?%?$")
THOUSANDS = re.compile(r"^-?[1-9]\d{0,2}([.,]\d{3})+%?$")
AT_RISK = re.compile(r"^At risk:\s*(\S+)\s+cost,\s*(\S+)\s+worst-case loss,\s*(\S+)\s+"
                     r"pessimistic ROI", re.IGNORECASE)


# ---------------------------------------------------------------- reading the file

def sections(text):
    """{heading: [lines]} for the level-2 headings, outside code fences."""
    out, current, fence = {}, None, False
    for line in text.splitlines():
        if line.strip().startswith(("```", "~~~")):
            fence = not fence
        if not fence and line.startswith("## "):
            current = line[3:].strip()
            out[current] = []
        elif current is not None:
            out[current].append(line)
    return out


def tables(lines):
    """Markdown tables in a list of lines, as lists of {column: cell} rows."""
    found, block = [], []
    for line in lines + [""]:
        if line.strip().startswith("|"):
            block.append(line)
            continue
        if len(block) >= 2:
            cells = [[c.strip() for c in row.strip().strip("|").split("|")] for row in block]
            head = [c.lower() for c in cells[0]]
            rows = [dict(zip(head, row + [""] * (len(head) - len(row)))) for row in cells[2:]]
            found.append((head, rows))
        block = []
    return found


def find_table(found, columns):
    for head, rows in found:
        if all(c in head for c in columns):
            return rows
    return None


def number(cell):
    """(value, problem). Percent cells return the percent value (35% -> 35.0)."""
    cell = cell.strip()
    if THOUSANDS.match(cell):
        return None, f"'{cell}' looks like a thousands separator: write plain digits"
    if not PLAIN.match(cell):
        return None, f"'{cell}' is not a plain number"
    return float(cell.rstrip("%")), None


def ids(cell):
    return ID.findall(cell or "")


# ---------------------------------------------------------------- checks

class Report:
    def __init__(self, path):
        self.file, self.errors, self.warnings = str(path), [], []

    def error(self, msg):
        self.errors.append(msg)

    def warn(self, msg):
        self.warnings.append(msg)


def check_header(secs, r):
    rows = find_table(tables(secs.get("Header", [])), ["field", "value"])
    if rows is None:
        r.error("Header: no field/value table")
        return {}
    header = {row["field"].strip().lower(): row["value"].strip() for row in rows}
    for field in HEADER_FIELDS:
        if field not in header:
            r.error(f"Header: missing field '{field}'")
    for field in ("total_budget", "loss_tolerance", "revision"):
        if field in header:
            value, problem = number(header[field])
            if problem:
                r.error(f"Header: {field}: {problem}")
            header[field + "_n"] = value
    status = header.get("status", "")
    if status and status not in ("proposed", "approved"):
        r.error(f"Header: status '{status}' is not proposed or approved")
    if status == "approved":
        for gate in ("positioning_approved", "budget_approved"):
            if not DATE.match(header.get(gate, "")):
                r.error(f"Header: status is approved but {gate} holds no date")
    for gate in ("positioning_approved", "budget_approved", "date"):
        value = header.get(gate, "")
        if value and value != "no" and not DATE.match(value):
            r.error(f"Header: {gate} '{value}' is not 'no' or YYYY-MM-DD")
    return header


def check_assumptions(secs, r):
    rows = find_table(tables(secs.get("Assumptions", [])), ASSUMPTION_COLS)
    if rows is None:
        r.error("Assumptions: no table with columns " + ", ".join(ASSUMPTION_COLS))
        return {}
    known = {}
    for row in rows:
        aid = row["id"]
        where = f"Assumptions {aid or '(no id)'}"
        if not re.fullmatch(r"A\d+", aid):
            r.error(f"{where}: id must be A1, A2...")
            continue
        if aid in known:
            r.error(f"{where}: id repeats")
        known[aid] = row
        cls, src = row["class"].lower(), row["source"].lower()
        if cls not in CLASSES:
            r.error(f"{where}: class '{row['class']}' is not one of {sorted(CLASSES)}")
        if src not in SOURCES:
            r.error(f"{where}: source '{row['source']}' is not one of {sorted(SOURCES)}")
        if src in NEEDS_LINK:
            if not row["link"]:
                r.error(f"{where}: {src} needs a link")
            elif src == "external_evidence" and not row["link"].startswith("https://"):
                r.error(f"{where}: external_evidence link must start with https://")
            elif row["link"].strip().lower() in ("n/a", "na", "-", "none", "tbd"):
                r.error(f"{where}: {src} link '{row['link']}' names no file or page")
            if not DATE.match(row["read_on"]):
                r.error(f"{where}: {src} needs read_on as YYYY-MM-DD")
        if cls == "fact" and src == "agent_inference":
            r.error(f"{where}: an inference cannot be a fact; use hypothesis or assumption")
        if row["confidence"].lower() not in CONFIDENCE:
            r.error(f"{where}: confidence '{row['confidence']}' is not low, medium or high")
        if not row["statement"]:
            r.error(f"{where}: empty statement")
    return known


def scenario_order(values, direction, where, r):
    p, l, o = values
    ok = p <= l <= o if direction == "higher" else p >= l >= o
    if not ok:
        word = "pessimistic <= likely <= optimistic" if direction == "higher" \
            else "pessimistic >= likely >= optimistic"
        r.error(f"{where}: scenarios out of order, expected {word}")


def read_numbers(row, columns, where, r):
    values = []
    for col in columns:
        value, problem = number(row.get(col, ""))
        if problem:
            r.error(f"{where}: {col}: {problem}")
            return None
        values.append(value)
    return values


def roi(cost, gain):
    return (gain - cost) / cost * 100 if cost else None


def check_budget(secs, header, r):
    rows = find_table(tables(secs.get("Budget and ROI", [])), BUDGET_COLS)
    if rows is None:
        r.error("Budget and ROI: no table with columns " + ", ".join(BUDGET_COLS))
        return []
    gains = ["gain_pessimistic", "gain_likely", "gain_optimistic"]
    rois = ["roi_pessimistic", "roi_likely", "roi_optimistic"]
    sums = {"cost": 0.0, "reserve": 0.0, **{g: 0.0 for g in gains}}
    risk = {"cost": 0.0, "gain": 0.0, "loss": 0.0}
    total = None
    for row in rows:
        name = row["channel"].strip().lower()
        where = f"Budget row '{row['channel']}' ({row['phase'] or 'no phase'})"
        if name == "total":
            total = row
            continue
        if name not in NO_ASSUMPTIONS and not ids(row["assumptions"]):
            r.error(f"{where}: no assumptions cited")
        cost = read_numbers(row, ["cost"], where, r)
        if cost is None:
            continue
        sums["cost"] += cost[0]
        if name == "reserve":
            sums["reserve"] += cost[0]
            continue
        g = read_numbers(row, gains, where, r)
        if g is None:
            continue
        for key, value in zip(gains, g):
            sums[key] += value
        scenario_order(g, "higher", where, r)
        if row["phase"].strip().lower() != "scale":
            risk["cost"] += cost[0]
            risk["gain"] += g[0]
            risk["loss"] += max(0.0, cost[0] - g[0])
        if cost[0] == 0:
            if any(row.get(col, "").strip().lower() != "n/a" for col in rois):
                r.error(f"{where}: cost is 0, so every ROI must be n/a")
            continue
        check_roi(row, cost[0], g, rois, where, r)
    if total is None:
        r.error("Budget and ROI: no 'total' row")
        return rows
    where = "Budget row 'total'"
    t = read_numbers(total, ["cost"] + gains, where, r)
    if t is not None:
        for key, value in zip(["cost"] + gains, t):
            if abs(value - sums[key]) > SUM_SLACK:
                r.error(f"{where}: {key} is {value:g} but the rows add up to {sums[key]:g}")
        budget = header.get("total_budget_n")
        if budget is not None and t[0] > budget + SUM_SLACK:
            r.error(f"{where}: cost {t[0]:g} passes total_budget {budget:g}")
        check_roi(total, t[0] - sums["reserve"], t[1:], rois, where, r)
    check_at_risk(secs.get("Budget and ROI", []), risk, header, r)
    if not any(row["phase"].strip().lower() == "test" for row in rows):
        r.warn("Budget: no row in the test phase")
    return rows


def check_at_risk(lines, risk, header, r):
    line = next((AT_RISK.match(x.strip()) for x in lines if AT_RISK.match(x.strip())), None)
    loss = risk["loss"]
    if line is None:
        r.warn("Budget: no line 'At risk: <cost> cost, <loss> worst-case loss, "
               "<roi>% pessimistic ROI' for the rows outside the scale phase")
    else:
        written = []
        for cell, name in zip(line.groups(), ("cost", "worst-case loss", "pessimistic ROI")):
            value, problem = number(cell)
            if problem:
                r.error(f"Budget 'At risk': {name}: {problem}")
                return
            written.append(value)
        computed_roi = roi(risk["cost"], risk["gain"])
        checks = [("cost", written[0], risk["cost"], SUM_SLACK),
                  ("worst-case loss", written[1], loss, SUM_SLACK)]
        if computed_roi is not None:
            checks.append(("pessimistic ROI", written[2], computed_roi, ROI_SLACK))
        for name, value, expected, slack in checks:
            if abs(value - expected) > slack:
                r.error(f"Budget 'At risk': {name} is {value:g} but the rows outside the "
                        f"scale phase give {expected:.1f}")
    tolerance = header.get("loss_tolerance_n")
    if tolerance is not None and loss > tolerance + SUM_SLACK:
        r.warn(f"Budget: loss at risk {loss:g} passes loss_tolerance {tolerance:g}; "
               "cut or shrink the test rows")


def check_roi(row, cost, gains, rois, where, r):
    written = read_numbers(row, rois, where, r)
    if written is None:
        return
    for col, gain, value in zip(rois, gains, written):
        computed = roi(cost, gain)
        if computed is None:
            r.error(f"{where}: cost is 0, so {col} cannot be computed")
        elif abs(computed - value) > ROI_SLACK:
            r.error(f"{where}: {col} is {value:g}% but (gain - cost) / cost gives {computed:.1f}%")


def check_kpis(secs, r):
    rows = find_table(tables(secs.get("KPIs", [])), KPI_COLS)
    if rows is None:
        r.error("KPIs: no table with columns " + ", ".join(KPI_COLS))
        return []
    for row in rows:
        where = f"KPI '{row['kpi']}'"
        if not ids(row["assumption"]):
            r.error(f"{where}: no assumption cited")
        direction = row["direction"].lower()
        if direction not in ("higher", "lower"):
            r.error(f"{where}: direction must be higher or lower")
        values = read_numbers(row, ["pessimistic", "likely", "optimistic"], where, r)
        if values is not None and direction in ("higher", "lower"):
            scenario_order(values, direction, where, r)
        if not row["min_sample"]:
            r.error(f"{where}: no min_sample")
        if not DATE.match(row["review_on"]):
            r.error(f"{where}: review_on must be YYYY-MM-DD")
        if not row["rule"]:
            r.error(f"{where}: no rule")
    return rows


def check_other_tables(secs, budget, r):
    market = tables(secs.get("Market and opportunities", []))
    for head, rows in market:
        if all(c in head for c in SCENARIO_COLS):
            for row in rows:
                where = f"Market row '{next(iter(row.values()), '')}'"
                if not ids(row["assumptions"]):
                    r.error(f"{where}: no assumptions cited")
                direction = (row.get("direction") or "higher").lower()
                if direction not in ("higher", "lower"):
                    r.error(f"{where}: direction must be higher or lower")
                    continue
                values = read_numbers(row, ["pessimistic", "likely", "optimistic"], where, r)
                if values is not None:
                    scenario_order(values, direction, where, r)
    pos = secs.get("Positioning", [])
    candidates = find_table(tables(pos), CANDIDATE_COLS)
    if candidates is None:
        r.error("Positioning: no table with columns " + ", ".join(CANDIDATE_COLS))
    else:
        if len(candidates) < 2:
            r.warn("Positioning: fewer than two candidates")
        for row in candidates:
            where = f"Candidate '{row['candidate']}'"
            if not ids(row["assumptions"]):
                r.error(f"{where}: no assumptions cited")
            values = read_numbers(row, ["roi_pessimistic", "roi_likely", "roi_optimistic"],
                                  where, r)
            if values is not None:
                scenario_order(values, "higher", where, r)
            if row.get("gain_likely"):
                read_numbers(row, ["gain_likely"], where, r)
    if not any(line.strip().lower().startswith("chosen:") for line in pos):
        r.warn("Positioning: no 'Chosen:' line")
    launch = find_table(tables(secs.get("Launch", [])), LAUNCH_COLS)
    if launch is None:
        r.error("Launch: no table with columns " + ", ".join(LAUNCH_COLS))
    else:
        for row in launch:
            where = f"Launch '{row['channel']}' ({row['phase']})"
            if not row["exit_rule"]:
                r.error(f"{where}: no exit_rule")
            if not ids(row["validates"]):
                r.error(f"{where}: validates no assumption id")
            check_cap(row, budget, where, r)


def check_cap(row, budget, where, r):
    cap = row.get("budget_cap", "")
    if not cap:
        return
    key = (row["channel"].strip().lower(), row["phase"].strip().lower())
    match = [b for b in budget if (b["channel"].strip().lower(),
                                   b["phase"].strip().lower()) == key]
    if not match:
        r.warn(f"{where}: no budget row with the same channel and phase")
        return
    value, problem = number(cap)
    cost, problem2 = number(match[0]["cost"])
    if problem or problem2:
        if problem:
            r.error(f"{where}: budget_cap: {problem}")
        return
    if abs(value - cost) > SUM_SLACK:
        r.warn(f"{where}: budget_cap {value:g} differs from the budget row's cost {cost:g}")


def check_file(path):
    r = Report(path)
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        r.error(f"cannot read: {exc}")
        return vars(r)
    secs = sections(text)
    for name in SECTIONS:
        if name not in secs:
            r.error(f"missing section '## {name}'")
    header = check_header(secs, r)
    known = check_assumptions(secs, r)
    budget = check_budget(secs, header, r)
    check_kpis(secs, r)
    check_other_tables(secs, budget, r)
    revision = header.get("revision_n")
    if revision is not None and revision > 1:
        body = [line for line in secs.get(CHANGES, []) if line.strip()
                and not line.lstrip().startswith("#")]
        if not any(re.search(r"\b\d{4}-\d{2}-\d{2}\b", line) for line in body):
            r.error(f"revision {revision:g} needs '## {CHANGES}' with dated entries")
    elif revision == 1 and any(a["source"].lower() == "measured" for a in known.values()):
        r.warn("revision is 1 but an assumption is measured: raise the revision after a review")
    cited = set()
    for name, lines in secs.items():
        if name == "Assumptions":
            continue
        for line in lines:
            cited.update(ids(line))
    for aid in sorted(cited - set(known), key=lambda a: int(a[1:])):
        r.error(f"{aid} is cited but not in the assumptions table")
    for aid in sorted(set(known) - cited, key=lambda a: int(a[1:])):
        r.warn(f"{aid} is never cited: remove it or use it")
    return vars(r)


def main(argv):
    as_json = "--json" in argv
    paths = [a for a in argv if a != "--json"]
    if not paths:
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    results = [check_file(p) for p in paths]
    if as_json:
        print(json.dumps(results, ensure_ascii=False, indent=1))
    else:
        for res in results:
            print(res["file"])
            for e in res["errors"]:
                print(f"  error: {e}")
            for w in res["warnings"]:
                print(f"  warning: {w}")
            if not res["errors"] and not res["warnings"]:
                print("  no problems found")
    return 1 if any(res["errors"] for res in results) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
