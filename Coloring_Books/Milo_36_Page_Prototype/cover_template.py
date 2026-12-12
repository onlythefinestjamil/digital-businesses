"""Cover spread template. Placeholders only.

Spine width uses the multipliers Amazon KDP publishes for paperback
paper (Help topic G201857950). Passing a paper name draws that
geometry as an example. It does not choose the paper, the title,
the imprint, or the price.

KDP also rounds a manuscript up to an even page count. This template
takes the count you pass. The 37 SVG pages are not a physical page count.
"""
import os

# Inches per page, from KDP paperback submission guidelines.
PAPERS = {
    "white": 0.002252,
    "cream": 0.0025,
    "groundwood": 0.00235,
    "color": 0.002347,
}
BLEED = 0.125
# KDP prints spine text only above 79 pages, with 0.0625in clearance.
SPINE_TEXT_MIN_PAGES = 80


def spine_inches(pages, paper):
    if paper not in PAPERS:
        raise KeyError(paper)
    if pages <= 0:
        raise ValueError("page count must be positive")
    return pages * PAPERS[paper]


def cover_size(trim, pages, paper, bleed=BLEED):
    """Full cover width and height in inches, including bleed."""
    spine = spine_inches(pages, paper)
    width = bleed + trim[0] + spine + trim[0] + bleed
    height = bleed + trim[1] + bleed
    return width, height, spine


def _esc(text):
    return str(text).replace("&", "&amp;").replace("<", "&lt;")


def cover_svg(trim=(8.5, 11.0), pages=38, paper="color", bleed=BLEED):
    """One spread plus a caption. `paper` is the example geometry only."""
    if paper not in PAPERS:
        raise KeyError(paper)
    width, height, spine = cover_size(trim, pages, paper, bleed)
    dpi = 72.0
    caption = 150

    def px(inches):
        return inches * dpi

    sheet_w = px(width)
    sheet_h = caption + px(height)
    back_x = px(bleed)
    spine_x = back_x + px(trim[0])
    front_x = spine_x + px(spine)
    top = caption + px(bleed)
    panel_h = px(trim[1])
    # 0.25in from the outer edge of the full cover, per KDP's cover note.
    safe = px(0.25)

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{sheet_w:.2f}" height="{sheet_h:.2f}" '
        f'viewBox="0 0 {sheet_w:.2f} {sheet_h:.2f}">',
        f'<rect width="{sheet_w:.2f}" height="{sheet_h:.2f}" fill="white"/>',
        f'<text x="{sheet_w / 2:.2f}" y="28" text-anchor="middle" font-family="Arial" '
        f'font-size="16" font-weight="bold" fill="#1a1a1a">'
        f'COVER TEMPLATE — placeholders only. Paper is not chosen.</text>',
        f'<text x="16" y="56" font-family="Arial" font-size="13" fill="#1a1a1a">'
        f'Example geometry on this picture: {paper} paper, {pages} pages, '
        f'spine {_esc(f"{spine:.4f}")} in. Trim {trim[0]}x{trim[1]} in.</text>',
    ]
    y = 78
    for name, per_page in PAPERS.items():
        inches = pages * per_page
        lines.append(
            f'<text x="16" y="{y}" font-family="Arial" font-size="12" fill="#1a1a1a">'
            f'{name}: {pages} x {per_page} = {inches:.4f} in</text>'
        )
        y += 16
    # Cover panel
    lines.append(
        f'<rect x="0" y="{caption}" width="{sheet_w:.2f}" height="{px(height):.2f}" '
        f'fill="white" stroke="#1a1a1a" stroke-width="1"/>'
    )
    # Spine band
    lines.append(
        f'<rect x="{spine_x:.2f}" y="{caption}" width="{px(spine):.2f}" height="{px(height):.2f}" '
        f'fill="none" stroke="#1a1a1a" stroke-width="1"/>'
    )
    # Trim corners as dashed guides, inset by the bleed.
    lines.append(
        f'<rect x="{px(bleed):.2f}" y="{top:.2f}" width="{px(trim[0]):.2f}" height="{panel_h:.2f}" '
        f'fill="none" stroke="#1a1a1a" stroke-width="0.6" stroke-dasharray="4 3"/>'
    )
    lines.append(
        f'<rect x="{front_x:.2f}" y="{top:.2f}" width="{px(trim[0]):.2f}" height="{panel_h:.2f}" '
        f'fill="none" stroke="#1a1a1a" stroke-width="0.6" stroke-dasharray="4 3"/>'
    )
    # Safe boxes
    lines.append(
        f'<rect x="{safe:.2f}" y="{caption + safe:.2f}" width="{sheet_w - 2 * safe:.2f}" '
        f'height="{px(height) - 2 * safe:.2f}" fill="none" stroke="#888" '
        f'stroke-width="0.5" stroke-dasharray="2 2"/>'
    )
    front_cx = front_x + px(trim[0]) / 2
    lines.append(
        f'<text x="{front_cx:.2f}" y="{top + panel_h * 0.38:.2f}" text-anchor="middle" '
        f'font-family="Arial" font-size="28" font-weight="bold" fill="#1a1a1a">[TITLE]</text>'
    )
    lines.append(
        f'<text x="{front_cx:.2f}" y="{top + panel_h * 0.46:.2f}" text-anchor="middle" '
        f'font-family="Arial" font-size="16" fill="#1a1a1a">[SUBTITLE]</text>'
    )
    lines.append(
        f'<text x="{front_cx:.2f}" y="{top + panel_h * 0.78:.2f}" text-anchor="middle" '
        f'font-family="Arial" font-size="14" fill="#1a1a1a">[IMPRINT]</text>'
    )
    back_cx = back_x + px(trim[0]) / 2
    lines.append(
        f'<text x="{back_cx:.2f}" y="{top + panel_h * 0.3:.2f}" text-anchor="middle" '
        f'font-family="Arial" font-size="16" fill="#1a1a1a">[BACK COVER TEXT]</text>'
    )
    # Barcode and price sit on the back, inside the trim.
    bar_w, bar_h = px(2.0), px(1.2)
    bar_x = back_x + px(trim[0]) - bar_w - px(0.4)
    bar_y = top + panel_h - bar_h - px(0.4)
    lines.append(
        f'<rect x="{bar_x:.2f}" y="{bar_y:.2f}" width="{bar_w:.2f}" height="{bar_h:.2f}" '
        f'fill="none" stroke="#1a1a1a" stroke-width="1"/>'
    )
    lines.append(
        f'<text x="{bar_x + bar_w / 2:.2f}" y="{bar_y + bar_h / 2:.2f}" text-anchor="middle" '
        f'font-family="Arial" font-size="12" fill="#1a1a1a">[BARCODE]</text>'
    )
    lines.append(
        f'<text x="{bar_x:.2f}" y="{bar_y - 8:.2f}" font-family="Arial" font-size="12" fill="#1a1a1a">[PRICE]</text>'
    )
    if pages >= SPINE_TEXT_MIN_PAGES and spine >= 0.125:
        lines.append(
            f'<text x="{spine_x + px(spine) / 2:.2f}" y="{top + panel_h / 2:.2f}" text-anchor="middle" '
            f'font-family="Arial" font-size="8" fill="#1a1a1a" '
            f'transform="rotate(-90 {spine_x + px(spine) / 2:.2f} {top + panel_h / 2:.2f})">[TITLE]</text>'
        )
    lines.append("</svg>")
    return "\n".join(lines)


def write_template(root=None, trim=(8.5, 11.0), pages=38, paper="color"):
    root = root or os.path.dirname(os.path.abspath(__file__))
    dest = os.path.join(root, "drafts", "cover_template.svg")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8") as handle:
        handle.write(cover_svg(trim, pages, paper))
    return dest


if __name__ == "__main__":
    path = write_template()
    print(path)
