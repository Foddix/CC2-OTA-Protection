# Offline technical review

## Recognized profile

| Property | Verified result |
| --- | --- |
| Community Dual Trust baseline SHA-256 | `83433b14e49d1e8aa9523282ead03618378573f4b66de1ad8f7f3c444b11aada` |
| Modified copy SHA-256 | `36d1e4a61d17eccb4630e484272c44b9f60eea64419d6d4d8ba13cc0e802c5d7` |
| Each file | 1,377,048 bytes, 32-bit little-endian ARM ELF |
| Comparison | Two disjoint eight-byte ranges, all 16 bytes different, both in the code section |

The hashes agree with the historical intake. The baseline matches the
community builder's Dual Trust digest. The stock daemon for vendor base
02.01.01.13 has a different digest. File equality establishes identity against
the recorded data. It cannot certify who created a file or how it was obtained.

## What changed

Read-only ELF section mapping, symbols and ARM disassembly identified the
affected function entries. A bytewise comparison accounted for every change.
The modified entries terminate immediately with the register value representing
signed minus one, skipping the original function bodies. The scanner did not
execute the daemon.

| Path | Static observation | What remains unknown |
| --- | --- | --- |
| OTA server check | The update checker calls the changed request entry. | Retry timing, notifications, stale results and how the caller handles the return value. |
| OTA installation request | A socket command calls the other changed entry. | Whether every OTA path reaches it and whether the client detects failure. |
| Manual or local update | A distinct local update entry and its direct socket and removable-media call sites were unchanged. | Shared state, signature verification, UI behavior and complete manual installation. |
| Matrix and cloud | The byte changes are confined to the two OTA entries. | Side effects on service health, telemetry, retries, remote state and camera operation. |

The observations support a targeted early return. They cannot establish that
every automatic update is blocked, that a manual update succeeds, or that a
user will see an accurate error. Raw disassembly, exact positions and the
manifest stay out of version control.

## Concrete compatibility issue

Two community snapshots were checked locally, at
`0b5ecaa40d0dc47682d1a1cb39f86df5cd4691ec` (CC2 Control 1.2.30,
V4.4.4 Universal) and `61c9563f6f5a9086edd256c57a0c6cf74a65a1cc`.

- The [builder](https://github.com/Neme77/centauri-carbon-2-community/blob/61c9563f6f5a9086edd256c57a0c6cf74a65a1cc/builder/current/core/firmware_builder.py)
  distinguishes stock and Dual Trust. The [compatibility profile](https://github.com/Neme77/centauri-carbon-2-community/blob/61c9563f6f5a9086edd256c57a0c6cf74a65a1cc/cc2-control/installer/compatibility.json)
  pins the Dual Trust digest.
- The [installer](https://github.com/Neme77/centauri-carbon-2-community/blob/61c9563f6f5a9086edd256c57a0c6cf74a65a1cc/cc2-control/installer/install-on-printer.sh)
  and [restore script](https://github.com/Neme77/centauri-carbon-2-community/blob/61c9563f6f5a9086edd256c57a0c6cf74a65a1cc/cc2-control/installer/restore-on-printer.sh)
  check the installed daemon. Where the expected hash resolves to that profile,
  the modified digest fails the check. The experimental
  [upgrade preflight](https://github.com/Neme77/centauri-carbon-2-community/blob/61c9563f6f5a9086edd256c57a0c6cf74a65a1cc/experimental/firmware-port/upgrade/prepare-upgrade.sh)
  also requires the baseline.
- The [updater verifier](https://github.com/Neme77/centauri-carbon-2-community/blob/61c9563f6f5a9086edd256c57a0c6cf74a65a1cc/cc2-control/updater/verify.c)
  compares signed package metadata against a trusted fingerprint. This check
  alone does not read the installed daemon or prove the outcome of an update.

Preserve the checks. Compatibility with community maintenance and recovery
must be demonstrated before any device trial. A firmware reinstall may replace
the daemon. Never reapply a previous change automatically after an update.

## Data handling and failure model

The CLI pins size, both digests and the exact changed-byte count. The Python
library retains the original generic fixed-size implementation for synthetic
testing. A manifest is a versioned JSON object containing the original and
target digests, byte count, total size and ordered before/after edits. The
parser rejects duplicate keys, unexpected fields, non-integer offsets, invalid
hex, overlapping edits, out-of-bounds changes, unchanged bytes and inconsistent
counts. Both input and result are authenticated against the pinned digests
before publishing a reconstruction. The digest check provides integrity
relative to this profile, with no claim of vendor signature verification.

Linux file operations assume a trusted local filesystem supporting advisory
directory locks, hard links, file and directory synchronization and atomic
rename. Work only in a private local directory you control. The tool checks
owner-only output directories and conventional Git ancestors. It cannot
detect every sync service, unusual Git layout or hostile change by another
process with the same permissions.

New outputs are written to private staging files, synchronized and read back.
A hard link publishes a new name exclusively. Only the simulator replaces an
existing `active.copy`, after validating the backup and known current state
under a directory lock. The new state is verified after replacement. Failure
before rename preserves the existing state. A later error requires another
status check. Interrupted preparation may leave a private stage file or an
incomplete trial. Real power loss, embedded storage, process supervision,
filesystem overlays and printer reboots remain untested.

The simulator models bytes and state transitions only. The copies are
non-executable. It never writes to a device, launches the daemon, models boot
scripts or claims persistence across firmware replacement.

## Provenance clarification (independent review)

The pinned digest identifies a file, not a complete firmware distribution. The
linked builder and compatibility profile explicitly refer to `02.01.01.07`.
The [community notice](https://github.com/Neme77/centauri-carbon-2-community/blob/61c9563f6f5a9086edd256c57a0c6cf74a65a1cc/NOTICE.md)
identifies V4.4.4 with `02.01.01.13`. Reuse of the exact pinned daemon in that
package has not been independently established. Do not infer firmware-wide
compatibility. Existing fingerprint and signature checks must be preserved.
COSMOS, Matrix, cloud operation, manual updates and security update delivery
remain unqualified. A supported configurable update policy is preferable to a
modified vendor binary. No device installation is authorized by this review.

## Directory anchoring follow-up

Publication and simulation reads now use an open, verified directory descriptor.
Staging, linking, replacement, cleanup and synchronization remain relative to
that descriptor, and pathname identity is checked before publication and after
synchronization. Open-file metadata, including private-copy permissions, is
checked on the actual descriptor. A directory replacement can cause a refused
operation; a late error may still require inspection of the original directory.
This mitigates pathname substitution but is not a security boundary against a
malicious process with the same UID. A process killed before rename may leave
an inert private stage file. Never run this tool against device paths.
