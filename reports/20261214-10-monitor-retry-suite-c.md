# `compute/20261213-10` — matched-suite rerun and launch-07 preparation started

**Task.** `compute/20261213-10` (D.3c engineering smoke), coordinator card of 14 Dec ~20:55 on
`origin/coord/coordinator` `3f2eaa6d050d1d6d522981ec70c5797e42d9f127` (refetched heartbeat
`4303d89d7159927626046b583fa9019cea2180d3`): monitor-retry tier-E ACCEPT `d0428111`,
conditional on matched suite; launch-07 preparation may start (no proposer).

**Base SHAs at start.** `origin/main` `deafcc64fed70f1b196ef44591380caea0459d38`;
`origin/coord/coordinator` `3f2eaa6d050d1d6d522981ec70c5797e42d9f127`;
`origin/coord/compute` `442c8ee68f303405b79da42ba58b2c8a6daa928f`; planning revision
`origin/codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`. Driver
branch `compute-20261214-10-monitor-retry` @
`c4a3a538d4accf47fe0251a0c954635ed9ed3747` (tree `3845db60fc0dcf433b713527497ee025a2c3b497`).

**Next action stated before work.** Collect `d3c-monitor-retry-suites-20261214b` terminal state
and report the matched-suite compare; diagnose the single new failure ID; if it is an
environment omission, run a corrected matched-suite job with the same commits and report it;
in parallel start launch-07 preparation (prior-attempts-v7, runtime-07, launch-07,
run-launch-07.sh, addendum H draft, Gate A incl. full 4-arm stub rehearsal; no lease, no
proposer).

## Job b terminal and diagnosis

- `d3c-monitor-retry-suites-20261214b` finished `DONE 2026-12-14T19:48:21Z` on TASL-2
  (root `/home/dowling/r1_tracks/d3c_monitor_retry_suites_20261214b`; `SHA256SUMS` sha256
  `b47e800ee1e6451e0e4046200c0f92b99c1623aa540e805fd547744b63cdcb52`; `compare.json` sha256
  `38bfa59ebb888e74f19e6a61a9b3cdf19b2a8095e91a757e92bc8f598959dd44`). Focused 14 lanes
  PASS, 0 skips.
- Paper matched suite at `c4a3a538d`: base `8d7b1a3e` 59 failed / 6 errors / 5,958 passed /
  145 skipped; tip `c4a3a538d` 59 failed / 6 errors / 6,413 passed / 138 skipped. `new=[r1/tests/test_c3_release_prerequisites.py::test_actual_signed_c1_row_and_committed_receipt_shape]`.
- **Cause of the one new ID: test-environment omission, not the driver commit.** The fresh
  `paper_tip` clone fetched only the driver branch; it did not fetch
  `refs/heads/c1-chain-checkout-20261210`, which that pre-existing test resolves in
  `refs/remotes/origin/c1-chain-checkout-20261210` (`git rev-parse` failed; traceback in
  `suite/paper-tip.log`). Earlier matched-suite scripts (e.g.
  `d3c-route1-rt-20261214a`) fetched this ref explicitly into both paper clones. The base
  `8d7b1a3e` predates that test file; the failure is not caused by a change in `c4a3a538d`
  (which touches only `r1/c3/d3c_smoke.py` and `r1/tests/test_d3c_smoke.py`).
- Job b root and all logs are preserved unchanged. Evidence copied under
  `reports/20261214-10-monitor-retry-correction/evidence/job-b-env-defect/`.

## Corrected matched-suite job c

- Submitted as `d3c-monitor-retry-suites-20261214c` on TASL-2 (tmux pane `%24`, pane pid
  `2931295`; root `/home/dowling/r1_tracks/d3c_monitor_retry_suites_20261214c`; script sha256
  `18e70e8124451738a8448f3cb099dea1defd09ecd12bf331f363c934aacf0b55`). Intent recorded before
  submission; submitted entry recorded.
- Same paper tip `c4a3a538d` / base `8d7b1a3e` and harness `51c4a169`; the only change is
  fetching `refs/heads/c1-chain-checkout-20261210` into both clones. Focused lanes copied from
  job b (same tip/harness, 0 skips); only the paper matched suites rerun.
- At report time the base suite was running; `DONE` absent. Do not resubmit; collect terminal
  state, `suite/compare.json` and seal next.

## Launch-07 preparation started (no lease, no proposer)

- Fresh delegated scopes created on TASL-2: driver
  `d3c-smoke-launch07-driver-20261214a.scope` with `tmux -L d3c-l07` (pane pid `2935598`) and
  worker `d3c-smoke-worker-launch07-20261214a.scope` (8 GiB / swap 0), siblings under
  `app.slice`; TASL-2 GPU idle, TASL-7 free (no proposer).
- Job `d3c-launch07-prep-20261214a` running in `tmux -L d3c-l07` window `prep` (pane `%1`, pane
  pid `2943645`, inside the driver scope); root
  `/home/dowling/r1_tracks/d3c_launch07_prep_20261214a`; prep script sha256
  `a7d7d543ab837d20599024bbee285a1c4d2b83d4db1b2947a27d349628215ebc`; builder
  `build_launch07.py` sha256
  `6bcc5afc563bc54c147daf46bd18d7a2b93c57b08b62e9fc0f16fa18cb82d730`. Intent recorded before
  submission; submitted entry recorded.
- Progress at report time: fresh checkouts at `c4a3a538d` / `51c4a169` PASS; all 9 focused
  lanes PASS with zero skips (fixture-static 5, fixture-launch 1, feature-bytes 18,
  audit-readiness 12, smoke-driver 68, smoke-runner 20, launcher 27, noise-floor 2, t0-identity
  2); feature-byte digests PASS; final-fixture receipt
  `c556f7c0181c8a163dc464da7991420dad832c69df7e0cf1293e127fd74e3c34`; negative mismatched
  launch-spec refused. Prep is waiting for corrected job c `DONE`, then builds
  prior-attempts-v7, runtime-07, launch-07, launch fixture, addendum H draft and runs Gate A
  (static + driver dry walk without live proposer + fork/join probe + full 4-arm stub rehearsal
  + tamper/extra-symlink refusals).

## Review verdict, hashes, journal

- Review verdict: no new code unit this round; tier-E acceptance of driver `c4a3a538d` is
  `d0428111995da08d6fafc04cdc984442e178591d` (conditional on matched suite). Launch-07 Gate A
  result and addendum H hashes are pending; no Gate B request yet.
- Journal: `d3c-monitor-retry-suites-20261214b` terminal recorded `DONE_ENVIRONMENT_DEFECT`;
  `d3c-monitor-retry-suites-20261214c` `submitted`; `d3c-launch07-prep-20261214a` `submitted`.
  No other active intent; older suite jobs terminal; TASL-7 no tmux/gpu0.lock; Ada/deepthought
  no Paper B jobs.

## Idle, running elsewhere and blocked

- **Running (ours):** `d3c-monitor-retry-suites-20261214c` (TASL-2 CPU matched suite);
  `d3c-launch07-prep-20261214a` (TASL-2 CPU prep/Gate A, waiting for job c).
- **Idle:** TASL-2 GPU (394 MiB, no compute apps), TASL-7 (48 MiB, no apps/tmux/lease), Ada,
  deepthought/ETP for Paper B.
- **Blocked:** coordinator merge of `c4a3a538d` + PLAN row `R1-D3C-MONITOR-RETRY` waits on
  corrected matched-suite PASS; fresh TASL-7 proposer and Gate B wait on launch-07 prep and
  that row. `compute/20261213-13` remains blocked on unsigned pilot declaration pins and Local
  runner integration. Stale boot items `20261126-00`, `20261126-04` and G.1b remain superseded.

## What the next round should check

1. Job c terminal: `DONE`, `suite/compare.json` (`new_failure_error_ids=[]`), seal; report the
   compare at once so the coordinator can merge and publish `R1-D3C-MONITOR-RETRY`.
2. Prep job terminal: `DONE` with `gate_rc=0`; collect `BUILD_SUMMARY.json`, addendum H draft,
   runtime-07/launch-07/run-launch-07.sh hashes, `gate-a-07.txt`, rehearsal seal. If prep
   stopped earlier, read `driver.log`/`gate-a-07.txt` and report the STOP.
3. After row publication and Gate B: start fresh TASL-7 proposer, rebind runtime-07/launch-07/
   addendum H, rerun Gate A on final/published bytes, then launch-07 only on explicit go.

Branch: `compute-report-20261214-10-monitor-retry-c` (this report; fast-forward to
`origin/coord/compute`).
