"""Write review PNGs and a contact sheet from the letter PDF.

Local and CI use only. This does not publish, upload to a store, or
change the PDF. Output is gitignored. CI uploads that folder as an
artifact.
"""
import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PDF = os.path.join(HERE, "Milo_Coloring_Book_v3_FULL.pdf")
DEFAULT_OUT = os.path.join(HERE, "proof")


def render_proof(pdf_path, out_dir, dpi=80):
    os.makedirs(out_dir, exist_ok=True)
    prefix = os.path.join(out_dir, "page")
    subprocess.run(
        ["pdftoppm", "-png", "-r", str(dpi), pdf_path, prefix],
        check=True,
    )
    raw = sorted(
        name
        for name in os.listdir(out_dir)
        if name.startswith("page-") and name.endswith(".png")
    )
    pages = []
    for index, name in enumerate(raw, start=1):
        dest = os.path.join(out_dir, f"page_{index:02d}.png")
        os.replace(os.path.join(out_dir, name), dest)
        pages.append(dest)
    if not pages:
        raise RuntimeError("pdftoppm wrote no pages")
    _contact_sheet(pages, os.path.join(out_dir, "contact.png"))
    print(f"proof pages: {len(pages)}")
    print(f"contact: {os.path.join(out_dir, 'contact.png')}")
    compare = os.path.join(HERE, "drafts", "stroke_compare.svg")
    if os.path.isfile(compare):
        _render_svg(compare, os.path.join(out_dir, "stroke_compare.png"), dpi)
        print(f"stroke compare: {os.path.join(out_dir, 'stroke_compare.png')}")
    cover = os.path.join(HERE, "drafts", "cover_template.svg")
    if os.path.isfile(cover):
        _render_svg(cover, os.path.join(out_dir, "cover_template.png"), dpi)
        print(f"cover template: {os.path.join(out_dir, 'cover_template.png')}")
    return pages


def _render_svg(svg_path, png_path, dpi):
    """One PNG of an SVG, via a temporary PDF. Needs the PDF packages."""
    import importlib.util

    from reportlab.graphics import renderPDF
    from reportlab.pdfgen import canvas
    from svglib.svglib import svg2rlg

    spec = importlib.util.spec_from_file_location(
        "milo_make_pdf_fonts", os.path.join(HERE, "make_pdf.py")
    )
    pdf_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pdf_mod)
    pdf_mod.register_print_fonts()
    drawing = svg2rlg(svg_path)
    drawing.initialFontName = "Arial"
    pdf_path = png_path + ".pdf"
    canv = canvas.Canvas(
        pdf_path, pagesize=(drawing.width, drawing.height), initialFontName="Arial"
    )
    renderPDF.draw(drawing, canv, 0, 0)
    canv.save()
    stem = os.path.splitext(png_path)[0]
    subprocess.run(
        ["pdftoppm", "-png", "-r", str(dpi), "-singlefile", pdf_path, stem],
        check=True,
    )
    os.remove(pdf_path)


def _contact_sheet(pages, dest):
    from PIL import Image, ImageDraw

    thumbs = [Image.open(path).convert("RGB") for path in pages]
    cols = 6
    gap = 8
    label = 18
    width = min(thumb.width for thumb in thumbs)
    height = min(thumb.height for thumb in thumbs)
    cell_w = 160
    cell_h = int(cell_w * height / width)
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new(
        "RGB",
        (cols * cell_w + (cols + 1) * gap, rows * (cell_h + label) + (rows + 1) * gap),
        "white",
    )
    for index, image in enumerate(thumbs):
        col = index % cols
        row = index // cols
        x = gap + col * (cell_w + gap)
        y = gap + row * (cell_h + label + gap)
        sheet.paste(image.resize((cell_w, cell_h)), (x, y + label))
        ImageDraw.Draw(sheet).text((x, y), str(index + 1), fill="black")
    sheet.save(dest)
    for image in thumbs:
        image.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", default=DEFAULT_PDF)
    parser.add_argument("--out", default=DEFAULT_OUT)
    parser.add_argument("--dpi", type=int, default=80)
    args = parser.parse_args(argv)
    if not os.path.isfile(args.pdf):
        print(f"PDF not found: {args.pdf}", file=sys.stderr)
        return 1
    render_proof(args.pdf, args.out, args.dpi)
    return 0


if __name__ == "__main__":
    sys.exit(main())
