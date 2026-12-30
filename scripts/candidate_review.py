#!/usr/bin/env python3
"""Evaluate selected public source texts; never imports binaries or enables boards."""
import hashlib
import re
import tomllib


def git_blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def feature_delta(board_text, primary_header):
    statement = re.findall(r"(?m)^\s*features\s*=\s*([^;]+);", board_text)
    if len(statement) != 1 or not re.fullmatch(
            r'\s*"[a-z0-9-]+"(?:\s*,\s*"[a-z0-9-]+")*\s*', statement[0]):
        raise ValueError("ambiguous feature declaration")
    candidate = re.findall(r'"([a-z0-9-]+)"', statement[0])
    if len(candidate) != len(set(candidate)):
        raise ValueError("duplicate candidate feature")
    primary = {x.lower().replace("_", "-") for x in re.findall(
        r"(?m)^\s*HAKIOS_HAS_([A-Z0-9_]+)\s*=\s*1u\s*<<\s*\d+", primary_header)}
    if not primary:
        raise ValueError("no primary feature definitions")
    return {"declared_count": len(candidate), "unknown_to_primary": sorted(set(candidate) - primary),
            "recognized_by_name_only": sorted(set(candidate) & primary),
            "enabled_features": []}


def firmware_consistency(readme, config, memory_map):
    cfg = tomllib.loads(config)
    fd = cfg["uefi_fd"]
    boot = cfg["boot_image"]
    # Source shape specific: each descriptor must appear on a single named row.
    rows = [line for line in memory_map.splitlines() if re.match(r'\s*\{"', line)]
    regex = re.compile(r'^\s*\{"([^"]+)",\s*(0x[0-9A-Fa-f]+),\s*(0x[0-9A-Fa-f]+),\s*(AddMem|AddDev|HobOnlyNoCacheSetting),')
    entries = []
    classes = {}
    for row in rows:
        m = regex.match(row)
        if not m:
            raise ValueError("unparsed memory descriptor")
        name, start, length = m[1], int(m[2], 16), int(m[3], 16)
        if not length or start + length > 1 << 64:
            raise ValueError("invalid descriptor range")
        entries.append((start, start + length, name))
        classes[m[4]] = classes.get(m[4], 0) + 1
    names = {n for _, _, n in entries}
    if len(names) != len(entries) or not {"UEFI_FD", "UEFI_Stack", "Kernel", "DXE_Heap"} <= names:
        raise ValueError("missing or duplicate descriptor")
    sorted_entries = sorted(entries)
    overlapping = any(a[1] > b[0] for a, b in zip(sorted_entries, sorted_entries[1:]))
    start, end, _ = next(x for x in entries if x[2] == "UEFI_FD")
    fd_match = (start, end - start) == (fd["base"], fd["size"])
    stated_fd = re.findall(r'FD base `(0x[0-9A-Fa-f]+)`\s*\+\s*`(0x[0-9A-Fa-f]+)`', readme)
    stated_header = re.findall(r"boot image v(\d+)", readme)
    if len(stated_fd) != 1 or len(stated_header) != 1:
        raise ValueError("missing or ambiguous README config claims")
    return {"descriptors": len(entries), "descriptor_classes": classes, "ranges_overlap": overlapping,
            "map_matches_config_fd": fd_match,
            "readme_matches_config_fd": tuple(int(x, 16) for x in stated_fd[0]) == (fd["base"], fd["size"]),
            "readme_matches_header_version": int(stated_header[0]) == boot["header_version"],
            "hardware_verified": False, "build_eligible": False}
