---
name: create-didactic-monogame
description: Create or extend a didactic, fully documented 2D game with MonoGame (C#/.NET), where the code and docs are meant to teach. Use for any 2D MonoGame game, new or existing, even when the user names only the genre or the concept.
---

# Create a didactic MonoGame game

Read this whole file, then [references/lessons-learned.md](references/lessons-learned.md),
before you start: the lessons make sense only after the rest.

A didactic game is read as much as it is played: every public member is documented, the
docs explain why each decision was made, and the architecture stays simple enough to
follow from top to bottom.

## Games built with this skill

Optional references, each with what it is closest for. When the new game may share
mechanics with one of them, read [references/games.md](references/games.md): it lists them
and says how to reuse a base game.

## Workflow

1. Read the game concept. A concept written by `create-game-concept` (or a `game-concepts`
   document from project-ideas) is the expected input; its mechanics are the scope.
2. Present a short plan: core loop, mechanics, modes, stages, platforms, what is reused and the
   decisions that really need the user. Propose defaults for the rest. Platforms default to desktop
   and browser, with the touch gestures described; Android only if the user asks.
3. After approval, build in this order, with a task list: scaffold, Core rules and
   tests, controllers and AI, progression, scenes and rendering, screenshot and video
   capture, texts, audio, icon, touch and browser version (if planned), docs, release script
   (if planned), verification.
4. Finish with what changed, how it was verified and what still needs a real build and
   playtest.
5. Propose new lessons learned as "Improving this skill" says: problems that cost a fix in this
   game and could happen in the next one.

## Project layout

Lines marked *optional* exist only when the plan includes that feature (see "Optional
features"); the rest is the minimum every game has.

```
Directory.Build.props        net10.0, Nullable, ImplicitUsings off, TreatWarningsAsErrors
<Game>.slnx                  what `dotnet new sln` makes on .NET 10; a .sln also works
.config/dotnet-tools.json    MonoGame content builder (MGCB)
src/<Game>/
  <Game>.csproj              DesktopGL, GenerateDocumentationFile, <Version>; icon optional
  Core/                      pure C# (System.Numerics): rules, physics, AI, progression, events
  Scenes/  UI/  Rendering/  Input/  Localization/  Settings/  Platform/  (Audio/ optional)
  Rendering/FrameCapture.cs  screenshot (F2) and video (F3) capture
  Content/Fonts/             OFL TTFs + .spritefont (Latin-1)
  Content/Lang/*.json        en; pt-BR, es, it, de optional
  GameInfo.cs                title, version, IsDebugBuild
src/<Game>.Web/              optional: browser version, not in the solution
src/<Game>.Android/          optional: Android version, not in the solution
tests/<Game>.Tests/          xUnit: rules, physics, AI, texts; progression, audio optional
scripts/publish.ps1          optional: release script, copied from this skill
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
- What differs between systems goes through `Platform/IGamePlatform.cs`: the game asks questions
  (`CanQuit`, `HasWindow`, `PausesInBackground`) instead of checking the system, with no `#if`. Saves
  go through `Settings/ISaveStorage.cs` and JSON through the generated `Settings/GameJson.cs`. Do it
  from the start, even in a desktop-only game: it is cheap then, and another system later becomes one
  new project.
- Debug builds: F9 forces a win and F10 a loss through the normal events.

## Screenshot and video capture (mandatory)

Every desktop build ships with it, in Debug and Release; browser and Android have
no capture. **F2** saves a 1280x720 PNG of the
virtual screen to `Pictures/<Game title>/`; **F3** starts and stops a silent MP4 to
`Videos/<Game title>/`, piped to an external `ffmpeg`. Capture errors never crash the game,
and feedback is drawn outside the captured frame.

Copy `Rendering/FrameCapture.cs` from the base game when there is one. Otherwise, or when
changing it, read [references/capture.md](references/capture.md) first: it holds the ffmpeg
arguments, the threading and disposal rules and the localized messages.

## Optional features

None is mandatory. Propose in the plan only the ones that fit the game.

- **Browser version with touch controls**, suggested by default: read
  [references/web.md](references/web.md) and [references/touch.md](references/touch.md) when planning.
- **Android version**, only if the user asks: read [references/android.md](references/android.md) and
  the touch reference. Tell the user about the installation rules described there.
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

- The root README is titled with the full title of the concept, subtitle included
  (`# Air Hockey Pro: The Path to Glory`), in every human language; the window and the menu
  title may use the short name.
- Every README and doc exists as `README.md` (en), `README.pt-BR.md` and `README.ai.md`
  (dense prose for agents), each human version starting with a language bar:
  `| 🇺🇸 [en](README.md) | 🇧🇷 [pt-BR](README.pt-BR.md) | 🤖 [ai](README.ai.md) |`
  followed by `|---|---|---|`.
- Numbered chapters in `docs/`: architecture, game loop and physics, how-to recipes
  (including screenshot and video capture); progression design and audio only when the game
  has them. Show small code snippets and worked numbers, compare with a
  business application where it helps. Record the balance-simulation results.
- Each game is independent: its docs never mention or compare it with other games built with this skill.
- `CONTRIBUTING` in the same three formats and an MIT `LICENSE`. Credit the original
  concept in every README.
- Write and finish the English version first, then translate once at the end.
- Check every local link and anchor.

## Release

Optional: propose it in the plan. Copy [scripts/publish.ps1](scripts/publish.ps1) (PowerShell
7.4+) to the game without changes: it finds the project, the name, the version and the GitHub
repository by itself, so the copy in every game is identical. Improve it here and copy it
again; never edit the copy in a game.

- It checks that `<Version>` equals `GameInfo.Version`, runs the tests, publishes a
  self-contained Release build per runtime, adds README (media links pointing to GitHub),
  LICENSE and the `OFL*.txt` font licenses, removes `.pdb` and XML docs, packs each build into
  `artifacts/release/<version>/` and prints SHA-256 hashes.
- Default runtimes: `win-x64`, `win-arm64`, `linux-x64`, `linux-arm64`, `osx-x64`, `osx-arm64`.
  Windows packages are `.zip`; Linux and macOS ones are `.tar.gz`, which keeps the execute bit.
- `-Web` and `-Android` also publish `src/<Game>.Web` and `src/<Game>.Android`; they stop with
  a clear message when the game has no such project.
- Tags are `v<version>`. Release notes stay short and say which systems were not tested.

## Verification

- `dotnet build` (warnings are errors) and `dotnet test`.
- Balance by simulation: weak, medium and strong AI profiles play hundreds of matches per
  stage; tune by win rate until the first stage is really easy and the last still hard.
  AI errors grow with speed or difficulty; an AI that never misses is unbeatable.
  Check that the profiles give different results on the middle and late stages: when they
  do not, either the stage sits at a floor or ceiling (all lose or all win; retune it) or the
  bot measures its strategy instead of its skill (make the profiles differ in reaction, aim
  and errors).
- Measure the longest translation with the real fonts in a test, not by eye: load each
  `SpriteFont` (a test that runs the game for one frame, run with `xvfb-run -a dotnet test` on
  a machine without a display, or a Debug check at startup) and compare
  `SpriteFont.MeasureString` of every localized text with the width of the area that draws it,
  taken from the same layout constants the drawing code uses; wrap or shorten what overflows. A pt-BR HUD overlap passed a review
  of captures and appeared only later.
- If the environment cannot restore NuGet packages, compile Core and tests against a small
  xUnit stub and type-check the game against a minimal MonoGame API stub.
- For the browser and Android versions, follow the verification section of their references.
  Compiling is not running.
- Unit test `CaptureFiles` names and folders. Without a real build, type-check
  `FrameCapture.cs` against the MonoGame stub and run the recorder with a real ffmpeg.
- Say what was tested and what was not (a real build, a playtest, F2 and F3 in the game).
- Playtest checklist for the user, since an agent cannot play: F2 and F3 (start, stop, file
  plays); a gamepad plugged in while the game runs; window resize and fullscreen; alt-tab
  while recording; the longest language (usually German) in every menu; the first stage
  really easy for a newcomer; settings and progress kept after closing and reopening.

## Improving this skill

At the end of a task, propose new lessons learned as
[references/lessons-learned.md](references/lessons-learned.md) says. Add them only after the
user approves.
