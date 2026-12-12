"""
Milo the Axolotl — Commercial-Grade Coloring Book v3
Rich, full pages with 20-30+ coloring areas per page.
Designed for ages 4-6 with bold lines and big shapes.
"""

import os
import math

W, H = 2550, 3300
MARGIN = 150  # 0.5 inch at 300 DPI
DPI = 300

def pt(points):
    """Canvas units that print at `points` on this 300 DPI page."""
    return round(points * DPI / 72.0, 2)

# 2pt is the heaviest outline that keeps the gill fronds as separate
# coloring regions. A literal 4pt stroke fuses those fronds.
SW = pt(2)          # 8.33 canvas units. Outline. Do not go thicker without a redraw.
GUIDE = pt(1.5)     # dotted activity guides
# Inner marks: pupils, highlights, spots. 1pt is the lightest stroke
# preflight accepts. The old value was 3 canvas units, about 0.72pt.
INNER = pt(1)
# Clear paper a crayon can enter at ages 4-6. 0.20 inch at 300 DPI.
MIN_REGION = 0.20 * DPI
DASH = "48 32"
SC = "#1a1a1a"
# Lowest y for floor art. The instruction baseline is H - MARGIN - 60 (3090).
ART_BOTTOM = H - MARGIN - 180  # 2970

def fit_center(cx, cy, half_w, half_up, half_down=None):
    """Shift a page-level anchor so the stroked shape stays inside 0.5in.

    Anchors that already fit are returned unchanged, so a safe page
    regenerates byte-for-byte. Shapes wider than the safe area are left
    in place and the margin test reports them.
    """
    if half_down is None:
        half_down = half_up
    pad = SW / 2 + 1.5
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

def g(transform=""):
    return f'<g transform="{transform}">' if transform else '<g>'

def eg():
    return '</g>'

def _sw(sw):
    return SW if sw is None else sw

def circle(cx, cy, r, sw=None):
    # A 1pt stroke closes a circle whose radius is under about 0.5pt.
    sw = _sw(sw)
    if sw == INNER:
        r = max(float(r), INNER / 2 + pt(0.6))
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{SC}" stroke-width="{sw}" />'

def ellipse(cx, cy, rx, ry, sw=None, extra=""):
    sw = _sw(sw)
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{SC}" stroke-width="{sw}"{extra} />'

def rect(x, y, w, h, sw=None, dash=None):
    sw = _sw(sw)
    dashed = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{SC}" stroke-width="{sw}"{dashed} />'

def line(x1, y1, x2, y2, sw=None, dash=None):
    sw = _sw(sw)
    dashed = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{SC}" stroke-width="{sw}" stroke-linecap="round"{dashed} />'

def pth(d, sw=None, dash=None):
    sw = _sw(sw)
    dashed = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{SC}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"{dashed} />'

def text(x, y, t, size=28):
    safe = str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f'<text x="{x}" y="{y}" text-anchor="middle" font-family="Arial, sans-serif" font-size="{size}" font-weight="bold" fill="{SC}">{safe}</text>'

# ============================================================
# RICH CHARACTER ASSETS — many internal shapes for coloring
# ============================================================

def _segment_ys(start, stop):
    """Y positions whose clear gap stays at least MIN_REGION."""
    span = stop - start
    step = MIN_REGION + SW + 1
    if span < step:
        return [(start + stop) / 2]
    count = min(4, int(span / step) + 1)
    while count > 1 and span / (count - 1) < step:
        count -= 1
    if count <= 1:
        return [(start + stop) / 2]
    step = span / (count - 1)
    return [start + i * step for i in range(count)]


def _ring_radii(outer):
    """Concentric radii with a colorable band between each pair."""
    step = MIN_REGION + SW + 1
    radii = []
    radius = outer
    while radius >= step * 0.45:
        radii.append(radius)
        radius -= step
    return radii or [outer]


def _wide_gills(r):
    """Three lobes a side, spaced so a 4pt stroke still leaves paper between them."""
    lobe_ry = max((MIN_REGION + SW) / 2, r * 0.11)
    spacing = lobe_ry * 2 + SW + pt(8)
    s = ""
    for side in (-1, 1):
        for i in (-1, 0, 1):
            s += ellipse(
                side * r * 1.25,
                -r * 0.45 + i * spacing,
                r * 0.48,
                lobe_ry,
                extra=' data-gill="1"',
            )
    return s


def milo_full(cx, cy, scale=1.0, rotation=0):
    """Milo with lots of internal detail — gills, segments, spots."""
    r = 140 * scale
    # Gill tips reach 1.6r sideways; the tail reaches 2.8r below the anchor.
    reach_x = r * (1.8 if SW >= pt(3.5) else 1.65) + SW
    reach_up = r * 1.7 + SW
    reach_down = r * 2.85 + SW
    if rotation:
        big = max(reach_x, reach_up, reach_down)
        cx, cy = fit_center(cx, cy, big, big, big)
    else:
        cx, cy = fit_center(cx, cy, reach_x, reach_up, reach_down)
    s = g(f"translate({cx},{cy}) rotate({rotation})")
    
    # Head
    s += ellipse(0, -r*0.8, r, r*0.85)
    
    if SW >= pt(3.5):
        s += _wide_gills(r)
    else:
        # External gills — 3 pairs with branch details
        for i, gy in enumerate([-0.9, -0.6, -0.3]):
            gy_val = gy * r * 0.3
            # Left gill — main branch
            s += pth(f"M {-r*0.7} {gy_val - r*0.1} Q {-r*1.5} {gy_val - r*0.3} {-r*1.6} {gy_val - r*0.6} Q {-r*1.4} {gy_val - r*0.2} {-r*0.8} {gy_val} Z")
            s += pth(f"M {r*0.7} {gy_val - r*0.1} Q {r*1.5} {gy_val - r*0.3} {r*1.6} {gy_val - r*0.6} Q {r*1.4} {gy_val - r*0.2} {r*0.8} {gy_val} Z")
    
    # Eyes — big circles with inner pupils
    s += circle(-r*0.35, -r*0.95, 25*scale)
    s += circle(r*0.35, -r*0.95, 25*scale)
    s += circle(-r*0.35, -r*0.95, 12*scale, sw=INNER)
    s += circle(r*0.35, -r*0.95, 12*scale, sw=INNER)
    
    # Smile
    s += pth(f"M {-r*0.35} {-r*0.65} Q 0 {-r*0.45} {r*0.35} {-r*0.65}")
    
    # Body — elongated with segments
    s += ellipse(0, r*0.3, r*0.7, r*1.3)
    
    # Body segments — horizontal lines, far enough apart to color between
    for sy in _segment_ys(-r * 0.3, r * 0.75):
        s += line(-r * 0.55, sy, r * 0.55, sy)
    
    # Spots on body — circles for coloring
    s += circle(-r*0.25, r*0.2, r*0.1)
    s += circle(r*0.2, r*0.5, r*0.08)
    s += circle(-r*0.15, r*0.8, r*0.09)
    s += circle(r*0.3, r*0.9, r*0.07)
    
    # Tail fin — large fan shape
    s += pth(f"M 0 {r*1.4} Q {r*0.8} {r*2.0} {r*0.5} {r*2.6} L {r*0.3} {r*2.4} Q {r*0.2} {r*2.8} 0 {r*2.6} Q {-r*0.2} {r*2.8} {-r*0.3} {r*2.4} L {-r*0.5} {r*2.6} Q {-r*0.8} {r*2.0} 0 {r*1.4} Z")
    
    # Tail rays. Two rays, wide enough that the channel between them colors.
    s += line(0, r*1.6, r*0.7, r*2.55)
    s += line(0, r*1.6, -r*0.7, r*2.55)
    
    # Little arms — with detail
    s += pth(f"M {-r*0.5} {r*0.2} Q {-r*0.9} {r*0.5} {-r*0.8} {r*0.9} L {-r*0.6} {r*0.8} Q {-r*0.7} {r*0.5} {-r*0.4} {r*0.3} Z")
    s += pth(f"M {r*0.5} {r*0.2} Q {r*0.9} {r*0.5} {r*0.8} {r*0.9} L {r*0.6} {r*0.8} Q {r*0.7} {r*0.5} {r*0.4} {r*0.3} Z")
    
    # Little legs. The foot is wide enough to color when the leg is long.
    s += pth(f"M {-r*0.25} {r*1.05} Q {-r*0.85} {r*1.45} {-r*0.6} {r*1.8} L {-r*0.18} {r*1.6} Z")
    s += pth(f"M {r*0.25} {r*1.05} Q {r*0.85} {r*1.45} {r*0.6} {r*1.8} L {r*0.18} {r*1.6} Z")
    
    s += eg()
    return s

def tula_snail(cx, cy, scale=1.0, rotation=0):
    """Tula with spiral shell and body detail."""
    r = 90 * scale
    s = g(f"translate({cx},{cy}) rotate({rotation})")
    
    # Shell rings. Each band is wide enough to color.
    for radius in _ring_radii(r):
        s += circle(0, 0, radius)
    
    # Shell spiral line
    s += pth(f"M {r*0.15} 0 Q {r*0.5} {r*0.3} {r*0.7} {r*0.2} Q {r*0.9} 0 {r*0.7} {-r*0.2} Q {r*0.3} {-r*0.4} 0 {-r*0.3} Q {-r*0.4} {-r*0.2} {-r*0.5} {0}")
    
    # Shell spots
    s += circle(-r*0.3, r*0.3, r*0.1)
    s += circle(r*0.4, -r*0.3, r*0.08)
    s += circle(r*0.2, r*0.4, r*0.06)
    
    # Body — wide flat shape
    s += pth(f"M {-r*0.8} {r*0.6} Q {-r*1.6} {r*1.0} {-r*2.0} {r*1.5} Q {-r*2.2} {r*1.8} {-r*1.8} {r*2.0} L {-r*0.5} {r*1.5} L {r*0.5} {r*1.5} Q {r*0.8} {r*1.2} {r*0.3} {r*0.9} Z")
    
    # Body segments
    for i, sy in enumerate(_segment_ys(r * 1.3, r * 1.9)):
        s += line(-r * (1.2 + 0.25 * i), sy, -r * (0.3 + 0.08 * i), sy)
    
    # Eye stalks. Spread so the channel between them stays colorable.
    s += line(-r*1.5, r*1.0, -r*1.95, r*0.15)
    s += line(-r*0.65, r*1.0, -r*0.95, r*0.4)
    s += circle(-r*1.95, r*0.15, 14*scale)
    s += circle(-r*0.95, r*0.4, 14*scale)
    s += line(-r*1.95, r*0.15, -r*2.25, -r*0.25)
    s += line(-r*0.95, r*0.4, -r*0.6, 0)
    
    # Smile
    s += pth(f"M {-r*0.8} {r*1.2} Q {-r*0.6} {r*1.4} {-r*0.4} {r*1.2}")
    
    s += eg()
    return s

def bloop_droplet(cx, cy, scale=1.0, rotation=0):
    """Bloop with lots of internal detail."""
    r = 70 * scale
    s = g(f"translate({cx},{cy}) rotate({rotation})")
    
    # Main droplet body
    s += pth(f"M 0 {-r*1.2} Q {r*0.9} {-r*0.4} {r*0.8} {r*0.4} Q {r*0.6} {r*1.0} 0 {r*1.0} Q {-r*0.6} {r*1.0} {-r*0.8} {r*0.4} Q {-r*0.9} {-r*0.4} 0 {-r*1.2} Z")
    
    # Highlight bubble inside
    s += circle(-r*0.25, -r*0.2, r*0.2)
    s += circle(-r*0.2, -r*0.15, r*0.1, sw=INNER)
    
    # Eyes — big
    s += circle(-r*0.3, r*0.3, 16*scale)
    s += circle(r*0.3, r*0.3, 16*scale)
    s += circle(-r*0.3, r*0.3, 8*scale, sw=INNER)
    s += circle(r*0.3, r*0.3, 8*scale, sw=INNER)
    
    # Smile — wide
    s += pth(f"M {-r*0.3} {r*0.55} Q 0 {r*0.75} {r*0.3} {r*0.55}")
    
    # Cheek circles
    s += circle(-r*0.5, r*0.5, r*0.08)
    s += circle(r*0.5, r*0.5, r*0.08)
    
    # Body segments — wavy lines
    s += pth(f"M {-r*0.7} {r*0.6} Q {-r*0.3} {r*0.7} {r*0.3} {r*0.7} Q {r*0.6} {r*0.7} {r*0.7} {r*0.5}")
    
    # Drip at bottom
    s += circle(0, r*1.1, r*0.08)
    
    s += eg()
    return s

def starfish(cx, cy, r, rotation=0):
    """5-pointed starfish with internal detail."""
    cx, cy = fit_center(cx, cy, r + SW / 2, r + SW / 2)
    points = []
    for i in range(10):
        angle = rotation + i * math.pi / 5
        radius = r if i % 2 == 0 else r * 0.45
        points.append((cx + math.cos(angle) * radius, cy + math.sin(angle) * radius))
    d = "M " + " L ".join(f"{p[0]:.0f} {p[1]:.0f}" for p in points) + " Z"
    s = pth(d)
    # Inner star
    inner_points = []
    for i in range(10):
        angle = rotation + i * math.pi / 5
        radius = r * 0.5 if i % 2 == 0 else r * 0.2
        inner_points.append((cx + math.cos(angle) * radius, cy + math.sin(angle) * radius))
    d2 = "M " + " L ".join(f"{p[0]:.0f} {p[1]:.0f}" for p in inner_points) + " Z"
    s += pth(d2, sw=INNER)
    # Center dot
    s += circle(cx, cy, r*0.1, sw=INNER)
    # Spots on arms
    for i in range(5):
        angle = rotation + i * 2 * math.pi / 5
        x = cx + math.cos(angle) * r * 0.7
        y = cy + math.sin(angle) * r * 0.7
        s += circle(int(x), int(y), r*0.06, sw=INNER)
    return s

def seaweed(cx, base_y, height=500, wave_count=5, width=80):
    """Rich seaweed with leaves."""
    # Stem swings ±50. Leaves sit 40px off the stem with rx=50, and ry=25
    # hangs below the base. Keep that whole plant inside the margin.
    reach_x = max(width / 2, 50 + 40 + 50) + SW / 2 + 2
    cx, base_y = fit_center(cx, base_y, reach_x, height + 25 + SW / 2, 25 + SW / 2)
    s = ''
    # Main stem — wavy
    points = []
    for i in range(wave_count * 4 + 1):
        t = i / (wave_count * 4)
        y = base_y - t * height
        x = cx + math.sin(t * math.pi * wave_count) * 50
        points.append((x, y))
    
    # Draw stem as filled path
    d = f"M {cx-width//2} {base_y} "
    for p in points:
        d += f"L {p[0]:.0f} {p[1]:.0f} "
    d += f"L {cx+width//2} {base_y} Z"
    s += pth(d)
    
    # Leaves along the stem
    for i in range(0, len(points), 3):
        p = points[i]
        # Left leaf
        s += ellipse(int(p[0]-40), int(p[1]), 50, 25)
        # Right leaf
        s += ellipse(int(p[0]+40), int(p[1]), 50, 25)
    
    return s

def coral(cx, cy, scale=1.0):
    """Coral with branches and details."""
    r = 100 * scale
    s = ''
    # Base mound. The short side stays wide enough to color.
    mound = max(r * 0.3, (MIN_REGION + SW) / 2)
    s += ellipse(cx, cy + r*0.5, max(r * 0.8, mound + 8), mound)
    # Main branches
    s += pth(f"M {cx} {cy+r*0.3} L {cx} {cy-r*0.5}")
    s += pth(f"M {cx} {cy} L {cx-r*0.5} {cy-r*0.7}")
    s += pth(f"M {cx} {cy} L {cx+r*0.5} {cy-r*0.7}")
    s += pth(f"M {cx-r*0.3} {cy-r*0.2} L {cx-r*0.7} {cy-r*0.4}")
    s += pth(f"M {cx+r*0.3} {cy-r*0.2} L {cx+r*0.7} {cy-r*0.4}")
    # Branch tips — circles
    s += circle(int(cx), int(cy - r*0.5), 20*scale)
    s += circle(int(cx - r*0.5), int(cy - r*0.7), 18*scale)
    s += circle(int(cx + r*0.5), int(cy - r*0.7), 18*scale)
    s += circle(int(cx - r*0.7), int(cy - r*0.4), 15*scale)
    s += circle(int(cx + r*0.7), int(cy - r*0.4), 15*scale)
    # Polyp dots on base
    s += circle(int(cx - r*0.3), int(cy + r*0.4), 8*scale, sw=INNER)
    s += circle(int(cx), int(cy + r*0.5), 8*scale, sw=INNER)
    s += circle(int(cx + r*0.3), int(cy + r*0.4), 8*scale, sw=INNER)
    return s

def fish(cx, cy, scale=1.0, flip=False):
    """Simple fish with internal detail."""
    r = 80 * scale
    dir = -1 if flip else 1
    s = g(f"translate({cx},{cy})")
    # Body
    s += pth(f"M {r*0.8*dir} 0 Q {r*1.2*dir} {-r*0.6} {r*0.3*dir} {-r*0.5} Q {-r*0.5*dir} {-r*0.4} {-r*0.4*dir} 0 Q {-r*0.5*dir} {r*0.4} {r*0.3*dir} {r*0.5} Q {r*1.2*dir} {r*0.6} {r*0.8*dir} 0 Z")
    # Tail
    s += pth(f"M {-r*0.4*dir} 0 L {-r*0.9*dir} {-r*0.5} L {-r*0.7*dir} 0 L {-r*0.9*dir} {r*0.5} Z")
    # Eye
    s += circle(int(r*0.5*dir), int(-r*0.15), 12*scale)
    s += circle(int(r*0.5*dir), int(-r*0.15), 5*scale, sw=INNER)
    # Fin
    s += pth(f"M {r*0.1*dir} {-r*0.4} Q {r*0.2*dir} {-r*0.7} {r*0.4*dir} {-r*0.5}")
    # Scales — arc lines
    s += pth(f"M {r*0.2*dir} {-r*0.2} Q {r*0.3*dir} 0 {r*0.2*dir} {r*0.2}")
    s += pth(f"M {0*dir} {-r*0.25} Q {r*0.1*dir} 0 {0*dir} {r*0.25}")
    s += pth(f"M {-r*0.2*dir} {-r*0.2} Q {-r*0.1*dir} 0 {-r*0.2*dir} {r*0.2}")
    # Smile
    s += pth(f"M {r*0.3*dir} {r*0.15} Q {r*0.1*dir} {r*0.3} {-r*0.1*dir} {r*0.2}")
    s += eg()
    return s

def rock(cx, cy, scale=1.0):
    """Rock with texture lines."""
    r = 100 * scale
    s = ''
    s += pth(f"M {cx-r} {cy} Q {cx-r*1.2} {cy-r*0.6} {cx-r*0.5} {cy-r} Q {cx} {cy-r*1.1} {cx+r*0.5} {cy-r} Q {cx+r*1.2} {cy-r*0.6} {cx+r} {cy} Z")
    s += pth(f"M {cx-r*0.7} {cy-r*0.5} Q {cx-r*0.3} {cy-r*0.8} {cx+r*0.2} {cy-r*0.6}")
    s += pth(f"M {cx-r*0.3} {cy-r*0.3} Q {cx+r*0.2} {cy-r*0.5} {cx+r*0.5} {cy-r*0.2}")
    s += circle(int(cx-r*0.4), int(cy-r*0.3), 15*scale, sw=INNER)
    s += circle(int(cx+r*0.3), int(cy-r*0.4), 12*scale, sw=INNER)
    return s

def shell(cx, cy, scale=1.0):
    """Seashell with ridges."""
    r = 70 * scale
    s = ''
    s += pth(f"M {cx-r} {cy+r*0.5} Q {cx-r*1.3} {cy-r*0.5} {cx} {cy-r} Q {cx+r*1.3} {cy-r*0.5} {cx+r} {cy+r*0.5} Z")
    # Ridges
    for i in range(5):
        offset = (i - 2) * r * 0.3
        s += pth(f"M {cx} {cy-r} Q {cx+offset} {cy-r*0.3} {cx+offset*0.8} {cy+r*0.5}")
    s += circle(int(cx), int(cy+r*0.6), r*0.15, sw=INNER)
    return s

def bubbles(cx, cy, count=8, spread=300):
    """Cluster of bubbles of various sizes."""
    s = ''
    for i in range(count):
        angle = i * 2 * math.pi / count
        dist = spread * (0.3 + 0.7 * ((i % 3) / 3))
        x = cx + math.cos(angle) * dist
        y = cy + math.sin(angle) * dist
        r = 25 + 20 * (i % 3)
        s += circle(int(x), int(y), r)
        # Inner highlight circle
        s += circle(int(x - r*0.3), int(y - r*0.3), r*0.2, sw=INNER)
    return s

def sun(cx, cy, r=200):
    """Sun with rays."""
    s = circle(cx, cy, r)
    s += circle(cx, cy, r*0.6, sw=INNER)
    # Rays
    for i in range(12):
        angle = i * math.pi / 6
        x1 = cx + math.cos(angle) * r
        y1 = cy + math.sin(angle) * r
        x2 = cx + math.cos(angle) * (r + 60)
        y2 = cy + math.sin(angle) * (r + 60)
        s += line(int(x1), int(y1), int(x2), int(y2))
    return s

def wave_line(x_start, y, length, amplitude=30, waves=4):
    """Wavy water line."""
    pad = SW / 2 + 1.5
    x0 = max(float(x_start), MARGIN + pad)
    x1 = min(float(x_start) + length, W - MARGIN - pad)
    length = x1 - x0
    if length <= 0:
        return ""
    y = min(max(float(y), MARGIN + pad + amplitude), H - MARGIN - pad - amplitude)
    points = []
    for i in range(waves * 4 + 1):
        t = i / (waves * 4)
        x = x0 + t * length
        y_val = y + math.sin(t * math.pi * waves) * amplitude
        points.append((x, y_val))
    d = "M " + " L ".join(f"{p[0]:.0f} {p[1]:.0f}" for p in points)
    return pth(d)

def sand_floor(variant=0):
    """A shore of wide pebbles and two waves. Stays above the instruction."""
    y = ART_BOTTOM - 30
    s = wave_line(MARGIN, y, W - 2 * MARGIN, 16, 5)
    s += wave_line(MARGIN, y - 46, W - 2 * MARGIN, 10, 6)
    rows = (
        ((420, 70), (980, 48), (1560, 64), (2080, 52)),
        ((520, 56), (1180, 72), (1740, 46), (2140, 60)),
        ((360, 62), (860, 44), (1420, 68), (1960, 50)),
    )
    for x, rx in rows[variant % 3]:
        s += ellipse(x, y - 78, rx, rx * 0.62)
    return s


def corner_kelp(height=320):
    """Two plants inset from the trim. fit_center keeps the leaves inside."""
    s = seaweed(380, ART_BOTTOM - 16, height, 4, 64)
    s += seaweed(W - 380, ART_BOTTOM - 16, height + 40, 5, 64)
    return s


def cloud(cx, cy, scale=1.0):
    """Three large puffs. No tiny interior lines."""
    s = ellipse(cx, cy, 100 * scale, 54 * scale)
    s += ellipse(cx - 78 * scale, cy + 12 * scale, 64 * scale, 40 * scale)
    s += ellipse(cx + 76 * scale, cy + 8 * scale, 58 * scale, 36 * scale)
    return s


def header(t):
    return text(W//2, MARGIN + 50, t, 48)

def subtitle(t):
    return text(W//2, MARGIN + 110, t, 28)

def page_num(n):
    # Keep the baseline inside the 0.5in margin. H-60 sat 0.2in from the trim.
    return f'<text x="{W-MARGIN}" y="{H - MARGIN - 20}" text-anchor="end" font-family="Arial, sans-serif" font-size="20" fill="{SC}">Page {n}</text>'

def instr(t):
    return text(W//2, H - MARGIN - 60, t, 26)

def svg_page(content, n):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n<rect width="{W}" height="{H}" fill="white"/>\n{content}\n</svg>'

# ============================================================
# 36 RICH PAGES — each with 20-30+ coloring areas
# ============================================================

def p01():
    """Title page — Milo's Water World."""
    s = header("MILO'S WATER WORLD")
    s += subtitle("A Coloring Adventure")
    s += milo_full(W//2, H//2, 1.8)
    s += bubbles(W//2, H//2 + 600, 12, 500)
    s += starfish(300, H - 400, 100)
    s += starfish(W-300, H-400, 90, 0.3)
    s += seaweed(200, H-380, 300)
    s += seaweed(W-200, H-380, 350)
    s += page_num(1)
    return svg_page(s, 1)

def p02():
    """Meet Milo — big and detailed."""
    s = header("MEET MILO!")
    s += milo_full(W//2, H//2, 2.2)
    s += bubbles(W//4, H//3, 6, 200)
    s += bubbles(3*W//4, 2*H//3, 6, 200)
    s += starfish(200, H-300, 80)
    s += starfish(W-200, H-300, 80, 0.4)
    s += instr("Color Milo.")
    s += page_num(2)
    return svg_page(s, 2)

def p03():
    """Meet Tula — snail with big shell."""
    s = header("MEET TULA!")
    s += tula_snail(W//2, H//2 - 100, 2.5)
    s += bubbles(W//3, 3*H//4, 5, 150)
    s += shell(W-400, H//2 + 200, 1.0)
    s += shell(W-600, H//2 + 400, 0.7)
    s += instr("Color Tula's shell.")
    s += page_num(3)
    return svg_page(s, 3)

def p04():
    """Meet Bloop — water droplet."""
    s = header("MEET BLOOP!")
    s += bloop_droplet(W//2, H//2, 3.5)
    s += bubbles(W//3, H//4, 5, 200)
    s += bubbles(2*W//3, 3*H//4, 5, 200)
    s += wave_line(MARGIN, ART_BOTTOM - 120, W-2*MARGIN, 40, 5)
    s += wave_line(MARGIN, ART_BOTTOM - 70, W-2*MARGIN, 30, 6)
    s += sand_floor(0)
    s += instr("Color Bloop.")
    s += page_num(4)
    return svg_page(s, 4)

def p05():
    """Three friends together — rich scene."""
    s = header("THREE FRIENDS")
    s += milo_full(W//3, H//2, 1.3)
    s += tula_snail(2*W//3, H//2 + 100, 1.5)
    s += bloop_droplet(W//2, H//3, 1.5)
    s += bubbles(W//2, 3*H//4, 8, 300)
    s += seaweed(200, H-380, 300)
    s += seaweed(W-200, H-380, 300)
    s += starfish(300, H-350, 70)
    s += starfish(W-300, H-350, 70, 0.2)
    s += instr("Color the three friends.")
    s += page_num(5)
    return svg_page(s, 5)

def p06():
    """Milo's home — rich underwater scene."""
    s = header("MILO'S HOME")
    # Background rocks
    s += rock(400, H-430, 1.5)
    s += rock(W-400, H-430, 1.2)
    s += rock(W//2, H-380, 1.0)
    # Seaweed forest
    s += seaweed(300, H-380, 600, 6, 80)
    s += seaweed(600, H-380, 700, 5, 70)
    s += seaweed(W-300, H-380, 650, 6, 80)
    s += seaweed(W-600, H-380, 550, 4, 60)
    # Coral
    s += coral(500, ART_BOTTOM - 80, 1.2)
    s += coral(W-500, ART_BOTTOM - 80, 1.0)
    # Milo in center
    s += milo_full(W//2, H//2, 1.2)
    # Bubbles everywhere
    s += bubbles(W//2, H//3, 10, 400)
    s += bubbles(W//4, 2*H//3, 6, 200)
    s += bubbles(3*W//4, 2*H//3, 6, 200)
    # Fish swimming
    s += fish(400, 800, 0.8)
    s += fish(W-500, 1000, 0.7, True)
    s += fish(600, H-600, 0.6)
    s += instr("Color Milo's home.")
    s += page_num(6)
    return svg_page(s, 6)

# Pages 7-36 — continuing the rich pattern

def p07():
    """Coral reef exploration — very rich."""
    s = header("THE CORAL REEF")
    s += coral(400, H//3, 2.0)
    s += coral(W//2, H//2, 2.5)
    s += coral(W-400, H//3, 1.8)
    s += coral(600, 2*H//3, 1.3)
    s += coral(W-600, 2*H//3, 1.5)
    s += milo_full(W//2, H//4, 0.8)
    s += fish(300, H//3, 0.6)
    s += fish(W-300, 2*H//3, 0.7, True)
    s += bubbles(W//2, 3*H//4, 8, 300)
    s += starfish(200, H-300, 80)
    s += starfish(W-200, H-300, 70, 0.4)
    s += instr("Color the coral.")
    s += page_num(7)
    return svg_page(s, 7)

def p08():
    """Count the bubbles — 1 to 5."""
    s = header("COUNT THE BUBBLES!")
    numbers = [(500, 600, 120), (1300, 550, 100), (800, 950, 140), (1800, 1000, 110), (600, 1400, 130)]
    for i, (x, y, r) in enumerate(numbers, 1):
        s += circle(x, y, r)
        s += circle(x, y, r*0.6, sw=INNER)
        s += circle(x - r*0.2, y - r*0.2, r*0.15, sw=INNER)
        s += text(x, y + r + 80, str(i), 40)
    # Shore and plants, not extra bubbles, so the count stays five.
    s += sand_floor(0)
    s += corner_kelp(260)
    s += milo_full(W // 2, 2300, 0.55)
    s += instr("Count the bubbles. Color them.")
    s += page_num(8)
    return svg_page(s, 8)

def p09():
    """Starfish friends — lots of starfish."""
    s = header("STARFISH FRIENDS")
    s += starfish(400, H//3, 250, 0)
    s += starfish(W-400, H//3, 220, 0.3)
    s += starfish(W//2, 2*H//3, 280, 0.1)
    s += starfish(300, 3*H//4, 150, 0.5)
    s += starfish(W-300, 3*H//4, 160, 0.2)
    s += milo_full(W//2, H//4, 0.6)
    s += bubbles(W//2, ART_BOTTOM - 450, 5, 150)
    s += sand_floor(1)
    s += instr("Color the starfish.")
    s += page_num(9)
    return svg_page(s, 9)

def p10():
    """Underwater garden — lots of seaweed."""
    s = header("THE UNDERWATER GARDEN")
    for x in range(MARGIN+100, W-MARGIN, 250):
        s += seaweed(x, H-380, 500 + (x % 200), 5 + (x % 3), 70)
    s += milo_full(W//2, H//3, 0.8)
    s += bubbles(W//2, H//2, 10, 400)
    s += coral(400, H-430, 0.8)
    s += coral(W-400, H-430, 0.8)
    s += fish(600, H//2, 0.5)
    s += fish(W-600, 2*H//3, 0.5, True)
    s += instr("Color the seaweed.")
    s += page_num(10)
    return svg_page(s, 10)

def p11():
    """Trace Milo's path — dotted line activity."""
    s = header("TRACE MILO'S PATH")
    trace_pad = SW / 2 + 2
    s += pth(
        f"M {MARGIN + trace_pad} {H//2} Q {W//4} {H//3} {W//2} {H//2} T {W - MARGIN - trace_pad} {H//2}",
        sw=SW,
        dash=DASH,
    )
    s += milo_full(MARGIN + 80, H//2, 0.7)
    s += starfish(W - MARGIN - 80, H//2, 100, 0)
    # Stars along the path
    for i in range(5):
        x = MARGIN + 300 + i * 350
        y = H//2 + math.sin(i) * 100
        s += starfish(int(x), int(y), 40, i*0.3)
    s += bubbles(W//2, 3*H//4, 5, 150)
    s += instr("Trace the dotted line.")
    s += page_num(11)
    return svg_page(s, 11)

def p12():
    """Bloop's big splash — water scene."""
    s = header("BLOOP MAKES A SPLASH!")
    s += bloop_droplet(W//2, H//3, 3.0)
    # Splash ripples
    for i in range(6):
        angle = i * math.pi / 3
        x = W//2 + math.cos(angle) * 450
        y = H//3 + math.sin(angle) * 400
        s += circle(int(x), int(y), 60 + 20*(i%2))
        s += circle(int(x), int(y), 40, sw=INNER)
    s += milo_full(W//2, 3*H//4, 0.8)
    s += wave_line(MARGIN, H-430, W-2*MARGIN, 50, 5)
    s += wave_line(MARGIN, H-380, W-2*MARGIN, 30, 6)
    s += instr("Color the splash.")
    s += page_num(12)
    return svg_page(s, 12)

def p13():
    """Match the shapes — matching activity."""
    s = header("MATCH THE SHAPES!")
    # Left column
    s += circle(400, 600, 120)
    s += starfish(400, 1000, 120, 0)
    s += rect(300, 1300, 200, 200)
    # Right column (scrambled)
    s += starfish(1900, 600, 120, 0)
    s += rect(1800, 900, 200, 200)
    s += circle(1900, 1300, 120)
    # Dotted guides. Right column is scrambled: star, square, circle.
    s += line(550, 600, 1750, 1300, sw=GUIDE, dash=DASH)   # circle to circle
    s += line(550, 1000, 1750, 600, sw=GUIDE, dash=DASH)   # star to star
    s += line(550, 1400, 1750, 1000, sw=GUIDE, dash=DASH)  # square to square
    s += bubbles(W//2, ART_BOTTOM - 450, 5, 150)
    s += sand_floor(1)
    s += corner_kelp(240)
    s += instr("Match the shapes.")
    s += page_num(13)
    return svg_page(s, 13)

def p14():
    """Milo meets a fish — rich scene."""
    s = header("MILO MEETS A FISH")
    s += fish(W//2 + 100, H//2, 2.0)
    s += milo_full(W//3, 2*H//3, 1.0)
    s += bubbles(W//2, H//3, 8, 300)
    s += seaweed(200, H-380, 400)
    s += seaweed(W-200, H-380, 400)
    s += coral(W-400, H-430, 0.8)
    s += rock(300, H-380, 0.7)
    s += instr("Color the fish.")
    s += page_num(14)
    return svg_page(s, 14)

def p15():
    """Deep sea — layered circles."""
    s = header("INTO THE DEEP")
    s += circle(W//2, H//2, 700)
    s += circle(W//2, H//2, 550)
    s += circle(W//2, H//2, 400)
    s += circle(W//2, H//2, 250)
    s += circle(W//2, H//2, 120)
    s += milo_full(W//2, H//2, 0.6)
    s += bubbles(W//4, H//3, 6, 150)
    s += bubbles(3*W//4, 2*H//3, 6, 150)
    s += fish(400, H//2, 0.5)
    s += fish(W-400, 2*H//3, 0.5, True)
    s += sand_floor(2)
    s += corner_kelp(220)
    s += instr("Color each ring.")
    s += page_num(15)
    return svg_page(s, 15)

def p16():
    """Tula's garden — flowers and snail."""
    s = header("TULA'S GARDEN")
    s += tula_snail(W//2, H//3, 1.5)
    # Flowers
    for i in range(6):
        x = 300 + i * 350
        y = 2150
        s += circle(x, y, 80)
        s += circle(x, y, 40, sw=INNER)
        # Petals
        for j in range(6):
            angle = j * math.pi / 3
            px = x + math.cos(angle) * 60
            py = y + math.sin(angle) * 60
            s += circle(int(px), int(py), 25)
        # Stem stops above the instruction line (it used to run to y=3250).
        s += line(x, y+80, x, y+200)
        # Leaf
        s += ellipse(x-40, y+150, 30, 15)
        s += ellipse(x+40, y+170, 30, 15)
    s += instr("Color the flowers.")
    s += page_num(16)
    return svg_page(s, 16)

def p17():
    """What comes next — pattern page."""
    s = header("WHAT COMES NEXT?")
    # Pattern: big circle, small star, repeat
    s += circle(300, 700, 90)
    s += starfish(600, 700, 50, 0)
    s += circle(900, 700, 90)
    s += starfish(1200, 700, 50, 0)
    s += circle(1500, 700, 90)
    s += starfish(1800, 700, 50, 0)
    # Question marks
    s += text(2050, 720, "?", 60)
    s += rect(1900, 650, 200, 150)
    s += starfish(300, 1200, 80, 0.3)
    s += circle(600, 1200, 120)
    s += starfish(900, 1200, 80, 0.3)
    s += circle(1200, 1200, 120)
    s += rect(1900, 1150, 200, 150)
    s += text(2050, 1220, "?", 60)
    s += sand_floor(0)
    s += corner_kelp(300)
    s += shell(W // 2, 2000, 1.1)
    s += instr("Draw the next shape.")
    s += page_num(17)
    return svg_page(s, 17)

def p18():
    """Big group scene — all friends exploring."""
    s = header("FRIENDS EXPLORING")
    s += milo_full(W//3, H//3, 1.0)
    s += tula_snail(2*W//3, H//3 + 100, 1.0)
    s += bloop_droplet(W//2, H//4, 1.2)
    s += fish(300, 2*H//3, 0.8)
    s += fish(W-300, 2*H//3, 0.8, True)
    s += starfish(400, 3*H//4, 120, 0)
    s += starfish(W-400, 3*H//4, 100, 0.3)
    s += seaweed(200, H-380, 400)
    s += seaweed(W-200, H-380, 400)
    s += seaweed(W//2, H-380, 350)
    s += bubbles(W//2, H//2, 10, 350)
    s += coral(600, H-430, 0.8)
    s += coral(W-600, H-430, 0.8)
    s += rock(W//2, H-330, 0.6)
    s += instr("Color the friends.")
    s += page_num(18)
    return svg_page(s, 18)

def p19():
    """Count and color 1 to 5."""
    s = header("COUNT AND COLOR!")
    for i in range(1, 6):
        y = 500 + i * 420
        s += text(200, y, str(i), 50)
        for j in range(i):
            x = 350 + j * 200
            r = 60 + 10*(j%2)
            s += circle(x, y - 20, r)
            s += circle(x - r*0.3, y - 20 - r*0.3, r*0.2, sw=INNER)
    # Plants only. Extra circles would change the count.
    s += wave_line(MARGIN, ART_BOTTOM - 40, W - 2 * MARGIN, 14, 5)
    s += seaweed(1900, ART_BOTTOM - 20, 420, 4, 60)
    s += seaweed(2200, ART_BOTTOM - 20, 300, 4, 56)
    s += instr("Color the circles.")
    s += page_num(19)
    return svg_page(s, 19)

def p20():
    """Big and small — comparison."""
    s = header("BIG AND SMALL")
    s += circle(W//3, H//3, 250)
    s += circle(W//3, H//3, 150, sw=INNER)
    s += circle(W//3, H//3, 50, sw=INNER)
    s += milo_full(2*W//3, H//3, 1.5)
    s += milo_full(2*W//3, 2*H//3, 0.7)
    s += starfish(300, 3*H//4, 120, 0)
    s += starfish(W-300, 3*H//4, 60, 0.3)
    s += bubbles(W//2, ART_BOTTOM - 450, 5, 150)
    s += sand_floor(2)
    s += corner_kelp(240)
    s += instr("Color the big one and the small one.")
    s += page_num(20)
    return svg_page(s, 20)

def p21():
    """Trace the rainbow — arcs."""
    s = header("TRACE THE RAINBOW!")
    for i in range(6):
        r = 600 - i * 80
        s += pth(f"M {W//2-r} {2*H//3} A {r} {r} 0 0 1 {W//2+r} {2*H//3}", sw=SW, dash=DASH)
    s += cloud(500, 560, 1.0)
    s += cloud(2050, 520, 0.9)
    s += starfish(W//2, 2*H//3 - 600, 80, 0)
    s += bubbles(W//4, 2*H//3, 5, 150)
    s += bubbles(3*W//4, 2*H//3, 5, 150)
    s += seaweed(300, H-380, 300)
    s += seaweed(W-300, H-380, 300)
    s += instr("Trace the rainbow.")
    s += page_num(21)
    return svg_page(s, 21)

def p22():
    """Draw your own — creative page."""
    s = header("DRAW MILO'S FRIENDS!")
    s += milo_full(W//2, H//3, 1.0)
    box_top = 2 * H // 3
    box_h = ART_BOTTOM - box_top
    frame = SW / 2 + 2
    s += rect(MARGIN + frame, box_top, W - 2 * (MARGIN + frame), box_h)
    # Dotted box for drawing. The old solid box ran through the instruction line.
    s += rect(MARGIN + frame + 30, box_top + 30, W - 2 * (MARGIN + frame) - 60, box_h - 60, sw=GUIDE, dash=DASH)
    s += bubbles(W//4, H//3, 4, 100)
    s += bubbles(3*W//4, H//3, 4, 100)
    s += instr("Draw two friends in the box.")
    s += page_num(22)
    return svg_page(s, 22)

def p23():
    """Find the shapes — mixed."""
    s = header("FIND THE SHAPES!")
    s += circle(400, 600, 120)
    s += circle(400, 600, 60, sw=INNER)
    s += starfish(1800, 600, 120, 0)
    s += rect(300, 900, 250, 250)
    s += rect(350, 950, 150, 150, sw=INNER)
    s += pth(f"M 1700 1000 L 1900 1200 L 1500 1200 Z")
    s += pth(f"M 1750 1050 L 1850 1170 L 1550 1170 Z", sw=INNER)
    s += circle(800, 1700, 90)
    s += circle(800, 1700, 45, sw=INNER)
    s += starfish(1500, 1800, 100, 0.5)
    s += starfish(1500, 1800, 50, 0.5)
    s += fish(600, H//4, 0.6)
    s += fish(W-600, H-400, 0.6, True)
    s += sand_floor(0)
    s += corner_kelp(200)
    s += instr("Color the circles and stars.")
    s += page_num(23)
    return svg_page(s, 23)

def p24():
    """Milo's treasure chest."""
    s = header("MILO'S TREASURE!")
    s += rect(W//2-250, H//2-100, 500, 300)
    s += pth(f"M {W//2-250} {H//2-100} Q {W//2} {H//2-350} {W//2+250} {H//2-100}")
    band = MIN_REGION + SW + 4
    s += rect(W//2-90, H//2-55, 180, band)
    s += rect(W//2-250, H//2+30, 500, band)
    # Treasure — gems, below the band
    s += circle(W//2-120, H//2+155, 40)
    s += circle(W//2-120, H//2+155, 18, sw=INNER)
    s += circle(W//2+90, H//2+155, 40)
    s += circle(W//2+90, H//2+155, 18, sw=INNER)
    s += circle(W//2, H//2+160, 32)
    s += circle(W//2, H//2+160, 14, sw=INNER)
    s += starfish(W//2-200, H//2+120, 40, 0)
    s += starfish(W//2+200, H//2+130, 35, 0.4)
    s += milo_full(W//2, H//4, 0.8)
    s += bubbles(W//2, 3*H//4, 6, 200)
    s += instr("Color the gems.")
    s += page_num(24)
    return svg_page(s, 24)

def p25():
    """Connect the dots 1-7."""
    s = header("CONNECT THE DOTS!")
    dots = [(500, 600), (800, 500), (1100, 600), (1300, 800), (1200, 1100), (900, 1200), (600, 1100)]
    for i, (x, y) in enumerate(dots, 1):
        s += circle(x, y, 12)
        s += text(x+25, y-20, str(i), 28)
    s += milo_full(1700, 900, 0.5)
    s += starfish(1700, 1300, 80, 0)
    s += bubbles(1600, 600, 4, 100)
    s += sand_floor(2)
    s += shell(1900, 1750, 1.0)
    s += shell(2150, 1680, 0.75)
    s += rock(480, 1750, 0.7)
    s += instr("Connect the dots.")
    s += page_num(25)
    return svg_page(s, 25)

def numbered_region(body, label, x, y, size=40):
    """A coloring region with its digit at an interior point."""
    mark = text(x, y, label, size).replace("<text ", f'<text data-label="{label}" ', 1)
    return f'<g data-region="{label}">{body}{mark}</g>'


def p26():
    """Color by number."""
    s = header("COLOR BY NUMBER!")
    s += text(300, 400, "1 = Blue", 36)
    s += text(300, 500, "2 = Green", 36)
    s += text(300, 600, "3 = Yellow", 36)
    # Each digit sits at the center of its region, or just inside a wide shape.
    s += numbered_region(
        circle(1200, 700, 150) + circle(1200, 700, 75, sw=INNER),
        "1",
        1200,
        700,
        40,
    )
    # 1610,840 is inside the seaweed stem, not in the empty swing of the wave.
    s += numbered_region(seaweed(1600, 1200, 400), "2", 1610, 840, 40)
    s += numbered_region(
        starfish(800, 1400, 120, 0) + starfish(800, 1400, 60, 0),
        "3",
        800,
        1400,
        40,
    )
    s += numbered_region(circle(1800, 1400, 80), "1", 1800, 1400, 36)
    s += numbered_region(starfish(500, 1700, 90, 0.3), "3", 500, 1700, 36)
    # A point in the fish body, not on the outline.
    s += numbered_region(fish(1500, 1700, 0.6), "1", 1512, 1700, 36)
    s += instr("Color by number.")
    s += page_num(26)
    return svg_page(s, 26)

def p27():
    """Milo's dance — music notes."""
    s = header("MILO'S DANCE!")
    s += milo_full(W//2, H//2, 1.2, rotation=15)
    # Music notes
    for i, (x, y) in enumerate([(500, 500), (800, 400), (1200, 500), (1600, 450), (1900, 550), (600, 900), (1700, 900)]):
        s += circle(x, y, 35)
        s += line(x+35, y, x+35, y-120)
        s += line(x+35, y-120, x+60, y-130)
    s += starfish(300, H-300, 70, 0)
    s += starfish(W-300, H-300, 70, 0.4)
    s += bubbles(W//2, H-400, 5, 150)
    s += sand_floor(1)
    s += instr("Color the notes.")
    s += page_num(27)
    return svg_page(s, 27)

def p28():
    """Count to 10 — bubbles."""
    s = header("COUNT TO TEN!")
    for i in range(1, 11):
        if i <= 5:
            x = 300 + (i-1) * 400
            y = 700
        else:
            x = 300 + (i-6) * 400
            y = 1200
        r = 70 + 15 * (i % 3)
        s += circle(x, y, r)
        s += circle(x, y, r*0.6, sw=INNER)
        s += circle(x - r*0.3, y - r*0.3, r*0.2, sw=INNER)
        s += text(x, y - r - 30, str(i), 36)
    s += milo_full(W//2, H-500, 0.5)
    s += sand_floor(2)
    s += corner_kelp(220)
    s += instr("Count to ten. Color them.")
    s += page_num(28)
    return svg_page(s, 28)

def p29():
    """Maze — one path. A straight line from the entrance to the exit is blocked."""
    s = header("HELP MILO FIND HIS WAY!")
    left, right, top, bot = 520, 2050, 780, 2550
    gap = 160
    start_y = top + 180
    end_y = bot - 180 - gap
    shelf1 = top + (bot - top) // 3
    shelf2 = top + 2 * (bot - top) // 3
    s += line(left, top, right, top)
    s += line(left, bot, right, bot)
    s += line(left, top, left, start_y)
    s += line(left, start_y + gap, left, bot)
    s += line(right, top, right, end_y)
    s += line(right, end_y + gap, right, bot)
    # Right-hand gap above shelf1, left-hand gap above shelf2.
    s += line(left, shelf1, right - 280, shelf1)
    s += line(left + 280, shelf2, right, shelf2)
    s += milo_full(left - 200, start_y + gap // 2, 0.42)
    s += starfish(right + 160, end_y + gap // 2, 80, 0)
    s += sand_floor(1)
    s += rock(420, 2780, 0.6)
    s += rock(W - 420, 2760, 0.55)
    s += instr("Find the path.")
    s += page_num(29)
    return svg_page(s, 29)

def p30():
    """Big party scene — everything together."""
    s = header("THE BIG UNDERWATER PARTY!")
    s += milo_full(W//3, H//3, 0.9)
    s += tula_snail(2*W//3, H//3+100, 0.8)
    s += bloop_droplet(W//2, H//4, 1.0)
    s += fish(300, H//2, 0.7)
    s += fish(W-300, H//2, 0.7, True)
    s += fish(500, 2*H//3, 0.5)
    s += fish(W-500, 2*H//3, 0.5, True)
    s += starfish(300, 3*H//4, 100, 0)
    s += starfish(W-300, 3*H//4, 100, 0.5)
    s += starfish(W//2, 3*H//4, 80, 0.2)
    s += seaweed(200, H-380, 400)
    s += seaweed(W-200, H-380, 400)
    s += seaweed(W//2, H-380, 350)
    s += bubbles(W//2, H//2, 15, 450)
    s += coral(400, H-430, 0.7)
    s += coral(W-400, H-430, 0.7)
    s += coral(W//2, H-410, 0.5)
    s += rock(600, H-330, 0.5)
    s += rock(W-600, H-330, 0.5)
    s += shell(W//4, H-300, 0.8)
    s += shell(3*W//4, H-300, 0.6)
    s += instr("Color the party.")
    s += page_num(30)
    return svg_page(s, 30)

def p31():
    """Sunset scene."""
    s = header("THE SUN SETS")
    s += sun(W//2, H//3, 250)
    s += milo_full(W//2, 2*H//3, 1.0)
    s += wave_line(MARGIN, H-430, W-2*MARGIN, 50, 5)
    s += wave_line(MARGIN, H-350, W-2*MARGIN, 30, 6)
    s += starfish(300, H-300, 60, 0)
    s += starfish(W-300, H-300, 60, 0.3)
    s += bubbles(W//2, 3*H//4, 6, 200)
    s += seaweed(200, H-330, 200)
    s += seaweed(W-200, H-330, 200)
    s += instr("Color the sun.")
    s += page_num(31)
    return svg_page(s, 31)

def p32():
    """Goodnight Milo — stars."""
    s = header("GOODNIGHT, MILO!")
    for i in range(10):
        x = MARGIN + 200 + i * 200
        y = H//4 + (i % 3) * 100
        s += starfish(x, y, 50, i*0.3)
        s += starfish(x, y, 25, i*0.3)
    s += milo_full(W//2, 2*H//3, 1.2)
    s += circle(W//4, H//3, 150)
    s += circle(W//4, H//3, 80, sw=INNER)
    s += bubbles(W//2, 3*H//4, 4, 100)
    s += sand_floor(0)
    s += instr("Color the stars. Good night, Milo.")
    s += page_num(32)
    return svg_page(s, 32)

def p33():
    """Goodnight Tula."""
    s = header("GOODNIGHT, TULA!")
    for i in range(8):
        x = MARGIN + 250 + i * 280
        y = H//4 + (i % 2) * 120
        s += starfish(x, y, 45, i*0.2)
        s += starfish(x, y, 22, i*0.2)
    s += tula_snail(W//2, 2*H//3, 1.5)
    s += circle(3*W//4, H//3, 120)
    s += circle(3*W//4, H//3, 60, sw=INNER)
    s += bubbles(W//4, 3*H//4, 4, 100)
    s += sand_floor(1)
    s += shell(420, 2500, 0.9)
    s += instr("Color the stars. Good night, Tula.")
    s += page_num(33)
    return svg_page(s, 33)

def p34():
    """Goodnight Bloop."""
    s = header("GOODNIGHT, BLOOP!")
    for i in range(7):
        x = MARGIN + 300 + i * 300
        y = H//4 + (i % 2) * 130
        s += starfish(x, y, 50, i*0.4)
        s += starfish(x, y, 25, i*0.4)
    s += bloop_droplet(W//2, 2*H//3, 2.0)
    s += circle(W//4, H//3, 100)
    s += circle(W//4, H//3, 50, sw=INNER)
    s += bubbles(W//2, 3*H//4, 4, 100)
    s += sand_floor(2)
    s += ellipse(W // 2, 2500, 180, 70)
    s += instr("Color the stars. Good night, Bloop.")
    s += page_num(34)
    return svg_page(s, 34)

def p35():
    """Everyone sleeping — final group scene."""
    s = header("EVERYONE IS SLEEPING")
    for i in range(12):
        x = MARGIN + 150 + i * 180
        y = H//4 + (i % 5) * 80
        s += starfish(x, y, 35 + 10*(i%2), i*0.3)
        s += starfish(x, y, 18, i*0.3)
    s += milo_full(W//3, 2*H//3, 0.8)
    s += tula_snail(2*W//3, 2*H//3+100, 0.8)
    s += bloop_droplet(W//2, H//2+50, 0.8)
    s += circle(W//4, H//4-100, 80)
    s += circle(W//4, H//4-100, 40, sw=INNER)
    s += wave_line(MARGIN, H-380, W-2*MARGIN, 30, 4)
    s += shell(500, 2680, 0.7)
    s += shell(W // 2, 2720, 0.8)
    s += shell(W - 500, 2680, 0.65)
    s += instr("Color the sleeping friends.")
    s += page_num(35)
    return svg_page(s, 35)

def p36():
    """Draw your own adventure — creative page."""
    s = header("DRAW YOUR OWN ADVENTURE!")
    s += milo_full(W//2, H//4, 0.8)
    box_top = H // 2
    box_h = ART_BOTTOM - box_top
    frame = SW / 2 + 2
    s += rect(MARGIN + frame, box_top, W - 2 * (MARGIN + frame), box_h)
    s += starfish(MARGIN+100, 3*H//4, 60, 0)
    s += starfish(W-MARGIN-100, 3*H//4, 50, 0.3)
    s += seaweed(MARGIN+80, H-380, 200)
    s += seaweed(W-MARGIN-80, H-380, 200)
    s += instr("Draw your own picture.")
    s += page_num(36)
    return svg_page(s, 36)

def milo_with_shirt(cx, cy, scale=1.0, rotation=0):
    """Milo wearing a tiny shirt — used for the 'Born to Swim' bonus page.

    Draws the standard Milo body/head/gills, then overlays a t-shirt path
    over the torso and renders BORN TO SWIM as outlined (colorable) text.
    """
    r = 140 * scale
    s = g(f"translate({cx},{cy}) rotate({rotation})")

    # Head
    s += ellipse(0, -r*0.8, r, r*0.85)
    if SW >= pt(3.5):
        s += _wide_gills(r)
    else:
        # External gills — 3 pairs with branch details
        for gy in (-0.9, -0.6, -0.3):
            gy_val = gy * r * 0.3
            s += pth(f"M {-r*0.7} {gy_val - r*0.1} Q {-r*1.5} {gy_val - r*0.3} {-r*1.6} {gy_val - r*0.6} Q {-r*1.4} {gy_val - r*0.2} {-r*0.8} {gy_val} Z")
            s += pth(f"M {r*0.7} {gy_val - r*0.1} Q {r*1.5} {gy_val - r*0.3} {r*1.6} {gy_val - r*0.6} Q {r*1.4} {gy_val - r*0.2} {r*0.8} {gy_val} Z")
    # Eyes + smile
    s += circle(-r*0.35, -r*0.95, 25*scale)
    s += circle(r*0.35, -r*0.95, 25*scale)
    s += circle(-r*0.35, -r*0.95, 12*scale, sw=INNER)
    s += circle(r*0.35, -r*0.95, 12*scale, sw=INNER)
    s += pth(f"M {-r*0.35} {-r*0.65} Q 0 {-r*0.45} {r*0.35} {-r*0.65}")

    # Body (behind shirt)
    s += ellipse(0, r*0.3, r*0.7, r*1.3)
    # Tail fin
    s += pth(f"M 0 {r*1.4} Q {r*0.8} {r*2.0} {r*0.5} {r*2.6} L {r*0.3} {r*2.4} Q {r*0.2} {r*2.8} 0 {r*2.6} Q {-r*0.2} {r*2.8} {-r*0.3} {r*2.4} L {-r*0.5} {r*2.6} Q {-r*0.8} {r*2.0} 0 {r*1.4} Z")
    s += line(0, r*1.6, r*0.7, r*2.55)
    s += line(0, r*1.6, -r*0.7, r*2.55)
    # Little arms
    s += pth(f"M {-r*0.5} {r*0.2} Q {-r*0.9} {r*0.5} {-r*0.8} {r*0.9} L {-r*0.6} {r*0.8} Q {-r*0.7} {r*0.5} {-r*0.4} {r*0.3} Z")
    s += pth(f"M {r*0.5} {r*0.2} Q {r*0.9} {r*0.5} {r*0.8} {r*0.9} L {r*0.6} {r*0.8} Q {r*0.7} {r*0.5} {r*0.4} {r*0.3} Z")

    # --- The shirt (drawn over the torso) ---
    # Shirt geometry in body-local coordinates; body center at y = r*0.3
    sx = r*0.78          # half shoulder width
    bw  = r*0.62         # half body width at hem
    top = -r*0.15        # shoulder line (just below chin)
    hem = r*1.05         # hem line
    neck_l, neck_r = -r*0.22, r*0.22
    # Sleeves
    sleeve_out = r*1.05
    sleeve_top = -r*0.05
    sleeve_mid = r*0.12
    shirt_d = (
        f"M {-sx} {top} "
        f"L {-sleeve_out} {sleeve_top} "
        f"L {-sleeve_out*0.92} {sleeve_mid} "
        f"L {-sx*0.7} {sleeve_mid*0.6} "
        f"L {-bw} {hem} "
        f"L {bw} {hem} "
        f"L {sx*0.7} {sleeve_mid*0.6} "
        f"L {sleeve_out*0.92} {sleeve_mid} "
        f"L {sleeve_out} {sleeve_top} "
        f"L {sx} {top} "
        f"L {neck_r} {top + r*0.05} "
        f"Q 0 {top - r*0.18} {neck_l} {top + r*0.05} "
        f"Z"
    )
    s += pth(shirt_d)
    # Collar ring (colorable)
    s += pth(f"M {neck_l} {top + r*0.05} Q 0 {top - r*0.18} {neck_r} {top + r*0.05} Q 0 {top - r*0.02} {neck_l} {top + r*0.05} Z")
    # Sleeve cuffs (two short lines each)
    s += line(-sleeve_out, sleeve_top, -sleeve_out*0.92, sleeve_mid)
    s += line(sleeve_out, sleeve_top, sleeve_out*0.92, sleeve_mid)
    # Hem stitch line
    s += line(-bw + r*0.05, hem - r*0.06, bw - r*0.05, hem - r*0.06)
    # A small pocket (square) on the chest — extra colorable shape
    pocket = r*0.18
    s += rect(-r*0.45, r*0.45, pocket*1.4, pocket*1.2)

    # BORN TO SWIM — outlined, colorable letters (two lines)
    letters_y1 = r*0.55
    letters_y2 = r*0.82
    s += f'<text x="0" y="{letters_y1:.0f}" text-anchor="middle" font-family="Arial Black, Arial, sans-serif" font-size="{r*0.34:.0f}" font-weight="bold" fill="none" stroke="{SC}" stroke-width="{max(2,SW)}">BORN TO</text>'
    s += f'<text x="0" y="{letters_y2:.0f}" text-anchor="middle" font-family="Arial Black, Arial, sans-serif" font-size="{r*0.42:.0f}" font-weight="bold" fill="none" stroke="{SC}" stroke-width="{max(2,SW)}">SWIM</text>'

    # Spots on body below shirt (colorable)
    s += circle(-r*0.2, r*1.2, r*0.08)
    s += circle(r*0.2, r*1.3, r*0.06)

    s += eg()
    return s

def p37_born_to_swim():
    """BONUS PAGE — 'Born to Swim': Milo in a tiny shirt with colorable text."""
    s = header("BORN TO SWIM")
    s += subtitle("A Milo Bonus Page")
    # Big centered Milo-in-shirt
    s += milo_with_shirt(W//2, H//2 + 80, 2.4)
    # Surrounding colorable decorations
    s += bubbles(W//3, H//4, 6, 200)
    s += bubbles(2*W//3, H//4 + 60, 6, 220)
    s += bubbles(W//4, 3*H//4, 5, 180)
    s += bubbles(3*W//4, 3*H//4, 5, 180)
    s += starfish(250, H//3, 90, 0)
    s += starfish(W - 250, H//3, 90, 0.4)
    s += starfish(300, H - 380, 70, 0.2)
    s += starfish(W - 300, H - 380, 70, 0.6)
    s += seaweed(220, H - 390, 380, 5, 70)
    s += seaweed(W - 220, H - 390, 420, 6, 75)
    s += wave_line(MARGIN, H - 320, W - 2*MARGIN, 28, 5)
    s += instr("Color the shirt and the words.")
    s += page_num(37)
    return svg_page(s, 37)


ALL_PAGES = [p01, p02, p03, p04, p05, p06, p07, p08, p09, p10,
             p11, p12, p13, p14, p15, p16, p17, p18, p19, p20,
             p21, p22, p23, p24, p25, p26, p27, p28, p29, p30,
             p31, p32, p33, p34, p35, p36, p37_born_to_swim]

def caregiver_note():
    """Draft page for a grown-up. Not part of the 37-page PDF."""
    lines = (
        "This book is for ages 4 to 6.",
        "Read the line at the bottom of each page.",
        "Sit with your child.",
        "Let them pick the colors.",
        "There is no wrong color.",
        "Some pages say count, trace, or draw.",
        "Stay on the page. Have fun.",
    )
    s = header("FOR THE GROWN-UP")
    y = 700
    for line in lines:
        s += text(W // 2, y, line, 40)
        y += 140
    return svg_page(s, 0)


def write_pages(output_dir, outline_pt=2):
    """Write all 37 pages. outline_pt 2 is the book. 4 is the optional redraw."""
    global SW
    previous = SW
    SW = pt(outline_pt)
    try:
        os.makedirs(output_dir, exist_ok=True)
        for i, fn in enumerate(ALL_PAGES, 1):
            filepath = os.path.join(output_dir, f"page_{i:02d}.svg")
            with open(filepath, "w", encoding="utf-8") as handle:
                handle.write(fn())
            print(f"  page_{i:02d}.svg — {fn.__doc__}")
    finally:
        SW = previous
    print(f"\nGenerated {len(ALL_PAGES)} pages at {outline_pt}pt → {output_dir}")


if __name__ == "__main__":
    import argparse

    here = os.path.dirname(os.path.abspath(__file__))
    parser = argparse.ArgumentParser(description="Write the Milo v3 interior.")
    parser.add_argument("--outline", type=float, default=2, help="Outline weight in points. Default 2.")
    parser.add_argument("--out", default=None, help="Output directory. Default pages_v3, or pages_4pt when outline is 4.")
    args = parser.parse_args()
    if args.out:
        output_dir = args.out
    elif args.outline == 2:
        output_dir = os.path.join(here, "pages_v3")
    else:
        output_dir = os.path.join(here, "pages_4pt")
    if args.outline == 2:
        draft_dir = os.path.join(here, "drafts")
        os.makedirs(draft_dir, exist_ok=True)
        draft_path = os.path.join(draft_dir, "caregiver_note.svg")
        with open(draft_path, "w", encoding="utf-8") as handle:
            handle.write(caregiver_note())
        print(f"  draft caregiver note — {draft_path}")
    write_pages(output_dir, args.outline)
