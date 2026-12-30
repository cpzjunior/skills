# Lessons learned

Problems that cost a fix in real use of this skill. Read them after the whole `SKILL.md` and
before you start, so you know them in advance.

## Lessons

- Inputs relayed by another agent need their own source tag, because `user` overstates them
  and `agent_inference` claims them as the agent's own.
- When you delegate, state the original requester's language in the request, because the
  receiver cannot otherwise follow the relayed-language rule.

## Adding a lesson

At the end of a task, propose new lessons: problems that cost a fix and could happen again,
one line each with the reason. Skip what the skill already says. Add them to this file only
after the user approves.

When a problem comes back after a lesson already covers it, propose a check in a script or a
test instead of rewording the lesson, because a second miss shows the text is not enough; say
so when no check can catch it. For each approved lesson, check whether it also applies to the
other skills of this domain (the table in `../../SKILL.md`) and propose it there too, or say in
one line why it does not.
