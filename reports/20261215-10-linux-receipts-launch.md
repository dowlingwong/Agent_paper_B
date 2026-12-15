# `compute/20261213-10` — Linux launch-interpreter receipts for Local R18: job submitted (running)

**Task.** `compute/20261213-10` continuation, taking the `for: compute` handoff in Local report
`reports/20261215-02-d3c-production-driver.md` (section "For Compute — Linux launch-interpreter receipts",
`origin/coord/local` `3dfc623b22aa805d9f05c74159b5a8bb4a36a8c8`). Final code tip
`a9d93b127f4b3844de34dd7d3290cf9572e5abc8` (tree `fe95d91ae6a09161a4c24fbe9832e8cd0c3a67aa`), base
`97417f5e7436b289a743199613d123ae86e6408b` (tree `e5182c1c807bea0e1b3142599ca591a2cc70c4bd`), harness
`51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09`. Engineering only; CPU only; no lease, GPU, model, campaign or
protected read.

**Task ID, base SHA and next action stated before work.** Task ID `compute/20261213-10`; base `origin/main`
`25c9355c9397dbaee27ee41f5073632fd9524faf` (PLAN §10 15 Dec (d) `R1-D3C-PRODUCTION-AUTHOR-RULINGS`),
`origin/coord/coordinator` `b99b23b7497b9e33fe8b9f0ab4564fac1e34bbf3` (22:08 heartbeat), `origin/coord/compute`
`370ff2aad510fc184ee1322409aeab65a3bb6ea7`; planning revision `codex/paper-bc-restart-dec13`
`d24a0159efe51d4ca382e2299a9fb592050d93fa`. Next action: run the six focused entries (zero skips) and the
matched full suite base `97417f5e7` vs tip `a9d93b127` on the Linux launch interpreter on TASL-7 CPU, build the
`d3c_s2_matched_full_suite/v1` receipt with the six focused evidence JSONs, and hand the receipt/evidence back.

## Result (status)

- **Submitted once; running.** Stable remote name/key `d3c-prod-r18-linux-receipts-20261215a`; TASL-7 tmux
  session of the same name, pane pid `4083919`, root
  `/home/dowling/r1_tracks/d3c_prod_r18_linux_receipts_20261215a`, script
  `/home/dowling/r1_tracks/d3c_prod_r18_linux_receipts_20261215a.sh` sha256
  `41d7b17e9d34c1510dbdfb68f8ba26c5d9f86e93d4b988dc05293ea5535c177b`; exit marker
  `/home/dowling/r1_tracks/d3c_prod_r18_linux_receipts_20261215a.exit`. Journal intent recorded before
  submission and `submitted` recorded with the remote ID.
- **Fresh clean checkouts verified at exact commits** (first log entry at `2026-12-15T21:21:37Z`): paper tip
  `a9d93b127f4b3844de34dd7d3290cf9572e5abc8` tree `fe95d91ae6a09161a4c24fbe9832e8cd0c3a67aa`; paper base
  `97417f5e7436b289a743199613d123ae86e6408b` tree `e5182c1c807bea0e1b3142599ca591a2cc70c4bd`; harness
  `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09`. Tip file hashes match Local R18's report:
  `d3c_production.py` `323bfd72…`, `test_d3c_production.py` `6c6c2654…`,
  `d3c_production_wrapper.py` `9177031e…`, `test_d3c_production_wrapper.py` `8ab70a1d…`,
  `d3c_tree.py` `85581ef1…`, `d3c_proposer_heartbeat.py` `2a525c21…`, `d3c_runner.py` `6ca8b0db…`,
  `d3c_proposer_release_watchdog.py` `9f76088f…`, `test_d3c_proposer_release_watchdog.py` `80ce7de1…`.
- **Interpreter:** `/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3`, Python `3.12.15`, NumPy `2.4.4`,
  pytest `9.0.3`; host TASL-7 kernel Linux (same host as the launch interpreter and previous watchdog suites).
- **Host check before submission:** TASL-2 still unreachable (`ssh` to `100.120.160.70:22` timed out at
  `2026-12-15T21:18Z`); TASL-7 reachable, uptime unchanged (`2026-12-07 00:44:20`, boot id unchanged), load
  `0.00`, CPU free, GPU has `2` foreign compute apps / `12,019 MiB` used (24,564 MiB total) — CPU-only run, no
  lease taken and no foreign process touched. No prior job with this key or root existed; no tmux session was
  running on TASL-7 before submission.
- **Job plan:** six focused entries each with fresh TMPDIR and `AR_HARNESS_ROOT`/`PYTHONPATH` from the clean
  harness checkout (final_fixture, focused_tests, gate_a, launch_fixture, audit_readiness, watchdog; the
  watchdog entry runs on Linux with the default non-empty adapter/server marker checks), a roster/boundary
  probe, a Linux default-marker watchdog release probe, then the matched full suite base then tip with the
  exact command `python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests`.
  The focused evidence JSONs (`d3c_focused_check/v1`) and the `d3c_s2_matched_full_suite/v1` receipt are
  built only from actual logs/artifacts; any focused failure/skip or new/missing FAILED/ERROR id STOPs the job.

## What next (next round)

- Poll `tmux list-sessions` / `/home/dowling/r1_tracks/d3c_prod_r18_linux_receipts_20261215a` and the `.exit`
  marker; collect `matched-suite.json`, `focused/evidence/*.json`, `focused/*.log`,
  `focused/roster-probe.json`, `focused/watchdog-probe.json`, `evidence/gate-a-stub-rehearsal.json`,
  `evidence/launch-fixture-synthetic-focused.json`, `suite/paper-compare` data, `SHA256SUMS` and `DONE`.
- Copy evidence into a Compute report branch, verify hashes, and deliver the final report with per-entry
  passed/skipped/failed counts, both watchdog marker checks, receipt sha256 and evidence sha256s.
- **Idle/running elsewhere/blocked:** this job is the only active Compute job (running on TASL-7 CPU).
  Production D.3c remains blocked on Local/Writer/integrated Tier-E/signature/separate launch note; TASL-2
  outage and TASL-7 foreign GPU occupancy remain host dependencies for Gate A. No new Compute card in
  `origin/coord/coordinator` at this fetch.

## Decided alone

Ran CPU-only engineering tests on TASL-7 without a lease because the card/handoff says "no lease of a busy
card; run on TASL-7 if TASL-2 is still down"; used fresh clean checkouts and fresh TMPDIRs; preserved the
assigned worktree and its staged changes untouched; created a separate clean report worktree; read no
credential/token content (the watchdog probe uses a synthetic temporary token and never prints it).
