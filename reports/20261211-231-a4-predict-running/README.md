# Evidence for Compute report 231 — A4 predict-only attempt 1 (live)

All counts are aggregate only. **Raw replies, the full call journals and the
live prediction files remain on the protected host**
`/data1/zli538/a4-predict-20261211a` and are not published here, per the signed
note ("publish aggregate coverage and calibration provenance while keeping
predictions and raw answers on the protected host").

| File | What it is |
|---|---|
| `progress.json` | Cutoff snapshot at `2026-12-11T21:18:04Z`: 175/6,655 model calls, all `valid`, no fallbacks, projected held device-hours. |
| `precheck.json` | Pre-GPU authorization/manifest check of the live run (`pass: true`). |
| `admission-predict.json` | Pre-load admission receipt for the prediction server (floor 34,816 MiB; 39,261 MiB free; 4 co-tenants). |
| `lease.json` | Lease with the signed measurement pin and the prediction admission pin. |
| `preflight.json` | Post-load server preflight for the live prediction server (argv/digests/`/props`; 21,676 MiB peak basis). |
| `runtime.json` | Immutable runtime manifest copied from the launch bundle. |
| `inputs_manifest.json` | Immutable inputs manifest `5977d2ce…` (6,658 IDs; 3 inert; no feature values). |
| `dry-run.json` | R2-M2 train/dev dry-run receipt `ca281803…` (`pass: true`; train/dev only). |
| `dry-run.log` | Dry-run log. Its embedded self-hash line `ee79c17f…` predates the appended hash block; the actual file SHA-256 is `d133f55d…`. |
| `calls.status.json`, `calls.count.txt` | The runner's checkpoint at `21:08Z` (45 calls), not the cutoff; live counts come from the host `attempt-01/calls.jsonl`. |
| `launch1/` | Preserved first launch that stopped before any model call (`RUNTIME_MANIFEST_MISMATCH`, 21:00:42Z): `DONE`, `run.log`, `tmux.exit`, and the host `PRESERVED.SHA256SUMS` manifest. The host copy is `/data1/zli538/a4-predict-20261211a-precheck-stop-20261211T2100Z`; its manifest verifies for every listed file except its own self-hash line. |

The first-launch STOP is consistent with a launch-check defect: the check
compared the manifest's `runtime` object after popping `schema` from only one
side, while the `runtime.json` bytes (`7fbfdca1…`) and the inputs manifest
(`5977d2ce…`) are identical before and after. No model call and no attempt
directory existed at that STOP. The relaunch is the same attempt 1 under the
same `run_id` and root.
