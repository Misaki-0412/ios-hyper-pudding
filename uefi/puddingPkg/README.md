# Pudding UEFI package

This directory reserves the device-specific firmware integration boundary. The reference project's pudding UEFI package source and exact dependencies have not been established as complete or reproducibly buildable. Require licensed source, pinned toolchain and firmware interfaces before adding any modules.

Document boot handoff, memory ownership and available protocols from evidence. Do not reuse a popsicle image, substitute undocumented addresses, bypass platform checks or distribute private firmware. Start with static checks and host-only build validation. No EFI binary or flash instruction is provided.

Phase 03 identified river499/pudding-uefi as an additional public candidate.
The candidate has source descriptions and an older successful CI build, but its
current README/config disagree, dependency and license completeness remain
unverified, and its stock DTB/shared binaries are not imported. See
[PHASE-03.md](../../Documentation/PHASE-03.md).

Phase 04 additionally reviewed the diagnostic branch mainline/pudding-darwin-read-v2
and recorded its historical build and dependency pins. Its read-only diagnostic
does not enter XNU. See [PHASE-04.md](../../Documentation/PHASE-04.md).

Phase 05 found a source-derived GOP selector collision with pandora.
No active pudding loader selector is permitted until independent device
identity and firmware handoff are verified. See [PHASE-05.md](../../Documentation/PHASE-05.md).
