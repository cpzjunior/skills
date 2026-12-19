# AI Index

Machine-oriented index for retrieval agents.

This repository is a collection of agent skills organized by domain, in the open Agent Skills format (each skill is a folder with a `SKILL.md` containing `name` and `description` frontmatter). A domain is a router: its `SKILL.md` holds only a routing table, and its skills live in subfolders. Read the router, then only the skill that matches the task, never every skill in the project. Install by copying a whole domain folder into the agent's skills folder (for Claude Code, `~/.claude/skills/`); rename the folder if another skill with the same name already exists. License: CC BY 4.0 (Creative Commons Attribution 4.0 International).

## Skills

* `game-development` (`game-development/SKILL.md`): router for game development tasks; holds no rules of its own.
* `create-didactic-monogame` (`game-development/create-didactic-monogame/SKILL.md`): didactic, fully documented 2D games with MonoGame DesktopGL (C#/.NET 10): pure-C# Core, mandatory XML docs, warnings as errors, five UI languages, synthesized audio, docs in en/es/it/pt-BR/ai, `scripts/publish.ps1`, verification and lessons learned. Games built with it (optional references, read only the closest): https://github.com/cpzjunior/paddle-grand-master, https://github.com/cpzjunior/air-hockey-pro and https://github.com/cpzjunior/crappy-bird.

Contribution rules for agents: `CONTRIBUTING.ai.md`.
