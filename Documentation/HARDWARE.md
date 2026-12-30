# Hardware comparison and evidence matrix

Target: Xiaomi 17 standard, pudding, SM8850. Reference: popsicle, with shared SoC family but different boards. No device-specific value has been independently measured or accepted for implementation.

| Subsystem | Potential common work | Pudding-specific evidence needed |
|---|---|---|
| CPU/interrupts/clock services | SM8850 architecture | Actual configuration and firmware interfaces |
| Display | Graphics/display architecture | Panel variants, DSI mode, DSC, power and timing |
| GPU | Driver architecture | Chip identity, firmware ABI, IOMMU, power |
| Touch | Input framework | Controller variants, buses, interrupts, reset |
| UFS | Host controller framework | PHY, geometry, safe read-only storage model |
| Communication | Protocol abstractions | Radio variants, firmware, buses, regulatory limits |
| Power | Generic state machine | Regulators, charging, thermal and clock limits |

Reference claims about panel operation, touch suppliers, radio part numbers and inconsistent GPU IDs are leads, not production constants. Popsicle rear-screen-specific functionality is not presumed applicable to pudding. Track every proposed value with source URL, commit, path, status and verification record; unresolved entries block affected modules.
