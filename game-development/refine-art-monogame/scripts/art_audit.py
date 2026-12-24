"""Audit the art of a 2D game from captures and sprite PNGs, and compare before and after.
Standard library only.

Usage:
  python art_audit.py audit PATH... [--crop X,Y,W,H] [--json]
  python art_audit.py compare BEFORE AFTER --out DIR

audit reads every PNG in the given files and folders and reports, per image, what can be
counted about signs of generated-looking art (see references/slop.md):

  colors           distinct opaque colors
  soft edges       share of color changes between neighbors that are small steps into a
                   rare color (blur, gradients, anti-aliasing); a step between two common
                   palette tones, such as a low-contrast ramp, does not count, and an
                   image of 64 colors or fewer has none
  default          share of non-background pixels in framework default colors
  neon             share of non-background pixels fully saturated and bright
  near-duplicates  pairs of palette colors too close to tell apart
  partial alpha    share of visible pixels that are half transparent
  blocks           most common short run of equal pixels per row (the pixel scale) and the
                   share of 1-pixel runs; warned only on captures (640 px wide or more),
                   because a 1x sprite is all 1-pixel runs

compare pairs PNGs with the same name in BEFORE and AFTER (or two files) and writes
side-by-side images with the share of changed pixels.

--crop audits only a rectangle of each image, in pixels: use it on an area of the world
without UI text, because a smooth (vector) UI font dominates the numbers of a full capture.
"""

import argparse
import colorsys
import json
import struct
import sys
import zlib
from collections import Counter
from pathlib import Path

SOFT_STEP = 24          # largest channel difference that counts as a small step between neighbors
SOFT_RARE = 0.005       # a small step counts as soft only if one side covers less than this share
PALETTE_MAX = 64        # an image with this many colors or fewer is drawn from a palette: no soft edges
NEAR = 12               # RGB distance under which two palette colors read as the same
NEAR_MIN_SHARE = 0.001  # palette colors smaller than this are ignored for near-duplicates
NEAR_MAX_COLORS = 256   # above this the image is not a palette image; skip near-duplicates
GAP = 8                 # pixels between the two halves of a comparison
CAPTURE_WIDTH = 640     # images this wide are screen captures: art in them is drawn scaled

# Warn above these values; each is a sign in references/slop.md.
LIMITS = {"soft": 0.30, "default": 0.25, "neon": 0.35, "single": 0.50, "alpha": 0.0}

# MonoGame named colors agents reach for first, plus pure primaries.
DEFAULT_COLORS = {
    (100, 149, 237): "CornflowerBlue", (255, 0, 0): "Red", (0, 255, 0): "Lime",
    (0, 128, 0): "Green", (0, 0, 255): "Blue", (255, 255, 0): "Yellow",
    (0, 255, 255): "Cyan", (255, 0, 255): "Magenta", (255, 165, 0): "Orange",
    (128, 128, 128): "Gray", (169, 169, 169): "DarkGray", (211, 211, 211): "LightGray",
    (255, 215, 0): "Gold", (128, 0, 128): "Purple", (0, 0, 139): "DarkBlue",
    (139, 0, 0): "DarkRed", (0, 100, 0): "DarkGreen",
}


class ArtError(Exception):
    """Raised for input that cannot be audited."""


def read_png(path):
    """Return (width, height, rows) of an 8-bit RGB or RGBA PNG; rows hold RGBA tuples."""
    data = Path(path).read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ArtError(f"{path}: not a PNG")
    pos, idat, header = 8, b"", None
    while pos < len(data):
        length, kind = struct.unpack(">I4s", data[pos:pos + 8])
        chunk = data[pos + 8:pos + 8 + length]
        if kind == b"IHDR":
            header = struct.unpack(">IIBBBBB", chunk)
        elif kind == b"IDAT":
            idat += chunk
        pos += 12 + length
    if header is None:
        raise ArtError(f"{path}: no IHDR")
    width, height, depth, color, _, _, interlace = header
    channels = {2: 3, 6: 4}.get(color)
    if depth != 8 or channels is None or interlace:
        raise ArtError(f"{path}: only 8-bit RGB/RGBA non-interlaced PNGs are supported")
    raw = zlib.decompress(idat)
    stride = width * channels
    rows, prev, i = [], bytearray(stride), 0
    for _ in range(height):
        kind, line = raw[i], bytearray(raw[i + 1:i + 1 + stride])
        i += 1 + stride
        for x in range(stride):
            a = line[x - channels] if x >= channels else 0
            b = prev[x]
            c = prev[x - channels] if x >= channels else 0
            if kind == 1:
                line[x] = (line[x] + a) & 255
            elif kind == 2:
                line[x] = (line[x] + b) & 255
            elif kind == 3:
                line[x] = (line[x] + (a + b) // 2) & 255
            elif kind == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        prev = line
        if channels == 3:
            rows.append([(line[x], line[x + 1], line[x + 2], 255) for x in range(0, stride, 3)])
        else:
            rows.append([tuple(line[x:x + 4]) for x in range(0, stride, 4)])
    return width, height, rows


def write_png(path, rows):
    """Write rows of RGBA tuples as an 8-bit RGBA PNG."""
    raw = b"".join(b"\x00" + bytes(v for p in row for v in p) for row in rows)

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    header = struct.pack(">IIBBBBB", len(rows[0]), len(rows), 8, 6, 0, 0, 0)
    Path(path).write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) +
                           chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def pngs(paths):
    """Expand files and folders into a sorted list of PNG paths."""
    found = []
    for p in map(Path, paths):
        if p.is_dir():
            found += sorted(p.rglob("*.png"))
        elif p.suffix.lower() == ".png":
            found.append(p)
        else:
            raise ArtError(f"{p}: not a PNG or folder")
    if not found:
        raise ArtError("no PNG files found")
    return found


def crop_rows(width, height, rows, crop):
    """Cut rows to the rectangle crop = (x, y, w, h), clipped to the image."""
    x, y, w, h = crop
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(width, x + w), min(height, y + h)
    if x1 <= x0 or y1 <= y0:
        raise ArtError(f"crop {crop} is outside the {width}x{height} image")
    return x1 - x0, y1 - y0, [row[x0:x1] for row in rows[y0:y1]]


def audit_image(path, crop=None):
    """Measure one image (or the crop rectangle of it); returns metrics and warnings."""
    width, height, rows = read_png(path)
    if crop:
        width, height, rows = crop_rows(width, height, rows, crop)
    visible = [p for row in rows for p in row if p[3] > 0]
    if not visible:
        return {"file": str(path), "size": f"{width}x{height}", "empty": True}, ["fully transparent"]
    opaque = Counter(p[:3] for p in visible)
    background, bg_count = opaque.most_common(1)[0]
    rest = len(visible) - bg_count
    # Blur and anti-aliasing create many rare in-between colors; palette tones are common.
    rare = set() if len(opaque) <= PALETTE_MAX else \
        {c for c, n in opaque.items() if n / len(visible) < SOFT_RARE}

    changes = soft = 0
    single = runs = 0
    run_lengths = Counter()
    for y in range(height):
        row = rows[y]
        below = rows[y + 1] if y + 1 < height else None
        length = 1
        for x in range(width):
            p = row[x]
            neighbors = []
            if x + 1 < width:
                neighbors.append(row[x + 1])
            if below is not None:
                neighbors.append(below[x])
            for q in neighbors:
                if q != p and p[3] and q[3]:
                    changes += 1
                    if max(abs(p[i] - q[i]) for i in range(3)) <= SOFT_STEP and \
                            (p[:3] in rare or q[:3] in rare):
                        soft += 1
            if x + 1 < width and row[x + 1] == p:
                length += 1
            else:
                # Runs that touch the image edge are cut by the frame, not by the art.
                if length < x + 1 and x + 1 < width and p[3]:
                    runs += 1
                    run_lengths[length] += 1
                    single += length == 1
                length = 1

    default = sum(n for c, n in opaque.items() if c in DEFAULT_COLORS and c != background)
    neon = 0
    for c, n in opaque.items():
        if c == background:
            continue
        _, s, v = colorsys.rgb_to_hsv(*(ch / 255 for ch in c))
        if s > 0.85 and v > 0.85:
            neon += n
    near = []
    if len(opaque) <= NEAR_MAX_COLORS:
        palette = [c for c, n in opaque.items() if n / len(visible) >= NEAR_MIN_SHARE]
        for i, a in enumerate(palette):
            for b in palette[i + 1:]:
                if sum((a[k] - b[k]) ** 2 for k in range(3)) ** 0.5 < NEAR:
                    near.append(f"#{a[0]:02x}{a[1]:02x}{a[2]:02x}~#{b[0]:02x}{b[1]:02x}{b[2]:02x}")
    partial = sum(1 for p in visible if p[3] < 255)
    short = {k: n for k, n in run_lengths.items() if k <= 8}
    block = max(short, key=lambda k: (short[k], -k)) if short else None

    m = {
        "file": str(path) + (f" [{crop[0]},{crop[1]},{crop[2]},{crop[3]}]" if crop else ""),
        "size": f"{width}x{height}",
        "colors": len(opaque),
        "soft": round(soft / changes, 3) if changes else 0.0,
        "default": round(default / rest, 3) if rest else 0.0,
        "default_names": sorted({DEFAULT_COLORS[c] for c in opaque if c in DEFAULT_COLORS and c != background}),
        "neon": round(neon / rest, 3) if rest else 0.0,
        "near": near,
        "alpha": round(partial / len(visible), 3),
        "block": block,
        "single": round(single / runs, 3) if runs else 0.0,
        "top": [f"#{c[0]:02x}{c[1]:02x}{c[2]:02x} {n / len(visible):.1%}" for c, n in opaque.most_common(8)],
    }
    warnings = []
    if m["soft"] > LIMITS["soft"]:
        warnings.append(f"soft edges {m['soft']:.0%}: blur, gradients or anti-aliasing; check sampling and scale")
    if m["default"] > LIMITS["default"]:
        warnings.append(f"default colors {m['default']:.0%} ({', '.join(m['default_names'])}): replace with the palette")
    if m["neon"] > LIMITS["neon"]:
        warnings.append(f"neon {m['neon']:.0%}: saturation everywhere, nothing stands out")
    if near:
        warnings.append(f"{len(near)} near-duplicate color pairs: merge into one ramp tone")
    if m["alpha"] > LIMITS["alpha"]:
        warnings.append(f"partial alpha {m['alpha']:.1%}: half-transparent edges halo over the background")
    # A 1x sprite is all 1-pixel runs by nature; only a scaled screen should have blocks.
    if width >= CAPTURE_WIDTH and m["single"] > LIMITS["single"] and (block or 1) == 1 and m["colors"] > 2:
        warnings.append(f"1-pixel runs {m['single']:.0%}: pixel art drawn at mixed or non-integer scale, or no pixel art")
    return m, warnings


def audit(paths, crop=None):
    """Audit every PNG under paths, optionally only the crop rectangle of each."""
    return [dict(metrics, warnings=warnings)
            for metrics, warnings in (audit_image(p, crop) for p in pngs(paths))]


def parse_crop(text):
    """Parse 'X,Y,W,H' into a tuple of ints."""
    try:
        values = tuple(int(v) for v in text.split(","))
    except ValueError as exc:
        raise ArtError(f"crop {text!r} is not X,Y,W,H") from exc
    if len(values) != 4 or values[2] <= 0 or values[3] <= 0:
        raise ArtError(f"crop {text!r} is not X,Y,W,H with positive W and H")
    return values


def audit_markdown(results):
    """Render audit results as a Markdown table and a list of warnings."""
    lines = ["| File | Size | Colors | Soft edges | Default | Neon | Partial alpha | Block / 1-px runs |",
             "|---|---|---|---|---|---|---|---|"]
    for r in results:
        if r.get("empty"):
            lines.append(f"| {r['file']} | {r['size']} | - | - | - | - | - | - |")
            continue
        lines.append(f"| {r['file']} | {r['size']} | {r['colors']} | {r['soft']:.0%} | {r['default']:.0%} | "
                     f"{r['neon']:.0%} | {r['alpha']:.1%} | {r['block']} / {r['single']:.0%} |")
    for r in results:
        if r["warnings"]:
            lines += ["", f"**{r['file']}**"] + [f"- {w}" for w in r["warnings"]]
            if r.get("top"):
                lines.append(f"- top colors: {', '.join(r['top'])}")
    return "\n".join(lines)


def pairs(before, after):
    """Pair files with the same name in two folders, or two files."""
    before, after = Path(before), Path(after)
    if before.is_file() and after.is_file():
        return [(before, after)]
    if not (before.is_dir() and after.is_dir()):
        raise ArtError("compare takes two folders or two files")
    names = sorted({p.name for p in before.glob("*.png")} & {p.name for p in after.glob("*.png")})
    if not names:
        raise ArtError("no PNG names in common")
    return [(before / n, after / n) for n in names]


def compare(before, after, out):
    """Write side-by-side images; return (name, changed share) per pair."""
    Path(out).mkdir(parents=True, exist_ok=True)
    results = []
    for a, b in pairs(before, after):
        wa, ha, ra = read_png(a)
        wb, hb, rb = read_png(b)
        height = max(ha, hb)
        blank = (0, 0, 0, 0)
        rows = []
        for y in range(height):
            left = ra[y] if y < ha else [blank] * wa
            right = rb[y] if y < hb else [blank] * wb
            rows.append(list(left) + [blank] * GAP + list(right))
        write_png(Path(out) / f"{a.stem}_compare.png", rows)
        if (wa, ha) == (wb, hb):
            changed = sum(1 for y in range(ha) for x in range(wa) if ra[y][x] != rb[y][x]) / (wa * ha)
        else:
            changed = None
        results.append((a.name, changed))
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    a = sub.add_parser("audit", help="measure signs of generated-looking art")
    a.add_argument("paths", nargs="+")
    a.add_argument("--crop", help="audit only X,Y,W,H of each image (the world without UI)")
    a.add_argument("--json", action="store_true")
    c = sub.add_parser("compare", help="side-by-side before and after")
    c.add_argument("before")
    c.add_argument("after")
    c.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "audit":
            results = audit(args.paths, parse_crop(args.crop) if args.crop else None)
            print(json.dumps(results, indent=2) if args.json else audit_markdown(results))
        else:
            for name, changed in compare(args.before, args.after, args.out):
                share = "different size" if changed is None else f"{changed:.1%} of pixels changed"
                print(f"{name}: {share}")
    except ArtError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
