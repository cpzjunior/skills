| 🇺🇸 [en](README.md) | 🇧🇷 [pt-BR](README.pt-BR.md) | 🤖 [ai](README.ai.md) |
|---|---|---|

# Skills

A collection of agent skills organized by domain. Each skill is a folder with a
`SKILL.md` file, following the open [Agent Skills](https://agentskills.io/specification)
format, so it works with Claude Code and other agents that read `SKILL.md`.

## Domains

| Domain | What it covers |
|---|---|
| [`ai-agents`](ai-agents/SKILL.md) | Everything related to building, coordinating and auditing AI agents |
| [`business`](business/SKILL.md) | Everything related to business, strategy and decision-making |
| [`game-development`](game-development/SKILL.md) | Everything related to game development |

A domain is a router: a short `SKILL.md` with a table that points to the skills in folders
inside it. The agent reads the router and opens only the skill the task needs, instead of
reading every skill in the project.

## Install

Copy the whole domain folder (it carries its sub-skills) into your agent's skills folder,
for example for Claude Code:

```bash
git clone https://github.com/cpzjunior/skills
cp -r skills/game-development ~/.claude/skills/
```

If you already have another skill named `game-development`, copy the folder under a
different name.

## Contributing and license

Contributions are welcome: see [CONTRIBUTING](CONTRIBUTING.md). The skills are under the
[CC BY 4.0 license](LICENSE).
