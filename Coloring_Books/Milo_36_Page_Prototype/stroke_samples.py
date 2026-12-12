"""4pt redraw samples for the stroke decision. Not the book.

The shipping interior stays 2pt. These four pages redraw Milo's gill
fronds so a 4pt stroke still leaves paper between them. A comparison
sheet places each sample next to the current 2pt page.

Run: python3 stroke_samples.py
"""
import os

W, H = 2550, 3300
MARGIN = 150
DPI = 300
SC = "#1a1a1a"


def pt(points):
    return round(points * DPI / 72.0, 2)


SW4 = pt(4)
INNER = pt(1.5)
# Paper between gill strokes. Wider than the 4pt line so a child can color it.
GILL_GAP = pt(10)


def ellipse(cx, cy, rx, ry, sw=SW4, gill=False):
    mark = ' data-gill="1"' if gill else ""
    return (
        f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" '
        f'stroke="{SC}" stroke-width="{sw}"{mark} />'
    )


def circle(cx, cy, r, sw=SW4):
    return (
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" '
        f'stroke="{SC}" stroke-width="{sw}" />'
    )


def line(x1, y1, x2, y2, sw=SW4, dash=None):
    dashed = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
        f'stroke="{SC}" stroke-width="{sw}" stroke-linecap="round"{dashed} />'
    )


def path(d, sw=SW4, dash=None):
    dashed = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<path d="{d}" fill="none" stroke="{SC}" stroke-width="{sw}" '
        f'stroke-linecap="round" stroke-linejoin="round"{dashed} />'
    )


def text(x, y, t, size=36):
    safe = str(t).replace("&", "&amp;").replace("<", "&lt;")
    return (
        f'<text x="{x}" y="{y}" text-anchor="middle" font-family="Arial, sans-serif" '
        f'font-size="{size}" font-weight="bold" fill="{SC}">{safe}</text>'
    )


def page(body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}">\n<rect width="{W}" height="{H}" fill="white"/>\n'
        f'{body}\n</svg>'
    )


def wide_milo(cx, cy, scale=1.0):
    """Milo whose gill fronds stay separate at a 4pt stroke.

    Three lobes on each side. Their centerlines are a frond-height plus
    the stroke plus GILL_GAP apart, so the ink does not touch.
    """
    r = 150 * scale
    lobe_ry = 22 * scale
    spacing = lobe_ry * 2 + SW4 + GILL_GAP
    s = ""
    s += ellipse(cx, cy - r * 0.15, r * 0.95, r * 0.8)
    s += ellipse(cx, cy + r * 0.85, r * 0.62, r * 0.95)
    s += path(
        f"M {cx} {cy + r * 1.7} "
        f"Q {cx + r * 0.55} {cy + r * 2.15} {cx + r * 0.35} {cy + r * 2.55} "
        f"Q {cx} {cy + r * 2.35} {cx - r * 0.35} {cy + r * 2.55} "
        f"Q {cx - r * 0.55} {cy + r * 2.15} {cx} {cy + r * 1.7} Z"
    )
    s += circle(cx - r * 0.32, cy - r * 0.35, 26 * scale)
    s += circle(cx + r * 0.32, cy - r * 0.35, 26 * scale)
    s += circle(cx - r * 0.32, cy - r * 0.35, 10 * scale, sw=INNER)
    s += circle(cx + r * 0.32, cy - r * 0.35, 10 * scale, sw=INNER)
    s += path(
        f"M {cx - r * 0.28} {cy - r * 0.05} Q {cx} {cy + r * 0.12} {cx + r * 0.28} {cy - r * 0.05}"
    )
    for side in (-1, 1):
        attach = cx + side * r * 0.92
        for i in (-1, 0, 1):
            gy = (cy - r * 0.15) + i * spacing
            s += ellipse(attach + side * (70 * scale), gy, 78 * scale, lobe_ry, gill=True)
    return s


def meet():
    body = text(W // 2, MARGIN + 80, "MEET MILO", 64)
    body += text(W // 2, MARGIN + 160, "4pt sample — not the book", 32)
    body += wide_milo(W // 2, 1500, 1.35)
    body += text(W // 2, H - MARGIN - 80, "Color Milo.", 36)
    return page(body)


def home():
    body = text(W // 2, MARGIN + 80, "MILO'S HOME", 64)
    body += text(W // 2, MARGIN + 160, "4pt sample — not the book", 32)
    body += wide_milo(W // 2, 1450, 0.95)
    for x, h in ((420, 520), (2130, 460)):
        body += path(
            f"M {x - 50} 2500 L {x} {2500 - h} L {x + 50} 2500 Z"
        )
        body += ellipse(x - 70, 2300, 80, 36)
        body += ellipse(x + 70, 2140, 80, 36)
    body += text(W // 2, H - MARGIN - 80, "Color Milo's home.", 36)
    return page(body)


def trace():
    body = text(W // 2, MARGIN + 80, "TRACE THE LINE", 64)
    body += text(W // 2, MARGIN + 160, "4pt sample — not the book", 32)
    body += path(
        f"M 420 1650 Q 900 1100 1275 1650 T 2130 1650",
        dash="48 32",
    )
    body += wide_milo(520, 2100, 0.72)
    body += path(
        "M 1980 1500 L 2140 1380 L 2300 1500 L 2200 1500 L 2260 1680 "
        "L 2100 1680 L 2160 1500 Z"
    )
    body += text(W // 2, H - MARGIN - 80, "Trace the dotted line.", 36)
    return page(body)


def swim():
    body = text(W // 2, MARGIN + 80, "BORN TO SWIM", 64)
    body += text(W // 2, MARGIN + 160, "4pt sample — not the book", 32)
    body += wide_milo(W // 2, 1550, 1.15)
    body += path(
        f"M {W // 2 - 280} 1680 L {W // 2 - 360} 1860 L {W // 2 - 220} 1860 "
        f"L {W // 2 - 220} 2140 L {W // 2 + 220} 2140 L {W // 2 + 220} 1860 "
        f"L {W // 2 + 360} 1860 L {W // 2 + 280} 1680 Z"
    )
    body += text(W // 2, H - MARGIN - 80, "Color the shirt and the words.", 36)
    return page(body)


SAMPLES = (
    ("meet", "page_02.svg", meet),
    ("home", "page_06.svg", home),
    ("trace", "page_11.svg", trace),
    ("swim", "page_37.svg", swim),
)


def _inner(svg_text):
    start = svg_text.find(">") + 1
    end = svg_text.rfind("</svg>")
    return svg_text[start:end]


def comparison_sheet(sample_dir, book_dir):
    cell_w, cell_h = 520, 673
    label_h = 44
    gap = 24
    cols = 2
    rows = len(SAMPLES)
    sheet_w = gap + cols * (cell_w + gap)
    sheet_h = 90 + rows * (cell_h + label_h + gap) + gap
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{sheet_w}" height="{sheet_h}" '
        f'viewBox="0 0 {sheet_w} {sheet_h}">',
        f'<rect width="{sheet_w}" height="{sheet_h}" fill="white"/>',
        text(sheet_w // 2, 48, "Stroke samples. 2pt is the book. 4pt is not.", 28),
    ]
    for row, (name, book_name, _fn) in enumerate(SAMPLES):
        y = 80 + row * (cell_h + label_h + gap)
        for col, (folder, filename, caption) in enumerate(
            (
                (book_dir, book_name, "2pt default"),
                (sample_dir, f"{name}.svg", "4pt redraw"),
            )
        ):
            x = gap + col * (cell_w + gap)
            with open(os.path.join(folder, filename), encoding="utf-8") as handle:
                svg_text = handle.read()
            parts.append(text(x + cell_w // 2, y + 28, caption, 22))
            parts.append(
                f'<svg x="{x}" y="{y + label_h}" width="{cell_w}" height="{cell_h}" '
                f'viewBox="0 0 {W} {H}">{_inner(svg_text)}</svg>'
            )
    parts.append("</svg>")
    return "\n".join(parts)


def write_samples(root=None):
    root = root or os.path.dirname(os.path.abspath(__file__))
    sample_dir = os.path.join(root, "drafts", "stroke_4pt")
    book_dir = os.path.join(root, "pages_v3")
    os.makedirs(sample_dir, exist_ok=True)
    for name, _book, fn in SAMPLES:
        path = os.path.join(sample_dir, f"{name}.svg")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(fn())
        print(f"  {path}")
    sheet = os.path.join(root, "drafts", "stroke_compare.svg")
    with open(sheet, "w", encoding="utf-8") as handle:
        handle.write(comparison_sheet(sample_dir, book_dir))
    print(f"  {sheet}")
    return sample_dir, sheet


if __name__ == "__main__":
    write_samples()
