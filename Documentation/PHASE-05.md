# Phase 05 — UEFI to ios-hyper loader interface and identity collision

2026-12-30. [Phase 04 host CI](https://github.com/Misaki-0412/ios-hyper-pudding/actions/runs/52712678960)
passed all steps for project commit 17ffef2f15c9d315111a4e91da44b3642f7d487c.
The prior public-source-only kernel link result remains valid at its
recorded pin. No device access or new firmware build.

## Critical blocker: existing loader can identify pudding as pandora

Exact primary source `arch/arm64/boot/loader.c` matches GOP framebuffer
base and width against the generated platform array (first exact match,
otherwise a width-zero fallback; unknown defaults to QEMU profile).
It does not use height or a separate hardware identity in this step.
The primary popsicle and pandora selector pairs are distinct.

The reviewed [candidate diagnostic branch](https://github.com/river499/pudding-uefi/tree/66da56a9b97da2255a95bdc228fedb2577a86cc2)
declares a Display Reserved region and fixed framebuffer width, height
and color depth. Its overlay includes SimpleFbDxe; the exact pinned
[Mu-Silicium SimpleFb source](https://github.com/Project-Silicium/Mu-Silicium/blob/08e225dcf92bf954fae48ac6eda3d2d572191d12/Silicon/Silicium/SiliciumPkg/Drivers/SimpleFbDxe/SimpleFb.c)
derives GOP base from that named region and width from its PCD. This
source chain yields the same base-and-width selector as the existing
pandora profile. The packed framebuffer layout fits the declared
region, but neither result establishes actual device memory or runtime GOP.

An independent host-only checker in `scripts/loader_contract.py`
applied to seven SHA-verified pinned source blobs reports:
- Existing popsicle/pandora table: no conflict.
- Source-derived hypothetical pudding observation against the existing
  table: unique selector-only match to pandora, NOT a verified identity.
- Adding a hypothetical pudding entry: collision pandora/pudding; strict
  diagnostic refuses to select a board. No QEMU fallback on unknown.
- Runtime GOP, independent identity and activation are all false.

No active device profile was generated. A selectable pudding descriptor
requires separate, independently verified hardware identification and
a non-ambiguous selection contract; do not change addresses, treat width
as identity, rename pandora, or override unknown-device handling to
force startup. Preserve original popsicle and pandora support.

## Loader interface inventory (source evidence only)

| Interface | Primary ios-hyper expectation | Candidate evidence / outstanding work |
|---|---|---|
| EFI application entry / GOP | EFI system table, GOP mode and framebuffer selection | SimpleFbDxe source chain above; no verified ios-hyper EFI invocation |
| Memory allocation | GetMemoryMap, conventional memory window and AllocatePages | Declared regions checked, actual firmware memory map, allocations and ownership unverified |
| Payload | XNUP payload and Mach-O validation in payload.c; not a generic FAT filesystem loader | Candidate diagnostic examines a FAT RAM volume through UniXNURamDiskDxe and DarwinBoot; not shown to provide XNUP |
| Kernel handoff | Apple's-format device tree, boot_args, /chosen/darwin-board and jump in run.c | Read-only diagnostic explicitly stops before allocation; no verified equivalent handoff |
| CPU | PSCI method, topology and return path in primary code | Device-specific PSCI method and actual CPU topology/entry state unverified |
| Optional USB / charger | HAKIOS/QCOM USB and QCOM charger protocols | No verified protocol provision or ABI |
| Optional storage | BlockIO and PartitionInfo; existing log/autoboot paths can write if their conditions are met | Do NOT execute original loader on device; no allowed partition or runtime storage check |

The UniXNU and ios-hyper paths are separate boot chains. Do not take
candidate's diagnostic read success as proof of ios-hyper protocol or
payload compatibility. A separate source-only firmware protocol
inventory plus evidence of an independently identified pudding board
is required before any integrated loader build. Hardware authorization
is separate; no phone commands, partition operations, or binary imports.

The checker uses synthetic fixtures; 56 Python tests and C11 scanout
tests pass locally. See [loader-contract-evidence.json](../upstream/loader-contract-evidence.json)
for exact source pins and results.
