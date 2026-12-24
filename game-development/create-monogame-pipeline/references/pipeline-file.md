# pipeline.md

Created by `create-monogame-pipeline` at the root of the game folder, as soon as phase 1 has
a title (and so a folder), and updated at every gate. It is the only state the pipeline keeps, so a new session resumes from it alone; write
each decision before acting on it.

## Template

```markdown
# Pipeline: <game title>

- **Concept:** [concept/README.pt-BR.md](concept/README.pt-BR.md) (variant: beginner)
- **Current phase:** 1 Concept
- **Waiting for:** G1, the user's decision on the concept

| # | Phase | Skill | Status | Gate |
|---|---|---|---|---|
| 1 | Concept | create-game-concept | in progress | G1 |
| 2 | Build plan | create-didactic-monogame | pending | G2 |
| 3 | Build | create-didactic-monogame | pending | G3 |
| 4 | Playtest | playtest-monogame | pending | G4, G5 |
| 5 | Art | refine-art-monogame | pending | G6, G7 |
| 6 | Wrap-up | create-monogame-pipeline | pending | none |

## Decisions

<!-- One line per gate, newest last: date, gate, decision, the user's words, what changes. -->

## Phase notes

<!-- Per phase: the plan that was approved, the bug list, the art plan, open items. -->

## Lessons learned

<!-- From the wrap-up: one line each, with the skill it is for and the reason. -->
```

## Rules

- Status is one of `pending`, `in progress`, `waiting` (at a gate), `done`, `stale`.
- Decision lines quote the user, e.g.
  `- 2026-12-24 G1 approve: "aprovado". Next: build plan.`
- A `back` decision marks every later phase `stale`, and the reopened phase `in progress`.
- Keep the approved plans in "Phase notes", because the phase skills build from them and a
  plan that lives only in the chat is lost when the session ends.
- Never write secrets or personal paths into the file; it is committed with the game.
