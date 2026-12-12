---
name: figure-drawing-construction
description: "Use when building or fixing the body of a drawn human figure (proportions, torso, limbs, hands, feet) in SVG, or when limbs are constant-width tubes with no elbows, knees, wrists or ankles, hands are paddles (しゃもじ) with no wrist or thumb, boots are flat planks, shoulders or sleeve caps are bumpy, or a torso or coat is a rectangle with level shoulders. 人体の比率、胴、手足、手、足を組む時。手足が筒、手がしゃもじ、靴が板、肩や袖山がぼこぼこ、胴やコートが箱の時。"
license: MIT
compatibility: "Needs Python 3 (standard library only) to run the checking scripts; an SVG renderer (rsvg-convert, resvg, a headless browser) for the review loop. Works in any agent that reads Agent Skills."
metadata:
  family: figure-drawing
  version: "1.0"
---

# Figure drawing: construction

## Overview

**Masses first, then tapered limbs between real joints.** The baseline (a first attempt made without this skill) drew outlines with no forms under them, which gave tube limbs, paddle hands, wedge feet and a box torso.

## Proportions (female)

Values are in heads down from the crown, on an 8-head figure.

| Landmark | Value | Source |
|---|---|---|
| Nipples | 2 (female slightly lower) | Loomis p.27, Proko |
| Navel | 3; female navel below the waistline | Proko, Loomis p.27 |
| Crotch | 4, the midpoint | Proko, Richer |
| Wrist | level with the crotch | Loomis p.27 |
| Elbow | above the navel, at the waist | Loomis p.27, Capcom |
| Fingertips | mid-thigh | lifedrawing.academy |
| Knee | just above the lower quarter | Loomis p.26 |
| Widths | shoulders 1⅔ H, hips 1.5 H | Richer |
| Foot | a bit longer than the head | Richer |

**Other head counts N (inference).** The head stays 1 H. Multiply every distance below the chin by (N − 1)/7, and the widths too.

At 6.5 heads (`scripts/example-figure.json` in figure-drawing-turnaround, heights from the sole): nipples 4.71, navel 3.93, crotch 3.14, knees 1.70; shoulders 1.4 H wide, hips 1.27 H.

## Masses

- **Head:** sphere plus jaw.
- **Rib cage:** an upright egg, narrow end to the neck. **Pelvis:** an oval lying on its side (Hampton).
- **Female:** smaller rib cage, wider and deeper pelvis, hip bones up to the navel line (Loomis p.54).
- **Waist:** the gap between the masses, a rectangle with cut corners (Capcom).
- **Shoulders:** neck base to shoulder point slopes down 15-25° (inference). Shoulders rise above the chin only if the head drops, an arm lifts or the shoulder comes forward (Capcom).
- **Sleeve caps grow out of the shoulder slope.** Start the arm loft inside the coat, below its shoulder surface. Check: no arm point rises > 0.03 H above the coat's shoulder line at that x; the outline from neck to elbow has one convex turn (the shoulder point), never a second bump.
- **Clothes** drape over these masses. A coat is never a rectangle.

## Limbs

Half-widths in H, starting values from the example.

| Segment | Top | Widest | Bottom |
|---|---|---|---|
| Upper arm | 0.14 | top | elbow 0.10 |
| Forearm | 0.12 | ⅓ down | wrist 0.08 |
| Thigh | 0.29 | top | knee 0.15 |
| Shin | 0.16 | calf ⅓ down, 0.17 | ankle 0.085 (not thin: Capcom) |

- Every elbow, knee, wrist and ankle shows in the contour as a narrowing, a bump or a turn.
- Bulges on opposite sides sit at different heights; the outer calf is higher than the inner (standard anatomy).

## Hands (rules from MengTo, MIT)

- **Size:** 0.7-0.8 H long (wrist at crotch, fingertips at mid-thigh); about 0.4 × length wide (inference).
- **Build order:** cuff → tapered forearm → wrist narrower than the hand → palm → fingers → thumb.
- **Fingers:** taper, grouped, never a rake. The middle finger is longest; the little finger is shortest and sits lower.
- **Write before drawing:** LEFT or RIGHT, PALM or BACK, and finger direction.

**Designed hand at figure scale (head < 120 px): a mitten with a thumb.** Three convex pieces in the hand's own plane, extruded ±0.035-0.045 H and projected; their union keeps the notch.

| Piece | Shape (u along the hand from the wrist, H) | Check |
|---|---|---|
| Palm | widens from the wrist to the knuckles at u ≈ 0.37 | wrist width ≤ 0.7 × knuckle width (0.15 vs 0.24) |
| Fingers | one mitten, u 0.34-0.68, rounded tip | width at 0.9 of the hand length 0.5-0.7 × knuckles; length ≈ half the hand |
| Thumb | its own lobe from the wrist side, tip at u ≈ 0.45 | a notch ≥ 0.04 H deep between thumb and fingers |

Width ≈ 0.32 × length. The relaxed fingers curl toward the palm; the palm faces the thigh, turned a little back, so the front view shows some of the back of the hand. One interior line at most: the thumb crease.

| Hand | Side shown | Thumb, fingers pointing up |
|---|---|---|
| Right | back | left |
| Right | palm | right |
| Left | back | right |
| Left | palm | left |

In 3D (f = finger direction, p = palm normal): the right thumb is f × p, the left is p × f.

## Feet

- **Length** 0.95-1.05 H.
- **Side view:** heel, arch, ball, toes. Never a wedge. The shin enters above the heel (MengTo).
- **Front view:** a trapezoid widening to the toes. The inner ankle bone sits higher than the outer.

**Boot (side profile in u along the foot, y up, H).** Build it as four convex pieces extruded across the foot, so the arch stays concave:

| Piece | Shape | Check |
|---|---|---|
| Heel | block 0.07-0.10 H tall, back edge slanted | visible step under the heel |
| Ball and toe | on the ground from u ≈ 0.58, rounded toe 0.06-0.12 H tall | toe never a sharp wedge |
| Instep | rises from the toe to the ankle | slope 25-40° (example 33°) |
| Shaft | narrower at the ankle (0.08) than at the top (0.105) | sides not parallel |

**Arch check:** in the profile view the sole leaves the ground between heel and ball by ≥ 0.03 H. Half-widths: heel 0.068, ball 0.10, toe 0.065.

## Common mistakes

| Mistake | Fix |
|---|---|
| Constant-width tubes | taper table; show each joint |
| Paddle hand (しゃもじ): no wrist, no thumb | palm, fingers, thumb pieces; wrist ≤ 0.7 × knuckles; thumb notch ≥ 0.04 H |
| Plank or wedge boot | heel block, arch gap ≥ 0.03 H, instep 25-40°, shaft narrower at the ankle |
| Bumpy shoulders, sleeve caps poking up | arm loft starts under the coat's shoulder slope |
| Box torso or coat | egg + waist + oval; sloped shoulders |
| No neck | ≥ 0.15 H of neck unless a scarf crosses the jaw |
