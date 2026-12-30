import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from staging_gate import STAGING, validate


class StagingGateTests(unittest.TestCase):
    def setUp(self):
        self.board = (STAGING / "board.dts").read_text()
        self.soc = (STAGING / "soc.dtsi").read_text()

    def test_identity_only(self):
        self.assertTrue(validate(self.board, self.soc))

    def test_feature_activation_rejected(self):
        self.assertFalse(validate(self.board.replace("<>", '"gpu-gen8"'), self.soc))

    def test_backlight_activation_rejected(self):
        self.assertFalse(validate(self.board.replace('"none"', '"dcs"'), self.soc))

    def test_platform_injection_rejected(self):
        self.assertFalse(validate(self.board, self.soc.replace("};", "platform { }; };")))

    def test_loader_selector_injection_rejected(self):
        self.assertFalse(validate(self.board.replace("backlight {", "loader { }; backlight {"), self.soc))

    def test_wrong_board_rejected(self):
        self.assertFalse(validate(self.board.replace('"pudding"', '"popsicle"'), self.soc))
