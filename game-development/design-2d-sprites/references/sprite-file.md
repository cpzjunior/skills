# Sprite file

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

A complete example is in the skill's `examples/detective.json`.
