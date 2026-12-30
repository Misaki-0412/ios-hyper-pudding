# Phase 01: pinned-source and host qualification

Date: 2026-12-30. Scope: research and host-only tooling, not iOS kernel bring-up.

## Observations from GitHub
The pinned commits in [lock.json](../upstream/lock.json) resolved through the GitHub API. Both commit verification records reported unsigned; this confirms object existence, not author authenticity. Recursive trees returned non-truncated inventories: primary 2,170 entries (1,897 blobs), reference 270 entries (238 blobs), neither with Git gitlinks. This does not prove external dependency completeness or individual file licensing. Selected source blobs were inspected and pinned; the entire repository contents and every file license have not been audited.

- Primary popsicle and pandora `soc.dtsi` share blob SHA `d343a44774c428830e9bf375fd8ad0803d197ac0`; respective `board.dts` blobs differ. This confirms common source content only, not identical physical hardware with pudding. Primary `tools/device.py` expects a board package with a board.dts and its associated files, which will require actual binding/schema review before implementation.
- The reference `feeds.toml` contains an unresolved SoC commit placeholder. GitHub lookup for UniXNU/UniXNU-sm8850-common returned NOT_FOUND (not proof of nonexistence). No puddingPkg DSC/FD paths were present in the recursive reference inventory. Reference `board.toml` selects an external puddingPkg and an iPadOS 17.7.11 profile; `porting.toml` says the UEFI source is unpublished. Do not convert that OS profile into iPhone iOS 27 by renaming it.
- Primary build instructions specify C compiler and Python 3.12+ for basic checks; kernel requires a compatible iPhoneOS SDK and Mach-O tooling, and external components have additional pinned dependencies. Exact versions vary by target; review each actual script/dependency before running.
- Initial license review: primary NOTICE.md lists mixed licenses; reference LICENSE identifies BSD-2-Clause-Patent. No code import/relicensing performed. Review individual files and prerequisites before incorporating them.

## Host observations and test evidence

Host: Debian GNU/Linux 13, x86_64; Git 2.56.1, GCC 14.2.0, Python 3.12.16, GNU make present. Clang/LLVM linker, ld64.lld, rustc/cargo, QEMU and dtc not found on PATH. The read-only primary `git ls-remote https://github.com/melvincarroz/ios-hyper.git HEAD` failed with exit 128 and TLS self-signed certificate-in-chain error. Do not disable validation. Source metadata/file reads via authorized GitHub connector succeeded; complete local checkouts remain missing. No SDK or external firmware was installed.

Executed from this independent tree:
- `make check`: exit 0, 11 unittest cases passed; validates manifest, refuses premature activation, target substitution, unknown hardware values, missing gates, bad pins, unsafe paths, board regression omission, dirty checkout and mismatched evidence using a synthetic local Git fixture.
- `python3 -B scripts/host_audit.py --require-build`: exit 2 as expected; no local upstream source paths supplied and build eligibility remains false.
- Primary upstream `make check`, kernel/UEFI/driver compilation, QEMU and hardware testing: **not run**. No build artifacts or device activity.

## Next gates
1. Obtain authorized complete local upstream checkouts through a working trusted Git TLS path; check commit, tree and reviewed blobs via `python3 -B scripts/host_audit.py --primary PATH --reference PATH`.
2. Resolve per-file licensing and source/dependency authenticity; reproduce primary host baseline and record missing items.
3. Review upstream board schema and independently evidence pudding-specific bindings; retain popsicle/pandora regressions. All hardware fields intentionally remain null and target disabled.
4. Obtain licensed complete UEFI/SoC sources and build dependencies; explicit gate review required before turning target on. No device operation is authorized.
