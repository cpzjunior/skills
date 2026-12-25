"""Check draw.io files for the layout problems listed in references/drawio.md.

usage: python scripts/drawio_check.py view.drawio [more.drawio ...] [--json]

Errors make the file unusable or the check impossible: it does not parse, it is compressed,
an id repeats, or an edge points at a cell that does not exist. They exit with code 1.

Warnings are layout findings: boxes that overlap, a box sticking out of its boundary, an
edge that runs through a box, two edges that cross, a label that does not fit its box, the
title gap and the page size. They exit with code 0, because the geometry is estimated: fix
each one or say why it is fine.
"""

import html
import json
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

MARGIN = 2.0          # px a line may run along a box edge before it counts as inside
CHAR_WIDTH = 0.55     # average glyph width as a share of the font size (sans serif)
BOLD_WIDTH = 0.60
LINE_HEIGHT = 1.2
TEXT_PADDING = 4.0    # px kept free on each side of a label
TEXT_SLACK = 1.10     # warn only when the estimate passes the space by more than 10%


# ---------------------------------------------------------------- reading the file

def parse_style(text):
    """'rounded=1;text;fillColor=none' -> {'rounded': '1', 'text': '', ...}"""
    style = {}
    for part in (text or "").split(";"):
        part = part.strip()
        if not part:
            continue
        key, _, value = part.partition("=")
        style[key] = value
    return style


def _num(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


class Cell:
    def __init__(self, element):
        if element.tag in ("object", "UserObject"):
            self.attrs = dict(element.attrib)
            inner = element.find("mxCell")
            if inner is None:
                inner = ET.Element("mxCell")
        else:
            self.attrs = {}
            inner = element
        self.id = element.get("id")
        self.style_text = inner.get("style") or ""
        self.style = parse_style(self.style_text)
        self.vertex = inner.get("vertex") == "1"
        self.edge = inner.get("edge") == "1"
        self.parent = inner.get("parent")
        self.source = inner.get("source")
        self.target = inner.get("target")
        self.value = inner.get("value")
        geo = inner.find("mxGeometry")
        self.x = self.y = self.w = self.h = 0.0
        self.points = []
        if geo is not None:
            self.x, self.y = _num(geo.get("x")), _num(geo.get("y"))
            self.w, self.h = _num(geo.get("width")), _num(geo.get("height"))
            array = geo.find("Array")
            if array is not None:
                self.points = [(_num(p.get("x")), _num(p.get("y"))) for p in array.findall("mxPoint")]
        self.box = None  # absolute (x1, y1, x2, y2), set by Page


class Page:
    def __init__(self, name, model):
        self.name = name
        self.page_width = _num(model.get("pageWidth"))
        self.page_height = _num(model.get("pageHeight"))
        root = model.find("root")
        self.cells = [Cell(el) for el in (list(root) if root is not None else [])]
        self.by_id = {}
        for cell in self.cells:
            self.by_id.setdefault(cell.id, cell)
        for cell in self.cells:
            if cell.vertex:
                ox, oy = self.offset(cell.parent)
                cell.box = (ox + cell.x, oy + cell.y, ox + cell.x + cell.w, oy + cell.y + cell.h)

    def offset(self, parent_id):
        """Absolute position of a parent vertex; 0,0 for the layer cells."""
        x = y = 0.0
        seen = set()
        cell = self.by_id.get(parent_id)
        while cell is not None and cell.vertex and cell.id not in seen:
            seen.add(cell.id)
            x, y = x + cell.x, y + cell.y
            cell = self.by_id.get(cell.parent)
        return x, y


def load(path):
    """Return (pages, errors). Errors here stop the layout checks for the file."""
    errors = []
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as exc:
        return [], [f"cannot read the file as XML: {exc}"]
    diagrams = root.findall("diagram") if root.tag == "mxfile" else []
    models = []
    if root.tag == "mxGraphModel":
        models.append(("page 1", root))
    for index, diagram in enumerate(diagrams, 1):
        name = diagram.get("name") or f"page {index}"
        model = diagram.find("mxGraphModel")
        if diagram.get("compressed") == "true" or model is None:
            errors.append(f"{name}: the diagram is compressed; save it uncompressed so it can be read and checked")
            continue
        models.append((name, model))
    if not models and not errors:
        errors.append("no mxGraphModel found")
    return [Page(name, model) for name, model in models], errors


# ---------------------------------------------------------------- roles of the boxes

def is_boundary(cell):
    if "Boundary" in cell.attrs.get("c4Type", ""):
        return True
    return cell.style.get("dashed") == "1" and cell.style.get("fillColor") == "none"


def is_text(cell):
    return "text" in cell.style and cell.style.get("strokeColor", "none") == "none"


def is_layer(cell):
    return not cell.vertex and not cell.edge


# ---------------------------------------------------------------- geometry helpers

def overlap(a, b, tolerance=1.0):
    return (a[0] + tolerance < b[2] and b[0] + tolerance < a[2]
            and a[1] + tolerance < b[3] and b[1] + tolerance < a[3])


def contains(outer, inner):
    return (inner[0] >= outer[0] - 0.5 and inner[1] >= outer[1] - 0.5
            and inner[2] <= outer[2] + 0.5 and inner[3] <= outer[3] + 0.5)


def enters(segment, box, margin=MARGIN):
    """True when the segment passes through the box's inside, shrunk by margin.

    Clips the segment against the shrunk box (parametric clipping); a segment that only
    touches or runs along an edge stays outside.
    """
    (x1, y1), (x2, y2) = segment
    left, top, right, bottom = box[0] + margin, box[1] + margin, box[2] - margin, box[3] - margin
    if left >= right or top >= bottom:
        return False
    dx, dy = x2 - x1, y2 - y1
    t_in, t_out = 0.0, 1.0
    for p, q in ((-dx, x1 - left), (dx, right - x1), (-dy, y1 - top), (dy, bottom - y1)):
        if abs(p) < 1e-9:
            if q <= 0:
                return False
            continue
        t = q / p
        if p < 0:
            t_in = max(t_in, t)
        else:
            t_out = min(t_out, t)
        if t_in >= t_out:
            return False
    return t_out - t_in > 1e-6


def _turn(a, b, c):
    value = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return 0 if abs(value) < 1e-6 else (1 if value > 0 else -1)


def crosses(s1, s2):
    """True when two segments cross at a point inside both (not at an end, not collinear)."""
    a, b = s1
    c, d = s2
    t1, t2, t3, t4 = _turn(a, b, c), _turn(a, b, d), _turn(c, d, a), _turn(c, d, b)
    return 0 not in (t1, t2, t3, t4) and t1 != t2 and t3 != t4


# ---------------------------------------------------------------- edge routes

def _port(box, fx, fy):
    return (box[0] + fx * (box[2] - box[0]), box[1] + fy * (box[3] - box[1]))


def _side_is_vertical(fx, fy):
    """A port on the left or right side leaves horizontally; on the top or bottom, vertically."""
    if fx in (0.0, 1.0):
        return False
    if fy in (0.0, 1.0):
        return True
    return None


def routes(page, edge):
    """Possible routes of an edge, each a list of points.

    Returns ([], reason) when the route cannot be rebuilt. An orthogonal edge with a
    diagonal step between waypoints has two possible bends, so both are returned.
    """
    src, tgt = page.by_id.get(edge.source), page.by_id.get(edge.target)
    if src is None or tgt is None or src.box is None or tgt.box is None:
        return [], "it is not attached to two boxes"
    keys = ("exitX", "exitY", "entryX", "entryY")
    if any(k not in edge.style for k in keys):
        return [], "it has no fixed ports (exitX, exitY, entryX, entryY)"
    ex, ey, nx, ny = (_num(edge.style[k]) for k in keys)
    ox, oy = page.offset(edge.parent)
    points = [_port(src.box, ex, ey)] + [(ox + x, oy + y) for x, y in edge.points] + [_port(tgt.box, nx, ny)]
    if edge.style.get("edgeStyle") not in ("orthogonalEdgeStyle", "elbowEdgeStyle"):
        return [points], None
    variants = [[points[0]]]
    last = len(points) - 1
    for i in range(1, len(points)):
        (x1, y1), (x2, y2) = points[i - 1], points[i]
        if abs(x1 - x2) < 0.5 or abs(y1 - y2) < 0.5:
            for v in variants:
                v.append((x2, y2))
            continue
        vertical_first = None
        if i == 1:
            vertical_first = _side_is_vertical(ex, ey)
        if i == last and vertical_first is None:
            entry_vertical = _side_is_vertical(nx, ny)
            if entry_vertical is not None:
                vertical_first = not entry_vertical
        bends = [(x1, y2)] if vertical_first else [(x2, y1)] if vertical_first is False else [(x2, y1), (x1, y2)]
        new = []
        for v in variants:
            for bend in bends:
                new.append(v + [bend, (x2, y2)])
        variants = new
    return variants, None


def segments(points):
    return list(zip(points, points[1:]))


# ---------------------------------------------------------------- label size

def label_text(cell):
    text = cell.attrs.get("label") if cell.attrs else None
    if text is None:
        text = cell.value or ""
    if cell.attrs.get("placeholders") == "1":
        text = re.sub(r"%([A-Za-z0-9_]+)%", lambda m: cell.attrs.get(m.group(1), ""), text)
    return text


class _Runs(HTMLParser):
    """Splits an HTML label into lines of (text, font size, bold)."""

    BLOCK = {"div", "p", "br", "li", "tr", "h1", "h2", "h3"}

    def __init__(self, size, bold):
        super().__init__(convert_charrefs=True)
        self.stack = [(size, bold)]
        self.lines = [[]]

    def _new_line(self):
        if self.lines[-1]:
            self.lines.append([])

    def handle_starttag(self, tag, attrs):
        size, bold = self.stack[-1]
        attrs = dict(attrs)
        match = re.search(r"font-size:\s*([\d.]+)px", attrs.get("style") or "")
        if match:
            size = float(match.group(1))
        if tag == "font" and attrs.get("size"):
            size = {"1": 10, "2": 13, "3": 16, "4": 18, "5": 24, "6": 32, "7": 48}.get(attrs["size"], size)
        if tag in ("b", "strong", "h1", "h2", "h3") or "bold" in (attrs.get("style") or ""):
            bold = True
        if tag == "br":
            if self.lines[-1]:
                self.lines.append([])
            else:
                self.lines[-1].append(("", size, bold))
                self.lines.append([])
            return
        if tag in self.BLOCK:
            self._new_line()
        self.stack.append((size, bold))

    def handle_endtag(self, tag):
        if tag == "br":
            return
        if len(self.stack) > 1:
            self.stack.pop()
        if tag in self.BLOCK:
            self._new_line()

    def handle_data(self, data):
        if data:
            size, bold = self.stack[-1]
            self.lines[-1].append((data, size, bold))


def text_lines(cell):
    size = _num(cell.style.get("fontSize"), 11.0)
    bold = _num(cell.style.get("fontStyle"), 0) % 2 == 1
    text = label_text(cell)
    if cell.style.get("html") == "1":
        parser = _Runs(size, bold)
        parser.feed(text)
        parser.close()
        lines = [line for line in parser.lines]
    else:
        lines = [[(part, size, bold)] for part in html.unescape(text).split("\n")]
    while lines and not any(t.strip() for t, _, _ in lines[-1]):
        lines.pop()
    return lines


def text_area(cell):
    """The part of the box draw.io puts the label in, as (width, height)."""
    w, h = cell.w, cell.h
    shape = cell.style.get("shape", "")
    if shape == "mxgraph.c4.person2":
        h = h * 2 / 3                      # the label sits in the body, under the head
    elif shape.startswith("cylinder") and cell.style.get("boundedLbl") == "1":
        h = h - 2 * _num(cell.style.get("size"), 15.0)
    spacing = _num(cell.style.get("spacing"), 2.0)
    pad = max(TEXT_PADDING, spacing)
    return w - 2 * pad, h - 2 * pad


def estimate(lines, width):
    """Estimated (height, widest unbreakable word) of the label wrapped to width."""
    height, widest = 0.0, ("", 0.0)
    for line in lines:
        line_size = max((s for _, s, _ in line), default=11.0)
        words = []
        for text, size, bold in line:
            factor = BOLD_WIDTH if bold else CHAR_WIDTH
            for word in text.split():
                words.append((word, len(word) * size * factor, size * factor))
        if not words:
            height += line_size * LINE_HEIGHT
            continue
        rows, used = 1, 0.0
        for word, word_width, space in words:
            if word_width > widest[1]:
                widest = (word, word_width)
            needed = word_width if used == 0 else used + space + word_width
            if needed > width and used > 0:
                rows += 1
                used = word_width
            else:
                used = needed
        height += rows * line_size * LINE_HEIGHT
    return height, widest


# ---------------------------------------------------------------- the checks

def check_page(page):
    errors, warnings = [], []
    seen = {}
    for cell in page.cells:
        seen[cell.id] = seen.get(cell.id, 0) + 1
    for cid, count in sorted(seen.items(), key=lambda kv: str(kv[0])):
        if count > 1:
            errors.append(f"id '{cid}' is used {count} times")
    edges = [c for c in page.cells if c.edge]
    for edge in edges:
        for role in ("source", "target"):
            ref = getattr(edge, role)
            if ref and ref not in page.by_id:
                errors.append(f"edge '{edge.id}': {role} '{ref}' does not exist")

    vertices = [c for c in page.cells if c.vertex and c.box is not None]
    texts = [c for c in vertices if is_text(c)]
    boundaries = [c for c in vertices if is_boundary(c) and c not in texts]
    boxes = [c for c in vertices if c not in texts and c not in boundaries]

    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            if page.by_id.get(a.parent) is b or page.by_id.get(b.parent) is a:
                continue
            if overlap(a.box, b.box):
                warnings.append(f"boxes '{a.id}' and '{b.id}' overlap")

    for bd in boundaries:
        for c in boxes:
            if contains(bd.box, c.box):
                continue
            if c.parent == bd.id:
                warnings.append(f"box '{c.id}' belongs to boundary '{bd.id}' but sticks out of it")
            elif overlap(bd.box, c.box):
                warnings.append(f"box '{c.id}' is partly inside boundary '{bd.id}'")

    title = next((c for c in texts if c.id == "title"), texts[0] if texts else None)
    if title is None:
        warnings.append("no title text cell")
    else:
        limit = title.box[3] + 40
        for c in boxes + boundaries:
            if c.box[1] < limit:
                warnings.append(f"'{c.id}' starts at y={c.box[1]:.0f}, less than 40 px below the title (y={limit:.0f})")

    drawn = [c for c in vertices]
    if drawn and page.page_width and page.page_height:
        right = max(c.box[2] for c in drawn)
        bottom = max(c.box[3] for c in drawn)
        if right + 40 > page.page_width or bottom + 40 > page.page_height:
            warnings.append(f"page {page.page_width:.0f}x{page.page_height:.0f} is smaller than the content "
                            f"({right:.0f}x{bottom:.0f}) plus 40 px")

    route_of = {}
    for edge in edges:
        variants, reason = routes(page, edge)
        if not variants:
            if edge.source in page.by_id and edge.target in page.by_id:
                warnings.append(f"edge '{edge.id}' cannot be checked: {reason}")
            continue
        if len(variants) > 1:
            warnings.append(f"edge '{edge.id}' has a diagonal step between waypoints; add a waypoint at the bend "
                            f"so the route is fixed (both bends were checked)")
        route_of[edge.id] = variants[0]
        for c in boxes:
            hit = [any(enters(s, c.box) for s in segments(v)) for v in variants]
            if all(hit):
                if c.id in (edge.source, edge.target):
                    warnings.append(f"edge '{edge.id}' runs back through its own {'source' if c.id == edge.source else 'target'} '{c.id}'")
                else:
                    warnings.append(f"edge '{edge.id}' runs through box '{c.id}'")

    ids = list(route_of)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            count = sum(crosses(s1, s2) for s1 in segments(route_of[a]) for s2 in segments(route_of[b]))
            if count:
                warnings.append(f"edges '{a}' and '{b}' cross{'' if count == 1 else f' {count} times'}")

    for c in boxes + texts:
        lines = text_lines(c)
        if not lines:
            continue
        width, height = text_area(c)
        if width <= 0 or height <= 0:
            continue
        needed, (word, word_width) = estimate(lines, width)
        if word_width > width * TEXT_SLACK:
            warnings.append(f"label of '{c.id}': the word '{word}' is wider than the box (about {word_width:.0f} px of {width:.0f})")
        if needed > height * TEXT_SLACK:
            warnings.append(f"label of '{c.id}' needs about {needed:.0f} px of height and the box gives {height:.0f}")

    summary = f"{len(boxes)} boxes, {len(boundaries)} boundaries, {len(edges)} edges"
    return errors, warnings, summary


def check_file(path):
    pages, errors = load(path)
    result = {"file": path, "errors": list(errors), "warnings": [], "pages": []}
    for page in pages:
        page_errors, page_warnings, summary = check_page(page)
        prefix = f"{page.name}: " if len(pages) > 1 else ""
        result["errors"] += [prefix + e for e in page_errors]
        result["warnings"] += [prefix + w for w in page_warnings]
        result["pages"].append(f"{page.name}: {summary}")
    return result


def main(argv):
    as_json = "--json" in argv
    paths = [a for a in argv if a != "--json"]
    if not paths:
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    results = [check_file(p) for p in paths]
    if as_json:
        print(json.dumps(results, ensure_ascii=False, indent=1))
    else:
        for r in results:
            print(r["file"])
            for line in r["pages"]:
                print(f"  {line}")
            for e in r["errors"]:
                print(f"  error: {e}")
            for w in r["warnings"]:
                print(f"  warning: {w}")
            if not r["errors"] and not r["warnings"]:
                print("  no problems found")
    return 1 if any(r["errors"] for r in results) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
