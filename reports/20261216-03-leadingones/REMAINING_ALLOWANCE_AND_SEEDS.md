# LeadingOnes B Linux host packet — remaining allowance and seed-metadata notes

**Task.** `compute/20261216-03` (tier 2 engineering packet; no fit, no score, no validation map).

## Remaining allowance for the later stage (planning record, not an authorization)

- One serial CPU lane/attempt on deepthought2; **no GPU and no model calls**. Host binds: source checkout on
  deepthought2 local `/tmp` ext4 (avoiding the slow `/work` NFS checkout); packet outputs and the
  absolute seal path template on `/work`.
- Proposed private seal path (from `host.json`,
  `seal_template`): `/work/dwong/paperb/dacbench_b_cpu_v1/<manifest-sha256>/attempt-01`.
- Requested operation (per `DACBENCH_B_CPU_PREFLIGHT_20261216.md`): fit and price-independent prediction
  storage only — 32 refits, 2,621,440 training offers, both radii predicted on 96 cells per refit.
  The 49,152 replay offers, all price tags, exact evaluation gains, labels and scoring stay outside the
  operation. Preserve the joint criterion on exact mean-price straddles and both individual verdicts.
- Planning resources: **15 CPU minutes, 2 GiB RAM, 1 GiB peak writes** plus 5 GiB free margin (host check
  required `free >= outstanding + 1 GiB + 5 GiB`; measured free 37,200,330,752 B at the check vs
  outstanding 1 GiB = 34.65 GiB free). These are planning estimates, not caps.
- Forbidden here and not done: `write_predictions`, any formal fit, validation map, gain/label/price-tag
  read, or creation of the attempt directory (`attempt-dir-check.txt` is empty). A later Science stage
  and exact operation approval are still required before any fit. The fit interface, if later authorized,
  is `write_predictions(directory, approved_runtime=packet["qualification"]["runtime"],
  approved_ledger=packet["ledger"])`.

## Seed-ledger reconciliation

- `ledger.json`: 8,021,776 records, SHA-256 `530546d9c8a1838d17a18b98dc0c5b131e1d48aea52cc55e0a66e9b7df3676b0`
  (matches the proposal), **110 reserved ranges**, collisions 0, narrowing false, minimum seed
  98,293,473,189. The existing exclusions already cover the published Paper C registry (81 ranges +
  registry/extension hashes), D.3 reserved/blocks, D.3 verify ranges and BOOT seed, and D.3c
  namespaces/metadata.

## Additional published protected-seed metadata candidates (metadata only; no protected payload opened)

Listed by path and SHA-256 on `origin/main` `bb4ab18d3`; whether to add them to the collision check is a
Local/Coordinator decision, not done here:

| Metadata file (published) | SHA-256 | Note |
|---|---|---|
| `paperC/seeds/digits_e2_fork_manifest_20261205.json` | `055a64c8f5498fb1298d0ef11809aa9fc947cf3a876754a43648623b455e2d5d` | Paper C fork seed manifest (instance/audit/proposer assignments; public metadata file) |
| `docs/r1/proposals/paperc_icml_outline_20261213/training-seeds-v3.txt` | `0f8f25b2adcbcec586b8a1c5623ded4b371df594939350e8ad07ad8949cd0e75` | Paper C training seed derivations |
| `docs/r1/reports/d3c_seed_namespaces_20261211.json` | `ca8bdb13b8d7d3efb4099bbdf7bfd8a206911f5574e760bebc30291c10e0c4c0` | Published D.3c namespace metadata (consistent with in-code checker) |
| `r1/noise/screen_seeds.py` | `dff8252b46101b695c9a938d722c11f3c68f56fb3c388859350a03e5112f2c4e` | Screening-measurement seed generator (already related to registry coverage) |

- No published budget-pilot seed block exists; the M1 dev roster uses the P3 split/registry already in the
  exclusions. No protected payload (labels, test/evaluation, sealed trees, gate/C1/predict-only/T1 files)
  was opened, decoded or hashed.
