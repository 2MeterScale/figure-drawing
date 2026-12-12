#!/usr/bin/env python3
"""Turnaround underdrawing from ONE 3D mannequin, projected orthographically per view.

Usage:
    python3 mannequin.py MODEL.json --views 0,45,90,135,180 --out sheet.svg [--scale 60]

Model units are head heights. x + = the figure's LEFT (viewer's right in the front view),
y up from the sole, z + = the figure's front. A view angle is how far the figure has
turned to her own right: 0 front, 90 her left profile (she faces screen-left), 180 back,
-90 her right profile. Python 3 standard library only.
"""
import argparse
import json
import math
import sys
from pathlib import Path

DEFAULT_SCALE = 60          # px per head
DEFAULT_VIEWS = "0,45,90,135,180"
COLUMN_HEADS = 3.2          # width of one view column, in heads
MARGIN_HEADS = 1.8          # left margin (landmark names), in heads
RIGHT_HEADS = 0.6           # right margin (head ruler), in heads
TOP_HEADS = 1.0
BOTTOM_HEADS = 0.9
FAR_SIDE_SIN = 0.2          # a side is "far" once it has turned > ~11.5 deg away
PLUMB_TOLERANCE = 0.15      # neck pit to supporting ankle, heads, front view
MIN_TILT_DEG = 2.0          # shoulder and hip lines must each tilt at least this much
MIN_SUPPORT_SLANT = 0.10    # supporting leg hip-to-ankle x offset, heads
BONE_TOLERANCE = 0.03       # left/right bone lengths may differ by 3 %
MIN_BENT_ELBOW = 35.0       # one elbow visibly bent (hand in a pocket, holding something), degrees
MIN_ELBOW_DIFF = 25.0       # the two elbow bends differ by at least this, degrees
MERIDIAN_STEPS = 12

COLOURS = {"right": "#c8463c", "left": "#2f6fc8", "centre": "#5a5a5a"}
INK, GUIDE, MASS = "#222", "#b9c2cc", "#7c7c7c"


# ---------------------------------------------------------------- geometry

def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def _scale(a, k):
    return tuple(x * k for x in a)


def _unit(a):
    length = math.sqrt(_dot(a, a))
    return _scale(a, 1.0 / length) if length > 1e-12 else None


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def screen_axis(angle):
    """World direction that maps to screen +x in this view."""
    t = math.radians(angle)
    return (math.cos(t), 0.0, -math.sin(t))


def project(point, angle):
    """(x, y, z) -> (screen x, screen y, depth toward the viewer), orthographic."""
    x, y, z = point
    t = math.radians(angle)
    return (x * math.cos(t) - z * math.sin(t), y, x * math.sin(t) + z * math.cos(t))


def _tilt_matrix(tilt_deg):
    """Rotation about the front axis; + lifts the figure's left side."""
    t = math.radians(tilt_deg)
    c, s = math.cos(t), math.sin(t)
    return ((c, -s, 0.0), (s, c, 0.0), (0.0, 0.0, 1.0))


def _mat_vec(m, v):
    return tuple(_dot(row, v) for row in m)


def project_ellipsoid(center, radii, tilt, angle):
    """Projected outline of an ellipsoid -> (cx, cy, rx, ry, rot_deg); rot is y-up degrees."""
    rot = _tilt_matrix(tilt)
    axes = [_mat_vec(rot, _scale(e, r)) for e, r in zip(((1, 0, 0), (0, 1, 0), (0, 0, 1)), radii)]
    sx_axis = screen_axis(angle)
    cols = [(_dot(a, sx_axis), a[1]) for a in axes]        # 2 x 3 matrix, column by column
    a = sum(c[0] * c[0] for c in cols)
    b = sum(c[0] * c[1] for c in cols)
    c = sum(c[1] * c[1] for c in cols)
    mid, spread = (a + c) / 2, math.hypot((a - c) / 2, b)
    major, minor = math.sqrt(mid + spread), math.sqrt(max(mid - spread, 0.0))
    phi = 0.5 * math.degrees(math.atan2(2 * b, a - c))
    cx, cy, _ = project(center, angle)
    return (cx, cy, major, minor, phi)


def limb_half_width(radius, angle, direction=(0.0, -1.0, 0.0)):
    """Silhouette half-width of a limb whose cross-section is [half-width, half-depth]."""
    w, d = radius
    u = _unit(direction)
    sx_axis = screen_axis(angle)
    dir2 = (_dot(u, sx_axis), u[1])
    if math.hypot(*dir2) < 1e-6:                      # pointing at the viewer
        return max(w, d)
    n2 = _unit((-dir2[1], dir2[0]))
    n3 = tuple(n2[0] * s + n2[1] * up for s, up in zip(sx_axis, (0.0, 1.0, 0.0)))
    e1 = _unit(_sub((1.0, 0.0, 0.0), _scale(u, u[0]))) or _unit(_sub((0.0, 1.0, 0.0), _scale(u, u[1])))
    e2 = _cross(u, e1)
    return math.hypot(w * _dot(e1, n3), d * _dot(e2, n3))


# ---------------------------------------------------------------- validation

def _numbers(value, count):
    return (isinstance(value, (list, tuple)) and len(value) == count
            and all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
                    for v in value))


def _validate_joints(raw):
    if not isinstance(raw, dict) or not raw:
        raise ValueError("'joints' must be a non-empty object of name: [x, y, z]")
    for name, value in raw.items():
        if not _numbers(value, 3):
            raise ValueError(f"joint '{name}' must be three numbers [x, y, z], got {value!r}")
    return {name: tuple(float(v) for v in value) for name, value in raw.items()}


def _validate_radius(value, where):
    if not _numbers(value, 2) or min(value) <= 0:
        raise ValueError(f"{where}: radius must be two positive numbers [half-width, half-depth], got {value!r}")
    return tuple(float(v) for v in value)


def _validate_limbs(raw, joints):
    if not isinstance(raw, list):
        raise ValueError("'limbs' must be a list")
    limbs = []
    for i, limb in enumerate(raw):
        if not isinstance(limb, dict):
            raise ValueError(f"limb {i} must be an object with 'from' and 'to'")
        a, b = limb.get("from"), limb.get("to")
        for end in (a, b):
            if end not in joints:
                raise ValueError(f"limb {i} ('{a}' -> '{b}'): unknown joint '{end}'")
        has_r = "r_from" in limb or "r_to" in limb
        r_from = _validate_radius(limb.get("r_from"), f"limb {i} ('{a}')") if has_r else None
        r_to = _validate_radius(limb.get("r_to"), f"limb {i} ('{b}')") if has_r else None
        limbs.append({"from": a, "to": b, "r_from": r_from, "r_to": r_to})
    return tuple(limbs)


def _validate_masses(raw):
    masses = []
    for i, mass in enumerate(raw or []):
        name = mass.get("name", f"mass {i}") if isinstance(mass, dict) else f"mass {i}"
        if not (isinstance(mass, dict) and _numbers(mass.get("center"), 3)
                and _numbers(mass.get("radii"), 3) and min(mass["radii"]) > 0):
            raise ValueError(f"mass '{name}' needs center [x, y, z] and three positive radii")
        tilt = mass.get("tilt", 0)
        if not _numbers([tilt], 1):
            raise ValueError(f"mass '{name}': tilt must be a number of degrees")
        masses.append({"name": str(name), "center": tuple(map(float, mass["center"])),
                       "radii": tuple(map(float, mass["radii"])), "tilt": float(tilt)})
    return tuple(masses)


def _validate_landmarks(raw):
    marks = []
    for item in raw or []:
        if not (isinstance(item, (list, tuple)) and len(item) == 2 and isinstance(item[0], str)
                and _numbers([item[1]], 1)):
            raise ValueError(f"landmark must be [name, height], got {item!r}")
        marks.append((item[0], float(item[1])))
    return tuple(marks)


def validate_model(data):
    """Return a new, checked copy of a model dict; raise ValueError naming the faulty key."""
    if not isinstance(data, dict):
        raise ValueError("model must be a JSON object")
    joints = _validate_joints(data.get("joints"))
    heads = data.get("heads")
    if not _numbers([heads], 1) or heads <= 0:
        raise ValueError(f"'heads' must be a positive number, got {heads!r}")
    support = data.get("support")
    if support not in (None, "r", "l"):
        raise ValueError(f"'support' must be \"r\" or \"l\", got {support!r}")
    plumb = data.get("plumb")
    if plumb is not None and plumb not in joints:
        raise ValueError(f"'plumb' names unknown joint '{plumb}'")
    return {
        "name": str(data.get("name", "figure")),
        "heads": float(heads),
        "support": support,
        "plumb": plumb,
        "joints": joints,
        "limbs": _validate_limbs(data.get("limbs", []), joints),
        "masses": _validate_masses(data.get("masses")),
        "landmarks": _validate_landmarks(data.get("landmarks")),
    }


def load_model(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: not valid JSON ({exc})") from exc
    return validate_model(data)


# ---------------------------------------------------------------- pose report

def _front_angle(a, b):
    """Angle of the line from joint a to joint b in the front view, degrees (y up)."""
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def _need(joints, names, check):
    missing = [n for n in names if n not in joints]
    return f"SKIP {check}: needs joints {', '.join(missing)}" if missing else None


def _check_plumb(model):
    j, s, plumb = model["joints"], model["support"], model["plumb"]
    if not (s and plumb):
        return "SKIP plumb: set 'support' and 'plumb' in the model"
    ankle = f"{s}_ankle"
    missing = _need(j, [ankle], "plumb")
    if missing:
        return missing
    gap = abs(j[plumb][0] - j[ankle][0])
    verdict = "OK" if gap <= PLUMB_TOLERANCE else "WARN"
    advice = "" if verdict == "OK" else f"; put the {plumb} over the supporting ankle (<= {PLUMB_TOLERANCE} H)"
    return f"{verdict} plumb: {plumb} x={j[plumb][0]:.2f} vs {ankle} x={j[ankle][0]:.2f} ({gap:.2f} H apart){advice}"


def _check_tilt(model):
    j = model["joints"]
    missing = _need(j, ["r_shoulder", "l_shoulder", "r_hip", "l_hip"], "tilt")
    if missing:
        return missing
    sh = _front_angle(j["r_shoulder"], j["l_shoulder"])
    hip = _front_angle(j["r_hip"], j["l_hip"])
    ok = sh * hip < 0 and min(abs(sh), abs(hip)) >= MIN_TILT_DEG
    verdict = "OK" if ok else "WARN"
    advice = "" if ok else "; tilt shoulders and hips opposite ways, 3-8 deg each"
    return f"{verdict} tilt: shoulders {sh:+.1f} deg, hips {hip:+.1f} deg (+ = her left side up){advice}"


def _check_support(model):
    s = model["support"]
    if not s:
        return "SKIP support leg: set 'support' to \"r\" or \"l\""
    j = model["joints"]
    hip, ankle = f"{s}_hip", f"{s}_ankle"
    missing = _need(j, [hip, ankle], "support leg")
    if missing:
        return missing
    slant = abs(j[hip][0] - j[ankle][0])
    if slant >= MIN_SUPPORT_SLANT:
        return f"OK support leg: {hip} to {ankle} slants {slant:.2f} H"
    return f"WARN support leg: {hip} to {ankle} is vertical ({slant:.2f} H); slant it in under the body"


def _elbow_bend(j, side):
    """0 = straight arm; the angle between the upper-arm and forearm directions, degrees."""
    up = _sub(j[f"{side}_elbow"], j[f"{side}_shoulder"])
    fore = _sub(j[f"{side}_wrist"], j[f"{side}_elbow"])
    cos = _dot(up, fore) / (math.sqrt(_dot(up, up)) * math.sqrt(_dot(fore, fore)))
    return math.degrees(math.acos(max(-1.0, min(1.0, cos))))


def _check_arms(model):
    j = model["joints"]
    missing = _need(j, [f"{s}_{n}" for s in "rl" for n in ("shoulder", "elbow", "wrist")], "arms")
    if missing:
        return missing
    r, l = _elbow_bend(j, "r"), _elbow_bend(j, "l")
    ok = max(r, l) >= MIN_BENT_ELBOW and abs(r - l) >= MIN_ELBOW_DIFF
    advice = "" if ok else (f"; bend one elbow >= {MIN_BENT_ELBOW:.0f} deg (hand in a pocket, holding the scarf),"
                            f" bends differing >= {MIN_ELBOW_DIFF:.0f} deg")
    return f"{'OK' if ok else 'WARN'} arms: elbow bends right {r:.0f} deg, left {l:.0f} deg{advice}"


def _check_bones(model):
    j = model["joints"]
    lengths = {(l["from"], l["to"]): math.dist(j[l["from"]], j[l["to"]]) for l in model["limbs"]}
    lines, pairs = [], 0
    for (a, b), length in lengths.items():
        mirror = ("l_" + a[2:], "l_" + b[2:])
        if not (a.startswith("r_") and b.startswith("r_")) or mirror not in lengths:
            continue
        pairs += 1
        other = lengths[mirror]
        diff = abs(length - other) / max(length, other)
        if diff > BONE_TOLERANCE:
            lines.append(f"WARN bone {a}-{b} {length:.2f} vs {mirror[0]}-{mirror[1]} {other:.2f} ({diff:.0%})")
    return lines or [f"OK bones: {pairs} left/right pairs within {BONE_TOLERANCE:.0%}"]


def pose_report(model):
    """Checks against the stiff-figure failures. Lines start with OK, WARN or SKIP."""
    return [_check_plumb(model), _check_tilt(model), _check_support(model), _check_arms(model),
            *_check_bones(model)]


# ---------------------------------------------------------------- SVG

def _side(*names):
    sides = {"right" if n.startswith("r_") else "left" if n.startswith("l_") else "centre" for n in names}
    return sides.pop() if len(sides) == 1 else "centre"


def _is_far(side, angle):
    s = math.sin(math.radians(angle))
    return (side == "left" and s < -FAR_SIDE_SIN) or (side == "right" and s > FAR_SIDE_SIN)


def _style(side, angle):
    dash = ' stroke-dasharray="5 4" stroke-opacity="0.55"' if _is_far(side, angle) else ""
    return f'stroke="{COLOURS[side]}"{dash}'


def view_name(angle):
    a = (angle + 180) % 360 - 180
    names = {0: "front", 90: "left profile", -90: "right profile", -180: "back"}
    if a in names:
        return names[a]
    shown = "left" if a > 0 else "right"
    return f"3/4 {'front' if abs(a) < 90 else 'back'} ({shown} side)"


class _Frame:
    """Maps model coordinates of one view to sheet pixels."""

    def __init__(self, angle, cx, ground, scale):
        self.angle, self.cx, self.ground, self.scale = angle, cx, ground, scale

    def xy(self, point):
        sx, sy, _ = project(point, self.angle)
        return (self.cx + sx * self.scale, self.ground - sy * self.scale)

    def depth(self, point):
        return project(point, self.angle)[2]


def _limb_svg(limb, joints, f):
    a, b = joints[limb["from"]], joints[limb["to"]]
    side = _side(limb["from"], limb["to"])
    (x1, y1), (x2, y2) = f.xy(a), f.xy(b)
    parts = [f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke-width="1.6"/>']
    if limb["r_from"]:
        direction = _sub(b, a)
        wa = limb_half_width(limb["r_from"], f.angle, direction) * f.scale
        wb = limb_half_width(limb["r_to"], f.angle, direction) * f.scale
        n = _unit((-(y2 - y1), x2 - x1)) or (1.0, 0.0)
        edges = " ".join(
            f"M{x1 + k * n[0] * wa:.2f} {y1 + k * n[1] * wa:.2f} L{x2 + k * n[0] * wb:.2f} {y2 + k * n[1] * wb:.2f}"
            for k in (1, -1))
        parts.append(f'<path d="{edges}" stroke-width="1"/>')
        parts += [f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{w:.2f}" stroke-width="0.8"/>'
                  for x, y, w in ((x1, y1, wa), (x2, y2, wb))]
    tag = f'data-limb="{limb["from"]}-{limb["to"]}" data-side="{side}"'
    return f'<g {tag} fill="none" {_style(side, f.angle)}>{"".join(parts)}</g>'


def _meridian_svg(mass, f):
    """Centre line wrapped over the mass: front half when the front is seen, else back."""
    rot, (_, ry, rz) = _tilt_matrix(mass["tilt"]), mass["radii"]
    face = 1 if math.cos(math.radians(f.angle)) >= 0 else -1
    pts = []
    for i in range(MERIDIAN_STEPS + 1):
        phi = math.pi * (i / MERIDIAN_STEPS - 0.5)
        local = _mat_vec(rot, (0.0, ry * math.sin(phi), face * rz * math.cos(phi)))
        pts.append(f.xy(tuple(c + d for c, d in zip(mass["center"], local))))
    path = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
    return f'<polyline points="{path}" fill="none" stroke="{MASS}" stroke-width="0.8" stroke-dasharray="2 3"/>'


def _mass_svg(mass, f):
    cx, cy, rx, ry, phi = project_ellipsoid(mass["center"], mass["radii"], mass["tilt"], f.angle)
    px, py = f.cx + cx * f.scale, f.ground - cy * f.scale
    ellipse = (f'<ellipse data-mass="{mass["name"]}" cx="{px:.2f}" cy="{py:.2f}" rx="{rx * f.scale:.2f}" '
               f'ry="{ry * f.scale:.2f}" transform="rotate({-phi:.2f} {px:.2f} {py:.2f})" fill="none" '
               f'stroke="{MASS}" stroke-width="1.4"/>')
    return ellipse + _meridian_svg(mass, f)


def _view_svg(model, angle, cx, ground, scale):
    f = _Frame(angle, cx, ground, scale)
    joints = model["joints"]
    items = [(f.depth(m["center"]), _mass_svg(m, f)) for m in model["masses"]]
    items += [((f.depth(joints[l["from"]]) + f.depth(joints[l["to"]])) / 2, _limb_svg(l, joints, f))
              for l in model["limbs"]]
    body = [svg for _, svg in sorted(items, key=lambda item: item[0])]
    if model["plumb"]:
        px, py = f.xy(joints[model["plumb"]])
        body.append(f'<line data-plumb="{model["plumb"]}" x1="{px:.2f}" y1="{py:.2f}" x2="{px:.2f}" '
                    f'y2="{ground:.2f}" stroke="{INK}" stroke-width="0.8" stroke-dasharray="1 3"/>')
    for name, point in joints.items():
        x, y = f.xy(point)
        body.append(f'<circle data-joint="{name}" cx="{x:.2f}" cy="{y:.2f}" r="2.4" '
                    f'fill="{COLOURS[_side(name)]}" stroke="none"/>')
    label = (f'<text x="{cx:.2f}" y="{ground + 0.45 * scale:.2f}" text-anchor="middle" font-size="13" '
             f'fill="{INK}">{angle}° {view_name(angle)}</text>')
    return f'<g data-view="{angle}">{"".join(body)}{label}</g>'


def _guides_svg(model, left, right, ground, scale):
    out = []
    for name, height in model["landmarks"]:
        y = ground - height * scale
        out.append(f'<line data-landmark="{_xml(name)}" x1="{left:.2f}" y1="{y:.2f}" x2="{right:.2f}" y2="{y:.2f}" '
                   f'stroke="{GUIDE}" stroke-width="0.8"/>'
                   f'<text x="{left - 6:.2f}" y="{y + 3:.2f}" font-size="10" text-anchor="end" fill="#7d8792">{_xml(name)} {height:g}</text>')
    for h in range(int(model["heads"]) + 1):
        y = ground - h * scale
        out.append(f'<line x1="{right:.2f}" y1="{y:.2f}" x2="{right + 8:.2f}" y2="{y:.2f}" stroke="{INK}"/>'
                   f'<text x="{right + 11:.2f}" y="{y + 4:.2f}" font-size="10" fill="{INK}">{h}</text>')
    out.append(f'<line data-ground="1" x1="{left:.2f}" y1="{ground:.2f}" x2="{right:.2f}" y2="{ground:.2f}" '
               f'stroke="{INK}" stroke-width="1.6"/>')
    return "".join(out)


def _xml(text):
    return str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def render_sheet(model, angles, scale=DEFAULT_SCALE):
    """One SVG: every view on one ground line, landmark lines across the whole sheet."""
    if not angles:
        raise ValueError("give at least one view angle")
    if scale <= 0:
        raise ValueError(f"scale must be positive, got {scale}")
    col = COLUMN_HEADS * scale
    left = MARGIN_HEADS * scale
    width = left + col * len(angles) + RIGHT_HEADS * scale
    ground = TOP_HEADS * scale + model["heads"] * scale
    height = ground + BOTTOM_HEADS * scale
    guides = _guides_svg(model, left, left + col * len(angles), ground, scale)
    views = "".join(_view_svg(model, a, left + col * (i + 0.5), ground, scale) for i, a in enumerate(angles))
    title = (f'<text x="{left:.2f}" y="{0.45 * scale:.2f}" font-size="16" fill="{INK}">{_xml(model["name"])}: '
             f'{model["heads"]:g} heads. Red = her right, blue = her left, dashed = far side, '
             f'dotted vertical = plumb from {_xml(model["plumb"] or "-")}</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.0f}" height="{height:.0f}" '
            f'viewBox="0 0 {width:.2f} {height:.2f}" data-ground-y="{ground:.2f}" font-family="sans-serif">'
            f'<rect width="100%" height="100%" fill="#fafaf7"/>{title}{guides}{views}</svg>')


# ---------------------------------------------------------------- CLI

def _parse_views(text):
    try:
        return [int(v) if float(v).is_integer() else float(v) for v in text.split(",") if v.strip()]
    except ValueError as exc:
        raise ValueError(f"--views must be comma-separated degrees, got {text!r}") from exc


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("model", help="mannequin JSON (see example-figure.json beside this script)")
    parser.add_argument("--views", default=DEFAULT_VIEWS, help="view angles in degrees, e.g. 0,45,90,135,180")
    parser.add_argument("--out", required=True, help="output SVG path")
    parser.add_argument("--scale", type=float, default=DEFAULT_SCALE, help="pixels per head")
    args = parser.parse_args(argv)
    try:
        model = load_model(args.model)
        svg = render_sheet(model, _parse_views(args.views), args.scale)
        Path(args.out).write_text(svg, encoding="utf-8")
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    for line in pose_report(model):
        print(line)
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
