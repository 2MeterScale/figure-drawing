---
name: figure-drawing
description: "Use when drawing a human character as hand-written SVG (code that emits SVG): character model sheets, turnarounds, full figures, close-up busts or faces, or when such a figure looks stiff, symmetric, tube-limbed, box-bodied, off-model between views, or like realism forced into flat shapes. 人物キャラクターを SVG で手描きする時（設定画、三面図、全身、バストアップ、顔、ドット絵版）の入口。ポーズが硬い、左右対称、手足が筒、胴が箱、ビューごとにずれる、写実を無理に平面へ押し込めた感じの時にも。Entry to the figure-drawing-* departments."
license: MIT
compatibility: "Needs Python 3 (standard library only) to run the checking scripts; an SVG renderer (rsvg-convert, resvg, a headless browser) for the review loop. Works in any agent that reads Agent Skills."
metadata:
  family: figure-drawing
  version: "1.0"
---

# Figure drawing (director)

## Overview

A drawn figure works when it is **built in 3D, posed with weight, and designed flat**. Without these skills (the "baseline": a first attempt made with none of them) an agent spent 6 render rounds on one model sheet and still drew bolt-upright mirror poses, tube limbs, a box coat, a misbuilt 3/4 face, a board-stiff scarf, strand hair and one line weight. Each fault belongs to a department. This file only routes.

## Order of work

1. **Brief, as text.** Heads tall, the pose idea, which leg carries the weight, and every asymmetric detail by HER side (left/right of the character).
2. **Gesture.** Required skill: figure-drawing-gesture.
3. **Construction.** Required skill: figure-drawing-construction.
4. **Views.** Required skill: figure-drawing-turnaround (any sheet with 2+ views; run its `scripts/mannequin.py`).
5. **Face.** Required skill: figure-drawing-face (any face with features drawn).
6. **Clothes and hair.** Required skill: figure-drawing-cloth-hair.
7. **Line.** Required skill: figure-drawing-line.
8. **Pixels** (when the drawing becomes ドット絵). Required skill: figure-drawing-pixel. The SVG is only the underlay; pixels are drawn again by hand.
9. **Review.** Required skill: figure-drawing-review. Nothing is shown without its scores.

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

`references/sources.md`: where every number comes from, and which numbers are inferred starting values.

How to do the steps in your harness (sub-agents for the blind review, running scripts, where skills live): `references/harnesses.md`.

## Glossary

| Term | Meaning |
|---|---|
| H | One head height (crown to chin). All plan numbers are in H, so a drawing can be scaled |
| HER LEFT / HER RIGHT | The character's own left and right, in capitals so they are not confused with the viewer's. In a front view her left is on screen right |
| model sheet (設定画), turnaround (三面図) | A sheet showing one character in several views (front, 3/4, side, back), all on one ground line |
| mannequin | A simple 3D stick-and-volume model of the pose, written as JSON and projected to each view by `mannequin.py`; the drawings are made over its projection |
| underdrawing, underlay | A hidden bottom layer (the mannequin projection, or the SVG rough under pixels) that is traced by hand, never shipped |
| scaffold | Hidden construction lines (face halving, centre line) that place features; not part of the shown drawing |
| line of action | One C or S curve through the whole pose, drawn first |
| contrapposto | Weight on one leg: hips and shoulders tilt opposite ways, the neck pit sits over the supporting ankle |
| plumb line | The vertical from the neck pit to the ground; it should land on the supporting foot |
| landmark | A named body height (nipples, navel, crotch, knee) that must sit on one line across every view |
| mass | A big simple shape (rib cage, pelvis, a hair clump) drawn before details |
| lock | A tapered strand-group of hair following its mass, thin at its tip |
| mark | One visible stroke or shape on a face; the face skill budgets them (at most 16) |
| tangent | Two contours that just touch: reads as an error; they must cross (T-junction) or stay apart |
| silhouette test | Fill the figure black at 64 px tall and see whether each part still reads |
| inference | A number chosen by the authors as a starting value, not a published measurement |
| blind reviewer | A judge who sees only images, the brief and the score table, never the code or earlier rounds |
| baseline | See Overview: the first attempt made without these skills |
| department | One `figure-drawing-*` skill that owns one concern (gesture, construction, turnaround, face, cloth-hair, line, pixel, review) |
| storyboard, shot size (UP, BS) | If the character appears in a storyboarded work: the planned framing of a shot (UP = close-up, BS = bust shot). Without one, choose the framing yourself and keep one light direction per picture |
| 映える | "Looks good as a designed drawing": appealing, not just correct |
| ドット絵 / ドット打ち | Pixel art / placing pixels one by one by hand |
| しゃもじ | "Rice paddle": a hand that is a flat paddle with no wrist or thumb |
| 切れ長 | Long narrow eyes (width:height about 3:1) |
| 引目鉤鼻 | Classical picture style: eye as one line, nose as a hook (く), mouth as a red dot |
| bijin-ga (美人画) | Ukiyo-e portraits of beauties: few fine lines on a flat pale shape |
