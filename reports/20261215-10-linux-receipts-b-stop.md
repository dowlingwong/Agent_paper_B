# `compute/20261213-10` — Linux launch-interpreter receipts attempt b STOP: one new FAILED id in the matched suite (engineering)

**Task ID, base SHA and next action stated before work.** Task ID `compute/20261213-10` continuation
(Local `for: compute` handoff in `reports/20261215-02-d3c-production-driver.md`; job
`d3c-prod-r18-linux-receipts-20261215b`). Base at round start: `origin/main`
`0a295f7b3fd0f3f314762244eb18935f8afd8eea` (PLAN §10 15 Dec (e)–(g)), `origin/coord/coordinator`
`720b060e9a79023f15eef93173a632c7a0f63777` (DACBench step 1/3 cards), `origin/coord/compute`
`7fc2c59e3681d82b9e203d85641ca3dbcd74e55d`, planning revision
`codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa` (ancestor of
`origin/main`). **Next action stated before work:** poll the recorded job
`d3c-prod-r18-linux-receipts-20261215b` on TASL-7, collect its terminal evidence without
disturbing it, reconcile the journal, report the terminal result, and continue with the ready card
`compute/20261215-11` (SGD-DL costing/restoration, desk only).

## Result (five lines)

- **Attempt b ended terminal STOP/FAILED at `2026-12-15T22:32:30Z` (exit rc=1).** All six focused
  entries passed on Linux with zero skips/failures (`2 + 62 + 62 + 62 + 12 + 22 = 222 passed`), the
  roster probe passed (36 roots / 144 campaigns, arms A0/A2/A3/A5, boundary calls 20/21/79/80), and
  the watchdog probe passed (`status=RELEASED`, heartbeat timeout 20 s, release 30.282 s, both
  markers enforced on Linux without passing markers as args). The matched full suite then stopped
  with **one new FAILED id** at the tip: `r1/tests/test_t1_g5_job.py::test_job_stops_and_refusals`.
  No `matched-suite.json` receipt, `DONE` marker or root `SHA256SUMS` was produced.
- **Base vs tip suite counts:** base `97417f5e7436b289a743199613d123ae86e6408b`: 100 failed, 6,570
  passed, 123 skipped, 11 errors, 71 subtests passed in 706.93 s; tip
  `a9d93b127f4b3844de34dd7d3290cf9572e5abc8`: 100 failed, 6,654 passed, 123 skipped, 11 errors, 71
  subtests passed in 856.80 s. `STOP-new-ids.json` records `observed_new_ids` = 1
  (`test_job_stops_and_refusals`); the only base-only id is the documented M9 fork/exec race
  `r1/tests/test_c3_a4_run.py::test_proc_reader_reads_live_linux_process`.
- **The new id is a wall-clock timestamp substring false positive in an unchanged test function.**
  `test_job_stops_and_refusals` is byte-identical from base to tip (function diff empty; the only
  file change is in another test function, the `_refusals` assertions around line 1176). Its
  assertion requires `"7006"` and `"0.81"` not to occur in `attempt-1/*.json`; in the failing run
  `job_record.json` carries `"deadline_epoch": 1797391240.8114018`, whose float substring contains
  `0.81` (`7006` is not present in that file). The test passed at base and would pass at tip at most
  other wall-clock times. This resembles the documented `tmp_path`-dependent flake class in
  R1-D3C-FOREIGN-SHARE (same test file), but it is **not** one of the two pre-recorded exclusions
  for this pair; the job script correctly stopped and wrote no receipt.
- **Root preserved; nothing rerun or relaxed; no authority/lease/GPU/protected read.** Attempt a
  (`d3c-prod-r18-linux-receipts-20261215a`, engineering prep defect) and attempt b roots are intact
  on TASL-7. Journal entry `d3c-prod-r18-linux-receipts-20261215b` is reconciled terminal
  (`FAILED`, exit 1, `2026-12-15T22:37:32Z`), no active own job remains. TASL-7 post-STOP:
  reachable, uptime unchanged `2026-12-07 00:44:20`, RTX 4090 12,019 MiB used / 2 foreign compute
  apps (6,526 + 5,434 MiB aggregate, count/memory only), no tmux server, 333 GiB free. TASL-2 remains
  unreachable (SSH timeout to 100.120.160.70:22). deepthought has 0 `dwong` HTCondor jobs and four
  idle GTX TITAN X cards.
- **What next:** coordinator disposition of the single new id (whether it is accepted as a
  documented flake exclusion for this exact pair, using the byte-identical function and timestamp
  evidence, or whether it stands as a STOP blocking the D.3c production pre-declaration). No rerun
  has been attempted and none should occur without coordinator/rule disposition. All other
  Local R18 focused Linux entries and both probes are PASS and preserved for the pending joint
  Tier-E.

## Evidence

Sealed under `reports/20261215-10-linux-receipts-b-stop/evidence/` (32 files; manifest
`SHA256SUMS`, seal **`da07b9bf30a42fde840da1e181bd4a6d10d23f6771ed0ac43b91f987863d87fc`**;
`shasum -a 256 -c SHA256SUMS` passes 32/32):

| Evidence | sha256 | Content |
|---|---|---|
| remote `run.log` | `9e88c85914b5bcceac8805c251acf356163aca3eb375f647514b9ea6d9ecef42` | checkouts/hashes, focused PASS summaries, roster/watchdog probes, base/tip suite lines, STOP id, exit 1 |
| `suite/progress.log` | `ccb0724bae27d33ea1d72af39a616afb3eb007a694051b204b7f419de772ca89` | base finished 22:18:08Z; tip finished 22:32:28Z |
| `suite/STOP-new-ids.json` | `fa11ad83732a477b9f0d719403a2773e8ee4c1aef081ebf679b5279eef034990` | base/tip/observed id lists; one new id |
| remote `suite/paper-base.log` | `a017c3360c1a4be3f2be465b9832069725a1b4ec928248dfd2f77dbbc9a6ac67` | preserved on host; hash recorded |
| remote `suite/paper-tip.log` | `c358e72713ea195dded18adb76053160db8c455f903c0d21718836615443f769` | preserved on host; hash recorded |
| `failure-excerpt.txt` | see manifest | failing assertion excerpt, target-function diff (empty), file diff summary |
| focused evidence JSONs | see manifest | `final_fixture`, `focused_tests`, `gate_a`, `launch_fixture`, `audit_readiness`, `watchdog`: all pass, 0 failed, 0 skipped |
| `focused/roster-probe.json`, `focused/watchdog-probe.json` | see manifest | roster 144 campaigns and watchdog release/heartbeat evidence |
| `evidence/gate-a-stub-rehearsal.json`, `evidence/launch-fixture-synthetic-focused.json` | see manifest | Gate A stub rehearsal and synthetic launch fixture evidence |
| `tasl7-post-state.txt` | see manifest | read-only post-STOP TASL-7 state at 22:37Z |

**Tests.** Focused Linux entries: 6/6 PASS, 222 passed, 0 skipped. Matched full suite: base 100
failed / 11 errors; tip 100 failed / 11 errors; STOP on 1 new FAILED id (no matched-suite receipt).
No repository code or pinned file changed, so no repository test suite was run locally.
**Review verdict:** not applicable to this evidence-collection report (no code or evidence
deliverable); independent review of Local R18 remains recorded at
`review-20261215-02-d3c-production-driver-r18` @ `9308c7d00` (ACCEPTED WITH MINORS).
**Required hashes:** evidence seal `da07b9bf…`; script b
`c153a367dc19e44bf1ef8fab11e9004194c1b3ba3349ff315b325005b48faec6`; root
`/home/dowling/r1_tracks/d3c_prod_r18_linux_receipts_20261215b`; refs `origin/main` `0a295f7b3…`,
`origin/coord/coordinator` `720b060e9…`, `origin/coord/compute` `7fc2c59e3…`, planning revision
`d24a0159…`.

Publication to `main` belongs to the coordinator; this report is on its own branch
`compute-report-20261215-10-linux-receipts-b-stop` and on `coord/compute` only. No new remote
submission, intent or job ID was created; no duplicate of attempts a/b or watchdog jobs was started.
