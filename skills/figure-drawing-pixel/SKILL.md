---
name: figure-drawing-pixel
description: "Use when turning a drawn character (SVG rough, bust, face, full figure) into pixel art (ドット絵, text-grid sprites, ドット打ち), or when a pixel character has a mysterious black blob, an ear that reads as a ring or sits on the cheek, too many skin tones, a closed dark outline, a muddy shade plane on the neck, or looks like a downscaled illustration instead of drawn pixels. 描いた人物をドット絵に起こす時。黒い塊、輪っかの耳、肌の色数過多、閉じた輪郭、首のくすんだ影、縮小した絵に見える時。"
license: MIT
compatibility: "Needs Python 3 (standard library only) to run the checking scripts; an SVG renderer (rsvg-convert, resvg, a headless browser) for the review loop. Works in any agent that reads Agent Skills."
metadata:
  family: figure-drawing
  version: "1.0"
---

# Pixel character (ドット打ち)

## Overview

Pixels are **drawn again**, not downscaled. A rasterised SVG keeps every curve and loses every decision: in a first close-up the hair tie became a near-black blob, the ear a thin ring on the cheek, the skin got three tones plus blush and a mole, and a lighting pass painted a wide shade plane on the neck. The model for this skill is the pixel grammar of 『都市伝説解体センター』 (墓場文庫): **few colours, low resolution, the darkest colour only as line**. Its developer: 「ドット絵は色数を絞れば絞るほど強くなる」「解像度も低ければ低いほど強い」. Take the grammar, never the images (no tracing, no copied palette).

## Order of work

1. **Palette from the shot's light** (before any pixel). Character colours = line, shade, skin, light (paper white), hair, one accent. Close shot ≤ 6, figure ≤ 40 px tall ≤ 5. The shade is the scene's ambient colour (overcast sea → the sea's blue-grey), not a darker, redder skin. Skin is one flat tone; form comes from shade shapes, not ramps.
2. **Head size from the shot size (close-up, bust shot ...), or the framing you choose if there is no storyboard**; the reference game's dialogue portraits put the head at ≈ 40 % of frame height. Never add pixels to fix a read; fix the shape. If the budget forces a choice, the shade colour may double as a costume colour (one ramp shared by the whole shot), never the line colour.
3. **Underlay only.** Rasterise the approved SVG rough (figure-drawing) at 1× as a guide layer. Then place every feature by hand at 1×, by the rules below. Never ship the raster.
4. **Render after every pass** (gaps between shapes only show in the image). **Check:** `python3 -I scripts/pixelcheck.py SPRITE.txt --palette palette.json [--allow x,y,w,h]` (allow boxes = pupils only). Exit 0 required. `SPRITE.txt` is a text grid, one character per pixel (`.` = transparent); `palette.json` maps each character to `#rrggbb`, e.g. `{"k": "#112233", "s": "#e8c8a8"}`; the darkest colour is taken as the line colour.
5. **Look at 1× and ×6**, beside the reference grammar, then run figure-drawing-review.

## Rules by part

| Part | Draw | Never |
|---|---|---|
| Line | darkest colour, 1 px; lash cluster 2 px; broken where value contrast already separates (hair on sky, skin on white) | a filled area of line colour ≥ 3×3 outside the pupils; a fully closed outline (pixelcheck > 0.9) |
| Small dark objects (hair tie, buttons, earrings) | in hair or shade colour, 1-px light highlight, a readable shape | a line-colour blob (reads as a hole) |
| Eyes | an almond: the lash arches (highest over the iris, a flick at the outer corner), the lower lid is shallow (tapers ≤ 3 rows below the widest row), the inner corner sits low; the iris is an upright oval whose top hides under the lash and whose bottom rests on the lower lid; upper lash 2 px line colour; iris in the hair colour (or shade) with a shade crescent and 1–2 white highlight pixels; pupil ≤ 2 px wide so no allow box is needed; lower lid a 1–3 px shade mark | iris all line colour; full outline round the eye |
| Nose, mouth | nose 1–2 px shade; mouth ≈ 5 % of head height (5 px at a 100-px head, 2–3 px at 40), open mouth = line rim + shade inside | nostrils, lips; a 1–3 px dot mouth on a big head |
| Cheeks | a 2–4 px hatch of the accent (diagonal 1-px strokes) keeps appeal at no colour cost | an isolated dark dot (reads as dirt or a mole); a soft oval blush tone (a new colour) |
| Ear | must read as an ear at 1×: a filled skin shape with a **continuous** C-shaped shade groove (10+ px) set inside a 1–2 px skin rim, not dots; a line on a dark-hair edge is invisible (dark on dark), so the groove, not an outline, makes the ear; top on the brow/eye line, bottom on the nose base, front edge on the jaw's back vertical; hair frames it above and behind (bring the temple hairline down to its top-front corner); a short tragus mark at the front (skin on skin needs it) and one 2–3 px shade mark inside (drop it when the ear is under 10 px wide); the jaw line stops at it | an outlined ring; skin or a wide shade plane behind it; the jaw line running through it |
| Neck | a cylinder under the ear, 0.36–0.46 × the skull width without hair; a 2–4 px shade band under the jaw | a big flat shade plane from ear to collar; a lit neck with no jaw shadow (the head floats) |
| Hair | 2 tones as masses; a 1-px strand line every 6–10 px from the parting; highlight as broken 1-px strokes along the skull | many strand lines; a third dark tone; line-colour fill |
| Clothes | flat colour + one shade; texture as a sparse pattern of the shade colour (knit, check) | gradients, dithering across the whole area |

## Where a line goes

Decide per boundary, by value contrast: hair on sky or sea, ear in hair, ponytail on coat → no line (the values already separate). Face on neck, neck on scarf, scarf on coat, coat on background → line. Write the table in the plan before drawing.

## Dark costumes

If the budget makes the shade double as a dark costume colour, the costume gets lighter (accept it and say so). If the costume's darkness is part of the design, spend a 7th colour on it and record why. Never fill a costume in line colour, and never cover it with a line-colour weave. A sparse line-colour check is allowed only in a narrow band of cast shade (under the scarf).

## Light

One light per shot, as decided with the framing (one light per picture). Pixel shade shapes follow it: overcast top light → shade under the bangs, under the jaw, inside the ear, under the scarf; nothing else. Shade is a **shape on the plane that faces away from the light** (a 2–4 px band on the neck under the jaw, width measured perpendicular to the jaw, not straight down, a 2–3 px band following the bang tips), never a 1-px shade-colour rim along an outline: a rim reads as backlight (a blind reviewer said 「逆光に見える」, "looks backlit"). A "lighting pass" after the pixels are drawn may only move these shapes, never add a new tone.

## Common mistakes

| Mistake | Fix |
|---|---|
| Downscaled SVG shipped as pixels | redraw by hand on the underlay |
| Black blob where a small dark object was | hair/shade colour + highlight |
| Ring ear floating on the cheek | filled skin shape framed by hair, face skill's ear position |
| 3 skin tones + blush + mole | flat skin, shade from the scene colour |
| Lighting pass adds a neck plane | one narrow band under the jaw |
| Flat lash over a deep bowl (the eye reads as a semicircle); a square iris fully visible below a flat lash | almond lid, oval iris tucked under the lash (a client said the right eye's shape looked wrong: 「右目の形が変」) |
| More pixels to make a part read | redesign the shape at the same size |
| Fewer colours but the face went empty (a reduced version lost a blind A/B to the fuller one, 7 vs 9) | the budget removes tones, not information: keep the jaw shadow, the ear's helix line, a readable nose and the cheek hatch |
| One dithered band (collar) in an otherwise flat picture | no dithering, or the same texture used consistently |

## Sources

『都市伝説解体センター』 developer interview, Game*Spark 2024-08-06 (colour/resolution quotes) and in-game screenshots there, studied for grammar only; measured: a portrait uses ~4 colours (line #05263f-like navy, scene mid blue, paper skin, white) + red accent, ears framed by hair with one mid-tone mark. Thresholds (3×3 mass, 0.9 closure, colour budgets) are inferred starting values.
