# Attempt-1 capture manifest note

The SHA256SUMS in this directory is authoritative for attempt 1. At its original tip
`912f24c02102af943d0a389220cd97e1e85fe293`, `gguf.log` and `server.log` were listed here but had not been
committed (`.gitignore` has `*.log`). The independent review of attempt 1 (F1, NOT ACCEPTED) found this.
Both logs are now committed here, byte-identical to `/ceph/dwong/paperc_a03_20261202/logs/`, so
`sha256sum -c SHA256SUMS` passes on a clean checkout.

`captures/preflight_result.json` still carries the original partial `captures` map (9 of the 17 manifest
entries); it is preserved as the attempt-1 result and is not the authoritative list. Attempt 2's
`attempt-2/SHA256SUMS` and `attempt-2/RESULT.json` are complete and consistent: every file in
`attempt-2/` is in the manifest and in `RESULT.json.captures`, and the manifest excludes only itself.
