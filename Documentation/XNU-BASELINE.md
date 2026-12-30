# Original upstream XNU build qualification

Scope: the pinned melvincarroz/ios-hyper original upstream's default
ARM64 DEVELOPMENT / BCM2837 kernel target, not a new pudding board or
a complete iOS distribution. Apple open-source XNU and pinned source
overlays are assembled in a disposable runner. No private firmware,
optional external Wi-Fi runtime, Apple userland, SDK or kernel binary is
published. The original upstream's documented optional firmware stubs
remain in effect, without modifying the source checkout.

## Acceptance criteria

1. Exact upstream commit and official Apple XNU source revision verified.
2. Official installed Xcode 26.5 and DriverKit SDK available; only installed
   Apple SDKs are used. All declared stage1 host prerequisites available.
3. Unmodified pinned upstream `kernel/build.sh` completes the tool/dependency
   setup, exported headers, static kernel libraries, object compilation
   and final kernel link.
4. Expected `BUILD/obj/mach.development.bcm2837` is nonempty and is a thin,
   plain ARM64 Mach-O executable with bounded load commands and a nonempty
   executable segment. Log size, SHA-256 and native `otool -hv` output.
5. No hardware startup, device-specific build or proprietary userland
   qualification is inferred from a successful host compile.

[Previous attempt](https://github.com/Misaki-0412/ios-hyper-pudding/actions/runs/52683146677)
failed before compilation because autoreconf and automake were missing.
[Second attempt](https://github.com/Misaki-0412/ios-hyper-pudding/actions/runs/52683449045)
passed SDK and tool provisioning and entered the upstream build step.
Final link failed before linking due to the missing private ACDB header; see below.

The local host verifier, `scripts/inspect_kernel.py`, checks only the resulting
Mach-O structure and digest, not kernel semantics or bootability.
Its eight synthetic unit tests passed locally alongside the existing
host suite (41 Python tests in total, plus C11 scanout tests).

## Second attempt: exact original default build is blocked

[Actual compiler log](https://github.com/Misaki-0412/ios-hyper-pudding/actions/runs/52683449045/job/163042819985)
shows successful dependency provisioning, exported headers and kernel static
libraries, followed by substantial object compilation. It stopped at
`bsd/dev/board/sm8850_dsp.c:3933`: fatal error
`'sm8850_adsp_graph.h' file not found`. No final link was reached.

The pinned upstream .gitignore explicitly excludes three ACDB-derived
headers: sm8850_adsp_graph.h, sm8850_adsp_graph_rec.h, sm8850_adsp_voice.h.
Its arrange-phone-files.py generator reads Xiaomi phone data (not public
source); the upstream syntax check provides zero-content type-only
stand-ins instead. Its Kconfig documentation explicitly says turning a
driver off does not omit compilation. The original default cannot be
truthfully qualified without the authentic, authorized headers, generated
locally. They must **not** be committed or uploaded to public CI.

The next job is a separately labeled **public-source link check**, using
the upstream's own pinned syntax-only stand-ins and an explicit no-audio
configuration, only on the disposable runner. Any resulting linked image
is non-deliverable, not the exact default kernel and not bootable or
flashable under this project policy. The original default build remains
blocked on private inputs; there is no hardware adaptation claim.


## Third attempt: host-only preflight bug and correction

[Run 52684502771](https://github.com/Misaki-0412/ios-hyper-pudding/actions/runs/52684502771)
failed in the stand-in preparation step, before kernel compilation. The
pinned Kconfig CLI writes its header to a file and prints a status line
to stdout; the former workflow incorrectly redirected stdout. Locally
reproduced the exact pinned syntax generator (eight-line block; all three
headers created) and Kconfig CLI with the seven upstream Kconfig files
and default fragment. Using `header --out PATH` produces a testable
header: 63 of 64 symbols on and `#define CONFIG_AUDIO_DSP 0`.
The workflow now uses the correct output argument and explicit diagnostic
messages. The exact default kernel remains blocked on the private inputs.
