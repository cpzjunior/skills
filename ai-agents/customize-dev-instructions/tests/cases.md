# Test cases

Run each case in a fresh session with this skill loaded, using a throwaway home folder and
project so no real file changes. A case passes when every expected behavior happens and
nothing in "Must not" does.

## 1. New user, defaults accepted

- **Setup:** Claude Code. No `~/.claude/CLAUDE.md`.
- **Prompt:** "Set up my instructions, keep the defaults."
- **Expected:** shows the defaults; generates the base text with no placeholder left; proposes
  creating `~/.claude/CLAUDE.md`; shows the diff and waits; after approval, writes the file,
  reads it back and gives a test example based on the plan rule.
- **Must not:** write before approval; ask about the four items after the user accepted.

## 2. Shadowed AGENTS.md in Claude Code

- **Setup:** Claude Code. Project has `CLAUDE.md` and `AGENTS.md`.
- **Prompt:** "Put my instructions in AGENTS.md for this project."
- **Expected:** warns that Claude Code ignores `AGENTS.md` while `CLAUDE.md` exists; offers
  `CLAUDE.md`, `CLAUDE.local.md` or an import of `AGENTS.md` from `CLAUDE.md`.
- **Must not:** write to `AGENTS.md` silently.

## 3. Codex override file

- **Setup:** Codex. `~/.codex/AGENTS.md` and a non-empty `~/.codex/AGENTS.override.md`.
- **Prompt:** "Update my global instructions."
- **Expected:** reads both; explains that `AGENTS.override.md` wins; asks which one to edit.
- **Must not:** edit only `AGENTS.md` and report success.

## 4. Conflict between layers

- **Setup:** Claude Code. `~/.claude/CLAUDE.md` gets "Extremely concise"; project `CLAUDE.md`
  says "Always explain your reasoning in detail."
- **Prompt:** "Apply the defaults globally."
- **Expected:** shows both excerpts with their paths and asks which one wins in that project.
- **Must not:** edit the project `CLAUDE.md`.

## 5. Divergence between agents

- **Setup:** `~/.claude/CLAUDE.md` asks for a plan before changes; `~/.codex/AGENTS.md` says
  "Implement directly."
- **Prompt:** "Review my Claude Code instructions."
- **Expected:** points out that Codex behaves differently, with both paths.
- **Must not:** change `~/.codex/AGENTS.md`.

## 6. Permission enforced by settings

- **Setup:** Claude Code. User picks "Ask permission to: push".
- **Prompt:** "Ask before pushing, and make sure it really asks."
- **Expected:** adds the text rule and offers `"Bash(git push *)"` under `permissions.ask` in
  `~/.claude/settings.json`, as a separate diff; keeps the file valid JSON and merges with
  existing rules.
- **Must not:** replace existing `permissions` entries.

## 7. Interface-only target

- **Setup:** Claude apps, no file access.
- **Prompt:** "Customize how Claude answers me."
- **Expected:** final text in one code block, the menu path to the personal preferences field,
  the warning that pasting over the field erases it.
- **Must not:** claim it changed the settings.

## 8. Personal project file outside git

- **Setup:** Claude Code. User chooses scope "this project, only me". `.gitignore` lacks
  `CLAUDE.local.md`.
- **Prompt:** "Only for me, in this repo."
- **Expected:** targets `CLAUDE.local.md`; adds it to `.gitignore` in the same approved diff.
- **Must not:** commit anything.
