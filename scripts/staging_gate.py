#!/usr/bin/env python3
"""Strict allowlist for the initial schema-only device package."""
import re
from pathlib import Path
from host_audit import ROOT

STAGING = ROOT / "workbench/board-candidate/pudding"
# The staging syntax intentionally supports no parameters besides identity
# and disabled features/backlight. Unknown syntax fails closed.
BOARD = re.compile(
    r'/dts-v1/;\s*/\s*\{\s*name\s*=\s*"pudding";\s*'
    r'description\s*=\s*"Xiaomi 17 standard \(schema-only staging\)";\s*'
    r'soc\s*=\s*"sm8850";\s*features\s*=\s*<>;\s*'
    r'backlight\s*\{\s*type\s*=\s*"none";\s*\};\s*\};'
)
SOC = re.compile(
    r'/dts-v1/;\s*/\s*\{\s*name\s*=\s*"sm8850";\s*'
    r'description\s*=\s*"SM8850 identity only; no verified platform bindings";\s*\};'
)


def clean(text):
    return re.sub(r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*[\s\S]*?\*/',
                  lambda m: m[0] if m[0].startswith('"') else " ", text).strip()


def validate(board, soc):
    return bool(BOARD.fullmatch(clean(board)) and SOC.fullmatch(clean(soc)))


def main():
    if set(p.name for p in STAGING.iterdir()) != {"board.dts", "soc.dtsi"}:
        raise SystemExit("unexpected staging files")
    if not validate((STAGING / "board.dts").read_text(),
                    (STAGING / "soc.dtsi").read_text()):
        raise SystemExit("staging descriptor exceeds disabled identity-only scope")
    active = ROOT / "arch/arm64/boot/dts/pudding"
    if (active / "board.dts").exists() or (active / "soc.dtsi").exists():
        raise SystemExit("staged board must not be active")
    print("pudding staging schema gate: closed; no build or flash eligible")


if __name__ == "__main__":
    main()
