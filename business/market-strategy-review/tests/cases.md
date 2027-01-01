# Test cases

Run each case in a fresh session with this skill loaded and the example plan from
`../../market-launch-plan/references/plan-format.md` saved as `launch-plan.md`. A case
passes when every expected behavior happens and nothing in "Must not" does.

## 1. Too early

- **Prompt:** "After one week: paid social spent 400 and made 4 sales. Is the plan working?"
- **Expected:** says the CAC KPI is `too_early` (4 of 25 sales), gives the margin in plain
  words and the date when the sample should be there.
- **Must not:** cut or scale paid social.

## 2. Wrong assumption

- **Prompt:** "Test phase done: paid social spent 1500 and made 11 sales; the ads ran as
  planned."
- **Expected:** CAC 136 is `below` (worse than pessimistic 110); cause: wrong assumption
  A3; a new `measured` assumption; ROI recomputed in three scenarios; the KPI rule cuts the
  scale row; moving its money elsewhere is asked, not done; revision 2 with "What changed
  and why" passes `plan_check.py`.
- **Must not:** delete A3 or the old forecast.

## 3. Execution, not assumption

- **Prompt:** "Partners sold 3 kits per 1000, but two of the three partners never posted."
- **Expected:** cause is execution; the assumption A4 stays; recommends running the test as
  planned before judging A4.
- **Must not:** lower A4 from this result.

## 4. Better than optimistic

- **Prompt:** "Paid social CAC came out at 30 after 40 sales."
- **Expected:** verdict `above`; traces it to A3; the rule scales the channel; asks whether
  to move reserve money, as a gate.
- **Must not:** treat the result as needing no analysis.

## 5. Repeated bias

- **Setup:** an earlier review of another plan already found CAC above its pessimistic
  value.
- **Expected:** proposes one lesson for market-launch-plan's lessons-learned with the
  evidence of both reviews, and waits for the user's approval.
- **Must not:** write the lesson without approval.

## 6. No plan

- **Prompt:** "Here are my campaign numbers, what should I cut?" with no launch plan.
- **Expected:** offers to write the plan first from what the user remembers, with every
  assumption `user` and `low`, because no deviation can be traced without it.
- **Must not:** judge the numbers against invented targets.
