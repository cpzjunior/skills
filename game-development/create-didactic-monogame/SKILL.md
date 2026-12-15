---
name: create-didactic-monogame
description: Create or extend a didactic, fully documented 2D game with MonoGame (C#/.NET), where the code and docs are meant to teach. Use when the user wants a MonoGame game with clean testable architecture, multi-language docs and UI, synthesized audio and a release script.
---

# Create a didactic MonoGame game

A didactic game is read as much as it is played: every public member is documented, the
docs explain why each decision was made, and the architecture stays simple enough to
follow from top to bottom. Apply the principles of the parent `game-development` skill;
this file adds the MonoGame specifics.

Reference implementations, built with these conventions:

- https://github.com/cpzjunior/paddle-grand-master (Pong-like, tournaments, boost, gravity modifiers, trajectory prediction)
- https://github.com/cpzjunior/air-hockey-pro (2D mallet physics with sub-steps, CPU plans, career with reputation and story, table modifiers)

When available, read the latest one's `README.ai.md`, `CONTRIBUTING.ai.md` and
`docs/*/README.ai.md` first: they are a compact specification. Open source files only as
needed. In a series of games, copy and adapt the infrastructure from the previous game
instead of creating a shared library, so each repository reads on its own.

## Workflow

1. Read the game concept and the previous game of the series, if any.
2. Present a plan: what is reused, what is new, modes, stages, open decisions.
3. After approval, build in this order, with a task list: scaffold, Core rules and
   tests, controllers and AI, progression, scenes and rendering, texts, audio, icon, docs,
   release script, verification.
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
- Fixed 60 Hz step (`IsFixedTimeStep`), capped delta, physics sub-steps where needed.
- Event bus in Core; scenes subscribe in `Enter` and dispose in `Exit`.
- Strategy controllers return commands; Core enforces limits.
- Scene state machine with deferred switch; a hand-written composition root in the Game
  class; a 1280x720 virtual screen scaled with letterboxing; color themes.
- Rules as records changed with `with`; modifiers and stage catalogs as data.
- Settings and progress saved as JSON in the user's application data, sanitized on load;
  a reset-progress option with confirmation.
- Debug builds: F9 forces a win and F10 a loss through the normal events.

## Features a game of the series has

- A language screen on first run; options for language, master/music/effects volume,
  controls (keyboard, mouse, gamepad, interchangeable), fullscreen, theme, player color and
  motion effects.
- UI languages: en, pt-BR, es, it, de. All texts in JSON files generated from one script so
  languages stay in sync; tests check equal keys, enum-derived keys and Latin-1 only.
- A customizable quick mode and a progression mode (tournament or career) where every
  stage changes the rules, the first one really easy; opponents with styles and varied
  lines (several per moment, no immediate repeats; named champions keep fixed lines).
- Synthesized audio only: effects from oscillators and envelopes, original menu music as
  data (scale-restricted melody, nothing above G5, soft timbres, low-pass), guarded by
  tests. No audio files.
- Primitive-shape art and a custom application icon generated in code.

## Documentation

- Every README and doc exists as `README.md` (en), `README.es.md`, `README.it.md`,
  `README.pt-BR.md` and `README.ai.md` (dense prose for agents), each human version starting
  with a language bar:
  `| 🇺🇸 [en](README.md) | 🇪🇸 [es](README.es.md) | 🇮🇹 [it](README.it.md) | 🇧🇷 [pt-BR](README.pt-BR.md) | 🤖 [ai](README.ai.md) |`
  followed by `|---|---|---|---|---|`.
- Numbered chapters in `docs/`: architecture, game loop and physics, how-to recipes,
  progression design, audio. Show small code snippets and worked numbers, compare with a
  business application where it helps, and add a "what changed from the previous game"
  table in a series. Record the balance-simulation results.
- `CONTRIBUTING` in the same five formats and an MIT `LICENSE`. Credit the original
  concept in every README.
- Check every local link and anchor.

## Release

`scripts/publish.ps1` (PowerShell 7) checks that `<Version>` equals `GameInfo.Version`,
runs the tests, publishes a self-contained Release build per runtime (default `win-x64`
and `linux-x64`), adds README and LICENSE, removes `.pdb` and XML docs, zips each build into
`artifacts/release/<version>/` and prints SHA-256 hashes. Release notes stay short.

## Verification

- `dotnet build` (warnings are errors) and `dotnet test`.
- Simulations for balance; tests for every enum-derived translation key.
- Measure text widths with the real fonts; wrap or shorten what overflows.
- If the environment cannot restore NuGet packages, compile Core and tests against a small
  xUnit stub and type-check the game against a minimal MonoGame API stub, then say clearly
  that a real build is still needed.

## Lessons learned

- Labels overflow in some languages: measure, shorten, wrap.
- Random choices inside `Draw` change every frame: pick once and store the key.
- Long names collide with score digits: use a smaller scale and check the layout.
- AI ratings used to decide AI-vs-AI matches must not saturate at the top.
- A charged ability should end when the opponent touches the object, after a timeout or at
  a score, never last forever.
- Rules that prevent stalling (possession limits) also save the game from objects that
  stop where nobody can reach them.
