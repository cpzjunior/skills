---
name: design-2d-sprites
description: Design and draw original 2D pixel-art sprites and animations as text grids rendered to PNG, with sizes and frame counts inferred from the game or platform instead of asked, and with an illustrator's craft (fixed light, 3-tone ramps, selective outline, gesture in 3/4 view). Use when the user wants a character, enemy, item or tile sprite, a sprite sheet or an animation, even when they describe it only by referencing an existing character ("a gothic fairy like Tinker Bell").
---

# Design 2D sprites

Agents draw sprites badly because they write coordinates blind, never look at the result and
draw like a child: front view, flat colors, black outline around everything. This skill fixes
that: it infers size and frames instead of asking numbers the user cannot answer, pins the
character and its style down in a short sheet, applies named illustrator techniques, and
draws each frame as a text grid that a script renders and checks, so the agent can look at
the image and correct it.

Talk in the user's language.

## Workflow

1. **Infer the format.** Follow [references/sizing.md](references/sizing.md): read the game's
   virtual resolution, grid and mechanics when there is a game; otherwise ask only the
   platform (PC, mobile, web, handheld) and the screen resolution. Show one table with the
   proposed sprite size, animations and frames per animation, and let the user confirm or
   change it. Inside a pipeline that already approved an art plan (such as
   `refine-art-monogame`), that approval is the confirmation for what it settled: do not ask
   again about the sizes or the style it fixed, say which approved plan they come from, and
   ask only what it left open.
2. **Write the character sheet** with [references/character-sheet.md](references/character-sheet.md),
   including the style question (skipped when an approved art plan fixed the style, as in
   step 1), in the same message as the table. When the user references
   an existing character, translate it as that file says and show the translated sheet for
   confirmation before drawing.
3. **Draw the base frame in the illustrator's order** from [references/craft.md](references/craft.md):
   silhouette and line of action first, in 3/4 view; then values; then color, with one fixed
   light, a 3-tone ramp per material and an outline from each material's darkest tone.
4. **Render and look.** Run `python scripts/sprites.py render <file> --out <dir>` and open the
   scaled sheet, the silhouette and the gray view. Check the list in "Review" and the
   warnings. Fix and render again, at most 3 rounds; then show the result and say what still
   looks off.
5. **Build the frames from parts.** At any size, write a small script that defines the parts
   (head, body, arm, legs, loose parts such as a scarf or cape) once, places them with an
   offset per frame and writes the frames into the JSON. Change only what moves, and follow
   the animation rules in craft.md (key poses, bob of one pixel, loose parts one frame late).
   Render the whole sheet and review again. Editing every frame by hand drifts: one run's
   derived frames ended up 1 px off the base.
6. **Deliver** the JSON source, the build script, the PNGs, the sheet and the character sheet.
   Say how the sheet is laid out (next section). For a game, say where the files go and how
   the engine loads them, and check how it draws: if it uses linear filtering (in MonoGame,
   `SamplerState.LinearClamp` or no sampler in `SpriteBatch.Begin`), tell the user to switch
   to point sampling (`SamplerState.PointClamp`), because linear filtering blurs pixel art at
   any scale.

## Sprite file

```json
{
  "name": "detective",
  "kind": "character",
  "size": [20, 24],
  "pivot": [11, 23],
  "facing": "right",
  "palette": {".": "transparent", "o": "#4e3030", "d": "#86584a", "e": "#b88a56", "f": "#e0c07e"},
  "materials": {"coat": "odef"},
  "animations": {
    "idle": {"fps": 2, "frames": [["....oooo....", "..."]]},
    "jump": {"fps": 8, "airborne": true, "frames": []}
  }
}
```

- **`kind`:** `character` (the default), `object`, `ui` or `effect`. Mark a boat, a tile or a
  prop as `object`, an icon or a panel as `ui`, and a splash or a spark as `effect`, because the character checks
  (baseline, symmetry, nearly identical frames, tones per material) fire on them without
  meaning anything. An `effect` also skips the detached and noisy pixel checks, because its
  loose drops or sparks are the drawing. Leave it out or use `character` for anything with a
  body, so those checks stay on.
- **Grid:** one character per color, `.` is transparent, every row has the same width.
- **`pivot`:** the index of the pixel between the feet that the game places on the ground,
  counted from 0 at the top left. Mirroring moves it: in the mirrored frame it is at
  `width - 1 - x`.
- **`facing`:** the way the drawn frames look, `right` or `left`. The game mirrors the frames
  for the other way and must use the mirrored pivot, or the sprite slides sideways at every
  turn. `python scripts/sprites.py pivot <file> --scale 2` prints the draw offset for both
  facings.
- **`materials`:** each main material's ramp from dark to light (3 tones, the darkest may be
  its outline). Tones may be shared between ramps.
- **`airborne`:** allows the feet to leave the baseline; only `kind: character` checks it.

A complete example is in `examples/detective.json`.

`python scripts/sprites.py check <file>` validates the file without rendering. Errors stop
the render. Warnings must be fixed or explained to the user: more than 16 colors, no
materials, an outline that is all one near-black color, noisy or detached single pixels
(except for `kind: effect`), a frame identical to the previous one; and, only for `kind: character`, a material showing
fewer than 3 tones, a first frame that is a mirror image of itself, a frame nearly identical
to the previous one, feet that move.

## Sheet layout

`render` writes one PNG per frame at 1x and four sheets: `<name>_sheet.png` (1x), and at the
chosen scale `_sheet_x8`, `_silhouette_x8` and `_gray_x8`. Each sheet has one row per
animation, in the JSON's order, and one column per frame. The 1x sheet has a 1 px transparent
gap after every cell: the frame in row `r`, column `c` starts at `(c * (width + 1), r * (height + 1))`
and is `width` x `height`. Tell the user this, because most importers assume cells without a
gap; for an engine that slices a grid, give it the cell size `width + 1` by `height + 1`, or
load the per-frame PNGs.

## Review

- **Silhouette view:** the character is recognizable and its pose reads; in a walk, the legs
  and arms change the shape, not only the colors inside it. Most failures show here first.
- **Gray view:** face, clothes and accessories separate by value; the check warns about
  touching materials whose base tones are close in brightness and hue.
- **Face and hands:** at 1x the eyes sit on the middle line or below, the mouth is in the
  skin's shadow tone, and each hand is wider than the wrist with a shape that shows the
  action (fist, open, relaxed); compare with the 32 px example in craft.md.
- **Craft:** one light direction in every frame, 3 tones per material, outline by material,
  3/4 view with a line of action, no orphan pixels (craft.md).
- **Baseline:** the feet stay on the same row in every grounded frame.
- **Contrast:** the sprite reads over the game's background color (`--background`).
- **Consistency:** head size, eyes and colors stay the same across frames; only moving
  parts change.
- **Originality:** nothing that identifies a character from another work (see the sheet).

## Limits

- Text grids work well up to about 48x48. For bigger sprites, compose more and smaller parts,
  or draw at half size and show at 2x.
- The script checks what can be counted. Whether the result looks professional is judged by
  looking; say honestly what still looks off after the 3 rounds.
- If the agent cannot open images, say that the visual review is left to the user and send
  the scaled sheet, the silhouette and the gray view.

## Lessons learned

- Render the silhouette and compare it across frames, because one sprite passed review as a single block whose pose did not read.
- Treat `pivot` as a pixel index and mirror it as `width - 1 - x`, because a delivered flip offset was 2 px off and made the sprite jump when turning.
- Build frames from shared parts placed by a script once an animation has more than 4 frames, because all three runs did it and one run's derived frames still drifted 1 px from the base.
- Say how the sheet is laid out (cell size, gap, row order), because every run had to explain the 1 px gap to the engine.
- Keep the reference example and the test prompt different, because the test agent copied the example and the translation step went untested.
- Draw each part by hand as a grid and let the script only place it, because one run computed the shading with a formula, got banded volume and needed 5 rounds.
- Warn when consecutive frames differ by only a few pixels, because `craft.md` promised that check and fleeing frames that barely changed passed without a warning.

## Improving this skill

At the end of a task, propose new entries for the `Lessons learned` section: problems that
cost a fix and could happen again, one line each with the reason. Skip what the skill already
says. Add them to this file only after the user approves.

When a problem comes back after a lesson already covers it, propose a check in a script or a
test instead of rewording the lesson, because a second miss shows the text is not enough; say
so when no check can catch it. For each approved lesson, check whether it also applies to the
other skills of this domain (the table in `../SKILL.md`) and propose it there too, or say in
one line why it does not.
