"""Axis-aligned ink bounds for Milo page SVGs.

Standard library only. Bounds include the stroke, in viewBox units.
Text is not ink: titles, instructions, and page numbers are measured
separately by the generators. A full-page paper rectangle is not art.
"""

import math
import re

_NUM = r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?"
_TOKEN = re.compile(rf"[MmLlHhVvCcSsQqTtAaZz]|{_NUM}")


def _mul(m2, m1):
    a2, b2, c2, d2, e2, f2 = m2
    a1, b1, c1, d1, e1, f1 = m1
    return (
        a2 * a1 + c2 * b1,
        b2 * a1 + d2 * b1,
        a2 * c1 + c2 * d1,
        b2 * c1 + d2 * d1,
        a2 * e1 + c2 * f1 + e2,
        b2 * e1 + d2 * f1 + f2,
    )


def _apply(m, x, y):
    a, b, c, d, e, f = m
    return (a * x + c * y + e, b * x + d * y + f)


def _invert(m):
    a, b, c, d, e, f = m
    det = a * d - b * c
    if abs(det) < 1e-9:
        return (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
    return (
        d / det,
        -b / det,
        -c / det,
        a / det,
        (c * f - d * e) / det,
        (b * e - a * f) / det,
    )


def _inside_polygon(x, y, pts):
    inside = False
    if len(pts) < 3:
        return False
    j = len(pts) - 1
    for i, (xi, yi) in enumerate(pts):
        xj, yj = pts[j]
        if (yi > y) != (yj > y):
            denom = yj - yi
            if abs(denom) > 1e-9 and x < (xj - xi) * (y - yi) / denom + xi:
                inside = not inside
        j = i
    return inside


def _scale_of(m):
    a, b, c, d, _, _ = m
    return math.sqrt(abs(a * d - c * b))


def _nums(text):
    return [float(n) for n in re.findall(_NUM, text or "")]


def _transform(text):
    ident = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
    if not text:
        return ident
    m = ident
    for name, args in re.findall(r"(matrix|translate|scale|rotate|skewX|skewY)\s*\(([^)]*)\)", text):
        n = _nums(args)
        if name == "matrix" and len(n) == 6:
            local = tuple(n)
        elif name == "translate":
            local = (1, 0, 0, 1, n[0], n[1] if len(n) > 1 else 0)
        elif name == "scale":
            sy = n[1] if len(n) > 1 else n[0]
            local = (n[0], 0, 0, sy, 0, 0)
        elif name == "rotate":
            ang = math.radians(n[0])
            cos, sin = math.cos(ang), math.sin(ang)
            rot = (cos, sin, -sin, cos, 0, 0)
            if len(n) >= 3:
                cx, cy = n[1], n[2]
                rot = _mul((1, 0, 0, 1, cx, cy), _mul(rot, (1, 0, 0, 1, -cx, -cy)))
            local = rot
        elif name == "skewX":
            local = (1, 0, math.tan(math.radians(n[0])), 1, 0, 0)
        elif name == "skewY":
            local = (1, math.tan(math.radians(n[0])), 0, 1, 0, 0)
        else:
            continue
        m = _mul(m, local)
    return m


def _style(el):
    out = {}
    for part in (el.get("style") or "").split(";"):
        if ":" in part:
            key, val = part.split(":", 1)
            out[key.strip().lower()] = val.strip()
    return out


def _inherited(el, parents, name, default=None):
    cur = el
    while cur is not None:
        styled = _style(cur)
        if name in styled:
            return styled[name]
        if cur.get(name) is not None:
            return cur.get(name)
        cur = parents.get(cur)
    return default


def _quad_bounds(p0, p1, p2):
    pts = []
    for i in range(33):
        t = i / 32
        u = 1 - t
        pts.append(
            (
                u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0],
                u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1],
            )
        )
    return pts


def _cubic_bounds(p0, p1, p2, p3):
    pts = []
    for i in range(33):
        t = i / 32
        u = 1 - t
        pts.append(
            (
                (u ** 3) * p0[0] + 3 * (u ** 2) * t * p1[0] + 3 * u * (t ** 2) * p2[0] + (t ** 3) * p3[0],
                (u ** 3) * p0[1] + 3 * (u ** 2) * t * p1[1] + 3 * u * (t ** 2) * p2[1] + (t ** 3) * p3[1],
            )
        )
    return pts


def _arc_points(p0, rx, ry, phi_deg, large, sweep, p1):
    """Sample an SVG elliptical arc, including endpoint extrema."""
    rx, ry = abs(rx), abs(ry)
    if rx < 1e-9 or ry < 1e-9:
        return [p0, p1]
    phi = math.radians(phi_deg % 360)
    cos_p, sin_p = math.cos(phi), math.sin(phi)
    dx, dy = (p0[0] - p1[0]) / 2, (p0[1] - p1[1]) / 2
    x1 = cos_p * dx + sin_p * dy
    y1 = -sin_p * dx + cos_p * dy
    lam = (x1 * x1) / (rx * rx) + (y1 * y1) / (ry * ry)
    if lam > 1:
        scale = math.sqrt(lam)
        rx *= scale
        ry *= scale
    sign = -1 if bool(large) == bool(sweep) else 1
    sq = (rx * rx * ry * ry - rx * rx * y1 * y1 - ry * ry * x1 * x1) / (
        rx * rx * y1 * y1 + ry * ry * x1 * x1
    )
    sq = max(0.0, sq)
    coef = sign * math.sqrt(sq)
    cxp = coef * rx * y1 / ry
    cyp = coef * -ry * x1 / rx
    cx = cos_p * cxp - sin_p * cyp + (p0[0] + p1[0]) / 2
    cy = sin_p * cxp + cos_p * cyp + (p0[1] + p1[1]) / 2

    def ang(ux, uy, vx, vy):
        dot = ux * vx + uy * vy
        det = ux * vy - uy * vx
        return math.atan2(det, dot)

    theta1 = ang(1, 0, (x1 - cxp) / rx, (y1 - cyp) / ry)
    delta = ang((x1 - cxp) / rx, (y1 - cyp) / ry, (-x1 - cxp) / rx, (-y1 - cyp) / ry)
    if not sweep and delta > 0:
        delta -= 2 * math.pi
    elif sweep and delta < 0:
        delta += 2 * math.pi
    steps = max(24, int(abs(delta) / (math.pi / 64)))
    pts = []
    for i in range(steps + 1):
        t = theta1 + delta * i / steps
        x = cx + rx * math.cos(t) * cos_p - ry * math.sin(t) * sin_p
        y = cy + rx * math.cos(t) * sin_p + ry * math.sin(t) * cos_p
        pts.append((x, y))
    pts.append(p1)
    return pts


def _path_points(d):
    tokens = _TOKEN.findall(d or "")
    if not tokens:
        return []
    i = 0
    cmd = None
    cx = cy = 0.0
    sx = sy = 0.0
    prev_ctrl = None
    prev_cmd = ""
    pts = []

    def take(count):
        nonlocal i
        vals = []
        for _ in range(count):
            if i >= len(tokens) or tokens[i].isalpha():
                break
            vals.append(float(tokens[i]))
            i += 1
        return vals

    while i < len(tokens):
        if tokens[i].isalpha():
            cmd = tokens[i]
            i += 1
        elif cmd is None:
            break
        rel = cmd.islower()
        op = cmd.upper()
        if op == "Z":
            cx, cy = sx, sy
            pts.append((cx, cy))
            prev_ctrl = None
            prev_cmd = op
            continue
        if op == "M":
            pair = take(2)
            if len(pair) < 2:
                break
            x, y = pair
            if rel:
                x += cx
                y += cy
            cx, cy = sx, sy = x, y
            pts.append((cx, cy))
            cmd = "l" if rel else "L"
            prev_ctrl = None
            prev_cmd = "M"
            continue
        if op == "L":
            pair = take(2)
            if len(pair) < 2:
                break
            x, y = pair
            if rel:
                x += cx
                y += cy
            cx, cy = x, y
            pts.append((cx, cy))
            prev_ctrl = None
            prev_cmd = op
            continue
        if op == "H":
            vals = take(1)
            if not vals:
                break
            x = vals[0] + (cx if rel else 0)
            cx = x
            pts.append((cx, cy))
            prev_ctrl = None
            prev_cmd = op
            continue
        if op == "V":
            vals = take(1)
            if not vals:
                break
            y = vals[0] + (cy if rel else 0)
            cy = y
            pts.append((cx, cy))
            prev_ctrl = None
            prev_cmd = op
            continue
        if op == "C":
            vals = take(6)
            if len(vals) < 6:
                break
            x1, y1, x2, y2, x, y = vals
            if rel:
                x1 += cx
                y1 += cy
                x2 += cx
                y2 += cy
                x += cx
                y += cy
            pts.extend(_cubic_bounds((cx, cy), (x1, y1), (x2, y2), (x, y)))
            prev_ctrl = (x2, y2)
            cx, cy = x, y
            prev_cmd = op
            continue
        if op == "S":
            vals = take(4)
            if len(vals) < 4:
                break
            x2, y2, x, y = vals
            if rel:
                x2 += cx
                y2 += cy
                x += cx
                y += cy
            if prev_cmd in ("C", "S") and prev_ctrl:
                x1 = 2 * cx - prev_ctrl[0]
                y1 = 2 * cy - prev_ctrl[1]
            else:
                x1, y1 = cx, cy
            pts.extend(_cubic_bounds((cx, cy), (x1, y1), (x2, y2), (x, y)))
            prev_ctrl = (x2, y2)
            cx, cy = x, y
            prev_cmd = op
            continue
        if op == "Q":
            vals = take(4)
            if len(vals) < 4:
                break
            x1, y1, x, y = vals
            if rel:
                x1 += cx
                y1 += cy
                x += cx
                y += cy
            pts.extend(_quad_bounds((cx, cy), (x1, y1), (x, y)))
            prev_ctrl = (x1, y1)
            cx, cy = x, y
            prev_cmd = op
            continue
        if op == "T":
            vals = take(2)
            if len(vals) < 2:
                break
            x, y = vals
            if rel:
                x += cx
                y += cy
            if prev_cmd in ("Q", "T") and prev_ctrl:
                x1 = 2 * cx - prev_ctrl[0]
                y1 = 2 * cy - prev_ctrl[1]
            else:
                x1, y1 = cx, cy
            pts.extend(_quad_bounds((cx, cy), (x1, y1), (x, y)))
            prev_ctrl = (x1, y1)
            cx, cy = x, y
            prev_cmd = op
            continue
        if op == "A":
            vals = take(7)
            if len(vals) < 7:
                break
            rx, ry, phi, large, sweep, x, y = vals
            if rel:
                x += cx
                y += cy
            pts.extend(_arc_points((cx, cy), rx, ry, phi, large >= 1, sweep >= 1, (x, y)))
            cx, cy = x, y
            prev_ctrl = None
            prev_cmd = op
            continue
        break
    return pts


def _ellipse_aabb(cx, cy, rx, ry, ctm):
    a, b, c, d, e, f = ctm
    x0 = a * cx + c * cy + e
    y0 = b * cx + d * cy + f
    hx = math.sqrt((a * rx) ** 2 + (c * ry) ** 2)
    hy = math.sqrt((b * rx) ** 2 + (d * ry) ** 2)
    return x0 - hx, y0 - hy, x0 + hx, y0 + hy


def _aabb(points):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    return min(xs), min(ys), max(xs), max(ys)


def _local_points(el):
    tag = el.tag.split("}")[-1]
    if tag == "rect":
        x, y = float(el.get("x", 0)), float(el.get("y", 0))
        w, h = float(el.get("width", 0)), float(el.get("height", 0))
        return [(x, y), (x + w, y), (x, y + h), (x + w, y + h)]
    if tag == "line":
        return [
            (float(el.get("x1", 0)), float(el.get("y1", 0))),
            (float(el.get("x2", 0)), float(el.get("y2", 0))),
        ]
    if tag == "path":
        return _path_points(el.get("d", ""))
    if tag in ("polyline", "polygon"):
        nums = _nums(el.get("points", ""))
        return list(zip(nums[0::2], nums[1::2]))
    return []


def _is_paper(el, view_w, view_h):
    tag = el.tag.split("}")[-1]
    if tag != "rect":
        return False
    x, y = float(el.get("x", 0)), float(el.get("y", 0))
    w, h = float(el.get("width", 0)), float(el.get("height", 0))
    return abs(x) < 1 and abs(y) < 1 and w >= view_w - 1 and h >= view_h - 1


def safe_box(root):
    """0.5in safe rectangle in viewBox units.

    width/height are 300 DPI pixels of the physical page, matching the
    generators (2550x3300 is 8.5x11). viewBox maps onto that page.
    """
    vb = root.get("viewBox")
    if vb:
        min_x, min_y, view_w, view_h = (float(n) for n in vb.split())
    else:
        min_x = min_y = 0.0
        view_w = float(re.sub(r"[^\d.]", "", root.get("width", "2550")) or 2550)
        view_h = float(re.sub(r"[^\d.]", "", root.get("height", "3300")) or 3300)
    width = float(re.sub(r"[^\d.]", "", root.get("width") or "") or view_w)
    height = float(re.sub(r"[^\d.]", "", root.get("height") or "") or view_h)
    page_w_in = width / 300.0
    page_h_in = height / 300.0
    margin_x = 0.5 * view_w / page_w_in
    margin_y = 0.5 * view_h / page_h_in
    box = (
        min_x + margin_x,
        min_y + margin_y,
        min_x + view_w - margin_x,
        min_y + view_h - margin_y,
    )
    return box, view_w, view_h


def ink_violations(root, slack=0.75):
    """Return (x, y) ink samples that leave the 0.5in safe box."""
    box, view_w, view_h = safe_box(root)
    left, top, right, bottom = box
    parents = {child: parent for parent in root.iter() for child in list(parent)}
    ident = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
    ctms = {root: _transform(root.get("transform"))}

    def ctm_for(el):
        if el in ctms:
            return ctms[el]
        parent = parents.get(el)
        base = ctm_for(parent) if parent is not None else ident
        ctms[el] = _mul(base, _transform(el.get("transform")))
        return ctms[el]

    outside = []
    for el in root.iter():
        tag = el.tag.split("}")[-1]
        if tag in ("text", "tspan", "style", "defs", "title", "desc"):
            continue
        if _is_paper(el, view_w, view_h):
            continue
        tag_l = tag
        stroke = _inherited(el, parents, "stroke", "none")
        fill = _inherited(el, parents, "fill", "black")
        if stroke in (None, "none") and fill in (None, "none"):
            continue
        ctm = ctm_for(el)
        if tag_l == "circle":
            box_xy = _ellipse_aabb(
                float(el.get("cx", 0)),
                float(el.get("cy", 0)),
                float(el.get("r", 0)),
                float(el.get("r", 0)),
                ctm,
            )
        elif tag_l == "ellipse":
            box_xy = _ellipse_aabb(
                float(el.get("cx", 0)),
                float(el.get("cy", 0)),
                float(el.get("rx", 0)),
                float(el.get("ry", 0)),
                ctm,
            )
        else:
            local = _local_points(el)
            if not local:
                continue
            box_xy = _aabb([_apply(ctm, x, y) for x, y in local])
        sw = 0.0
        if stroke not in (None, "none"):
            raw = _inherited(el, parents, "stroke-width", "1")
            try:
                sw = float(str(raw).replace("px", ""))
            except ValueError:
                sw = 1.0
        pad = (sw / 2.0) * _scale_of(ctm)
        x0, y0, x1, y1 = box_xy
        hit = []
        if x0 - pad < left - slack:
            hit.append(("left", round(x0 - pad, 2)))
        if x1 + pad > right + slack:
            hit.append(("right", round(x1 + pad, 2)))
        if y0 - pad < top - slack:
            hit.append(("top", round(y0 - pad, 2)))
        if y1 + pad > bottom + slack:
            hit.append(("bottom", round(y1 + pad, 2)))
        if hit:
            outside.append((tag_l, hit))
            if len(outside) >= 6:
                return outside, box
    return outside, box


def labels_outside_their_regions(root):
    """Text with data-label must sit inside a shape in the same group.

    The anchor point is the test, in the shape's own coordinates. A circle
    uses its center as the pole of inaccessibility. Other shapes use a
    ray test on the path.
    """
    parents = {child: parent for parent in root.iter() for child in list(parent)}
    ident = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
    ctms = {root: _transform(root.get("transform"))}

    def ctm_for(el):
        if el in ctms:
            return ctms[el]
        parent = parents.get(el)
        base = ctm_for(parent) if parent is not None else ident
        ctms[el] = _mul(base, _transform(el.get("transform")))
        return ctms[el]

    def contains(shape, x, y):
        local = _apply(_invert(ctm_for(shape)), x, y)
        lx, ly = local
        tag = shape.tag.split("}")[-1]
        if tag == "circle":
            cx, cy = float(shape.get("cx", 0)), float(shape.get("cy", 0))
            r = float(shape.get("r", 0))
            return (lx - cx) ** 2 + (ly - cy) ** 2 <= (r + 1) ** 2
        if tag == "ellipse":
            cx, cy = float(shape.get("cx", 0)), float(shape.get("cy", 0))
            rx, ry = float(shape.get("rx", 1)), float(shape.get("ry", 1))
            return ((lx - cx) / rx) ** 2 + ((ly - cy) / ry) ** 2 <= 1.01
        if tag == "path":
            return _inside_polygon(lx, ly, _path_points(shape.get("d", "")))
        if tag == "polygon":
            nums = _nums(shape.get("points", ""))
            return _inside_polygon(lx, ly, list(zip(nums[0::2], nums[1::2])))
        return False

    outside = []
    for el in root.iter():
        if el.tag.split("}")[-1] != "text" or not el.get("data-label"):
            continue
        parent = parents.get(el)
        if parent is None:
            outside.append(el.get("data-label"))
            continue
        x, y = _apply(ctm_for(el), float(el.get("x", 0)), float(el.get("y", 0)))
        shapes = [
            node
            for node in parent.iter()
            if node is not el and node.tag.split("}")[-1] in ("circle", "ellipse", "path", "polygon")
        ]
        if not any(contains(shape, x, y) for shape in shapes):
            outside.append(f"{el.get('data-label')} at ({x:.0f},{y:.0f})")
    return outside


def stroke_weights(root):
    """Distinct stroke widths converted to points on a 300 DPI page."""
    parents = {child: parent for parent in root.iter() for child in list(parent)}
    weights = set()
    for el in root.iter():
        tag = el.tag.split("}")[-1]
        if tag in ("text", "tspan"):
            continue
        stroke = _inherited(el, parents, "stroke", None)
        if stroke in (None, "none"):
            continue
        if tag not in ("path", "rect", "line", "circle", "ellipse", "polyline", "polygon"):
            continue
        raw = _inherited(el, parents, "stroke-width", "1")
        try:
            sw = float(str(raw).replace("px", ""))
        except ValueError:
            continue
        # viewBox units. v1 maps 850 units onto 2550 device pixels.
        vb = root.get("viewBox")
        if vb:
            view_w = float(vb.split()[2])
        else:
            view_w = float(root.get("width", 2550))
        width = float(re.sub(r"[^\d.]", "", root.get("width") or "") or view_w)
        device = sw * (width / view_w)
        weights.add(round(device * 72.0 / 300.0, 2))
    return sorted(weights)
