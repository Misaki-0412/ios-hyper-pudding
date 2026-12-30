#!/usr/bin/env python3
"""Compare the pinned upstream board descriptions without generating a board."""
import argparse
import json
from pathlib import Path
import re
import sys

from host_audit import ROOT, check_checkout

# Deliberately limited to the property syntax of the reviewed board descriptions.
# This is not a general DTS parser and cannot produce a DTB.
def properties(text):
    # Match quoted strings as units before comments, so a slash in a string
    # does not turn into a comment.
    clean = re.sub(r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*[\s\S]*?\*/',
                   lambda m: m[0] if m[0].startswith('"') else " ", text)
    def one(key):
        values = re.findall(r"(?m)^\s*" + re.escape(key) + r'\s*=\s*"([^"\n]+)"\s*;', clean)
        if len(values) != 1:
            raise ValueError(f"missing or ambiguous {key}")
        return values[0]
    # Board name and SoC are root properties; nested nodes may have names.
    root = clean.split("features", 1)[0]
    names = re.findall(r'(?m)^\s*name\s*=\s*"([^"\n]+)"\s*;', root)
    if len(names) != 1:
        raise ValueError("missing or ambiguous board name")
    feature_statements = re.findall(r"(?m)^\s*features\s*=\s*([^;]*);", clean)
    if len(feature_statements) != 1:
        raise ValueError("missing or ambiguous feature list")
    raw = feature_statements[0].strip()
    if raw == "<>":
        features = []
    else:
        if not re.fullmatch(r'"[a-z0-9-]+"(?:\s*,\s*"[a-z0-9-]+")*', raw):
            raise ValueError("unsupported feature syntax")
        features = re.findall(r'"([a-z0-9-]+)"', raw)
        if len(set(features)) != len(features):
            raise ValueError("duplicate feature")
    return {"name": names[0], "soc": one("soc"), "panel_mode": one("panel-mode"),
            "features": sorted(features)}


def compare(popsicle, pandora, same_soc_blob, report_mode):
    p, q = properties(popsicle), properties(pandora)
    if (p["name"], q["name"]) != ("popsicle", "pandora"):
        raise ValueError("unexpected board identity")
    if {p["soc"], q["soc"]} != {"sm8850"} or not same_soc_blob:
        raise ValueError("common SM8850 source assumption not established")
    common = set(p["features"]) & set(q["features"])
    # These are review leads, not an allowlist of supported pudding functionality.
    review = {
        "touch-s3910": "verify touch supplier, bus, wiring and protocol",
        "gpu-gen8": "resolve conflicting GPU identifiers and firmware/ABI",
        "wifi-peach": "verify radio chipset, bus, firmware and iOS 27 ABI",
        "cpufreq-scmi": "verify firmware and power/thermal constraints",
        "buttons-pmic": "verify the exact PMIC and board wiring",
        "modem-sm8850": "verify radio configuration and communications ABI",
    }
    if report_mode not in {"video", "command"}:
        raise ValueError("reference panel mode must be explicit")
    return {
        "shared_soc_source": True,
        "existing_boards": [p, q],
        "common_features": sorted(common),
        "candidate_review": {name: requirement for name, requirement in sorted(review.items())
                             if name in common},
        "reference_panel_mode_reported": report_mode,
        "panel_mode_mismatch": any(b["panel_mode"] != report_mode for b in (p, q)),
        "excluded_features": ["rear-display", "display-scan"],
        "enabled_features": [],
        "build_eligible": False,
        "hardware_verified": False,
    }


def read_pinned(path, rel):
    # A successful clean checkout check occurs before reading text.
    return (path / rel).read_text(encoding="utf-8")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--primary", type=Path, required=True)
    p.add_argument("--reference", type=Path, required=True)
    args = p.parse_args()
    lock = json.loads((ROOT / "upstream/lock.json").read_text())["repositories"]
    checks = {role: check_checkout(path, lock[role]) for role, path in
              (("primary", args.primary), ("reference", args.reference))}
    if any(r["status"] != "verified" for r in checks.values()):
        print(json.dumps({"checks": checks, "build_eligible": False}, indent=2))
        return 2
    base = "arch/arm64/boot/dts/"
    blobs = lock["primary"]["reviewed_blobs"]
    same = blobs[base + "popsicle/soc.dtsi"] == blobs[base + "pandora/soc.dtsi"]
    text = read_pinned(args.reference, "dts/pudding.dts")
    # An explicit documented mode is a reference claim, never a board constant.
    modes = set(re.findall(r"\bDSC\s+(video|command)\s+mode\b", text, re.I))
    if len(modes) != 1:
        print("missing or conflicting reference panel mode", file=sys.stderr)
        return 2
    try:
        result = compare(read_pinned(args.primary, base + "popsicle/board.dts"),
                         read_pinned(args.primary, base + "pandora/board.dts"),
                         same, next(iter(modes)).lower())
    except ValueError as ex:
        print(str(ex), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
