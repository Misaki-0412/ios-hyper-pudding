import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from loader_contract import Selector, conflicts, resolve_strict, source_selector, candidate_contract


def board(name, base, width):
    return f' / {{\n name = "{name}";\n loader {{ fb-base = <{base}>; fb-width = <{width}>; }};\n }};'


class LoaderContractTests(unittest.TestCase):
    def test_distinct_widths(self):
        rows = [Selector("one", 4096, 10), Selector("two", 4096, 20)]
        self.assertEqual(conflicts(rows), [])
        self.assertEqual(resolve_strict(rows, 4096, 20)["selected"], "two")

    def test_same_selector_conflict(self):
        rows = [Selector("one", 4096, 10), Selector("two", 4096, 10)]
        self.assertEqual(conflicts(rows), [["one", "two"]])
        self.assertIsNone(resolve_strict(rows, 4096, 10)["selected"])

    def test_wildcard_is_ambiguous(self):
        rows = [Selector("one", 4096, 0), Selector("two", 4096, 10)]
        self.assertEqual(resolve_strict(rows, 4096, 10)["status"], "ambiguous")

    def test_unknown_no_qemu_fallback(self):
        self.assertEqual(resolve_strict([Selector("one", 4096, 10)], 8192, 10),
                         {"status": "unrecognized", "selected": None})

    def test_bad_observation(self):
        self.assertEqual(resolve_strict([], 0, 0)["status"], "invalid-observation")

    def test_duplicate_identity_rejected(self):
        with self.assertRaises(ValueError):
            conflicts([Selector("one", 4096, 10), Selector("one", 8192, 20)])

    def test_dts_selector(self):
        self.assertEqual(source_selector(board("one", "0x1000", 10)), Selector("one", 4096, 10))
        with self.assertRaises(ValueError):
            source_selector(board("one", "0x1000", 10).replace("fb-width = <10>;", "fb-width = <a>;"))

    def test_candidate_source_contract(self):
        dsc = """PLATFORM_NAME = pudding
gSiliciumPkgTokenSpaceGuid.PcdFrameBufferWidth|10
gSiliciumPkgTokenSpaceGuid.PcdFrameBufferHeight|20
gSiliciumPkgTokenSpaceGuid.PcdFrameBufferColorDepth|32"""
        mm = '{"Display Reserved", 0x1000, 0x1000, AddMem, X},'
        fb = """LocateMemoryRegionByName ("Display Reserved", &FrameBufferRegion)
*BaseAddress = FrameBufferRegion.Address
*Width      = FixedPcdGet32 (PcdFrameBufferWidth)
mFrameBuffer.Mode->FrameBufferBase = BaseAddress
mFrameBuffer.Mode->Info->HorizontalResolution = Width"""
        loader = """platforms[i]->fb_base != SCREEN.base
platforms[i]->fb_width == SCREEN.width
PLAT = &platform_qemu_virt"""
        report = candidate_contract(dsc, mm, fb, "SimpleFbDxe/SimpleFbDxe.inf",
                                    loader, [board("one", 4096, 10)])
        self.assertEqual(report["with_candidate_selector_conflicts"], [["one", "pudding"]])
        self.assertTrue(report["packed_display_fits_declared_region"])
        self.assertFalse(report["activation_eligible"])
        with self.assertRaises(ValueError):
            candidate_contract(dsc, mm, "", "SimpleFbDxe/SimpleFbDxe.inf",
                               loader, [board("one", 4096, 10)])
