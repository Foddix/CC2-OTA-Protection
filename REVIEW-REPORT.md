# CC2 OTA Protection review report

2026-12-15 · **Offline validation only. Do not deploy on a printer.**

The maintainer subsequently authorized public access to the existing repository,
its history and this report. The initial review below took place privately.
The experimental tag retains the original review snapshot. Its source ZIP
matched all 13 reviewed files. No vendor binary, manifest or binary patch is
included. No installation or hardware test was authorized.

## Corrective review · `review/ota-provenance` · 2026-12-16

Based on [`9d04fcab0621f9c4eff482f167220dcbb945e826`](https://github.com/Foddix/CC2-OTA-Protection/commit/9d04fcab0621f9c4eff482f167220dcbb945e826).
This documentation correction leaves the released tools and accepted file
hashes unchanged. The earlier wording associated a verified daemon digest
too closely with a complete firmware distribution.

**The verified profile covers one local daemon pair only.** The community
notice identifies vendor base `02.01.01.13` for 4.4.4. The general builder
and CC2 Control profile identify `02.01.01.07`. The separate `.13` staging
code imports and checks the same stock and Dual Trust hashes. The local
baseline matches the expected Dual Trust output. This source evidence
explains the shared digest without identifying the distributed daemon.

In a read-only offline check, the local Universal 07 HU archive matched
the community guide's SHA-256. All three payload signatures verified
against the stock public key pinned in the community source. The two
inner records remained encrypted. Neither the signer’s identity nor the
daemon inside the archive was independently established. See the
[provenance evidence](docs/OTA-PROVENANCE.md) for the precise scope.

### Checks repeated for the correction

| Check | Result |
| --- | --- |
| `python3 -B -m unittest -v` on WSL Ubuntu, Python 3.12.3 | 34 passed, 0 failed, 0 skipped |
| Docker command below, offline Python 3.12.16 | 34 passed, 0 failed, 0 skipped |
| Local `sha256sum` and byte comparison of the two inert files | Both recorded hashes, file sizes and the 16-byte count matched |
| Local `git show` and `git grep` at both community revisions in the technical review | Verified the two vendor base labels, shared digest and separate staging path |
| One-off read-only Python check with `hashlib`, `zipfile` and `cryptography` | Matched the archive digest and public key pin. All three payload lengths, hashes and RSA PKCS#1 v1.5 signatures over SHA-256 passed |

The WSL and Docker runs cover the same synthetic tests. The package check
was separate and used no production service, decryption or daemon execution.
No binary or manifest went to CI. There is no hardware acceptance, deployment
approval or clearance for distributing a binary delta.

### Scope for independent review

This branch isolates the provenance change requested by the handoff.
The parallel [filesystem hardening candidate](https://github.com/Foddix/CC2-OTA-Protection/commit/355690db528eaff0deb76f37d6c7ed1d0ccbdaa2)
has its own [successful CI run](https://github.com/Foddix/CC2-OTA-Protection/actions/runs/49441273886).
Its descriptor-relative file operations and four additional tests are
outside this branch. Review those changes separately before combining
the branches. Use only a trusted, isolated workspace with synthetic data.
Repository metadata was updated separately with the supplied script.
The GitHub readback confirmed 17 Topics and the proposed description.

## Historical delivery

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
exactly 16 changed bytes were independently confirmed. The baseline matches
the community Dual Trust digest. The modified copy returns immediately from
the two OTA paths. Manual update code was unchanged in the byte comparison.
Community installation, restoration and upgrade checks can reject the
modified daemon. See [evidence and limitations](docs/TECHNICAL.md).

The first archive allowed user-selected profiles and a partially visible
output on interruption. The second fixed staging but retained arbitrary profiles. The current CLI fixes the profile, limits reads,
stages private complete files and requires explicit activation consent.
The simulator protects its verified backup, rejects unknown current states,
serializes access and restores the baseline without relying on the manifest.

## Historical test runs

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

A local scan of the thirteen original source, test, workflow and documentation files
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
installation, manual update, device rollback, boot-persistence, Matrix,
COSMOS or cloud test was attempted. Before a deployment decision, require separately
authorized equipment, independent recovery, demonstrated signed security
updates, installer compatibility, verified error handling and an explicit
per-version opt-in. Redistribution of vendor material or the binary delta remains
outside the scope of this publication. See the licensing review before reuse.
