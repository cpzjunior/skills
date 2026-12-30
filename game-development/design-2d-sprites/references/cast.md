# A coherent cast

Sprites drawn one at a time drift apart: each gets its own reds, its own outline and its own
idea of how tall a person is, and the game looks assembled from different packs. Settle the
shared parts once, before the second sprite, and check every new sprite against the others.

## The game palette

Keep one palette file for the whole game, and draw every sprite, tile and UI piece from it.

```json
{"name": "harbor", "colors": {"ink": "#1d1726", "rust": "#7e2236", "flame": "#d8503f", "sand": "#e0c07e"}}
```

A plain list of `"#rrggbb"` works too. The named form matches a `Palette.cs` with named
colors, so the code and the art use the same names.

- Build it from ramps: 3 tones per material, shared where they can be (the darkest tone of
  the hat can be the shoes), 16 to 32 colors for a whole small game.
- Point every sprite at it with `"game_palette": "<path relative to the sprite file>"`. The
  check then lists each color the sprite uses that is not in the file. Take the nearest
  color of the palette, or add the new color to the file for every sprite, never for one.
- When the game already has an approved palette (`refine-art-monogame`), that is the file;
  do not make a second one.

## The game style sheet

Write the techniques the whole game uses once, in the palette file's `"style"` list, one line
each, with the names from [glossary.md](glossary.md#the-game-style-sheet): the key light, the
outline, anti-aliasing, dithering, which effects are painted and which the game renders. The
check ignores the list; it is for the agent. Copy it into each sprite's `Techniques` field
(character-sheet.md), so every sprite follows the same choices, and add only what is the
sprite's own.

```json
{"name": "harbor", "style": ["key light: top-left", "outline: selout, lighter on the lit side",
 "dithering: effects and transparency only", "dynamic light: none"], "colors": {"ink": "#1d1726"}}
```

## Roles and heights

Give each sprite a `role`: `hero`, `mob`, `boss` or `npc`. The rules on heights are in
[sizing.md](sizing.md#heights-across-a-cast).

## The lineup

```text
python scripts/sprites.py lineup hero.json rat.json king.json --out art/lineup.png --scale 2 --background "#2b2a33"
```

`lineup` draws the first frame of each sprite's `idle` (or its first animation, or the one
named in `--animation`), side by side, with every pivot on one ground row and a ground line
under it, at the scale the game draws them and over the game's background. It prints each
sprite's role and visible height, and warns when a mob is taller than the hero, when a boss
is under 1.5 times the hero, or when the sprites name different game palettes.

Run it after each new base frame and show it with the approval of that frame. Look for:

- **One light and one outline:** the light comes from the same side and every sprite uses
  the same kind of outline (by material, lighter where light hits).
- **One pixel size:** all are drawn at 1x and shown at the same whole scale. A sprite drawn
  at double size and shown at 1x has finer pixels and looks pasted in.
- **One style, own builds:** the same kind of eyes, the same detail per pixel, each with its
  own proportions in heads.
- **Distinct silhouettes:** in the silhouette views, the player tells the hero from each enemy
  at a glance, and enemies from each other.
- **Contrast with the ground:** every sprite reads over the background in the lineup.
