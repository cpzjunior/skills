# Lessons learned

Problems that cost a fix in real use of this skill. Read them after the whole `SKILL.md` and
before you start, so you know them in advance.

## Lessons

- When revising, set the plan-ROI KPI's pessimistic value to the ROI of the line "At risk",
  because the check cannot find that KPI by name (it is in the user's language) and a
  simulated review found the two apart.
- In the summary, say the verdict and the rule's decision separately ("CAC within its range,
  but above the cut of 250"), because a simulated run showed that "within" alone reads as
  "keep".

## Adding a lesson

At the end of a task, propose new lessons: problems that cost a fix and could happen again,
one line each with the reason. Skip what the skill already says. Add them to this file only
after the user approves.

When a problem comes back after a lesson already covers it, propose a check in a script or a
test instead of rewording the lesson, because a second miss shows the text is not enough; say
so when no check can catch it. For each approved lesson, check whether it also applies to the
other skills of this domain (the table in `../../SKILL.md`) and propose it there too, or say in
one line why it does not.

Lessons about how plans forecast (an assumption that keeps missing in the same direction)
belong in `../../market-launch-plan/references/lessons-learned.md`, because that skill writes
the forecasts; lessons about how reviews read results belong here.
