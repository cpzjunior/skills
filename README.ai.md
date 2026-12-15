# AI Index

Machine-oriented index for retrieval agents.

This repository is a collection of agent skills organized by domain, in the open Agent Skills format (each skill is a folder with a `SKILL.md` containing `name` and `description` frontmatter). A domain is itself a skill: its `SKILL.md` holds the domain's shared principles and a routing table, and its sub-skills live in subfolders that are read only when a task matches. Install by copying a whole domain folder into the agent's skills folder (for Claude Code, `~/.claude/skills/`); rename the folder if another skill with the same name already exists. License: CC BY 4.0 (Creative Commons Attribution 4.0 International).

## Skills

* `game-development` (`game-development/SKILL.md`): router and principles for any game: plan before building, rules outside the engine, fixed time step and sub-steps, events instead of direct calls, commands from interchangeable controllers, data-driven stages and modifiers, seeded randomness, balance by simulation, stages that change rules, feedback, translation-safe text, debug-only tools, honest verification.
* `create-didactic-monogame` (`game-development/create-didactic-monogame/SKILL.md`): didactic, fully documented 2D games with MonoGame DesktopGL (C#/.NET 10): pure-C# Core, mandatory XML docs, warnings as errors, five UI languages, synthesized audio, docs in en/es/it/pt-BR/ai, `scripts/publish.ps1`, verification and lessons learned. Reference games: https://github.com/cpzjunior/paddle-grand-master and https://github.com/cpzjunior/air-hockey-pro.

Contribution rules for agents: `CONTRIBUTING.ai.md`.
