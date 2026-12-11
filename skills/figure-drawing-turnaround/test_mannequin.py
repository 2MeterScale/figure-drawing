"""Tests for mannequin.py. Run from this folder: python3 -I -m unittest"""
import copy
import io
import json
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import mannequin as m  # noqa: E402

EXAMPLE = HERE / "example-figure.json"
SVG = "{http://www.w3.org/2000/svg}"
VIEWS = [0, 45, 90, 135, 180]


def tiny_model():
    """A bolt-upright, mirror-symmetric figure: the baseline failure."""
    return {
        "name": "tiny",
        "heads": 6,
        "support": "r",
        "plumb": "neck_pit",
        "joints": {
            "head_c": [0, 5.5, 0],
            "neck_pit": [0, 4.7, 0],
            "r_shoulder": [-0.6, 4.7, 0],
            "l_shoulder": [0.6, 4.7, 0],
            "r_hip": [-0.35, 3.0, 0],
            "l_hip": [0.35, 3.0, 0],
            "r_knee": [-0.35, 1.5, 0],
            "l_knee": [0.35, 1.5, 0],
            "r_ankle": [-0.35, 0.2, 0],
            "l_ankle": [0.35, 0.2, 0],
        },
        "limbs": [
            {"from": "r_hip", "to": "r_knee", "r_from": [0.3, 0.3], "r_to": [0.15, 0.15]},
            {"from": "l_hip", "to": "l_knee", "r_from": [0.3, 0.3], "r_to": [0.15, 0.15]},
            {"from": "r_knee", "to": "r_ankle", "r_from": [0.15, 0.15], "r_to": [0.08, 0.08]},
            {"from": "l_knee", "to": "l_ankle", "r_from": [0.15, 0.15], "r_to": [0.08, 0.08]},
            {"from": "r_shoulder", "to": "l_shoulder"},
            {"from": "r_hip", "to": "l_hip"},
        ],
        "masses": [{"name": "head", "center": [0, 5.5, 0], "radii": [0.4, 0.5, 0.45]}],
        "landmarks": [["crown", 6.0], ["chin", 5.0], ["knees", 1.5], ["sole", 0.0]],
    }


def joint_circles(root):
    return [e for e in root.iter(SVG + "circle") if e.get("data-joint")]


def view_group(root, angle):
    return [g for g in root.iter(SVG + "g") if g.get("data-view") == str(angle)][0]


class ProjectionTest(unittest.TestCase):
    def test_x_plus_one_projects_to_plus_one_in_front_view(self):
        sx, sy, _ = m.project((1.0, 2.0, 0.0), 0)
        self.assertAlmostEqual(sx, 1.0)
        self.assertAlmostEqual(sy, 2.0)

    def test_x_plus_one_projects_to_zero_in_side_view(self):
        sx, _, _ = m.project((1.0, 2.0, 0.0), 90)
        self.assertAlmostEqual(sx, 0.0)

    def test_right_side_joint_swaps_screen_side_between_front_and_back(self):
        right_shoulder = (-0.5, 5.0, 0.0)
        front_x, _, _ = m.project(right_shoulder, 0)
        back_x, _, _ = m.project(right_shoulder, 180)
        self.assertLess(front_x, 0)
        self.assertGreater(back_x, 0)
        self.assertAlmostEqual(front_x, -back_x)

    def test_at_90_degrees_the_left_side_is_nearer_and_the_face_points_screen_left(self):
        _, _, left_depth = m.project((0.5, 3.0, 0.0), 90)
        _, _, right_depth = m.project((-0.5, 3.0, 0.0), 90)
        nose_x, _, _ = m.project((0.0, 6.0, 0.4), 90)
        self.assertGreater(left_depth, right_depth)
        self.assertLess(nose_x, 0)

    def test_height_never_changes_with_view_angle(self):
        for angle in (-45, 0, 30, 90, 135, 180, 270):
            _, sy, _ = m.project((0.3, 4.2, -0.2), angle)
            self.assertAlmostEqual(sy, 4.2)


class WidthTest(unittest.TestCase):
    def test_sphere_projects_to_same_circle_in_every_view(self):
        for angle in VIEWS:
            _, _, rx, ry, _ = m.project_ellipsoid((0, 6, 0), (0.5, 0.5, 0.5), 0, angle)
            self.assertAlmostEqual(rx, 0.5)
            self.assertAlmostEqual(ry, 0.5)

    def test_ellipsoid_shows_width_in_front_and_depth_in_side(self):
        front = m.project_ellipsoid((0, 3, 0), (0.6, 0.4, 0.3), 0, 0)
        side = m.project_ellipsoid((0, 3, 0), (0.6, 0.4, 0.3), 0, 90)
        self.assertAlmostEqual(max(front[2], front[3]), 0.6)
        self.assertAlmostEqual(min(side[2], side[3]), 0.3)

    def test_tilted_ellipsoid_keeps_its_tilt_in_front_view(self):
        _, _, _, _, rot = m.project_ellipsoid((0, 3, 0), (0.6, 0.3, 0.3), 5, 0)
        self.assertAlmostEqual(abs(rot), 5, places=3)

    def test_limb_half_width_uses_side_width_in_front_and_depth_in_profile(self):
        self.assertAlmostEqual(m.limb_half_width((0.2, 0.1), 0), 0.2)
        self.assertAlmostEqual(m.limb_half_width((0.2, 0.1), 90), 0.1)
        self.assertAlmostEqual(m.limb_half_width((0.2, 0.1), 180), 0.2)


class SheetTest(unittest.TestCase):
    def setUp(self):
        self.model = m.load_model(EXAMPLE)
        self.root = ET.fromstring(m.render_sheet(self.model, VIEWS, scale=60))

    def test_output_is_valid_svg_xml(self):
        self.assertEqual(self.root.tag, SVG + "svg")

    def test_every_view_is_drawn(self):
        drawn = {e.get("data-view") for e in self.root.iter(SVG + "g") if e.get("data-view")}
        self.assertEqual(drawn, {str(v) for v in VIEWS})

    def test_each_joint_has_identical_y_in_every_view(self):
        by_joint = {}
        for c in joint_circles(self.root):
            by_joint.setdefault(c.get("data-joint"), []).append(float(c.get("cy")))
        self.assertEqual(set(by_joint), set(self.model["joints"]))
        for name, ys in by_joint.items():
            self.assertEqual(len(ys), len(VIEWS), name)
            self.assertAlmostEqual(max(ys) - min(ys), 0.0, places=6, msg=name)

    def test_landmark_lines_span_all_views_at_their_height(self):
        lines = [e for e in self.root.iter(SVG + "line") if e.get("data-landmark")]
        names = [e.get("data-landmark") for e in lines]
        self.assertEqual(sorted(names), sorted(n for n, _ in self.model["landmarks"]))
        xs = [float(c.get("cx")) for c in joint_circles(self.root)]
        ground = float(self.root.get("data-ground-y"))
        heights = dict(self.model["landmarks"])
        for line in lines:
            y1, y2 = float(line.get("y1")), float(line.get("y2"))
            self.assertEqual(y1, y2)
            self.assertAlmostEqual(y1, ground - heights[line.get("data-landmark")] * 60, places=2)
            self.assertLess(float(line.get("x1")), min(xs))
            self.assertGreater(float(line.get("x2")), max(xs))

    def test_all_views_stand_on_one_ground_line(self):
        ground_lines = [e for e in self.root.iter(SVG + "line") if e.get("data-ground")]
        self.assertEqual(len(ground_lines), 1)
        self.assertAlmostEqual(float(ground_lines[0].get("y1")), float(self.root.get("data-ground-y")))

    def test_far_side_limbs_are_dashed_and_near_side_limbs_solid(self):
        limbs = [e for e in view_group(self.root, 90).iter() if e.get("data-limb")]
        right = [e for e in limbs if e.get("data-side") == "right"]
        left = [e for e in limbs if e.get("data-side") == "left"]
        self.assertTrue(right and left)
        self.assertTrue(all(e.get("stroke-dasharray") for e in right))
        self.assertFalse(any(e.get("stroke-dasharray") for e in left))

    def test_far_elements_are_drawn_before_near_elements(self):
        order = [e.get("data-side") for e in view_group(self.root, 90).iter() if e.get("data-limb")]
        last_right = max(i for i, s in enumerate(order) if s == "right")
        first_left = min(i for i, s in enumerate(order) if s == "left")
        self.assertLess(last_right, first_left)


class ReportTest(unittest.TestCase):
    def test_example_pose_passes_every_check(self):
        lines = m.pose_report(m.load_model(EXAMPLE))
        self.assertTrue(lines)
        self.assertEqual([l for l in lines if l.startswith("WARN")], [])

    def test_symmetric_upright_pose_is_flagged(self):
        text = "\n".join(m.pose_report(m.validate_model(tiny_model())))
        self.assertIn("WARN tilt", text)
        self.assertIn("WARN plumb", text)
        self.assertIn("WARN support leg", text)

    def test_two_straight_hanging_arms_are_flagged(self):
        data = tiny_model()
        data["joints"].update({"r_elbow": [-0.65, 3.7, 0], "r_wrist": [-0.66, 2.8, 0],
                               "l_elbow": [0.65, 3.7, 0], "l_wrist": [0.66, 2.8, 0]})
        text = "\n".join(m.pose_report(m.validate_model(data)))
        self.assertIn("WARN arms", text)

    def test_one_clearly_bent_arm_passes_the_arm_check(self):
        data = tiny_model()
        data["joints"].update({"r_elbow": [-0.65, 3.7, 0], "r_wrist": [-0.66, 2.8, 0],
                               "l_elbow": [0.85, 3.75, -0.1], "l_wrist": [0.45, 3.1, 0.25]})
        text = "\n".join(m.pose_report(m.validate_model(data)))
        self.assertIn("OK arms", text)

    def test_arm_check_is_skipped_without_elbows(self):
        text = "\n".join(m.pose_report(m.validate_model(tiny_model())))
        self.assertIn("SKIP arms", text)

    def test_unequal_left_and_right_bones_are_flagged(self):
        data = tiny_model()
        data["joints"]["l_knee"] = [0.35, 1.0, 0]
        text = "\n".join(m.pose_report(m.validate_model(data)))
        self.assertIn("WARN bone", text)


class ValidationTest(unittest.TestCase):
    def test_limb_with_unknown_joint_is_rejected_with_its_name(self):
        data = tiny_model()
        data["limbs"].append({"from": "r_knee", "to": "r_toe"})
        with self.assertRaisesRegex(ValueError, "r_toe"):
            m.validate_model(data)

    def test_joint_that_is_not_three_numbers_is_rejected(self):
        data = tiny_model()
        data["joints"]["r_knee"] = [0, 1]
        with self.assertRaisesRegex(ValueError, "r_knee"):
            m.validate_model(data)

    def test_negative_radius_is_rejected(self):
        data = tiny_model()
        data["limbs"][0]["r_to"] = [-0.1, 0.1]
        with self.assertRaisesRegex(ValueError, "radius"):
            m.validate_model(data)

    def test_validation_does_not_mutate_its_input(self):
        data = tiny_model()
        before = copy.deepcopy(data)
        m.validate_model(data)
        self.assertEqual(data, before)


class CliTest(unittest.TestCase):
    def test_main_writes_a_parseable_sheet_and_prints_the_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "sheet.svg"
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = m.main([str(EXAMPLE), "--views", "0,45,90,135,180", "--out", str(out)])
            self.assertEqual(code, 0)
            self.assertEqual(ET.parse(out).getroot().tag, SVG + "svg")
            self.assertIn("plumb", buf.getvalue())

    def test_main_returns_2_on_a_bad_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            bad.write_text(json.dumps({"joints": {}}))
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                code = m.main([str(bad), "--views", "0", "--out", str(Path(tmp) / "x.svg")])
            self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
