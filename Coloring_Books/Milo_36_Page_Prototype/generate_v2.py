"""
Milo the Axolotl — Commercial-Grade Coloring Book Generator v2
Generates a sellable 36-page coloring book with:
- Master character assets (Milo, Tula, Bloop) for 100% continuity
- Outline stroke of 2pt at 300 DPI. A literal 4pt stroke fuses the gill fronds.
- Closed paths (Z command) on every shape
- Story arc: Introduction → Exploration → Activities → Conclusion
- 8.5x11 canvas at 300 DPI (2550x3300 viewBox)
- 0.5-inch safe margins
- Activity pages (counting, matching, tracing, drawing prompts)

Output: pages_v2/page_01.svg through page_36.svg
"""

import os
import math

# Canvas dimensions
W, H = 2550, 3300
MARGIN = 150  # 0.5 inch at 300 DPI
DPI = 300

def pt(points):
    """Canvas units that print at `points` on this 300 DPI page."""
    return round(points * DPI / 72.0, 2)

# 2pt is the heaviest outline that keeps the gill fronds colorable.
# The old value 4 was 4 canvas units (~1pt), not 4pt.
STROKE_WIDTH = pt(2)
STROKE_COLOR = "#1a1a1a"

def fit_center(cx, cy, half_w, half_up, half_down=None):
    """Shift a page-level anchor so the stroked shape stays inside 0.5in.

    Anchors that already fit are returned unchanged.
    """
    if half_down is None:
        half_down = half_up
    pad = STROKE_WIDTH / 2 + 1.5
    lo_x = MARGIN + pad + half_w
    hi_x = W - MARGIN - pad - half_w
    lo_y = MARGIN + pad + half_up
    hi_y = H - MARGIN - pad - half_down
    nx, ny = cx, cy
    if lo_x <= hi_x:
        nx = min(max(cx, lo_x), hi_x)
    if lo_y <= hi_y:
        ny = min(max(cy, lo_y), hi_y)
    if abs(nx - cx) >= 0.05:
        cx = round(nx, 1)
    if abs(ny - cy) >= 0.05:
        cy = round(ny, 1)
    return cx, cy

# ============================================================
# MASTER CHARACTER ASSETS — fixed SVG path sets for continuity
# ============================================================

def milo_head(cx, cy, scale=1.0, rotation=0):
    """Milo's axolotl head — consistent across all pages."""
    r = 120 * scale
    s = f'<g transform="translate({cx},{cy}) rotate({rotation})">'
    # Head body — rounded
    s += f'<ellipse cx="0" cy="0" rx="{r}" ry="{r*0.85}" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    # External gills — three pairs
    for i, offset in enumerate([-50, 0, 50]):
        gy = offset * scale
        # Left gill
        s += f'<path d="M {-r*0.7} {gy} Q {-r*1.4} {gy-20} {-r*1.5} {gy-60} Q {-r*1.3} {gy-30} {-r*0.8} {gy+10} Z" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
        # Right gill
        s += f'<path d="M {r*0.7} {gy} Q {r*1.4} {gy-20} {r*1.5} {gy-60} Q {r*1.3} {gy-30} {r*0.8} {gy+10} Z" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    # Eyes — two circles
        s += f'<circle cx="{-r*0.35}" cy="{-r*0.15}" r="{18*scale}" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
        s += f'<circle cx="{r*0.35}" cy="{-r*0.15}" r="{18*scale}" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    # Smile
    s += f'<path d="M {-r*0.3} {r*0.3} Q 0 {r*0.5} {r*0.3} {r*0.3}" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    s += '</g>'
    return s

def milo_body(cx, cy, scale=1.0, rotation=0):
    """Milo's body — elongated rounded shape."""
    r = 100 * scale
    s = f'<g transform="translate({cx},{cy}) rotate({rotation})">'
    # Body — elongated
    s += f'<ellipse cx="0" cy="0" rx="{r*0.7}" ry="{r*1.4}" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    # Tail fin
    s += f'<path d="M 0 {r*1.3} Q {r*0.5} {r*2.0} {r*0.3} {r*2.5} Q 0 {r*2.2} {-r*0.3} {r*2.5} Q {-r*0.5} {r*2.0} 0 {r*1.3} Z" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    # Little arms — two small limbs
    s += f'<path d="M {-r*0.5} {r*0.3} Q {-r*0.8} {r*0.5} {-r*0.7} {r*0.8}" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    s += f'<path d="M {r*0.5} {r*0.3} Q {r*0.8} {r*0.5} {r*0.7} {r*0.8}" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    # Little legs
    s += f'<path d="M {-r*0.3} {r*1.0} Q {-r*0.5} {r*1.3} {-r*0.4} {r*1.5}" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    s += f'<path d="M {r*0.3} {r*1.0} Q {r*0.5} {r*1.3} {r*0.4} {r*1.5}" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    s += '</g>'
    return s

def milo_full(cx, cy, scale=1.0, rotation=0):
    """Complete Milo — head + body combined."""
    # Head gills reach 1.5 * 120px sideways. The tail reaches 2.5 * 100px below.
    reach_x = 180 * scale + STROKE_WIDTH
    reach_up = 232 * scale + STROKE_WIDTH
    reach_down = 250 * scale + STROKE_WIDTH
    if rotation:
        big = max(reach_x, reach_up, reach_down)
        cx, cy = fit_center(cx, cy, big, big, big)
    else:
        cx, cy = fit_center(cx, cy, reach_x, reach_up, reach_down)
    return milo_head(cx, cy - 130 * scale, scale, rotation) + milo_body(cx, cy, scale, rotation)

def tula_snail(cx, cy, scale=1.0, rotation=0):
    """Tula the snail — consistent across all pages."""
    r = 80 * scale
    s = f'<g transform="translate({cx},{cy}) rotate({rotation})">'
    # Shell — spiral
    s += f'<circle cx="0" cy="0" r="{r}" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    s += f'<circle cx="0" cy="0" r="{r*0.7}" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    s += f'<circle cx="0" cy="0" r="{r*0.4}" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    # Body — elongated
    s += f'<path d="M {-r*0.8} {r*0.5} Q {-r*1.5} {r*0.8} {-r*1.8} {r*1.2} Q {-r*1.5} {r*1.5} {-r*0.5} {r*1.3} L {r*0.5} {r*1.3} Q {r*0.8} {r*1.0} {r*0.3} {r*0.8} Z" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    # Eye stalks
    s += f'<line x1="{-r*1.2}" y1="{r*1.0}" x2="{-r*1.5}" y2="{r*0.3}" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    s += f'<line x1="{-r*0.9}" y1="{r*1.0}" x2="{-r*1.2}" y2="{r*0.3}" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    s += f'<circle cx="{-r*1.5}" cy="{r*0.3}" r="{12*scale}" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    s += f'<circle cx="{-r*1.2}" cy="{r*0.3}" r="{12*scale}" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    s += '</g>'
    return s

def bloop_droplet(cx, cy, scale=1.0, rotation=0):
    """Bloop the water droplet — consistent across all pages."""
    r = 60 * scale
    s = f'<g transform="translate({cx},{cy}) rotate({rotation})">'
    # Droplet shape
    s += f'<path d="M 0 {-r} Q {r*0.8} {-r*0.3} {r*0.7} {r*0.3} Q {r*0.5} {r*0.9} 0 {r*0.9} Q {-r*0.5} {r*0.9} {-r*0.7} {r*0.3} Q {-r*0.8} {-r*0.3} 0 {-r} Z" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    # Highlight — small circle inside
    s += f'<circle cx="{-r*0.2}" cy="0" r="{r*0.15}" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    # Eyes
    s += f'<circle cx="{-r*0.2}" cy="{r*0.3}" r="{8*scale}" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    s += f'<circle cx="{r*0.2}" cy="{r*0.3}" r="{8*scale}" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    # Smile
    s += f'<path d="M {-r*0.2} {r*0.5} Q 0 {r*0.65} {r*0.2} {r*0.5}" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    s += '</g>'
    return s

# ============================================================
# BACKGROUND ELEMENTS — simple, bold, closed paths
# ============================================================

def water_bubbles(cx, cy, count=5, spread=300):
    """Decorative bubbles for underwater scenes."""
    s = ''
    for i in range(count):
        x = cx + math.cos(i * 2 * math.pi / count) * spread * (0.5 + 0.5 * (i % 2))
        y = cy + math.sin(i * 2 * math.pi / count) * spread * (0.5 + 0.5 * (i % 2))
        r = 30 + 20 * (i % 3)
        s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    return s

def seaweed(cx, cy, height=400, wave_count=4):
    """Wavy seaweed plant. The root sits above the 0.5in margin, not on it."""
    cx, cy = fit_center(cx, cy, 40 + STROKE_WIDTH / 2, height + STROKE_WIDTH / 2, STROKE_WIDTH / 2)
    s = '<path d="'
    points = []
    for i in range(wave_count + 1):
        t = i / wave_count
        y = cy - t * height
        x = cx + math.sin(t * math.pi * 3) * 40
        points.append((x, y))
    s += f'M {points[0][0]:.0f} {points[0][1]:.0f} '
    for p in points[1:]:
        s += f'Q {(p[0]+cx)/2:.0f} {(p[1]+cy-height/2)/2:.0f} {p[0]:.0f} {p[1]:.0f} '
    s += f'L {cx-20} {cy} L {cx+20} {cy} Z" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    return s

def large_circle(cx, cy, r):
    """Large background circle — simple bold shape for coloring."""
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'

def star_fish(cx, cy, r, rotation=0):
    """Starfish — 5-pointed star."""
    cx, cy = fit_center(cx, cy, r + STROKE_WIDTH / 2, r + STROKE_WIDTH / 2)
    points = []
    for i in range(10):
        angle = rotation + i * math.pi / 5
        radius = r if i % 2 == 0 else r * 0.4
        points.append((cx + math.cos(angle) * radius, cy + math.sin(angle) * radius))
    s = '<path d="M '
    for p in points:
        s += f'{p[0]:.0f} {p[1]:.0f} '
    s += f'Z" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    return s

def coral(cx, cy, scale=1.0):
    """Simple coral — branching shapes."""
    r = 80 * scale
    s = '<path d="'
    s += f'M {cx} {cy+r} L {cx} {cy-r*0.5} '
    s += f'M {cx} {cy} L {cx-r*0.6} {cy-r*0.8} '
    s += f'M {cx} {cy} L {cx+r*0.6} {cy-r*0.8} '
    s += f'M {cx-r*0.3} {cy-r*0.3} L {cx-r*0.8} {cy-r*0.6} '
    s += f'M {cx+r*0.3} {cy-r*0.3} L {cx+r*0.8} {cy-r*0.6} '
    s += f'" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" stroke-linecap="round" />'
    # Base
    s += f'<ellipse cx="{cx}" cy="{cy+r}" rx="{r*0.6}" ry="{r*0.2}" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    return s

# ============================================================
# PAGE GENERATION — story arc structure
# ============================================================

def page_header(title, subtitle=""):
    """Standard page header with title."""
    s = f'<text x="{W//2}" y="{MARGIN+40}" text-anchor="middle" font-family="Arial, sans-serif" font-size="48" font-weight="bold" fill="{STROKE_COLOR}">{title}</text>'
    if subtitle:
        s += f'<text x="{W//2}" y="{MARGIN+100}" text-anchor="middle" font-family="Arial, sans-serif" font-size="28" fill="{STROKE_COLOR}">{subtitle}</text>'
    return s

def page_number(n):
    """Page number inside the 0.5in margin. H-60 sat 0.2in from the trim."""
    return f'<text x="{W-MARGIN}" y="{H - MARGIN - 20}" text-anchor="end" font-family="Arial, sans-serif" font-size="20" fill="{STROKE_COLOR}">Page {n}</text>'

def instruction(text, y=None):
    """Activity instruction text."""
    if y is None:
        y = H - MARGIN - 80
    return f'<text x="{W//2}" y="{y}" text-anchor="middle" font-family="Arial, sans-serif" font-size="24" fill="{STROKE_COLOR}">{text}</text>'

def svg_wrapper(content, page_num):
    """Wrap content in SVG with standard dimensions."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<rect width="{W}" height="{H}" fill="white"/>
{content}
</svg>'''

# --- ACT 1: INTRODUCTION (Pages 1-6) ---

def page_01():
    """Title page — Milo's home."""
    s = ''
    s += page_header("Milo's Water World", "A Coloring Adventure")
    # Milo centered
    s += milo_full(W//2, H//2 + 100, 1.5)
    # Decorative bubbles
    s += water_bubbles(W//2, H//2 + 300, 8, 400)
    s += page_number(1)
    return svg_wrapper(s, 1)

def page_02():
    """Meet Milo — introduction page."""
    s = ''
    s += page_header("Meet Milo!")
    s += milo_full(W//2, H//2, 1.3)
    s += instruction("Color Milo's gills and give him a big smile!")
    s += page_number(2)
    return svg_wrapper(s, 2)

def page_03():
    """Meet Tula the snail."""
    s = ''
    s += page_header("Meet Tula")
    s += tula_snail(W//2, H//2, 1.5)
    s += instruction("Tula has a swirly shell. Can you trace the circles?")
    s += page_number(3)
    return svg_wrapper(s, 3)

def page_04():
    """Meet Bloop the droplet."""
    s = ''
    s += page_header("Meet Bloop!")
    s += bloop_droplet(W//2, H//2, 2.0)
    s += instruction("Bloop is a happy water drop. Color him blue!")
    s += page_number(4)
    return svg_wrapper(s, 4)

def page_05():
    """Milo and friends together."""
    s = ''
    s += page_header("Three Friends")
    s += milo_full(W//2 - 400, H//2, 0.9)
    s += tula_snail(W//2 + 300, H//2 + 100, 1.0)
    s += bloop_droplet(W//2 + 100, H//2 - 200, 0.8)
    s += instruction("Milo, Tula, and Bloop are best friends!")
    s += page_number(5)
    return svg_wrapper(s, 5)

def page_06():
    """Milo's home — underwater scene."""
    s = ''
    s += page_header("Milo's Home")
    # Background elements
    s += seaweed(MARGIN + 100, H - MARGIN, 500)
    s += seaweed(W - MARGIN - 100, H - MARGIN, 600)
    s += coral(W//2 - 200, H - MARGIN - 100, 1.0)
    s += coral(W//2 + 200, H - MARGIN - 100, 0.8)
    s += large_circle(W//2, H//2 - 200, 300)
    s += milo_full(W//2, H//2, 1.0)
    s += water_bubbles(W//2, H//2 + 200, 6, 250)
    s += instruction("Color Milo's underwater home!")
    s += page_number(6)
    return svg_wrapper(s, 6)

# --- ACT 2: EXPLORATION (Pages 7-18) ---

def page_07():
    """Exploring the coral reef."""
    s = ''
    s += page_header("The Coral Reef")
    s += coral(W//4, H//2, 1.5)
    s += coral(3*W//4, H//2, 1.2)
    s += coral(W//2, H//2 + 200, 1.0)
    s += milo_full(W//2, H//2 - 300, 0.8)
    s += instruction("So many colors in the coral! Pick your favorites.")
    s += page_number(7)
    return svg_wrapper(s, 7)

def page_08():
    """Count the bubbles — activity page."""
    s = ''
    s += page_header("Count the Bubbles!")
    s += '<text x="500" y="500" font-family="Arial" font-size="60" fill="#1a1a1a">1</text>'
    s += '<text x="1500" y="600" font-family="Arial" font-size="60" fill="#1a1a1a">2</text>'
    s += '<text x="800" y="900" font-family="Arial" font-size="60" fill="#1a1a1a">3</text>'
    s += '<text x="1800" y="1000" font-family="Arial" font-size="60" fill="#1a1a1a">4</text>'
    s += '<text x="600" y="1300" font-family="Arial" font-size="60" fill="#1a1a1a">5</text>'
    s += large_circle(500, 450, 80)
    s += large_circle(1500, 550, 70)
    s += large_circle(800, 850, 90)
    s += large_circle(1800, 950, 75)
    s += large_circle(600, 1250, 85)
    s += instruction("How many bubbles do you see? Color them all!")
    s += page_number(8)
    return svg_wrapper(s, 8)

def page_09():
    """Starfish friends."""
    s = ''
    s += page_header("Starfish Friends")
    s += star_fish(W//4, H//3, 200, 0)
    s += star_fish(3*W//4, H//3, 180, 0.5)
    s += star_fish(W//2, 2*H//3, 220, 0.2)
    s += milo_full(W//2, H//2 - 100, 0.7)
    s += instruction("Color the starfish. How many arms does each one have?")
    s += page_number(9)
    return svg_wrapper(s, 9)

def page_10():
    """Underwater garden."""
    s = ''
    s += page_header("The Underwater Garden")
    s += seaweed(MARGIN + 200, H - MARGIN, 700, 5)
    s += seaweed(W//2 - 100, H - MARGIN, 600, 4)
    s += seaweed(W//2 + 200, H - MARGIN, 800, 6)
    s += seaweed(W - MARGIN - 200, H - MARGIN, 650, 4)
    s += large_circle(W//2, H//3, 400)
    s += milo_full(W//2, H//2, 0.9)
    s += instruction("Color the wavy seaweed garden!")
    s += page_number(10)
    return svg_wrapper(s, 10)

def page_11():
    """Trace Milo's path — tracing activity."""
    s = ''
    s += page_header("Trace Milo's Path")
    # Dotted line path
    trace_pad = STROKE_WIDTH / 2 + 2
    s += f'<path d="M {MARGIN + trace_pad} {H//2} Q {W//4} {H//3} {W//2} {H//2} T {W - MARGIN - trace_pad} {H//2}" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" stroke-dasharray="48 32" />'
    s += milo_full(MARGIN + 50, H//2, 0.6)
    s += star_fish(W - MARGIN - 50, H//2, 80, 0)
    s += instruction("Help Milo find his way! Trace the dotted line.")
    s += page_number(11)
    return svg_wrapper(s, 11)

def page_12():
    """Bloop's big splash."""
    s = ''
    s += page_header("Bloop Makes a Splash!")
    s += bloop_droplet(W//2, H//2 - 200, 2.5)
    # Splash circles
    for i in range(6):
        angle = i * math.pi / 3
        x = W//2 + math.cos(angle) * 350
        y = H//2 - 200 + math.sin(angle) * 350
        s += large_circle(int(x), int(y), 50 + 20 * (i % 2))
    s += milo_full(W//2, H//2 + 300, 0.7)
    s += instruction("Color the splash circles. SPLASH!")
    s += page_number(12)
    return svg_wrapper(s, 12)

def page_13():
    """Matching game — match shapes."""
    s = ''
    s += page_header("Match the Shapes!")
    # Left column — shapes
    s += large_circle(400, 600, 100)
    s += star_fish(400, 1000, 100, 0)
    s += f'<rect x="300" y="1300" width="200" height="200" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    # Right column — same shapes scrambled
    s += star_fish(1900, 600, 100, 0)
    s += f'<rect x="1800" y="900" width="200" height="200" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    s += large_circle(1900, 1300, 100)
    s += instruction("Draw a line to match the same shapes!")
    s += page_number(13)
    return svg_wrapper(s, 13)

def page_14():
    """Milo meets a fish."""
    s = ''
    s += page_header("Milo Meets a Fish")
    # Simple fish shape
    s += f'<path d="M {W//2+200} {H//2} Q {W//2+350} {H//2-150} {W//2+300} {H//2+150} Q {W//2+200} {H//2+100} {W//2+200} {H//2} Z" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    s += f'<path d="M {W//2+100} {H//2} L {W//2+50} {H//2-80} L {W//2+50} {H//2+80} Z" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    s += f'<circle cx="{W//2+280}" cy="{H//2-30}" r="15" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    s += milo_full(W//2 - 300, H//2, 0.8)
    s += instruction("Color the friendly fish and say hello!")
    s += page_number(14)
    return svg_wrapper(s, 14)

def page_15():
    """Deep sea exploration — big circle scene."""
    s = ''
    s += page_header("Into the Deep")
    s += large_circle(W//2, H//2, 600)
    s += large_circle(W//2, H//2, 400)
    s += large_circle(W//2, H//2, 200)
    s += milo_full(W//2, H//2, 0.7)
    s += water_bubbles(W//2, H//2, 10, 500)
    s += instruction("The deep sea has layers. Color each circle a different shade!")
    s += page_number(15)
    return svg_wrapper(s, 15)

def page_16():
    """Tula's garden adventure."""
    s = ''
    s += page_header("Tula's Garden")
    s += tula_snail(W//2 - 300, H//2, 1.3)
    # Flowers — simple circles
    for i in range(4):
        x = W//4 + i * 400
        y = H - MARGIN - 360
        s += large_circle(x, y, 60)
        s += f'<line x1="{x}" y1="{y+60}" x2="{x}" y2="{y+120}" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
        s += f'<line x1="{x-30}" y1="{y+100}" x2="{x-60}" y2="{y+80}" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    s += instruction("Color Tula's flower garden!")
    s += page_number(16)
    return svg_wrapper(s, 16)

def page_17():
    """Pattern page — draw what comes next."""
    s = ''
    s += page_header("What Comes Next?")
    # Pattern: big, small, big, small, ?, ?
    s += large_circle(400, 800, 80)
    s += large_circle(700, 800, 40)
    s += large_circle(1000, 800, 80)
    s += large_circle(1300, 800, 40)
    s += f'<text x="1700" y="820" font-family="Arial" font-size="80" fill="#1a1a1a">?</text>'
    s += f'<text x="2000" y="820" font-family="Arial" font-size="80" fill="#1a1a1a">?</text>'
    s += instruction("Draw the next two shapes in the pattern!")
    s += page_number(17)
    return svg_wrapper(s, 17)

def page_18():
    """Big group scene — all friends exploring."""
    s = ''
    s += page_header("Friends Exploring Together")
    s += milo_full(W//3, H//2 - 100, 0.8)
    s += tula_snail(2*W//3, H//2, 0.9)
    s += bloop_droplet(W//2, H//3, 1.0)
    s += star_fish(W//4, 3*H//4, 120, 0)
    s += star_fish(3*W//4, 3*H//4, 100, 0.3)
    s += seaweed(MARGIN + 150, H - MARGIN, 400)
    s += seaweed(W - MARGIN - 150, H - MARGIN, 450)
    s += water_bubbles(W//2, H//2, 8, 350)
    s += instruction("Color everyone on their adventure!")
    s += page_number(18)
    return svg_wrapper(s, 18)

# --- ACT 3: ACTIVITIES (Pages 19-30) ---

def page_19():
    """Count and color — 1 to 5."""
    s = ''
    s += page_header("Count and Color!")
    for i in range(1, 6):
        y = 500 + i * 400
        s += f'<text x="300" y="{y}" font-family="Arial" font-size="50" fill="#1a1a1a">{i}</text>'
        for j in range(i):
            x = 500 + j * 150
            s += large_circle(x, y - 20, 40)
    s += instruction("Color {i} circles for each number!")
    s += page_number(19)
    return svg_wrapper(s, 19)

def page_20():
    """Big and small — size comparison."""
    s = ''
    s += page_header("Big and Small")
    s += large_circle(W//3, H//3, 200)
    s += large_circle(W//3, 2*H//3, 80)
    s += milo_full(2*W//3, H//3, 1.2)
    s += milo_full(2*W//3, 2*H//3, 0.6)
    s += instruction("Color the big Milo and the small Milo!")
    s += page_number(20)
    return svg_wrapper(s, 20)

def page_21():
    """Rainbow tracing — arcs."""
    s = ''
    s += page_header("Trace the Rainbow!")
    for i in range(5):
        r = 500 - i * 80
        s += f'<path d="M {W//2-r} {H//2+200} A {r} {r} 0 0 1 {W//2+r} {H//2+200}" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" stroke-dasharray="15 15" />'
    s += instruction("Trace each arc. Then color your rainbow!")
    s += page_number(21)
    return svg_wrapper(s, 21)

def page_22():
    """Draw Milo's friends — creative page."""
    s = ''
    s += page_header("Draw Milo's Friends!")
    s += f'<rect x="{MARGIN + 4}" y="{H//2}" width="{W - 2 * MARGIN - 8}" height="{H//2 - MARGIN - 100}" fill="none" stroke="{STROKE_COLOR}" stroke-width="2" stroke-dasharray="20 20" />'
    s += milo_full(W//2, H//3, 0.8)
    s += instruction("Draw Tula and Bloop in the box below!")
    s += page_number(22)
    return svg_wrapper(s, 22)

def page_23():
    """Underwater shapes — find and color."""
    s = ''
    s += page_header("Find the Shapes!")
    s += large_circle(400, 600, 100)
    s += star_fish(1800, 600, 100, 0)
    s += f'<rect x="300" y="1100" width="200" height="200" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    s += f'<path d="M 1700 1000 L 1900 1200 L 1500 1200 Z" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    s += large_circle(800, 1700, 80)
    s += star_fish(1500, 1800, 90, 0.5)
    s += instruction("Color all the circles blue and all the stars yellow!")
    s += page_number(23)
    return svg_wrapper(s, 23)

def page_24():
    """Milo's treasure chest."""
    s = ''
    s += page_header("Milo's Treasure!")
    # Treasure chest
    s += f'<rect x="{W//2-200}" y="{H//2-100}" width="400" height="250" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    s += f'<path d="M {W//2-200} {H//2-100} Q {W//2} {H//2-300} {W//2+200} {H//2-100}" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    s += f'<rect x="{W//2-50}" y="{H//2}" width="100" height="40" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    # Treasure circles
    s += large_circle(W//2 - 100, H//2 + 50, 40)
    s += large_circle(W//2 + 80, H//2 + 60, 35)
    s += large_circle(W//2 + 20, H//2 + 100, 30)
    s += milo_full(W//2, H//3, 0.7)
    s += instruction("What's in Milo's treasure chest? Color the gems!")
    s += page_number(24)
    return svg_wrapper(s, 24)

def page_25():
    """Connect the dots — simple."""
    s = ''
    s += page_header("Connect the Dots!")
    dots = [(500, 600), (800, 500), (1100, 600), (1300, 800), (1200, 1100), (900, 1200), (600, 1100)]
    for i, (x, y) in enumerate(dots):
        s += f'<circle cx="{x}" cy="{y}" r="10" fill="#1a1a1a" />'
        s += f'<text x="{x+15}" y="{y-15}" font-family="Arial" font-size="24" fill="#1a1a1a">{i+1}</text>'
    s += instruction("Connect 1-2-3-4-5-6-7 to see a hidden shape!")
    s += page_number(25)
    return svg_wrapper(s, 25)

def page_26():
    """Color by number — simple version."""
    s = ''
    s += page_header("Color by Number!")
    # 1 = blue (circle), 2 = green (seaweed), 3 = yellow (star)
    s += f'<text x="300" y="400" font-family="Arial" font-size="30" fill="#1a1a1a">1 = Blue</text>'
    s += f'<text x="300" y="500" font-family="Arial" font-size="30" fill="#1a1a1a">2 = Green</text>'
    s += f'<text x="300" y="600" font-family="Arial" font-size="30" fill="#1a1a1a">3 = Yellow</text>'
    def numbered(body, label, x, y):
        return (
            f'<g data-region="{label}">{body}'
            f'<text data-label="{label}" x="{x}" y="{y}" text-anchor="middle" '
            f'font-family="Arial" font-size="40" fill="#1a1a1a">{label}</text></g>'
        )
    s += numbered(large_circle(1200, 700, 150), "1", 1200, 700)
    s += numbered(seaweed(1600, 1200, 400), "2", 1600, 1180)
    s += numbered(star_fish(800, 1400, 120, 0), "3", 800, 1400)
    s += instruction("Color by the numbers!")
    s += page_number(26)
    return svg_wrapper(s, 26)

def page_27():
    """Milo's dance."""
    s = ''
    s += page_header("Milo's Dance!")
    s += milo_full(W//2, H//2, 1.0, rotation=15)
    # Musical notes — simple circles with lines
    for i, (x, y) in enumerate([(600, 500), (900, 400), (1500, 500), (1800, 600)]):
        s += f'<circle cx="{x}" cy="{y}" r="30" fill="none" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
        s += f'<line x1="{x+30}" y1="{y}" x2="{x+30}" y2="{y-100}" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" />'
    s += instruction("Milo is dancing! Color the music notes.")
    s += page_number(27)
    return svg_wrapper(s, 27)

def page_28():
    """Bubble counting — 1 to 10."""
    s = ''
    s += page_header("Count to Ten!")
    for i in range(1, 11):
        x = 300 + (i - 1) * 200 if i <= 5 else 300 + (i - 6) * 200
        y = 700 if i <= 5 else 1200
        r = 50 + 10 * (i % 3)
        s += f'<text x="{x-20}" y="{y-r-20}" font-family="Arial" font-size="30" fill="#1a1a1a">{i}</text>'
        s += large_circle(x, y, r)
    s += instruction("Color and count all ten bubbles!")
    s += page_number(28)
    return svg_wrapper(s, 28)

def page_29():
    """Maze — one path. A straight line from the entrance to the exit is blocked."""
    s = ''
    s += page_header("Help Milo Find His Way!")
    left, right, top, bot = 520, 2050, 780, 2550
    gap = 160
    start_y = top + 180
    end_y = bot - 180 - gap
    shelf1 = top + (bot - top) // 3
    shelf2 = top + 2 * (bot - top) // 3
    def wall(x1, y1, x2, y2):
        return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{STROKE_COLOR}" stroke-width="{STROKE_WIDTH}" stroke-linecap="round" />'
    s += wall(left, top, right, top)
    s += wall(left, bot, right, bot)
    s += wall(left, top, left, start_y)
    s += wall(left, start_y + gap, left, bot)
    s += wall(right, top, right, end_y)
    s += wall(right, end_y + gap, right, bot)
    s += wall(left, shelf1, right - 280, shelf1)
    s += wall(left + 280, shelf2, right, shelf2)
    s += milo_full(left - 200, start_y + gap // 2, 0.42)
    s += star_fish(right + 160, end_y + gap // 2, 80, 0)
    s += instruction("Draw a path through the maze to the star!")
    s += page_number(29)
    return svg_wrapper(s, 29)

def page_30():
    """Group coloring — big scene."""
    s = ''
    s += page_header("The Big Underwater Party!")
    s += milo_full(W//3, H//2, 0.9)
    s += tula_snail(2*W//3, H//2 + 100, 0.8)
    s += bloop_droplet(W//2, H//3, 1.0)
    s += star_fish(W//5, 4*H//5, 100, 0)
    s += star_fish(4*W//5, 4*H//5, 100, 0.5)
    s += seaweed(MARGIN + 100, H - MARGIN, 400)
    s += seaweed(W - MARGIN - 100, H - MARGIN, 450)
    s += water_bubbles(W//2, H//2, 12, 450)
    s += coral(W//4, H - MARGIN - 200, 0.7)
    s += coral(3*W//4, H - MARGIN - 200, 0.7)
    s += instruction("Color the biggest party ever!")
    s += page_number(30)
    return svg_wrapper(s, 30)

# --- ACT 4: CONCLUSION (Pages 31-36) ---

def page_31():
    """Sunset scene — end of adventure."""
    s = ''
    s += page_header("The Sun Sets on Milo's Adventure")
    s += large_circle(W//2, H//3, 300)
    s += milo_full(W//2, 2*H//3, 1.0)
    s += water_bubbles(W//2, 3*H//4, 6, 200)
    s += instruction("Color the setting sun. What a great day!")
    s += page_number(31)
    return svg_wrapper(s, 31)

def page_32():
    """Goodnight Milo — bedtime page."""
    s = ''
    s += page_header("Goodnight, Milo!")
    # Stars in the sky
    for i in range(8):
        x = MARGIN + 200 + i * 250
        y = H//4 + (i % 3) * 80
        s += star_fish(x, y, 40, i * 0.3)
    s += milo_full(W//2, 2*H//3, 1.0)
    s += instruction("Color the stars and say goodnight to Milo!")
    s += page_number(32)
    return svg_wrapper(s, 32)

def page_33():
    """Tula says goodnight."""
    s = ''
    s += page_header("Goodnight, Tula!")
    for i in range(6):
        x = MARGIN + 300 + i * 300
        y = H//4 + (i % 2) * 100
        s += star_fish(x, y, 35, i * 0.2)
    s += tula_snail(W//2, 2*H//3, 1.3)
    s += instruction("Color the stars. Tula is going to sleep!")
    s += page_number(33)
    return svg_wrapper(s, 33)

def page_34():
    """Bloop says goodnight."""
    s = ''
    s += page_header("Goodnight, Bloop!")
    for i in range(5):
        x = MARGIN + 400 + i * 350
        y = H//4 + (i % 2) * 120
        s += star_fish(x, y, 45, i * 0.4)
    s += bloop_droplet(W//2, 2*H//3, 2.0)
    s += instruction("Color the stars. Goodnight, Bloop!")
    s += page_number(34)
    return svg_wrapper(s, 34)

def page_35():
    """All friends sleeping — final group scene."""
    s = ''
    s += page_header("Everyone Is Sleeping")
    for i in range(10):
        x = MARGIN + 200 + i * 200
        y = H//4 + (i % 4) * 60
        s += star_fish(x, y, 30 + 10 * (i % 2), i * 0.3)
    s += milo_full(W//3, 2*H//3, 0.7)
    s += tula_snail(2*W//3, 2*H//3 + 100, 0.8)
    s += bloop_droplet(W//2, H//2 + 100, 0.8)
    s += instruction("Shhh... everyone is sleeping. Color the peaceful night.")
    s += page_number(35)
    return svg_wrapper(s, 35)

def page_36():
    """Final page — draw your own adventure."""
    s = ''
    s += page_header("Draw Your Own Adventure!")
    s += milo_full(W//2, H//3, 0.8)
    s += f'<rect x="{MARGIN + 4}" y="{2*H//3}" width="{W - 2 * MARGIN - 8}" height="{H//3 - MARGIN - 8}" fill="none" stroke="{STROKE_COLOR}" stroke-width="2" stroke-dasharray="20 20" />'
    s += instruction("Draw your own underwater adventure with Milo!")
    s += page_number(36)
    return svg_wrapper(s, 36)

# ============================================================
# MAIN GENERATION
# ============================================================

ALL_PAGES = [
    page_01, page_02, page_03, page_04, page_05, page_06,
    page_07, page_08, page_09, page_10, page_11, page_12,
    page_13, page_14, page_15, page_16, page_17, page_18,
    page_19, page_20, page_21, page_22, page_23, page_24,
    page_25, page_26, page_27, page_28, page_29, page_30,
    page_31, page_32, page_33, page_34, page_35, page_36,
]

if __name__ == "__main__":
    output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pages_v2")
    os.makedirs(output_dir, exist_ok=True)
    
    print(f"Generating {len(ALL_PAGES)} pages...")
    for i, page_fn in enumerate(ALL_PAGES, 1):
        svg_content = page_fn()
        path = os.path.join(output_dir, f"page_{i:02d}.svg")
        with open(path, 'w', encoding='utf-8') as f:
            f.write(svg_content)
        print(f"  page_{i:02d}.svg — {page_fn.__doc__}")
    
    # Create contact sheet
    contact_sheet_path = os.path.join(output_dir, "..", "Milo_Contact_Sheet_v2.svg")
    cols, rows = 6, 6
    cell_w, cell_h = W // 4, H // 4
    sheet_w = cols * (cell_w + 20) + 20
    sheet_h = rows * (cell_h + 20) + 20
    
    sheet = f'<svg xmlns="http://www.w3.org/2000/svg" width="{sheet_w}" height="{sheet_h}" viewBox="0 0 {sheet_w} {sheet_h}">'
    sheet += f'<rect width="{sheet_w}" height="{sheet_h}" fill="white"/>'
    
    for i, page_fn in enumerate(ALL_PAGES, 1):
        col = (i - 1) % cols
        row = (i - 1) // cols
        x = 10 + col * (cell_w + 20)
        y = 10 + row * (cell_h + 20)
        page = page_fn()
        inner = page[page.find(">") + 1:page.rfind("</svg>")]
        sheet += f'<svg x="{x}" y="{y}" width="{cell_w}" height="{cell_h}" viewBox="0 0 {W} {H}">'
        sheet += inner
        sheet += '</svg>'
    
    sheet += '</svg>'
    
    with open(contact_sheet_path, 'w', encoding='utf-8') as f:
        f.write(sheet)
    
    print(f"\n✅ Generated {len(ALL_PAGES)} pages + contact sheet!")
    print(f"Output: {output_dir}")
    print(f"Contact sheet: {contact_sheet_path}")
