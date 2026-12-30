# Lessons learned

Problems that cost a fix in real use of this skill. Read them after the whole `SKILL.md` and
before you start, so you know them in advance.

## Lessons

- Check every field name and claim against the schema or page before writing it, because three details in a PokéAPI run came from memory, not the spec, and the check passed them.
- Merge tags by the task a user does, not only by the script's merge hint, because the hint once sent a small group (machines) to the largest group (pokemon) instead of a group it serves.
- Read each parameter's description, not only its name, because the PokéAPI spec lists a `q` filter that its own description says does not work on the public server.

## Adding a lesson

At the end of a task, propose new lessons: problems that cost a fix and could happen again,
one line each with the reason. Skip what the skill already says. Add them to this file only
after the user approves.

When a problem comes back after a lesson already covers it, propose a check in a script or a
test instead of rewording the lesson, because a second miss shows the text is not enough; say
so when no check can catch it. For each approved lesson, check whether it also applies to the
other skills of this domain (the table in `../../SKILL.md`) and propose it there too, or say in
one line why it does not.
