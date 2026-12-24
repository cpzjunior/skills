"""Run from the skill folder: python -m unittest discover -s tests"""

import io
import json
import struct
import sys
import tempfile
import unittest
import zlib
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import playtest  # noqa: E402


def png(path, rows, alpha=True, filters=(0,)):
    """Write rows of RGBA tuples as a PNG, cycling through the given filter types."""
    channels = 4 if alpha else 3
    raw = bytearray()
    prev = bytes(len(rows[0]) * channels)
    for y, row in enumerate(rows):
        line = bytes(v for p in row for v in p[:channels])
        kind = filters[y % len(filters)]
        out = bytearray(line)
        for x in range(len(line)):
            a = line[x - channels] if x >= channels else 0
            b = prev[x]
            c = prev[x - channels] if x >= channels else 0
            pred = {0: 0, 1: a, 2: b, 3: (a + b) // 2}.get(kind)
            if kind == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pred = a if pa <= pb and pa <= pc else b if pb <= pc else c
            out[x] = (line[x] - pred) & 255
        raw += bytes([kind]) + out
        prev = line

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    header = struct.pack(">IIBBBBB", len(rows[0]), len(rows), 8, 6 if alpha else 2, 0, 0, 0)
    Path(path).write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) +
                           chunk(b"IDAT", zlib.compress(bytes(raw))) + chunk(b"IEND", b""))


def image(w, h, color=(0, 0, 0, 255), dot=None):
    rows = [[color] * w for _ in range(h)]
    if dot:
        rows[dot[1]][dot[0]] = (255, 255, 255, 255)
    return rows


def run(root, name, result="passed", **extra):
    folder = Path(root) / name
    folder.mkdir(parents=True)
    report = {"scenario": name, "updates": 10, "planned": 10, "result": result,
              "violations": [], "events": {}, "updateMs": {"count": 10, "median": 0.1, "p95": 0.2,
                                                           "max": 0.3, "overBudget": 0},
              "drawMs": {"count": 0}, "gcCollections": 0, **extra}
    (folder / "report.json").write_text(json.dumps(report), encoding="utf-8")
    return folder


class ReadPng(unittest.TestCase):
    def test_all_filters_and_both_color_types(self):
        rows = [[(x * 20, y * 30, (x + y) * 10, 200) for x in range(6)] for y in range(5)]
        with tempfile.TemporaryDirectory() as tmp:
            for alpha in (True, False):
                path = Path(tmp) / f"a{alpha}.png"
                png(path, rows, alpha=alpha, filters=(0, 1, 2, 3, 4))
                w, h, got = playtest.read_png(path)
                expected = rows if alpha else [[p[:3] + (255,) for p in r] for r in rows]
                self.assertEqual((w, h, got), (6, 5, expected))

    def test_rejects_non_png(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "x.png"
            path.write_bytes(b"nope")
            with self.assertRaises(playtest.PlaytestError):
                playtest.read_png(path)


class FrameFlags(unittest.TestCase):
    def test_single_color_is_blank_but_one_small_object_is_not(self):
        with tempfile.TemporaryDirectory() as tmp:
            png(Path(tmp) / "capture-00000.png", image(40, 30))
            png(Path(tmp) / "capture-00010.png", image(40, 30, dot=(3, 3)))
            flags = playtest.frame_flags(tmp)
        self.assertEqual(len(flags), 1)
        self.assertIn("capture-00000.png blank", flags[0])

    def test_identical_consecutive_captures_are_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp:
            for n in ("00000", "00060", "00120"):
                png(Path(tmp) / f"capture-{n}.png", image(8, 8, dot=(1, 1) if n != "00120" else (2, 2)))
            flags = playtest.frame_flags(tmp)
        self.assertEqual(flags, ["capture-00060.png unchanged since capture-00000.png"])


    def test_static_captures_may_repeat(self):
        with tempfile.TemporaryDirectory() as tmp:
            for n in ("00000", "00060"):
                png(Path(tmp) / f"capture-{n}.png", image(8, 8, dot=(1, 1)))
            self.assertEqual(playtest.frame_flags(tmp, {60}), [])

    def test_window_captures_are_not_frame_checked(self):
        with tempfile.TemporaryDirectory() as tmp:
            png(Path(tmp) / "window-00000.png", image(8, 8))
            self.assertEqual(playtest.frame_flags(tmp), [])


class Summarize(unittest.TestCase):
    def test_table_lists_problems_and_exit_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            run(tmp, "a-ok")
            run(tmp, "b-bad", result="failed",
                violations=[{"update": 42, "message": "ball.x = 1300 above 1280", "note": ""}])
            run(tmp, "c-crash", result="crash", crash="System.NullReferenceException: boom\n at X")
            out = io.StringIO()
            with redirect_stdout(out):
                code = playtest.main(["summarize", tmp])
        text = out.getvalue()
        self.assertEqual(code, 1)
        self.assertIn("| a-ok | passed |", text)
        self.assertIn("- u42: ball.x = 1300 above 1280", text)
        self.assertIn("- crash: System.NullReferenceException: boom", text)
        self.assertIn("1 of 3 runs passed", text)

    def test_static_captures_from_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = run(tmp, "paused", staticCaptures=[30])
            png(folder / "capture-00010.png", image(8, 8, dot=(1, 1)))
            png(folder / "capture-00030.png", image(8, 8, dot=(1, 1)))
            with redirect_stdout(io.StringIO()):
                self.assertEqual(playtest.main(["summarize", tmp]), 0)

    def test_all_passed_exits_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            run(tmp, "only")
            with redirect_stdout(io.StringIO()):
                self.assertEqual(playtest.main(["summarize", tmp]), 0)

    def test_empty_root_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            with redirect_stdout(io.StringIO()), _quiet():
                self.assertEqual(playtest.main(["summarize", tmp]), 2)

    def test_json_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            run(tmp, "only")
            out = io.StringIO()
            with redirect_stdout(out):
                playtest.main(["summarize", tmp, "--json"])
        self.assertEqual(json.loads(out.getvalue())[0]["scenario"], "only")


class _quiet:
    def __enter__(self):
        self._err, sys.stderr = sys.stderr, io.StringIO()

    def __exit__(self, *exc):
        sys.stderr = self._err


if __name__ == "__main__":
    unittest.main()
