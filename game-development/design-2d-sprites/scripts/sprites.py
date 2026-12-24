"""Validate and render text-grid sprites. Standard library only.

Usage:
  python sprites.py check sprite.json
  python sprites.py render sprite.json --out DIR [--scale 8] [--background #3a3a3a]
  python sprites.py pivot sprite.json [--scale 2]

A sprite file holds a palette (one character per color, "." is transparent) and
animations, each a list of frames, each frame a list of strings of equal width.
Optional keys: "pivot" (pixel index [x, y] the game places on the ground), "facing"
("right" or "left", the way the drawn frames look), "materials" (name -> palette keys
from dark to light, one ramp per material) and "kind" ("character", "object", "ui" or
"effect"; the character warnings apply only to "character", the default when it is missing,
and the detached and noisy pixel warnings do not apply to "effect", whose loose drops are the drawing).
"""

import argparse
import colorsys
import json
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
    for name, keys in data.get("materials", {}).items():
        missing = set(keys) - set(palette)
        if missing:
            raise SpriteError(f"material {name!r} uses keys not in the palette: {''.join(sorted(missing))}")
    for anim, spec in data["animations"].items():
        frames = spec.get("frames", [])
        if not frames:
            raise SpriteError(f"animation {anim!r} has no frames")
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


def render(data, out, scale, background):
    """Write one PNG per frame at 1x, the 1x sheet, and scaled color, silhouette and gray sheets.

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
    return written


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check")
    check.add_argument("sprite")
    rend = sub.add_parser("render")
    rend.add_argument("sprite")
    rend.add_argument("--out", required=True)
    rend.add_argument("--scale", type=int, default=8)
    rend.add_argument("--background", default="#3a3a3a")
    piv = sub.add_parser("pivot")
    piv.add_argument("sprite")
    piv.add_argument("--scale", type=int, default=1)
    args = parser.parse_args(argv)
    try:
        data = load(args.sprite)
    except (SpriteError, json.JSONDecodeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if args.command == "pivot":
        print("\n".join(pivot_report(data, args.scale)))
        return 0
    for line in warnings(data):
        print(f"warning: {line}")
    if args.command == "render":
        for path in render(data, args.out, args.scale, parse_color(args.background)):
            print(path)
    else:
        print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
