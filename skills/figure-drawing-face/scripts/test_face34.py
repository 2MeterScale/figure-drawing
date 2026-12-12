"""Tests for face34.py: the measurable rules of the designed 3/4 head.

Run in this folder:  python3 -I -m unittest -v
"""
import json
import math
import sys
import unittest
import xml.dom.minidom
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import face34  # noqa: E402

HEAD_PX = 300.0
PALETTE = face34.DEFAULT_PALETTE


def inside(point, polygon):
    """Even-odd point-in-polygon."""
    x, y = point
    hit = False
    for (ax, ay), (bx, by) in zip(polygon, polygon[1:] + polygon[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            hit = not hit
    return hit


def dist_to_polyline(point, polygon):
    best = float("inf")
    for (ax, ay), (bx, by) in zip(polygon, polygon[1:] + polygon[:1]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((point[0] - ax) * dx + (point[1] - ay) * dy) / ((dx * dx + dy * dy) or 1.0)))
        best = min(best, math.hypot(point[0] - ax - t * dx, point[1] - ay - t * dy))
    return best


class Face34Geometry(unittest.TestCase):
    def setUp(self):
        self.g = face34.geometry(HEAD_PX)

    def test_far_eye_is_fully_inside_the_face_contour(self):
        for p in self.g["far_eye"]["outline"]:
            self.assertTrue(inside(p, self.g["contour"]), f"far-eye point {p} leaves the contour")

    def test_far_eye_outer_corner_keeps_a_quarter_of_its_width_from_the_contour(self):
        eye = self.g["far_eye"]
        self.assertGreaterEqual(dist_to_polyline(eye["outer"], self.g["contour"]), 0.25 * eye["w"])

    def test_lower_face_is_short_chin_to_nose_at_most_095_nose_to_brow(self):
        g = self.g
        self.assertLessEqual(g["chin"][1] - g["nose"][1], 0.95 * (g["nose"][1] - g["brow_y"]))

    def test_eye_line_sits_at_or_just_below_head_midpoint(self):
        g = self.g
        rel = (g["eye_y"] - g["crown"][1]) / (g["chin"][1] - g["crown"][1])
        self.assertGreaterEqual(rel, 0.50)
        self.assertLessEqual(rel, 0.56)

    def test_far_eye_is_055_to_07_of_near_eye_width(self):
        ratio = self.g["far_eye"]["w"] / self.g["near_eye"]["w"]
        self.assertGreaterEqual(ratio, 0.55)
        self.assertLessEqual(ratio, 0.70)

    def test_near_eye_is_large_not_narrow(self):
        eye = self.g["near_eye"]
        self.assertGreaterEqual(eye["w"], 0.20 * HEAD_PX)
        self.assertLessEqual(eye["w"] / eye["h"], 2.2)

    def test_features_gather_toward_the_face_centre(self):
        g = self.g
        gap = g["near_eye"]["inner"][0] - g["far_eye"]["inner"][0]
        self.assertLessEqual(gap, 1.15 * g["far_eye"]["w"])

    def test_chin_is_round_not_pointed(self):
        self.assertGreaterEqual(face34.chin_angle_deg(self.g), 110.0)

    def test_chin_is_not_pushed_forward_of_the_cheek(self):
        g = self.g
        front_x = min(x for x, _ in g["contour"])
        self.assertGreaterEqual(g["chin"][0] - front_x, 0.15 * HEAD_PX)

    def test_ear_sits_between_brow_and_nose_lines(self):
        g = self.g
        top, bottom = g["ear"]["top"], g["ear"]["bottom"]
        self.assertGreaterEqual(top, g["brow_y"] - 0.02 * HEAD_PX)
        self.assertLessEqual(bottom, g["nose"][1] + 0.02 * HEAD_PX)
        self.assertLessEqual(bottom - top, g["nose"][1] - g["brow_y"])

    def test_mouth_is_short_half_to_07_eye_width(self):
        ratio = self.g["mouth_w"] / self.g["near_eye"]["w"]
        self.assertGreaterEqual(ratio, 0.45)
        self.assertLessEqual(ratio, 0.70)

    def test_neck_is_slender_036_to_046_of_head_width(self):
        ratio = self.g["neck_w"] / self.g["head_w"]   # slender (bijin-ga); a blind review found 0.48 thick
        self.assertGreaterEqual(ratio, 0.36)
        self.assertLessEqual(ratio, 0.46)

    def test_mouth_sits_on_the_face_centre_line_close_to_the_nose(self):
        g = self.g
        self.assertLessEqual(abs(g["mouth"][0] - g["nose"][0]), 0.06 * HEAD_PX)
        self.assertLessEqual(g["mouth"][1] - g["nose"][1], 0.36 * (g["chin"][1] - g["nose"][1]))

    def test_geometry_scales_linearly_with_head_height(self):
        small = face34.geometry(HEAD_PX / 2)
        self.assertAlmostEqual(small["chin"][1] * 2, self.g["chin"][1], places=6)
        self.assertAlmostEqual(small["near_eye"]["w"] * 2, self.g["near_eye"]["w"], places=6)


class Face34Svg(unittest.TestCase):
    def setUp(self):
        self.svg = face34.svg_document(HEAD_PX, PALETTE)

    def test_output_is_valid_svg(self):
        xml.dom.minidom.parseString(self.svg)

    def test_uses_only_palette_colours(self):
        allowed = {v.lower() for v in PALETTE.values()}
        used = {c.lower() for c in face34.colours_used(self.svg)}
        self.assertTrue(used <= allowed, f"off-palette: {used - allowed}")

    def test_face_mark_budget_is_at_most_16(self):
        self.assertLessEqual(face34.mark_count(face34.geometry(HEAD_PX)), 16)


if __name__ == "__main__":
    unittest.main()
