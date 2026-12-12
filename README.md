# figure-drawing

Agent skills (Agent Skills format; works in Claude Code, Codex CLI, Gemini CLI, OpenCode, Copilot and other agents that read SKILL.md) for drawing human characters as hand-written SVG: model sheets, turnarounds, busts and faces, and the pixel-art versions of them. Each skill is a short rulebook with measurable checks, plus small Python tools that verify the rules (mannequin projection, 3/4 face generator, pixel-art checker).

## Install

Each folder under `skills/` is one skill (a `SKILL.md`). Install all nine side by side in one skills directory, because the skills point to each other by name. Keep the real files in one place and link to them.

| Harness | Project | User |
|---|---|---|
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |
| Codex CLI | `.agents/skills/` | `~/.agents/skills/` |
| Gemini CLI | `.gemini/skills/` or `.agents/skills/` | `~/.gemini/skills/` or `~/.agents/skills/` |
| OpenCode, Goose | `.agents/skills/` (also `.claude/skills/`) | `~/.agents/skills/` |
| VS Code / Copilot | `.github/skills/` | `~/.copilot/skills/` |

```sh
git clone https://github.com/2MeterScale/figure-drawing
ln -s "$PWD"/figure-drawing/skills/* ~/.claude/skills/    # or the directory of your harness
```

If your harness has no skills, add one line to its always-on file (AGENTS.md or equivalent): "for drawing a character in SVG, read `skills/figure-drawing/SKILL.md` first". Tool-by-tool differences: `skills/figure-drawing/references/harnesses.md`.

Needs Python 3 (standard library only) for the scripts. For rendering SVG in the review loop: `rsvg-convert`, `resvg` or a headless browser.

## Skills

- `figure-drawing` - entry point: the order of work, the shared rules, and where every number comes from (`references/sources.md`).
- `figure-drawing-gesture` - pose first: contrapposto, tilts, rhythm lines, asymmetry; measured in the final silhouette.
- `figure-drawing-construction` - proportions, torso, limbs, hands and feet built as solids with landmarks.
- `figure-drawing-turnaround` - one 3D mannequin projected into every view (`scripts/mannequin.py`, example model JSON).
- `figure-drawing-face` - a hidden scaffold plus a designed 3/4 head of few deliberate shapes (`scripts/face34.py`).
- `figure-drawing-cloth-hair` - clothes, scarves, skirts and hair: gravity, wind, fold types.
- `figure-drawing-line` - ink weights, tapering, tangents and Bezier handle rules.
- `figure-drawing-pixel` - redrawing (not downscaling) a figure as pixel art with a colour budget (`scripts/pixelcheck.py`).
- `figure-drawing-review` - render, zoom, score with blind judges, and fix before showing anything.

## How they fit

Start with `figure-drawing`, which routes to the rest. Typical order: gesture, then construction, then turnaround (which projects the pose to all views), then face and cloth-hair, then line. `figure-drawing-pixel` is a separate branch for pixel output. `figure-drawing-review` runs before anything is shown or compared. Tests: `python3 -I -m unittest discover -s scripts` inside a skill folder (face, pixel and turnaround have tests).

Many numbers are marked **inference**: starting values chosen by the authors, not published measurements. See `skills/figure-drawing/references/sources.md` and `THIRD_PARTY.md`.

## License

MIT, see `LICENSE`. Outside sources are credited in `THIRD_PARTY.md`.

---

## 日本語

SVG で人物キャラクター（設定画、三面図、バストアップ、顔、ドット絵版）を手書きで描くためのエージェント用スキル集です。各スキルは測れる確認項目つきの短い手引きで、確認用の小さな Python ツール（マネキンの投影、3/4 顔の生成、ドット絵の検査）が付きます。

導入: `skills/` の中身を、使う道具のスキル置き場（Claude Code は `~/.claude/skills/`、Codex や Gemini CLI などは `~/.agents/skills/`。上の表）へ、九つ全部を並べて置きます（リンク可）。入口は `figure-drawing` です。数値のうち **inference** と書かれたものは公表値ではなく、作者が決めた出発点です。出典は `skills/figure-drawing/references/sources.md` と `THIRD_PARTY.md` にあります。ライセンスは MIT です。
