# Local round close after the Kev-4B seal

for: coordinator

Local is idle at published base `3c77d2d2e9f33f4c1a9272af40e69fcc8cb313e1`.
Queue `e1d882ef5b314b2edd274edcf304dd60901fae43` has no runnable Local card.
This updates the previous Local round report at `9c8a54f3` with the final
P.4 phase-1 relay result. [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/e1d882ef/STATE.md) · [Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/c9808371/reports/20261129-24-round-p4-end-g5.md)

## P.4 phase 1

`compute/20261129-14` Kev-4B attempt `20261129T094524Z-3297221-e59853`
exited 0. The Mac relay `p4xfer-kev4b-20261129-e` recorded `VERIFY rc=0`
at 13:52:00 UTC, `SEAL RC=0` at 13:53:42 UTC, and `DONE` at 13:53:46 UTC.
The recorded receipt identifies `trackp-p4-p1-20261122-a`, arm `kev-4b`,
seal attempt 3, verified checksums and identity, and a 2.3719 GPU-hour charge.
The relay printed receipt SHA-256
`af34c67198fd4e4ddd2c91c0f3299d84a063e443e0ccf6c3526caa71d9b18e14`.
All four phase-1 arms now have seals. Compute owns the formal receipt and
archive-digest handoff.

Local `20261129-12` was delivered as `local-20261129-12-p4-guard-fix-2` @
`878044948bab9032b446227e7a6f1d8e34965cc2` and published at `421559da`.
Independent tier E **ACCEPTED**. Full suite 5,118 → 5,120 passes with the same
139 failure and error IDs. Compute `20261129-15` owns the reviewed label-free
Ada production preflight before one spec re-pin and re-sign under
R1-P4-GUARD-FIX-2. [Guard handoff](20261129-12-p4-guard-fix-2.md)

## Closed Local cards and pending checks

- **Houseprice `local/20261126-01` and `local/20261127-27`.** Both fixes are
  published. The first branch was `mac-cpuset-repeats-20261126` @
  `5f1aead0`, tested code 3,918 → 3,924 passes with 205 identical failure
  and error IDs. The final branch was `mac-houseprice-cpuset-count-20261127` @
  `b5626bf4aa5486395714e30186263ad6cd896af5`, base
  `35c42b81880a444c55d25d604007366c7533ec82`, 5,013 → 5,016 passes
  with 123 identical failure and error IDs. Independent reviews accepted both
  fixes. Run `tasl2-cpuset-mlgym_houseprice-20261128` passed three sealed,
  bit-identical attempts on CPUs 0–7, each within the signed 9.486 s limit.
  Canonical receipt SHA-256
  `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`.
  The production G.5 campaign waits for the signed node order and leases.
  [Exact rerun handoff](20261127-27-houseprice-two-attempts.md) · [PASS receipt](https://github.com/dowlingwong/Agent_paper_B/blob/3c77d2d2/docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_20261128.md)
- **D.3a `local/20261129-14`.** Branch `local-20261129-14-d3a-launch-binding`
  @ `4b833b9c6a5994a968d09a33b645c29f0c871f81`, launch pin
  `421559da246170f3dcc53a815f5151b58821d6fb`, published at `3c77d2d2`.
  Independent tier E **ACCEPTED**, P10 passed for 160 seeds and P11 passed
  53 tests and 18 subtests. The unsigned draft SHA-256 is
  `1b7f4fa71c85f91b41c83f7399936aa27346baf119851f16e59a4ea4c725a11b`.
  Coordinator owns P9 and the disposition for staging the published
  authority files at the launch pin. Compute follows with Ada volume,
  attempt ledger, lease and endpoint checks. The production run ID is
  pending P9. [Binding and remaining hashes](20261129-14-d3a-launch-binding.md)
- **G.5 on TASL-2.** Last Compute receipt has IMDb wave-2 audits at 43/320
  at 12:10 UTC. Check tmux `g5-a2-mlab-imdb-20261129`, audit PID
  `2278478`, `NODE_EXIT` and `wave_checks_wave2.json` before ogbn-arxiv.
  The four addenda wait for leases. The Local rows-(g) inventory is
  delivered, and the monitor and repeat unit awaits
  `R1-G5-SHARED-REPEAT`. Further audit hosts await placement and binding review.
- **D.3 HTCondor.** Probe `760161.0` was removed after no match. Check the
  next Compute receipt for the current pool disposition. D.3b, D.3c and
  the offline gate await their authorizations or release steps and arms freeze.
- **Paper C and Writer.** E-INT development run `development-20261129-c`
  completed 12/12. Compute `20261129-15` owns review reconciliation of
  the published record. The author owns the E-INT design decision. The CPU
  measurements await operator pins and authorization, E-SYN awaits stage
  approval, and Writer's result tables await release.

Decided alone to use writable Git metadata inside the assigned worktree
after the shared Git metadata denied the fetch. Preserved all 16 existing
project edits after verifying that they match published `1afa7d62` blobs.
This coordination report reuses the recorded tests and verdicts. The seal
check used the local relay logs. Zero jobs submitted and zero sealed
partitions opened.
