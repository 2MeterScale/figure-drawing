---
name: figure-drawing-turnaround
description: "Use when drawing a character model sheet, turnaround, 三面図 or 設定画 with two or more views of one figure in SVG, or when views drift in height, proportions or prop size, one-sided details swap sides, 3/4 views are invented by eye, or the back view is not the same body as the front. 設定画、三面図、複数方向の絵を一つの体から投影して描く時。ビューごとに背丈や小物がずれる、片側の細部が左右入れ替わる、背面が別人の時。"
license: MIT
compatibility: "Needs Python 3 (standard library only) to run the checking scripts; an SVG renderer (rsvg-convert, resvg, a headless browser) for the review loop. Works in any agent that reads Agent Skills."
metadata:
  family: figure-drawing
  version: "1.0"
---

# Figure drawing: turnaround

## Overview

**One body, projected; never one body per view.** Every view is an orthographic projection of the same 3D mannequin, on one ground line, with one head unit and the same landmark lines. A 3/4 view drawn by eye is always off-model.

## The tool

```bash
python3 scripts/mannequin.py MODEL.json --views=0,-45,-90,-135,180 --out under.svg [--scale 60]
# write --views=... with '=': a list starting with a minus sign is otherwise read as an option
```

**Coordinates** are in heads:
- x + = HER LEFT
- y = up from the sole
- z + = her front

**View angles** count how far she has turned to her own right:
- 0: front
- 90: her left profile, facing screen-left
- 180: back
- −90: her right profile, facing screen-right

Facing screen-right in a sheet: 3/4 back looking away to the right = −135, profile = −90, 3/4 front = −45. Facing screen-left: 3/4 front = 45, profile = 90.

**JSON fields:** `joints`, `limbs` with [half-width, half-depth] radii, `masses` with a tilt, `landmarks`, `support`, `plumb`. Start by copying `scripts/example-figure.json` (6.5 heads, weight on her right leg, left hand in the coat pocket).

**Output:**
- every view on one ground line
- landmark lines across the sheet and a head ruler
- her right side in red, her left in blue, the far side dashed
- a plumb line from the neck pit
- a pose report: fix every `WARN` (plumb, tilt, support leg, arms, bones) before drawing

Tests: `python3 -I -m unittest discover -s scripts` in this folder.

## Procedure

1. **Mannequin.** Pose it with joints (figure-drawing-gesture, figure-drawing-construction). Run the tool until it gives no WARN.
2. **Front view.** Draw it first over the 0° underdrawing, then lock it.
3. **Other views.** Draw each over its own projection. Take widths from the mannequin: the side view shows depth, the 3/4 views show both.
4. **Keep the underdrawing** as a hidden bottom layer `<g id="under">`.
5. **Back view.** Start from the mirrored front outline, then move the one-sided details by the side map.

## Side map (fill in before step 2)

| Detail (her side) | 0° | 45° | 90° | 135° | 180° |
|---|---|---|---|---|---|
| Mole under HER LEFT eye | screen right | near, seen | seen | hidden | hidden |
| Fringe swept to HER RIGHT | screen left | far side | behind the face | hidden | screen right |

Her right side is on screen left in the front view and on screen right in the back view. Far-side details (dashed) are hidden or overlapped.

## Overlay check

- [ ] Each landmark is on its line in every view, within 1% of figure height. Check this in Python on your own coordinates.
- [ ] Every sole is exactly on the ground line (8x zoom).
- [ ] The back silhouette equals the mirrored front within 2%, except hair, ponytail and scarf.
- [ ] Prop sizes, button counts and stripe counts are identical in every view.
- [ ] The side map holds.

## May differ / must not

| May differ | Must not |
|---|---|
| How folds and locks overlap from that angle | heights, proportions, head size |
| Which locks are visible | counts and sizes of props, buttons, accessories |
| Scarf-end and hem silhouette at rest | colours, expression, the side of any detail |

Draw model views with cloth at rest. Wind goes in a separate callout.

## Common mistakes

| Mistake | Fix |
|---|---|
| Each view posed separately | one mannequin, projected |
| One 3/4 view mirrored for the other | project 45 and −45 separately |
| A detail on the wrong side in the back view | the side map |
| Perspective creeping in | orthographic: same y for every landmark |
