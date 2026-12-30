import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from uefi_review import interface_inventory

DSC = """PLATFORM_NAME = pudding
SUPPORTED_ARCHITECTURES = AARCH64
!include TestPkg/TestPkg.dsc.inc
UniXNUPkg/Driver/Test.inf
DarwinBootPkg/Driver/Boot.inf
"""
FDF = """# INF DarwinBootPkg/Driver/Boot.inf
INF UniXNUPkg/Driver/Test.inf
# SECTION RAW = mock.dtb
"""
WORKFLOW = "\n".join(f"git -C {x} fetch --depth 1 origin {c * 40}"
                     for x, c in zip(("Mu-Silicium", "UniXNU", "DarwinBoot"), "abc"))
OVERLAY = "Read-only DarwinBoot preflight; always stop before allocation"
README = "FD base `0x1000` + `0x1000`; boot image v4"
CONFIG = "[uefi_fd]\nbase=4096\nsize=4096\n[boot_image]\nheader_version=4"
MAP = '\n'.join(f'{{"{name}", 0x{start:x}, 0x1000, AddMem, X}},'
                for name, start in zip(("UEFI_FD", "UEFI_Stack", "Kernel", "DXE_Heap"),
                                       (4096, 8192, 12288, 16384)))


def review(dsc=DSC, fdf=FDF, workflow=WORKFLOW, overlay=OVERLAY):
    return interface_inventory(dsc, fdf, workflow, overlay, README, CONFIG, MAP)


class UefiReviewTests(unittest.TestCase):
    def test_direct_modules_and_comment_exclusion(self):
        r = review()
        self.assertEqual(r["present_directly_in_fdf"], ["UniXNUPkg/Driver/Test.inf"])
        self.assertEqual(r["explicit_dsc_darwin_not_directly_in_fdf"], ["DarwinBootPkg/Driver/Boot.inf"])
        self.assertFalse(r["active_raw_dtb_in_fdf"])
        self.assertFalse(r["build_eligible"])

    def test_known_additional_descriptor_types(self):
        report = interface_inventory(DSC, FDF, WORKFLOW, OVERLAY, README, CONFIG,
            MAP + '\n{"MMIO", 0x5000, 0x1000, AddDev, X},'
                + '\n{"HOB", 0x6000, 0x1000, HobOnlyNoCacheSetting, X},')
        self.assertEqual(report["memory_consistency"]["descriptor_classes"],
                         {"AddMem": 4, "AddDev": 1, "HobOnlyNoCacheSetting": 1})
        with self.assertRaises(ValueError):
            interface_inventory(DSC, FDF, WORKFLOW, OVERLAY, README, CONFIG,
                MAP + '\n{"unknown", 0x5000, 0x1000, Unknown, X},')

    def test_active_raw_dtb(self):
        self.assertTrue(review(fdf=FDF + "\nSECTION RAW = mock.dtb")["active_raw_dtb_in_fdf"])

    def test_pins_required(self):
        with self.assertRaises(ValueError):
            review(workflow=WORKFLOW.splitlines()[0])

    def test_duplicate_pin_rejected(self):
        with self.assertRaises(ValueError):
            review(workflow=WORKFLOW + "\n" + WORKFLOW)

    def test_other_board_rejected(self):
        with self.assertRaises(ValueError):
            review(dsc=DSC.replace("pudding", "popsicle"))

    def test_diagnostic_is_only_source_declaration(self):
        self.assertTrue(review()["overlay_declares_read_only_stop"])
        self.assertFalse(review()["runtime_protocols_verified"])
        self.assertFalse(review(overlay="unrelated")["overlay_declares_read_only_stop"])
