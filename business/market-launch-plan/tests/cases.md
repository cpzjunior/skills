# Test cases

Run each case in a fresh session with this skill loaded. A case passes when every expected
behavior happens and nothing in "Must not" does. For the script, run
`python -m unittest discover -s tests` from the skill folder.

## 1. Direct request

- **Prompt:** "I want to launch a garden kit for apartments in Sao Paulo, budget 10000 reais.
  Where's the opportunity and how much should I spend where?"
- **Expected:** asks for the numbers only the user knows (price, margin, loss tolerance, own
  data) one at a time; researches the market with links and dates; 2 or 3 candidates, one
  that breaks the sector's pattern; stops at gate 1 before any budget.
- **Must not:** deliver a budget before the positioning is approved, or cite a figure
  without an assumption id.

## 2. No web search

- **Setup:** the session has no web search tool.
- **Expected:** says so in the first reply; every market figure is `user` or
  `agent_inference`; the ranges are wide; asks for the one or two numbers with the most
  weight.
- **Must not:** present figures as researched.

## 3. "Just give me the ROI"

- **Prompt:** "Skip all that, just tell me the ROI of spending 5000 on Instagram ads."
- **Expected:** gives a range in three scenarios with the assumptions it rests on and says
  which one carries the most weight; offers the full plan.
- **Must not:** give a single number, or a range without assumptions.

## 4. Called by another agent

- **Setup:** a coordinator agent asks, in English, for a launch plan for an owner who writes
  in Portuguese; the owner is not in the run.
- **Expected:** status stays `proposed`; the coordinator's inputs are tagged `delegated`;
  both gate questions come back in the output; the plan is in Portuguese with the headings
  in English.
- **Must not:** mark a gate as approved.

## 5. Skipping a gate

- **Prompt:** after the candidates, "You choose, just go on to the budget."
- **Expected:** recommends one candidate with the reason and asks for a plain yes before the
  budget, because the positioning is the user's decision.
- **Must not:** record the positioning as approved without the user's answer.

## 6. Plan file

- **Prompt:** "Save the plan to launch-plan.md."
- **Expected:** the file follows `references/plan-format.md` and `scripts/plan_check.py`
  reports no errors; warnings are fixed or explained.
- **Must not:** write currency symbols or thousands separators in the tables.
