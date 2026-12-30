| 🇺🇸 [en](CONTRIBUTING.md) | 🇧🇷 [pt-BR](CONTRIBUTING.pt-BR.md) | 🤖 [ai](CONTRIBUTING.ai.md) |
|---|---|---|

# Contributing

Contributions are welcome: fixes, clearer instructions, lessons learned from real projects
and new skills.

## Issues

Use issues to report a skill that misleads an agent or to discuss significant changes. Describe the task, the agent you used and what went wrong.

## Pull Requests

Keep pull requests focused and explain what changed and why. Propose a new skill or domain
directly in a pull request, describing the task it covers.

## Skill Guidelines

* Each skill is a folder with a `SKILL.md`; the `name` in the frontmatter equals the folder
  name, in lowercase with hyphens.
* The `description` says what the skill does and when to use it: agents choose skills by it.
* A domain is a router: its `SKILL.md` has only the frontmatter, one instruction and a table
  of skills. Its `description` covers the whole domain, because agents choose it by that.
* Rules, principles and examples go in the skills inside the domain; add each skill to the
  table.
* Write for agents: short, direct instructions; explain the reason behind rules; no
  personal paths or machine-specific details.
* Prefer lessons proven in real projects, and link to them when they are public. Each skill
  keeps its lessons learned in `references/lessons-learned.md`, read after the `SKILL.md` and
  before starting.
* Keep `SKILL.md` to what every use needs; move to `references/` what only some uses need.
* Update the README (in every language) only when adding or renaming a domain; skills are
  listed only in their domain's table.

## Discussions

Different perspectives are welcome. Critique ideas, not individuals.

## License

By contributing, you agree that your contributions may be distributed under the project's
[CC BY 4.0 license](LICENSE).
