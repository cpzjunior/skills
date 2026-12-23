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

PALETTE = {".": "transparent", "o": "#000000", "a": "#402020", "b": "#806040", "c": "#c0a070",
           "x": "#2040a0"}


def write(tmp, data):
    path = Path(tmp) / "s.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def sprite(frames, size=None, materials=None, **extra):
    size = size or [len(frames[0][0]), len(frames[0])]
    data = {"name": "t", "size": size, "palette": PALETTE,
            "animations": {"idle": {"frames": frames, **extra}}}
    if materials is not None:
        data["materials"] = materials
    return data


def loaded(data):
    with tempfile.TemporaryDirectory() as tmp:
        return sprites.load(write(tmp, data))


def warns(data, word):
    return [w for w in sprites.warnings(loaded(data)) if word in w]


class LoadTests(unittest.TestCase):
    def test_example_has_no_warnings(self):
        data = sprites.load(ROOT / "examples" / "detective.json")
        self.assertEqual(sprites.warnings(data), [])

    def test_wrong_width_is_an_error(self):
        with self.assertRaisesRegex(sprites.SpriteError, "columns"):
            loaded(sprite([["o", ".."]], size=[2, 2]))

    def test_unknown_color_is_an_error(self):
        with self.assertRaisesRegex(sprites.SpriteError, "not in the palette"):
            loaded(sprite([["oz", ".."]]))

    def test_bad_hex_is_an_error(self):
        with self.assertRaises(sprites.SpriteError):
            sprites.parse_color("#12345")

    def test_pivot_outside_grid_is_an_error(self):
        with self.assertRaisesRegex(sprites.SpriteError, "pivot"):
            loaded({**sprite([["..", "oo"]]), "pivot": [2, 1]})

    def test_bad_facing_is_an_error(self):
        with self.assertRaisesRegex(sprites.SpriteError, "facing"):
            loaded({**sprite([["..", "oo"]]), "facing": "up"})


class WarningTests(unittest.TestCase):
    def test_moving_baseline_warns(self):
        self.assertTrue(warns(sprite([["..", "oo"], ["oo", ".."]]), "baseline"))

    def test_airborne_allows_moving_baseline(self):
        self.assertFalse(warns(sprite([["..", "oo"], ["oo", ".."]], airborne=True), "baseline"))

    def test_frame_identical_to_previous_warns(self):
        found = warns(sprite([["..", "oo"], ["..", "oo"]]), "identical")
        self.assertEqual(len(found), 1)
        self.assertIn("idle[1]", found[0])

    def test_changed_frame_does_not_warn(self):
        self.assertFalse(warns(sprite([["..", "oo"], ["o.", "oo"]]), "identical"))

    def test_nearly_identical_frame_warns(self):
        base = ["b" * 10] * 10                      # 100 opaque pixels
        one_pixel = ["c" + "b" * 9] + ["b" * 10] * 9  # 1% changed
        found = warns(sprite([base, one_pixel]), "changes only")
        self.assertEqual(len(found), 1)
        self.assertIn("idle[1]", found[0])
        self.assertIn("1.0%", found[0])

    def test_frame_changing_three_percent_or_more_does_not_warn(self):
        base = ["b" * 10] * 10
        three = ["ccc" + "b" * 7] + ["b" * 10] * 9   # exactly 3% changed
        self.assertFalse(warns(sprite([base, three]), "changes only"))

    def test_identical_frame_is_not_also_reported_as_nearly_identical(self):
        found = warns(sprite([["..", "oo"], ["..", "oo"]]), "idle[1]")
        self.assertEqual(len(found), 1)

    def test_changed_share_counts_pixels_opaque_in_either_frame(self):
        self.assertEqual(sprites.changed_share(["o.", ".."], [".o", ".."]), 1.0)
        self.assertEqual(sprites.changed_share(["oo", ".."], ["oo", ".."]), 0.0)
        self.assertEqual(sprites.changed_share(["oooo"], ["ooob"]), 0.25)

    def test_floating_pixel_warns(self):
        frame = ["o....", ".....", "..ooo", "..ooo"]
        self.assertTrue(warns(sprite([frame]), "detached"))

    def test_noisy_specks_warn(self):
        frame = ["aobob", "ooooo", "ooooo", "cooox"]  # single pixels scattered on the edge
        self.assertTrue(warns(sprite([frame]), "noise"))

    def test_dot_inside_a_color_is_not_noise(self):
        frame = ["bbbbb", "bbobb", "bbbbb", "bbbbb"]  # an eye or a button
        self.assertEqual(sprites.orphans(frame), [(2, 1, "dot")])
        self.assertFalse(warns(sprite([frame]), "noise"))

    def test_tone_of_the_same_ramp_is_not_an_orphan(self):
        frame = ["obcbo", "ocbao", "oabco", "ooooo"]
        self.assertTrue(sprites.orphans(frame))
        self.assertEqual(sprites.orphans(frame, {"cloth": "abc"}), [])

    def test_pure_black_outline_warns(self):
        frame = [".ooo.", "obbbo", "obcbo", ".ooo."]
        self.assertTrue(warns(sprite([frame]), "outline"))

    def test_selective_outline_does_not_warn(self):
        frame = [".aaa.", "abbbx", "abcbx", ".xxx."]
        self.assertFalse(warns(sprite([frame]), "outline"))

    def test_missing_materials_warns(self):
        self.assertTrue(warns(sprite([["..", "oo"]]), "materials"))

    def test_material_with_two_tones_warns(self):
        found = warns(sprite([["ab", "ab"]], materials={"coat": "abc"}), "tone")
        self.assertEqual(len(found), 1)
        self.assertIn("coat", found[0])

    def test_material_with_three_tones_passes(self):
        self.assertFalse(warns(sprite([["ab", "cb"]], materials={"coat": "abc"}), "tone"))

    def test_material_with_unknown_key_is_an_error(self):
        with self.assertRaisesRegex(sprites.SpriteError, "material"):
            loaded(sprite([["ab", "cb"]], materials={"coat": "abz"}))

    def test_symmetric_front_pose_warns(self):
        frame = [".obo.", "obcbo", ".obo.", ".o.o."]
        self.assertTrue(warns(sprite([frame]), "symmetric"))

    def test_off_center_symmetric_pose_still_warns(self):
        frame = ["..obo", ".obcb", "..obo", "..o.o"]
        self.assertGreaterEqual(sprites.symmetry(frame), sprites.SYMMETRY_LIMIT)

    def test_asymmetric_pose_does_not_warn(self):
        frame = ["..ob.", ".obcc", "obbo.", "o..o."]
        self.assertFalse(warns(sprite([frame]), "symmetric"))

    def test_old_front_facing_detective_warns(self):
        frame = ["....oooo....", "...ohhhho...", "..ohhhhhho..", ".oooooooooo.",
                 "...osssso...", "...oseseo...", "...ossssoo..", "..occccco...",
                 ".occccccco..", ".ocbccccco..", ".occccccco..", ".occccccco..",
                 "..occccco...", "..opo.opo...", "..opo.opo...", ".oooo.oooo.."]
        palette = {".": "transparent", "o": "#1b1b24", "h": "#5a4632", "s": "#e8b48a",
                   "e": "#1b1b24", "c": "#8c6d3f", "b": "#c9a86a", "p": "#2f3550"}
        data = {**sprite([frame]), "palette": palette}
        found = sprites.warnings(loaded(data))
        for word in ("materials", "outline", "symmetric"):
            self.assertTrue(any(word in w for w in found), word)


class PivotTests(unittest.TestCase):
    def setUp(self):
        self.data = sprites.load(ROOT / "examples" / "detective.json")

    def test_mirrored_pivot_is_width_minus_one_minus_x(self):
        width = self.data["size"][0]
        x = self.data["pivot"][0]
        self.assertEqual(sprites.pivot_x(self.data, False), x)
        self.assertEqual(sprites.pivot_x(self.data, True), width - 1 - x)

    def test_character_does_not_slide_when_it_turns(self):
        world_x, world_y, scale = 300, 200, 2
        width = self.data["size"][0]
        frame = self.data["animations"]["idle"]["frames"][0]
        flipped = sprites.mirror(frame)
        left, top = sprites.top_left(self.data, world_x, world_y, False, scale)
        left_m, top_m = sprites.top_left(self.data, world_x, world_y, True, scale)
        self.assertEqual(top, top_m)
        px, py = self.data["pivot"]
        # The pivot pixel lands on the same screen column in both facings.
        self.assertEqual(left + px * scale, left_m + (width - 1 - px) * scale)
        self.assertEqual(frame[py][px], flipped[py][width - 1 - px])
        # Every pixel lands mirrored around the pivot pixel: nothing shifts sideways.
        for y, row in enumerate(frame):
            for x, key in enumerate(row):
                if key == ".":
                    continue
                screen = left + x * scale
                screen_m = left_m + (width - 1 - x) * scale
                self.assertEqual(flipped[y][width - 1 - x], key)
                self.assertEqual(screen + screen_m, 2 * (left + px * scale))

    def test_report_gives_both_offsets(self):
        text = "\n".join(sprites.pivot_report(self.data, 2))
        px = self.data["pivot"][0]
        mirrored = self.data["size"][0] - 1 - px
        self.assertIn(f"x - {px * 2}", text)
        self.assertIn(f"x - {mirrored * 2}", text)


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

    def test_render_writes_frames_and_all_views(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = sprites.load(ROOT / "examples" / "detective.json")
            written = sprites.render(data, tmp, 4, (58, 58, 58, 255))
            names = {p.name for p in written}
            for view in ("sheet", "sheet_x4", "silhouette_x4", "gray_x4"):
                self.assertIn(f"detective_{view}.png", names)
            frames = sum(len(s["frames"]) for s in data["animations"].values())
            self.assertEqual(len(names), frames + 4)

    def test_one_x_sheet_has_one_pixel_gap(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = sprites.load(ROOT / "examples" / "detective.json")
            sprites.render(data, tmp, 4, (58, 58, 58, 255))
            png = (Path(tmp) / "detective_sheet.png").read_bytes()
            width, height = struct.unpack(">II", png[16:24])
            w, h = data["size"]
            columns = max(len(s["frames"]) for s in data["animations"].values())
            self.assertEqual((width, height), (columns * (w + 1), len(data["animations"]) * (h + 1)))

    def test_silhouette_has_one_opaque_color(self):
        palette = sprites.silhouette_palette(loaded(sprite([[".a", "bc"]]))["_palette"])
        self.assertEqual({v for v in palette.values() if v[3]}, {sprites.SILHOUETTE})

    def test_gray_keeps_light_order(self):
        palette = sprites.gray_palette(loaded(sprite([[".a", "bc"]]))["_palette"])
        self.assertLess(palette["a"][0], palette["b"][0])
        self.assertLess(palette["b"][0], palette["c"][0])
        self.assertTrue(all(v[0] == v[1] == v[2] for v in palette.values()))


if __name__ == "__main__":
    unittest.main()
