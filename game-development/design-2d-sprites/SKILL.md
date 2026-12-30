---
name: design-2d-sprites
description: Design and draw original 2D pixel-art sprites and animations as text grids rendered to PNG, with sizes and frame counts inferred from the game or platform instead of asked, and with an illustrator's craft (fixed light, 3-tone ramps, selective outline, gesture in 3/4 view), an approved base frame per character before any animation, and one palette and one ground line for a whole cast. Use when the user wants a character, enemy, item or tile sprite, a sprite sheet or an animation, even when they describe it only by referencing an existing character ("a gothic fairy like Tinker Bell").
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
   confirmation before drawing. When the game has more than one sprite, or will, set up the
   game palette, its style sheet and the roles first, with [references/cast.md](references/cast.md).
   Fill the sheet's `Techniques` with names from [references/glossary.md](references/glossary.md).
   When the user asks for an effect in words ("metallic", "a heavy hit", "glowing") or in 3D
   terms (normal map, shadow map, volumetric light), translate it there to the 2D technique and
   say whether the sprite paints it or the game renders it with a shader or code.
3. **Draw the base frame in the illustrator's order** from [references/craft.md](references/craft.md):
   silhouette and line of action first, in 3/4 view; then values; then color, with one fixed
   light, a 3-tone ramp per material and an outline from each material's darkest tone; then
   the techniques the sheet names, each placed as glossary.md describes.
4. **Render and look.** Run `python scripts/sprites.py render <file> --out <dir>` and open the
   scaled sheet, the silhouette and the gray view. Check the list in "Review" and the
   warnings. Fix and render again, at most 3 rounds; then show the result and say what still
   looks off.
5. **Approve the base frame.** Show the base frame at the game's scale over the three
   backgrounds (`_display_x<N>.png`), with the silhouette and the gray view, and, when other
   sprites of the game exist, the `lineup` beside them (cast.md). Wait for the user's yes before
   any animation: every frame is built from this one, so a change to the face, the build or the
   colors after this point is redone in every frame. Inside a pipeline whose plan is already
   approved (such as `refine-art-monogame`), add no stop: line up all the base frames, fix what
   the lineup shows, and put the lineup in that pipeline's report.
6. **Build the frames from parts.** At any size, write a small script that defines the parts
   (head, body, arm, legs, loose parts such as a scarf or cape) once, places them with an
   offset per frame and writes the frames into the JSON. Change only what moves, and follow
   the animation rules in craft.md (key poses, bob of one pixel, loose parts one frame late) and
   the animation terms the sheet names (glossary.md: ease, arcs, smear, impact frame).
   Render the whole sheet and review again, with the onion view for the spacing of the motion.
   Give each animation an fps that divides 60, or `ticks` per frame to hold the key poses
   longer, and a `loop` (sizing.md). Editing every frame by hand drifts: one run's
   derived frames ended up 1 px off the base.
7. **Deliver** the JSON source, the build script, the PNGs, the sheet and the character sheet.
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
  "role": "hero",
  "game_palette": "../palette.json",
  "animations": {
    "idle": {"fps": 2, "frames": [["....oooo....", "..."]]},
    "walk": {"fps": 10, "loop": "cycle", "frames": []},
    "hit": {"ticks": [4, 12, 6], "loop": "once", "frames": []},
    "jump": {"fps": 10, "airborne": true, "frames": []}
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
- **`role`:** `hero`, `mob`, `boss` or `npc`; `lineup` compares the heights by it (cast.md).
- **`light`:** `top-left` (the default) or `top-right`, the side the light comes from.
- **`game_palette`:** the path, relative to the sprite file, of the palette every sprite of the
  game shares (cast.md). `check --palette <file>` gives it from the command line instead.
- **`fps` or `ticks`:** `ticks` lists how many 60 Hz game updates each frame stays on screen,
  one number per frame, and replaces `fps`. The game reads them as they are.
- **`loop`:** `cycle` (the default), `pingpong` or `once`.

A complete example is in `examples/detective.json`.

`python scripts/sprites.py check <file>` validates the file without rendering. Errors stop
the render. Warnings must be fixed or explained to the user: more than 16 colors, colors
outside the game palette, no materials, an outline that is all one near-black color, an fps
that does not divide 60, a loop whose last frame jumps back to the first; and, except for
`kind: effect`, noisy or detached single pixels, pixels that double a line, an outline left
open on the side away from the light; a frame identical to the previous one; and, only for
`kind: character`, a material showing fewer than 3 tones, a first frame that is a mirror image
of itself, a frame nearly identical to the previous one, a last frame that repeats the first,
feet that move. Quote each warning as the script printed it; never say the check passed when
it printed one.

## Sheet layout

`render` writes one PNG per frame at 1x and six sheets: `<name>_sheet.png` (1x); at the
chosen scale `_sheet_x8`, `_silhouette_x8`, `_gray_x8` and `_onion_x8` (each frame over a
tinted ghost of the one before it); and `_display_x2` at the game's own scale
(`--display-scale`), over the game's background, a light and a dark one, top to bottom. The
last two are for review, not for the game. Each sheet has one row per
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
- **Contrast and real size:** in `_display_x<N>`, the sprite reads at the size the player sees,
  over the game's background (`--background`), a light and a dark one.
- **Motion:** in the onion view, the moving parts travel a similar distance from frame to
  frame, and the last frame leads into the first.
- **Cast:** in the `lineup`, every sprite stands on one ground line and looks like part of the
  same game: the same light, outline and pixel size, a mob no taller than the hero (cast.md).
- **Consistency:** head size, eyes and colors stay the same across frames; only moving
  parts change.
- **Named defects:** name each problem with its term from glossary.md (pillow shading, banding,
  jaggies, halo, tangent, muddy color) and fix it, so the fix is the known one.
- **Originality:** nothing that identifies a character from another work (see the sheet).

## Limits

- Text grids work well up to about 48x48. For bigger sprites, compose more and smaller parts,
  or draw at half size and show at 2x.
- The script checks what can be counted. Whether the result looks professional is judged by
  looking; say honestly what still looks off after the 3 rounds.
- If the agent cannot open images, say that the visual review is left to the user and send
  the scaled sheet, the silhouette and the gray view.

## Origin of some ideas

The approved base frame, the cast lineup with one game palette, the review at the real scale
over several backgrounds with an onion view, the doubled-line and loop checks and the timing
in 60 Hz ticks adapt ideas from Agent Sprite Forge
(https://github.com/0x0funky/agent-sprite-forge, MIT). They are written here from scratch:
no text or code was copied.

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
