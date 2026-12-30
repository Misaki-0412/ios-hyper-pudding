# Safety boundaries

Development is host-side only until the owner explicitly authorizes a specific device operation. Do not flash, write partitions, modify boot slots, unlock the bootloader, alter recovery, or transmit device dumps/private data. No bootable images are provided.

Never commit credentials, serial numbers, IMEI, MAC addresses, calibration blobs, private signing material, proprietary firmware or IPSWs. Use synthetic fixtures; redact logs before sharing, review staged files and license provenance before publication. Unverified hardware values and device mismatches must fail closed. No device-check removal, security bypass or unsafe automatic deployment. Public releases require reproducibility and rights review; hardware testing requires separate authorization.
