# Compute round close (14 Dec, round i) — G6-1 delivered: route 1 matched suites terminal PASS; no new submission

**Round bases at start.** `origin/main` `f0213e7be9be7a08ca5eb23bc12fb503fdf5497e`;
`origin/coord/coordinator` `980b036fdf0c6dceedf2c057589efed39f1fa431` (17:44 CET; Q1 design
review, no new Compute card); `origin/coord/compute` `0e0a724b27d01eb4061daa0cc4d8699f83c19a80`.
Planning revision `origin/codex/paper-bc-restart-dec13`
`d24a0159efe51d4ca382e2299a9fb592050d93fa`. Assigned worktree HEAD
`b787b04b9bc52df53fcedafec55c928a1e639bcf` with pre-existing staged changes and untracked
local state preserved untouched.

## Tasks taken and delivered

`compute/20261213-10` — **G6-1** (D.3c route 1 matched suites terminal report). Report
`reports/20261214-10-route1-rt-g6-1.md` plus terminal logs/compare evidence, delivered on
branch `compute-report-20261214-10-g6-1` @
`162c7e1660fa341d2d05a47997bfd07c3e721a32`, fast-forwarded to `origin/coord/compute`
(`0e0a724b2..162c7e166`). No new remote job, intent, lease, proposer, sidecar, campaign or
protected read was started.

- **Job `d3c-route1-rt-20261214a` terminal on TASL-2** at `2026-12-14T16:42:12Z` (`DONE`,
  `suite/progress.log`, `run.log` `D3C_ROUTE1_RT_SUITES_DONE`); host root kept intact; no
  process remains; `.exit` is not written by this driver.
- **Paper matched suite at `d50ef40e1` vs base `8d7b1a3e` PASS:** 0 new / 0 missing
  FAILED/ERROR ids (65 = 65 ids; tip 59 failed / 6 errors / 6,409 passed / 138 skipped).
- **Harness matched suite at `51c4a1695` vs base `100dd560` PASS:** 0 new / 0 missing
  FAILED/ERROR ids (70 = 70 ids; tip 69 failed / 1 error / 1,036 passed / 10 skipped).
  `suite/compare.json` sha256
  `74c32556c830de0bbd7b12eedf5405445f79ae1a9cc2fbf791946d6a95db1028`.
- **Review verdict:** RT-1/RT-2 independent review `923c7e277` ACCEPTED; coordinator tier-E
  `e9323516` accepted conditional on these matched suites; the suites PASS, so G6-1 is
  satisfied. The G6-1 report is read-only and needed no new code review. No STOP.
- **Harness remote branch:** `refs/heads/compute-20261214-d3c-data-link` =
  `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09` was already remote and recorded in
  `reports/20261214-10-launch06-prep.md`.

## Idle, running elsewhere and blocked

- **Running elsewhere (ours):** none. TASL-2 has only preserved tmux/scopes
  (`d3c-l05`, `d3c-l06`, `d3c-smoke-20261213b`, launch-05/06 scopes) and no pytest/d3c
  process; GPU 394 MiB / 24,564 MiB, 0 %. TASL-7 has no proposer/adapter/lease (`gpu0.lock`
  absent), GPU 48 MiB, 0 %. deepthought `condor_q -allusers` = 0 jobs. Ada cards 3–6 are
  empty (5 MiB each); cards 0/1/2/7 carry foreign processes (one `nvidia-cuda-mps-server`),
  untouched. No Paper B job on any host.
- **Journal:** 451 intents; latest for this card is `d3c-route1-rt-20261214a` (submitted,
  now terminal); no duplicate submission; live remote state matches the recorded keys.
- **Idle:** TASL-2, TASL-7, Ada, deepthought/ETP for Paper B; no local test job.
- **Blocked — G6-2:** waits on the coordinator's merge of `d50ef40e` to `main` and the
  published `R1-D3C-ROUTE1-SUPERSESSION` PLAN row. Only after that row: fresh TASL-7
  proposer (record intent before submission; stable key), re-bind attestation/identity/
  adapter argv and derived hashes, regenerate `run-launch-06.sh`, rerun Gate A on final
  bytes, report hashes for diff-only Gate B, then launch-06 only on explicit go. Keep the
  `launch-06` root absent and recheck TASL-7 card emptiness and both TASL-2 scopes first.
- **Blocked — `compute/20261213-13`:** budget-pilot declaration still unsigned with all pin
  fields; Local's production runner remains at a reviewed STOP and the Ada service half
  waits on the accepted seed block and declaration pins. No Ada service runs started.
- **Stale boot items:** `compute/20261126-00`, `compute/20261126-04` (kit c1) and the G.1b
  launch wait are long superseded by the published PLAN/STATE; nothing to apply.

## Tests, review and hashes this round

No code changed. Test evidence is the terminal route 1 matched-suite pair above (paper and
harness compare PASS), plus the already-recorded focused lanes (0 skips; corrected detached
final-fixture rerun 8 + 8). Evidence and hashes are in
`reports/20261214-10-route1-rt-g6-1/evidence/` with its `SHA256SUMS`. No new hash-bound
artifact was produced; no protected read, wait, lease or charge.

## What the next round should check

1. `origin/main` and `origin/coord/coordinator` for the merge of `d50ef40e` and the published
   `R1-D3C-ROUTE1-SUPERSESSION` row. Do not start the TASL-7 proposer or rebind launch-06
   before that row is on `main`.
2. On the published row: execute G6-2 with a fresh TASL-7 proposer and record the intent
   before submission; recheck TASL-7 card emptiness and TASL-2 scopes/scopes `d3c-l06`
   before any start, keep `launch-06` root absent.
3. `compute/20261213-13` only if its declaration pins and Local runner become available.
4. No remote job of ours is running; there is no outstanding job ID to wait on.
