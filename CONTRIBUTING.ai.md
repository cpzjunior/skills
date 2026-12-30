Contribute only changes that make the skills more accurate, clearer or more useful to coding agents.

When editing:

* Keep each skill as a folder with a `SKILL.md` whose frontmatter `name` equals the folder name (lowercase, hyphens) and whose `description` states what the skill does and when to use it.
* Treat a domain as a router: its `SKILL.md` has only frontmatter, one instruction and a table of skills, and its `description` covers the whole domain. Put rules, principles and examples in the skills inside it and register each in the table.
* Write direct instructions with their reasons; no personal paths, credentials or machine-specific details.
* Prefer lessons proven in real projects and link public examples.
* Keep each skill's lessons learned in its own `references/lessons-learned.md`, because they change often: a `## Lessons` list and the `## Adding a lesson` rules. Put the line that has the agent read it after the whole `SKILL.md` and before starting right under the `SKILL.md` title, and end the `SKILL.md` with a short `## Improving this skill` that points to it. Add only lessons from real use, one line each with the reason, approved by the maintainer.
* Keep `SKILL.md` to what every run needs, and move to `references/` what only some runs need, linked from the step that needs it, so an agent does not load everything at once.
* When a failure comes back after its lesson was written, turn the lesson into a check in a script or a test instead of rewording it, because a second miss shows the text is not enough. Say so when no check can catch it.
* Before adding an approved lesson, check whether it also applies to the other skills of the same domain, and add it there too or say in one line why it does not.
* Update the README (`README.md`, `README.pt-BR.md`, `README.ai.md`) only when adding or renaming a domain; list skills only in their domain's table.

Propose a new skill or domain directly in a pull request, describing the task it covers. Contributions are distributed under the CC BY 4.0 license. The maintainer has final editorial authority.
