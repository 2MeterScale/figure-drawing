#!/usr/bin/env python3
"""A designed 3/4 head facing screen-LEFT, as SVG. Worked example for figure-drawing-face.

Usage:
    python3 face34.py [--head 300] [--palette palette.json] [--out face34-example.svg]

Every proportion is a named constant in head units (H): crown y = 0, chin y = 1,
x = 0 on the vertical through the cranium centre, x < 0 toward the face (screen-left).
The near side is HER LEFT (mole, visible brow); the fringe sweeps to HER RIGHT (far side).
Python 3 standard library only.
"""
import argparse
import json
import math
import re
import sys
from pathlib import Path

# ---------------------------------------------------------------- proportions (H)
BROW_Y = 0.43            # top of the brow line
EYE_Y = 0.545            # eye-line centre: just below the head midpoint (0.50-0.55)
NOSE_Y = 0.750           # nose base / tip mark
MOUTH_Y = 0.835          # on the first third from nose to chin, or closer to the nose
CHIN_Y = 1.0

NEAR_EYE_W, NEAR_EYE_H = 0.225, 0.112   # big and open: w/h 2.0 (narrow eyes were rejected)
FAR_EYE_SCALE = 0.62                     # far eye width = 0.62 x near
FAR_EYE_H = 0.098
NEAR_EYE_INNER_X = -0.130                # inner corners close together: features gathered
FAR_EYE_INNER_X = -0.268
IRIS_W, IRIS_H = 0.48, 0.92              # iris: 0.5 of eye width, as tall as the eye opening
IRIS_TUCK = 0.22                         # top of iris under the lid, fraction of its height

FACE_LINE_X = -0.20      # curved centre line of the face at eye level (nose and mouth on it)
NOSE_X = -0.262
MOUTH_X = -0.222
MOUTH_W = 0.12           # 0.53 x near eye width

# contour control points, front of face from forehead to under the ear (closed via the skull)
CONTOUR = [
    (0.00, 0.000), (-0.27, 0.060), (-0.405, 0.220), (-0.452, 0.420),   # cranium, forehead, brow
    (-0.448, 0.540), (-0.458, 0.625),                                    # far eye socket, cheekbone
    (-0.425, 0.765), (-0.345, 0.900), (-0.215, 0.990),                   # one convex cheek -> chin
    (-0.150, 1.000), (-0.050, 0.978),                                    # round chin, underside
    (0.060, 0.940), (0.160, 0.865), (0.225, 0.770), (0.245, 0.715),      # jaw curves up to under the ear
    (0.420, 0.660), (0.475, 0.450), (0.420, 0.180), (0.240, 0.030),      # back of the skull
]
EAR = dict(front_x=0.210, top=0.460, bottom=0.715, w=0.100)
NECK_FRONT = [(-0.040, 0.950), (-0.035, 1.100), (-0.025, 1.250)]   # slender, under the jaw (bijin-ga)
NECK_BACK = [(0.330, 0.690), (0.315, 1.000), (0.330, 1.250)]
NECK_TOP = [(0.300, 0.560), (0.050, 0.760)]   # inside the head: closes the neck under the jaw
NECK_MEASURE_Y = 1.15

# hair masses (3 + ponytail), all off the skull by 0.04-0.08 H
CAP = [(0.02, -0.065), (-0.28, -0.010), (-0.410, 0.120), (-0.380, 0.230), (-0.10, 0.200),
       (0.130, 0.300), (0.200, 0.420), (0.300, 0.440), (0.335, 0.560), (0.360, 0.700),
       (0.450, 0.760), (0.530, 0.560), (0.530, 0.320), (0.420, 0.080), (0.250, -0.040)]
# fringe: the free edge (inked) runs from the parting side to the far temple; locks end in points
FRINGE_EDGE = [(0.150, 0.300), (0.060, 0.330), (-0.035, 0.400), (-0.035, 0.400), (-0.070, 0.350),
               (-0.150, 0.390), (-0.220, 0.455), (-0.220, 0.455), (-0.250, 0.405), (-0.330, 0.445),
               (-0.420, 0.535), (-0.420, 0.535), (-0.468, 0.420), (-0.470, 0.280), (-0.430, 0.150)]
FRINGE_BACK = [(-0.330, 0.020), (-0.120, -0.040), (0.080, -0.030), (0.150, 0.120)]   # hidden in the cap
PONYTAIL = [(0.440, 0.730), (0.520, 0.840), (0.560, 1.050), (0.540, 1.300), (0.470, 1.520),
            (0.420, 1.560), (0.440, 1.300), (0.440, 1.050), (0.400, 0.850)]
TIE = (0.455, 0.780, 0.050)  # centre x, y, radius

# line weights (H); silhouette heaviest, underside +30 %
W_SIL = 0.0115
W_LID = 0.021
W_DETAIL = 0.0085

DEFAULT_PALETTE = {"o": "#1e2238", "k": "#e8c3a5", "K": "#c4927a", "r": "#d98f80", "h": "#3a2a2a",
                   "H": "#5e4440", "v": "#d9482b", "V": "#9e2f22", "f": "#eef0ee", "n": "#d6d9dd"}


# ---------------------------------------------------------------- curve helpers
def catmull(points, closed=False, n=12):
    """Catmull-Rom through points -> dense polyline."""
    pts = list(points)
    m = len(pts)
    spans = m if closed else m - 1
    out = []
    for i in range(spans):
        p0 = pts[(i - 1) % m] if closed else pts[max(i - 1, 0)]
        p1, p2 = pts[i % m], pts[(i + 1) % m]
        p3 = pts[(i + 2) % m] if closed else pts[min(i + 2, m - 1)]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                                    + (-a + 3 * b - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
    if not closed:
        out.append(pts[-1])
    return out


def split_at_tips(points):
    """A doubled point marks a lock tip: split the edge there into separate runs."""
    runs, cur = [], [points[0]]
    for prev, p in zip(points, points[1:]):
        if p == prev:
            runs.append(cur)
            cur = [p]
        else:
            cur.append(p)
    return runs + [cur]


def scale(points, k, ox=0.0, oy=0.0):
    return [(ox + x * k, oy + y * k) for x, y in points]


def eye_outline(inner_x, w, h, y, facing=-1):
    """Almond: inner corner -> upper lid -> outer corner -> lower lid (unit H). Outer corner lifted."""
    outer_x = inner_x + facing * w
    lift = 0.12 * h
    upper = [(inner_x, y + 0.05 * h), (inner_x + facing * 0.30 * w, y - 0.50 * h),
             (inner_x + facing * 0.62 * w, y - 0.56 * h), (outer_x, y - lift)]
    lower = [(outer_x, y - lift), (inner_x + facing * 0.68 * w, y + 0.42 * h),
             (inner_x + facing * 0.30 * w, y + 0.44 * h), (inner_x, y + 0.05 * h)]
    return upper, lower


def ellipse(cx, cy, rx, ry, n=24):
    return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]


# ---------------------------------------------------------------- geometry
def geometry(head_px, ox=0.0, oy=0.0):
    """All shapes in px for a head head_px tall with its crown at (ox, oy). Pure function."""
    if head_px <= 0:
        raise ValueError(f"head_px must be positive, got {head_px}")
    S = lambda pts: scale(pts, head_px, ox, oy)
    P = lambda x, y: (ox + x * head_px, oy + y * head_px)
    contour = S(catmull(CONTOUR, closed=True, n=16))
    chin = max(contour, key=lambda p: p[1])

    def eye(inner_x, w, h):
        upper, lower = eye_outline(inner_x, w, h, EYE_Y, facing=+1 if inner_x > FACE_LINE_X else -1)
        up, lo = catmull(upper, n=8), catmull(lower, n=8)
        cx = inner_x + (w / 2 if inner_x > FACE_LINE_X else -w / 2)
        iris_cx = cx + (-0.08 * w if inner_x > FACE_LINE_X else 0.05 * w)   # both irises look screen-left
        ih = IRIS_H * h
        iris = ellipse(iris_cx, EYE_Y - 0.5 * h + IRIS_TUCK * ih + ih / 2 - 0.06 * h, IRIS_W * w / 2, ih / 2)
        outer = up[-1]
        return dict(upper=S(up), lower=S(lo), outline=S(up + lo[1:]), iris=S(iris),
                    inner=P(inner_x, EYE_Y), outer=P(*outer), w=w * head_px, h=h * head_px,
                    iris_c=P(iris_cx, EYE_Y - 0.5 * h + IRIS_TUCK * ih + ih / 2 - 0.06 * h))

    near = eye(NEAR_EYE_INNER_X, NEAR_EYE_W, NEAR_EYE_H)
    far = eye(FAR_EYE_INNER_X, NEAR_EYE_W * FAR_EYE_SCALE, FAR_EYE_H)
    xs = [x for x, _ in contour]
    neck_front = S(catmull(NECK_FRONT, n=8))
    neck_back = S(catmull(NECK_BACK, n=8))
    nf = min(neck_front, key=lambda p: abs(p[1] - (oy + NECK_MEASURE_Y * head_px)))
    nb = min(neck_back, key=lambda p: abs(p[1] - (oy + NECK_MEASURE_Y * head_px)))
    marks = ["contour", "near_lid", "near_iris", "near_hi", "far_lid", "far_iris", "far_hi",
             "near_lower_tick", "near_brow", "nose", "mouth", "ear", "ear_inner", "mole"]
    return dict(
        head_px=head_px, crown=P(0, 0), chin=chin, contour=contour,
        brow_y=oy + BROW_Y * head_px, eye_y=oy + EYE_Y * head_px,
        nose=P(NOSE_X, NOSE_Y), mouth=P(MOUTH_X, MOUTH_Y), mouth_w=MOUTH_W * head_px,
        near_eye=near, far_eye=far,
        ear=dict(top=oy + EAR["top"] * head_px, bottom=oy + EAR["bottom"] * head_px,
                 front=ox + EAR["front_x"] * head_px, w=EAR["w"] * head_px),
        head_w=max(xs) - min(xs), neck_w=nb[0] - nf[0],
        neck_front=neck_front, neck_back=neck_back,
        cap=S(catmull(CAP, closed=True)), fringe=S(catmull(FRINGE_EDGE + FRINGE_BACK, closed=True)),
        fringe_locks=[S(catmull(run, n=8)) for run in split_at_tips(FRINGE_EDGE)],
        ponytail=S(catmull(PONYTAIL, closed=True)), tie=(*P(TIE[0], TIE[1]), TIE[2] * head_px),
        marks=marks,
    )


def chin_angle_deg(g, arc=0.08):
    """Angle at the chin between the contour 'arc' H before and after it (180 = flat, small = pointed)."""
    c = g["contour"]
    i = c.index(g["chin"])
    reach = arc * g["head_px"]

    def walk(step):
        j, run = i, 0.0
        while run < reach:
            k = (j + step) % len(c)
            run += math.dist(c[j], c[k])
            j = k
        return c[j]
    a, b = walk(-1), walk(+1)
    v1 = (a[0] - g["chin"][0], a[1] - g["chin"][1])
    v2 = (b[0] - g["chin"][0], b[1] - g["chin"][1])
    cos = (v1[0] * v2[0] + v1[1] * v2[1]) / (math.hypot(*v1) * math.hypot(*v2))
    return math.degrees(math.acos(max(-1.0, min(1.0, cos))))


def mark_count(g):
    return len(g["marks"])


# ---------------------------------------------------------------- svg
def d_poly(points, closed=True):
    s = "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in points)
    return s + (" Z" if closed else "")


def tapered(points, width):
    """Filled variable-width stroke; width(t) is full width at t in [0, 1]."""
    points = [p for i, p in enumerate(points) if i == 0 or math.dist(p, points[i - 1]) > 1e-6]
    n = len(points) - 1
    left, right = [], []
    for i, (x, y) in enumerate(points):
        (ax, ay), (bx, by) = points[max(i - 1, 0)], points[min(i + 1, n)]
        length = math.hypot(bx - ax, by - ay) or 1.0
        nx, ny, h = -(by - ay) / length, (bx - ax) / length, width(i / n) / 2
        left.append((x + nx * h, y + ny * h))
        right.append((x - nx * h, y - ny * h))
    return d_poly(left + right[::-1])


def taper_both(w, a=0.2, b=0.2):
    return lambda t: w * max(0.0, min(1.0, t / a if a else 1.0, (1 - t) / b if b else 1.0))


def svg_group(head_px, palette, ox=0.0, oy=0.0, collar=True, ponytail=True):
    """The head as an SVG <g> fragment; crown of the skull at (ox, oy)."""
    g = geometry(head_px, ox, oy)
    C = lambda k: palette[k]
    H = head_px
    P = lambda x, y: (ox + x * H, oy + y * H)
    S = lambda pts: scale(pts, H, ox, oy)
    out = []
    add = out.append
    ink = C("o")
    # 1 ponytail and neck (behind the face)
    if ponytail:
        add(f'<path d="{d_poly(g["ponytail"])}" fill="{C("h")}" stroke="{ink}" stroke-width="{W_SIL * H:.2f}" stroke-linejoin="round"/>')
    neck = g["neck_front"] + g["neck_back"][::-1] + S(NECK_TOP)
    add(f'<path d="{d_poly(neck)}" fill="{C("k")}"/>')
    jaw_shadow = S(catmull([(-0.06, 0.96), (0.10, 0.90), (0.26, 0.74), (0.32, 0.80), (0.16, 0.96), (-0.04, 1.03)], closed=True, n=8))
    nid = f"neck{int(ox)}_{int(oy)}_{int(H)}"
    add(f'<clipPath id="{nid}"><path d="{d_poly(neck)}"/></clipPath>')
    add(f'<path d="{d_poly(jaw_shadow)}" fill="{C("K")}" clip-path="url(#{nid})"/>')
    for side in (g["neck_front"], g["neck_back"]):
        add(f'<path d="{tapered(side, lambda t: W_SIL * H * min(1.0, (1 - t) / 0.3))}" fill="{ink}"/>')
    if collar:
        band = S(catmull([(-0.20, 1.12), (0.10, 1.07), (0.48, 1.04), (0.56, 1.20), (0.20, 1.30), (-0.22, 1.30)], closed=True, n=8))
        add(f'<path d="{d_poly(band)}" fill="{C("v")}" stroke="{ink}" stroke-width="{W_SIL * H:.2f}" stroke-linejoin="round"/>')
        fold = S(catmull([(-0.10, 1.20), (0.15, 1.17), (0.40, 1.15)], n=8))
        add(f'<path d="{tapered(fold, taper_both(W_DETAIL * H, 0.3, 0.3))}" fill="{C("V")}"/>')
    # 2 skin
    add(f'<path d="{d_poly(g["contour"])}" fill="{C("k")}"/>')
    # 3 ear
    e = g["ear"]
    ear = S(catmull([(EAR["front_x"], EAR["top"] + 0.03), (EAR["front_x"] + 0.05, EAR["top"]),
                     (EAR["front_x"] + EAR["w"], EAR["top"] + 0.06), (EAR["front_x"] + EAR["w"] * 0.8, EAR["bottom"] - 0.08),
                     (EAR["front_x"] + 0.035, EAR["bottom"]), (EAR["front_x"] - 0.005, EAR["bottom"] - 0.07)], closed=True, n=8))
    add(f'<path d="{d_poly(ear)}" fill="{C("k")}" stroke="{ink}" stroke-width="{W_DETAIL * H:.2f}" stroke-linejoin="round"/>')
    inner = S(catmull([(EAR["front_x"] + 0.035, EAR["top"] + 0.05), (EAR["front_x"] + 0.07, EAR["top"] + 0.07),
                       (EAR["front_x"] + 0.06, EAR["top"] + 0.16)], n=8))
    add(f'<path d="{tapered(inner, taper_both(W_DETAIL * 0.9 * H, 0.3, 0.3))}" fill="{C("K")}"/>')
    # 4 hair cap
    add(f'<path d="{d_poly(g["cap"])}" fill="{C("h")}" stroke="{ink}" stroke-width="{W_SIL * H:.2f}" stroke-linejoin="round"/>')
    sheen = S(catmull([(0.10, 0.05), (0.32, 0.13), (0.42, 0.30), (0.36, 0.24), (0.20, 0.13)], closed=True, n=8))
    add(f'<path d="{d_poly(sheen)}" fill="{C("H")}"/>')
    for pts in ([(0.20, 0.10), (0.37, 0.36), (0.43, 0.70)], [(0.33, 0.07), (0.48, 0.32), (0.48, 0.66)]):
        add(f'<path d="{tapered(S(catmull(pts, n=8)), taper_both(W_DETAIL * H, 0.3, 0.4))}" fill="{ink}"/>')
    # 5 skin shading: fringe shadow on the forehead, blush
    fr_sh = S(catmull([(0.13, 0.33), (-0.08, 0.40), (-0.24, 0.44), (-0.42, 0.52), (-0.44, 0.45), (-0.30, 0.38), (0.10, 0.30)], closed=True, n=8))
    add(f'<path d="{d_poly(fr_sh)}" fill="{C("K")}"/>')
    for cx, cy, rx, ry in ((0.00, 0.665, 0.080, 0.030), (-0.375, 0.665, 0.045, 0.028)):
        add(f'<path d="{d_poly(S(ellipse(cx, cy, rx, ry)))}" fill="{C("r")}"/>')
    # 6 eyes
    for eye, big in ((g["near_eye"], True), (g["far_eye"], False)):
        add(f'<path d="{d_poly(eye["outline"])}" fill="{C("f")}"/>')
        cid = f"eye{'n' if big else 'f'}{int(ox)}_{int(oy)}_{int(H)}"
        add(f'<clipPath id="{cid}"><path d="{d_poly(eye["outline"])}"/></clipPath>')
        ix, iy = eye["iris_c"]
        add(f'<g clip-path="url(#{cid})"><path d="{d_poly(eye["iris"])}" fill="{C("h")}"/>')
        add(f'<path d="{d_poly(scale(ellipse(0, 0, 0.17, 0.11), eye["w"], ix + 0.02 * eye["w"], iy + 0.36 * eye["h"]))}" fill="{C("H")}"/>')
        add(f'<path d="{tapered(eye["upper"], lambda t: 0.22 * eye["h"])}" fill="{C("K")}" transform="translate(0,{0.10 * eye["h"]:.2f})"/></g>')
        hr = 0.11 * eye["w"]
        add(f'<circle cx="{ix + 0.10 * eye["w"]:.2f}" cy="{iy - 0.20 * eye["h"]:.2f}" r="{hr:.2f}" fill="{C("f")}"/>')
        w = W_LID * H * (1.0 if big else 0.8)
        add(f'<path d="{tapered(eye["upper"], lambda t: w * (0.35 + 0.65 * min(1.0, t / 0.6)) * min(1.0, (1 - t) / 0.06 + 0.45))}" fill="{ink}"/>')
        if big:
            lo = eye["lower"]
            tick = lo[: max(3, len(lo) // 3)]
            add(f'<path d="{tapered(tick, lambda t: W_DETAIL * H * 0.9 * (1 - t))}" fill="{ink}"/>')
            o = eye["upper"][-1]
            flick = [o, (o[0] + 0.022 * H, o[1] - 0.012 * H), (o[0] + 0.038 * H, o[1] - 0.030 * H)]
            add(f'<path d="{tapered(flick, lambda t: w * 0.75 * (1 - t))}" fill="{ink}"/>')
    # 7 brow (near only; the far brow is under the fringe), nose, mouth, mole
    brow = S(catmull([(-0.120, 0.452), (-0.045, 0.418), (0.045, 0.414), (0.110, 0.440)], n=8))
    add(f'<path d="{tapered(brow, lambda t: 0.014 * H * (1 - 0.8 * t) * min(1.0, t / 0.08 + 0.5))}" fill="{C("h")}"/>')
    nx, ny = NOSE_X, NOSE_Y
    nose = S(catmull([(nx + 0.022, ny - 0.050), (nx - 0.008, ny - 0.006), (nx + 0.030, ny + 0.004)], n=8))
    add(f'<path d="{tapered(nose, taper_both(W_DETAIL * H, 0.35, 0.3))}" fill="{C("K")}"/>')
    add(f'<path d="{d_poly(S(ellipse(nx + 0.012, ny - 0.012, 0.028, 0.016)))}" fill="{C("r")}" opacity="0.9"/>')
    mx, my = MOUTH_X, MOUTH_Y
    mouth = S(catmull([(mx - 0.040, my + 0.002), (mx + 0.005, my + 0.006), (mx + 0.065, my - 0.004)], n=8))
    add(f'<path d="{tapered(mouth, taper_both(0.011 * H, 0.25, 0.4))}" fill="{C("V")}"/>')
    mole = P(0.060, 0.650)
    add(f'<circle cx="{mole[0]:.2f}" cy="{mole[1]:.2f}" r="{0.0085 * H:.2f}" fill="{ink}"/>')
    # 8 contour ink: one line, heavier toward the chin and under the jaw
    c = g["contour"]
    i0 = min(range(len(c)), key=lambda i: math.dist(c[i], P(-0.452, 0.420)))
    i1 = min(range(len(c)), key=lambda i: math.dist(c[i], P(0.245, 0.715)))
    run = c[i0:i1 + 1]
    add(f'<path d="{tapered(run, lambda t: W_SIL * H * (0.8 + 0.6 * math.sin(math.pi * min(1.0, t * 1.15))) * min(1.0, (1 - t) / 0.1 + 0.3))}" fill="{ink}"/>')
    # 9 fringe on top
    add(f'<path d="{d_poly(g["fringe"])}" fill="{C("h")}"/>')
    for k, lock in enumerate(g["fringe_locks"]):
        w = W_SIL * H * (0.7 + 0.25 * k)
        add(f'<path d="{tapered(lock, taper_both(w, 0.0 if k == 0 else 0.25, 0.3))}" fill="{ink}"/>')
    fsheen = S(catmull([(-0.02, 0.06), (-0.22, 0.10), (-0.36, 0.22), (-0.28, 0.20), (-0.10, 0.12)], closed=True, n=8))
    add(f'<path d="{d_poly(fsheen)}" fill="{C("H")}"/>')
    split = S(catmull([(0.05, 0.08), (-0.10, 0.25), (-0.205, 0.385)], n=8))
    add(f'<path d="{tapered(split, taper_both(W_DETAIL * H, 0.4, 0.15))}" fill="{ink}"/>')
    tie = g["tie"]
    add(f'<circle cx="{tie[0]:.2f}" cy="{tie[1]:.2f}" r="{tie[2]:.2f}" fill="{ink}"/>')
    return "<g>" + "".join(out) + "</g>"


def svg_document(head_px, palette, sizes=(), bg="n"):
    """A sheet: the head at head_px, plus small copies at each size in `sizes` (survival check)."""
    W = head_px * 1.6 + sum(s * 1.3 for s in sizes) + 40
    Hh = head_px * 1.75
    body = [f'<rect width="{W:.0f}" height="{Hh:.0f}" fill="{palette[bg]}"/>',
            svg_group(head_px, palette, ox=head_px * 0.72, oy=head_px * 0.12)]
    x = head_px * 1.55
    for s in sizes:
        body.append(svg_group(s, palette, ox=x + s * 0.55, oy=Hh - s * 1.7))
        x += s * 1.3
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{Hh:.0f}" '
            f'viewBox="0 0 {W:.0f} {Hh:.0f}">' + "".join(body) + "</svg>")


def colours_used(svg):
    return set(re.findall(r'(?:fill|stroke)="(#[0-9a-fA-F]{6})"', svg))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--head", type=float, default=300.0, help="head height in px (crown to chin)")
    ap.add_argument("--palette", type=Path, default=None, help="JSON {key: '#rrggbb'} with keys o k K r h H V f n")
    ap.add_argument("--out", type=Path, default=Path("face34-example.svg"))
    a = ap.parse_args(argv)
    try:
        palette = json.loads(a.palette.read_text()) if a.palette else DEFAULT_PALETTE
        missing = set(DEFAULT_PALETTE) - set(palette)
        if missing:
            raise ValueError(f"palette lacks keys {sorted(missing)}")
        a.out.write_text(svg_document(a.head, palette, sizes=(64, 24)))
    except (OSError, ValueError, json.JSONDecodeError) as err:
        print(f"face34: {err}", file=sys.stderr)
        return 2
    g = geometry(a.head)
    print(f"wrote {a.out}; chin angle {chin_angle_deg(g):.0f} deg; marks {mark_count(g)}; "
          f"lower/middle face {(g['chin'][1] - g['nose'][1]) / (g['nose'][1] - g['brow_y']):.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
