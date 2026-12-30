# Schema-only pudding package

These independently authored staging descriptors are a schema exercise with
the primary upstream's board parser, not deployable device-tree hardware data.
The codename and SoC identity are reported in the reference's pinned
dts/pudding.dts and board.toml. No feature, real display operation, platform,
memory map, loader selector, boot argument or firmware is enabled. The SoC
descriptor intentionally does not copy other boards' shared address table.

The isolated CI uses the upstream `tools/boards.py --devices PATH check`
command to validate syntax only, and verifies the original boards remain
unchanged. Never set HAKIOS_DEVICES to this directory for a loader/kernel
build, use the generator on this staging package, or deploy this package.
A pass from the schema validator is not evidence for hardware or boot.
