# CC2 OTA profile provenance

**Only the two daemon files are recognized offline.** The baseline matches
the community project's expected Dual Trust component. This does not
establish which package supplied the file or qualify any printer firmware.
Do not install the modification or bypass fingerprint or signature checks.

## Why the version labels differ

The review compared local source snapshots
[`0b5ecaa4`](https://github.com/Neme77/centauri-carbon-2-community/tree/0b5ecaa40d0dc47682d1a1cb39f86df5cd4691ec)
and [`61c9563f`](https://github.com/Neme77/centauri-carbon-2-community/tree/61c9563f6f5a9086edd256c57a0c6cf74a65a1cc).
Both contain the same relevant daemon pins. The links below identify the
latter snapshot.

| Evidence | What it establishes |
| --- | --- |
| [Community notice](https://github.com/Neme77/centauri-carbon-2-community/blob/61c9563f6f5a9086edd256c57a0c6cf74a65a1cc/NOTICE.md#L12) and [upgrade guide](https://github.com/Neme77/centauri-carbon-2-community/blob/61c9563f6f5a9086edd256c57a0c6cf74a65a1cc/docs/FIRMWARE_UPGRADE.md#L1-L22) | The project identifies vendor base `02.01.01.13` for Community Firmware 4.4.4. “Universal 07 HU” is a release label. |
| [General builder](https://github.com/Neme77/centauri-carbon-2-community/blob/61c9563f6f5a9086edd256c57a0c6cf74a65a1cc/builder/current/core/firmware_builder.py#L1-L42) and [CC2 Control compatibility profile](https://github.com/Neme77/centauri-carbon-2-community/blob/61c9563f6f5a9086edd256c57a0c6cf74a65a1cc/cc2-control/installer/compatibility.json) | Both refer to `02.01.01.07`. The builder's Dual Trust hash and the profile's daemon hash agree with our [baseline](TECHNICAL.md#recognized-profile). The builder expects a different stock input. |
| [Separate .13 staging code](https://github.com/Neme77/centauri-carbon-2-community/blob/61c9563f6f5a9086edd256c57a0c6cf74a65a1cc/builder/current/core/stage_stock13.py#L11-L14) and its [daemon checks](https://github.com/Neme77/centauri-carbon-2-community/blob/61c9563f6f5a9086edd256c57a0c6cf74a65a1cc/builder/current/core/stage_stock13.py#L102-L129) | The `.13` code imports the builder's expected hashes and verifies the stock input and the resulting Dual Trust candidate against them. This is direct evidence of intended component reuse. |
| [Qualification driver](https://github.com/Neme77/centauri-carbon-2-community/blob/61c9563f6f5a9086edd256c57a0c6cf74a65a1cc/builder/current/stock13/Check-Combined13.py#L518) and [build notes](https://github.com/Neme77/centauri-carbon-2-community/blob/61c9563f6f5a9086edd256c57a0c6cf74a65a1cc/builder/current/stock13/README.md) | The separate driver invokes that staging path. Its notes describe a 4.4.4 RC4 workspace with external inputs. This review did not reproduce a Universal 07 HU build. |

The local baseline matches the expected **Dual Trust output** of these
community paths. The subsequent OTA modification produces another digest.
The [installer and restore checks](TECHNICAL.md#concrete-compatibility-issue)
can reject that modified file. A successful byte-for-byte reversal in the
simulator leaves device recovery and maintenance unproven.

## Independent package checks

A read-only check of a local Universal 07 HU archive matched the full SHA-256
published in the [upgrade guide](https://github.com/Neme77/centauri-carbon-2-community/blob/61c9563f6f5a9086edd256c57a0c6cf74a65a1cc/docs/FIRMWARE_UPGRADE.md#L13-L22).
The review also checked the payload length, SHA-256 and RSA signature of
each of three ELEG records, the outer package and its two encrypted members.
All three signatures verified against the stock public key pinned by the
[community builder](https://github.com/Neme77/centauri-carbon-2-community/blob/61c9563f6f5a9086edd256c57a0c6cf74a65a1cc/builder/current/core/firmware_builder.py#L347-L391).
The public key file itself matched the recorded digest.

This separate check establishes consistency with the recorded key and
archive hash. It cannot identify the signing party. The inner payloads
remained encrypted. No daemon was extracted from this archive or compared
with the local baseline. Establishing that link would require independent,
authorized verification of the component in the exact distribution.
Even a component match would leave firmware behavior untested.

## Remaining limits

No hardware, manual or security update, persistent installation, device
rollback, Matrix, COSMOS or other cloud service was tested. Preserve a
supported update path. Keep binaries, manifests and any derived evidence
offline. See the [security policy](../SECURITY.md) and
[license review](../LICENSE-REVIEW.md).

## Related projects

- [CC2 Community Firmware and CC2 Control](https://github.com/Neme77/centauri-carbon-2-community) provide the build and maintenance context.
- [Official Centauri Carbon 2 source](https://github.com/elegooofficial/CentauriCarbon2) provides a vendor reference. Licensing for this daemon and binary delta remains unresolved.
- [OpenCentauri firmware tools](https://github.com/OpenCentauri/cc-fw-tools) are related tooling.

These references imply no dependency, endorsement or tested integration.
