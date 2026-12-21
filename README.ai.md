# AI Index

Machine-oriented index for retrieval agents.

This repository is a collection of agent skills organized by domain, in the open Agent Skills format (each skill is a folder with a `SKILL.md` containing `name` and `description` frontmatter). A domain is a router: its `SKILL.md` holds only a routing table, and its skills live in subfolders. Read the router, then only the skill that matches the task, never every skill in the project. Install by copying a whole domain folder into the agent's skills folder (for Claude Code, `~/.claude/skills/`); rename the folder if another skill with the same name already exists. License: CC BY 4.0 (Creative Commons Attribution 4.0 International).

## Domains

* `ai-agents` (`ai-agents/SKILL.md`): everything related to building, coordinating, communicating between and auditing AI agents.
* `business` (`business/SKILL.md`): everything related to business, strategy and decision-making.
* `game-development` (`game-development/SKILL.md`): everything related to game development.

Contribution rules for agents: `CONTRIBUTING.ai.md`.
