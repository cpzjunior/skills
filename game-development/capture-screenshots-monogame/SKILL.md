---
name: capture-screenshots-monogame
description: Capture PNG screenshots of any screen of a MonoGame (C#/.NET) game from the command line and inspect them. Use to check or fix layout, text, colors or art, or to produce images for a README.
---

# Capture screenshots of a MonoGame game

An agent that draws a screen without seeing it is guessing. Add a debug-only capture mode
to the game, look at the PNG, fix and capture again.

```bash
dotnet run --project src/<Game> -- --screenshot options --lang de --frames 60 --out shots/options-de.png
```

## Add the capture mode

Reuse it if the game already has one. Otherwise:

1. Parse the arguments in `Program.cs` inside `#if DEBUG`, so release builds never have it.
2. Keep a catalog of scene names and factories (`Dictionary<string, Func<IScene>>`) with
   prepared data for screens that need it (a result, a bracket, a full shop). An unknown
   name sets a non-zero exit code and lists the valid ones.
3. Isolate the run: point saves to a temporary folder so the player's files are never read
   or overwritten, set the volume to 0 and tolerate a missing audio device.
4. Make it repeatable: use a fixed seed for every `Random`, ignore the real keyboard, mouse
   and gamepad, and step the scene yourself instead of waiting for real time.
5. Draw once, save and call `Exit()`.

```csharp
// Update: advance exact frames, then let Draw run once.
for (var i = 0; i < capture.Frames; i++)
{
    scenes.Update(1f / 60f);
}

// Draw: after the scene is in the render target.
GraphicsDevice.SetRenderTarget(null);
Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(capture.Out))!);
using (var file = File.Create(capture.Out))
{
    target.SaveAsPng(file, target.Width, target.Height);
}

Exit();
```

- If the game draws to a virtual screen (`RenderTarget2D`), save that target. If it draws
  straight to the back buffer, draw the scene into a `RenderTarget2D` during the capture.
- Unset the target before saving: a target that is still active cannot be read.
- Clear the target with an opaque color, or the PNG gets transparent areas.
- For 3D, create the target with a depth format such as `DepthFormat.Depth24`.
- For gameplay, drive the scene with scripted commands or the CPU controller; without
  input the player may lose before the chosen frame.

MonoGame still opens a window for a moment. On Linux without a display, use
`xvfb-run -a dotnet run ...`.

## Inspect

Delete the old PNG first and confirm that a new one exists; otherwise you may review a
stale image. Open it and check:

- text cut off, overflowing its button or overlapping something;
- missing glyphs and translation keys shown instead of text;
- contrast, alignment, margins and elements outside the screen;
- the selected item and the state the screen should show.

Fix, capture again and compare. Say which screens and languages you looked at.

## Spend few tokens

Every image costs tokens to read.

- Capture only the screens you changed.
- Start with the language that has the longest texts; check others only if it fails or
  uses different characters.
- Capture one frame per state, not a sequence, unless the problem is the animation.

## Limits

- Output can vary between graphics drivers: use it for looking, not for exact pixel
  comparison between machines.
- A screenshot does not prove input, timing, sound or feel. Those need a playtest.
- Add the output folder to `.gitignore`; commit only images used by the docs.
