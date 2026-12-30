#!/usr/bin/env python3
"""Check a linked upstream XNU Mach-O file offline; never load or execute it."""
import argparse
import hashlib
import json
from pathlib import Path
import struct


def inspect(data):
    if len(data) < 32:
        raise ValueError("truncated Mach-O header")
    magic, cpu, subtype, kind, count, size, flags, _ = struct.unpack_from("<8I", data)
    if (magic, cpu, kind) != (0xFEEDFACF, 0x0100000C, 2):
        raise ValueError("expected thin ARM64 Mach-O executable")
    if (subtype & 0x00FFFFFF) not in (0, 1):
        raise ValueError("expected upstream plain ARM64, not ARM64e")
    end = 32 + size
    if end > len(data) or not count or count > size // 8:
        raise ValueError("invalid load command table")
    off = 32
    segments = []
    for _ in range(count):
        if off + 8 > end:
            raise ValueError("truncated load command")
        cmd, cmdsize = struct.unpack_from("<II", data, off)
        if cmdsize < 8 or cmdsize % 8 or off + cmdsize > end:
            raise ValueError("invalid load command length")
        if cmd == 0x19:
            if cmdsize < 72:
                raise ValueError("truncated LC_SEGMENT_64")
            _, _, name, vmaddr, vmsize, fileoff, filesize, maxprot, initprot, nsects, _ = (
                struct.unpack_from("<II16sQQQQiiII", data, off))
            if cmdsize != 72 + 80 * nsects:
                raise ValueError("invalid segment section table")
            if filesize > vmsize or (filesize and fileoff + filesize > len(data)):
                raise ValueError("invalid segment file range")
            segments.append({"name": name.split(b"\0", 1)[0].decode("ascii"),
                             "file_size": filesize, "executable": bool(initprot & 4)})
        off += cmdsize
    if off != end or not any(s["executable"] and s["file_size"] for s in segments):
        raise ValueError("missing executable segment or trailing command bytes")
    return {"format": "thin ARM64 Mach-O executable", "size": len(data),
            "sha256": hashlib.sha256(data).hexdigest(), "load_commands": count,
            "segments": segments, "linked_image_header_verified": True,
            "pudding_build_verified": False, "device_boot_verified": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    try:
        print(json.dumps(inspect(parser.parse_args().file.read_bytes()), indent=2))
    except (ValueError, OSError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()
