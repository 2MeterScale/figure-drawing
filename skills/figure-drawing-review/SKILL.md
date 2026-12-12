---
name: figure-drawing-review
description: "Use when a drawn figure, bust or model sheet in SVG is about to be shown, reported as done, or compared with another version, or when render-and-fix rounds keep going without the drawing getting better, or a critique says only looks off or stiff. 描いた人物を見せる前、完成と報告する前、版を比べる前の確認。直しを重ねても良くならない時、「変」「硬い」だけの批評の時。"
license: MIT
compatibility: "Needs Python 3 (standard library only) to run the checking scripts; an SVG renderer (rsvg-convert, resvg, a headless browser) for the review loop. Works in any agent that reads Agent Skills."
metadata:
  family: figure-drawing
  version: "1.0"
---

# Figure drawing: review loop

## Overview

**Measure, score against a fixed list, change one thing, keep it only if the score rises.** 2-3 render-critique rounds help (Chat2SVG, IntroSVG); vague critique is the bottleneck (Sorted). The baseline (a first attempt made without this skill) ran 6 rounds of "looks fine" and kept every fault in the table below.

```
NO FIGURE IS SHOWN WITHOUT ITS SCORE TABLE AND ITS ZOOMS
```

## One round

1. **Render** the SVG to PNG at 2x with `rsvg-convert -z 2`, `resvg`, or headless Chromium:

   ```
   "<Chrome|Brave binary>" --headless=new --screenshot=OUT.png --window-size=W,H file:///ABS/in.svg
   ```

   macOS without those: `sips -s format png in.svg --out out.png` (renders at the SVG's own size; `<mask>` is ignored, so cut holes with `clip-path` + `clip-rule="evenodd"`). `qlmanage -t` crops to a square.
2. **Contact sheet.** Lay out all views, the previous version and the mannequin underdrawing side by side. Same person, same heights?
3. **Zoom 4-8x.** Copy the SVG with `viewBox` set to the box and width and height × 8. Zoom on the face, every hand, every foot on the ground line, the scarf end, and every overlap.
4. **Numbers first.**
   - `mannequin.py` gives no WARN.
   - Landmark y agrees across views within 1%.
   - The face has ≤ 16 marks (figure-drawing-face); a face34-based head passes its 16 tests.
   - `mannequin.py` prints `OK arms`; the drawn front outline passes figure-drawing-gesture 3b (shoulder and hip lines each ≥ 4°, opposite, sum ≥ 10°).
5. **Score** the table. Every point lost needs one evidence line: `element id, (x, y), measured, target, rule`.
   - Not evidence: "Looks stiff".
   - Evidence: "Shoulder line +0.2°, target 3-6° opposite the hips".
6. **Fix one thing**, the lowest item. Save it as `vNN+1`, re-render and re-score.
7. **Keep or revert.** Keep only if the total rose and nothing dropped; otherwise go back to `vNN`.
8. **Stop** at the bar, or after 3 rounds without gain, and report what still fails.

## Score: six criteria, 0 / 1 / 2

The bar is **10/12 with no 0**. A criterion scores 2 only when all of its checks pass.

| Criterion | Checks |
|---|---|
| Gesture | opposite tilts measured on the **drawn outline**, not the joints; neck pit over the supporting ankle; one elbow ≥ 35°, bends differ ≥ 25°; the asymmetry list (figure-drawing-gesture) |
| Construction | landmarks within 1%; tapered limbs with joints; hands: wrist ≤ 0.7 × knuckles and a thumb lobe; boots: heel, arch gap, instep; sleeve caps under the shoulder slope; no box torso |
| Turnaround | the overlay check and the side map (figure-drawing-turnaround) |
| Face as design (映える) | reads as a designed drawing, not traced realism; ≤ 16 marks; open eyes (w/h ≤ 2.2); short round jaw (chin-to-nose ≤ 0.95 × nose-to-brow, chin angle ≥ 110°); far eye ≥ ¼ width inside; still reads at a 24 px head |
| Cloth and hair | anchors and gravity; named fold types; the wind curve; 3-5 masses, 3-7 locks |
| Line | the weight table; tapered free ends; no tangents; silhouette test at 64 px |
| Pixels (ドット絵 only) | `pixelcheck.py` exit 0; viewed at 1× and ×6; no line-colour blob, ear a framed skin shape, skin one tone (figure-drawing-pixel) |

## Blind reviewer

Give a fresh, independent reviewer (a sub-agent if your harness has them, otherwise a separate pass in a new context) the PNGs, the zooms, the brief and this table, but not the code. Use two judges and take the lower score, since a judge varies by up to 1.5 points (MengTo). To compare two versions, show one judge both, in random order.

## Common mistakes (observed baseline)

| Failure | Fix (department) |
|---|---|
| Bolt-upright mirror poses; level shoulders and pelvis | contrapposto, `mannequin.py` OK (gesture) |
| Tube limbs, paddle hands, wedge feet | taper table, hand and foot rules (construction) |
| Box torso or coat, no shoulder slope | masses, clothes over them (construction, cloth-hair) |
| 3/4 face: far eye outside the contour, big ear too far back, nose stroke, long jaw, no neck | 3/4 scaffold (face) |
| Realism forced into SVG: anatomical strokes (nose bridge, lips, ear detail, strand hair) on flat shapes | design the face as few graphic shapes (face) |
| Scarf a stiff horizontal board; parallel stripe folds | anchors, gravity, the wind curve (cloth-hair) |
| Hair as many strands | 3-5 masses, 3-7 locks (face) |
| One line weight; tangents | weight table, tapers, T-overlaps (line) |
| Rounds without gain | evidence lines, one change, revert (review) |
| Bust jaw long, pointed, pushed forward; far eye squeezed into the contour; big flat cranium | face34 numbers; no inked fringe-cap seam (face) |
| Both arms hang straight; the tilt is in the joints but not in the drawing | bent arm with a reason; measure the outline (gesture 3a, 3b) |
| Paddle hands, plank boots, bumpy sleeve caps | mitten + thumb pieces, boot pieces, cap under the slope (construction) |
| A one-sided detail (mole) vanishes in the view where its eye is the far eye | anchor it to that eye's drawn iris in 2D, not to the 3D surface (turnaround) |
| Your own measurements pass but blind judges still call it stiff | believe the judges; enlarge the cue in the silhouette (waist pinch, hem tilt, bent arm) and re-measure |
| Pixel close-up: black blob hair tie, ring ear on the cheek, 3 skin tones + blush + mole, a shade plane on the neck (the downscaled SVG) | redraw by hand on the underlay, `pixelcheck.py` (pixel) |
| A scarf end or other one-sided detail drifts across the centre line in one 3/4 view | place it ≥ 0.15 H off the centre on her side; check it against the button line in every view (turnaround side map) |
