"""Preflight the Milo v3 interior. Does not deploy or publish.

SVG checks (page count, page size, safe area, stroke weight) use the
standard library. PDF checks read the file: page count, media box, and
font embedding. A named font with no embedded FontFile is an error.
The letter build embeds Liberation Sans (see fonts/liberation/).

Exit 0 when there is no error. Warnings are printed and do not fail.
"""
import argparse
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PAGES_DIR = os.path.join(HERE, "pages_v3")
DEFAULT_PDF = os.path.join(HERE, "Milo_Coloring_Book_v3_FULL.pdf")
TOTAL = 37

if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from tests.svg_bounds import ink_violations, stroke_weights  # noqa: E402

if HERE not in sys.path:
    sys.path.insert(0, HERE)
from regions import region_problems  # noqa: E402


def _make_pdf():
    import importlib.util

    path = os.path.join(HERE, "make_pdf.py")
    spec = importlib.util.spec_from_file_location("milo_make_pdf", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check_svgs(pages_dir, total=TOTAL, max_outline_pt=2.5):
    errors = []
    warnings = []
    weights = set()
    found = 0
    for i in range(1, total + 1):
        path = os.path.join(pages_dir, f"page_{i:02d}.svg")
        if not os.path.exists(path):
            errors.append(f"missing {os.path.basename(path)}")
            continue
        found += 1
        try:
            root = ET.parse(path).getroot()
        except ET.ParseError as exc:
            errors.append(f"{os.path.basename(path)} does not parse: {exc}")
            continue
        width = root.get("width", "")
        height = root.get("height", "")
        view = root.get("viewBox", "")
        if width != "2550" or height != "3300" or view != "0 0 2550 3300":
            errors.append(
                f"{os.path.basename(path)} is {width}x{height} viewBox {view!r}, expected 2550x3300"
            )
        outside, _box = ink_violations(root)
        if outside:
            errors.append(f"{os.path.basename(path)} art leaves the 0.5in safe area: {outside[:3]}")
        for problem in region_problems(root):
            errors.append(f"{os.path.basename(path)} {problem}")
        for weight in stroke_weights(root):
            weights.add(weight)
            # 1pt inner marks. The book outline is 2pt. A 4pt alternate may pass a higher cap.
            if weight > max_outline_pt + 0.2:
                errors.append(
                    f"{os.path.basename(path)} stroke {weight}pt is above the {max_outline_pt}pt outline cap"
                )
            elif weight < 0.95:
                errors.append(
                    f"{os.path.basename(path)} stroke {weight}pt is under the 1pt inner-mark minimum"
                )
    if found != total:
        errors.append(f"page count {found} / {total}")
    return {
        "errors": errors,
        "warnings": warnings,
        "pages": found,
        "stroke_pt": sorted(weights),
    }


def check_pdf(path, total=TOTAL, media=(612.0, 792.0)):
    errors = []
    warnings = []
    if not os.path.exists(path):
        return {
            "errors": [f"PDF not found: {path}"],
            "warnings": [],
            "pages": 0,
            "media": [],
            "fonts": [],
            "fonts_embedded": False,
        }
    with open(path, "rb") as handle:
        data = handle.read()
    pages = len(re.findall(rb"/Type\s*/Page(?!s)", data))
    if pages != total:
        errors.append(f"PDF page count {pages} / {total}")
    boxes = []
    for raw in re.findall(rb"/MediaBox\s*\[\s*([^\]]+)\]", data):
        nums = [float(n) for n in raw.split()]
        if len(nums) == 4:
            boxes.append((nums[2] - nums[0], nums[3] - nums[1]))
    if not boxes:
        errors.append("PDF has no MediaBox")
    for width, height in boxes:
        if abs(width - media[0]) > 0.6 or abs(height - media[1]) > 0.6:
            errors.append(
                f"MediaBox {width:.2f}x{height:.2f}pt, expected {media[0]:.2f}x{media[1]:.2f}pt"
            )
    fonts = sorted(set(re.findall(rb"/BaseFont\s*/([A-Za-z0-9+#-]+)", data)))
    fonts = [f.decode("ascii", "replace") for f in fonts]
    embedded_files = len(re.findall(rb"/FontFile2?\b|/FontFile3\b", data))
    embedded = embedded_files > 0
    base14 = {
        "Helvetica",
        "Helvetica-Bold",
        "Helvetica-Oblique",
        "Helvetica-BoldOblique",
        "Times-Roman",
        "Times-Bold",
        "Times-Italic",
        "Times-BoldItalic",
        "Courier",
        "Courier-Bold",
        "Courier-Oblique",
        "Courier-BoldOblique",
        "Symbol",
        "ZapfDingbats",
    }
    bare = []
    for name in fonts:
        root_name = name.split("+")[-1]
        if name in base14 or root_name in base14 or "+" not in name:
            bare.append(name)
    if not fonts:
        errors.append("PDF has text styling but no font dictionary")
    elif bare or not embedded:
        errors.append(
            "fonts are not embedded on the pages that use them: "
            + ", ".join(bare or fonts)
            + ". Base-14 names are not embedded files."
        )
    elif embedded_files < 1:
        errors.append("PDF names fonts but stores no FontFile")
    return {
        "errors": errors,
        "warnings": warnings,
        "pages": pages,
        "media": boxes,
        "fonts": fonts,
        "fonts_embedded": embedded,
    }


def _print_report(title, report):
    print(title)
    print(f"  pages: {report.get('pages')}")
    if "stroke_pt" in report:
        print(f"  stroke pt: {report['stroke_pt']}")
    if "fonts" in report:
        print(f"  fonts: {report.get('fonts')} embedded={report.get('fonts_embedded')}")
    if "media" in report and report.get("media"):
        print(f"  media pt: {report['media'][:3]}")
    for warning in report["warnings"]:
        print(f"  warning: {warning}")
    for error in report["errors"]:
        print(f"  error: {error}", file=sys.stderr)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pages", default=PAGES_DIR)
    parser.add_argument("--pdf", default=DEFAULT_PDF)
    parser.add_argument("--total", type=int, default=TOTAL)
    parser.add_argument("--pdf-pages", type=int, default=None, help="Expected PDF page count, if it differs from the SVG count.")
    parser.add_argument("--max-outline", type=float, default=2.5, help="Fail strokes above this many points.")
    parser.add_argument("--skip-pdf", action="store_true")
    parser.add_argument("--bleed", type=float, default=0.0)
    parser.add_argument("--gutter", type=float, default=0.0)
    parser.add_argument("--marks", action="store_true")
    parser.add_argument("--outside-bleed", action="store_true")
    parser.add_argument("--trim", default=None, help="WIDTHxHEIGHT inches. Default 8.5x11.")
    args = parser.parse_args(argv)

    svg_report = check_svgs(args.pages, args.total, max_outline_pt=args.max_outline)
    _print_report("SVG", svg_report)
    errors = list(svg_report["errors"])
    if not args.skip_pdf:
        trim = (8.5, 11.0)
        if args.trim:
            w, h = args.trim.lower().split("x")
            trim = (float(w), float(h))
        geo = _make_pdf().page_geometry(
            trim, args.bleed, args.gutter, args.marks, outside_bleed=args.outside_bleed
        )
        pdf_report = check_pdf(args.pdf, args.pdf_pages or args.total, geo["media"])
        _print_report("PDF", pdf_report)
        errors.extend(pdf_report["errors"])
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
