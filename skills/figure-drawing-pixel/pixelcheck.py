"""pixelcheck: measurable rules for a pixel-art character sprite (text grid).

Rules (see SKILL.md): the darkest colour is a line, never a filled mass;
a character in one shot uses a small colour budget; the outline is broken
where value contrast already separates the shape.

Usage: python3 -I pixelcheck.py SPRITE.txt --palette palette.json
       [--max-colours 6] [--allow x,y,w,h ...]
"""
import argparse
import json
import re
import sys
from pathlib import Path

TRANSPARENT = "."
BLOCK = 3            # a solid BLOCK x BLOCK square of line colour is a mass
CLOSED_MAX = 0.9     # share of silhouette edge drawn in line colour
DEFAULT_MAX_COLOURS = 6
MAX_SHOWN = 8         # mass positions listed in a report
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
REC709 = (0.2126, 0.7152, 0.0722)


def load_palette(text):
    """Parse palette JSON {letter: '#rrggbb'}; raise ValueError on anything else."""
    data = json.loads(text)
    if not isinstance(data, dict) or not data:
        raise ValueError("palette must be a non-empty JSON object")
    for key, value in data.items():
        if len(key) != 1 or key == TRANSPARENT:
            raise ValueError(f"palette key {key!r} must be one letter other than {TRANSPARENT!r}")
        if not isinstance(value, str) or not HEX.match(value):
            raise ValueError(f"palette colour {value!r} for {key!r} is not #rrggbb")
    return dict(data)


def parse_grid(text, palette):
    """Return the sprite as a tuple of equal-width rows; raise on bad input."""
    lines = text.splitlines()
    while lines and not lines[0].strip():
        lines = lines[1:]
    while lines and not lines[-1].strip():
        lines = lines[:-1]
    rows = tuple(lines)
    if not rows:
        raise ValueError("empty sprite")
    widths = {len(r) for r in rows}
    if len(widths) != 1:
        raise ValueError(f"rows have different widths: {sorted(widths)}")
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != TRANSPARENT and ch not in palette:
                raise ValueError(f"letter {ch!r} at ({x},{y}) is not in the palette")
    if all(ch == TRANSPARENT for row in rows for ch in row):
        raise ValueError("sprite has no opaque pixels")
    return rows


def luminance(hex_colour):
    r, g, b = (int(hex_colour[i:i + 2], 16) for i in (1, 3, 5))
    return REC709[0] * r + REC709[1] * g + REC709[2] * b


def darkest_letter(palette):
    """The palette's darkest letter (ties broken by letter, so the result is stable)."""
    return min(sorted(palette), key=lambda k: luminance(palette[k]))


def _inside(x, y, boxes):
    """True when the whole BLOCK x BLOCK square at (x, y) lies inside one box."""
    return any(bx <= x and x + BLOCK <= bx + bw and by <= y and y + BLOCK <= by + bh
               for bx, by, bw, bh in boxes)


def dark_blocks(rows, line, allow=()):
    """Top-left corners of solid BLOCK x BLOCK squares of the line letter."""
    hits = []
    for y in range(len(rows) - BLOCK + 1):
        for x in range(len(rows[0]) - BLOCK + 1):
            square = all(rows[y + j][x + i] == line for j in range(BLOCK) for i in range(BLOCK))
            if square and not _inside(x, y, allow):
                hits.append((x, y))
    return hits


def colour_count(rows):
    return len({ch for row in rows for ch in row if ch != TRANSPARENT})


def _is_edge(rows, x, y):
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nx, ny = x + dx, y + dy
        if not (0 <= ny < len(rows) and 0 <= nx < len(rows[0])) or rows[ny][nx] == TRANSPARENT:
            return True
    return False


def closure_ratio(rows, line):
    """Share of silhouette edge pixels drawn in the line letter (1.0 = fully closed)."""
    edges = [rows[y][x] for y in range(len(rows)) for x in range(len(rows[0]))
             if rows[y][x] != TRANSPARENT and _is_edge(rows, x, y)]
    if not edges:
        return 0.0
    return sum(ch == line for ch in edges) / len(edges)


def check(rows, palette, max_colours=DEFAULT_MAX_COLOURS, allow=()):
    """Return a list of human-readable problems (empty = clean)."""
    line = darkest_letter(palette)
    problems = []
    blocks = dark_blocks(rows, line, allow)
    if blocks:
        shown = ", ".join(f"({x},{y})" for x, y in blocks[:MAX_SHOWN])
        problems.append(f"dark mass: {len(blocks)} solid {BLOCK}x{BLOCK} of line colour {line!r} at {shown}")
    count = colour_count(rows)
    if count > max_colours:
        problems.append(f"colours: {count} used, budget {max_colours}")
    ratio = closure_ratio(rows, line)
    if ratio > CLOSED_MAX:
        problems.append(f"outline closed: {ratio:.2f} of the silhouette edge is line colour (max {CLOSED_MAX})")
    return problems


def _box(text):
    parts = [int(p) for p in text.split(",")]
    if len(parts) != 4 or parts[2] <= 0 or parts[3] <= 0:
        raise argparse.ArgumentTypeError("--allow takes x,y,w,h with w, h > 0")
    return tuple(parts)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sprite")
    ap.add_argument("--palette", required=True)
    ap.add_argument("--max-colours", type=int, default=DEFAULT_MAX_COLOURS)
    ap.add_argument("--allow", type=_box, action="append", default=[],
                    help="x,y,w,h box where dark masses are allowed (pupils)")
    args = ap.parse_args(argv)
    try:
        palette = load_palette(Path(args.palette).read_text())
        rows = parse_grid(Path(args.sprite).read_text(), palette)
    except (OSError, ValueError) as err:
        print(f"error: {err}", file=sys.stderr)
        return 2
    problems = check(rows, palette, args.max_colours, args.allow)
    for p in problems:
        print(p)
    if not problems:
        print("ok")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
