"""Validate and render text-grid sprites. Standard library only.

Usage:
  python sprites.py check sprite.json
  python sprites.py render sprite.json --out DIR [--scale 8] [--background #3a3a3a]

A sprite file holds a palette (one character per color, "." is transparent) and
animations, each a list of frames, each frame a list of strings of equal width.
"""

import argparse
import json
import struct
import sys
import zlib
from pathlib import Path

TRANSPARENT = "."
MAX_COLORS = 8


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


def warnings(data):
    """Return soft problems: too many colors, feet that move, empty frames, odd frame counts."""
    found = []
    opaque = [k for k, v in data["_palette"].items() if v[3] > 0]
    if len(opaque) > MAX_COLORS:
        found.append(f"{len(opaque)} colors; keep {MAX_COLORS} or fewer so the sprite reads at 1x")
    for anim, spec in data["animations"].items():
        frames = spec["frames"]
        bottoms = set()
        for i, frame in enumerate(frames):
            rows = [y for y, row in enumerate(frame) if row.strip(TRANSPARENT)]
            if not rows:
                found.append(f"{anim}[{i}] is empty")
                continue
            bottoms.add(rows[-1])
        if len(bottoms) > 1 and not spec.get("airborne", False):
            found.append(f"{anim}: lowest opaque row changes between frames {sorted(bottoms)}; "
                         "feet should stay on one baseline unless the animation sets \"airborne\": true")
        if len(frames) > 1 and len({tuple(f) for f in frames}) == 1:
            found.append(f"{anim}: all frames are identical")
    return found


def png_bytes(pixels, width, height):
    """Encode RGBA rows as a PNG file without third-party libraries."""
    raw = b"".join(b"\x00" + bytes(c for px in row for c in px) for row in pixels)

    def chunk(kind, body):
        return (struct.pack(">I", len(body)) + kind + body
                + struct.pack(">I", zlib.crc32(kind + body) & 0xFFFFFFFF))

    header = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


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


def render(data, out, scale, background):
    """Write one PNG per frame at 1x and two sheets: 1x and scaled over a background."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    width, height = data["size"]
    palette = data["_palette"]
    anims = list(data["animations"].items())
    columns = max(len(spec["frames"]) for _, spec in anims)
    written = []
    for anim, spec in anims:
        for i, frame in enumerate(spec["frames"]):
            path = out / f"{data['name']}_{anim}_{i}.png"
            path.write_bytes(png_bytes(frame_pixels(frame, palette), width, height))
            written.append(path)
    for sheet_scale, bg, suffix in ((1, None, "sheet"), (scale, background, f"sheet_x{scale}")):
        gap = 1 if sheet_scale == 1 else scale
        cell_w, cell_h = width * sheet_scale + gap, height * sheet_scale + gap
        fill = bg if bg is not None else (0, 0, 0, 0)
        sheet = [[fill] * (columns * cell_w) for _ in range(len(anims) * cell_h)]
        for r, (_, spec) in enumerate(anims):
            for c, frame in enumerate(spec["frames"]):
                for y, row in enumerate(frame_pixels(frame, palette, sheet_scale, bg)):
                    sheet[r * cell_h + y][c * cell_w:c * cell_w + len(row)] = row
        path = out / f"{data['name']}_{suffix}.png"
        path.write_bytes(png_bytes(sheet, columns * cell_w, len(anims) * cell_h))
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
    args = parser.parse_args(argv)
    try:
        data = load(args.sprite)
    except (SpriteError, json.JSONDecodeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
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
