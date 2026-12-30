# Phase 02 — board comparison and display bounds

Date: 2026-12-30. This stage is host-only. No board.dts, DTB, usable firmware,
kernel image, hardware register access, phone connection or flashing.

## First CI evidence
[Run 52679491470](https://github.com/Misaki-0412/ios-hyper-pudding/actions/runs/52679491470)
reported the workflow checkout, independent host suite, and acquisition/verification
of both complete pinned public checkouts as successful. At the time of this entry,
the primary upstream `make check` step was still running. No whole-run success
or kernel build is claimed. This addresses the prior local TLS acquisition obstacle
for the isolated runner only; local complete checkouts remain unavailable.

## Board-specific separation
The primary board schema (tools/boards.py, boot/dts/README.md, _template files)
uses a pair of board.dts and soc.dtsi descriptions and generates kernel and loader
tables. The pinned SM8850 SoC descriptions for popsicle and pandora have identical
blob hashes; their board files differ. The phase 02 tool reads verified source
checkouts and extracts declared identity, feature intersection and display mode;
it never emits a device tree or activates any feature.

Actual public-file comparison (pinned blobs retrieved via GitHub, not a local
complete checkout) established:
- Both primary board files declare command-mode backlight panels. Reference
  dts/pudding.dts, README and porting.toml report a DSC video-mode panel.
  Do not reuse command-mode frame scheduling or rear-screen feature.
- Primary shared features include touch-s3910, gpu-gen8, wifi-peach, cpufreq-scmi,
  buttons-pmic and modem-sm8850; these are review leads, not enabled pudding
  capabilities. The reference GPU chip identifiers disagree between its DTS
  comment and README/porting documentation. Keep all actual hardware values null.
- The reference firmware dependency and unresolved SoC pin remain blockers;
  the iPadOS 17.7.11 reference does not establish iPhone iOS 27 support.

Provenance: pinned primary board.dts files and reference dts/pudding.dts,
README.md and porting.toml; exact revisions/blobs in ../upstream/lock.json.
No hardware facts are promoted above source-reported confidence.

## Tested code
- `make check`: 22 Python unit tests passed, plus GCC C11 compile and synthetic
  scanout layout assertions. Additional C compile with undefined-behavior
  sanitizer passed. The scanout helper validates caller-provided linear geometry,
  strides, overflow, bounds and rectangle offsets; it does not program hardware
  or implement DPU/DSI/DSC, tiled buffers, DMA or synchronization.
- `board_plan.py`: rejects mismatched board/SoC, unpinned/dirty checkouts,
  ambiguous syntax and invalid feature lists. Actual source-text comparison
  reproduced mode mismatch and empty enabled-feature list, without publishing
  upstream source text.
- `inspect_loader.py`: tests ARM64 EFI PE header checks on synthetic input.
  This tests basic format only, not a valid executable or boot compatibility.

## Next CI
The independent ARM64 loader baseline workflow will try compiling the original
primary upstream using its documented clang/lld build and placeholder identity.
No Apple SDK, IPSW or private firmware is fetched; the loader cannot establish
Darwin startup with a placeholder. No binary is published. PE header inspection
and SHA-256 will provide build evidence if successful. The separate host
qualification workflow now runs board comparison before upstream host checks.

All device and build-eligibility gates remain closed pending source/license/
firmware review and actual target-specific evidence.

## Completed first CI result
Subsequent GitHub Actions job and log inspection confirmed run 52679491470 completed successfully, including the primary upstream make check step. The log also reports one skipped test; success is not proof that every optional test ran. No kernel, firmware or hardware compilation/boot is inferred from this result.

New runs at commit 48a77ff50b6d10ad06705968dd0766ac9f1bf563: [host qualification](https://github.com/Misaki-0412/ios-hyper-pudding/actions/runs/52680647624) and [upstream ARM64 loader baseline](https://github.com/Misaki-0412/ios-hyper-pudding/actions/runs/52680647583). Both were in progress when inspected.

## Loader baseline result (completed)
Run 52680647583 completed successfully. Ubuntu clang 18.1.3 and LLD 18.1.3 were used; upstream boards-check reported 3 boards and 2 SoCs OK. Original upstream placeholder-identity loader compiled to a 466432-byte ARM64 PE32+ EFI application. Header inspection passed. SHA-256: e168cdb1edd41fc86cb9eb9242c05149f4c56b545e784127501ee9b8582e9980. The loader explicitly reported Darwin will not start without a real lawful identity input; no binary was published, no pudding board was included, no phone was accessed, and no kernel or device-specific UEFI was built. Second host qualification run had passed board comparison and was still executing primary make check when last inspected.
