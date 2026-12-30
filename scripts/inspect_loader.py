#!/usr/bin/env python3
"""Inspect an offline PE/COFF loader header; never executes the image."""
import argparse
import json
from pathlib import Path
import struct


def inspect(data):
    if len(data) < 64 or data[:2] != b"MZ":
        raise ValueError("not an MZ image")
    offset = struct.unpack_from("<I", data, 0x3c)[0]
    if offset < 64 or offset > len(data) - 24 or data[offset:offset+4] != b"PE\0\0":
        raise ValueError("invalid PE signature or offset")
    machine = struct.unpack_from("<H", data, offset + 4)[0]
    opt_size = struct.unpack_from("<H", data, offset + 20)[0]
    opt = offset + 24
    if opt_size < 70 or opt_size > len(data) - opt:
        raise ValueError("truncated PE optional header")
    magic = struct.unpack_from("<H", data, opt)[0]
    subsystem = struct.unpack_from("<H", data, opt + 68)[0]
    if (machine, magic, subsystem) != (0xAA64, 0x20B, 10):
        raise ValueError("expected ARM64 PE32+ EFI application")
    return {"format": "ARM64 PE32+ EFI application", "size": len(data),
            "header_valid": True, "device_boot_verified": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(inspect(args.file.read_bytes()), indent=2))
    except (ValueError, OSError) as ex:
        parser.exit(2, f"{ex}\n")


if __name__ == "__main__":
    main()
