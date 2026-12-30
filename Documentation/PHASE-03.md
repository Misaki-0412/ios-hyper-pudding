# Phase 03 — staged pudding schema, XNU assembly, additional public leads

2026-12-30. Previous [host qualification](https://github.com/Misaki-0412/ios-hyper-pudding/actions/runs/52680647624) completed successfully, including pinned checkout verification, actual board comparison and the primary `make check`; the separately built original ARM64 loader passed its PE check. Neither includes an enabled pudding board.

## Additional public repositories (not approved upstream imports)

- [river499/pudding-uefi](https://github.com/river499/pudding-uefi), pinned at
  c1244572e0b1f52c94f6893864a92b66576797a6: public platform package has DSC,
  FDF, memory/configuration map C source, build scripts and dependency
  declarations. The README asserts derivation from myron-uefi and BSD-2-Clause-Patent;
  several files carry SPDX tags, but no top-level LICENSE was found and the
  memory-map file lacks an explicit header. The tree contains a stock DTB; the
  workflow uses shared aston binaries. No binary was fetched or copied.
  An [older CI run](https://github.com/river499/pudding-uefi/actions/runs/51076529131)
  at a different commit completed firmware build and artifact upload. No matching
  successful build for the current pinned head was verified; no release entry
  was found in the API response. This is a separate candidate, not proof that
  the reference project's private UEFI implementation has been published.
- [SiLeDeAnSha/hakios-xnu-kernel-pudding](https://github.com/SiLeDeAnSha/hakios-xnu-kernel-pudding),
  pinned at 09a61980b6ec776da799759eb5c1642d698ab505: contains pudding board.dts,
  soc.dtsi, driver-related code and the same Apple XNU pin. Its board README
  reports hardware boot to iPhone Darwin/iOS 27.2 (24B119), GPU/display/touch
  support; we have not independently reproduced this claim. The
  [current-head CI](https://github.com/SiLeDeAnSha/hakios-xnu-kernel-pudding/actions/runs/49885288894)
  failed lint, including a flagged large firmware-style byte array, formatting
  and missing test registration. The source assembly and kernel syntax checks
  were skipped as a result. Do not import the flagged array or bypass checks.
  Mixed license notices exist; individual rights/provenance review is pending.
- Android community repositories lolipuru/android_device_xiaomi_pudding and
  twrpdtgen/android_device_xiaomi_pudding are possible metadata cross-checks,
  not independently verified board-level hardware descriptions. A focused
  MiCode/Xiaomi_Kernel_OpenSource branch search for pudding returned no match;
  absence in search is not proof of absence.

## Independent source consistency checks
Selected public text blobs were read through GitHub, hashed using Git blob
semantics and compared with the returned SHA (5 matched). Data was processed
in memory; no candidate source files, DTB or firmware image are added to this
project. Exact pins and result: [candidates.json](../upstream/candidates.json).

- Candidate HakiOS board declares 14 features; five are absent from the selected
  primary upstream's feature enum: touch-synaptics-tcm, haptic-qcom-hv,
  speaker-cs35l43, mic-wcd939x and pcie-wifi-wcn786x. The other nine share names
  only, not proven ABI, wiring or behavior. Do not rename unsupported features
  to make the board check pass.
- Candidate UEFI current memory-map source contains 52 parsed regions, no
  overlapping declared ranges in this limited static check, and its FD region
  matches the TOML config. README FD base and boot image header version both
  disagree with config. Source consistency does not validate free RAM,
  firmware ownership, actual boot handoff, stock DTB provenance or safety.
- Two additional candidates are leads only; original primary and hardware
  reference remain unchanged. No code import or build-eligibility change.

## New code and reproducibility
The staged pudding board.dts/soc.dtsi are identity-only, outside the active board
directory. All features/backlight disabled, no addresses, no loader selector.
An independent gate allows only those exact disabled descriptors; upstream
schema validation is submitted to an isolated runner with no table generation.
`make check` passed locally: 33 Python tests, C11 scanout compile and synthetic
checks, staging gate closed.

The XNU pin was verified in Apple's official public source repository; APPLE_LICENSE
reports APSL 2.0; commit signature status unsigned. No blanket file-level
licensing is implied. See [kernel-source.json](../upstream/kernel-source.json).
The primary upstream's Linux scripts download third-party-hosted Apple SDK
archives. We will not rely on those. New CI separates official public XNU
source assembly and original upstream kernel compile qualification using
installed official Xcode SDK only; it blocks if exact 26.5 macOS DriverKit
headers or an iPhoneOS SDK are unavailable. No SDK binaries, Apple userland,
private firmware or boot image are uploaded. Results pending at submission.

No phone operation, firmware publication, board check bypass, true pudding
kernel compile or hardware boot is claimed.

## Verified CI evidence after submission

- [Kernel source qualification](https://github.com/Misaki-0412/ios-hyper-pudding/actions/runs/52683146677),
  job [source-assembly](https://github.com/Misaki-0412/ios-hyper-pudding/actions/runs/52683146677/job/163041872468)
  succeeded at project commit 47b39e700a34552192415d6b0b32160da2792b3b.
  The original upstream and isolated identity-only pudding schema checks passed.
  Assembly resolved official XNU ac9718fb1af618d5ce8678d0dc6e8a58f252216f,
  produced tree 349d9ca11f2b8194048bd78744ab002dcad216df, and reported
  422 added or changed source files. No SDK or kernel compilation was used
  in this job.
- [ARM64 loader baseline](https://github.com/Misaki-0412/ios-hyper-pudding/actions/runs/52683146642)
  succeeded again for the same project commit, including the PE inspection.
  This remains the original placeholder-identity loader, not pudding UEFI.
- [Official SDK baseline](https://github.com/Misaki-0412/ios-hyper-pudding/actions/runs/52683146677/job/163041872123)
  found official Xcode 26.5 (17F42), macOS 26.5 DriverKit headers and
  iPhoneOS 26.5 SDK. Upstream source assembly and generation for its three
  unchanged boards succeeded, but stage1 stopped before compilation:
  `stage1: not installed: autoreconf automake`. The workflow now provisions
  the missing autoconf and automake through Homebrew and checks the exact
  prerequisite list declared in the pinned upstream stage1.sh. A repeat
  compile is required; SDK gate success is not kernel build success.
- Full host qualification was still running at this evidence snapshot.
