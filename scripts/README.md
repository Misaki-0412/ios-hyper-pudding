# Host-side tooling

Reserved for reviewed tools that can validate upstream pins, licenses, documentation consistency and build prerequisites without interacting with a phone. Prefer read-only operations and explicit inputs, avoid network installation by default, and reject missing/ambiguous values.

No executable scripts or automated firmware/flash tools are included. Future scripts must document dependencies, expected exits, side effects, test coverage and safe failure behavior. Never collect or publish private device data.

Phase 01 adds `host_audit.py`, which probes PATH tools and optional local checkout identity without network or device access. Run `make check` at the repository root. It cannot enable a build or flash; `--require-build` exits 2 while qualification is incomplete.

Phase 02 adds board_plan.py (read-only comparison of verified pinned upstream
board files; use --primary and --reference with clean local checkouts) and
inspect_loader.py (offline PE header inspection, no execution).
