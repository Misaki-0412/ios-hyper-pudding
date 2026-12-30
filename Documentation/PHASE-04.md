# Phase 04 — linked public-source XNU and UEFI branch inventory

2026-12-30. The public-source-only XNU compile/link baseline passes;
the original default (authentic private audio graph headers) does not.
See [XNU-BASELINE.md](XNU-BASELINE.md). The linked image was not retained
or published. No device was accessed.

## Additional UEFI branch evidence

The same candidate river499/pudding-uefi has a
[mainline/pudding-darwin-read-v2 branch](https://github.com/river499/pudding-uefi/tree/mainline/pudding-darwin-read-v2)
at 66da56a9b97da2255a95bdc228fedb2577a86cc2, 13 commits ahead of the
previously reviewed main. This branch is the one corresponding to the
[successful upstream CI run](https://github.com/river499/pudding-uefi/actions/runs/51076529131).
The exact historical log shows a firmware file was emitted and hashed;
we did not fetch, inspect or run the binary. Its dependencies were pinned
to Mu-Silicium 08e225dcf92bf954fae48ac6eda3d2d572191d12,
UniXNU 7b1237932be1c66c85b39ddb702e1473deb1cc3b, and DarwinBoot
59fcf5d493a579d1a8a81b758a06686ff23f3910; the last matches the
UniXNU gitlink. Mu's six top-level gitlinks were inventoried, not cloned.
The Mu tree contains the selected Kaanapali package include.

The new branch uses Kaanapali rather than the old main's Kailua include.
Seven selected text blobs were hash-verified and analyzed in memory.
The static memory inventory recognizes 54 descriptors (51 AddMem, two
AddDev, one HobOnlyNoCacheSetting), no overlapping declared ranges, and
FD config/map agreement. The stale README's FD and Android header claims
still disagree with TOML. This does not prove actual free RAM.

The DSC lists four UniXNU/DarwinBoot components; none are included
directly in the unmodified FDF, whose raw device-tree section is
commented out. This is not proof of absence in the *final* firmware:
the build overlay and inherited includes can change it. The branch's
overlay explicitly declares read-only DarwinBoot preflight and stops
before allocation; MainlineBoot.c also explicitly says it never enters
XNU in this diagnostic. A successful old CI firmware build is not
proof of iPhone iOS 27 startup.

## Integration gates

- Independently review all actual, final firmware-volume components and
  protocol providers, including the overlay. Do not conflate the
  UniXNU/DarwinBoot loader with the primary ios-hyper EFI loader.
- Determine authentic device memory/DTB provenance and ownership;
  current stock DTB and shared binary dependencies remain unapproved.
- Mu, UniXNU and DarwinBoot have LICENSE blobs; UniXNU and DarwinBoot
  identify BSD-2-Clause-Patent. The candidate branch still lacks a
  top-level license, some sources lack clear notices. Per-file review
  and binary/dependency redistribution rights remain unresolved.
- Preserve primary and original reference pins; no code or binary
  imports and no board activation. Actual hardware verification remains
  pending.

Reproducible inventory results and hashes are in
[uefi-branch-evidence.json](../upstream/uefi-branch-evidence.json).
The independent source parser and unit tests are new; locally 48
Python tests and C11 synthetic scanout tests passed.
