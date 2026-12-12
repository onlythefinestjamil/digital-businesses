"""Colorable-region and closed-outline checks for ages 4-6.

A region is paper a child is expected to fill: a closed outline at least
0.50 inch on its long side, a band between two concentric outlines, or a
channel between two long parallel lines. The clear opening has to be at
least 0.20 inch, which is wide enough for a crayon at this age. Dots,
pupils, and other marks shorter than 0.50 inch are not regions.

An outline leaks when a long path comes back within 0.04 inch of its
start and does not close. Smiles, waves, and guides have endpoints far
apart, so they are not leaks.

Canvas units are 300 DPI. 0.20 inch is 60 units. 0.50 inch is 150.
"""

import math
import re

from tests.svg_bounds import _apply, _mul, _path_points, _scale_of, _transform

MIN_REGION = 60.0
MIN_LENGTH = 150.0
OUTLINE_SW = 7.5
LEAK_GAP = 12.0


def _local(tag):
    return tag.split("}")[-1]


def _walk(el, ctm, out):
    t = _mul(ctm, _transform(el.get("transform")))
    out.append((el, t))
    for child in list(el):
        _walk(child, t, out)


def _sw(el):
    try:
        return float(el.get("stroke-width") or 0)
    except ValueError:
        return 0.0


def _outline(el):
    return _sw(el) >= OUTLINE_SW and not el.get("stroke-dasharray")


def _subpaths(d):
    parts = re.split(r"(?=[Mm])", (d or "").strip())
    return [part for part in parts if part.strip()]


def _length(pts, scale):
    total = 0.0
    for a, b in zip(pts, pts[1:]):
        total += math.hypot(b[0] - a[0], b[1] - a[1])
    return total * scale


def _closed_box(tag, el, ctm):
    scale = _scale_of(ctm)
    if tag == "circle":
        r = float(el.get("r") or 0) * scale
        return 2 * r, 2 * r, float(el.get("cx") or 0), float(el.get("cy") or 0), float(el.get("r") or 0)
    if tag == "ellipse":
        rx = float(el.get("rx") or 0) * scale
        ry = float(el.get("ry") or 0) * scale
        return 2 * min(rx, ry), 2 * max(rx, ry), float(el.get("cx") or 0), float(el.get("cy") or 0), min(rx, ry) / (scale or 1)
    if tag == "rect":
        w = float(el.get("width") or 0) * scale
        h = float(el.get("height") or 0) * scale
        if min(w, h) > 2000:
            return None
        short, long = sorted((w, h))
        return short, long, None, None, None
    if tag == "path" and re.search(r"[Zz]", el.get("d") or ""):
        pts = _path_points(el.get("d") or "")
        if len(pts) < 3:
            return None
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        w = (max(xs) - min(xs)) * scale
        h = (max(ys) - min(ys)) * scale
        short, long = sorted((w, h))
        return short, long, None, None, None
    return None


def _line_geom(el, ctm):
    x1, y1 = _apply(ctm, float(el.get("x1") or 0), float(el.get("y1") or 0))
    x2, y2 = _apply(ctm, float(el.get("x2") or 0), float(el.get("y2") or 0))
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy)
    if length < 1:
        return None
    return x1, y1, x2, y2, dx / length, dy / length, length


def region_problems(root):
    """Return human-readable problems. Empty means the page passes."""
    problems = []
    nodes = []
    _walk(root, (1.0, 0.0, 0.0, 1.0, 0.0, 0.0), nodes)
    rings = []
    lines = []
    for el, ctm in nodes:
        tag = _local(el.tag)
        if tag == "path" and _outline(el):
            scale = _scale_of(ctm)
            for part in _subpaths(el.get("d") or ""):
                if re.search(r"[Zz]", part):
                    continue
                pts = _path_points(part)
                if len(pts) < 2:
                    continue
                gap = math.hypot(pts[-1][0] - pts[0][0], pts[-1][1] - pts[0][1]) * scale
                length = _length(pts, scale)
                if 0.75 < gap <= LEAK_GAP and length >= 100 and gap < length * 0.25:
                    problems.append(f"open outline gap {gap:.1f}px on a {length:.0f}px path")
        if not _outline(el):
            continue
        if tag in ("circle", "ellipse"):
            scale = _scale_of(ctm)
            if tag == "circle":
                cx, cy = float(el.get("cx") or 0), float(el.get("cy") or 0)
                rx = ry = float(el.get("r") or 0)
            else:
                cx, cy = float(el.get("cx") or 0), float(el.get("cy") or 0)
                rx, ry = float(el.get("rx") or 0), float(el.get("ry") or 0)
            x, y = _apply(ctm, cx, cy)
            rings.append((x, y, rx * scale, ry * scale, _sw(el)))
        if tag == "line":
            geom = _line_geom(el, ctm)
            if geom and geom[6] >= MIN_LENGTH * 0.8:
                lines.append((*geom, _sw(el)))
        box = _closed_box(tag, el, ctm)
        if not box:
            continue
        short, long, *_rest = box
        opening = short - _sw(el)
        if long >= MIN_LENGTH and opening < MIN_REGION:
            problems.append(
                f"{tag} opening {opening:.0f}px on a {long:.0f}px region (minimum {MIN_REGION:.0f}px)"
            )
    rings.sort(key=lambda item: (round(item[0] / 4) * 4, round(item[1] / 4) * 4, item[2] + item[3]))
    groups = []
    for ring in rings:
        placed = False
        for group in groups:
            if abs(group[0][0] - ring[0]) <= 4 and abs(group[0][1] - ring[1]) <= 4:
                group.append(ring)
                placed = True
                break
        if not placed:
            groups.append([ring])
    for group in groups:
        if len(group) < 2:
            continue
        group.sort(key=lambda item: item[2] + item[3])
        for inner, outer in zip(group, group[1:]):
            gap = min(outer[2] - inner[2], outer[3] - inner[3]) - (inner[4] + outer[4]) / 2
            outer_span = 2 * max(outer[2], outer[3])
            if 0 < gap < MIN_REGION and outer_span >= MIN_LENGTH:
                problems.append(f"concentric band {gap:.0f}px inside a {outer_span:.0f}px outline")
    for i, a in enumerate(lines):
        ax1, ay1, ax2, ay2, aux, auy, alen, asw = a
        for b in lines[i + 1 :]:
            bx1, by1, bx2, by2, bux, buy, blen, bsw = b
            if abs(aux * bux + auy * buy) < 0.985:
                continue
            vx, vy = (bx1 + bx2) / 2 - ax1, (by1 + by2) / 2 - ay1
            perp = abs(vx * auy - vy * aux)
            clear = perp - (asw + bsw) / 2
            if not (0 < clear < MIN_REGION):
                continue
            def project(x, y):
                return x * aux + y * auy

            a0, a1 = sorted((project(ax1, ay1), project(ax2, ay2)))
            b0, b1 = sorted((project(bx1, by1), project(bx2, by2)))
            overlap = min(a1, b1) - max(a0, b0)
            if overlap >= 80:
                problems.append(f"parallel lines leave a {clear:.0f}px channel over {overlap:.0f}px")
                break
    return problems
