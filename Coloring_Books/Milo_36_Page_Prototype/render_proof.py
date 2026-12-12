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
    return pages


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
