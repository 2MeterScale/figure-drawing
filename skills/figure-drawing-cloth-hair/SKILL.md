---
name: figure-drawing-cloth-hair
description: "Use when drawing clothes, coats, scarves, skirts, ponytails or long hair on a figure in SVG, or when cloth sticks out stiffly like a board, ignores gravity or wind, folds are parallel stripes, a hem is a ruler-straight line, or hair is many thin strand lines instead of masses. 服、コート、マフラー、スカート、ポニーテール、長い髪を描く時。布が板のように突き出る、重力や風が無い、しわが平行な縞、裾が定規の線、髪が毛筋の時。"
license: MIT
compatibility: "Needs Python 3 (standard library only) to run the checking scripts; an SVG renderer (rsvg-convert, resvg, a headless browser) for the review loop. Works in any agent that reads Agent Skills."
metadata:
  family: figure-drawing
  version: "1.0"
---

# Figure drawing: cloth and hair

## Overview

**Cloth hangs from anchors and falls under gravity. Wind bends it; it never stiffens it.** The baseline (a first attempt made without this skill) decided no anchor or force, so its scarf end stuck out horizontally like a board and its folds were parallel stripes.

## 1. Write first: anchors and forces

- **Anchors:** shoulders, the neck wrap, a belt, a hand, the ponytail tie.
- **Forces:** gravity always. Wind only if the shot needs it, with direction and strength stated. Body pushes: the high hip, a bent elbow, a forward knee.
- Every fold starts at an anchor or a push and fades away from it.

## 2. Fold types (Bridgman's 7)

The placements below are inference.

| Type | Shape | Where |
|---|---|---|
| Pipe | hanging tubes | coat skirt; the hem waves where they end |
| Zigzag | alternating V's | inner elbow of a sleeve; trousers over the boot |
| Spiral | wraps a limb | forearm sleeve; scarf wrap |
| Half-lock | a tube turning | inside the elbow, behind the knee |
| Diaper | sag between two supports | under the scarf; between the lapels |
| Drop | hangs from one point | scarf end; coat from the shoulder |
| Inert | lies dead | cloth on a seat or the ground |

**Fold rules:**
- Tapered curves, thick at the anchor.
- Grouped 2-3, with spacing and length varied ≥ 30%. Never parallel.
- ≤ 5 folds per garment per view.

## 3. Coat

- Hangs from the shoulder slope.
- Touches the chest, and the high hip on the supporting side. Tension folds run from that hip toward the opposite shoulder.
- Flares 5-10° per side below the waist.
- The hem waves and tilts with the pelvis.
- The sleeve is 0.03-0.06 H wider than the arm and bunches above the cuff.

## 4. Scarf

**Wrap.**
- 0.1-0.15 H thick.
- Sits on the trapezius and overlaps the jaw by ≤ 0.1 H, so the neck still reads.

**Hanging end, no wind.**
- Drops vertically from where it leaves the wrap.
- A slight S along its length, widening 10-20% toward the fringe.

**Wind.** The angle grows along the length (inference):
- Near the wrap: 0-20° from vertical.
- The middle swings out.
- The tip: the largest angle, ≤ 70°.
- 1-2 waves. The width narrows where it twists to show the underside.
- One wind for everything loose: scarf, ponytail, hem, fringe.

## 5. Hair under gravity

- **Ponytail:** a tapered mass that hangs from the tie, follows the back's curve, and splits into 2-3 locks at the tip.
- **Long hair:** drapes over the shoulders as one mass.
- **Structure:** 3-5 masses, then 3-7 locks (figure-drawing-face). Interior lines only where masses overlap.

## Common mistakes

| Mistake | Fix |
|---|---|
| Scarf end a stiff horizontal board | drop from the wrap; in wind, an increasing-angle curve with waves and a twist |
| Parallel stripe folds | tapered, grouped, anchored, varied |
| Ruler-straight hem | waved at the pipe ends, tilted with the pelvis |
| Rectangle coat | over the shoulder slope, chest, waist and hip; flared |
| Strand hair | masses and locks, ≤ 5 accent lines |
| Wind on one item only | one wind direction for all |
