# Lessons learned

Problems that cost a fix in real use of this skill. Read them after the whole `SKILL.md` and
before you start, so you know them in advance.

## Lessons

- Run the three searches for CAC and conversion benchmarks even when one source answers,
  because CAC carries the most weight in the ROI and, in a simulated run, it rested on one
  commercial blog.
- Check ad-platform and payment rules for minors whenever the audience includes people under
  18, because they can remove a channel or part of the buyers and a simulated run missed them.
- Record a date that the calendar fixes (a holiday, a sales event) as a `fact` from
  `external_evidence` with the calendar's link, because `agent_inference` cannot be a fact
  and a simulated run had to call a certain date a hypothesis.

## Adding a lesson

At the end of a task, propose new lessons: problems that cost a fix and could happen again,
one line each with the reason. Skip what the skill already says. Add them to this file only
after the user approves.

When a problem comes back after a lesson already covers it, propose a check in a script or a
test instead of rewording the lesson, because a second miss shows the text is not enough; say
so when no check can catch it. For each approved lesson, check whether it also applies to the
other skills of this domain (the table in `../../SKILL.md`) and propose it there too, or say in
one line why it does not.

A lesson can also come from `../../market-strategy-review/SKILL.md`: when reviews show the same
bias again (an assumption that always misses in the same direction), it proposes a lesson
here. Treat it like any other: add it only after the user approves.
