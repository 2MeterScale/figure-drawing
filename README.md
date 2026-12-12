# figure-drawing

Agent skills (Agent Skills format; works in Claude Code, Codex CLI, Gemini CLI, OpenCode, Copilot and other agents that read SKILL.md) for drawing human characters as hand-written SVG: model sheets, turnarounds, busts and faces, and the pixel-art versions of them. Each skill is a short rulebook with measurable checks, plus small Python tools that verify the rules (mannequin projection, 3/4 face generator, pixel-art checker).

## Install

Each folder under `skills/` is one skill (a `SKILL.md`). Install all nine side by side in one skills directory, because the skills point to each other by name. Keep the real files in one place and link to them.

Tested in Claude Code. The other tools in this table read the same format; their paths were checked against each tool's docs, not run.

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

## Questions and answers

**Who is it for?**
Someone who has an AI agent draw human characters as hand-written SVG (a model sheet, a turnaround, a full figure, a bust or a face) and wants a figure with weight and a readable silhouette, not a stiff, mirror-symmetric one. A pixel-art version is covered too.

**What do I need first, and what does it cost?**
A tool that reads SKILL.md. Tested in Claude Code; other tools in the table are format-supported (paths checked against their docs). Python 3, standard library only, for the checking scripts. To render SVG for the review loop: `rsvg-convert`, `resvg` or a headless browser. No paid service besides the agent tool you already use. MIT-licensed. Many numbers are marked **inference**: starting values, not published measurements.

**How is it different from nearby tools?**
- MengTo/Skills has illustration skills, one per style, for hand-written SVG spot illustrations (flat, outlined cartoon, halftone, one-line and others). figure-drawing is about one subject, the human character, with checks: a 3D mannequin projected into every view (`mannequin.py`), a 3/4 face generator (`face34.py`), a pixel-art checker (`pixelcheck.py`).
- MengTo/Skills `character-turnaround-sheet` makes turnaround pictures with image models, as input for image-to-3D tools. figure-drawing writes the drawing itself as SVG code.

**What does a session look like?**
You ask for a character model sheet in SVG. The agent writes a text plan (heads tall, which leg carries weight, asymmetric details), poses the figure, projects one mannequin into the views, draws the face and cloth, then renders, zooms and scores. Each fix changes one thing and is kept only if the score rises.

## License

MIT, see `LICENSE`. Outside sources are credited in `THIRD_PARTY.md`.

---

## 日本語

SVG で人物キャラクター（設定画、三面図、バストアップ、顔、ドット絵版）を手書きで描くためのエージェント用スキル集です。各スキルは測れる確認項目つきの短い手引きで、確認用の小さな Python ツール（マネキンの投影、3/4 顔の生成、ドット絵の検査）が付きます。

導入: `skills/` の中身を、使う道具のスキル置き場（Claude Code は `~/.claude/skills/`、Codex や Gemini CLI などは `~/.agents/skills/`。上の表）へ、九つ全部を並べて置きます（リンク可）。入口は `figure-drawing` です。数値のうち **inference** と書かれたものは公表値ではなく、作者が決めた出発点です。出典は `skills/figure-drawing/references/sources.md` と `THIRD_PARTY.md` にあります。ライセンスは MIT です。

### よくある質問

- **誰のため?** AI エージェントに、人物キャラクター（設定画、三面図、全身、バストアップ、顔）を SVG で手描きさせたい人。ドット絵版も扱います。
- **要る物、お金は?** スキルを読む道具（Claude Code で試しています。Install の表の他の道具は、形式は対応で、置き場は各道具の文書で確かめました（動かしてはいません）。）、確認スクリプト用の Python 3（標準ライブラリのみ）、SVG を画像にする `rsvg-convert`、`resvg` またはヘッドレスブラウザ。使っているエージェント自体の料金のほかに、有料のサービスは出てきません。MIT ライセンス。数値のうち **inference** は、公表値ではなく出発点です。
- **似た物との違い:** MengTo/Skills のイラスト用スキルは、画風ごとの SVG の一枚絵です。同じ倉の `character-turnaround-sheet` は、画像生成モデルで三面図の絵を作り、画像から 3D を作る道具に渡します。figure-drawing は人物に絞り、SVG のコードそのものを描き、3D のマネキンから各面を投影し、ドット絵を検査します。
- **例:** 設定画を頼むと、計画（頭身、軸足、左右非対称の部分）を文で書き、ポーズ、投影、顔、服と髪を作り、描画、拡大、採点を一つずつ直しながら繰り返します。
