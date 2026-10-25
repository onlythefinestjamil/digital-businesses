"""Build the complete Milo v3 coloring book PDF (37 pages: 36 + Born to Swim bonus)."""
import os
from svglib.svglib import svg2rlg
from reportlab.graphics import renderPDF
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

HERE = os.path.dirname(os.path.abspath(__file__))
pages_dir = os.path.join(HERE, "pages_v3")
output_path = os.path.join(HERE, "Milo_Coloring_Book_v3_FULL.pdf")

canv = canvas.Canvas(output_path, pagesize=letter)
loaded = 0
total = 37

for i in range(1, total + 1):
    svg_path = os.path.join(pages_dir, f"page_{i:02d}.svg")
    if not os.path.exists(svg_path):
        print(f"  Page {i:02d}: MISSING ({svg_path})")
        continue
    drawing = svg2rlg(svg_path)
    if drawing:
        scale = min(612 / drawing.width, 792 / drawing.height)
        drawing.scale(scale, scale)
        drawing.width = 612
        drawing.height = 792
        renderPDF.draw(drawing, canv, 0, 0)
        canv.showPage()
        loaded += 1
        print(f"  Page {i:02d}: OK ({os.path.getsize(svg_path)} bytes)")
    else:
        print(f"  Page {i:02d}: PARSE FAILED ({svg_path})")

canv.save()
print(f"\nPDF: {output_path}")
print(f"Size: {os.path.getsize(output_path) / 1024:.0f} KB")
print(f"Pages rendered: {loaded} / {total}")
