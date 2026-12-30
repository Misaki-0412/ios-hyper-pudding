import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("host_audit", ROOT / "scripts/host_audit.py")
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)


class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.lock = json.loads((ROOT / "upstream/lock.json").read_text())
        self.board = json.loads((ROOT / "arch/arm64/boot/dts/pudding/manifest.json").read_text())

    def test_valid_initial_manifest(self):
        self.assertEqual(AUDIT.validate(self.lock, self.board), [])

    def test_wrong_board_rejected(self):
        self.board["device"] = "popsicle"
        self.assertTrue(AUDIT.validate(self.lock, self.board))

    def test_ipados_not_target(self):
        self.board["target"] = "iPadOS 17"
        self.assertTrue(AUDIT.validate(self.lock, self.board))

    def test_unverified_hardware_rejected(self):
        self.board["hardware"]["gpu"] = {"synthetic": 1}
        self.assertTrue(AUDIT.validate(self.lock, self.board))

    def test_activation_rejected(self):
        for key in ("build_enabled", "flash_enabled", "hardware_verified"):
            with self.subTest(key=key):
                board = copy.deepcopy(self.board)
                board[key] = True
                self.assertTrue(AUDIT.validate(self.lock, board))

    def test_absent_gate_rejected(self):
        del self.board["gates"]["uefi_source"]
        self.assertTrue(AUDIT.validate(self.lock, self.board))

    def test_invalid_pin_rejected(self):
        self.lock["repositories"]["primary"]["commit"] = "main"
        self.assertTrue(AUDIT.validate(self.lock, self.board))

    def test_unsafe_evidence_path_rejected(self):
        self.lock["repositories"]["primary"]["reviewed_blobs"]["../outside"] = "a" * 40
        self.assertTrue(AUDIT.validate(self.lock, self.board))

    def test_preserved_boards_required(self):
        self.board["preserve_boards"] = ["pudding"]
        self.assertTrue(AUDIT.validate(self.lock, self.board))

    def test_missing_checkouts_report_blocked(self):
        result = AUDIT.audit(self.lock, self.board, {})
        self.assertTrue(result["manifest_valid"])
        self.assertEqual(result["checkouts"]["primary"]["status"], "missing")
        self.assertFalse(result["build_eligible"])
        self.assertFalse(result["flash_eligible"])


class CheckoutTests(unittest.TestCase):
    def test_pinned_clean_synthetic_repo_and_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            def run(*args):
                return subprocess.check_output(["git", "-C", tmp, *args], text=True).strip()
            run("init", "-q")
            run("config", "user.email", "fixture@example.invalid")
            run("config", "user.name", "Synthetic fixture")
            (path / "board.txt").write_text("synthetic fixture\n")
            run("add", "board.txt")
            run("commit", "-qm", "fixture")
            repo = {"commit": run("rev-parse", "HEAD"), "tree": run("rev-parse", "HEAD^{tree}"),
                    "reviewed_blobs": {"board.txt": run("rev-parse", "HEAD:board.txt")}}
            self.assertEqual(AUDIT.check_checkout(path, repo)["status"], "verified")
            wrong = copy.deepcopy(repo)
            wrong["reviewed_blobs"]["board.txt"] = "0" * 40
            self.assertEqual(AUDIT.check_checkout(path, wrong)["status"], "blocked")
            (path / "board.txt").write_text("changed\n")
            self.assertEqual(AUDIT.check_checkout(path, repo)["status"], "blocked")


if __name__ == "__main__":
    unittest.main()
