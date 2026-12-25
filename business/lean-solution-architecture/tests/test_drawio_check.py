"""Run from the skill folder: python -m unittest discover -s tests"""

import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import drawio_check  # noqa: E402

EDGE = "edgeStyle=orthogonalEdgeStyle;html=1;endArrow=blockThin;"
BOX = "rounded=1;whiteSpace=wrap;html=1;fontSize=11;"
TITLE = "text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=top;whiteSpace=wrap;"
BOUNDARY = "rounded=1;dashed=1;fillColor=none;html=1;"


def box(cid, x, y, w=240, h=120, label="", style=BOX, parent="1"):
    return (f'<object placeholders="1" c4Name="{label or cid}" c4Type="Container" '
            f'label="&lt;b&gt;%c4Name%&lt;/b&gt;" id="{cid}">'
            f'<mxCell style="{style}" vertex="1" parent="{parent}">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell></object>')


def edge(cid, src, tgt, ports=(1, 0.5, 0, 0.5), points=(), style=EDGE):
    port = "" if ports is None else "exitX={};exitY={};entryX={};entryY={};".format(*ports)
    pts = "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in points)
    array = f'<Array as="points">{pts}</Array>' if points else ""
    return (f'<mxCell id="{cid}" style="{style}{port}" edge="1" parent="1" source="{src}" target="{tgt}">'
            f'<mxGeometry relative="1" as="geometry">{array}</mxGeometry></mxCell>')


def page(*cells, width=1400, height=900, compressed=False):
    title = (f'<mxCell id="title" value="Test view, 2026-12-25" style="{TITLE}" vertex="1" parent="1">'
             f'<mxGeometry x="40" y="0" width="600" height="40" as="geometry"/></mxCell>')
    flag = ' compressed="true"' if compressed else ""
    model = (f'<mxGraphModel pageWidth="{width}" pageHeight="{height}"><root><mxCell id="0"/>'
             f'<mxCell id="1" parent="0"/>{title}{"".join(cells)}</root></mxGraphModel>')
    return f'<mxfile><diagram id="v" name="View"{flag}>{"" if compressed else model}</diagram></mxfile>'


class DrawioCheckTest(unittest.TestCase):
    def run_check(self, xml):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "v.drawio"
            path.write_text(xml, encoding="utf-8")
            return drawio_check.check_file(str(path))

    def assertWarns(self, result, text):
        self.assertTrue(any(text in w for w in result["warnings"]), result["warnings"])

    def assertNoWarning(self, result, text):
        self.assertFalse(any(text in w for w in result["warnings"]), result["warnings"])

    # a row of three boxes: a at 40, b at 360, c at 680
    ROW = (box("a", 40, 80), box("b", 360, 80), box("c", 680, 80))

    def test_clean_view_has_no_findings(self):
        result = self.run_check(page(*self.ROW, edge("e1", "a", "b"), edge("e2", "b", "c")))
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["warnings"], [])

    def test_edge_through_a_box_on_the_same_row(self):
        # the lesson of the skill: a -> c straight across b
        result = self.run_check(page(*self.ROW, edge("e1", "a", "c")))
        self.assertWarns(result, "edge 'e1' runs through box 'b'")

    def test_waypoints_around_the_box_fix_it(self):
        result = self.run_check(page(*self.ROW, edge("e1", "a", "c", ports=(0.5, 1, 0.5, 1),
                                                    points=[(160, 260), (800, 260)])))
        self.assertEqual(result["warnings"], [])

    def test_edge_along_a_box_border_is_not_inside(self):
        # runs exactly on b's bottom edge (y=200)
        result = self.run_check(page(*self.ROW, edge("e1", "a", "c", ports=(1, 1, 0, 1))))
        self.assertNoWarning(result, "runs through box")

    def test_edge_back_through_its_own_source(self):
        # leaves a on its right side, then goes back left across a
        result = self.run_check(page(box("a", 400, 80), box("b", 40, 400),
                                     edge("e1", "a", "b", ports=(1, 0.5, 0.5, 0),
                                          points=[(660, 140), (660, 120), (160, 120)])))
        self.assertWarns(result, "runs back through its own source 'a'")

    def test_crossing_edges(self):
        cells = (box("a", 40, 80), box("b", 680, 80), box("c", 360, 400), box("d", 360, 700, h=100),
                 edge("e1", "a", "b"),                         # horizontal at y=140
                 edge("e2", "c", "d", ports=(0.5, 1, 0.5, 0)),  # vertical below, no crossing
                 edge("e3", "d", "c", ports=(1, 0.5, 1, 0.5), points=[(640, 750), (640, 60), (620, 60)]))
        result = self.run_check(page(*cells))
        self.assertWarns(result, "edges 'e1' and 'e3' cross")
        self.assertNoWarning(result, "'e2' cross")

    def test_edges_sharing_a_port_do_not_cross(self):
        cells = (box("a", 40, 80), box("b", 680, 80), box("c", 680, 400),
                 edge("e1", "a", "b"), edge("e2", "a", "c", points=[(400, 140), (400, 460)]))
        result = self.run_check(page(*cells))
        self.assertNoWarning(result, "cross")

    def test_overlapping_boxes(self):
        result = self.run_check(page(box("a", 40, 80), box("b", 200, 120)))
        self.assertWarns(result, "boxes 'a' and 'b' overlap")

    def test_touching_boxes_do_not_overlap(self):
        result = self.run_check(page(box("a", 40, 80), box("b", 280, 80)))
        self.assertNoWarning(result, "overlap")

    def test_box_sticking_out_of_its_boundary(self):
        cells = ('<mxCell id="bd" value="" style="' + BOUNDARY + '" vertex="1" parent="1">'
                 '<mxGeometry x="20" y="300" width="300" height="200" as="geometry"/></mxCell>',
                 box("in", 40, 320), box("out", 300, 320))
        result = self.run_check(page(*cells))
        self.assertWarns(result, "box 'out' is partly inside boundary 'bd'")
        self.assertNoWarning(result, "'in'")

    def test_label_too_long_for_the_box(self):
        long_text = " ".join(["description"] * 60)
        cells = (f'<object placeholders="1" c4Name="Worker" c4Description="{long_text}" id="w" '
                 f'label="&lt;b&gt;%c4Name%&lt;/b&gt;&lt;br&gt;%c4Description%">'
                 f'<mxCell style="{BOX}" vertex="1" parent="1">'
                 f'<mxGeometry x="40" y="80" width="240" height="120" as="geometry"/></mxCell></object>',)
        result = self.run_check(page(*cells))
        self.assertWarns(result, "label of 'w' needs about")

    def test_short_label_fits(self):
        result = self.run_check(page(box("a", 40, 80, label="Web app")))
        self.assertNoWarning(result, "label of")

    def test_word_wider_than_the_box(self):
        result = self.run_check(page(box("a", 40, 80, w=120, label="Supercalifragilisticexpialidocious")))
        self.assertWarns(result, "is wider than the box")

    def test_bigger_font_needs_more_room(self):
        label = "&lt;font style=&quot;font-size: 40px&quot;&gt;one two three four five six&lt;/font&gt;"
        cells = (f'<mxCell id="t" value="{label}" style="{BOX}" vertex="1" parent="1">'
                 f'<mxGeometry x="40" y="80" width="240" height="60" as="geometry"/></mxCell>',)
        self.assertWarns(self.run_check(page(*cells)), "label of 't'")

    def test_diagonal_step_from_a_port_bends_by_the_port_side(self):
        # leaves a's right side: draw.io goes horizontal first, so the vertical-first bend
        # (which would cut through blocker) is not the route
        cells = (box("a", 40, 80), box("blocker", 40, 300), box("b", 680, 400),
                 edge("e1", "a", "b", ports=(1, 0.5, 0.5, 0), points=[(800, 300)]))
        result = self.run_check(page(*cells))
        self.assertNoWarning(result, "blocker")
        self.assertNoWarning(result, "diagonal step")

    def test_diagonal_step_between_waypoints_is_flagged(self):
        cells = (box("a", 40, 80), box("b", 680, 500),
                 edge("e1", "a", "b", ports=(0.5, 1, 0, 0.5), points=[(160, 300), (400, 560)]))
        self.assertWarns(self.run_check(page(*cells)), "diagonal step")

    def test_edge_without_ports_cannot_be_checked(self):
        result = self.run_check(page(*self.ROW, edge("e1", "a", "c", ports=None)))
        self.assertWarns(result, "edge 'e1' cannot be checked")

    def test_title_gap_and_page_size(self):
        result = self.run_check(page(box("a", 40, 60), box("b", 1200, 700), width=1169, height=827))
        self.assertWarns(result, "'a' starts at y=60")
        self.assertWarns(result, "page 1169x827 is smaller")

    def test_missing_target_and_duplicate_id_are_errors(self):
        result = self.run_check(page(*self.ROW, box("a", 40, 600), edge("e1", "a", "nowhere")))
        self.assertTrue(any("'nowhere' does not exist" in e for e in result["errors"]))
        self.assertTrue(any("id 'a' is used 2 times" in e for e in result["errors"]))

    def test_compressed_and_broken_files_are_errors(self):
        self.assertIn("compressed", self.run_check(page(compressed=True))["errors"][0])
        self.assertIn("cannot read", self.run_check("<mxfile><diagram>")["errors"][0])

    def test_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            warn = Path(tmp) / "warn.drawio"
            warn.write_text(page(*self.ROW, edge("e1", "a", "c")), encoding="utf-8")
            bad = Path(tmp) / "bad.drawio"
            bad.write_text(page(*self.ROW, edge("e1", "a", "nowhere")), encoding="utf-8")
            with redirect_stdout(io.StringIO()) as out:
                self.assertEqual(drawio_check.main([str(warn)]), 0)
                self.assertEqual(drawio_check.main([str(bad)]), 1)
                self.assertEqual(drawio_check.main([str(warn), "--json"]), 0)
            self.assertIn("warning: edge 'e1' runs through box 'b'", out.getvalue())


if __name__ == "__main__":
    unittest.main()
