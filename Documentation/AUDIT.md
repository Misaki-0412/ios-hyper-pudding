# Initial audit and evidence status

This is a preliminary documentation review, not a complete independent reproducibility/security audit.

- Primary repository: README and build/porting documentation describe a popsicle iOS boot and loader/kernel architecture; these are upstream claims, not independently verified outcomes. Inspect actual build scripts, dependency pins, NOTICE.md, LICENSES and per-file licenses before import. Some inherited documentation may not match current scripts.
- Hardware reference: README, board.toml, dts/pudding.dts, porting.toml, feeds.toml, unixnu.lock and docs/BRINGUP_STATUS.md provide leads. The reported iPadOS 17.7.11 RAM boot is not evidence of iPhone iOS 27 compatibility. Prior inspection found a placeholder SoC commit and an incomplete public UEFI-source dependency; recheck at pinned revisions.
- Authenticity/integrity: establish commit existence, author attribution, file-level provenance, dependency completeness, signatures/checksums where obtainable, and license compatibility. A repository claim or screenshot alone is insufficient.
- Build: no clean host compilation, QEMU validation, signing, boot or device tests completed. Record exact tool/version, command, exit code, sanitized log and missing dependency for each attempt.

Status labels: reported (upstream claim), observed (specific source), reproduced (host experiment), hardware-verified (explicit authorized device testing). Do not promote claims without evidence.
