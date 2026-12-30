# Lessons learned

Problems that cost a fix in real use of this skill. Read them after the whole `SKILL.md` and
before you start, so you know them in advance.

## Lessons

- Keep the reference example and the test prompt different, because the test agent copied the example and the translation step went untested.
- Draw each part by hand as a grid and let the script only place it, because one run computed the shading with a formula, got banded volume and needed 5 rounds.

## Adding a lesson

At the end of a task, propose new lessons: problems that cost a fix and could happen again,
one line each with the reason. Skip what the skill already says. Add them to this file only
after the user approves.

When a problem comes back after a lesson already covers it, propose a check in a script or a
test instead of rewording the lesson, because a second miss shows the text is not enough; say
so when no check can catch it. For each approved lesson, check whether it also applies to the
other skills of this domain (the table in `../../SKILL.md`) and propose it there too, or say in
one line why it does not.
