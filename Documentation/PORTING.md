# Porting milestones

1. Pin upstream revisions and inventory license/source/dependency completeness; keep upstreams read-only.
2. Reproduce primary host checks/builds with recorded environments and failures. Preserve popsicle baseline.
3. Define an independent pudding board package, board selection and validation boundary. Do not implement it by device-name replacement or disabling checks.
4. Design UEFI and device-tree handoff using verified interfaces. No missing memory maps or firmware may be substituted with guessed defaults.
5. Develop subsystem adapters only after evidence and rights review: display, GPU, touch, UFS, communication and power. Use synthetic test fixtures.
6. Require independent review, reproducible artifacts and regression results. Any device-side boot investigation requires express authorization and safety review.

Target is iPhone-edition iOS 27, not iPadOS. A RAM boot report for another OS edition or another device does not satisfy target acceptance. No milestone beyond documentation initialization is claimed complete.
