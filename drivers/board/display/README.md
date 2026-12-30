# Display

Research only. Reference documentation reports different display pipeline modes for pudding and popsicle; this is not independent hardware confirmation. Establish panel variants, DSI mode, DSC configuration, timing, regulators and backlight interface from licensed board sources and redacted evidence. Avoid guessing register values. Validate modes and buffer bounds with offline fixtures; leave the driver disabled until verified.

Phase 02 adds scanout_layout.c/.h: a host-testable linear buffer bounds contract,
not a device driver. It accepts dimensions supplied by a caller, rejects invalid
or overflowing regions, and makes no assumptions about panel timings, registers
or pixel format. No hardware integration is enabled.
