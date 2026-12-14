# `compute/20261213-10` — job c race failure, prep STOP, duplicate-free rerun job d

**Task.** `compute/20261213-10`, coordinator card 14 Dec ~20:55 on `origin/coord/coordinator`
`3f2eaa6d050d1d6d522981ec70c5797e42d9f127` (refetched heartbeat `4303d89d`).
**Base SHAs at start.** `origin/main` `deafcc64fed70f1b196ef44591380caea0459d38`;
`origin/coord/coordinator` `3f2eaa6d050d1d6d522981ec70c5797e42d9f127`; `origin/coord/compute`
`442c8ee68f303405b79da42ba58b2c8a6daa928f`; planning revision
`d24a0159efe51d4ca382e2299a9fb592050d93fa`.

**Next action stated before work.** Collect corrected matched suite c; let launch-07 prep
build and run Gate A; report the compare and prep hashes.

## Result (five lines)

- **Job c matched suite terminal with one documented race ID.** `d3c-monitor-retry-suites-20261214c`
  finished `DONE 2026-12-14T20:21:51Z` (`pane %24`, pid `2931295`, script sha256
  `18e70e8124451738a8448f3cb099dea1defd09ecd12bf331f363c934aacf0b55`). Base
  `8d7b1a3e` 59 failed / 6 errors / 5,958 passed / 145 skipped; tip `c4a3a538d` 59 failed /
  6 errors / 6,413 passed / 138 skipped. `new=[r1/tests/test_c3_a4_run.py::test_proc_reader_reads_live_linux_process]`
  — the fork/exec race documented in `R1-D3C-M9-RACE-EXCLUSION` (passes 17/20 at base and
  19/20 at tip; neither the test nor `a4_run.py` changed between the commits). This run's base
  happened to pass it and tip failed it, so it appears as a new FAILED id; job b had the opposite
  (base failed, tip passed). This is not caused by `c4a3a538d`.
- **Launch-07 prep stopped before building any binding.** Prep job
  `d3c-launch07-prep-20261214a` (`pane %1`, pid `2943645`, root
  `/home/dowling/r1_tracks/d3c_launch07_prep_20261214a`) passed its fresh checkouts, all 9
  focused lanes (0 skips), feature-byte digests and final-fixture receipt
  `c556f7c0181c8a163dc464da7991420dad832c69df7e0cf1293e127fd74e3c34`, then exited at its
  own `STOP: new FAILED/ERROR ids` check on job c's race ID. No `launch-binding/launch07`
  directory was created; `launch-07/paper` and `launch-07/harness` clean checkouts and the
  prep root are preserved; the new TASL-2 scopes remain active; no lease/proposer.
- **Rerun job d launched (new attempt, no duplicate).** `d3c-monitor-retry-suites-20261214d`
  on TASL-2 (`pane %25`, pid `3030914`, root
  `/home/dowling/r1_tracks/d3c_monitor_retry_suites_20261214d`; script sha256
  `cd4ef9bb3f6a696e88e20d8b34acef13aef624624d0b35df1662cdbd691b96a1`), same paper base/tip,
  harness, c1-ref fetch, and focused-copy rule as job c. Intent recorded before submission;
  submitted entry recorded. Do not resubmit.
- **Journal updated:** c `DONE_RACE_FAILURE`; prep `STOP`; job d `submitted`.
- **Review verdict / hashes:** no new code; tier-E `d0428111` still conditional on a matched
  suite with zero new FAILED/ERROR ids. Prep binding hashes are not yet produced.

## Idle, running elsewhere and blocked

- **Running (ours):** `d3c-monitor-retry-suites-20261214d` (TASL-2 CPU matched suite).
- **Idle:** TASL-2 GPU (402 MiB, no apps), TASL-7 free, Ada has foreign apps/no Paper B job,
  deepthought has only the known preserved foreign pytest process.
- **Blocked:** coordinator merge of `c4a3a538d` and PLAN row `R1-D3C-MONITOR-RETRY` waits on
  job d PASS; launch-07 prep rerun then Gate A/build/Gate B; fresh proposer only after Gate B.
  `compute/20261213-13` remains blocked on unsigned pilot pins / Local runner.

## What the next round should check

1. Job d terminal: `DONE`, `suite/compare.json`, seal, paper base/tip logs; report compare at
   once. If flaky race repeats as new, collect a 20x base/tip diagnostic per the M9 precedent
   before any decision.
2. Rerun launch-07 preparation in a fresh root using job d logs (existing `launch-07`
   checkouts/scopes can be verified and reused; no deletion), then collect binding hashes and
   Gate A result.
3. After matched PASS + published row + Gate B: fresh TASL-7 proposer, rebind, final Gate A,
   launch-07 only on explicit go.

Branch: `compute-report-20261214-10-monitor-retry-c` (this report; fast-forward to
`origin/coord/compute`).
