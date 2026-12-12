"""Offline checks for the Milo coloring-book sources.

No third-party packages. The PDF fail-closed check imports make_pdf, which
imports reportlab and svglib only after it is called.
"""
import importlib.util
import os
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V3_DIR = ROOT / "Coloring_Books" / "Milo_36_Page_Prototype"
SVG_NS = "http://www.w3.org/2000/svg"


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def local(tag):
    return tag.split("}")[-1]


def geometry_ys(svg_path):
    """Y positions of drawn geometry. Text baselines and the page rect are skipped."""
    tree = ET.parse(svg_path)
    ys = []
    for el in tree.iter():
        kind = local(el.tag)
        if kind == "text":
            continue
        if kind == "rect":
            width = float(el.get("width", 0))
            height = float(el.get("height", 0))
            if width >= 2550 and height >= 3300:
                continue
            ys.append(float(el.get("y", 0)) + height)
        elif kind == "line":
            ys.append(float(el.get("y1", 0)))
            ys.append(float(el.get("y2", 0)))
        elif kind == "circle":
            ys.append(float(el.get("cy", 0)) + float(el.get("r", 0)))
        elif kind == "ellipse":
            ys.append(float(el.get("cy", 0)) + float(el.get("ry", 0)))
        elif kind == "path":
            nums = [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?", el.get("d", ""))]
            ys.extend(n for n in nums if n > 2550)
    return ys


class LaunchChecks(unittest.TestCase):
    def test_every_svg_parses(self):
        files = [p for p in ROOT.rglob("*.svg") if ".git" not in p.parts]
        self.assertGreaterEqual(len(files), 118)
        for path in files:
            ET.parse(path)

    def test_generators_are_portable(self):
        for name in ("generate_v2.py", "generate_v3.py"):
            text = (V3_DIR / name).read_text(encoding="utf-8")
            self.assertNotIn("C:/Users", text)
            self.assertNotIn("C:\\\\Users", text)
            self.assertNotIn("C:\\Users", text)

    def test_v3_stroke_is_two_points_and_page_number_is_in_the_margin(self):
        page = (V3_DIR / "pages_v3" / "page_01.svg").read_text(encoding="utf-8")
        self.assertIn('stroke-width="8.33"', page)
        self.assertIn('y="3130"', page)
        self.assertNotIn('y="3240"', page)

    def test_v3_count_page_has_five_bubbles(self):
        mod = load_module("generate_v3", V3_DIR / "generate_v3.py")
        svg = mod.p08()
        for n in range(1, 6):
            self.assertEqual(svg.count(f">{n}<"), 1)
        self.assertNotIn(">6<", svg)
        self.assertEqual(svg.count("<circle "), 15)

    def test_v3_trace_is_dashed_and_match_lines_join_like_shapes(self):
        mod = load_module("generate_v3b", V3_DIR / "generate_v3.py")
        trace = mod.p11()
        self.assertIn("stroke-dasharray", trace)
        self.assertIn("Trace the dotted line", trace)
        match = mod.p13()
        self.assertIn('x1="550" y1="600" x2="1750" y2="1300"', match)
        self.assertIn('x1="550" y1="1000" x2="1750" y2="600"', match)
        self.assertIn('x1="550" y1="1400" x2="1750" y2="1000"', match)
        self.assertNotIn('y1="600" x2="1750" y2="600"', match)

    def test_v3_maze_blocks_the_straight_line(self):
        mod = load_module("generate_v3c", V3_DIR / "generate_v3.py")
        svg = mod.p29()
        segments = [
            tuple(float(n) for n in m)
            for m in re.findall(
                r'<line x1="([\d.]+)" y1="([\d.]+)" x2="([\d.]+)" y2="([\d.]+)"',
                svg,
            )
        ]
        self.assertGreaterEqual(len(segments), 8)

        def crosses(a, b, c, d):
            def side(p, q, r):
                return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

            ab = side(a, b, c) * side(a, b, d)
            cd = side(c, d, a) * side(c, d, b)
            return ab < 0 and cd < 0

        start = (525.0, 1040.0)
        end = (2045.0, 2290.0)
        self.assertTrue(any(crosses(start, end, (x1, y1), (x2, y2)) for x1, y1, x2, y2 in segments))

    def test_v3_art_stays_inside_the_half_inch_margin(self):
        for path in sorted((V3_DIR / "pages_v3").glob("page_*.svg")):
            too_low = [y for y in geometry_ys(path) if y > 3150]
            self.assertEqual(too_low, [], f"{path.name} crosses the trim margin: {too_low[:6]}")

    def test_v3_text_is_escaped(self):
        mod = load_module("generate_v3d", V3_DIR / "generate_v3.py")
        self.assertIn("A &amp; B", mod.text(0, 0, "A & B"))
        self.assertNotIn("moon(", (V3_DIR / "generate_v3.py").read_text(encoding="utf-8"))

    def test_v1_leaf_count_labels_and_unstroked_text(self):
        page22 = (ROOT / "Milo_Prototype" / "pages" / "page_22.svg").read_text(encoding="utf-8")
        leaf = re.findall(r'd="([^"]+)"', page22)[1]
        self.assertEqual(len(re.findall(r"l-?\d", leaf)), 10)
        self.assertIn('stroke="none">1 2 3 4 5 6 7 8 9 10</text>', page22)
        page18 = (ROOT / "Milo_Prototype" / "pages" / "page_18.svg").read_text(encoding="utf-8")
        for word in ("listen", "share", "push"):
            self.assertIn(f">{word}</text>", page18)
        self.assertIn('stroke="none"', page18)

    def test_review_images_exist(self):
        html_path = ROOT / "Coloring_Books" / "Milo_the_Axolotl" / "review" / "index.html"
        html = html_path.read_text(encoding="utf-8")
        self.assertIn('lang="en"', html)
        srcs = re.findall(r'src="([^"]+)"', html)
        self.assertEqual(len(srcs), 5)
        for src in srcs:
            self.assertTrue((html_path.parent / src).is_file(), src)
            self.assertIn("alt=", html)

    def test_pdf_build_refuses_a_missing_page(self):
        mod = load_module("make_pdf", V3_DIR / "make_pdf.py")
        with tempfile.TemporaryDirectory() as tmp:
            dest = os.path.join(tmp, "should-not-exist.pdf")
            code = mod.build_pdf(tmp, dest, total=2)
            self.assertEqual(code, 1)
            self.assertFalse(os.path.exists(dest))


if __name__ == "__main__":
    unittest.main()
