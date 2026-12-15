# CC2 OTA Protection

**Experimental offline tools for Linux and Ubuntu on WSL.** This project verifies a
specific pair of locally supplied files and simulates a change on inert copies.
It has no device installer. Both copies and the generated manifest stay offline.

The recovered change interrupts two OTA functions. It could also interrupt
security fixes and prevent CC2 Control install or restore checks from passing.
**Do not deploy it.** See the [technical findings](docs/TECHNICAL.md) and
[security policy](SECURITY.md).

## Run the synthetic tests

Use Python 3.10 or later on Linux. No third-party libraries are required.

```sh
python3 -B -m unittest -v
```

## Verify the local pair

The CLI recognizes one **daemon file pair**. Both 1,377,048-byte files must
match the pinned SHA-256 values in [the profile](docs/TECHNICAL.md). The
baseline matches a Dual Trust digest referenced by the community's `.07`
builder and separate `.13` staging code. The files alone cannot identify
a complete firmware package or establish printer compatibility.

The [provenance review](docs/OTA-PROVENANCE.md) explains the different version
labels, which signatures were checked and why the daemon inside the published
Universal 07 HU package remains unverified. No firmware version is approved
for device use.

Use an owner-only directory (mode 0700) outside Git, cloud sync, network drives
and device mounts. Keep both inputs as ordinary files named `original` and
`modified` in that directory. Work on separate copies and retain the originals.
Starting at the repository root, set `LAB` to that existing private directory.
Choose fresh names for all outputs.

```sh
umask 077
: "${LAB:?Set LAB to the private directory first}"
python3 -B patch_manifest.py derive "$LAB/original" "$LAB/modified" "$LAB/review.json"
python3 -B patch_manifest.py apply "$LAB/original" "$LAB/review.json" "$LAB/rebuilt" --opt-in
cmp "$LAB/rebuilt" "$LAB/modified"
python3 -B patch_manifest.py reverse "$LAB/rebuilt" "$LAB/review.json" "$LAB/restored"
cmp "$LAB/restored" "$LAB/original"
```

## Simulate installation and rollback

Each command runs in a separate process. Only the simulation's `active.copy`
changes. The baseline backup stays intact. A successful sequence prints
`baseline`, `modified`, `modified`, `baseline`, `baseline`.

```sh
python3 -B simulate.py init "$LAB/trial" "$LAB/original"
python3 -B simulate.py activate "$LAB/trial" "$LAB/review.json" --opt-in
python3 -B simulate.py status "$LAB/trial"
python3 -B simulate.py rollback "$LAB/trial"
python3 -B simulate.py status "$LAB/trial"
cmp "$LAB/trial/active.copy" "$LAB/original"
```

Stop on any nonzero exit. If a switch failed, check status again. An error
after the atomic rename can leave the new state in place. If status cannot
verify both copies, preserve the directory for local inspection and start a
fresh trial from trusted originals. Rollback uses the verified backup even if
the manifest has been lost.

See [review results](REVIEW-REPORT.md), [changes](CHANGELOG.md) and
[licensing status](LICENSE-REVIEW.md). The public repository contains only the review tools, synthetic tests and documentation. No vendor files or binary delta are distributed.
