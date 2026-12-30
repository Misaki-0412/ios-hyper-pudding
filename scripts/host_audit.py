#!/usr/bin/env python3
"""Read-only audit of pinned source and explicitly disabled pudding manifest."""
import argparse
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
HEX = re.compile(r"[0-9a-f]{40}")
ROLES = {"primary", "reference"}
SUBSYSTEMS = {"display", "gpu", "touch", "storage", "wifi", "power"}
GATES = {"source_checkout", "license_review", "soc_dependency", "uefi_source",
         "board_bindings", "host_build", "device_testing"}
TOOLS = ("git", "make", "gcc", "python3", "clang", "clang-21", "lld",
         "ld64.lld", "rustc", "cargo", "qemu-system-aarch64", "dtc")


def sha(value):
    return isinstance(value, str) and HEX.fullmatch(value) is not None


def safe_path(value):
    p = PurePosixPath(value)
    return bool(value) and not p.is_absolute() and ".." not in p.parts and value == p.as_posix()


def validate(lock, board):
    errors = []
    if lock.get("schema") != 1 or board.get("schema") != 1:
        errors.append("unsupported schema")
    repos = lock.get("repositories", {})
    if set(repos) != ROLES:
        errors.append("expected both upstream roles")
    for role, repo in repos.items():
        if not sha(repo.get("commit")) or not sha(repo.get("tree")):
            errors.append(f"{role}: invalid commit or tree SHA")
        blobs = repo.get("reviewed_blobs", {})
        if not blobs or any(not safe_path(p) or not sha(s) for p, s in blobs.items()):
            errors.append(f"{role}: invalid evidence paths or hashes")
    if (board.get("device"), board.get("soc"), board.get("target")) != (
        "pudding", "SM8850", "iPhone iOS 27"
    ):
        errors.append("wrong target identity")
    if any(board.get(k) is not False for k in
           ("build_enabled", "flash_enabled", "hardware_verified")):
        errors.append("initial board must remain disabled")
    gates = board.get("gates", {})
    if set(gates) != GATES or any(v is not False for v in gates.values()):
        errors.append("all initial gates must be present and closed")
    hardware = board.get("hardware", {})
    if set(hardware) != SUBSYSTEMS or any(v is not None for v in hardware.values()):
        errors.append("unverified hardware values must stay null")
    if set(board.get("preserve_boards", [])) != {"popsicle", "pandora"}:
        errors.append("existing boards must remain in scope")
    return errors


def git(path, *args):
    return subprocess.run(["git", "-C", str(path), *args], text=True,
                          capture_output=True, timeout=20, check=False)


def check_checkout(path, repo):
    if path is None:
        return {"status": "missing", "errors": ["no local checkout supplied"]}
    errors = []
    path = Path(path)
    try:
        commit = git(path, "rev-parse", "HEAD")
        tree = git(path, "rev-parse", "HEAD^{tree}")
        status = git(path, "status", "--porcelain", "--untracked-files=all")
        if commit.returncode or commit.stdout.strip() != repo["commit"]:
            errors.append("HEAD differs from pinned commit or is unavailable")
        if tree.returncode or tree.stdout.strip() != repo["tree"]:
            errors.append("HEAD tree differs from pinned tree or is unavailable")
        if status.returncode or status.stdout.strip():
            errors.append("checkout is dirty or status unavailable")
        for name, expected in repo["reviewed_blobs"].items():
            actual = git(path, "rev-parse", f"HEAD:{name}")
            if actual.returncode or actual.stdout.strip() != expected:
                errors.append(f"blob mismatch: {name}")
    except (OSError, subprocess.TimeoutExpired):
        errors.append("local git probe failed")
    return {"status": "verified" if not errors else "blocked", "errors": errors}


def audit(lock, board, sources):
    errors = validate(lock, board)
    checks = {} if errors else {role: check_checkout(sources.get(role), repo)
                                for role, repo in lock["repositories"].items()}
    tools = {tool: bool(shutil.which(tool)) for tool in TOOLS}
    return {"manifest_valid": not errors, "manifest_errors": errors,
            "checkouts": checks, "tools_present": tools,
            "build_eligible": False, "flash_eligible": False,
            "reason": "initial research gates remain closed; no build/flash action performed"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--primary", type=Path)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--require-build", action="store_true",
                        help="exit nonzero while build eligibility is false")
    args = parser.parse_args()
    lock = json.loads((ROOT / "upstream/lock.json").read_text())
    board = json.loads((ROOT / "arch/arm64/boot/dts/pudding/manifest.json").read_text())
    result = audit(lock, board, {"primary": args.primary, "reference": args.reference})
    print(json.dumps(result, indent=2, sort_keys=True))
    return 2 if not result["manifest_valid"] or args.require_build else 0


if __name__ == "__main__":
    raise SystemExit(main())
