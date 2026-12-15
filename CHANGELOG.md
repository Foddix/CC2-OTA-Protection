# Changelog

## Unreleased · OTA provenance review

- Corrected the scope of the pinned daemon profile. The community `.07`
  builder and `.13` staging code share a digest. A match does not establish
  full firmware compatibility.
- Documented the Universal 07 HU archive and signature checks, their limits,
  related projects and the remaining maintenance and recovery risks.
- Repeated the synthetic suite in WSL and Docker. No runtime behavior,
  accepted file digest or released tag changed.

## 0.2.0 experimental · 2026-12-15

- Pinned CLI operations to the verified Dual Trust baseline, modified digest,
  file size and exact count of changed bytes. The earlier digest and count
  arguments were removed. Both reconstruction and activation require explicit opt-in.
- Added private, non-executable output staging, exclusive publication,
  bounded reads, ordinary file checks and concise errors.
- Added a Linux simulation with a verified backup, process lock, atomic
  replacement, state inspection and manifest-independent rollback.
- Documented incompatibility with community daemon fingerprint checks.
- Added 18 regression and integration tests using synthetic data.

## 0.1.1 review candidate

- Staged exclusive output via a hard link. Added synchronization failure
  and dangling symlink cases, bringing the archive suite to 16 tests.

## 0.1.0 review candidate

- Extended the initial six-test intake utility with strict manifest checks,
  duplicate key rejection, reversed reconstruction and fourteen synthetic tests.
  Recovered from the locally available candidate archive.
