# Where each agent reads personal instructions

Checked on 2026-12-23 against each vendor's documentation. Paths change between versions and
products get renamed, so confirm the row in the linked page before writing, and update this
table when it is wrong.

`~` is the user's home directory (`%USERPROFILE%` on Windows).

| Agent | Global (all projects) | Project, shared in git | Project, personal | Shadowing to check first | Source |
|---|---|---|---|---|---|
| Claude Code | `~/.claude/CLAUDE.md`, or `$CLAUDE_CONFIG_DIR/CLAUDE.md` when set | `./CLAUDE.md` or `./.claude/CLAUDE.md` | `./CLAUDE.local.md`, added to `.gitignore` | An `AGENTS.md` is ignored when a `CLAUDE.md` or `CLAUDE.local.md` exists in the directory or above it. A managed `CLAUDE.md` set by the company also loads and cannot be excluded. | [Claude Code memory](https://code.claude.com/docs/en/memory) |
| Codex | `~/.codex/AGENTS.md`, or `$CODEX_HOME/AGENTS.md` when set | `AGENTS.md` at the git root | none | A non-empty `AGENTS.override.md` in the same folder replaces `AGENTS.md`. Combined files stop at `project_doc_max_bytes` (32 KiB by default). | [Codex AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md) |
| Gemini CLI | `~/.gemini/GEMINI.md` | `GEMINI.md` at the project root | none | `context.fileName` in `settings.json` can rename the file, for example to `AGENTS.md`. | [GEMINI.md](https://geminicli.com/docs/cli/gemini-md/) |
| GitHub Copilot in VS Code | Interface only: Agent Customizations, Instructions tab, `+` next to User | `.github/copilot-instructions.md` or `AGENTS.md` | none | Targeted files in `.github/instructions/*.instructions.md` with `applyTo` add rules for matching paths. | [VS Code custom instructions](https://code.visualstudio.com/docs/agent-customization/custom-instructions) |
| Cursor | Interface only: Customize, Rules (User Rules) | `.cursor/rules/*.mdc` with frontmatter, or `AGENTS.md` | none | A plain `.md` in `.cursor/rules` is ignored. | [Cursor rules](https://cursor.com/docs/rules) |
| Devin Local (Devin Desktop) | `~/.devin/global_rules.md` | `.devin/rules/*.md` or `AGENTS.md` | `AGENTS.local.md` | A project `.devin/global_rules.md` replaces the global one. Legacy `.windsurf/` files still load. | [Devin Local customizations](https://docs.devin.ai/desktop/devin-local/customizations) |
| Claude apps (claude.ai, desktop, mobile) | Interface only: Settings, the personal preferences field (confirm its current name) | Interface only: a Project's instructions | none | Applies to new conversations only. | [Claude Help Center](https://support.claude.com) |

## Writing rules per location

- **Global file:** affects every project of that user. Prefer it for style and permission rules.
- **Shared project file:** enters git and reaches the whole team. Put only rules the team
  agrees on there, never personal style.
- **Personal project file:** confirm it is in `.gitignore` before writing, and add it if not.
- **Interface only:** no file to write. Give the exact menu path from the table, and say that
  pasting over the field erases the current text.
