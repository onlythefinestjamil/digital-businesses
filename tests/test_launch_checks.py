"""Offline checks for the Milo coloring-book sources.

No third-party packages. A missing PDF page is rejected before
reportlab or svglib are imported.
"""
import importlib.util
import os
import re
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from tests.svg_bounds import ink_violations, labels_outside_their_regions

ROOT = Path(__file__).resolve().parents[1]
V3_DIR = ROOT / "Coloring_Books" / "Milo_36_Page_Prototype"


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def page_svgs():
    """Numbered interior pages for v1, v2, and v3. Contact sheets are previews."""
    roots = [
        ROOT / "Milo_Prototype" / "pages",
        V3_DIR / "pages_v2",
        V3_DIR / "pages_v3",
    ]
    files = []
    for folder in roots:
        files.extend(sorted(folder.glob("page_*.svg")))
    return files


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
        self.assertGreaterEqual(svg.count("<circle "), 15)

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

    def test_art_stays_inside_the_half_inch_margin_on_every_page(self):
        pages = page_svgs()
        self.assertGreaterEqual(len(pages), 36 + 36 + 37)
        for path in pages:
            root = ET.parse(path).getroot()
            outside, box = ink_violations(root)
            self.assertEqual(
                outside,
                [],
                f"{path.relative_to(ROOT)} leaves the 0.5in safe box {tuple(round(n, 1) for n in box)}: {outside}",
            )

    def test_margin_checker_flags_ink_on_the_trim(self):
        unsafe = ET.fromstring(
            '<svg xmlns="http://www.w3.org/2000/svg" width="2550" height="3300" viewBox="0 0 2550 3300">'
            '<rect width="2550" height="3300" fill="white"/>'
            '<circle cx="80" cy="1650" r="40" fill="none" stroke="#111" stroke-width="8"/>'
            "</svg>"
        )
        outside, _box = ink_violations(unsafe)
        self.assertTrue(outside)
        safe = ET.fromstring(
            '<svg xmlns="http://www.w3.org/2000/svg" width="2550" height="3300" viewBox="0 0 2550 3300">'
            '<rect width="2550" height="3300" fill="white"/>'
            '<circle cx="400" cy="1650" r="40" fill="none" stroke="#111" stroke-width="8"/>'
            "</svg>"
        )
        outside, _box = ink_violations(safe)
        self.assertEqual(outside, [])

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

    def test_v3_review_sheet_lists_every_page(self):
        html_path = V3_DIR / "review" / "index.html"
        html = html_path.read_text(encoding="utf-8")
        self.assertIn('lang="en"', html)
        srcs = re.findall(r'src="([^"]+)"', html)
        self.assertEqual(len(srcs), 37)
        for src in srcs:
            self.assertTrue((html_path.parent / src).is_file(), src)
            self.assertIn("alt=", html)
        plain = (V3_DIR / "generate_v3_plain.py").read_text(encoding="utf-8")
        current = (V3_DIR / "generate_v3.py").read_text(encoding="utf-8")
        self.assertIn('"pages_v3_plain"', plain)
        self.assertIn('"pages_v3"', current)
        self.assertNotIn("pages_v3_plain", current)

    def test_region_check_flags_a_leak_and_a_thin_opening(self):
        mod = load_module("milo_regions", V3_DIR / "regions.py")
        leak = ET.fromstring(
            '<svg xmlns="http://www.w3.org/2000/svg" width="2550" height="3300">'
            '<path d="M 200 200 L 800 200 L 800 700 L 200 700 L 206 206" '
            'fill="none" stroke="#111" stroke-width="8.33"/>'
            "</svg>"
        )
        self.assertTrue(any("open outline" in item for item in mod.region_problems(leak)))
        smile = ET.fromstring(
            '<svg xmlns="http://www.w3.org/2000/svg" width="2550" height="3300">'
            '<path d="M 200 200 Q 260 280 320 200" fill="none" stroke="#111" stroke-width="8.33"/>'
            "</svg>"
        )
        self.assertEqual(mod.region_problems(smile), [])
        thin = ET.fromstring(
            '<svg xmlns="http://www.w3.org/2000/svg" width="2550" height="3300">'
            '<rect x="200" y="200" width="500" height="20" fill="none" stroke="#111" stroke-width="8.33"/>'
            "</svg>"
        )
        self.assertTrue(any("opening" in item for item in mod.region_problems(thin)))
        for path in sorted((V3_DIR / "pages_v3").glob("page_*.svg")):
            problems = mod.region_problems(ET.parse(path).getroot())
            self.assertEqual(problems, [], path.name)
        gen = load_module("generate_v3_regions", V3_DIR / "generate_v3.py")
        with tempfile.TemporaryDirectory() as dest:
            gen.write_pages(dest, 4)
            for path in sorted(Path(dest).glob("page_*.svg")):
                problems = mod.region_problems(ET.parse(path).getroot())
                self.assertEqual(problems, [], path.name)

    def test_optional_4pt_interior_keeps_gills_apart_and_2pt_is_the_book(self):
        mod = load_module("generate_v3_4pt", V3_DIR / "generate_v3.py")
        book = (V3_DIR / "pages_v3" / "page_02.svg").read_text(encoding="utf-8")
        self.assertIn('stroke-width="8.33"', book)
        self.assertNotIn('data-gill', book)
        old = mod.SW
        mod.SW = mod.pt(4)
        try:
            svg = mod.p02()
        finally:
            mod.SW = old
        self.assertIn('data-gill="1"', svg)
        self.assertIn(f'stroke-width="{mod.pt(4)}"', svg)
        root = ET.fromstring(svg)
        gills = [el for el in root.iter() if el.get("data-gill") == "1"]
        self.assertEqual(len(gills), 6)
        by_x = {}
        for el in gills:
            cx = round(float(el.get("cx")))
            key = cx
            for existing in list(by_x):
                if abs(existing - cx) <= 40:
                    key = existing
                    break
            by_x.setdefault(key, []).append(el)
        self.assertEqual(len(by_x), 2)
        for group in by_x.values():
            group.sort(key=lambda el: float(el.get("cy")))
            for top, bottom in zip(group, group[1:]):
                gap = (float(bottom.get("cy")) - float(bottom.get("ry"))) - (
                    float(top.get("cy")) + float(top.get("ry"))
                )
                self.assertGreaterEqual(gap, mod.pt(4) * 2)

    def test_four_point_samples_keep_the_gills_separate(self):
        mod = load_module("stroke_samples", V3_DIR / "stroke_samples.py")
        sample_dir, sheet = mod.write_samples(V3_DIR)
        self.assertTrue(Path(sheet).is_file())
        book = (V3_DIR / "pages_v3" / "page_01.svg").read_text(encoding="utf-8")
        self.assertIn('stroke-width="8.33"', book)
        self.assertNotIn('stroke-width="16.67"', book)
        sw = mod.SW4
        for name, _book_name, _fn in mod.SAMPLES:
            root = ET.parse(Path(sample_dir) / f"{name}.svg").getroot()
            gills = [el for el in root.iter() if el.get("data-gill") == "1"]
            self.assertEqual(len(gills), 6, name)
            by_x = {}
            for el in gills:
                cx = round(float(el.get("cx")))
                key = min(by_x, key=lambda k: abs(k - cx), default=cx)
                if key not in by_x or abs(key - cx) > 40:
                    key = cx
                by_x.setdefault(key, []).append(el)
            self.assertGreaterEqual(len(by_x), 2, name)
            for group in by_x.values():
                group.sort(key=lambda el: float(el.get("cy")))
                for top, bottom in zip(group, group[1:]):
                    gap = (float(bottom.get("cy")) - float(bottom.get("ry"))) - (
                        float(top.get("cy")) + float(top.get("ry"))
                    )
                    self.assertGreaterEqual(gap, sw * 2, name)

    def test_front_matter_is_placeholders_and_single_sided_adds_blank_backs(self):
        mod = load_module("make_pdf_front", V3_DIR / "make_pdf.py")
        svgs = mod.front_matter_svgs()
        self.assertEqual(len(svgs), 3)
        joined = "\n".join(svgs)
        for token in ("[TITLE]", "[SUBTITLE]", "[IMPRINT]", "[YEAR]", "[RIGHTS LINE]"):
            self.assertIn(token, joined)
        self.assertNotIn("Little Lantern", joined)
        with tempfile.TemporaryDirectory() as dest:
            count = mod.assemble_interior(V3_DIR / "pages_v3", dest, front_matter=True, single_sided=False)
            self.assertEqual(count, 40)
            self.assertTrue(os.path.isfile(os.path.join(dest, "page_40.svg")))
        with tempfile.TemporaryDirectory() as dest:
            count = mod.assemble_interior(V3_DIR / "pages_v3", dest, front_matter=True, single_sided=True)
            self.assertEqual(count, 3 + 37 * 2)

    def test_cover_template_uses_placeholders_and_kdp_spine_math(self):
        mod = load_module("cover_template", V3_DIR / "cover_template.py")
        self.assertEqual(mod.spine_inches(100, "white"), 100 * 0.002252)
        self.assertEqual(mod.spine_inches(100, "cream"), 100 * 0.0025)
        self.assertEqual(mod.spine_inches(100, "groundwood"), 100 * 0.00235)
        self.assertEqual(mod.spine_inches(100, "color"), 100 * 0.002347)
        svg = mod.cover_svg(pages=38, paper="color")
        for token in ("[TITLE]", "[SUBTITLE]", "[IMPRINT]", "[PRICE]", "[BARCODE]", "[BACK COVER TEXT]"):
            self.assertIn(token, svg)
        self.assertNotIn("Little Lantern", svg)
        self.assertIn("Paper is not chosen", svg)
        for name in mod.PAPERS:
            self.assertIn(name, svg)
        # 38 pages is under KDP's spine-text minimum, so the spine has no title.
        self.assertNotIn('transform="rotate(-90', svg)
        path = mod.write_template(V3_DIR)
        self.assertTrue(Path(path).is_file())

    def test_human_review_checklist_lists_every_page(self):
        text = (ROOT / "docs" / "human-review-checklist.md").read_text(encoding="utf-8")
        for n in range(1, 37):
            self.assertIn(f"| {n} |", text)
        self.assertIn("37 bonus", text)
        script = (V3_DIR / "render_proof.py").read_text(encoding="utf-8")
        self.assertIn("pdftoppm", script)
        self.assertIn("proof", (ROOT / ".gitignore").read_text(encoding="utf-8"))

    def test_caregiver_lines_are_short_and_the_note_is_a_draft(self):
        mod = load_module("generate_v3_words", V3_DIR / "generate_v3.py")
        starters = ("Color ", "Count ", "Trace ", "Match ", "Draw ", "Find ", "Connect ")
        for fn in mod.ALL_PAGES:
            svg = fn()
            line = re.search(r'y="3090"[^>]*>([^<]+)</text>', svg)
            if line is None:
                self.assertEqual(fn.__name__, "p01")
                continue
            words = line.group(1)
            self.assertLessEqual(len(words), 42, words)
            self.assertTrue(words.startswith(starters), words)
        note = V3_DIR / "drafts" / "caregiver_note.svg"
        self.assertTrue(note.is_file())
        self.assertFalse((V3_DIR / "pages_v3" / "page_38.svg").exists())
        root = ET.parse(note).getroot()
        self.assertEqual(ink_violations(root)[0], [])
        self.assertIn("FOR THE GROWN-UP", note.read_text(encoding="utf-8"))

    def test_color_by_number_labels_sit_inside_their_shapes(self):
        pages = [
            V3_DIR / "pages_v3" / "page_26.svg",
            V3_DIR / "pages_v2" / "page_26.svg",
        ]
        for path in pages:
            root = ET.parse(path).getroot()
            outside = labels_outside_their_regions(root)
            self.assertEqual(outside, [], path.name)
            labels = [el for el in root.iter() if el.get("data-label")]
            self.assertGreaterEqual(len(labels), 3, path.name)

    def test_decision_aids_do_not_add_a_license(self):
        docs = ROOT / "docs"
        for name in (
            "README.md",
            "license-options.md",
            "coppa-kids-privacy-checklist.md",
            "print-vs-app.md",
            "printer-spec-questionnaire.md",
            "trim-size-options.md",
            "caregiver-note-draft.md",
        ):
            text = (docs / name).read_text(encoding="utf-8")
            self.assertGreater(len(text), 200, name)
        self.assertFalse((ROOT / "LICENSE").exists())
        self.assertIn("does not pick", (docs / "license-options.md").read_text(encoding="utf-8"))

    def test_early_sprint_is_archived_and_kept(self):
        folder = ROOT / "Coloring_Books" / "Milo_the_Axolotl"
        note = (folder / "ARCHIVED.md").read_text(encoding="utf-8").lower()
        self.assertIn("archived", note)
        self.assertIn("do not delete", note)
        for name in (
            "cover.svg",
            "p02_ownership.svg",
            "p03_intro.svg",
            "p08_count_bubbles.svg",
            "character_turnaround.svg",
        ):
            self.assertTrue((folder / "source" / name).is_file(), name)

    def test_review_images_exist(self):
        html_path = ROOT / "Coloring_Books" / "Milo_the_Axolotl" / "review" / "index.html"
        html = html_path.read_text(encoding="utf-8")
        self.assertIn('lang="en"', html)
        srcs = re.findall(r'src="([^"]+)"', html)
        self.assertEqual(len(srcs), 5)
        for src in srcs:
            self.assertTrue((html_path.parent / src).is_file(), src)
            self.assertIn("alt=", html)

    def test_generate_prototype_writes_all_36_pages(self):
        script = (ROOT / "Milo_Prototype" / "generate_prototype.js").read_text(encoding="utf-8")
        self.assertIn("require('./complete_pages.js')", script)
        proc = subprocess.run(
            ["node", "Milo_Prototype/generate_prototype.js"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("generated 36 SVG pages", proc.stdout)
        for n in range(1, 37):
            self.assertTrue((ROOT / "Milo_Prototype" / "pages" / f"page_{n:02d}.svg").is_file())

    def test_print_geometry_defaults_match_the_letter_pdf(self):
        mod = load_module("make_pdf_geo", V3_DIR / "make_pdf.py")
        geo = mod.page_geometry()
        self.assertEqual(geo["media"], (612.0, 792.0))
        self.assertEqual(geo["trim"], (0.0, 0.0, 612.0, 792.0))
        self.assertEqual(geo["bleed"], (0.0, 0.0, 612.0, 792.0))
        self.assertEqual(geo["gutter"], 0.0)
        x, y, _scale, width, height = mod.content_placement(1, 2550, 3300, geo)
        self.assertEqual((x, y, width, height), (0.0, 0.0, 612.0, 792.0))
        proof = mod.page_geometry(bleed=0.125, gutter=0.5, marks=True)
        self.assertGreater(proof["media"][0], 612.0)
        self.assertGreater(proof["media"][1], 792.0)
        self.assertEqual(proof["gutter"], 36.0)
        odd = mod.content_placement(1, 2550, 3300, proof)
        even = mod.content_placement(2, 2550, 3300, proof)
        self.assertGreater(odd[0], proof["trim"][0])
        self.assertEqual(even[0], proof["trim"][0])
        kdp = mod.page_geometry((8, 10), bleed=0.125, outside_bleed=True)
        self.assertEqual(kdp["media"], (8.125 * 72, 10.25 * 72))
        self.assertGreater(mod.content_placement(1, 2550, 3300, kdp)[0], 0.0)
        self.assertEqual(mod.content_placement(2, 2550, 3300, kdp)[0], 0.125 * 72)
        hardcover = mod.page_geometry((8.25, 11), bleed=0.125, outside_bleed=True)
        self.assertEqual(hardcover["media"], (8.375 * 72, 11.25 * 72))

    def test_preflight_accepts_the_v3_interior(self):
        pre = load_module("preflight", V3_DIR / "preflight.py")
        svg = pre.check_svgs(V3_DIR / "pages_v3")
        self.assertEqual(svg["errors"], [])
        self.assertEqual(svg["pages"], 37)
        self.assertIn(2.0, svg["stroke_pt"])
        pdf = pre.check_pdf(V3_DIR / "Milo_Coloring_Book_v3_FULL.pdf")
        self.assertEqual(pdf["errors"], [])
        self.assertEqual(pdf["pages"], 37)
        self.assertTrue(pdf["fonts_embedded"])
        self.assertTrue(pdf["fonts"])
        self.assertFalse(any(name.split("+")[-1].startswith("Helvetica") for name in pdf["fonts"]))

    def test_pdf_build_refuses_a_missing_page(self):
        mod = load_module("make_pdf", V3_DIR / "make_pdf.py")
        with tempfile.TemporaryDirectory() as tmp:
            dest = os.path.join(tmp, "should-not-exist.pdf")
            code = mod.build_pdf(tmp, dest, total=2)
            self.assertEqual(code, 1)
            self.assertFalse(os.path.exists(dest))


if __name__ == "__main__":
    unittest.main()
