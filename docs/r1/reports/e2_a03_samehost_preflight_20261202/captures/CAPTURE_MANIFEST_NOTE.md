# Attempt-1 capture manifest note

The SHA256SUMS in this directory is authoritative for attempt 1. At its original tip
`912f24c02102af943d0a389220cd97e1e85fe293`, `gguf.log` and `server.log` were listed here but had not been
committed (`.gitignore` has `*.log`). The independent review of attempt 1 (F1, NOT ACCEPTED) found this.
Both logs are now committed here, byte-identical to `/ceph/dwong/paperc_a03_20261202/logs/`, so
`sha256sum -c SHA256SUMS` passes on a clean checkout.

`captures/preflight_result.json` still carries the original partial `captures` map (9 of the 17 manifest
entries); it is preserved as the attempt-1 result and is not the authoritative list. Counts for the later
attempts are exact:

- `attempt-2/SHA256SUMS` has 22 entries (every file in `attempt-2/` except the manifest itself, including
  `RESULT.json`); `attempt-2/RESULT.json.captures` has 21 entries (every evidence file except `RESULT.json` and
  `SHA256SUMS`).
- `attempt-6/SHA256SUMS` has 24 entries (every file in `attempt-6/` except the manifest itself, including
  `RESULT.json`); `attempt-6/RESULT.json.captures` has 23 entries (every evidence file except `RESULT.json` and
  `SHA256SUMS`).

Both manifests verify on a clean checkout; attempt 6 is the authoritative run.
