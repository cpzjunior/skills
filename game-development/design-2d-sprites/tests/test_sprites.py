"""Run from the skill folder: python -m unittest discover -s tests"""

import json
import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import sprites  # noqa: E402


def write(tmp, data):
    path = Path(tmp) / "s.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def sprite(frames, **extra):
    data = {"name": "t", "size": [2, 2], "palette": {".": "transparent", "o": "#000000"},
            "animations": {"idle": {"frames": frames, **extra}}}
    return data


class LoadTests(unittest.TestCase):
    def test_example_is_valid(self):
        data = sprites.load(ROOT / "examples" / "detective.json")
        self.assertEqual(sprites.warnings(data), [])

    def test_wrong_width_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(sprites.SpriteError, "columns"):
                sprites.load(write(tmp, sprite([["o", ".."]])))

    def test_unknown_color_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(sprites.SpriteError, "not in the palette"):
                sprites.load(write(tmp, sprite([["ox", ".."]])))

    def test_bad_hex_is_an_error(self):
        with self.assertRaises(sprites.SpriteError):
            sprites.parse_color("#12345")


class WarningTests(unittest.TestCase):
    def test_moving_baseline_warns(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = sprites.load(write(tmp, sprite([["..", "oo"], ["oo", ".."]])))
            self.assertTrue(any("baseline" in w for w in sprites.warnings(data)))

    def test_airborne_allows_moving_baseline(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = sprites.load(write(tmp, sprite([["..", "oo"], ["oo", ".."]], airborne=True)))
            self.assertEqual(sprites.warnings(data), [])

    def test_identical_frames_warn(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = sprites.load(write(tmp, sprite([["..", "oo"], ["..", "oo"]])))
            self.assertTrue(any("identical" in w for w in sprites.warnings(data)))


class RenderTests(unittest.TestCase):
    def test_png_header_and_size(self):
        png = sprites.png_bytes([[(1, 2, 3, 255)] * 3] * 2, 3, 2)
        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
        width, height = struct.unpack(">II", png[16:24])
        self.assertEqual((width, height), (3, 2))
        start = png.index(b"IDAT") + 4
        length = struct.unpack(">I", png[start - 8:start - 4])[0]
        raw = zlib.decompress(png[start:start + length])
        self.assertEqual(len(raw), 2 * (1 + 3 * 4))

    def test_render_writes_frames_and_sheets(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = sprites.load(ROOT / "examples" / "detective.json")
            written = sprites.render(data, tmp, 4, (58, 58, 58, 255))
            names = {p.name for p in written}
            self.assertIn("detective_sheet.png", names)
            self.assertIn("detective_sheet_x4.png", names)
            self.assertEqual(len(names), 2 + 4 + 2)


if __name__ == "__main__":
    unittest.main()
