"""Tests for pixelcheck.py: the measurable rules of a pixel-art character.

Run in this folder:  python3 -I -m unittest -v
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import pixelcheck  # noqa: E402

PALETTE = {"o": "#1e2238", "C": "#3a4d75", "k": "#e8c3a5", "f": "#eef0ee", "v": "#d9482b"}


def grid(text):
    return pixelcheck.parse_grid(text, PALETTE)


class ParseTests(unittest.TestCase):
    def test_rejects_rows_of_different_width(self):
        with self.assertRaises(ValueError):
            grid("ooo\noo\n")

    def test_rejects_letter_missing_from_palette(self):
        with self.assertRaises(ValueError):
            grid("oZo\n")

    def test_ignores_blank_lines_around_the_grid(self):
        self.assertEqual(grid("\n\nok.\n\n"), ("ok.",))


class DarkestTests(unittest.TestCase):
    def test_darkest_letter_is_lowest_luminance(self):
        self.assertEqual(pixelcheck.darkest_letter(PALETTE), "o")


class DarkBlockTests(unittest.TestCase):
    def test_finds_a_filled_3x3_block_of_the_line_colour(self):
        g = grid("kkkkk\nkoook\nkoook\nkoook\nkkkkk\n")
        self.assertEqual(pixelcheck.dark_blocks(g, "o"), [(1, 1)])

    def test_a_two_pixel_thick_line_is_not_a_block(self):
        g = grid("kkkkkk\noooooo\noooooo\nkkkkkk\n")
        self.assertEqual(pixelcheck.dark_blocks(g, "o"), [])

    def test_blocks_inside_an_allowed_box_are_ignored(self):
        g = grid("kkkkk\nkoook\nkoook\nkoook\nkkkkk\n")
        self.assertEqual(pixelcheck.dark_blocks(g, "o", allow=[(0, 0, 5, 5)]), [])


class ColourTests(unittest.TestCase):
    def test_counts_opaque_letters_only(self):
        self.assertEqual(pixelcheck.colour_count(grid("..ok\nkCf.\n")), 4)


class ClosureTests(unittest.TestCase):
    def test_fully_outlined_shape_is_closed(self):
        g = grid(".....\n.ooo.\n.oko.\n.ooo.\n.....\n")
        self.assertEqual(pixelcheck.closure_ratio(g, "o"), 1.0)

    def test_outline_with_open_side_is_below_one(self):
        g = grid(".....\n.ooo.\n.okk.\n.ooo.\n.....\n")
        self.assertLess(pixelcheck.closure_ratio(g, "o"), 1.0)


class CheckTests(unittest.TestCase):
    def test_clean_sprite_has_no_problems(self):
        g = grid(".....\n.ook.\n.kCf.\n.kkv.\n.....\n")
        self.assertEqual(pixelcheck.check(g, PALETTE, max_colours=6), [])

    def test_reports_every_rule_broken(self):
        g = grid(".......\n.ooooo.\n.ooooo.\n.ooooo.\n.kCfvo.\n.ooooo.\n.......\n")
        problems = pixelcheck.check(g, PALETTE, max_colours=3)
        text = " ".join(problems)
        self.assertIn("dark mass", text)
        self.assertIn("colours", text)
        self.assertIn("outline closed", text)

    def test_cli_exits_1_and_names_the_problem(self):
        with tempfile.TemporaryDirectory() as tmp:
            sprite = Path(tmp) / "s.txt"
            sprite.write_text("kkkkk\nkoook\nkoook\nkoook\nkkkkk\n")
            pal = Path(tmp) / "p.json"
            pal.write_text(json.dumps(PALETTE))
            run = subprocess.run(
                [sys.executable, "-I", str(HERE / "pixelcheck.py"), str(sprite), "--palette", str(pal)],
                capture_output=True, text=True)
        self.assertEqual(run.returncode, 1)
        self.assertIn("dark mass", run.stdout)


class ReviewFixTests(unittest.TestCase):
    def test_malformed_palette_hex_is_rejected(self):
        for bad in ({"a": "#fff"}, {"a": "red"}, {"a": None}, {"ab": "#000000"}, ["#000000"]):
            with self.assertRaises(ValueError):
                pixelcheck.load_palette(json.dumps(bad))

    def test_sprite_without_opaque_pixels_is_rejected(self):
        with self.assertRaises(ValueError):
            grid("..\n..\n")

    def test_allow_box_must_contain_the_whole_block(self):
        g = grid("oooo\noooo\noooo\noooo\n")
        self.assertEqual(len(pixelcheck.dark_blocks(g, "o", allow=[(0, 0, 1, 1)])), 4)

    def test_line_colour_comes_from_the_whole_palette(self):
        g = grid(".....\n.kkk.\n.kkk.\n.kkk.\n.....\n")
        self.assertEqual(pixelcheck.check(g, PALETTE, max_colours=6), [])

    def test_crlf_rows_parse(self):
        self.assertEqual(grid("ok\r\nko\r\n"), ("ok", "ko"))

    def test_cli_bad_palette_exits_2_on_stderr(self):
        with tempfile.TemporaryDirectory() as tmp:
            sprite = Path(tmp) / "s.txt"
            sprite.write_text("ab\n")
            pal = Path(tmp) / "p.json"
            pal.write_text(json.dumps({"a": "#fff", "b": "#000000"}))
            run = subprocess.run(
                [sys.executable, "-I", str(HERE / "pixelcheck.py"), str(sprite), "--palette", str(pal)],
                capture_output=True, text=True)
        self.assertEqual(run.returncode, 2)
        self.assertIn("error", run.stderr)


if __name__ == "__main__":
    unittest.main()
