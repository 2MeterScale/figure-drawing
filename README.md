# figure-drawing

Agent skills (for Claude Code and compatible agents) for drawing human characters as hand-written SVG: model sheets, turnarounds, busts and faces, and the pixel-art versions of them. Each skill is a short rulebook with measurable checks, plus small Python tools that verify the rules (mannequin projection, 3/4 face generator, pixel-art checker).

## Install

```sh
git clone <this repo> figure-drawing
cp -R figure-drawing/skills/* ~/.claude/skills/
```

Each folder under `skills/` is one skill and is loaded by its `description:` line.

## Skills

- `figure-drawing` - entry point: the order of work, the shared rules, and where every number comes from (`SOURCES.md`).
- `figure-drawing-gesture` - pose first: contrapposto, tilts, rhythm lines, asymmetry; measured in the final silhouette.
- `figure-drawing-construction` - proportions, torso, limbs, hands and feet built as solids with landmarks.
- `figure-drawing-turnaround` - one 3D mannequin projected into every view (`mannequin.py`, example model JSON).
- `figure-drawing-face` - a hidden scaffold plus a designed 3/4 head of few deliberate shapes (`face34.py`).
- `figure-drawing-cloth-hair` - clothes, scarves, skirts and hair: gravity, wind, fold types.
- `figure-drawing-line` - ink weights, tapering, tangents and Bezier handle rules.
- `figure-drawing-pixel` - redrawing (not downscaling) a figure as pixel art with a colour budget (`pixelcheck.py`).
- `figure-drawing-review` - render, zoom, score with blind judges, and fix before showing anything.

## How they fit

Start with `figure-drawing`, which routes to the rest. Typical order: gesture, then construction, then turnaround (which projects the pose to all views), then face and cloth-hair, then line. `figure-drawing-pixel` is a separate branch for pixel output. `figure-drawing-review` runs before anything is shown or compared. Tests: `python3 -m pytest` inside a skill folder (face, pixel and turnaround have tests).

Many numbers are marked **inference**: starting values chosen by the authors, not published measurements. See `skills/figure-drawing/SOURCES.md` and `THIRD_PARTY.md`.

## License

MIT, see `LICENSE`. Outside sources are credited in `THIRD_PARTY.md`.

---

## 日本語

SVG で人物キャラクター（設定画、三面図、バストアップ、顔、ドット絵版）を手書きで描くためのエージェント用スキル集です。各スキルは測れる確認項目つきの短い手引きで、確認用の小さな Python ツール（マネキンの投影、3/4 顔の生成、ドット絵の検査）が付きます。

導入: `skills/` の中身を `~/.claude/skills/` へコピーします。入口は `figure-drawing` です。数値のうち **inference** と書かれたものは公表値ではなく、作者が決めた出発点です。出典は `skills/figure-drawing/SOURCES.md` と `THIRD_PARTY.md` にあります。ライセンスは MIT です。
