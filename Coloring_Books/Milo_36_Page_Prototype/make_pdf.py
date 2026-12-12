"""Build the Milo v3 coloring book PDF (37 pages: 36 + Born to Swim bonus).

Exits 0 only when every page exists and parses. A missing page does not
leave a partial PDF behind.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PAGES_DIR = os.path.join(HERE, "pages_v3")
OUTPUT_PATH = os.path.join(HERE, "Milo_Coloring_Book_v3_FULL.pdf")
TOTAL = 37


def build_pdf(pages_dir, output_path, total=TOTAL):
    try:
        from reportlab.graphics import renderPDF
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas
        from svglib.svglib import svg2rlg
    except ImportError:
        print("PDF build needs the packages in requirements.txt", file=sys.stderr)
        return 2

    missing = []
    drawings = []
    for i in range(1, total + 1):
        svg_path = os.path.join(pages_dir, f"page_{i:02d}.svg")
        if not os.path.exists(svg_path):
            print(f"  Page {i:02d}: MISSING ({svg_path})")
            missing.append(i)
            continue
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

    canv = canvas.Canvas(output_path, pagesize=letter)
    for i, drawing, size in drawings:
        scale = min(612 / drawing.width, 792 / drawing.height)
        drawing.scale(scale, scale)
        drawing.width = 612
        drawing.height = 792
        renderPDF.draw(drawing, canv, 0, 0)
        canv.showPage()
        print(f"  Page {i:02d}: OK ({size} bytes)")
    canv.save()
    print(f"\nPDF: {output_path}")
    print(f"Size: {os.path.getsize(output_path) / 1024:.0f} KB")
    print(f"Pages rendered: {len(drawings)} / {total}")
    return 0


if __name__ == "__main__":
    sys.exit(build_pdf(PAGES_DIR, OUTPUT_PATH))
