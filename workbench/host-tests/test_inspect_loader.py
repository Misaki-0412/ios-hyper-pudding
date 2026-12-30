import struct
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from inspect_loader import inspect


def fixture(machine=0xAA64, subsystem=10):
    data = bytearray(192)
    data[:2] = b"MZ"
    struct.pack_into("<I", data, 0x3c, 64)
    data[64:68] = b"PE\0\0"
    struct.pack_into("<H", data, 68, machine)
    struct.pack_into("<H", data, 84, 104)
    struct.pack_into("<H", data, 88, 0x20B)
    struct.pack_into("<H", data, 156, subsystem)
    return data


class LoaderInspectTests(unittest.TestCase):
    def test_arm64_efi(self):
        self.assertTrue(inspect(fixture())["header_valid"])
        self.assertFalse(inspect(fixture())["device_boot_verified"])

    def test_wrong_machine(self):
        with self.assertRaises(ValueError):
            inspect(fixture(machine=0x8664))

    def test_wrong_subsystem(self):
        with self.assertRaises(ValueError):
            inspect(fixture(subsystem=3))

    def test_truncated(self):
        with self.assertRaises(ValueError):
            inspect(fixture()[:120])
