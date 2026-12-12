---
name: figure-drawing-gesture
description: "Use when posing a drawn human figure, bust or turnaround before its parts are drawn, or when a figure stands bolt upright, mirror-symmetric, with level shoulders and hips, straight vertical legs, both arms hanging straight, or a planned weight on one leg that does not show in the drawing. 人物のポーズを決める時（重心、コントラポスト、左右非対称、肩と腰の傾き）。棒立ち、左右対称、腕がまっすぐ、体重移動が絵に出ていない時。"
license: MIT
compatibility: "Needs Python 3 (standard library only) to run the checking scripts; an SVG renderer (rsvg-convert, resvg, a headless browser) for the review loop. Works in any agent that reads Agent Skills."
metadata:
  family: figure-drawing
  version: "1.0"
---

# Figure drawing: gesture

## Overview

**Pose first, parts second.** Measuring first "tends to produce static, stiffened poses" (Hampton). The baseline (a first attempt made without this skill) planned "weight on one leg", then placed parts first and drew five bolt-upright mirror figures.

## 1. Line of action

One C or S curve from the supporting foot through pelvis, rib cage and neck to the head. Write it as 4-5 points in head units (H) before anything else.

## 2. Hampton's 8 parts

Head, rib cage, pelvis, spine, 2 arms, 2 legs. Draw each as one straight, C or S line.
- Paired limbs never get the same line type.
- Work from the head down through the weight-bearing leg.
- Then the shapes: head a sphere, rib cage an upright egg, pelvis an oval lying on its side.

## 3. Contrapposto: weight on one leg

| Part | Rule |
|---|---|
| Pelvis | supporting-leg hip higher, tilt 4-8° |
| Shoulders | tilted the other way, 3-6°; the supporting side's shoulder lower |
| Neck pit | on the vertical through the supporting ankle, within 0.15 H |
| Supporting leg | slanted: hip out, ankle in under the body (x offset ≥ 0.1 H), never vertical |
| Free leg | knee bent and forward of its hip-ankle line; foot forward or out, toe turned out 15-25°; heel may lift |
| Spine | a C or gentle S: pelvis shifts toward the supporting side, rib cage back over it |
| Head | tilted 2-5° or turned; never dead level and frontal |

Degree ranges are starting values (see the entry skill's `references/sources.md`). Write the pose as joint points in the JSON format of figure-drawing-turnaround and run `mannequin.py`: it prints `WARN tilt`, `WARN plumb`, `WARN support leg`, `WARN arms` for exactly these faults.

## 3a. Arms: one does something

Two straight hanging arms kill the weight shift even when the hips are right.
- **One elbow bent ≥ 35°**, with a reason: a hand in the coat pocket, holding the scarf end, on the hip. **The two bends differ by ≥ 25°.** `mannequin.py` prints `WARN arms` otherwise.
- A bent elbow points out and back, and opens a triangle of background between arm and torso in the front view.
- A hand in a pocket is a design choice too: one hand fewer to get wrong.

## 3b. The tilt must show in the drawn outline, not only in the joints

Clothes hide the joints. A coat over a correctly tilted pelvis drew a hip line of 0.0°. **Measure the final silhouette in the front view** (H units, your own Python):
- **Shoulder line:** through the topmost silhouette points at neck pit x ± 0.5 H.
- **Hip line:** through each side's outermost silhouette point between waist and crotch height.
- **Pass:** each line ≥ 4°, opposite signs, together ≥ 10°; the supporting side's outermost point is ≥ 0.1 H farther from the plumb line than the free side's.
- **Fix in the clothes:** shift and tilt the coat's hip sections with the pelvis (centre toward the supporting side, high hip up), and tilt the shoulder sections with the shoulders.

## 4. Straight against curve

On every limb segment, one contour is nearly straight (the stretched side) and the opposite contour curves (the squashed side) (Stanchfield). The two sides of a limb never peak at the same height.

## 5. Asymmetry checks (all must be yes)

- [ ] Hands at different heights (≥ 0.15 H) and in different states (one elbow bent more)
- [ ] Feet at different angles and distances from the centre line
- [ ] Head tilted or turned at least 2°
- [ ] Arms 10-20° away from the torso, so each arm reads in silhouette
- [ ] Left and right halves differ in the front view, not just in the 3/4 views

## Model sheets

Use one relaxed pose for every view, built once in 3D and projected. Never re-pose per view, and never mirror one 3/4 view to make the other.

## Common mistakes

| Mistake | Fix |
|---|---|
| Level shoulders and hips | opposite tilts until `mannequin.py` prints `OK tilt` |
| Supporting leg vertical under its hip | slant it until the ankle is under the neck pit |
| Weight shift drawn only as one bent knee | move the pelvis, the shoulders and the neck pit as well |
| Both arms hanging straight | one elbow ≥ 35° with a reason (pocket, scarf end); bends differ ≥ 25° (`WARN arms`) |
| Tilt right in the joints, flat in the drawing | measure the drawn outline (3b); move the coat with the pelvis |
| One 3/4 view mirrored to make the other | project both from one 3D pose |
