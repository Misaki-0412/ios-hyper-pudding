# Host-only public source link qualification

The exact upstream default kernel stops at three deliberately unpublished
Xiaomi ACDB headers. The upstream `kernel/syntax-check.sh` already generates
type-only, zero-content stand-ins for its syntax tests. The CI link check
uses that exact pinned, reviewed generator block, in a disposable assembled
tree only, and explicitly disables AUDIO_DSP startup. All source files are
still compiled by the upstream build. No graph content is extracted or
invented. These stand-ins are not device data, and the resulting binary
is **not eligible for boot, flash, release or use as a pudding kernel**.
The original default build is still blocked on authorized authentic inputs.
