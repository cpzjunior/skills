---
name: create-didactic-monogame
description: Create or extend a didactic, fully documented 2D game with MonoGame (C#/.NET), where the code and docs are meant to teach. Use when the user wants a MonoGame game with clean testable architecture, multi-language docs and UI, synthesized audio, in-game screenshot and video capture and a release script.
---

# Create a didactic MonoGame game

A didactic game is read as much as it is played: every public member is documented, the
docs explain why each decision was made, and the architecture stays simple enough to
follow from top to bottom.

## Games built with this skill

Optional references. If one is close to the new game, read only that one, starting with
its `README.ai.md`; open chapters and source files only as needed.

- [Air Hockey Pro](https://github.com/cpzjunior/air-hockey-pro): top-down air hockey with a career mode.
  Closest for free 2D movement and fast collisions.
- [Crappy Bird](https://github.com/cpzjunior/crappy-bird): endless side-scrolling flight with bombs, a career and a shop.
  Closest for gravity, scrolling and generated courses.
- [Paddle Grand Master](https://github.com/cpzjunior/paddle-grand-master): Pong-like paddle game with tournaments.
  Closest for paddles, ball bounces and trajectory prediction.
- [Seiji Man](https://github.com/cpzjunior/seiji-man)
- [Slinky Escape](https://github.com/cpzjunior/slinky-escape): a slinky-themed escape game.

When a game serves as the base, copy its generic files (menus, saves, localization, scene
manager, audio renderer, build and release scripts) with shell commands and replace the
namespace; do not retype them or create a shared library, so each repository reads on its
own. Then search for leftovers of the old game's name.

## Workflow

1. Read the game concept.
2. Present a short plan: core loop, mechanics, modes, stages, what is reused and the
   decisions that really need the user. Propose defaults for the rest.
3. After approval, build in this order, with a task list: scaffold, Core rules and
   tests, controllers and AI, progression, scenes and rendering, screenshot and video
   capture, texts, audio, icon, docs, release script, verification.
4. Finish with what changed, how it was verified and what still needs a real build and
   playtest.

## Project layout

```
Directory.Build.props        net10.0, Nullable, ImplicitUsings off, TreatWarningsAsErrors
<Game>.sln
.config/dotnet-tools.json    MonoGame content builder (MGCB)
src/<Game>/
  <Game>.csproj              DesktopGL, GenerateDocumentationFile, <Version>, icon
  Core/                      pure C# (System.Numerics): rules, physics, AI, progression, events
  Scenes/  UI/  Rendering/  Input/  Audio/  Localization/  Settings/
  Rendering/FrameCapture.cs  screenshot (F2) and video (F3) capture
  Content/Fonts/             OFL TTFs + .spritefont (Latin-1)
  Content/Lang/*.json        en, pt-BR, es, it, de
  GameInfo.cs                title, version, IsDebugBuild
tests/<Game>.Tests/          xUnit: rules, physics, AI, progression, texts, audio
scripts/publish.ps1
docs/NN-topic/README*.md
```

## Architecture rules

- `Core/` never references MonoGame; dependencies point only into Core.
- Every public type and member has `/// <summary>` (CS1591 is an error). Comments explain
  why, in English.
- Fixed 60 Hz step (`IsFixedTimeStep`) and capped delta. Use sub-steps when an object can
  travel farther than a collider's radius in one step, and step-independent formulas such
  as `v *= exp(-k * dt)`.
- Event bus in Core; scenes subscribe in `Enter` and dispose in `Exit`. Debounce events
  that can fire every frame during continuous contact.
- Strategy controllers (keyboard, mouse, gamepad, AI) return commands; Core enforces the
  same limits for all.
- Seed all randomness: saves stay tiny (seed + progress) and tests replay exact situations.
- Scene state machine with deferred switch; a hand-written composition root in the Game
  class; a 1280x720 virtual screen scaled with letterboxing; color themes.
- Rules as records changed with `with`; modifiers, opponents and stage
  catalogs as data. A new variant is a new entry, not a new `if`.
- Settings and progress saved as JSON in the user's application data, sanitized on load;
  a reset-progress option with confirmation.
- Debug builds: F9 forces a win and F10 a loss through the normal events.

## Screenshot and video capture (mandatory)

Every game ships with it, in Debug and Release builds. It reads the virtual screen, so
captures are always 1280x720, without letterbox bars, whatever the window size.

- **F2** saves a PNG to `Pictures/<Game title>/`. **F3** starts and stops an MP4 to
  `Videos/<Game title>/`. Names are `screenshot-yyyyMMdd-HHmmss.png` and
  `video-yyyyMMdd-HHmmss.mp4`, with `-2`, `-3`... for clashes in the same second. Fall back
  to the home folder when the special folder is empty (some Linux setups).
- `Rendering/FrameCapture.cs` holds `CaptureFiles` (pure folder and name logic, unit
  tested), `Screenshot` and `VideoRecorder`. The renderer exposes `CopyFrame(Color[])`
  (`GetData`) and `SaveFramePng(Stream)` (`SaveAsPng`) on its `RenderTarget2D`; call them
  after `EndFrame`, when the target is no longer bound. Request the screenshot in `Update`
  and take it in `Draw`.
- Video: pipe raw frames to an external `ffmpeg` on the `PATH` instead of writing an encoder.
  Arguments: `-f rawvideo -pix_fmt rgba -s 1280x720 -r 60 -i - -c:v libx264 -preset veryfast
  -crf 18 -pix_fmt yuv420p -movflags +faststart`. Reuse one `Color[]` buffer and write it
  with `MemoryMarshal.AsBytes`; a blocking write slows the game instead of dropping frames.
  Drain stderr with `BeginErrorReadLine` (an unread pipe can freeze ffmpeg) and keep its
  last line for `Trace`. Stopping closes stdin, waits up to 10 s and succeeds only with
  exit code 0. Dispose the recorder first in `UnloadContent`, so closing the game still
  finishes the file. Set `InactiveSleepTime` to zero while recording, or a background
  window drops frames and the video plays too fast.
- `TryStart` returns `Started`, `FfmpegNotFound` (a `Win32Exception` from `Process.Start`)
  or `Failed`. Capture errors never crash the game.
- Feedback: a blinking red dot while recording and a 2.5 s message at the bottom of the
  window (0.5 s fade, theme colors, text shrinks to fit), both drawn on the window after
  `EndFrame` so they never appear in captures. Messages say only what happened, without
  file names: keys `capture.screenshotSaved`, `capture.recordingStarted`,
  `capture.videoSaved`, `capture.ffmpegMissing` and `capture.failed` in every language.
- The video is silent: MonoGame does not expose the mixed audio. The how-to chapter says so,
  explains how to install ffmpeg (`winget install Gyan.FFmpeg` on Windows) and points to
  OBS Studio for trailers with sound.

## Optional features

None is mandatory. Propose in the plan only the ones that fit the game.

- A language screen on first run; options for language, master/music/effects volume,
  controls (keyboard, mouse, gamepad, interchangeable), fullscreen, theme, player color and
  motion effects.
- UI languages: en, pt-BR, es, it, de. All texts in JSON files generated from one script so
  languages stay in sync; tests check equal keys, enum-derived keys and Latin-1 only.
- A customizable quick mode and a progression mode (tournament or career) where every
  stage changes the rules, the first one really easy; opponents with styles and varied
  lines (several per moment, no immediate repeats; named champions keep fixed lines).
- Visible and audible feedback for hits, scores, countdowns, charged abilities and
  warnings before penalties.
- Synthesized audio only: effects from oscillators and envelopes, original menu music as
  data (scale-restricted melody, nothing above G5, soft timbres, low-pass), guarded by
  tests. No audio files.
- Primitive-shape art and a custom application icon generated in code.

## Documentation

- Every README and doc exists as `README.md` (en), `README.pt-BR.md` and `README.ai.md`
  (dense prose for agents), each human version starting with a language bar:
  `| 🇺🇸 [en](README.md) | 🇧🇷 [pt-BR](README.pt-BR.md) | 🤖 [ai](README.ai.md) |`
  followed by `|---|---|---|`.
- Numbered chapters in `docs/`: architecture, game loop and physics, how-to recipes
  (including screenshot and video capture), progression design, audio. Show small code snippets and worked numbers, compare with a
  business application where it helps. Record the balance-simulation results.
- Each game is independent: its docs never mention or compare it with other games built with this skill.
- `CONTRIBUTING` in the same three formats and an MIT `LICENSE`. Credit the original
  concept in every README.
- Write and finish the English version first, then translate once at the end.
- Check every local link and anchor.

## Release

`scripts/publish.ps1` (PowerShell 7) checks that `<Version>` equals `GameInfo.Version`,
runs the tests, publishes a self-contained Release build per runtime (default `win-x64`
and `linux-x64`), adds README and LICENSE, removes `.pdb` and XML docs, zips each build into
`artifacts/release/<version>/` and prints SHA-256 hashes. Release notes stay short.

## Verification

- `dotnet build` (warnings are errors) and `dotnet test`.
- Balance by simulation: weak, medium and strong AI profiles play hundreds of matches per
  stage; tune by win rate until the first stage is really easy and the last still hard.
  AI errors grow with speed or difficulty; an AI that never misses is unbeatable.
- Measure the longest translation with the real fonts; wrap or shorten what overflows.
- If the environment cannot restore NuGet packages, compile Core and tests against a small
  xUnit stub and type-check the game against a minimal MonoGame API stub.
- Unit test `CaptureFiles` names and folders. Without a real build, type-check
  `FrameCapture.cs` against the MonoGame stub and run the recorder with a real ffmpeg.
- Say what was tested and what was not (a real build, a playtest, F2 and F3 in the game).

## Lessons learned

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
