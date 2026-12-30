# Pudding device tree

Reserved for an evidence-backed pudding board description and associated binding validation. Do not copy popsicle board definitions and merely replace compatible strings. Shared SM8850 nodes may be considered only after verifying bindings and safe ranges; board-specific clocks, regulators, memory maps, interrupts, panel and touch wiring require independently traceable sources.

Each future property must carry source revision/path, evidence status and reviewer. Unknown values must cause the build target to remain unavailable, rather than defaulting to another board's constants. Host tests must validate references, ranges and board isolation before any runtime experiment. No DTS or DTB is provided yet.

The [manifest](manifest.json) is the independent board identity and a closed research gate, not a hardware description or upstream board.dts. No physical constants are enabled. It is validated by the host audit suite.
