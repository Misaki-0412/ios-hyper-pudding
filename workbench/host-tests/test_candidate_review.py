import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from candidate_review import feature_delta, firmware_consistency, git_blob_sha


class CandidateReviewTests(unittest.TestCase):
    def test_feature_delta(self):
        r = feature_delta('features = "foo", "new-driver";',
                          'HAKIOS_HAS_FOO = 1u << 0,')
        self.assertEqual(r["unknown_to_primary"], ["new-driver"])
        self.assertEqual(r["enabled_features"], [])

    def test_duplicate_feature_rejected(self):
        with self.assertRaises(ValueError):
            feature_delta('features = "foo", "foo";', 'HAKIOS_HAS_FOO = 1u << 0,')

    def test_blob(self):
        self.assertEqual(git_blob_sha(b""), "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391")

    def test_memory_map_mismatch_and_overlap(self):
        # All addresses are synthetic test fixtures; not phone parameters.
        readme = "FD base `0x1000` + `0x1000`, boot image v0"
        cfg = "[uefi_fd]\nbase=8192\nsize=4096\n[boot_image]\nheader_version=4\n"
        rows = """
        {"UEFI_FD", 0x2000, 0x1000, AddMem, X},
        {"UEFI_Stack", 0x3000, 0x1000, AddMem, X},
        {"Kernel", 0x4000, 0x1000, AddMem, X},
        {"DXE_Heap", 0x5000, 0x1000, AddMem, X},
        """
        r = firmware_consistency(readme, cfg, rows)
        self.assertTrue(r["map_matches_config_fd"])
        self.assertFalse(r["readme_matches_config_fd"])
        self.assertFalse(r["readme_matches_header_version"])
        self.assertFalse(r["ranges_overlap"])
        self.assertFalse(r["build_eligible"])
        self.assertTrue(firmware_consistency(readme, cfg, rows.replace("0x5000", "0x4000"))["ranges_overlap"])

    def test_unparsed_map_rejected(self):
        with self.assertRaises(ValueError):
            firmware_consistency("", "[uefi_fd]\nbase=1\nsize=1\n[boot_image]\nheader_version=4", '{"invalid", 1, 1, AddMem, X},')
