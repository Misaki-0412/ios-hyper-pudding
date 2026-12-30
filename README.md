# ios-hyper-pudding

Independent research and development tree for a native iPhone-edition iOS 27 port on Xiaomi 17 standard (pudding, Qualcomm SM8850). This is an experimental target, not a working release, an iPadOS port, or an official project of Apple, Xiaomi, Qualcomm or UniXNU.

## Status
**Documentation-only initialization.** No kernel, UEFI, device-tree binary, driver, boot image or installer is supplied. Neither a host build nor a hardware boot has been completed or independently verified. No flashing is authorized.

## Upstream references
- Primary engineering base: [melvincarroz/ios-hyper](https://github.com/melvincarroz/ios-hyper).
- Hardware reference: [daisukiKaffuChino/UniXNU-pudding](https://github.com/daisukiKaffuChino/UniXNU-pudding).

See [version tracking](upstream/UPSTREAMS.md), [license review](LICENSES/README.md), [audit](Documentation/AUDIT.md), [hardware](Documentation/HARDWARE.md), [porting](Documentation/PORTING.md), [building](Documentation/BUILDING.md) and [security](Documentation/SECURITY.md).

Preserve existing popsicle support. Separate shared SoC capabilities from board-specific implementation. Unknown parameters must remain unknown until supported by evidence; renaming a board or bypassing model checks is not adaptation. No private firmware or unauthorized source may enter this repository.

## Host qualification (Phase 01)
`make check` exercises the independent host audit and manifest tests; 11 tests passed on the initial host. The board remains disabled. See [Phase 01 evidence](Documentation/PHASE-01.md) and [machine-readable upstream pins](upstream/lock.json). This is not upstream compilation.

## Phase 02: board comparison and ARM64 loader baseline
See [PHASE-02.md](Documentation/PHASE-02.md). The independent feature comparison
and scanout geometry helpers are host-only; 22 Python tests and C synthetic
checks passed locally. The original upstream loader baseline is a separate CI
workflow, not pudding firmware. No target-specific hardware values are enabled.

## Phase 03: staged pudding schema and XNU qualification
[PHASE-03.md](Documentation/PHASE-03.md) documents independently reviewed public
UEFI and HakiOS pudding candidates, 33 passing Python tests and the isolated
source/official-SDK CI. The candidates are not imported; the board remains disabled.

- [XNU baseline build evidence and blockers](Documentation/XNU-BASELINE.md):
  official SDK qualification, exact default build failure, and a separate
  public-source-only compile/link check (never eligible for boot or flash).

- [Phase 04](Documentation/PHASE-04.md): successful public-source ARM64 XNU
  compile/link baseline; newer pudding UEFI diagnostic branch inventory.
  The original default kernel and real pudding firmware remain blocked.

- [Phase 05](Documentation/PHASE-05.md): UEFI/loader interface audit and
  host-only selector collision validation. A pudding/pandora source-derived
  selector collision blocks active device integration.
