import struct
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from inspect_kernel import inspect


def fixture(cpu=0x0100000C, subtype=0, kind=2, cmdsize=72, prot=5, filesize=128):
    head = struct.pack("<8I", 0xFEEDFACF, cpu, subtype, kind, 1, 72, 0, 0)
    seg = struct.pack("<II16sQQQQiiII", 0x19, cmdsize, b"__TEXT", 0, 4096,
                      0, filesize, 5, prot, 0, 0)
    return head + seg + bytes(24)


class KernelInspectTests(unittest.TestCase):
    def test_linked_image(self):
        result = inspect(fixture())
        self.assertTrue(result["linked_image_header_verified"])
        self.assertFalse(result["device_boot_verified"])
        self.assertEqual(len(result["sha256"]), 64)

    def test_wrong_cpu(self):
        with self.assertRaises(ValueError):
            inspect(fixture(cpu=0x01000007))

    def test_arm64e(self):
        with self.assertRaises(ValueError):
            inspect(fixture(subtype=2))

    def test_object_not_executable(self):
        with self.assertRaises(ValueError):
            inspect(fixture(kind=1))

    def test_truncated_command(self):
        with self.assertRaises(ValueError):
            inspect(fixture()[:90])

    def test_bad_command_size(self):
        with self.assertRaises(ValueError):
            inspect(fixture(cmdsize=8))

    def test_nonexecutable(self):
        with self.assertRaises(ValueError):
            inspect(fixture(prot=1))

    def test_out_of_file_segment(self):
        with self.assertRaises(ValueError):
            inspect(fixture(filesize=4096))
