# `compute/20261213-10` round close (15 Dec ~00:43 UTC) — FS-1 PASS delivered; launch-08 prep stage 1 DONE

**Task.** `compute/20261213-10` (D.3c engineering smoke), continuation under the coordinator card
`origin/coord/coordinator` `8fb80a4ea…` / `e9b7a4c6d…` (15 Dec ~01:25 FS-1/FS-2/FS-3 and launch-08
prep allowed in parallel, no proposer).

**Base SHAs at round start.** `origin/main` `70901c32998cce3367f6e5ad986d5003258e5b5b`;
`origin/coord/coordinator` `8fb80a4ea04038c020acb53f82b5afed1bd745f6`; `origin/coord/compute`
`be16056a2f859fded5a0232367309ebc273bd332`; planning revision `d24a0159…`.

## Result

- **FS-1 complete and reported:** tip `4e023faf1` 20/20 passed, base `8d7b1a3e` 20/20 passed; report
  `reports/20261215-10-fs1-rerun.md` on this branch (tip `b66f8d62…`); no failed/error/skipped runs.
- **Launch-08 prep stage 1 complete (no lease, proposer, GPU worker or campaign):** fresh clean
  checkouts at `4e023faf1` (tree `4661f179…`) and `8d7b1a3e` plus harness `51c4a169…`; 9 focused
  lanes all PASS with 0 skips; final-fixture receipt at launch commit
  `b99e3a30af4c7a783be8fd898e92a71e29d20fe6f8fa005408b8caee577f412c`; matched-suite receipt
  `8d269e1462e6a20b817542eb7db49f924a8f3023b73a6b603a065c63a8bd0e3b` built from the preserved
  job-b logs with the coordinator FS-1 one-id exclusion
  (`r1/tests/test_t1_g5_job.py::test_review_m2_start_of_job_and_before_tar_checks`; missing base id is
  the documented M9 race); clean permanent checkouts created at `launch-08/paper` and `launch-08/harness`.
- Job `d3c-launch08-prep-20261215a` on TASL-2, detached tmux, root
  `/home/dowling/r1_tracks/d3c_launch08_prep_20261215a`, terminal `D3C_LAUNCH08_STAGE1_DONE`
  `2026-12-15T00:42:51Z`, exit `0`; `prep-SHA256SUMS` verifies.
- **Not yet done (next round / after coordinator row):** launch-08 `build_launch08` bindings
  (prior-attempts-v8 adding launch-07 STOP `8ba0f774…` / seal `8529284d…`; runtime-08 with
  `proposer_release_watchdog` hash `747f7cc8…` + argv; addendum I draft; wrapper EXIT/signal trap
  POST `/release` preserving driver rc; launch-fixture receipt; Gate A static + dry walk + probe +
  full 4-arm stub rehearsal + tamper refusal; watchdog armed check), then Gate B, fresh TASL-7
  proposer + watchdog + G8-1 rebind, final Gate A, publish addendum I + go, launch-08.
- **Dependency:** coordinator has not yet published `R1-D3C-FOREIGN-SHARE` or merged `4e023faf` to
  `main` (as of `00:43Z`); launch-08 draft prep can proceed with reserved row id and launch commit
  `4e023faf1`, and launch itself must wait for published addendum I + go.

## Stage 1 job evidence

| Item | Value |
|---|---|
| Stable remote key | `d3c-launch08-prep-20261215a` (`compute/20261213-10`, TASL-2, tmux) |
| Remote root | `/home/dowling/r1_tracks/d3c_launch08_prep_20261215a` (preserved) |
| Remote script | `/home/dowling/r1_tracks/launch08-prep-20261215a.sh` sha256 `e63fdb8fbdc60a0edd844c0711ef509bf8422d79dba5a1c6e633db81f5f44bdb` |
| `matched-suite.json` sha256 | `8d269e1462e6a20b817542eb7db49f924a8f3023b73a6b603a065c63a8bd0e3b` |
| `final-fixture/receipt.json` sha256 | `b99e3a30af4c7a783be8fd898e92a71e29d20fe6f8fa005408b8caee577f412c` |
| `prep-SHA256SUMS` sha256 | `08e50a29c7c6a863006b3e02e5dcbc4b16fbfd22b32ed4f64f66c0f3a9bda78a` |
| `run-record.txt` sha256 | `5b3bdd9896a0bf7ea51ffdc84f5f7375457ea9b035b97f00f1ee8c1fb2f1caad` |
| `driver.log` sha256 | `f746c52f1ad553066e8b29ed3565c1b680bde7d6e193dac4e1cb07eac53a92d1` |
| Focused lanes (0 skips) | static 5, launch 1, feature-bytes 18, audit-readiness 12, smoke-driver 71, smoke-runner 20, launcher 27, noise-floor 2, t0-identity 2 |
| Evidence copies | `reports/20261215-10-launch08-prep/evidence/` |

## Remote state / next round checks

- TASL-2: prep job terminal; no pytest/tmux left from it; prior job `d3c-foreign-share-suites-20261215b` and job a roots preserved untouched; TASL-7 released (`gpu0.lock` free, no tmux/proposer).
- Next round: fetch `origin/coord/coordinator` for the published `R1-D3C-FOREIGN-SHARE` row / merge;
  create launch-08 user systemd driver/worker scopes + scope files; implement build_launch08 with
  FS-2 watchdog binding + wrapper release trap + prior-v8; build draft/Gate A; report hashes for
  Gate B. Do not start a proposer or launch before Gate B / published addendum I and the go line.
- `compute/20261213-13` remains blocked on declaration pins/runner/seed block; no other compute
  card is runnable before launch-08 prep.
