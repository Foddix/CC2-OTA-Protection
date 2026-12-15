# CC2 OTA Protection review report

2026-12-15 · **Offline validation only. Do not deploy on a printer.**

The maintainer subsequently authorized public access to the existing repository,
its history and this report. The initial review below took place privately.
The experimental tag retains the original review snapshot. Its source ZIP
matched all 13 reviewed files. No vendor binary, manifest or binary patch is
included. No installation or hardware test was authorized.

## Provenance and delivery

- Created and verified private repository [Foddix/CC2-OTA-Protection](https://github.com/Foddix/CC2-OTA-Protection).
- Branch `main` has a new root [`0f72f3881cb0b027e7355769329f60a2e79f6ee7`](https://github.com/Foddix/CC2-OTA-Protection/commit/0f72f3881cb0b027e7355769329f60a2e79f6ee7).
  The [experimental release](https://github.com/Foddix/CC2-OTA-Protection/releases/tag/v0.2.0-experimental.1)
  identifies the report revision. Its tag resolves to the complete release commit.
  Only the reviewed source tree belongs in the release, with no uploaded assets.
- [GitHub Actions](https://github.com/Foddix/CC2-OTA-Protection/actions/runs/49429434541)
  passed on the code commit for Python 3.10, 3.12 and 3.13. No artifacts were uploaded.
- Source intake [issue 2](https://github.com/Foddix/CC2-Camera-Tools-Private-Review/issues/2),
  branch `review/community-contributions`, commit
  `ffb05787489f5f2bdc2d12924059bc5f9059e980`, directory `review-intake/ota`.
- Two copies of the unversioned candidate ZIP had SHA-256
  `5a6689b507bbc02a5b440fbacf786b5c2a01be152eee44e78f700773774f2b39`.
  The first report listed 14 OTA and 10 Spooler tests, all reproduced.
- Recovered `CC2-private-review-candidates-v2.zip` from the account's ChatGPT
  library, SHA-256 `b4340d68420e8be8e6625761a49c1ee34e5a06fabf3ce13c37ebe28b7db9a275`.
  This report updates its enclosed REVIEW-REPORT.md. Both original v2 suites ran
  unchanged under Python 3.12.3, 16 OTA plus 12 Spooler, 28 passed with no
  failures or skips. The revised utility retains v2's exclusive hard link
  and both additional failure cases.
- The [Spooler project](https://github.com/Foddix/Spooler-V2-Patches) has
  a separate review. No change was made to Camera Tools or its PR.

## Findings and changes

Recovered matching original copies from Windows and WSL and a modified
copy from Windows. The private evidence set is stored in a separate
owner-only Linux directory. No original was edited. No matching original
installer, rollback or patch script was identified in the searched project
directories and relevant local downloads. The simulator is new.

Both recorded SHA-256 digests, equal file sizes, two disjoint edits and
exactly 16 changed bytes were independently confirmed. The baseline is the
community Dual Trust daemon. The modified copy returns immediately from
the two OTA paths. Manual update code was unchanged in the byte comparison.
Community installation, restoration and upgrade checks can reject the
modified daemon. See [evidence and limitations](docs/TECHNICAL.md).

The first archive allowed user-selected profiles and a partially visible
output on interruption. The second fixed staging but retained arbitrary profiles. The current CLI fixes the profile, limits reads,
stages private complete files and requires explicit activation consent.
The simulator protects its verified backup, rejects unknown current states,
serializes access and restores the baseline without relying on the manifest.

## Tests executed

Results below are separate runs with overlapping coverage. Do not add them.

| Suite | Environment | Passed | Failed | Skipped |
| --- | --- | ---: | ---: | ---: |
| Historical intake, synthetic | WSL Ubuntu, Python 3.12.3 | 6 | 0 | 0 |
| First archive, synthetic | WSL Ubuntu, Python 3.12.3 | 14 | 0 | 0 |
| v2 archive, synthetic | WSL Ubuntu, Python 3.12.3 | 16 | 0 | 0 |
| Revised unit and process integration, synthetic | WSL Ubuntu, Python 3.12.3 | 34 | 0 | 0 |
| Same revised suite, synthetic | Docker, Python 3.12.16, no network | 34 | 0 | 0 |

In each corresponding source directory the local command was
`python3 -B -m unittest -v`. The expanded suite covers invalid profiles and
manifests, unexpected types, links, exclusive concurrent output, locks,
restart across processes, repeated activation, interrupted writes,
post-rename errors, corrupted backups and rollback.

The Docker test consumed just four text source files and used the locally
available Python image. Its local image ID was
`sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64`.

```sh
tar cf - patch_manifest.py test_patch_manifest.py simulate.py test_simulation.py |
  docker run -i --rm --pull=never --network none --read-only --cap-drop ALL \
    --security-opt no-new-privileges --user 65534:65534 \
    --tmpfs /tmp:rw,noexec,nosuid,nodev,size=64m python:3.12-slim-bookworm \
    sh -c 'cd /tmp && tar xf - && python -V && python -B -m unittest'
```

**Offline integration on actual files passed.** Independent `sha256sum`,
`readelf -SW`, `nm -SC` and ARM cross-`objdump -d -C --no-show-raw-insn`
checks were followed by the [documented command sequence](README.md).
Derivation, forward and reverse reconstruction and bytewise `cmp` checks
succeeded. The simulator initialized verified copies, activated the modified
copy, recognized it in a new process and rolled back. The restored active
file and backup both matched the original byte for byte. No daemon ran.

## Privacy, licensing and release criteria

The repository is restricted to source, synthetic tests, documentation and
CI configuration. Both binaries, all intermediate files, manifest, offsets,
edit bytes, local settings and raw logs remain outside the repository. CI
uses read-only contents access and synthetic tests. The
[license review](LICENSE-REVIEW.md) found no established right to distribute
the delta or executables. No project license has been assigned.

A local scan of the thirteen source, test, workflow and documentation files
found no matching private paths, IPv4 or MAC addresses, personal email addresses,
credential assignments, common token prefixes or private-key headers. The
documented vendor version was excluded from address matching. The workflow
parsed as YAML and the Python files parsed without network imports. The
README sequence also passed in a fresh trial and regenerated the identical
manifest. Git checks included the allowlisted paths, full commit
metadata with the verified Foddix noreply identity, diffs including deletions,
and files in each Git archive. The original project history was never imported.
Pattern checks alone cannot prove the absence of sensitive data.

No printer connection, hardware validation, live OTA request, firmware
installation, manual update, device rollback, boot-persistence, Matrix or
cloud test was attempted. Before a deployment decision, require separately
authorized equipment, independent recovery, demonstrated signed security
updates, installer compatibility, verified error handling and an explicit
per-version opt-in. Redistribution of vendor material or the binary delta remains
outside the scope of this publication. See the licensing review before reuse.

## Independent follow-up — 2026-12-15

Clarified package versus daemon provenance against the pinned community notice,
builder and compatibility profile. Added related-project references. This is a
documentation correction only; no new binary comparison, hardware validation,
license grant or release is claimed. The exact .07/.13 component relationship,
maintenance compatibility and security-update path remain open. No vendor
material was added. Existing release and main remain unchanged in this review.

## Filesystem hardening follow-up (candidate)

Implemented descriptor-relative publication and simulation reads, identity
checks and open-file validation. Four synthetic regressions cover directory
replacement during staging and activation, copy permissions, and a real
subprocess exit immediately before rename. CI must qualify this revision.
This does not validate real power loss or hardware maintenance compatibility.

The first descriptor-relative CI run (49441105896) exercised 38 tests on each
supported interpreter. The existing symlink rejection test exposed an API
regression: `O_NOFOLLOW` raised ELOOP rather than the expected ValueError.
The follow-up maps only ELOOP to ValueError without following the symlink or
weakening the existing assertion. Awaiting verification of the follow-up.
