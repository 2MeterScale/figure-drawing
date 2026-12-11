---
name: figure-drawing
description: Use when drawing a human character as hand-written SVG (Python or JS that emits SVG) - character model sheets, turnarounds, 設定画, full figures, close-up busts or faces - or when such a figure looks stiff, symmetric, tube-limbed, box-bodied, off-model between views, or like realism forced into flat shapes.
---

# Figure drawing (director)

## Overview

A drawn figure works when it is **built in 3D, posed with weight, and designed flat**. Without these skills an agent spent 6 render rounds on one model sheet and still drew bolt-upright mirror poses, tube limbs, a box coat, a misbuilt 3/4 face, a board-stiff scarf, strand hair and one line weight. Each fault belongs to a department. This file only routes.

## Order of work

1. **Brief, as text.** Heads tall, the pose idea, which leg carries the weight, and every asymmetric detail by HER side (left/right of the character).
2. **Gesture.** REQUIRED SUB-SKILL: figure-drawing-gesture.
3. **Construction.** REQUIRED SUB-SKILL: figure-drawing-construction.
4. **Views.** REQUIRED SUB-SKILL: figure-drawing-turnaround (any sheet with 2+ views; run its `mannequin.py`).
5. **Face.** REQUIRED SUB-SKILL: figure-drawing-face (any face with features drawn).
6. **Clothes and hair.** REQUIRED SUB-SKILL: figure-drawing-cloth-hair.
7. **Line.** REQUIRED SUB-SKILL: figure-drawing-line.
8. **Pixels** (when the drawing becomes ドット絵). REQUIRED SUB-SKILL: figure-drawing-pixel. The SVG is only the underlay; pixels are drawn again by hand.
9. **Review.** REQUIRED SUB-SKILL: figure-drawing-review. Nothing is shown without its scores.

A bust alone: steps 1, 3 (head, neck, shoulders), 5, 6, 7, (8), 9.

## Hard rules everywhere

| Rule | Check |
|---|---|
| One head unit (H) for the whole sheet; every plan number in H | numbers in the plan, not px |
| Plan in text before SVG: parts, draw order, coordinates | plan exists |
| Shoulders and hips tilt opposite; neck pit over the supporting ankle; one arm bent | `mannequin.py` prints no WARN, and the drawn outline shows the tilts (gesture 3b) |
| No part has parallel sides or mirror-equal contours | zoom check |
| Scaffold hidden, design visible: construction lives in a hidden layer; the shown drawing is few deliberate shapes | no guide marks or anatomical leftovers in the final layer |
| Must survive reduction to a 6 px head: big shapes carry the read | silhouette test |
| Trace only your own underdrawings, never third-party images | source of every underlay |
| One change per review round; keep it only if the score rises | round log |
| Pixel art: darkest colour only as line, colour budget per shot, `pixelcheck.py` exit 0 | figure-drawing-pixel |

## Sources

`SOURCES.md` beside this file: where every number comes from, and which numbers are inferred starting values.
