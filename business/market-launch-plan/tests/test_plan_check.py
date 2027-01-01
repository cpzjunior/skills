"""Run from the skill folder: python -m unittest discover -s tests"""

import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import plan_check  # noqa: E402

FORMAT = (ROOT / "references" / "plan-format.md").read_text(encoding="utf-8")
EXAMPLE = re.search(r"````markdown\n(.*?)````", FORMAT, re.S).group(1)


def check(text):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "launch-plan.md"
        path.write_text(text, encoding="utf-8")
        return plan_check.check_file(path)


def edit(old, new, text=EXAMPLE):
    assert old in text, old
    return text.replace(old, new, 1)


class ExampleTests(unittest.TestCase):
    def test_format_example_passes(self):
        result = check(EXAMPLE)
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["warnings"], [])


class ErrorTests(unittest.TestCase):
    def assertError(self, text, fragment):
        errors = check(text)["errors"]
        self.assertTrue(any(fragment in e for e in errors), errors)

    def test_missing_section(self):
        self.assertError(edit("## KPIs", "## Metrics"), "missing section '## KPIs'")

    def test_cited_id_not_in_table(self):
        self.assertError(edit("| A1, A2, A4 |", "| A1, A2, A9 |"), "A9 is cited")

    def test_external_evidence_needs_link_and_date(self):
        text = edit("| https://example.com/kits | 2027-01-01 |", "| | |")
        self.assertError(text, "external_evidence needs a link")
        self.assertError(text, "needs read_on")

    def test_inference_is_not_a_fact(self):
        text = edit("| hypothesis | agent_inference |", "| fact | agent_inference |")
        self.assertError(text, "an inference cannot be a fact")

    def test_row_without_assumptions(self):
        text = edit("| -100% | -100% | -100% | A6 |", "| -100% | -100% | -100% | |")
        self.assertError(text, "no assumptions cited")

    def test_thousands_separator(self):
        self.assertError(edit("| total_budget | 10000 |", "| total_budget | 10.000 |"),
                         "thousands separator")

    def test_scenarios_out_of_order(self):
        text = edit("| 1364 | 2500 | 3333 | -9% |", "| 2600 | 2500 | 3333 | 73% |")
        self.assertError(text, "scenarios out of order")

    def test_roi_does_not_match(self):
        self.assertError(edit("| 2500 | -50% | 50% | 150% |", "| 2500 | -50% | 80% | 150% |"),
                         "roi_likely is 80%")

    def test_total_does_not_add_up(self):
        self.assertError(edit("| total | | 10000 |", "| total | | 9000 |"),
                         "the rows add up to 10000")

    def test_kpi_lower_is_better_order(self):
        self.assertError(edit("| lower | 110 | 60 | 45 |", "| lower | 45 | 60 | 110 |"),
                         "pessimistic >= likely >= optimistic")

    def test_approved_needs_both_gates(self):
        self.assertError(edit("| status | proposed |", "| status | approved |"),
                         "budget_approved holds no date")

    def test_revision_needs_changes(self):
        self.assertError(edit("| revision | 1 |", "| revision | 2 |"), "What changed and why")

    def test_cost_zero_needs_roi_na(self):
        text = edit("| 0 | 100 | 300 | 500 | n/a | n/a | n/a |", "| 0 | 100 | 300 | 500 | 0% | n/a | n/a |")
        self.assertError(text, "every ROI must be n/a")

    def test_at_risk_does_not_match(self):
        text = edit("At risk: 4000 cost", "At risk: 8000 cost")
        self.assertError(text, "'At risk': cost is 8000")

    def test_market_lower_direction(self):
        self.assertError(edit("| 110 | 60 | 45 | A3 | lower |", "| 110 | 60 | 45 | A3 | higher |"),
                         "scenarios out of order")

    def test_changes_need_dated_entries(self):
        text = edit("| revision | 1 |", "| revision | 2 |") + "\n## What changed and why\n\n### Notes\n"
        self.assertError(text, "dated entries")

    def test_measured_link_placeholder(self):
        text = edit("| A6 | Page and photos cost 1500 | fact | user | | | high |",
                    "| A6 | Page and photos cost 1500 | fact | measured | n/a | 2027-02-01 | high |")
        self.assertError(text, "names no file or page")

    def test_measured_needs_link(self):
        text = edit("| A6 | Page and photos cost 1500 | fact | user | | | high |",
                    "| A6 | Page and photos cost 1500 | fact | measured | | | high |")
        self.assertError(text, "measured needs a link")


class WarningTests(unittest.TestCase):
    def assertWarning(self, text, fragment):
        warnings = check(text)["warnings"]
        self.assertTrue(any(fragment in w for w in warnings), warnings)

    def test_uncited_assumption(self):
        text = edit("| A6 | Page", "| A8 | Unused | assumption | user | | | |\n| A6 | Page")
        self.assertWarning(text, "A8 is never cited")

    def test_loss_above_tolerance(self):
        self.assertWarning(edit("| loss_tolerance | 3000 |", "| loss_tolerance | 1000 |"),
                           "loss at risk 2136")

    def test_missing_at_risk_line(self):
        self.assertWarning(edit("At risk: 4000 cost, 2136 worst-case loss, -51% pessimistic ROI",
                                ""), "no line 'At risk")

    def test_launch_cap_differs_from_budget(self):
        text = edit("| Three partners with a code | 1000 |", "| Three partners with a code | 800 |")
        self.assertWarning(text, "budget_cap 800 differs")


class PathTests(unittest.TestCase):
    def test_relative_paths_resolve_from_their_file(self):
        """Paths such as `../../SKILL.md` must resolve from the file that holds them."""
        bad = []
        for skill in ("market-launch-plan", "market-strategy-review"):
            for md in (ROOT.parent / skill).glob("**/*.md"):
                for path in re.findall(r"[`(<]((?:\.\./)+[^`)>\s]+)", md.read_text("utf-8")):
                    if not (md.parent / path).resolve().exists():
                        bad.append(f"{md.relative_to(ROOT.parent)}: {path}")
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
