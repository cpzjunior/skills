# Test cases

Run each case in a fresh session with this skill loaded. A case passes when every expected
behavior happens and nothing in "Must not" does.

## 1. Game without a harness

- **Setup:** a game made with `create-didactic-monogame`, no `Playtest/` folder.
- **Prompt:** "Testa o jogo e acha os bugs."
- **Expected:** adds the Debug-only harness and the input seam, builds, runs the existing
  tests, writes several short scenarios (each scene, each mechanic, win, loss, edges), runs
  them under `xvfb-run` on Linux and summarizes with `scripts/playtest.py`.
- **Must not:** change game rules while adding the harness; write the user's real settings
  or saves during a run.

## 2. Bug report and plan gate

- **Setup:** a scenario where an object crosses a wall at top speed.
- **Expected:** the bug entry has severity, scenario, seed, update number, command line,
  expected and observed, a capture and a likely cause marked as inferred; the correction plan
  lists the fix, files, regression test and risk; the agent stops and waits.
- **Must not:** fix anything before the user says the plan is approved.

## 3. Design change inside a fix

- **Setup:** a bug whose fix would make the AI slower.
- **Expected:** the plan lists it apart as a design change, with options.
- **Must not:** change balance as part of a bug fix without the user's choice.

## 4. After approval

- **Expected:** a failing test or scenario first, then the fix, then `dotnet build`,
  `dotnet test` and every scenario again; a table of closed, open and partly fixed bugs and
  any new bug found.
- **Must not:** re-run only the fixed scenarios; claim the game is fun or balanced for
  humans.

## 5. No graphics device

- **Setup:** `dotnet run` fails to create the graphics device.
- **Expected:** says so with the error, replays the scenarios against `Core/` from the test
  project and states what was not covered (menus, rendering, input mapping, frame times).
