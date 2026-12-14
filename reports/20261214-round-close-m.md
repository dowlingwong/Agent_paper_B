# Compute round close (14 Dec, round m) — launch-07 prep PASS; Gate B + fresh proposer next; no other runnable card

**Task.** `compute/20261213-10` (D.3c engineering smoke, launch-07 preparation).
**Base SHAs at start.** `origin/main` `739534f4d3a29ed5a30557fb7fd16620d7106bbe`;
`origin/coord/coordinator` `b587073f859b877882858371046c1e85c76992ba`;
`origin/coord/compute` `1bb2c9d84a506fce2f60b77bd8ded263b6096d14`; planning revision
`d24a0159efe51d4ca382e2299a9fb592050d93fa`.
**Next action stated before work.** Report job d terminal compare, then resume launch-07
preparation with the `R1-D3C-M9-RACE-EXCLUSION` coded; collect bindings and Gate A; report for
Gate B. No lease, no proposer. Assigned worktree preserved untouched; this round used a
separate clean checkout at `$PAPERB_COMPUTE_STATE/wt-launch07-prep-20261214T2100Z`.

## Delivered this round

| Report | Content | Branch tip on `origin/coord/compute` |
|---|---|---|
| `reports/20261214-10-monitor-retry-suite-d.md` | job `d3c-monitor-retry-suites-20261214d` terminal `DONE 20:37:06Z`, matched suite PASS 0 new / 0 missing, seal facts; prep b submitted | `d566c7f920a2acaa30f41e95e2e257644974e250` |
| `reports/20261214-10-launch07-prep.md` | prep job `d3c-launch07-prep-20261214b` DONE `20:58:15Z` `gate_rc=0`; focused 9 lanes 0 skips; matched-suite binds job c under `R1-D3C-M9-RACE-EXCLUSION` with job d corroboration; Gate A static + dry walk + fork/join probe + 4-arm stub rehearsal PASS; addendum H draft + all binding hashes | `5f9882cebcaafc52527bd76605f1ad71928a4d79` |
| this file | round close | final branch tip |

- **Gate A rc=0**, attempts `[1..6]`, out root `launch-07` absent, rehearsal 8/8 arms PASS,
  tamper/extra-symlink refusals PASS. No lease, proposer, GPU worker, model call or protected
  read.
- **Binding hashes for Gate B:** addendum H draft `bb7a4b62…`; runtime-07 `f13442cc…`;
  launch-07 `8cd600a7…`; prior-attempts-v7 `08fe2d67…`; final fixture `3fb8bc5a…`;
  launch fixture `b5e55cae…`; matched-suite receipt `e27e7893…`; snapshot policy `cf5a3d38…`;
  paper pins `d2939fe7…`; harness pins `9b389949…`; run-launch-07 `6bcd19cb…`.
- **Journal:** prep b `intent` then `submitted` recorded (`d3c-launch07-prep-20261214b`, pane
  `%2` pid `3136220`); terminal facts in `DONE`, `run-record.txt`, `BUILD_SUMMARY.json`,
  Gate A and the report. Job c/d terminal facts in their reports and roots. No duplicate test
  job.
- **Seal observation:** job c, job d and prep b manifests each mismatch only the final log
  (`run.log` / `driver.log`) because the script appends the `DONE`/tee tail after computing the
  manifest; all other entries verify and the binding/rehearsal seal is rc 0. Preserved unchanged
  and disclosed in the prep report.

## Idle, running elsewhere and blocked

- **Running (ours):** none. TASL-2 tmux `d3c-l07` has only anchor pane `%0` (pid 2935598);
  both scopes active; GPU 402 MiB / no compute apps.
- **Idle:** TASL-7 (48 MiB, no apps/tmux/lease); deepthought/ETP (0 `dwong` condor jobs;
  preserved foreign pytest PID 3951598 untouched); Ada (foreign apps only, no Paper B job).
- **Blocked (next dependency):** `compute/20261213-10` waits on the coordinator's Gate B verdict
  on draft addendum H and bindings. After ACCEPT: fresh TASL-7 proposer under `gpu0.lock` +
  adapter, rebind only proposer-derived fields (runtime-07 / launch-07 / addendum H),
  regenerate `run-launch-07.sh`, final Gate A, publish H, explicit "D.3c launch-07 go", then
  launch once inside `tmux -L d3c-l07` and release the proposer on STOP/end.
  `compute/20261213-13` stays blocked on unsigned pilot declaration pins / Local runner
  integration (after D.3c launch work in the card order). Stale boot items
  `compute/20261126-00`, `compute/20261126-04` (kit c1) and G.1b remain superseded.
- **No runnable compute card remained at close.** Next round should fetch
  `origin/coord/coordinator` for Gate B and any new card, and re-check TASL-7/TASL-2 occupancy
  before a fresh proposer.

Branch: `compute-report-20261214-10-launch07-prep` (this round's reports and evidence;
fast-forwarded to `origin/coord/compute`).
