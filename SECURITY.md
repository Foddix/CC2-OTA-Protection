# Security policy

This project supports offline review only. There is no supported
printer installation, no connection to a printer and no automatic activation.

## Security updates

The recovered modification can suppress discovery and installation of
security fixes along with routine updates. A client might display stale
information or retry indefinitely. No security-only exception was established.
The compatibility checks described in [the review](docs/TECHNICAL.md) also
put maintenance and restoration at risk.

Keep the supported update mechanism in place. The [file and package
checks](docs/OTA-PROVENANCE.md) cannot qualify an installation, recovery
procedure, manual update, Matrix, COSMOS or other cloud services.

Before considering deployment, establish a separate advisory channel, a
person responsible for reviewing vendor and community notices, a tested
recovery method, and a verified path to prompt signed updates. Require
deliberate opt-in tied to the exact version. If any of those prerequisites
is missing, leave the original software in place. Never bypass signature
or fingerprint checks. Review the [NIST patch management guidance](https://doi.org/10.6028/NIST.SP.800-40r4)
for general update planning.

## Private evidence

Keep binaries, reverse-engineering output, derived manifests and all file
copies on a trusted local filesystem outside synchronized folders, repositories
and CI. Never add these to an issue, log, artifact, release or review upload.
Manifests contain exact bytes from both versions. Run the synthetic tests in
CI without device access or secrets.

Report problems privately to the maintainer using a minimal synthetic example
and the revision under test. Exclude real machine identifiers, addresses,
credentials, personal paths and raw logs. Stop using a failed trial if its
baseline or state is unrecognized.
