---
name: playtest-monogame
description: Playtest a MonoGame (C#/.NET) game the way an agent can - run it without a window on scripted inputs, save captures, measure frame times, collisions and rule violations - then report the bugs with how to reproduce them, propose a correction plan, wait for the user's approval, fix, run the playtest again and report what closed and what remains. Use when the user wants a MonoGame game tested, debugged, checked for bugs or verified after changes, and as a phase of create-monogame-pipeline.
---

# Playtest a MonoGame game

An agent cannot play, but it can drive the game's real input path frame by frame, look at
what was drawn and check what the rules allowed. That finds crashes, objects that cross
walls, stuck states, broken menus and slow frames. It does not tell whether the game is fun
or fair to a human; say so in every report and leave that to the user's own playtest.

Talk in the user's language. Never fix before the plan is approved, because a fix changes
the game the user approved.

## Workflow

1. **Read the game.** Its `README.ai.md`, the concept, `Core/` rules and events, the input
   layer, the scenes and the existing tests. List what must be exercised: every scene and
   menu, each mechanic of the concept, win and loss, pause, restart, the first and the last
   stage, and the edges (corners, top speed, two collisions in one step, holding two keys,
   the longest language).
2. **Add the harness** if the game has none (`create-monogame-pipeline` adds it at the end of
   the build, for the captures of its build gate), following
   [references/harness.md](references/harness.md): a Debug-only `Playtest/` folder and a
   `--playtest <scenario.json> --out <dir>` argument. It replaces the keyboard, mouse and
   gamepad state at the input seam, so menus and controllers run their real code. Build and
   run the existing tests before going on.
3. **Write the scenarios** in `playtest/scenarios/*.json`, one behavior each, with a seed,
   inputs, captures and expectations (format in harness.md). Prefer several short scenarios
   over one long run, because a failure then names the behavior. Include one run per screen
   in the longest language, because text overflow shows only in captures. Limit expectations
   with `until` or `whenPresent` where a value stops by design or a scene ends, and list
   static screens (pause, results) in `staticCaptures`, or the report fills with false
   alarms.
4. **Run them all** and summarize:
   `python scripts/playtest.py summarize playtest/out`. On Linux run each scenario under
   `xvfb-run` (command in harness.md); on Windows and macOS the window opens and closes by
   itself. If the game cannot open a graphics device here, follow "Without a display".
5. **Look at the captures** that the summary flags and at one capture per scenario, and read
   `log.txt` of every failed run. The summary flags blank frames, frames that did not
   change and violations, and reads each result from `report.json` (the exit code of
   `xvfb-run` can hide the game's); the eye catches overlapping text, wrong layers and objects drawn
   where the rules say they are not.
6. **Report the bugs**, ordered by severity, in the format below.
7. **Propose the correction plan** (format below) and stop. Wait for the user's explicit
   approval ("aprovado", "yes, go"); a comment on one item changes the plan, not the
   approval. Inside `create-monogame-pipeline`, this is the playtest gate.
8. **Fix in the plan's order.** For each bug, first add a test that fails (a unit test in
   `tests/` for a rule, or a scenario for what needs the running game), then fix, then run
   it. Do not change what the plan does not list; write new findings down for the report.
9. **Run everything again**: `dotnet build`, `dotnet test` and every scenario, not only the
   fixed ones, because a fix can break another behavior.
10. **Report the result**: a table of each bug with closed, still open or partly fixed, the
    evidence (test, scenario, capture), new bugs found, what the playtest could not judge
    and the user's own playtest checklist from `create-didactic-monogame`.
11. Propose lessons learned (see the end).

## Bug report

One entry per bug, so each can be reproduced and approved on its own:

| Field | Content |
|---|---|
| Id and title | `B3 - Ball crosses the right wall at top speed` |
| Severity | crash, blocker (cannot continue or win), major (wrong rule, broken screen), minor, cosmetic |
| Reproduce | the scenario file, seed and update number, and the command line |
| Expected and observed | from the concept or the rules, and what the run showed |
| Evidence | capture, report line or log excerpt |
| Likely cause | file and line, marked as inferred until the fix confirms it |

Merge reports that share one cause, and say so, because one fix closes all of them.

## Correction plan

A table with one row per bug, in the order to fix: id, the fix in one sentence, files,
the regression test, risk (what else it can change) and whether it changes a design
decision. A fix that changes balance, controls or a rule the concept states is a design
change: list it apart and offer options, because it is the user's decision, not a bug fix.
Name the default for each one (usually: keep as is), so that a plain "approved" is not
ambiguous; say that the default applies unless the user picks another option. End with the
bugs you suggest leaving open and why.

## Without a display

When the graphics device cannot be created (no display, no OpenGL, no `xvfb-run`):

1. Say so at once, with the error, because the report will have no captures and no frame
   times.
2. Run the same scenario files against `Core/` from the test project: a playtest test reads
   each scenario, feeds the commands the controllers would return and checks the same
   expectations. Harness.md shows how.
3. Report what this covers (rules, collisions, events, stuck states) and what it does not
   (menus, rendering, input mapping, frame times).

## Frame times

The report gives update and draw times per frame (median, 95th percentile, maximum, frames
over 16.7 ms). Under `xvfb-run` drawing uses a software renderer, so draw times are only good
for comparing runs on the same machine; update times measure the game's own code. A spike in
both at the same update usually comes from garbage collection: check the GC count in the
report. The first frame of every run is slow (content loading); ignore it. Frame times count
only drawn frames, so compare runs with the same `drawEvery`.

## Improving this skill

At the end of a task, propose new entries for a `Lessons learned` section: problems that cost
a fix and could happen again, one line each with the reason. Skip what the skill already
says. Add them to this file only after the user approves.

When a problem comes back after a lesson already covers it, propose a check in a script or a
test instead of rewording the lesson, because a second miss shows the text is not enough; say
so when no check can catch it. For each approved lesson, check whether it also applies to the
other skills of this domain (the table in `../SKILL.md`) and propose it there too, or say in
one line why it does not.
