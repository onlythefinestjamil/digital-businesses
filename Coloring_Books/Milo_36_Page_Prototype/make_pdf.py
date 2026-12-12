"""Build the Milo v3 coloring book PDF (37 pages: 36 + Born to Swim bonus).

Exits 0 only when every page exists and parses. A missing page does not
leave a partial PDF behind.

The default build is US Letter (8.5x11), no bleed, no gutter, and no trim
marks. That path is the historical letter file. Pass --bleed, --gutter,
--marks, or --trim for a layout proof. The proof does not stretch art into
the bleed: the SVGs are the trim page, bleed is blank paper, and trim marks
sit outside the bleed. A gutter shifts the art away from the spine (left on
odd pages, right on even pages) and narrows the content box by that amount.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
PAGES_DIR = os.path.join(HERE, "pages_v3")
OUTPUT_PATH = os.path.join(HERE, "Milo_Coloring_Book_v3_FULL.pdf")
FONT_DIR = os.path.join(REPO, "fonts", "liberation")
TOTAL = 37
_FONTS_READY = False
LETTER = (8.5, 11.0)
PT = 72.0


def page_geometry(trim=LETTER, bleed=0.0, gutter=0.0, marks=False, outside_bleed=False):
    """Media, trim, and bleed boxes in PDF points. Origin is bottom-left.

    Defaults are a letter page: media, trim, and bleed are all 612 x 792
    at the origin. Marks add a 0.25in slug outside the bleed.

    outside_bleed uses one page size for every page: bleed on the top,
    bottom, and outside edge, and none on the binding. That is the KDP
    interior-with-bleed page size (trim width + bleed, trim height + 2*bleed).
    The trim box then shifts: odd pages bleed on the right, even pages on the left.
    """
    trim_w = trim[0] * PT
    trim_h = trim[1] * PT
    bleed_pt = bleed * PT
    gutter_pt = gutter * PT
    if outside_bleed:
        media_w = trim_w + bleed_pt
        media_h = trim_h + 2 * bleed_pt
        trim_x = 0.0
        trim_y = bleed_pt
        return {
            "media": (media_w, media_h),
            "trim": (trim_x, trim_y, trim_x + trim_w, trim_y + trim_h),
            "bleed": (0.0, 0.0, media_w, media_h),
            "trim_size": (trim_w, trim_h),
            "gutter": gutter_pt,
            "slug": 0.0,
            "marks": False,
            "outside_bleed": bleed_pt,
        }
    slug = 0.25 * PT if marks else 0.0
    media_w = trim_w + 2 * bleed_pt + 2 * slug
    media_h = trim_h + 2 * bleed_pt + 2 * slug
    trim_x = slug + bleed_pt
    trim_y = slug + bleed_pt
    return {
        "media": (media_w, media_h),
        "trim": (trim_x, trim_y, trim_x + trim_w, trim_y + trim_h),
        "bleed": (
            trim_x - bleed_pt,
            trim_y - bleed_pt,
            trim_x + trim_w + bleed_pt,
            trim_y + trim_h + bleed_pt,
        ),
        "trim_size": (trim_w, trim_h),
        "gutter": gutter_pt,
        "slug": slug,
        "marks": bool(marks),
        "outside_bleed": 0.0,
    }


def content_placement(page_number, src_w, src_h, geo):
    """Where one SVG sits on the trim. Returns x, y, scale, width, height.

    Odd pages keep the gutter on the left. Even pages keep it on the right.
    """
    trim_w, trim_h = geo["trim_size"]
    if geo.get("outside_bleed"):
        bleed_pt = geo["outside_bleed"]
        trim_x = 0.0 if page_number % 2 == 1 else bleed_pt
        trim_y = bleed_pt
    else:
        trim_x, trim_y, _x2, _y2 = geo["trim"]
    gutter = geo["gutter"]
    content_w = trim_w - gutter
    scale = min(content_w / src_w, trim_h / src_h)
    draw_w = src_w * scale
    draw_h = src_h * scale
    spare = content_w - draw_w
    if page_number % 2 == 1:
        x = trim_x + gutter + spare
    else:
        x = trim_x
    y = trim_y + (trim_h - draw_h) / 2.0
    return x, y, scale, draw_w, draw_h


def register_print_fonts():
    """Map SVG Arial names onto embedded Liberation Sans (OFL).

    svglib otherwise substitutes Helvetica, which is a base-14 font and
    is not embedded. Liberation Sans is metric-compatible with Arial.
    """
    global _FONTS_READY
    if _FONTS_READY:
        return
    from svglib.svglib import register_font

    regular = os.path.join(FONT_DIR, "LiberationSans-Regular.ttf")
    bold = os.path.join(FONT_DIR, "LiberationSans-Bold.ttf")
    for path in (regular, bold):
        if not os.path.isfile(path):
            raise FileNotFoundError(path)
    pairs = (
        ("Arial", regular, "normal"),
        ("Arial", bold, "bold"),
        ("Arial Black", bold, "normal"),
        ("Arial Black", bold, "bold"),
    )
    for family, path, weight in pairs:
        name, ok = register_font(family, path, weight=weight)
        if not ok or not name:
            raise RuntimeError(f"could not register {family} {weight}")
    _FONTS_READY = True


def _draw_marks(canv, geo):
    trim_x, trim_y, trim_x2, trim_y2 = geo["trim"]
    bleed_x, bleed_y, bleed_x2, bleed_y2 = geo["bleed"]
    gap = 3.0
    length = 12.0
    canv.saveState()
    canv.setStrokeColorRGB(0, 0, 0)
    canv.setLineWidth(0.4)
    # Marks align with the trim and stay outside the bleed box.
    canv.lines(
        [
            (bleed_x - gap - length, trim_y, bleed_x - gap, trim_y),
            (bleed_x - gap - length, trim_y2, bleed_x - gap, trim_y2),
            (bleed_x2 + gap, trim_y, bleed_x2 + gap + length, trim_y),
            (bleed_x2 + gap, trim_y2, bleed_x2 + gap + length, trim_y2),
            (trim_x, bleed_y - gap - length, trim_x, bleed_y - gap),
            (trim_x2, bleed_y - gap - length, trim_x2, bleed_y - gap),
            (trim_x, bleed_y2 + gap, trim_x, bleed_y2 + gap + length),
            (trim_x2, bleed_y2 + gap, trim_x2, bleed_y2 + gap + length),
        ]
    )
    canv.restoreState()


def build_pdf(
    pages_dir,
    output_path,
    total=TOTAL,
    trim=None,
    bleed=0.0,
    gutter=0.0,
    marks=False,
    outside_bleed=False,
):
    # Reject a missing page before importing the PDF libraries. CI unit
    # checks do not install requirements.txt; the PDF smoke step does.
    missing = []
    present = []
    for i in range(1, total + 1):
        svg_path = os.path.join(pages_dir, f"page_{i:02d}.svg")
        if os.path.exists(svg_path):
            present.append((i, svg_path))
        else:
            print(f"  Page {i:02d}: MISSING ({svg_path})")
            missing.append(i)
    if missing:
        print(
            f"\nRefusing to write {output_path}: {len(present)} / {total} pages",
            file=sys.stderr,
        )
        return 1

    if bleed < 0 or gutter < 0:
        print("bleed and gutter must be zero or positive", file=sys.stderr)
        return 2
    if trim is not None and (trim[0] <= 0 or trim[1] <= 0):
        print("trim width and height must be positive", file=sys.stderr)
        return 2

    try:
        from reportlab.graphics import renderPDF
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas
        from svglib.svglib import svg2rlg

        register_print_fonts()
    except ImportError:
        print("PDF build needs the packages in requirements.txt", file=sys.stderr)
        return 2
    except (FileNotFoundError, RuntimeError) as exc:
        print(f"PDF build needs the embedded font files: {exc}", file=sys.stderr)
        return 2

    drawings = []
    for i, svg_path in present:
        drawing = svg2rlg(svg_path)
        if not drawing:
            print(f"  Page {i:02d}: PARSE FAILED ({svg_path})")
            missing.append(i)
            continue
        drawings.append((i, drawing, os.path.getsize(svg_path)))

    if missing or len(drawings) != total:
        print(
            f"\nRefusing to write {output_path}: {len(drawings)} / {total} pages",
            file=sys.stderr,
        )
        return 1

    # No layout arguments: the historical letter build, unchanged.
    plain = trim is None and bleed == 0 and gutter == 0 and not marks and not outside_bleed
    if plain:
        canv = canvas.Canvas(output_path, pagesize=letter, initialFontName="Arial")
        for i, drawing, size in drawings:
            scale = min(612 / drawing.width, 792 / drawing.height)
            drawing.scale(scale, scale)
            drawing.width = 612
            drawing.height = 792
            # The graphics default is Helvetica. Point it at the embedded face
            # so the page does not also name a base-14 font.
            drawing.initialFontName = "Arial"
            renderPDF.draw(drawing, canv, 0, 0)
            canv.showPage()
            print(f"  Page {i:02d}: OK ({size} bytes)")
        canv.save()
        print(f"\nPDF: {output_path}")
        print(f"Size: {os.path.getsize(output_path) / 1024:.0f} KB")
        print(f"Pages rendered: {len(drawings)} / {total}")
        return 0

    if outside_bleed and marks:
        print("outside bleed does not include trim marks", file=sys.stderr)
        return 2
    geo = page_geometry(trim or LETTER, bleed, gutter, marks, outside_bleed=outside_bleed)
    trim_w, trim_h = geo["trim_size"]
    if geo["gutter"] >= trim_w - 36:
        print("gutter leaves less than 0.5in of content width", file=sys.stderr)
        return 2

    canv = canvas.Canvas(output_path, pagesize=geo["media"], initialFontName="Arial")
    for i, drawing, size in drawings:
        if geo.get("outside_bleed"):
            bleed_pt = geo["outside_bleed"]
            origin_x = 0.0 if i % 2 == 1 else bleed_pt
            canv.setTrimBox((origin_x, bleed_pt, origin_x + geo["trim_size"][0], bleed_pt + geo["trim_size"][1]))
        else:
            canv.setTrimBox(geo["trim"])
        canv.setBleedBox(geo["bleed"])
        x, y, scale, draw_w, draw_h = content_placement(
            i, drawing.width, drawing.height, geo
        )
        drawing.scale(scale, scale)
        drawing.width = draw_w
        drawing.height = draw_h
        drawing.initialFontName = "Arial"
        renderPDF.draw(drawing, canv, x, y)
        if marks:
            _draw_marks(canv, geo)
        canv.showPage()
        print(f"  Page {i:02d}: OK ({size} bytes)")
    canv.save()
    print(f"\nPDF: {output_path}")
    print(f"Size: {os.path.getsize(output_path) / 1024:.0f} KB")
    print(f"Pages rendered: {len(drawings)} / {total}")
    print(
        "Proof only. Art is placed on the trim and is not extended into the bleed."
    )
    return 0


def _parse_trim(text):
    parts = text.lower().replace(" ", "").split("x")
    if len(parts) != 2:
        raise argparse.ArgumentTypeError("trim must look like 8.5x11")
    try:
        width, height = float(parts[0]), float(parts[1])
    except ValueError as exc:
        raise argparse.ArgumentTypeError("trim must look like 8.5x11") from exc
    if width <= 0 or height <= 0 or width > 20 or height > 30:
        raise argparse.ArgumentTypeError("trim is out of range")
    return (width, height)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--trim",
        type=_parse_trim,
        default=None,
        help="Trim size in inches, WIDTHxHEIGHT. Default 8.5x11.",
    )
    parser.add_argument("--bleed", type=float, default=0.0, help="Bleed in inches on every edge. Default 0.")
    parser.add_argument(
        "--outside-bleed",
        action="store_true",
        help="Bleed on the top, bottom, and outside edge only. Page size is trim plus that bleed. No trim marks.",
    )
    parser.add_argument(
        "--gutter",
        type=float,
        default=0.0,
        help="Binding gutter in inches. Default 0. Odd pages shift right.",
    )
    parser.add_argument(
        "--marks",
        action="store_true",
        help="Draw trim marks in a 0.25in slug outside the bleed.",
    )
    parser.add_argument("--output", default=None, help="Output PDF path.")
    parser.add_argument("--pages", default=PAGES_DIR, help="Directory of page_XX.svg files.")
    args = parser.parse_args(argv)
    variant = args.trim is not None or args.bleed or args.gutter or args.marks or args.outside_bleed
    if args.output:
        output = args.output
    elif variant:
        output = os.path.join(HERE, "Milo_Coloring_Book_v3_PROOF.pdf")
    else:
        output = OUTPUT_PATH
    return build_pdf(
        args.pages,
        output,
        trim=args.trim,
        bleed=args.bleed,
        gutter=args.gutter,
        marks=args.marks,
        outside_bleed=args.outside_bleed,
    )


if __name__ == "__main__":
    sys.exit(main())
