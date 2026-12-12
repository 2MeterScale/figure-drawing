---
name: figure-drawing-face
description: "Use when drawing a character's face, head or close-up bust in SVG, especially in 3/4 view, or when the face looks like realism forced into flat shapes, is not appealing (映えない), the jaw is long, pointed or pushed forward, the far eye is squeezed into the contour, the eyes are narrow, the cranium looks big and flat, the ear is misplaced, there is no neck, or hair is drawn as many strands. 顔、頭、バストアップ（特に 3/4）を SVG で描く時。写実の押し込み、顎が長い、奥の目が輪郭に潰れる、目が細い、耳の位置、首が無い、髪が毛筋の時。"
license: MIT
compatibility: "Needs Python 3 (standard library only) to run the checking scripts; an SVG renderer (rsvg-convert, resvg, a headless browser) for the review loop. Works in any agent that reads Agent Skills."
metadata:
  family: figure-drawing
  version: "1.0"
---

# Figure drawing: face

## Overview

**A hidden scaffold places the features. A visible design of few deliberate shapes shows them.** The baseline (a first attempt made without this skill) drew anatomy on flat fills, and a client's verdict was that it read as realism forced into SVG (写実を無理やりSVGに押し込めた印象). Stylise first: simplify and exaggerate, then place.

## 0. Start from the worked example

`scripts/face34.py` (stdlib only) draws a designed 3/4 head facing screen-left at any head height; every proportion is a named constant in H (crown 0, chin 1). `scripts/face34-example.png` shows it at 300, 64 and 24 px.

```bash
python3 scripts/face34.py --head 300 --out head.svg                   # prints chin angle, marks, lower/middle face; --palette FILE.json to override the built-in palette
python3 -I -m unittest discover -s scripts                           # in this folder: the tests of the rules below
```

For a bust, call `face34.svg_group(head_px, palette, ox, oy, collar=False, ponytail=False)` with the projected crown at (ox, oy), and draw the body around it. Facing screen-right: mirror it, then move the one-sided details by the side map (figure-drawing-turnaround).

**Its numbers are the rule set for a designed 3/4 head (H = crown to chin):**

| Measure | face34 | Rule (tested) |
|---|---|---|
| Brow / eye line / nose / mouth y | 0.43 / 0.545 / 0.75 / 0.835 | eye line 0.50-0.56; mouth within 0.36 of nose-to-chin, on the nose's vertical ± 0.06 |
| Chin-to-nose ÷ nose-to-brow | 0.79 | ≤ 0.95 (short jaw) |
| Chin angle, contour 0.08 H either side | 148° | ≥ 110° (round, never a point) |
| Chin behind the front-most contour point | 0.28 H | ≥ 0.15 H (not pushed forward) |
| Near eye w × h | 0.225 × 0.112 | w ≥ 0.20 H, w/h ≤ 2.2 (open, not narrow) |
| Far eye width | 0.62 × near | 0.55-0.7 |
| Gap between the inner corners | 0.138 | ≤ 1.15 × far-eye width (features gathered) |
| Far-eye outer corner to contour | 0.29 × its width | ≥ 0.25 × its width |
| Mouth width | 0.53 × eye | 0.45-0.7 |
| Ear | front x 0.21, 0.46-0.715 | between brow and nose lines, ≤ brow-to-nose tall |
| Neck width | 0.38 × head width, front edge under the chin | 0.36-0.46 (slender; 0.48 read as a pillar) |

**Contour shape:** temple → a cheekbone bulge just outside the far eye → one convex cheek → a round chin → the jaw underside **curving** up to under the ear (a straight chin-to-ear diagonal reads long). Only a narrow shadow band under the jaw, never a big flat plane on the neck. The far eye moves toward the centre line until it fits (a designed cheat; on a true 3D head it lands on the contour).

## 1. Scaffold (hidden layer)

**Hampton's halving, from brow to jaw bottom.**
- The nose base is halfway.
- The eye centre is ¾ of the way from the nose base to the brow.
- From the nose to the jaw, in thirds: the mouth on the first third, the chin top on the second.

**Design overrides (inference).**
- The eye line is at, or ≤ 0.05 H below, the head's midpoint.
- The lower face (nose base to chin) is 0.8-0.95 × brow-to-nose, never longer. In a turnaround, if this disagrees with the mannequin's chin landmark, move the landmark in the model JSON and re-project every view; never fix one view alone.
- The eye white needs a palette colour: if the palette has none, use its lightest neutral and say so; never add an unlisted colour.
- The mouth is on the first third or closer to the nose.

**3/4 view.**
- **Centre line:** a curve wrapping the head. The nose and mouth sit on it.
- **Far eye:** 0.55-0.7 × the near eye's width (far features compress: animeoutline; ratio inference). Its outer corner stays ≥ ¼ of its own width inside the contour.
- **Ear:** between the brow and nose-base lines; its front edge on the vertical through the back of the jaw; no taller than brow-to-nose. Hair frames it above and behind. In pixels it stays a filled skin shape, never an outlined ring (figure-drawing-pixel).
- **Neck:** a cylinder starting under the ear at the back and under the jaw at the front. It is 0.36-0.46 × the 3/4 head width and shows ≥ 0.15 H above any scarf.

## 2. Visible design: ≤ 16 marks (hair excluded; each eye counts as its lid, iris and highlight = 3)

| Part | Marks |
|---|---|
| Contour | **1 path**: temple → one convex cheek → soft chin; smooth except at the chin |
| Each eye | upper-lid line (focal, heaviest line on the face) + iris as one filled shape + **1** highlight; optional lower-lid tick ≤ ⅓ eye width |
| Each brow | 1 tapered stroke, 0.1-0.15 H above the eye |
| Nose | 1 small く mark or shadow under the tip, or nothing |
| Mouth | 1 short stroke, 0.5-0.7 × eye width |
| Ear | 1 shape, ≤ 1 inner line |

**Omit:**
- nose bridge, nostrils
- lip outlines, philtrum
- cheekbone planes, wrinkles
- ear folds
- eyelash fans (≤ 2 flicks at the outer corner)
- strand lines

**The eye.**
- **Upper lid:** a long, low arc rising toward the outer third, thickest there, overhanging the iris on both sides.
- **Open eyes:** w/h 1.8-2.2, the outer corner lifted 5-10°. 切れ長 (3:1) only when the brief asks for it (one client rejected narrow eyes, and reviewers tended to).
- **Iris:** a tall ellipse 0.45-0.55 of the eye's width, with its top 15-25% under the lid.
- **Highlight:** on the light side.

All eye numbers are inference.

## 3. Style anchor: ukiyo-e

Bijin-ga: a few fine lines on a flat pale shape. 引目鉤鼻: the eye is one line, the nose a く, the mouth a red dot. Borrow that economy, and make the eye the one place with weight and colour.

## 4. Hair

- **3-5 big masses with clean edges** (top, sides, back, fringe), standing 0.05-0.1 H off the skull.
- **Ink only free edges.** Where the fringe joins the cap, no line: an inked seam across the top reads as a helmet and a big flat cranium. Each fringe lock is its own tapered stroke, thin at its tip.
- **Then 3-7 tapered locks**, each following its mass.
- **≤ 5 accent lines.** Never strand hatching.
- Gravity and ponytail: figure-drawing-cloth-hair.

## 5. Survives pixelling (head 6-60 px)

| Head height | What remains |
|---|---|
| 24 px | cut any non-focal mark that would vanish here |
| 12-24 px | lid + iris, brows, mouth |
| 6 px | hair mass and an eye-line shadow |

## Common mistakes

| Mistake | Fix |
|---|---|
| Realism forced into SVG (nose bridge, lips, ear folds, strands) | the ≤ 16-mark budget |
| Far eye outside the contour | narrower, ¼ eye-width inside |
| Big ear too far back | brow-to-nose tall, on the jaw's back vertical |
| Nose as a stroke across the cheek | small mark on the centre line, or none |
| Long, pointed jaw pushed forward | chin-to-nose ≤ 0.95 × nose-to-brow, chin angle ≥ 110°, chin ≥ 0.15 H behind the cheek (face34) |
| Far eye squeezed into the contour | move it toward the centre line, cheekbone bulge outside it |
| Big flat cranium | no inked seam between fringe and cap; cap 0.05-0.08 H off the skull, round on top |
| Narrow eyes | w/h ≤ 2.2, near eye ≥ 0.20 H wide |
| No neck | cylinder from under the ear |
