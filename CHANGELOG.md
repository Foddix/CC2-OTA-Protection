# Changelog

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
