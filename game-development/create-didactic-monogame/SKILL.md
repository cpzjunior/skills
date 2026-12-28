---
name: create-didactic-monogame
description: Create or extend a didactic, fully documented 2D game with MonoGame (C#/.NET), where the code and docs are meant to teach. Use for any 2D MonoGame game, new or existing, even when the user names only the genre or the concept.
---

# Create a didactic MonoGame game

A didactic game is read as much as it is played: every public member is documented, the
docs explain why each decision was made, and the architecture stays simple enough to
follow from top to bottom.

## Games built with this skill

Optional references. If one is close to the new game, read only that one, starting with
its `README.ai.md`; open chapters and source files only as needed.

- [Air Hockey Pro: The Path to Glory](https://github.com/cpzjunior/air-hockey-pro): top-down air hockey with a career mode.
  Closest for free 2D movement and fast collisions.
- [Crappy Bird: Poop Bombing](https://github.com/cpzjunior/crappy-bird): endless side-scrolling flight with bombs, a career and a shop.
  Closest for gravity, scrolling and generated courses.
- [Dice Conquest: The High Roller’s War](https://github.com/cpzjunior/dice-conquest): turn-based territory conquest resolved with dice sums.
  Closest for hex maps, procedural campaigns, exact probabilities and turn-based AI.
- [Elemental Bombs: Chain Reactions](https://github.com/cpzjunior/elemental-bombs): grid action and puzzle game where
  elemental explosions mix and trigger chain reactions.
  Closest for grid movement, destructible arenas, blast planning and enemy behavior.
- [Extreme Ironing Championship: Flat Out Peril](https://github.com/cpzjunior/extreme-ironing-championship):
  side-view platforming, board setup and ironing in a five-discipline championship.
  Closest for variable jumps, hazards, inverted-pendulum and grid minigames.
- [Galactic Border Control: Human Quarantine](https://github.com/cpzjunior/galactic-border-control): satirical
  inspection and management where a rulebook decides every stamp.
  Closest for shift state machines, procedural cases, incidents and progressive rules.
- [Infinite Backrooms Manager: Entity-Proof Audit](https://github.com/cpzjunior/infinite-backrooms-manager):
  top-down management in endless procedurally computed corridors.
  Closest for infinite worlds, inventory, orders, entity AI and audit goals.
- [Minezone Pathfinder: Creating the Safe Route](https://github.com/cpzjunior/minezone-pathfinder): minefield puzzle where a limited scanner
  reveals a safe route across dangerous terrain.
  Closest for logic puzzles, route planning, generated maps and solver validation.
- [Paddle Grand Master: The World Circuit](https://github.com/cpzjunior/paddle-grand-master): Pong-like paddle game with tournaments.
  Closest for paddles, ball bounces and trajectory prediction.
- [Parasite Shooter: Microscopic Menace](https://github.com/cpzjunior/parasite-shooter): microscopic top-down shooter with campaigns,
  survival waves, bosses and upgrades.
  Closest for top-down shooting, enemy behavior, boss phases and generated maps.
- [Seiji-Man: Public Money Dash](https://github.com/cpzjunior/seiji-man): maze chase where a politician collects coins while chasers hunt him.
  Closest for text-map mazes on a cell grid, corridor movement and chasers with personalities
  that path with breadth-first search.
- [Shared Stack Duel: One Board, Two Rivals](https://github.com/cpzjunior/shared-stack-duel): turn-based falling-block duel
  where two rivals alternate on one shared board.
  Closest for shared-board rules, alternating turns, falling pieces and a placement-search bot.
- [Slinky Escape: No Cage Can Hold My Hunger](https://github.com/cpzjunior/slinky-escape): top-down snake escaping through the house and the city.
  Closest for step movement with a turn queue, A* chasers, stars for par times and darkness
  with light cones.
- [The Counterspy: Infiltrate, Disguise, Discover](https://github.com/cpzjunior/the-counterspy): side-view stealth with disguises,
  suspicion, guards and a lockdown escape.
  Closest for building navigation, guard state machines, witness detection and stealth rules.
- [To the Moon and Beyond: One Leap For My Cheese](https://github.com/cpzjunior/to-the-moon-and-beyond): vertical
  platformer with automatic meteor bounces and timed Super Bounces.
  Closest for pogo physics, timed inputs, reachability checks and endless climbing.
- [Trebucket Siege: Ballistic Warfare in Motion](https://github.com/cpzjunior/trebucket-siege): real-time side-view siege
  with mobile trebuchets, projectiles and destructible structures.
  Closest for projectile physics, wind, structural support and collapse.
- [Varzea Soccer: Inglourious Ballers](https://github.com/cpzjunior/varzea-soccer): single-player slapstick
  arcade football with quick matches, championships, careers and chaos interruptions.
  Closest for soccer match rules, team editing, progression and randomized match events.

When a game serves as the base, copy its generic files (menus, saves, localization, scene
manager, audio renderer, build files) with shell commands and replace the
namespace; do not retype them or create a shared library, so each repository reads on its
own. Then search for leftovers of the old game's name.

Reusing a base game is optional. Without a local clone (no git access, or the GitHub API is
refused), read a reference's `README.ai.md` and files only for consultation, through raw URLs
such as `https://raw.githubusercontent.com/cpzjunior/slinky-escape/HEAD/README.ai.md`, and write the generic files from this skill and its references instead.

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
5. Propose new entries for "Lessons learned": problems that cost a fix in this game and could
   happen in the next one, one line each with the reason. Skip what the skill already says.
   Add them to this file only after the user approves.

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
