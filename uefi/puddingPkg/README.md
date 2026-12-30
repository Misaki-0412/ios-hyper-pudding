# Pudding UEFI package

This directory reserves the device-specific firmware integration boundary. The reference project's pudding UEFI package source and exact dependencies have not been established as complete or reproducibly buildable. Require licensed source, pinned toolchain and firmware interfaces before adding any modules.

Document boot handoff, memory ownership and available protocols from evidence. Do not reuse a popsicle image, substitute undocumented addresses, bypass platform checks or distribute private firmware. Start with static checks and host-only build validation. No EFI binary or flash instruction is provided.
