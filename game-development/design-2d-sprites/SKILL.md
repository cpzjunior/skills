---
name: design-2d-sprites
description: Design and draw original 2D pixel-art sprites and animations as text grids rendered to PNG, with sizes and frame counts inferred from the game or platform instead of asked. Use when the user wants a character, enemy, item or tile sprite, a sprite sheet or an animation, even when they describe it only by referencing an existing character ("a gothic fairy like Tinker Bell").
---

# Design 2D sprites

Agents draw sprites badly because they write coordinates blind and never look at the
result. This skill fixes three things: it infers size and frames instead of asking numbers
the user cannot answer, it pins the character down in a short sheet before drawing, and it
draws each frame as a text grid that a script renders, so the agent can look at the image
and correct it.

Talk in the user's language.

## Workflow

1. **Infer the format.** Follow [references/sizing.md](references/sizing.md): read the game's
   virtual resolution, grid and mechanics when there is a game; otherwise ask only the
   platform (PC, mobile, web, handheld) and the screen resolution. Show one table with the
   proposed sprite size, animations and frames per animation, and let the user confirm or
   change it.
2. **Write the character sheet** with [references/character-sheet.md](references/character-sheet.md).
   When the user references an existing character, translate it as that file says and show
   the translated sheet for confirmation before drawing.
3. **Draw the base frame** as a text grid in the sprite JSON (format below). Silhouette
   first with the outline color, then fills, then 1 or 2 highlights.
4. **Render and look.** Run `python scripts/sprites.py render <file> --out <dir>` and open the
   scaled sheet. Check the list in "Review". Fix and render again, at most 3 rounds; then
   show the result and say what still looks off.
5. **Derive the other frames** from the approved base frame by changing only what moves.
   Render the whole sheet and review again.
6. **Deliver** the JSON source, the PNGs, the sheet and the character sheet. For a game,
   say where the files go and how the engine loads them (for MonoGame, a `Texture2D`
   loaded through the content pipeline or `Texture2D.FromStream`, with point sampling).

## Sprite file

```json
{
  "name": "detective",
  "size": [12, 16],
  "pivot": [6, 15],
  "palette": {".": "transparent", "o": "#1b1b24", "s": "#e8b48a"},
  "animations": {
    "idle": {"fps": 2, "frames": [["....oooo....", "..."]]},
    "jump": {"fps": 8, "airborne": true, "frames": []}
  }
}
```

One character per color, `.` is transparent, every row has the same width. `pivot` is the
point between the feet that the game places on the ground. `airborne` allows the feet to
leave the baseline. A complete example is in `examples/detective.json`.

`python scripts/sprites.py check <file>` validates the file without rendering. Errors stop
the render; warnings (too many colors, feet that move, identical frames) must be fixed or
explained.

## Review

- **Silhouette at 1x:** filled in one color, the character is still recognizable and its
  pose reads. Most failures show here first.
- **Baseline:** the feet stay on the same row in every grounded frame.
- **Palette:** 8 colors or fewer, one dark outline, no near-duplicates.
- **Contrast:** the sprite reads over the game's background color (`--background`).
- **Consistency:** head size, eyes and colors stay the same across frames; only moving
  parts change.
- **Originality:** nothing that identifies a character from another work (see the sheet).

## Limits

- Text grids work well up to about 48x48. For bigger sprites, compose from parts (head,
  body, legs) drawn separately and merged in the JSON.
- If the agent cannot open images, say that the visual review is left to the user and send
  the scaled sheet.

## Improving this skill

At the end of a task, propose new entries for a `Lessons learned` section: problems that cost
a fix and could happen again, one line each with the reason. Skip what the skill already
says. Add them to this file only after the user approves.
