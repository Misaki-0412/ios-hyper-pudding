# Host build and reproducibility

There is no buildable target in this documentation-only tree. Do not run a flash or installer command.

For a separately checked-out, licensed primary upstream, inspect the pinned revision of Documentation/building.md, external/README.md and actual build scripts. Prior review identified host checks, boot loader and kernel build entry points, QEMU test paths, LLVM, Python, Rust, cctools and SDK dependencies; confirm exact versions from actual source rather than guessing or relying on outdated docs. The reference project needs a resolvable shared SoC revision and public UEFI source or a lawful alternative before reproducibility can be assessed.

Record host OS/architecture, tool versions, commit SHA, dependency source/license/checksum, command line, exit code, sanitized logs and reproducibility result. A missing dependency is a blocker, not permission to supply a placeholder or unofficial binary. Proprietary OS/firmware material is not included and must not be uploaded. Build status: not run; no artifacts.

## Phase 01 host qualification
Run `make check` in this independent repository for the host-only audit suite, not an iOS build. `make build-gate` deliberately fails while the research gates remain closed. See [PHASE-01.md](PHASE-01.md) for actual environment, results and blockers.
