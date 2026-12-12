---
name: figure-drawing-line
description: "Use when inking or outlining a drawn figure, face or costume in SVG, or when every line has one stroke width, contours touch at tangents, curves are lumpy, kinked or symmetric pillow bulges, strokes end bluntly, or the silhouette does not read at thumbnail size. 人物の線画、ペン入れの時。線の太さが一定、輪郭が接線で触れる、カーブがごつごつ、線の端が鈍い、小さくするとシルエットが読めない時。"
license: MIT
compatibility: "Needs Python 3 (standard library only) to run the checking scripts; an SVG renderer (rsvg-convert, resvg, a headless browser) for the review loop. Works in any agent that reads Agent Skills."
metadata:
  family: figure-drawing
  version: "1.0"
---

# Figure drawing: line

## Overview

**Weight tells form: heavy outside, heavy underneath, thin and tapering where a line ends freely.** The baseline (a first attempt made without this skill) used one stroke width everywhere. Its tangents and blunt ends flattened the figure.

## Weights

Values are for a figure 600 px tall. Scale them with the figure. Ratios follow Hertzmann; the px numbers are starting values.

| Line | Width |
|---|---|
| Silhouette (outer contour) | 2.4 |
| Interior contour (arm over torso, coat edge) | 1.5 |
| Detail (folds, brows, mouth) | 0.9-1.1, tapered |
| Underside of a form (under the chin, the arm, the hem) | +30% over its class |
| Smaller or farther forms (fingers, far limbs) | −20-30% |

- **Free ends taper** to a point over the last 15-25% of the line.
- **An end cut by an overlapping form does not taper.**
- **Never taper every stroke the same way.**

## Variable width = filled shape

SVG `stroke-width` is constant along a path. A tapered line is a filled outline: two offsets of the centre curve.

```python
import math
def bez(p, t):
    (a, b, c, d), u = p, 1 - t
    return tuple(u**3*a[i] + 3*u*u*t*b[i] + 3*u*t*t*c[i] + t**3*d[i] for i in (0, 1))
def stroke(p, width, n=24):
    """Cubic bezier p = (p0, p1, p2, p3) as a filled outline; width(t) = full width at t."""
    pts = [bez(p, i / n) for i in range(n + 1)]
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        (ax, ay), (bx, by) = pts[max(i - 1, 0)], pts[min(i + 1, n)]
        length = math.hypot(bx - ax, by - ay) or 1.0
        nx, ny, h = -(by - ay) / length, (bx - ax) / length, width(i / n) / 2
        left.append((x + nx * h, y + ny * h)); right.append((x - nx * h, y - ny * h))
    return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in left + right[::-1]) + " Z"
def free_end(w, taper=0.2):   # full width at t=0 (cut by an overlap), point at t=1
    return lambda t: w * min(1.0, (1 - t) / taper)
# <path d="{stroke(curve, free_end(2.4))}" fill="INK"/>
```

## Bezier hygiene

- Put anchors at horizontal and vertical extremes and at inflections. Use the fewest anchors that hold the shape.
- At a smooth anchor, the in and out handles are collinear. Equal lengths give C1. A corner goes only where the form truly breaks: the chin, an elbow point, a cloth tip.
- Handles are about ⅓ of their segment and never cross.
- No pillow shapes. The two sides of a limb, sleeve or lock are never mirror curves: one is straighter, and the peaks are offset (figure-drawing-gesture).

## Tangents and overlaps

- Two contours either cross clearly (a T-junction: the nearer line continues, the farther one stops at it) or stay apart by at least 3× the silhouette width.
- They never just touch, and never run parallel closer than that.
- Check at 8x zoom: hand against hip, ponytail against back, scarf end against coat edge.

## Silhouette test

Fill every shape black and render the figure 64 px tall. Each of these must read as a separate shape, with negative space between it and the torso:
- each arm
- the ponytail
- the scarf
- the coat flare
- the gap between the legs

If not, move the part (a pose change, figure-drawing-gesture). Never fix it with lines.

## Common mistakes

| Mistake | Fix |
|---|---|
| One line weight everywhere | the weight table; silhouette heaviest |
| Blunt ends on free strokes | filled tapered outline (`stroke()` above) |
| Tapering ends hidden under an overlap | full width where the line is cut |
| Tangent contours (hand edge on the coat edge) | overlap with a T, or a gap of 3× line width or more |
| Kinks at joins | collinear handles at every smooth anchor |
| Symmetric bulging limb outlines | straight against curve, peaks offset |
