# Applying art in MonoGame

How the approved art goes into a MonoGame DesktopGL game with a 1280x720 virtual screen, as
built by `create-didactic-monogame`. Paths are relative to `src/<Game>/`.

## Textures through the Content Pipeline

Put the PNGs from `design-2d-sprites` under `Content/Sprites/` and add each to
`Content/Content.mgcb`:

```
#begin Sprites/hero_sheet.png
/importer:TextureImporter
/processor:TextureProcessor
/processorParam:ColorKeyEnabled=False
/processorParam:GenerateMipmaps=False
/processorParam:PremultiplyAlpha=True
/processorParam:ResizeToPowerOfTwo=False
/processorParam:TextureFormat=Color
/build:Sprites/hero_sheet.png
```

`ColorKeyEnabled=False`, because the default turns magenta pixels transparent; no mipmaps,
because pixel art is never drawn smaller; `Color` format, because compression changes the
palette. Load once in `LoadContent` with `Content.Load<Texture2D>("Sprites/hero_sheet")`.

The 1x sheet of design-2d-sprites has a 1 px gap after each cell: the frame in row `r`,
column `c` is `new Rectangle(c * (w + 1), r * (h + 1), w, h)`. Keep these rectangles in one
place (a small `SpriteSheet` class or a table in `Rendering/`), with each frame's duration
from the sprite JSON: its `ticks` when the animation has them, which count `Update` calls at
the fixed 60 Hz step, or else `60 / fps` updates, and the animation's `loop` (`cycle`,
`pingpong` or `once`). Count updates in `Update`, not elapsed milliseconds, so every frame
stays on screen for whole updates.

## Drawing pixel art

- `spriteBatch.Begin(samplerState: SamplerState.PointClamp)` for every batch that draws
  sprites, pixel fonts or the virtual screen, because `LinearClamp` (the default) blurs them.
- Draw at an integer scale (`scale: 3f`) and at integer positions
  (`Vector2.Round(position)`), or sprites shimmer as they move.
- Use the sprite's pivot as `origin`, and the mirrored pivot (`width - 1 - x`) with
  `SpriteEffects.FlipHorizontally`, so the sprite does not slide when it turns.
- Size sprites from the rules: a collider of 40 px drawn at 2x needs a 20 px sprite. Measure
  the sprite's opaque body, not its cell: a rock drawn smaller than its cell leaves a collider
  that hits before the player sees contact. Do not change a collider to fit a sprite.

## The virtual screen

The game draws into a 1280x720 `RenderTarget2D` and scales it to the window with
letterboxing. With point sampling, a window of 1920x1080 (scale 1.5) shows uneven pixels;
with linear sampling it blurs them slightly. Choose in the plan:

- **Integer scale only**: largest integer scale that fits, wider bars. Sharpest; at 1366x768
  the game shows at 1x with bars.
- **Point sampling at any scale**: fills the window; some pixel columns are doubled.
- **Linear only when the scale is not an integer**: smooth at any size, sharp at 720p and
  1440p.

Show the user captures at 1280x720 and 1920x1080 of the chosen option: a playtest scenario
with `"window": [1920, 1080]` saves `window-<update>.png` with the letterbox and the scaling
(see playtest-monogame's harness).

## Fonts

- Use a font under the SIL Open Font License (Google Fonts lists the license on each
  family), saved in `Content/Fonts/` with its `OFL.txt`, and credited in the README.
- Build one `.spritefont` per size the UI uses (body, title, small), with `<Size>` at the
  font's native pixel size or a multiple of it for pixel fonts, `<UseKerning>` as the font
  needs and the Latin-1 range (32-255) the didactic games require. Scaling one SpriteFont
  blurs or blocks it.
- Measure the longest translation with `MeasureString` and wrap or step down to a smaller
  built size.

## Palette in code

Keep the approved palette in one static class (`Rendering/Palette.cs`) with named colors
from the ramps, with the same names and values as the game palette file `art/palette.json`
that the sprites check against, and build the themes from it. Search for leftover `Color.<Name>` and
`new Color(` in `Scenes/`, `UI/` and `Rendering/` and replace them, because a single default
color left in a menu undoes the palette. Two stay: `Color.White` as the neutral tint of
`SpriteBatch.Draw`, and `Color.Black` for the letterbox bars outside the virtual screen.

## UI frames

Draw panels and buttons as 9-slice textures in the palette (corners fixed, edges and middle
stretched at an integer scale) instead of filled rectangles. One frame texture with states
(normal, focused, pressed) on one sheet keeps the UI consistent.
