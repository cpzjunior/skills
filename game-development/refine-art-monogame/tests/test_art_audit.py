"""Run from the skill folder: python -m unittest discover -s tests"""

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import art_audit  # noqa: E402

BG = (30, 30, 40, 255)


def canvas(w, h, color=BG):
    return [[color] * w for _ in range(h)]


def rect(rows, x0, y0, w, h, color):
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            rows[y][x] = color
    return rows


def measure(rows):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "img.png"
        art_audit.write_png(path, rows)
        return art_audit.audit_image(path)


def has(warnings, word):
    return any(word in w for w in warnings)


class RoundTrip(unittest.TestCase):
    def test_write_then_read(self):
        rows = rect(canvas(5, 4), 1, 1, 2, 2, (200, 10, 10, 128))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "r.png"
            art_audit.write_png(path, rows)
            self.assertEqual(art_audit.read_png(path), (5, 4, rows))


class Audit(unittest.TestCase):
    def test_default_colors_on_primitive_shapes(self):
        rows = rect(rect(canvas(64, 64), 4, 4, 20, 40, (255, 0, 0, 255)), 40, 4, 20, 40, (100, 149, 237, 255))
        m, w = measure(rows)
        self.assertGreater(m["default"], 0.9)
        self.assertIn("CornflowerBlue", m["default_names"])
        self.assertTrue(has(w, "default colors"))

    def test_background_in_default_color_is_not_counted(self):
        rows = rect(canvas(64, 64, (100, 149, 237, 255)), 10, 10, 8, 8, (90, 60, 50, 255))
        m, w = measure(rows)
        self.assertEqual(m["default"], 0.0)
        self.assertFalse(has(w, "default colors"))

    def test_gradient_reads_as_soft_edges(self):
        rows = [[(x, 40, 80, 255) for x in range(256)] for _ in range(4)]
        m, w = measure(rows)
        self.assertGreater(m["soft"], 0.9)
        self.assertTrue(has(w, "soft edges"))

    def test_hard_palette_has_no_soft_edges(self):
        rows = rect(rect(canvas(32, 32), 2, 2, 10, 10, (200, 120, 60, 255)), 16, 16, 10, 10, (60, 140, 90, 255))
        m, w = measure(rows)
        self.assertEqual(m["soft"], 0.0)
        self.assertFalse(has(w, "soft edges"))

    def test_low_contrast_palette_ramp_is_not_soft(self):
        rows = [[(40, 70, 110, 255) if (x // 8 + y // 8) % 2 else (52, 84, 124, 255)
                 for x in range(64)] for y in range(64)]
        m, w = measure(rows)
        self.assertEqual(m["soft"], 0.0)
        self.assertFalse(has(w, "soft edges"))

    def test_crop_audits_only_the_rectangle(self):
        rows = rect(canvas(64, 64), 0, 0, 64, 16, (255, 0, 0, 255))
        rows = rect(rows, 0, 0, 64, 8, (0, 0, 255, 255))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "img.png"
            art_audit.write_png(path, rows)
            full, _ = art_audit.audit_image(path)
            cropped, _ = art_audit.audit_image(path, (0, 20, 64, 40))
        self.assertGreater(full["default"], 0)
        self.assertEqual(cropped["default"], 0.0)
        self.assertEqual(cropped["size"], "64x40")
        self.assertEqual(art_audit.parse_crop("1,2,3,4"), (1, 2, 3, 4))
        with self.assertRaises(art_audit.ArtError):
            art_audit.parse_crop("1,2,0,4")

    def test_neon(self):
        rows = rect(canvas(32, 32, (0, 0, 0, 255)), 0, 0, 32, 12, (255, 20, 240, 255))
        m, w = measure(rows)
        self.assertTrue(has(w, "neon"))

    def test_near_duplicates(self):
        rows = rect(rect(canvas(32, 32), 0, 0, 16, 16, (120, 80, 60, 255)), 16, 0, 16, 16, (124, 83, 61, 255))
        m, w = measure(rows)
        self.assertEqual(len(m["near"]), 1)
        self.assertTrue(has(w, "near-duplicate"))

    def test_partial_alpha(self):
        rows = rect(canvas(16, 16, (0, 0, 0, 0)), 4, 4, 8, 8, (200, 100, 50, 255))
        rows[4][4] = (200, 100, 50, 120)
        m, w = measure(rows)
        self.assertGreater(m["alpha"], 0)
        self.assertTrue(has(w, "partial alpha"))

    def test_scaled_capture_has_blocks_and_mixed_scale_warns(self):
        clean = canvas(640, 8)
        for x in range(0, 640, 6):
            rect(clean, x, 0, 3, 8, (180, 90, 40, 255))
        m, w = measure(clean)
        self.assertEqual(m["block"], 3)
        self.assertFalse(has(w, "1-pixel runs"))
        broken = canvas(640, 8)
        for x in range(0, 639, 3):
            rect(broken, x, 0, 1, 8, (180, 90, 40, 255))
            rect(broken, x + 1, 0, 1, 8, (60, 120, 160, 255))
        m, w = measure(broken)
        self.assertTrue(has(w, "1-pixel runs"))

    def test_small_sprite_never_warns_about_runs(self):
        rows = canvas(20, 20)
        for x in range(0, 20, 2):
            rows[5][x] = (180, 90, 40, 255)
        _, w = measure(rows)
        self.assertFalse(has(w, "1-pixel runs"))

    def test_fully_transparent(self):
        m, w = measure(canvas(4, 4, (0, 0, 0, 0)))
        self.assertTrue(m["empty"])
        self.assertEqual(w, ["fully transparent"])


class Cli(unittest.TestCase):
    def test_audit_folder_and_compare(self):
        with tempfile.TemporaryDirectory() as tmp:
            before, after, out = Path(tmp, "before"), Path(tmp, "after"), Path(tmp, "cmp")
            before.mkdir()
            after.mkdir()
            art_audit.write_png(before / "menu.png", rect(canvas(10, 10), 0, 0, 4, 10, (255, 0, 0, 255)))
            art_audit.write_png(after / "menu.png", rect(canvas(10, 10), 0, 0, 4, 10, (170, 60, 50, 255)))
            art_audit.write_png(after / "only-after.png", canvas(10, 10))
            text = io.StringIO()
            with redirect_stdout(text):
                self.assertEqual(art_audit.main(["audit", str(before), "--json"]), 0)
            self.assertEqual(json.loads(text.getvalue())[0]["default_names"], ["Red"])
            text = io.StringIO()
            with redirect_stdout(text):
                self.assertEqual(art_audit.main(["compare", str(before), str(after), "--out", str(out)]), 0)
            self.assertIn("menu.png: 40.0% of pixels changed", text.getvalue())
            w, h, _ = art_audit.read_png(out / "menu_compare.png")
            self.assertEqual((w, h), (10 + art_audit.GAP + 10, 10))

    def test_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            err = io.StringIO()
            old, sys.stderr = sys.stderr, err
            try:
                self.assertEqual(art_audit.main(["audit", tmp]), 2)
                self.assertEqual(art_audit.main(["compare", tmp, tmp + "/missing", "--out", tmp]), 2)
            finally:
                sys.stderr = old


if __name__ == "__main__":
    unittest.main()
