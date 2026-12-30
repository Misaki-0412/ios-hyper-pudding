#!/usr/bin/env python3
"""Static source-only candidate interface audit; never builds or imports firmware."""
import re
from candidate_review import firmware_consistency


def active_lines(source):
    # The reviewed EDK2 files use # comments, including commented-out modules.
    return [line.split("#", 1)[0].strip() for line in source.splitlines()
            if line.split("#", 1)[0].strip()]


def interface_inventory(dsc, fdf, workflow, overlay, readme, config, memory_map):
    dsc_lines, fdf_lines = active_lines(dsc), active_lines(fdf)
    def defines(name):
        values = [m[1].strip() for line in dsc_lines
                  if (m := re.fullmatch(rf"{name}\s*=\s*(.+)", line))]
        if len(values) != 1:
            raise ValueError(f"ambiguous or absent {name}")
        return values[0]

    if defines("PLATFORM_NAME") != "pudding":
        raise ValueError("not the candidate pudding platform")
    if defines("SUPPORTED_ARCHITECTURES") != "AARCH64":
        raise ValueError("unexpected platform architecture")
    includes = sorted(line.removeprefix("!include ").strip() for line in dsc_lines
                      if line.startswith("!include "))
    module = re.compile(r"^(?:INF\s+(?:RuleOverride\s*=\s*\w+\s+)?)?([\w./-]+\.inf)$", re.I)
    dsc_modules = {m[1] for line in dsc_lines if (m := module.fullmatch(line))}
    fdf_modules = {m[1] for line in fdf_lines
                   if line.startswith("INF ") and (m := module.fullmatch(line))}
    explicit_darwin = sorted(x for x in dsc_modules if x.startswith(("UniXNUPkg/", "DarwinBootPkg/")))
    pins = {}
    for dep in ("Mu-Silicium", "UniXNU", "DarwinBoot"):
        values = re.findall(rf"(?m)^\s*git -C {re.escape(dep)} fetch --depth 1 origin ([a-f0-9]{{40}})\s*$",
                            workflow)
        if len(values) != 1:
            raise ValueError(f"missing or ambiguous dependency pin: {dep}")
        pins[dep] = values[0]
    return {
        "platform": "pudding", "architecture": "AARCH64",
        "dsc_includes": includes,
        "explicit_darwin_components": explicit_darwin,
        "present_directly_in_fdf": sorted(set(explicit_darwin) & fdf_modules),
        "explicit_dsc_darwin_not_directly_in_fdf": sorted(set(explicit_darwin) - fdf_modules),
        "active_raw_dtb_in_fdf": any(re.search(r"\bSECTION\s+RAW\s*=.*\.dtb\b", l, re.I)
                                    for l in fdf_lines),
        "pins": pins,
        "overlay_declares_read_only_stop": (
            "Read-only DarwinBoot preflight" in overlay
            and "always stop before allocation" in overlay),
        "memory_consistency": firmware_consistency(readme, config, memory_map),
        "full_dependency_tree_reviewed": False, "runtime_protocols_verified": False,
        "hardware_verified": False, "build_eligible": False,
    }
