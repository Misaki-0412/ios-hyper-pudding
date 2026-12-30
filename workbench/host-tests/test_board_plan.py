import sys
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from board_plan import compare, properties


def fixture(name, features, panel="command"):
    return f'''/dts-v1/;
/ {{
    name = "{name}";
    soc = "sm8850";
    features = {features};
    backlight {{
        panel-mode = "{panel}";
    }};
    // features = "fake";
}};
'''


class BoardPlanTests(unittest.TestCase):
    def setUp(self):
        self.a = fixture("popsicle", '"touch-s3910", "gpu-gen8", "rear-display"')
        self.b = fixture("pandora", '"touch-s3910", "gpu-gen8", "rear-display", "wifi-peach"')

    def test_intersection_not_enablement(self):
        report = compare(self.a, self.b, True, "video")
        self.assertEqual(report["common_features"], ["gpu-gen8", "rear-display", "touch-s3910"])
        self.assertEqual(report["enabled_features"], [])
        self.assertNotIn("wifi-peach", report["candidate_review"])
        self.assertIn("rear-display", report["excluded_features"])
        self.assertTrue(report["panel_mode_mismatch"])
        self.assertFalse(report["build_eligible"])

    def test_changed_soc_source_rejected(self):
        with self.assertRaises(ValueError):
            compare(self.a, self.b, False, "video")

    def test_wrong_board_rejected(self):
        with self.assertRaises(ValueError):
            compare(self.a.replace("popsicle", "pudding"), self.b, True, "video")

    def test_duplicate_features_rejected(self):
        with self.assertRaises(ValueError):
            properties(fixture("popsicle", '"gpu-gen8", "gpu-gen8"'))

    def test_incomplete_panel_rejected(self):
        with self.assertRaises(ValueError):
            properties(self.a.replace('panel-mode = "command";', ""))

    def test_unknown_reference_mode_rejected(self):
        with self.assertRaises(ValueError):
            compare(self.a, self.b, True, "unknown")

    def test_comments_not_features(self):
        self.assertNotIn("fake", properties(self.a)["features"])


if __name__ == "__main__":
    unittest.main()
