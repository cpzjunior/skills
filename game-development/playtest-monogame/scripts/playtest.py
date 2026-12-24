"""Summarize playtest runs of a MonoGame game. Standard library only.

Usage:
  python playtest.py summarize OUT_ROOT [--json]

OUT_ROOT holds one folder per scenario, each with the report.json, log.txt and captures
that the game's playtest harness writes. The summary is a Markdown table (or JSON with
--json) with each run's result, violations, frame times and frame checks:

- blank: the capture has a single color (nothing drawn, or a scene failed to load)
- unchanged: two consecutive captures are identical (frozen scene or stuck simulation),
  except captures the scenario lists in staticCaptures (pause, result screens)

Exit code 0 when every run passed with no frame flags, 1 otherwise, 2 for bad input.
"""

import argparse
import json
import struct
import sys
import zlib
from collections import Counter
from pathlib import Path

FRAME_BUDGET_MS = 1000 / 60


class PlaytestError(Exception):
    """Raised for input that cannot be summarized."""


def read_png(path):
    """Return (width, height, rows) of an 8-bit RGB or RGBA PNG; rows hold RGBA tuples."""
    data = Path(path).read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise PlaytestError(f"{path}: not a PNG")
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
        raise PlaytestError(f"{path}: no IHDR")
    width, height, depth, color, _, _, interlace = header
    channels = {2: 3, 6: 4}.get(color)
    if depth != 8 or channels is None or interlace:
        raise PlaytestError(f"{path}: only 8-bit RGB/RGBA non-interlaced PNGs are supported")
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


def frame_flags(folder, static=()):
    """Check the run's captures, in update order, for blank and unchanged frames.

    static holds the update numbers of captures that may repeat the one before them.
    """
    flags, previous = [], None
    for path in sorted(Path(folder).glob("capture-*.png")):
        _, _, rows = read_png(path)
        pixels = [p for row in rows for p in row]
        colors = Counter(pixels)
        # Only a single color: a mostly empty scene with one small object is normal.
        if len(colors) == 1:
            color = next(iter(colors))
            flags.append(f"{path.name} blank (#{color[0]:02x}{color[1]:02x}{color[2]:02x})")
        update = int(path.stem.split("-")[1])
        if previous is not None and pixels == previous[1] and update not in static:
            flags.append(f"{path.name} unchanged since {previous[0]}")
        previous = (path.name, pixels)
    return flags


def summarize(root):
    """Return one dict per run folder under root, sorted by scenario name."""
    runs = []
    for report_path in sorted(Path(root).glob("*/report.json")):
        try:
            report = json.loads(report_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise PlaytestError(f"{report_path}: {exc}") from exc
        folder = report_path.parent
        runs.append({
            "scenario": report.get("scenario") or folder.name,
            "folder": folder.name,
            "result": report.get("result", "unknown"),
            "updates": f"{report.get('updates')}/{report.get('planned')}",
            "violations": [f"u{v['update']}: {v['message']}" for v in report.get("violations", [])],
            "crash": (report.get("crash") or "").splitlines()[0] if report.get("crash") else "",
            "update_ms": report.get("updateMs", {}),
            "draw_ms": report.get("drawMs", {}),
            "gc": report.get("gcCollections"),
            "events": report.get("events", {}),
            "flags": frame_flags(folder, set(report.get("staticCaptures", []))),
        })
    if not runs:
        raise PlaytestError(f"no */report.json under {root}")
    return runs


def ms(stats):
    """Format p95 and max of a timing dict, with the frames over the 60 Hz budget."""
    if not stats.get("count"):
        return "-"
    return f"{stats['p95']} / {stats['max']} ({stats['overBudget']} over)"


def markdown(runs):
    """Render the runs as a Markdown table plus the details of each problem."""
    lines = ["| Scenario | Result | Updates | Update ms p95 / max | Draw ms p95 / max | GC | Problems |",
             "|---|---|---|---|---|---|---|"]
    for r in runs:
        problems = len(r["violations"]) + len(r["flags"]) + (1 if r["crash"] else 0)
        lines.append(f"| {r['scenario']} | {r['result']} | {r['updates']} | {ms(r['update_ms'])} | "
                     f"{ms(r['draw_ms'])} | {r['gc']} | {problems} |")
    for r in runs:
        details = ([f"- crash: {r['crash']}"] if r["crash"] else []) + \
                  [f"- {v}" for v in r["violations"]] + [f"- {f}" for f in r["flags"]]
        if details:
            lines += ["", f"**{r['scenario']}** ({r['folder']}/log.txt)"] + details
    passed = sum(1 for r in runs if r["result"] == "passed" and not r["flags"])
    lines += ["", f"{passed} of {len(runs)} runs passed with no frame flags. Draw times under "
              "xvfb-run come from a software renderer: compare them only between runs here."]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    s = sub.add_parser("summarize", help="summarize every run folder under OUT_ROOT")
    s.add_argument("root")
    s.add_argument("--json", action="store_true", help="print JSON instead of Markdown")
    args = parser.parse_args(argv)
    try:
        runs = summarize(args.root)
    except PlaytestError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(runs, indent=2) if args.json else markdown(runs))
    return 0 if all(r["result"] == "passed" and not r["flags"] for r in runs) else 1


if __name__ == "__main__":
    sys.exit(main())
