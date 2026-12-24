# Playtest harness

Code and commands for `playtest-monogame`. The harness was run with MonoGame 3.8 DesktopGL
on .NET 10 under `xvfb-run` (software OpenGL), in a small probe and in a full game built with
`create-didactic-monogame`, where it compiled unchanged with warnings as errors. Copy it,
replace `<Game>` with the game's namespace and adapt only the glue in the Game class.

## Why it looks like this

- **Debug only** (`#if DEBUG`): a release build never reads `--playtest`, so players cannot
  trigger it and the release stays the game the user approved.
- **Input at the seam**: the game reads keyboard, mouse and gamepad through one method each
  (`ReadKeyboard()` and so on). In a playtest that method returns the scripted state, so
  menus, key bindings and controllers run their real code. If the game calls
  `Keyboard.GetState()` in several places, first move those calls behind one method; that
  refactor is part of adding the harness, not a bug fix.
- **One update, one draw, fixed time**: `IsFixedTimeStep = false` and vsync off make
  MonoGame call `Update` and `Draw` once per tick as fast as it can, and the runner hands the
  game a fixed 1/60 s `GameTime`. Runs repeat exactly with the same seed and captures show
  the exact update. Under `xvfb-run` the software renderer limits a full game to about 150
  to 200 updates per second when every frame is drawn (a 3-minute night took about a
  minute); `drawEvery` skips the draws no capture needs and makes long scenarios several
  times faster.
- **Probes and events**: expectations check numbers the game exposes (positions, speeds,
  scores, lives) and events published on the game's bus, so the runner needs no knowledge of
  the game's types.
- **Own data folder**: settings and saves go to `DataFolder` inside the output, so a
  playtest never changes the user's progress.

## Files

`src/<Game>/Playtest/PlaytestScenario.cs`:

```csharp
#if DEBUG
using System.Collections.Generic;
using System.IO;
using System.Text.Json;

namespace <Game>.Playtest;

/// <summary>One scripted run of the game, read from a JSON file.</summary>
internal sealed class PlaytestScenario
{
    public string Name { get; set; } = "";
    public int Seed { get; set; }
    public string Start { get; set; } = "boot";
    public Dictionary<string, JsonElement> Options { get; set; } = new();
    public int Updates { get; set; } = 600;
    public List<InputStep> Input { get; set; } = new();
    public List<int> Captures { get; set; } = new();
    public List<Expectation> Expect { get; set; } = new();
    public int DrawEvery { get; set; } = 1;
    public List<int> Window { get; set; } = new();
    public List<int> StaticCaptures { get; set; } = new();

    public static PlaytestScenario Load(string path) =>
        JsonSerializer.Deserialize<PlaytestScenario>(File.ReadAllText(path),
            new JsonSerializerOptions { PropertyNameCaseInsensitive = true, ReadCommentHandling = JsonCommentHandling.Skip })
        ?? throw new InvalidDataException($"empty scenario {path}");
}

/// <summary>Input held from update From to To (inclusive), or pressed only at update At.</summary>
internal sealed class InputStep
{
    public int? At { get; set; }
    public int? From { get; set; }
    public int? To { get; set; }
    public List<string> Keys { get; set; } = new();
    public List<string> Buttons { get; set; } = new();
    public float? StickX { get; set; }
    public float? StickY { get; set; }
    public int? MouseX { get; set; }
    public int? MouseY { get; set; }
    public bool MouseLeft { get; set; }

    public bool Active(int update) => At is int at ? update == at : update >= (From ?? 0) && update <= (To ?? int.MaxValue);
}

/// <summary>A rule the run must keep: a probe inside a range, an event count, or a value that keeps changing.</summary>
internal sealed class Expectation
{
    public string? Probe { get; set; }
    public double? Min { get; set; }
    public double? Max { get; set; }
    public int? ChangesWithin { get; set; }
    public string? Event { get; set; }
    public int? AtLeast { get; set; }
    public int? AtMost { get; set; }
    public int? By { get; set; }
    public int? After { get; set; }
    public int? Until { get; set; }
    public bool WhenPresent { get; set; }
    public string Note { get; set; } = "";
}
#endif
```

`src/<Game>/Playtest/PlaytestRunner.cs`:

```csharp
#if DEBUG
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Text.Json;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Input;

namespace <Game>.Playtest;

/// <summary>
/// Drives one scenario: supplies scripted input, counts events, checks expectations,
/// times frames, saves captures and writes report.json. Only exists in Debug builds.
/// </summary>
internal sealed class PlaytestRunner
{
    private const double FrameBudgetMs = 1000.0 / 60.0;
    private readonly PlaytestScenario _scenario;
    private readonly string _out;
    private readonly StreamWriter _log;
    private readonly Stopwatch _clock = new();
    private readonly List<double> _updateMs = new();
    private readonly List<double> _drawMs = new();
    private readonly Dictionary<string, int> _events = new();
    private readonly Dictionary<string, (double Value, int Since)> _lastChange = new();
    private readonly List<object> _violations = new();
    private readonly HashSet<string> _reported = new();
    private readonly List<string> _captures = new();
    private readonly int _gcAtStart = GC.CollectionCount(0);
    private string? _crash;
    private int? _captureAt;

    private PlaytestRunner(PlaytestScenario scenario, string outDir)
    {
        _scenario = scenario;
        _out = outDir;
        Directory.CreateDirectory(outDir);
        // Old captures would mix with this run's and point to frames that no longer exist.
        foreach (var old in Directory.GetFiles(outDir, "*.png")) File.Delete(old);
        _log = new StreamWriter(Path.Combine(outDir, "log.txt")) { AutoFlush = true };
    }

    /// <summary>The scenario being run.</summary>
    public PlaytestScenario Scenario => _scenario;

    /// <summary>Number of the update about to run, from 0.</summary>
    public int Update { get; private set; }

    /// <summary>True when the scenario has run all its updates or crashed.</summary>
    public bool Done => Update >= _scenario.Updates || _crash != null;

    /// <summary>
    /// False when the next frame needs no draw: no capture is due and DrawEvery skips it.
    /// Skipping draws makes long scenarios several times faster under a software renderer.
    /// </summary>
    public bool DrawNeeded => _captureAt != null || _scenario.DrawEvery <= 1 || Update % _scenario.DrawEvery == 0;

    /// <summary>Window size the scenario asks for (e.g. 1920x1080 to check scaling), or null.</summary>
    public (int Width, int Height)? Window => _scenario.Window.Count == 2 ? (_scenario.Window[0], _scenario.Window[1]) : null;

    /// <summary>Folder for this run's settings and saves, so the user's own are never touched.</summary>
    public string DataFolder => Path.Combine(_out, "appdata");

    /// <summary>Reads the game's own numbers (positions, scores, counts) for the expectations.</summary>
    public Func<IReadOnlyDictionary<string, double>> Probe { get; set; } = () => new Dictionary<string, double>();

    /// <summary>Returns a runner when the command line has --playtest, otherwise null.</summary>
    public static PlaytestRunner? FromArgs(string[] args)
    {
        int i = Array.IndexOf(args, "--playtest");
        if (i < 0 || i + 1 >= args.Length) return null;
        int o = Array.IndexOf(args, "--out");
        string outDir = o >= 0 && o + 1 < args.Length ? args[o + 1] : Path.Combine("playtest", "out", Path.GetFileNameWithoutExtension(args[i + 1]));
        return new PlaytestRunner(PlaytestScenario.Load(args[i + 1]), outDir);
    }

    /// <summary>The fixed 1/60 s game time of the current update, so runs repeat exactly.</summary>
    public GameTime Time => new(TimeSpan.FromTicks(Update * TimeSpan.TicksPerSecond / 60), TimeSpan.FromTicks(TimeSpan.TicksPerSecond / 60));

    /// <summary>Keyboard state the scenario holds at this update.</summary>
    public KeyboardState Keyboard() =>
        new(Active().SelectMany(s => s.Keys).Select(k => Enum.Parse<Keys>(k, ignoreCase: true)).Distinct().ToArray());

    /// <summary>Gamepad state the scenario holds at this update (player one).</summary>
    public GamePadState GamePad()
    {
        var steps = Active().ToList();
        var buttons = steps.SelectMany(s => s.Buttons).Select(b => Enum.Parse<Buttons>(b, ignoreCase: true)).Distinct().ToArray();
        var stick = new Vector2(steps.LastOrDefault(s => s.StickX != null)?.StickX ?? 0, steps.LastOrDefault(s => s.StickY != null)?.StickY ?? 0);
        return new GamePadState(stick, Vector2.Zero, 0, 0, buttons);
    }

    /// <summary>Mouse state the scenario holds at this update, in window pixels.</summary>
    public MouseState Mouse()
    {
        var steps = Active().ToList();
        int x = steps.LastOrDefault(s => s.MouseX != null)?.MouseX ?? 0;
        int y = steps.LastOrDefault(s => s.MouseY != null)?.MouseY ?? 0;
        var left = steps.Any(s => s.MouseLeft) ? ButtonState.Pressed : ButtonState.Released;
        return new MouseState(x, y, 0, left, ButtonState.Released, ButtonState.Released, ButtonState.Released, ButtonState.Released);
    }

    /// <summary>Counts one event published on the game's event bus.</summary>
    public void Count(object gameEvent)
    {
        string name = gameEvent.GetType().Name;
        _events[name] = _events.GetValueOrDefault(name) + 1;
        _log.WriteLine($"{Update:D5} event {name} {gameEvent}");
    }

    /// <summary>Writes a line to log.txt, prefixed with the update number.</summary>
    public void Log(string message) => _log.WriteLine($"{Update:D5} {message}");

    /// <summary>Call at the start of Game.Update.</summary>
    public void BeginUpdate() => _clock.Restart();

    /// <summary>Call at the end of Game.Update: checks expectations and schedules captures.</summary>
    public void EndUpdate()
    {
        _updateMs.Add(_clock.Elapsed.TotalMilliseconds);
        Check();
        if (_scenario.Captures.Contains(Update)) _captureAt ??= Update;
        Update++;
    }

    /// <summary>Call at the start of Game.Draw.</summary>
    public void BeginDraw() => _clock.Restart();

    /// <summary>
    /// Call after the frame is drawn and the render target is no longer bound, before Present.
    /// saveWindow, when given and the scenario sets a window size, also saves the whole window.
    /// </summary>
    public void EndDraw(Action<Stream> savePng, Action<Stream>? saveWindow = null)
    {
        _drawMs.Add(_clock.Elapsed.TotalMilliseconds);
        if (_captureAt is not int at) return;
        _captureAt = null;
        Save(savePng, $"capture-{at:D5}.png");
        if (saveWindow != null && Window != null) Save(saveWindow, $"window-{at:D5}.png");
    }

    /// <summary>Records a crash with its stack and a capture of the last frame, then ends the run.</summary>
    public void Crash(Exception error, Action<Stream>? savePng)
    {
        _crash = error.ToString();
        _log.WriteLine($"{Update:D5} CRASH {error}");
        if (savePng != null) Save(savePng, $"crash-{Update:D5}.png");
    }

    /// <summary>Writes report.json and returns the exit code: 0 passed, 1 crashed, 2 broke an expectation.</summary>
    public int Finish()
    {
        foreach (var e in _scenario.Expect.Where(e => e.Event != null && e.AtLeast != null && e.By == null))
            if (_events.GetValueOrDefault(e.Event!) < e.AtLeast) Violate(e, $"{e.Event} happened {_events.GetValueOrDefault(e.Event!)} times, expected at least {e.AtLeast}");
        var report = new
        {
            scenario = _scenario.Name,
            seed = _scenario.Seed,
            updates = Update,
            planned = _scenario.Updates,
            result = _crash != null ? "crash" : _violations.Count > 0 ? "failed" : "passed",
            crash = _crash,
            violations = _violations,
            events = _events,
            captures = _captures,
            staticCaptures = _scenario.StaticCaptures,
            updateMs = Stats(_updateMs),
            drawMs = Stats(_drawMs),
            gcCollections = GC.CollectionCount(0) - _gcAtStart,
            probes = Probe(),
        };
        File.WriteAllText(Path.Combine(_out, "report.json"), JsonSerializer.Serialize(report, new JsonSerializerOptions { WriteIndented = true }));
        _log.Dispose();
        return _crash != null ? 1 : _violations.Count > 0 ? 2 : 0;
    }

    private IEnumerable<InputStep> Active() => _scenario.Input.Where(s => s.Active(Update));

    private void Check()
    {
        var values = Probe();
        foreach (var e in _scenario.Expect)
        {
            if (e.After is int after && Update < after) continue;
            if (e.Until is int until && Update > until) continue;
            if (e.Probe != null)
            {
                if (!values.TryGetValue(e.Probe, out double v))
                {
                    // A probe that exists only in one scene is absent in the others.
                    if (!e.WhenPresent) Violate(e, $"probe {e.Probe} not found");
                    _lastChange.Remove(e.Probe);
                    continue;
                }
                if (e.Min is double min && v < min) Violate(e, $"{e.Probe} = {v:0.###} below {min}");
                if (e.Max is double max && v > max) Violate(e, $"{e.Probe} = {v:0.###} above {max}");
                if (e.ChangesWithin is int within)
                {
                    if (!_lastChange.TryGetValue(e.Probe, out var last) || last.Value != v) _lastChange[e.Probe] = (v, Update);
                    else if (Update - last.Since >= within) Violate(e, $"{e.Probe} stayed {v:0.###} for {within} updates");
                }
            }
            if (e.Event != null)
            {
                int n = _events.GetValueOrDefault(e.Event);
                if (e.AtMost is int most && n > most) Violate(e, $"{e.Event} happened {n} times, expected at most {most}");
                if (e.By is int by && Update == by && e.AtLeast is int least && n < least)
                    Violate(e, $"{e.Event} happened {n} times by update {by}, expected at least {least}");
            }
        }
    }

    // One violation per expectation: the first update shows where to reproduce, repeats add noise.
    private void Violate(Expectation e, string message)
    {
        string key = $"{e.Probe}|{e.Event}|{e.Min}|{e.Max}|{e.ChangesWithin}|{e.AtLeast}|{e.AtMost}|{e.By}";
        if (!_reported.Add(key)) return;
        _violations.Add(new { update = Update, message, note = e.Note });
        _log.WriteLine($"{Update:D5} VIOLATION {message} {e.Note}");
        _captureAt ??= Update;
    }

    private void Save(Action<Stream> savePng, string name)
    {
        try
        {
            using var file = File.Create(Path.Combine(_out, name));
            savePng(file);
            _captures.Add(name);
        }
        catch (Exception error) { _log.WriteLine($"{Update:D5} capture failed {error.Message}"); }
    }

    private static object Stats(List<double> ms)
    {
        if (ms.Count == 0) return new { count = 0 };
        var sorted = ms.OrderBy(x => x).ToArray();
        return new
        {
            count = sorted.Length,
            median = Math.Round(sorted[sorted.Length / 2], 3),
            p95 = Math.Round(sorted[(int)(sorted.Length * 0.95)], 3),
            max = Math.Round(sorted[^1], 3),
            overBudget = sorted.Count(x => x > FrameBudgetMs),
        };
    }
}
#endif
```

## Glue in the Game class

Adapt names to the game; keep every line inside `#if DEBUG`. The runner is created before
`base.Initialize()`, because the window size and the data folder must be set before content
loads; everything that needs the game's services (the bus, the scenes, the probes) comes
after it, because a game made with `create-didactic-monogame` builds its services in
`LoadContent`, which runs inside `base.Initialize()`.

```csharp
#if DEBUG
private PlaytestRunner? _playtest;
#endif

protected override void Initialize()
{
#if DEBUG
    _playtest = PlaytestRunner.FromArgs(Environment.GetCommandLineArgs());
    if (_playtest != null)
    {
        IsFixedTimeStep = false;                        // one Update and one Draw per tick
        _graphics.SynchronizeWithVerticalRetrace = false;
        if (_playtest.Window is (int w, int h))         // e.g. 1920x1080 to check scaling
        {
            _graphics.PreferredBackBufferWidth = w;
            _graphics.PreferredBackBufferHeight = h;
        }
        _graphics.ApplyChanges();
        AppPaths.Override(_playtest.DataFolder);        // the game's own settings/save path helper
    }
#endif
    base.Initialize();                                  // runs LoadContent, which builds the services
#if DEBUG
    if (_playtest != null)
    {
        _bus.SubscribeAll(_playtest.Count);             // add a catch-all subscription if the bus has none
        _playtest.Probe = () => new Dictionary<string, double>
        {
            ["ball.x"] = _match.Ball.Position.X,        // what the scenarios need, nothing else
            ["score.left"] = _match.Score.Left,
        };
        // "boot" is the normal start (language screen, menus); other names jump to a scene,
        // with the scenario's seed and options.
        StartPlaytest(_playtest.Scenario);
    }
#endif
}

protected override void Update(GameTime gameTime)
{
#if DEBUG
    if (_playtest != null)
    {
        if (_playtest.Done) { Environment.ExitCode = _playtest.Finish(); Exit(); return; }
        gameTime = _playtest.Time;
        _playtest.BeginUpdate();
    }
    try
    {
#endif
        // the game's normal update
#if DEBUG
    }
    catch (Exception error) when (_playtest != null) { _playtest.Crash(error, null); }
    if (_playtest != null)
    {
        _playtest.EndUpdate();
        if (!_playtest.DrawNeeded) SuppressDraw();      // drawEvery: skip draws no capture needs
    }
#endif
    base.Update(gameTime);
}

protected override void Draw(GameTime gameTime)
{
#if DEBUG
    _playtest?.BeginDraw();
#endif
    // the game's normal draw into the virtual 1280x720 target, then to the window
#if DEBUG
    _playtest?.EndDraw(stream => _renderer.SaveFramePng(stream), SaveWindowPng);  // after EndFrame
#endif
    base.Draw(gameTime);                                // presents the frame
}

#if DEBUG
// The whole window, letterbox and scaling included, for scenarios that set "window".
private void SaveWindowPng(Stream stream)
{
    var pp = GraphicsDevice.PresentationParameters;
    var data = new Color[pp.BackBufferWidth * pp.BackBufferHeight];
    GraphicsDevice.GetBackBufferData(data);
    using var texture = new Texture2D(GraphicsDevice, pp.BackBufferWidth, pp.BackBufferHeight);
    texture.SetData(data);
    texture.SaveAsPng(stream, pp.BackBufferWidth, pp.BackBufferHeight);
}
#endif
```

Keep the probes the scenarios read after a scene ends (a result screen still answers
`night.boats`), or mark those expectations `whenPresent`, or a scene change reads as a
missing probe.

The input methods return the scripted state first:

```csharp
private KeyboardState ReadKeyboard()
{
#if DEBUG
    if (_playtest != null) return _playtest.Keyboard();
#endif
    return Keyboard.GetState();
}
```

The scripted mouse is in window pixels, as `Mouse.GetState()` is, so the game's own
conversion to the virtual screen is exercised. With the default 1280x720 window both are
the same.

## Scenario format

`playtest/scenarios/<name>.json`; comments are allowed.

```jsonc
{
  "name": "ball-top-speed-right-wall",
  "seed": 7,
  "start": "match",                 // "boot" or a scene name StartPlaytest knows
  "options": { "stage": 1 },        // read by StartPlaytest
  "updates": 900,                   // 15 s of game time
  "drawEvery": 10,                  // draw 1 frame in 10 (captures are always drawn); default 1
  "window": [1920, 1080],           // optional: window size; captures add window-<update>.png
  "staticCaptures": [899],          // captures that may equal the previous one (pause, result)
  "input": [
    { "from": 0, "to": 600, "keys": ["Right", "Space"] },   // held
    { "at": 650, "keys": ["Escape"] },                     // one update
    { "from": 700, "to": 720, "buttons": ["A"], "stickX": 1.0 },
    { "at": 800, "mouseX": 640, "mouseY": 360, "mouseLeft": true }
  ],
  "captures": [0, 300, 600, 899],
  "expect": [
    { "probe": "ball.x", "min": 0, "max": 1280, "note": "the ball never leaves the table" },
    { "probe": "player.x", "changesWithin": 120, "after": 60, "until": 600, "note": "never stuck while playing" },
    { "probe": "menu.index", "whenPresent": true, "min": 0, "max": 3, "note": "only checked while the menu exists" },
    { "event": "GoalScored", "atLeast": 1, "by": 900 },
    { "event": "WallHit", "atMost": 500, "note": "no bouncing loop" }
  ]
}
```

- Key names are `Microsoft.Xna.Framework.Input.Keys` names; buttons are `Buttons` names.
- A key held in consecutive updates is held, not pressed again. To press twice, leave one
  update between the steps, because menus react to the press edge.
- Every expectation reports its first failure once, with the update number, and adds a
  capture of that frame.
- `atLeast` without `by` is checked at the end.
- `after` and `until` limit an expectation to a span of updates; use them for values that stop
  changing by design (a clock at dawn, a beam at its limit) and for scene changes.
- A probe that is missing is a violation, unless the expectation says `whenPresent`.
- Frame times count only drawn frames, so compare draw times between runs with the same
  `drawEvery`.

## Running

Build once, then run each scenario with `--no-build`:

```sh
dotnet build src/<Game> -c Debug
# Linux, no display needed:
xvfb-run -a -s "-screen 0 1280x720x24" dotnet run --project src/<Game> -c Debug --no-build -- --playtest playtest/scenarios/<name>.json --out playtest/out/<name>
# Windows and macOS: the same command without xvfb-run; a window opens and closes.
python scripts/playtest.py summarize playtest/out
```

The game exits with 0 passed, 1 crashed, 2 broke an expectation, but `xvfb-run` can replace
that code with its own (5 when it fails to clean up its temporary files), so read the result
from `report.json`, as `playtest.py` does, never from the exit code. Each output folder holds
`report.json`, `log.txt` (events, violations, crash stack) and the captures
`capture-<update>.png`, `window-<update>.png` and `crash-<update>.png`. Add `playtest/out/` to `.gitignore`; keep
the scenarios in the repository, because they are regression tests.

If `dotnet run` fails with "No suitable graphics device" or an SDL video error, install or
start a display (`xvfb-run`, Mesa) once; if that is not possible, follow "Without a display"
in the skill.

## Without a display: the same scenarios against Core

`Core/` never references MonoGame, so a test can replay a scenario through the commands the
controllers would return. Map keys to commands the same way the keyboard controller does
(reuse its mapping method if it has one), step the rules with dt = 1/60 and check the same
probe ranges and events:

```csharp
[Theory]
[MemberData(nameof(Scenarios))]
public void Scenario_keeps_its_expectations(string path)
{
    var scenario = ScenarioFile.Load(path);          // the same JSON, read by a test-side copy
    var match = Match.Create(scenario.Seed, scenario.Options);
    var events = new EventCounter(match.Events);
    for (int update = 0; update < scenario.Updates; update++)
    {
        match.Step(KeyboardMap.ToCommand(scenario.KeysAt(update)), 1f / 60f);
        ScenarioChecks.Assert(scenario, update, match.Probe(), events);
    }
}
```

This finds rule and collision bugs only; menus, rendering and input mapping need the
running game.
