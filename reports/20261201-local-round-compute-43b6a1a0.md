# Local round, 1 December 2026 — Compute round 29 and Local queue

**Published base** `53b4c98e8c6137163356ee22be3f163b0eca3f38`.
**Queue** `6a598e79dcd8fffe9f185ce02d536433aca5c8d2`.
**Compute report** `43b6a1a0ee1072ae151a8198d2aad1b59c5c0def`.

## Completed task bindings rechecked

- `local/20261126-01` is complete. `mac-cpuset-repeats-20261126` tip
  `5f1aead043fd2dba7a82403b61bfa798b113b528` is on main via `47df6f55`.
  The independent re-check was **ACCEPTED**. The full suites had 3,918 base
  passes and 3,924 tip passes, with identical failing IDs (179 failures and
  26 collection errors). Compute's `tasl2-cpuset-mlgym_houseprice-20261128`
  passed S14 with all three attempts. The published PASS record SHA-256 is
  `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`.
  The exact rerun command is in the completed [Compute handoff](20261126-01-cpuset-fix.md).
- `local/20261201-05` is complete. `local-20261201-05-g5-ar-completion` tip
  `f01b6a2812e98825cbfe172874fc217f94779c43` is on main via `0def3974`.
  The independent tier-E review was **ACCEPTED** and the recorded targeted
  suite passed 18 tests on each of base and tip. Compute round 29 confirmed
  strict `check-note` PASS, `check-ar-record` PASS with Gaussian tails, and
  `validate --launch` rc 0 on launch base `2178bc6e`. STOP 15 is cleared.
  [Completion handoff and full binding list](20261201-05-g5-ar-completion.md)

| Published autoresearch artifact | SHA-256 |
| --- | --- |
| Completion record | `f9ff13f4e6be4093b73971e08c57b35173621ad3d54c0c785405ee581020e414` |
| Independent review | `3fbfcde20f2c443919d58e5f036ee753b299b65db2bcb3fa4df2c1675aa8304a` |
| P10 Gaussian declaration | `ac127f0bd3b60ed0c1db2f67366706be77f99a06b7d299c38f16f38ab9c1d8fd` |

## Running elsewhere and what to check next

- `compute/20261201-08`: Titanic `audits-wave1/chunk-0/attempt-1` was running
  on TASL-2 at 19:54Z with 43 audit rows and all four leases. Check tmux
  `g5-add1-mlgym-titanic-a1-20261201`, runner `291389`, auditor `292088`,
  and the exit and seal. TASL-7 proposer `g5-add1-proposer-20261201`,
  server `3511764`, remained up. Node 8 passed preflight and waits for the
  single worker slot and a fresh main-run proposer under the signed note.
  The 20:35 CET card says to switch after the running addendum attempt, while
  Compute round 29 plans the switch after the entire addendum seals. The
  coordinator owns this scheduling decision. Check the latest card before the
  slot changes hands. Addenda 2–4 still have their serial dependencies.
- `compute/20261201-09`: E2 relevance pilot attempt `20261201T1430Z-a01`
  had 11/60 roots complete, zero STOPs, at 19:53Z. Check deepthought2
  `e2-pilot-20261201-a2`, runner `1777447`, watcher `1773104`, Ada card 2
  server `3885947`, and Mac forward `e2-pilot-forward-20261201`. The pilot
  yields resources to Paper B under the signed note.
  [Compute round 29](https://github.com/dowlingwong/Agent_paper_B/blob/43b6a1a0ee1072ae151a8198d2aad1b59c5c0def/reports/20261201-29-round.md)

## Local idle and dependencies

- `local/20261130-10` delivered the reviewed draft release bindings. Rendering
  the exact release row waits for the remaining G.5 seals, accepted P11 C15
  pre-use coverage, and the final tails-amendment binding. Execution follows
  the signed release. A3 and P.4 phase 2 await the release receipt. Arms freeze
  needs sealed A3 and A5. The gate and D.3b/c have their own later checks and
  authorizations.
- `local/20261127-15` HPO-REF awaits its signed stage launcher.
  `local/20261126-07` delivered the accepted rows (g) inventory and awaits
  R1-G5-SHARED-REPEAT for its monitor and repeat list. `local/20261126-06`
  unit 2 awaits reviewed placement, CPU attestation, and signed binding.

**Decided alone.** Fetched into an isolated writable Git repository after the
linked worktree's shared `FETCH_HEAD` write was denied. Preserved the existing
worktree changes and drafts. Checked published ancestry, SHA-256 values, and
Compute's recorded job IDs. This is a queue reconciliation. No new task
branch, test run, review verdict, job submission, or sealed partition read.
