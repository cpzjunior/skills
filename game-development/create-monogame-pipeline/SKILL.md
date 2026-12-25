---
name: create-monogame-pipeline
description: Take a game from idea to a refined MonoGame (C#/.NET) 2D game with the user in the loop - concept, build, approval of the built game, playtest and fixes, art refinement - running one skill per phase, recording the state in pipeline.md and stopping at every gate until the user approves, adjusts or goes back a phase. Use when the user wants to make a whole game step by step with approvals, resume such a pipeline, or asks for the "esteira" or human in the loop for a game.
---

# MonoGame game pipeline

Each phase is a separate skill that does one job well; this skill only sequences them and
holds the gates. A gate is where the user decides, because every later phase builds on what
the gate accepted: fixing a concept after the art is done redoes three phases.

Talk in the user's language.

## Phases and gates

| # | Phase | Skill | Gate (the user decides) |
|---|---|---|---|
| 1 | Concept | `create-game-concept` | G1: the concept documents are the game to build |
| 2 | Build plan | `create-didactic-monogame` (workflow steps 1-2) | G2: the build plan (loop, mechanics, modes, stages, reuse) |
| 3 | Build | `create-didactic-monogame` (steps 3-4) | G3: the built game matches the concept, from captures and their own run |
| 4 | Playtest | `playtest-monogame` | G4: the correction plan; G5: the result after the fixes |
| 5 | Art | `refine-art-monogame` | G6: the art plan; G7: the result, before and after |
| 6 | Wrap-up | this skill | none: summary and lessons learned |

The gates inside a phase skill (build plan, correction plan, art plan) are these gates; do
not ask twice.

## Workflow

1. **Start or resume.** Look for `pipeline.md` in the folder the user names, or in the
   current repository. If it exists, read it, say in one line where the pipeline stands and
   continue from its current phase. If not, ask where the game folder goes (default: a new
   folder named after the concept's slug). The slug exists only once the title is chosen in
   phase 1: then create the folder and `pipeline.md` from
   [references/pipeline-file.md](references/pipeline-file.md), and record in it the
   decisions taken so far.
2. **Run the current phase** by reading its skill and following its workflow, with the
   inputs the table below names. Do not run two phases in one step.
3. **Stop at the gate** with the gate message (next section) and wait.
4. **Record the decision** in `pipeline.md` before doing anything else: date, gate, the
   user's own words and what changes. Then act on it:
   - **approve**: mark the phase done and start the next one;
   - **adjust**: stay in the phase, apply the user's notes, and show the gate again;
   - **back**: reopen the previous phase (or the one the user names), and mark every phase
     after it as stale, because they were built on what is now changing.
5. **After the last gate**, write the wrap-up: what each phase produced, the decisions at
   each gate, what is still open and the user's own playtest checklist; then collect the
   lessons learned that each phase skill proposed, record them in `pipeline.md` with the
   skill each one is for, and ask which to add. Editing a skill is a separate change the
   user approves; the skills may be read-only or in another repository.

Only an explicit yes advances ("aprovado", "pode seguir", "yes"). A question, a comment,
"looks good, but" or "aprovado, mas" followed by changes is an adjustment or needs an answer
first: apply the changes and show the gate again, because advancing on a maybe makes the
user redo work later. When the user does not say how much ("too fast"), make a moderate
change, say the number, and invite a correction at the gate. A plain yes to a plan with
open options takes the defaults the plan named. Silence never advances; when the user returns, resume from
`pipeline.md`.

## Inputs between phases

| Phase | Reads | Writes |
|---|---|---|
| 1 Concept | the user's idea | `concept/README.pt-BR.md`, `concept/README.md` |
| 2 Build plan | `concept/README.pt-BR.md` (variant beginner fits one build) | the plan, in `pipeline.md` under the phase |
| 3 Build | the approved plan | the game repository, built and tested, with the playtest harness and a tour scenario for the G3 captures |
| 4 Playtest | the game, the concept | `playtest/scenarios/`, the bug list and the plan in `pipeline.md`, fixes |
| 5 Art | the captures from phase 4's scenarios, the concept's tone | `art/before/`, `art/after/`, `art/compare/`, the art plan in `pipeline.md` |

Keep the concept inside the game folder: the didactic game credits it in its README and
every later phase checks against it. Offer once, in phase 1, to save it in a project-ideas
clone too, as `create-game-concept` says.

## Gate message

Short, because the user decides from it:

1. One line: the phase done and what it produced, with links to the files.
2. The decision, with what the user should look at (documents, plan, captures, the run
   command for their own playtest at G3, G5 and G7).
3. What the agent could not check (fun, feel, colors on a real screen).
4. The options, each with what it does next:
   - **aprovar**: starts phase N+1, named;
   - **ajustar**: what to tell the agent;
   - **voltar**: reopens phase N-1 and marks the later phases stale.

At G3 the user approves the game as a concept made playable, not as bug-free: say that the
playtest comes next, so they judge the idea and the feel, not every bug. For the captures,
add the Debug-only harness of `playtest-monogame` (references/harness.md) at the end of the
build and run one tour scenario through the title, a moment of play and the result screen;
an agent cannot press F2 in its own run. Phase 4 then reuses the harness.

## Going back

| From | Back to | Stale and redone |
|---|---|---|
| G2 | Concept | the build plan |
| G3 | Build plan | the build (keep what the new plan does not change) |
| G4, G5 | Build | the playtest (scenarios are kept and re-run) |
| G6, G7 | Playtest | the art (re-run the playtest after art changes anyway) |

When the user changes something that a later phase already used, say which phases it
reopens before doing it.

## Improving this skill

At the end of a pipeline, propose new entries for a `Lessons learned` section: problems that
cost a fix and could happen again, one line each with the reason. Skip what the skill already
says. Add them to this file only after the user approves.

When a problem comes back after a lesson already covers it, propose a check in a script or a
test instead of rewording the lesson, because a second miss shows the text is not enough; say
so when no check can catch it. For each approved lesson, check whether it also applies to the
other skills of this domain (the table in `../SKILL.md`) and propose it there too, or say in
one line why it does not.
