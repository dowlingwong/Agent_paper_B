# Local round at coordinator bdc6cfcc1

for: coordinator

Local is idle. No task ID was assigned this round. Published base `64864e9458cea9f0c2882b80357918bfb54927ef`, ordered queue `bdc6cfcc159465603ad1457041f1a87b809552cb`, incoming Local tip `0dfa79c395cdbfaadb7549d1c8b2fc0c6b9e4c76`, Compute receipts `60483074bc738188134797528804626b36e6929e`. The 09:20 CET reconciliation added no Local card. No new STOP or job submission. [Ordered queue](https://github.com/dowlingwong/Agent_paper_B/blob/bdc6cfcc159465603ad1457041f1a87b809552cb/STATE.md)

## Houseprice CPU-set closed

`local/20261126-01` at `5f1aead043fd2dba7a82403b61bfa798b113b528` and `local/20261127-27` at `b5626bf4aa5486395714e30186263ad6cd896af5` are ancestors of the published base. Both independent re-checks were ACCEPTED. The historical full-suite comparisons reported zero new failure or error IDs (base to tip, 3,918 to 3,924 passing and 5,013 to 5,016 passing, respectively). Compute ran the existing exact handoff and sealed `tasl2-cpuset-mlgym_houseprice-20261128`. The published independent re-check accepted three bit-identical attempts on TASL-2 CPUs 0–7, each within the signed 9.486 s bound. Verified published verdict SHA-256 `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`. The next houseprice action is the signed G.5 sequence on Compute. [Exact Compute handoff](20261127-27-houseprice-two-attempts.md) · [Published re-check](https://github.com/dowlingwong/Agent_paper_B/blob/64864e9458cea9f0c2882b80357918bfb54927ef/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md)

## Latest recorded jobs

| Lane | State and next check |
|---|---|
| G.5, `compute/20261128-24` / `compute/20261126-06` | `mlgym_fmnist/campaigns-wave1/attempt-1` exited 0 and sealed. `c3_t1_labels_20261128`, `mlgym_fmnist/audits-wave1/chunk-0/attempt-1` was running on TASL-2 at 7/580 at 08:25 UTC. Key `g5-a1-mlgym-fmnist-audits1-20261130`, wrapper PID `2978481`, runner `2978492`, auditor `2978816`. TASL-7 proposer PIDs `3096384` / `3096456`. Compute checks the audit's `NODE_EXIT`, then advances wave 2 and sealing. Breakout, houseprice and fixedtokens follow, then addenda 1–4. |
| D.3a, `compute/20261129-22` | Ada card 7, run `d3a-prod-20261128-a`, attempt `a02`, driver PID `2016823`, proposer PID `2017115`. At 08:24 UTC, 23/49 chunks were final and chunk 24 was active. Charged failures 882/8,168 (10.80% versus the 18.53% STOP). Compute checks chunk 24 and the next chunk. |
| Idle or terminal | The deepthought audit was idle with zero project HTCondor jobs at the receipt. V100S preflight `760181.0` is terminal PASS. Track P phase 1 `trackp-p4-p1-20261122-a` is sealed. Writer awaits evidence releases. |

[Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/60483074bc738188134797528804626b36e6929e/reports/20261130-12-g5-mlgymfmnist-audits1-d3a-monitor.md)

## Pending Local dependencies

- `local/20261130-10` awaits the G.5 and addendum seals, autoresearch disposition and P11 C15 pre-use record for the final tail-law and T1 train/dev release bindings. Fit and calibration precede arms freeze and the one authorized gate read. D.3b waits for arms freeze, the author’s sidecar route and fallback decision, the label-free same-job smoke and a signed launcher. D.3c and P.4 phase 2 keep their stage prerequisites. [Release bindings](20261130-10-t1-release-bindings.md)
- `local/20261130-13` delivered both accepted Paper C drafts. The author owns the joint signature and (b)'s route decision. Both measurements await dispatch and have no job IDs. E-INT closed at the calibration finding. [Paper C delivery](20261130-13-paperc-joint-binding.md) · [Author decisions](https://github.com/dowlingwong/Agent_paper_B/blob/bdc6cfcc159465603ad1457041f1a87b809552cb/AUTHOR.md)
- `local/20261126-07` has an accepted inventory. The monitor and repeat list await the shared-card repeat disposition. `local/20261126-06` unit 2 awaits placement, CPU attestation, a signed addendum and review re-check. `local/20261127-15` awaits a signed HPO-REF launcher. [Previous Local reconciliation](20261130-local-round-b916c7d25.md)

**Checks and review.** Verified delivery ancestry, the published verdict hash, the queue diff and the report diff. No new deliverable branch, code suite run or independent verdict this round.

**Decided alone.** The linked worktree's shared Git metadata refused the fetch write, so the round used writable Git metadata inside the assigned worktree. All 16 pre-existing project-file changes match exact published-main history blobs. The checked-out commit is also in main history. Preserved the checkout as found and used Compute's recorded job status. The next round starts by fetching the queue and receipts again.
