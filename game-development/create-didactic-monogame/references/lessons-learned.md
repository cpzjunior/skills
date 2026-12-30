# Lessons learned

Problems that cost a fix in real use of this skill. Read them after the whole `SKILL.md` and
before you start, so you know them in advance.

## Lessons

- Random choices inside `Draw` change every frame: pick once and store the key.
- Long names collide with score digits: use a smaller scale and check the layout.
- AI ratings used to decide AI-vs-AI matches must not saturate at the top.
- A charged ability should end when the opponent touches the object, after a timeout or at
  a score, never last forever.
- Rules that prevent stalling (possession limits) also save the game from objects that
  stop where nobody can reach them.
- After installing ffmpeg, the IDE and terminals keep the old `PATH` until reopened (or
  after a restart); until then F3 reports that ffmpeg is missing.
- Stopping the game with the debugger's Stop button kills the process and can leave a
  broken MP4: stop with F3 or close the window.
- `Environment.GetFolderPath(SpecialFolder.ApplicationData)` returns "" when the folder does not exist (a fresh Linux home has no `~/.config`), and with `SpecialFolderOption.Create` it throws (`IOException`, `UnauthorizedAccessException`) when the home is not writable: try ApplicationData with `Create`, then the user profile, then `Path.GetTempPath()`, catching those exceptions, and show a notice on screen when the saves go to the temp folder, because the empty path sent the saves next to the executable and the read-only home threw on start, and both crashed the game.
- File-based `dotnet run` scripts (seen with .NET SDK 10.0.116) take `Directory.Build.props`: add explicit usings, and `#:property PublishAot=false` when the script calls trimming-unsafe APIs such as `JsonSerializer`, because missing implicit usings and AOT warnings (IL2026, IL3050) fail the build under `TreatWarningsAsErrors`; and run a script with `#:project` with `--no-cache`, because it reuses its cached build after the project changes and the balance simulation printed old numbers in silence.
- Random puzzles can be ambiguous: choose the right answer first, then build the puzzle around
  it, and test over many seeds that the rules find exactly that answer.
- Menus over an animated backdrop need a translucent plate behind the text: moving art hides it.
- Ignore input for about 0.25 s after the screen changes: a double click would answer the next
  question before anyone reads it.
- Do not use `Task.Run` for long work such as map generation: the browser has one thread. Advance an
  iterator a few milliseconds per frame, which works the same everywhere.
- When a script generates the translations, edit the script, never the JSON files: the next run
  erases the change in silence.

## Adding a lesson

At the end of a task, propose new lessons: problems that cost a fix and could happen again,
one line each with the reason. Skip what the skill already says. Add them to this file only
after the user approves.

When a problem comes back after a lesson already covers it, propose a check in a script or a
test instead of rewording the lesson, because a second miss shows the text is not enough; say
so when no check can catch it. For each approved lesson, check whether it also applies to the
other skills of this domain (the table in `../../SKILL.md`) and propose it there too, or say in
one line why it does not.
