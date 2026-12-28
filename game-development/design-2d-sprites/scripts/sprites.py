"""Validate and render text-grid sprites. Standard library only.

Usage:
  python sprites.py check sprite.json
  python sprites.py check sprite.json [--palette game-palette.json]
  python sprites.py render sprite.json --out DIR [--scale 8] [--display-scale 2] [--background #3a3a3a]
  python sprites.py pivot sprite.json [--scale 2]
  python sprites.py lineup hero.json enemy.json ... --out lineup.png [--scale 2] [--background #3a3a3a]

A sprite file holds a palette (one character per color, "." is transparent) and
animations, each a list of frames, each frame a list of strings of equal width.
Optional keys: "pivot" (pixel index [x, y] the game places on the ground), "facing"
("right" or "left", the way the drawn frames look), "materials" (name -> palette keys
from dark to light, one ramp per material) and "kind" ("character", "object", "ui" or
"effect"; the character warnings apply only to "character", the default when it is missing,
and the detached and noisy pixel warnings do not apply to "effect", whose loose drops are the drawing).
More optional keys: "role" ("hero", "mob", "boss" or "npc", compared by lineup), "light"
("top-left" or "top-right"), "game_palette" (path, relative to the sprite file, of the palette
every sprite of the game shares) and, per animation, "loop" ("cycle", "pingpong" or "once") and
"ticks" (how many 60 Hz game updates each frame stays on screen, one number per frame).
"""

import argparse
import colorsys
import json
import math
import struct
import sys
import zlib
from pathlib import Path

TRANSPARENT = "."
MAX_COLORS = 16
MIN_TONES = 3
ORPHAN_LIMIT = 2            # noisy specks allowed per frame before warning
DOT_NEIGHBORS = 5           # same-color neighbors that make an isolated pixel a deliberate dot
SYMMETRY_LIMIT = 0.8        # share of cells equal to their mirror that reads as a stiff front pose
NEAR_BLACK = 0.12           # relative luminance under which a neutral color counts as black
OUTLINE_SHARE = 0.9         # share of outline cells in one color that makes the outline uniform
NEAR_SAME = 0.03            # share of changed pixels under which a frame repeats the one before it
CLOSE_LUMINANCE = 0.10      # luminance gap under which two touching materials' base tones read alike
CLOSE_HUE = 30              # hue gap in degrees under which the same two tones also share a color
GRAY_SATURATION = 0.15      # saturation under which a tone has no hue to tell it apart
KINDS = ("character", "object", "ui", "effect")
ROLES = ("hero", "mob", "boss", "npc")
LOOPS = ("cycle", "pingpong", "once")
LIGHTS = ("top-left", "top-right")
UPDATE_RATE = 60            # MonoGame's fixed time step: Update runs 60 times per second
SHADOW_OPEN_SHARE = 0.10    # share of shadow-side edge pixels in a ramp's lightest tone that opens the outline
SEAM_MIN_JUMP = 1.0         # pixels the body's center may move at the loop's wrap before it can pop
SEAM_FACTOR = 2.0           # how many times the largest step between frames the wrap may move
BOSS_MIN = 1.5              # a boss at least this many times the hero's height reads as a boss
LIGHT_BACKGROUND = (230, 230, 230, 255)
DARK_BACKGROUND = (16, 16, 16, 255)
ONION_TINT = (255, 64, 96)
ONION_STRENGTH = 0.45       # how much of the tint the previous frame's ghost takes over the background
SILHOUETTE = (16, 16, 16, 255)
SILHOUETTE_BACKGROUND = (220, 220, 220, 255)


class SpriteError(Exception):
    """Raised when a sprite file breaks a rule that makes it unusable."""


def parse_color(value):
    """Turn '#rrggbb' into an (r, g, b, a) tuple; 'transparent' into alpha 0."""
    if value == "transparent":
        return (0, 0, 0, 0)
    if not (isinstance(value, str) and len(value) == 7 and value[0] == "#"):
        raise SpriteError(f"color {value!r} is not #rrggbb")
    try:
        return tuple(int(value[i:i + 2], 16) for i in (1, 3, 5)) + (255,)
    except ValueError as exc:
        raise SpriteError(f"color {value!r} is not #rrggbb") from exc


def luminance(color):
    """Relative luminance (0 to 1) of an RGBA tuple, Rec. 709 weights on gamma values."""
    r, g, b = color[:3]
    return (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255


def load(path):
    """Read a sprite file and return it after structural checks."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    for key in ("name", "size", "palette", "animations"):
        if key not in data:
            raise SpriteError(f"missing key {key!r}")
    width, height = data["size"]
    palette = {k: parse_color(v) for k, v in data["palette"].items()}
    palette.setdefault(TRANSPARENT, (0, 0, 0, 0))
    for key in palette:
        if len(key) != 1:
            raise SpriteError(f"palette key {key!r} must be one character")
    pivot = data.get("pivot", [width // 2, height - 1])
    if not (0 <= pivot[0] < width and 0 <= pivot[1] < height):
        raise SpriteError(f"pivot {pivot} is outside the {width}x{height} grid; it is a pixel index")
    data["pivot"] = pivot
    if data.setdefault("facing", "right") not in ("right", "left"):
        raise SpriteError(f"facing {data['facing']!r} must be \"right\" or \"left\"")
    if data.setdefault("kind", "character") not in KINDS:
        raise SpriteError(f"kind {data['kind']!r} must be one of {', '.join(KINDS)}")
    if data.get("role") is not None and data["role"] not in ROLES:
        raise SpriteError(f"role {data['role']!r} must be one of {', '.join(ROLES)}")
    if data.setdefault("light", "top-left") not in LIGHTS:
        raise SpriteError(f"light {data['light']!r} must be one of {', '.join(LIGHTS)}")
    if data.get("game_palette"):
        data["_game_palette"] = load_game_palette(Path(path).parent / data["game_palette"])
    for name, keys in data.get("materials", {}).items():
        missing = set(keys) - set(palette)
        if missing:
            raise SpriteError(f"material {name!r} uses keys not in the palette: {''.join(sorted(missing))}")
    for anim, spec in data["animations"].items():
        frames = spec.get("frames", [])
        if not frames:
            raise SpriteError(f"animation {anim!r} has no frames")
        if spec.setdefault("loop", "cycle") not in LOOPS:
            raise SpriteError(f"{anim}: loop {spec['loop']!r} must be one of {', '.join(LOOPS)}")
        ticks = spec.get("ticks")
        if ticks is not None and (len(ticks) != len(frames) or not all(
                isinstance(t, int) and not isinstance(t, bool) and t > 0 for t in ticks)):
            raise SpriteError(f"{anim}: \"ticks\" needs one whole number above 0 per frame "
                              f"({len(frames)} frames)")
        for i, frame in enumerate(frames):
            where = f"{anim}[{i}]"
            if len(frame) != height:
                raise SpriteError(f"{where} has {len(frame)} rows, expected {height}")
            for y, row in enumerate(frame):
                if len(row) != width:
                    raise SpriteError(f"{where} row {y} has {len(row)} columns, expected {width}")
                unknown = set(row) - set(palette)
                if unknown:
                    raise SpriteError(f"{where} row {y} uses colors not in the palette: {''.join(sorted(unknown))}")
    data["_palette"] = palette
    return data


def load_game_palette(path):
    """Read the palette every sprite of a game shares and return its colors as RGB tuples.

    The file holds a list of "#rrggbb", or an object whose "colors" is such a list or a
    {name: "#rrggbb"} map (the named form fits a Palette.cs with named colors).
    """
    try:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
    except OSError as exc:
        raise SpriteError(f"cannot read the game palette {path}: {exc.strerror}") from exc
    colors = raw.get("colors") if isinstance(raw, dict) else raw
    if isinstance(colors, dict):
        colors = list(colors.values())
    if not isinstance(colors, list) or not colors:
        raise SpriteError(f"game palette {path} needs a list of \"#rrggbb\" colors")
    return {parse_color(c)[:3] for c in colors}


def frame_ticks(spec):
    """How many 60 Hz updates each frame of an animation stays on screen.

    "ticks" gives them; otherwise the fps is spread over the updates, which is even only when
    the fps divides 60 (8 fps shows frames for 7 or 8 updates, so the animation stutters).
    """
    if spec.get("ticks"):
        return list(spec["ticks"])
    fps = spec.get("fps") or 0
    if fps <= 0:
        return []
    shown, out = 0, []
    for i in range(1, len(spec["frames"]) + 1):
        until = round(i * UPDATE_RATE / fps)
        out.append(until - shown)
        shown = until
    return out


# ---------------------------------------------------------------- frame analysis

def cell(frame, x, y):
    """Palette key at (x, y), transparent outside the grid."""
    if 0 <= y < len(frame) and 0 <= x < len(frame[0]):
        return frame[y][x]
    return TRANSPARENT


def kin_of(materials):
    """Map each palette key to the keys it belongs with: itself and its ramps' other tones."""
    kin = {}
    for keys in (materials or {}).values():
        for k in keys:
            kin.setdefault(k, {k}).update(keys)
    return kin


def orphans(frame, materials=None):
    """Opaque pixels with no neighbor of the same color or material, in 8 directions.

    Returns (x, y, kind): "floating" touches nothing opaque; "dot" sits inside the sprite
    with 5 or more of its 8 neighbors in one color, the deliberate eye or button; "speck" is
    the rest, which reads as noise. A pixel next to another tone of its own ramp is shading, not an orphan.
    """
    kin = kin_of(materials)
    found = []
    for y, row in enumerate(frame):
        for x, key in enumerate(row):
            if key == TRANSPARENT:
                continue
            around = [cell(frame, x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy]
            if any(k in kin.get(key, {key}) for k in around):
                continue
            opaque = [k for k in around if k != TRANSPARENT]
            if not opaque:
                kind = "floating"
            elif len(opaque) == 8 and max(opaque.count(k) for k in opaque) >= DOT_NEIGHBORS:
                kind = "dot"
            else:
                kind = "speck"
            found.append((x, y, kind))
    return found


def outline_keys(frame):
    """Palette keys of opaque pixels that touch transparency in 4 directions (the outer edge)."""
    keys = []
    for y, row in enumerate(frame):
        for x, key in enumerate(row):
            if key != TRANSPARENT and any(
                    cell(frame, x + dx, y + dy) == TRANSPARENT
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                keys.append(key)
    return keys


def symmetry(frame):
    """Best share of opaque cells that equal their left-right mirror, over vertical axes near
    the middle of the opaque bounding box (whole and half pixels)."""
    occupied = [(x, y) for y, row in enumerate(frame) for x, k in enumerate(row) if k != TRANSPARENT]
    if not occupied:
        return 0.0
    middle = min(x for x, _ in occupied) + max(x for x, _ in occupied)
    best = 0.0
    for axis2 in range(middle - 3, middle + 4):  # twice the axis position, so half pixels count
        same = sum(cell(frame, axis2 - x, y) == frame[y][x] for x, y in occupied)
        best = max(best, same / len(occupied))
    return best


def changed_share(before, after):
    """Share of the cells opaque in either frame whose palette key differs between them."""
    cells = [(x, y) for y, row in enumerate(after) for x, k in enumerate(row)
             if k != TRANSPARENT or cell(before, x, y) != TRANSPARENT]
    if not cells:
        return 0.0
    return sum(cell(before, x, y) != after[y][x] for x, y in cells) / len(cells)


def l_corners(frame):
    """Pixels that double a line: exactly two opaque 4-neighbors at a right angle, with the
    corner between those two neighbors transparent. Removing the pixel leaves the line one
    pixel thick and still joined at the diagonal.

    The frame is read in order and each pixel found counts as removed for the ones after it,
    so a staircase that is doubled all along lists one pixel per step, the ones to drop.
    """
    grid = [list(row) for row in frame]
    found = []
    for y, row in enumerate(grid):
        for x, key in enumerate(row):
            if key == TRANSPARENT:
                continue
            near = [(dx, dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                    if cell(grid, x + dx, y + dy) != TRANSPARENT]
            if len(near) != 2:
                continue
            (ax, ay), (bx, by) = near
            if ax == bx or ay == by:  # a straight run, not a corner
                continue
            if cell(grid, x + ax + bx, y + ay + by) == TRANSPARENT:
                found.append((x, y))
                grid[y][x] = TRANSPARENT
    return found


def shadow_open(frame, materials, light):
    """(edge pixels facing away from the light, those in a ramp's lightest tone).

    With the light at the top left, the right and bottom edges are in shadow: there the outline
    stays closed, in a dark tone. Only the lit side may lighten or drop its line (craft.md).
    """
    lightest = {keys[-1] for keys in materials.values() if len(keys) >= MIN_TONES}
    away = ((1, 0), (0, 1)) if light == "top-left" else ((-1, 0), (0, 1))
    edge = opened = 0
    for y, row in enumerate(frame):
        for x, key in enumerate(row):
            if key != TRANSPARENT and any(cell(frame, x + dx, y + dy) == TRANSPARENT for dx, dy in away):
                edge += 1
                opened += key in lightest
    return edge, opened


def center(frame):
    """Mean position of the opaque pixels, or None for an empty frame."""
    occupied = [(x, y) for y, row in enumerate(frame) for x, k in enumerate(row) if k != TRANSPARENT]
    if not occupied:
        return None
    return (sum(x for x, _ in occupied) / len(occupied), sum(y for _, y in occupied) / len(occupied))


def seam_jump(frames):
    """(largest move of the body's center between neighboring frames, move at the wrap)."""
    centers = [center(f) for f in frames]
    if None in centers:
        return 0.0, 0.0
    steps = [math.dist(centers[i - 1], centers[i]) for i in range(1, len(centers))]
    return max(steps), math.dist(centers[-1], centers[0])


def base_tone(keys):
    """The base of a ramp listed from dark to light: its middle key."""
    return keys[len(keys) // 2]


def hue_gap(a, b):
    """Hue distance in degrees between two RGBA colors; 0 when both are near gray, 180
    when only one is (color alone tells them apart)."""
    (ha, sa), (hb, sb) = [colorsys.rgb_to_hsv(*(c / 255 for c in color[:3]))[:2] for color in (a, b)]
    gray_a, gray_b = sa < GRAY_SATURATION, sb < GRAY_SATURATION
    if gray_a or gray_b:
        return 0.0 if gray_a and gray_b else 180.0
    gap = abs(ha - hb) * 360
    return min(gap, 360 - gap)


def touching_materials(data, materials):
    """Pairs of materials whose pixels touch (4 directions) in any frame. Two keys that share
    a ramp are not a border: they are one material's tones. Each ramp's darkest tone is left
    out, because it is the outline and is often lent to another material's edge."""
    owners = {}
    for name, keys in materials.items():
        for k in keys[1:]:
            owners.setdefault(k, set()).add(name)
    pairs = set()
    for spec in data["animations"].values():
        for frame in spec["frames"]:
            for y, row in enumerate(frame):
                for x, key in enumerate(row):
                    for dx, dy in ((1, 0), (0, 1)):
                        other = cell(frame, x + dx, y + dy)
                        a, b = owners.get(key), owners.get(other)
                        if a and b and not a & b:
                            pairs.update(tuple(sorted((m, n))) for m in a for n in b)
    return sorted(pairs)


def close_materials(data, materials):
    """(material, material, luminance gap, hue gap) for touching materials whose base tones
    are close both in brightness and in hue, so the parts merge at small size."""
    palette = data["_palette"]
    found = []
    for a, b in touching_materials(data, materials):
        ca, cb = palette[base_tone(materials[a])], palette[base_tone(materials[b])]
        light, hue = abs(luminance(ca) - luminance(cb)), hue_gap(ca, cb)
        if light < CLOSE_LUMINANCE and hue < CLOSE_HUE:
            found.append((a, b, light, hue))
    return found


def is_near_black(color):
    """True for a dark color with almost no hue, the flat black outline of amateur sprites."""
    return luminance(color) < NEAR_BLACK and max(color[:3]) - min(color[:3]) < 24


def warnings(data):
    """Return soft problems an illustrator would catch: noise, flat color, stiff poses, dead frames,
    touching materials that read as one.

    Four checks are about a character's body and apply only to kind "character": tones per
    material, nearly identical frames, the feet's baseline and a symmetric first pose. A boat
    seen from above, a panel or a splash has none of those and is symmetric or flat by design.
    The detached and noisy pixel checks skip kind "effect": the loose drops of a splash or the
    sparks of a hit are the drawing, not dirt.
    """
    found = []
    character = data.get("kind", "character") == "character"
    effect = data.get("kind") == "effect"
    palette = data["_palette"]
    opaque = [k for k, v in palette.items() if v[3] > 0]
    if len(opaque) > MAX_COLORS:
        found.append(f"{len(opaque)} colors; keep {MAX_COLORS} or fewer, sharing tones between ramps")
    used = {k for spec in data["animations"].values() for f in spec["frames"] for row in f for k in row}
    game = data.get("_game_palette")
    if game:
        outside = sorted(k for k in used if palette[k][3] and palette[k][:3] not in game)
        if outside:
            found.append(f"colors outside the game palette: {', '.join(f'{k!r} {palette_hex(palette[k])}' for k in outside)}; "
                         "take the nearest color of the game palette, or add the color there for every sprite")

    materials = data.get("materials")
    if not materials:
        found.append("no \"materials\": list each main material's ramp from dark to light "
                     f"({MIN_TONES} tones) so the shading can be checked")
    else:
        for name, keys in (materials.items() if character else ()):
            tones = [k for k in dict.fromkeys(keys) if k in used]
            if len(tones) < MIN_TONES:
                found.append(f"material {name!r} shows {len(tones)} tone(s) in the frames; "
                             f"use shadow, base and light ({MIN_TONES}) so it has volume")
        for a, b, light, hue in close_materials(data, materials):
            found.append(f"materials {a!r} and {b!r} touch and their base tones are close in brightness "
                         f"({light:.0%} apart, under {CLOSE_LUMINANCE:.0%}) and in hue ({hue:.0f} degrees, "
                         f"under {CLOSE_HUE}); make one lighter or darker, or move its hue, so the parts separate")

    outline = [k for spec in data["animations"].values() for f in spec["frames"] for k in outline_keys(f)]
    if outline:
        top = max(set(outline), key=outline.count)
        if outline.count(top) / len(outline) >= OUTLINE_SHARE and is_near_black(palette[top]):
            found.append(f"outline is {outline.count(top) * 100 // len(outline)}% one near-black color "
                         f"({top!r}); use a dark tone of each material and lighten it where light hits")

    for anim, spec in data["animations"].items():
        frames = spec["frames"]
        fps = spec.get("fps")
        if not spec.get("ticks") and fps and UPDATE_RATE % fps:
            found.append(f"{anim}: {fps} fps does not divide the {UPDATE_RATE} game updates per second, so frames "
                         f"stay {sorted(set(frame_ticks(spec)))} updates and the animation stutters; use 4, 5, 6, 10, "
                         "12 or 15 fps, or give \"ticks\" per frame")
        if not effect:
            corners = [(i, x, y) for i, frame in enumerate(frames) for x, y in l_corners(frame)]
            if corners:
                found.append(f"{anim}: pixels that double a line (frame, x, y) {corners[:6]}; "
                             "drop each one so the line stays one pixel thick")
        if materials and not effect:
            edge = opened = 0
            for frame in frames:
                e, o = shadow_open(frame, materials, data.get("light", "top-left"))
                edge, opened = edge + e, opened + o
            if edge and opened / edge > SHADOW_OPEN_SHARE:
                found.append(f"{anim}: {opened / edge:.0%} of the edge away from the light is the lightest color "
                             f"of its ramp (over {SHADOW_OPEN_SHARE:.0%}); close the outline there with the "
                             "material's darkest color")
        if spec.get("loop", "cycle") == "cycle" and len(frames) >= 3:
            if character and changed_share(frames[-1], frames[0]) < NEAR_SAME:
                found.append(f"{anim}: the last frame repeats the first, so the loop holds that pose twice; "
                             "drop the last frame or make it the step before the first")
            step, wrap = seam_jump(frames)
            if wrap > max(SEAM_MIN_JUMP, SEAM_FACTOR * step):
                found.append(f"{anim}: the body jumps {wrap:.1f} px from the last frame back to the first, "
                             f"against {step:.1f} px at most between other frames; the loop pops, so make "
                             "the last frame lead into the first")
        bottoms = set()
        floating, noisy = [], []
        for i, frame in enumerate(frames):
            rows = [y for y, row in enumerate(frame) if row.strip(TRANSPARENT)]
            if not rows:
                found.append(f"{anim}[{i}] is empty")
                continue
            bottoms.add(rows[-1])
            single = [] if effect else orphans(frame, materials)
            floating += [(i, x, y) for x, y, kind in single if kind == "floating"]
            specks = [(x, y) for x, y, kind in single if kind == "speck"]
            if len(specks) > ORPHAN_LIMIT:
                noisy.append(f"[{i}] at {specks}")
            if i and frame == frames[i - 1]:
                found.append(f"{anim}[{i}] is identical to {anim}[{i - 1}]; change the pose or drop the frame")
            elif character and i and (share := changed_share(frames[i - 1], frame)) < NEAR_SAME:
                found.append(f"{anim}[{i}] changes only {share:.1%} of the pixels of {anim}[{i - 1}] "
                             f"(under {NEAR_SAME:.0%}); move a whole part, such as the body one pixel "
                             "down or an arm to a new angle, or drop the frame")
        if floating:
            found.append(f"{anim}: pixels detached from the sprite (frame, x, y) {floating}; "
                         "attach or delete them unless they are a deliberate effect")
        if noisy:
            found.append(f"{anim}: {len(noisy)} frame(s) with isolated single pixels that read as noise, "
                         f"first {noisy[0]}; "
                         "merge them into clusters of 2 or more")
        if character and len(bottoms) > 1 and not spec.get("airborne", False):
            found.append(f"{anim}: lowest opaque row changes between frames {sorted(bottoms)}; "
                         "feet should stay on one baseline unless the animation sets \"airborne\": true")
        score = symmetry(frames[0]) if character else 0.0
        if score >= SYMMETRY_LIMIT:
            found.append(f"{anim}[0] is {score:.0%} mirror-symmetric; turn it to a 3/4 view or shift the "
                         "weight so the pose has a line of action")
    return found


def palette_hex(color):
    """'#rrggbb' of an RGBA tuple."""
    return "#" + "".join(f"{c:02x}" for c in color[:3])


# ---------------------------------------------------------------- pivot and mirroring

def mirror(frame):
    """The frame flipped left-right."""
    return [row[::-1] for row in frame]


def pivot_x(data, flipped):
    """Pivot column for the frames as drawn, or for their mirror image."""
    width = data["size"][0]
    x = data["pivot"][0]
    return width - 1 - x if flipped else x


def top_left(data, world_x, world_y, flipped, scale=1):
    """Where to draw the sprite so its pivot pixel starts at (world_x, world_y) on screen.

    Mirroring moves the pivot pixel from column x to column width - 1 - x, so the offset
    changes with the facing; using the same offset for both makes the sprite slide when it turns.
    """
    return world_x - pivot_x(data, flipped) * scale, world_y - data["pivot"][1] * scale


def pivot_report(data, scale):
    """Lines that tell the game code how to place the sprite in both facings."""
    width, height = data["size"]
    facing = data["facing"]
    other = "left" if facing == "right" else "right"
    px, py = data["pivot"]
    return [
        f"size {width}x{height}, pivot pixel ({px}, {py}), frames drawn facing {facing}",
        f"facing {facing} (as drawn): top-left = (x - {px * scale}, y - {py * scale}) at scale {scale}",
        f"facing {other} (mirrored): pivot pixel ({pivot_x(data, True)}, {py}); "
        f"top-left = (x - {pivot_x(data, True) * scale}, y - {py * scale}) at scale {scale}",
    ]


# ---------------------------------------------------------------- rendering

def png_bytes(pixels, width, height):
    """Encode RGBA rows as a PNG file without third-party libraries."""
    raw = b"".join(b"\x00" + bytes(c for px in row for c in px) for row in pixels)

    def chunk(kind, body):
        return (struct.pack(">I", len(body)) + kind + body
                + struct.pack(">I", zlib.crc32(kind + body) & 0xFFFFFFFF))

    header = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def silhouette_palette(palette):
    """Every opaque color becomes one dark color: shows whether shape and pose read."""
    return {k: (SILHOUETTE if v[3] else v) for k, v in palette.items()}


def gray_palette(palette):
    """Every color becomes its luminance: shows whether the values separate the parts."""
    out = {}
    for k, v in palette.items():
        level = round(luminance(v) * 255)
        out[k] = (level, level, level, v[3])
    return out


def frame_pixels(frame, palette, scale=1, background=None):
    """Turn one text frame into scaled RGBA rows, optionally over a solid background."""
    rows = []
    for line in frame:
        row = []
        for ch in line:
            color = palette[ch]
            if background is not None and color[3] == 0:
                color = background
            row.extend([color] * scale)
        rows.extend([row] * scale)
    return rows


def sheet(anims, palette, size, scale, background, gap):
    """One row per animation, one cell per frame, cells separated by `gap` pixels."""
    width, height = size
    columns = max(len(spec["frames"]) for _, spec in anims)
    cell_w, cell_h = width * scale + gap, height * scale + gap
    fill = background if background is not None else (0, 0, 0, 0)
    pixels = [[fill] * (columns * cell_w) for _ in range(len(anims) * cell_h)]
    for r, (_, spec) in enumerate(anims):
        for c, frame in enumerate(spec["frames"]):
            for y, row in enumerate(frame_pixels(frame, palette, scale, background)):
                pixels[r * cell_h + y][c * cell_w:c * cell_w + len(row)] = row
    return png_bytes(pixels, columns * cell_w, len(anims) * cell_h)


def blend(color, under, amount):
    """`amount` of `color` over the opaque `under`."""
    return tuple(round(c * amount + u * (1 - amount)) for c, u in zip(color[:3], under[:3])) + (255,)


def display_sheet(anims, palette, size, scale, background):
    """The color sheet at the game's display scale, three times: over the game's background,
    a light one and a dark one, stacked from top to bottom."""
    width, height = size
    columns = max(len(spec["frames"]) for _, spec in anims)
    cell_w, cell_h = width * scale + scale, height * scale + scale
    block_h = len(anims) * cell_h
    pixels = []
    for bg in (background, LIGHT_BACKGROUND, DARK_BACKGROUND):
        block = [[bg] * (columns * cell_w) for _ in range(block_h)]
        for r, (_, spec) in enumerate(anims):
            for c, frame in enumerate(spec["frames"]):
                for y, row in enumerate(frame_pixels(frame, palette, scale, bg)):
                    block[r * cell_h + y][c * cell_w:c * cell_w + len(row)] = row
        pixels += block
    return png_bytes(pixels, columns * cell_w, len(pixels))


def onion_sheet(anims, palette, size, scale, background):
    """Each frame over a tinted ghost of the frame shown before it (the last one before the
    first in a cycle), so the spacing of the motion can be judged in a still image."""
    width, height = size
    columns = max(len(spec["frames"]) for _, spec in anims)
    cell_w, cell_h = width * scale + scale, height * scale + scale
    ghost_color = blend(ONION_TINT, background, ONION_STRENGTH)
    pixels = [[background] * (columns * cell_w) for _ in range(len(anims) * cell_h)]
    for r, (_, spec) in enumerate(anims):
        frames = spec["frames"]
        for c, frame in enumerate(frames):
            before = frames[c - 1] if c or (spec.get("loop", "cycle") == "cycle" and len(frames) > 1) else None
            for y in range(height):
                for x in range(width):
                    key = frame[y][x]
                    if palette[key][3]:
                        color = palette[key]
                    elif before is not None and palette[before[y][x]][3]:
                        color = ghost_color
                    else:
                        continue
                    for sy in range(scale):
                        row = pixels[r * cell_h + y * scale + sy]
                        row[c * cell_w + x * scale:c * cell_w + (x + 1) * scale] = [color] * scale
    return png_bytes(pixels, columns * cell_w, len(anims) * cell_h)


def render(data, out, scale, background, display_scale=2):
    """Write one PNG per frame at 1x, the 1x sheet, scaled color, silhouette, gray and onion
    sheets, and the display sheet at the game's own scale over three backgrounds.

    The 1x sheet has a 1 px transparent gap after every cell: frame (row r, column c) starts at
    (c * (width + 1), r * (height + 1)). The scaled sheets use a gap of `scale` pixels.
    """
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    size = data["size"]
    palette = data["_palette"]
    anims = list(data["animations"].items())
    name = data["name"]
    written = []
    for anim, spec in anims:
        for i, frame in enumerate(spec["frames"]):
            path = out / f"{name}_{anim}_{i}.png"
            path.write_bytes(png_bytes(frame_pixels(frame, palette), *size))
            written.append(path)
    gray_background = gray_palette({"bg": background})["bg"]
    views = (
        ("sheet", palette, 1, None, 1),
        (f"sheet_x{scale}", palette, scale, background, scale),
        (f"silhouette_x{scale}", silhouette_palette(palette), scale, SILHOUETTE_BACKGROUND, scale),
        (f"gray_x{scale}", gray_palette(palette), scale, gray_background, scale),
    )
    for suffix, colors, sheet_scale, bg, gap in views:
        path = out / f"{name}_{suffix}.png"
        path.write_bytes(sheet(anims, colors, size, sheet_scale, bg, gap))
        written.append(path)
    extra = ((f"onion_x{scale}", onion_sheet(anims, palette, size, scale, background)),
             (f"display_x{display_scale}", display_sheet(anims, palette, size, display_scale, background)))
    for suffix, body in extra:
        path = out / f"{name}_{suffix}.png"
        path.write_bytes(body)
        written.append(path)
    return written


# ---------------------------------------------------------------- cast lineup

def lineup_frame(data, animation):
    """The first frame of `animation`, or of the first animation when the sprite has none by that name."""
    spec = data["animations"].get(animation) or next(iter(data["animations"].values()))
    return spec["frames"][0]


def visible_height(frame):
    """Rows from the highest to the lowest opaque pixel."""
    rows = [y for y, row in enumerate(frame) if row.strip(TRANSPARENT)]
    return rows[-1] - rows[0] + 1 if rows else 0


def lineup_report(sprites_data, animation):
    """Lines with each sprite's role and visible height, then warnings about the cast:
    a mob taller than the hero, a boss under BOSS_MIN times the hero, different game palettes."""
    lines, found = [], []
    heights = []
    for data in sprites_data:
        h = visible_height(lineup_frame(data, animation))
        heights.append((data.get("role"), h, data["name"]))
        lines.append(f"{data['name']}: role {data.get('role') or 'not set'}, {h} px tall")
    heroes = [h for role, h, _ in heights if role == "hero"]
    if heroes:
        hero = max(heroes)
        for role, h, name in heights:
            if role == "mob" and h > hero:
                found.append(f"{name} is a mob {h} px tall, taller than the hero ({hero} px); "
                             "make it no taller unless the plan says so")
            if role == "boss" and h < BOSS_MIN * hero:
                found.append(f"{name} is a boss only {h / hero:.1f} times the hero's height; "
                             f"make it at least {BOSS_MIN:g} times ({math.ceil(BOSS_MIN * hero)} px)")
    elif any(role for role, _, _ in heights):
        found.append("no sprite has role \"hero\", so the heights are not compared")
    shared = {data.get("game_palette") for data in sprites_data}
    if len(shared) > 1:
        found.append("the sprites name different game palettes (or some none); give every sprite the same one")
    return lines, found


def lineup(sprites_data, out, scale, background, animation="idle", gap=4):
    """Draw each sprite's first frame side by side with every pivot on one ground row, at the
    display scale over the game's background, and a ground line one pixel under the pivots."""
    frames = [lineup_frame(d, animation) for d in sprites_data]
    above = max(d["pivot"][1] for d in sprites_data)
    below = max(d["size"][1] - 1 - d["pivot"][1] for d in sprites_data)
    height = (above + below + 1 + 2 + gap) * scale
    width = (sum(d["size"][0] for d in sprites_data) + gap * (len(sprites_data) + 1)) * scale
    ground = blend(LIGHT_BACKGROUND, background, 0.35)
    pixels = [[background] * width for _ in range(height)]
    ground_y = (gap + above + 1) * scale
    for y in range(ground_y, ground_y + scale):
        pixels[y] = [ground] * width
    left = gap
    for data, frame in zip(sprites_data, frames):
        top = gap + above - data["pivot"][1]
        for y, row in enumerate(frame_pixels(frame, data["_palette"], scale)):
            for x, color in enumerate(row):
                if color[3]:
                    pixels[top * scale + y][left * scale + x] = color
        left += data["size"][0] + gap
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_bytes(png_bytes(pixels, width, height))
    return Path(out)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check")
    check.add_argument("sprite")
    check.add_argument("--palette", help="game palette JSON; overrides the sprite's \"game_palette\"")
    rend = sub.add_parser("render")
    rend.add_argument("sprite")
    rend.add_argument("--out", required=True)
    rend.add_argument("--scale", type=int, default=8)
    rend.add_argument("--display-scale", type=int, default=2, help="the scale the game draws the sprite at")
    rend.add_argument("--background", default="#3a3a3a")
    rend.add_argument("--palette", help="game palette JSON; overrides the sprite's \"game_palette\"")
    piv = sub.add_parser("pivot")
    piv.add_argument("sprite")
    piv.add_argument("--scale", type=int, default=1)
    line = sub.add_parser("lineup")
    line.add_argument("sprites", nargs="+")
    line.add_argument("--out", required=True)
    line.add_argument("--scale", type=int, default=2, help="the scale the game draws the sprites at")
    line.add_argument("--background", default="#3a3a3a")
    line.add_argument("--animation", default="idle", help="animation whose first frame is shown")
    args = parser.parse_args(argv)
    try:
        if args.command == "lineup":
            cast = [load(path) for path in args.sprites]
            lines, found = lineup_report(cast, args.animation)
            print("\n".join(lines))
            for text in found:
                print(f"warning: {text}")
            print(lineup(cast, args.out, args.scale, parse_color(args.background), args.animation))
            return 0
        data = load(args.sprite)
        if getattr(args, "palette", None):
            data["_game_palette"] = load_game_palette(args.palette)
    except (SpriteError, json.JSONDecodeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if args.command == "pivot":
        print("\n".join(pivot_report(data, args.scale)))
        return 0
    for line in warnings(data):
        print(f"warning: {line}")
    if args.command == "render":
        for path in render(data, args.out, args.scale, parse_color(args.background), args.display_scale):
            print(path)
    else:
        print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
