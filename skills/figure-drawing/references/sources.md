# Where the figure-drawing numbers come from

Read 2026-11-11/12. Every source below is a published book, page or paper; none is bundled. "via method" and "search" mark which sources were found by reading about drawing method versus searching for existing drawing skills (the research notes behind them are not shipped).

Anything marked **inference** in a skill is a starting value chosen here, not a measured or published number.

## Borrowed skill (MIT)

**MengTo/Skills**, `agent-skills/illustration/illustration-line-interior` (SKILL.md: Characters, Failure modes, Workflow, Verify) and its `references/craft.md`. MIT License, Copyright (c) 2026 Meng To. https://github.com/MengTo/Skills

Ideas and rules restated (no code copied, no scripts run):
- the hand construction order
- the finger rules
- hand size about the face
- the handedness table and the 3D thumb rule (t = f × p for the right hand, t = p × f for the left)
- shin enters the shoe above the heel; heads have a neck; no tangents
- legs taper
- bolt-upright symmetry reads as clip art
- the render, contact sheet, 8x zoom and 5-criterion 0/1/2 critique loop (adapted here to 6 criteria, bar 10/12)
- two judges, take the lower score
- compare versions with one judge in random order

## Books and primary texts (via method)

**Loomis, *Figure Drawing for All It's Worth* (1943) [L]** (OCR):
- p.26: male eighths; knees just above the lower quarter; front/side/back comparison
- p.27: the female landmarks (two heads at the widest point, waist one head, nipples lower, wrists even with the crotch, navel below the waistline, elbow above the navel)
- p.28: head-count standards
- p.54: female mannikin (hip bones to the navel line, smaller rib cage, wider pelvis)
- pp.136-139: rhythm lines, heavy lines last

**Hampton, *Figure Drawing: Design and Invention* [H]:**
- pp.8-25: 8 parts; straight, C and S lines used asymmetrically; sphere, egg and oval masses; work down through the weight-bearing leg; measuring first stiffens poses
- pp.26-27: head landmarks by halving and thirds, consistent in any perspective
- p.37: T overlap

**Stanchfield, *Gesture Drawing for Animation* [S]:**
- p.99: straight against curve
- pp.45-46: overlap and tangents

**Bridgman:** the 7 fold types (publisher listing and swintonsart summary, via method). The mapping of folds to the coat and scarf is inference.

## Web sources (via method)

- **Proko:** Loomis idealistic proportions (nipples 1 head below the chin, navel 2, crotch 3; shoulders 2⅓, hips 1.5) and Richer's average figure (7.5 heads, midpoint at the pubic bone, female shoulders 1⅔ H, hips 1.5 H, foot a bit longer than the head).
- **lifedrawing.academy:** neck pit on the vertical through the supporting foot; supporting leg never vertical; shoulders and pelvis inclined opposite; fingertips at mid-thigh.
- **Wikipedia, "Contrapposto":** higher hip with the lower shoulder.
- **islandclass.org turnaround procedure:** front first; guides across the page; side view touching the same lines; back from the flipped front.
- **talvanes and scomofo (search):** side-specific details stay on their side; side map table.
- **Hertzmann (2021), line thickness:** silhouette thicker; undersides thicker; smaller and farther forms thinner; free ends taper, occluded ends do not; uniform tapering looks awkward. Qualitative only; the px values in figure-drawing-line are **inference**.
- **Bezier rules:** scannerlicker (anchors at extrema), deke (handles about ⅓), CorelDRAW tip (handles never cross). C1 from collinear handles is standard geometry.
- **Papers:**
  - Chat2SVG: plan template, then visual rectification; two iterations typically sufficient.
  - SketchAgent: planning lifted Top-1 from 0.14 to 0.23.
  - IntroSVG: gains through round 3.
  - Sorted: imprecise critique is the main bottleneck.
- **US Copyright Office Circular 14:** adaptation right; the basis of "trace only your own underdrawings".

## Capcom 「あやしい美術解剖図」 (14 public pages, 2017)

Read via the Internet Archive snapshot of game.capcom.com/cfn/sfv/column/131606, the same page also feeds the pixel-motion family's notes. Points used:
- the waist cross-section is a rectangle with cut corners
- the ankle is not thin
- the elbow at the waist, the wrist at the crotch
- the shoulders rise above the chin only when the head drops, the arm lifts or the shoulder comes forward

## Face stylisation (searched 2026-11-12, after a reviewer found the first faces read as realism forced into SVG)

- **21-draw, "Stylizing a character's face" (Randy Bishop):** stylisation = simplification + exaggeration; features as storytelling tools. https://www.21-draw.com/stylizing-a-characters-face/
- **Blender Studio, "Sprite Fright: the illusion of simplicity":** "Simplexity"; no fragile or thin elements; one highlight in the eyes; "go for complex shapes that appear simple".
- **animeoutline, female 3/4 face:** eyes below the head's halfway point; far eye, brow and lip compressed; ear about a quarter of the face tall, between eye-top and nose base; nose halfway from eye-top to chin.
- **Wikipedia "Bijinga"; The Collector, "Ukiyo-e prints of beautiful women":** bijin-ga stylised, likeness secondary. Utamaro's heads grew larger, necks slimmer and mouths smaller over his career.
- **ja.wikipedia 「引目鉤鼻」:** the eye as one thin ink line; the nose a short く; the mouth a small red dot; Heian and Kamakura yamato-e.
- **slynyrd Pixelblog 29:** anime faces in pixels via "simplification through abstraction"; an almost non-existent nose from the front; hair as flow lines, then a single-colour blob.

**Inference:** every count and ratio in figure-drawing-face is a starting value chosen here. None of it is published. That includes the 12-mark budget, the eye ratios (3:1, iris 0.45-0.55, far eye 0.55-0.7), the lower face 0.8-0.95, the neck width, the hair standing 0.05-0.1 H off the skull, and the 24 px cut rule.

## Unsourced or weak

- No primary studio model-sheet rulebook (Disney, Ghibli, anime 設定画) was found.
- Vilppu was not read.
- Loomis's 8½ and 9 heads are OCR-only.
- Degree ranges are **inference** tuned to look natural:
  - contrapposto tilts 4-8° and 3-6°
  - free toe 15-25°
  - shoulder slope 15-25°
  - coat flare 5-10°
  - scarf tip ≤ 70°
- The scaling rule for other head counts ((N − 1)/7) and every value in `example-figure.json` are **inference**.
- Hand width 0.4 × length is **inference**.
- The outer calf peaking higher and the inner ankle bone sitting higher come from standard anatomy, not from a fetched source.
- The silhouette test is common practice, not from a primary source.
- No paper drives SVG figures from joint coordinates. The mannequin step is **inference** (method §5).
- Harunobu-specific face descriptions were found only on dealer and gallery pages ("simply drawn oval faces", "doll-like"). They were not used as rules.

## Pixel grammar (figure-drawing-pixel), read 2026-11-12

- 『都市伝説解体センター』 (墓場文庫 / 集英社ゲームズ), developer interview: Game*Spark 2024-08-06, https://www.gamespark.jp/article/2024/08/06/143892.html . Quotes: 「ドット絵は色数を絞れば絞るほど強くなる」「解像度も低ければ低いほど強い」「絞った色数で表現できる範囲と低解像度のラインぎりぎり」.
- In-game screenshots on that page, studied for grammar only (not traced, palette not copied). Measured by quantising portrait crops: ~4 character colours (dark navy line, scene mid blue as the only shade, flat paper skin, white) + a red accent; darkest colour only as 1-2 px lines and lashes; ears filled skin framed by hair with one mid-tone mark; portrait head about 40 % of frame height.
- Thresholds in pixelcheck.py (3x3 mass, 0.9 closure, 6/5 colour budgets) are **inference**.
