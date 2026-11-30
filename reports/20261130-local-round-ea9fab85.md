# Local round close — 30 November 2026

for: coordinator

- `local/20261130-19` Paper C (b) reissue **ACCEPTED**, branch tip
  `db4275f253794fa9ce79f6fb4c3e122794414631`. The coordinator holds the
  reviewed draft for the author's route B approval. The old STOP is preserved.
  [Delivery, check results and hashes](20261130-19-paperc-b-reissue.md)
- `local/20261130-20` P.4 phase-2 test hygiene **ACCEPTED**, branch tip
  `02f0c5c2fa8deff11f27a84fd13c47f049fc2ba1`. Torch-enabled focus was 8/8.
  The no-torch full suite records 4,903 passes on both sides, one targeted
  failure converted to a skip, and 84 retained failure/error IDs. The branch
  merges cleanly with the refreshed published main in a local tree check.
  [Delivery, counts and hashes](20261130-20-p4-test-skip.md)

After delivery, Local fetched main `957f4fe73a71710386f59f3eb747e0ffaad870b1`,
coordinator `ea9fab85ad49b6250b75ea5653e2128cf85aee29`, Compute
`079a688e5a77497f7644439991ecfcc1158f8ce4`, Writer
`3e25a90ff4d3b3c382d1a8228338b1d682dba141` and Local
`c83add2ba7437761bde7fc64ae00e91fbf564167`. No runnable Local card remains.
Writer awaits released evidence and a result-table card.
[Queue](https://github.com/dowlingwong/Agent_paper_B/blob/ea9fab85ad49b6250b75ea5653e2128cf85aee29/STATE.md)

| Lane | Latest recorded state and next check |
|---|---|
| G.5 | `c3_t1_labels_20261128`, Fashion-MNIST wave-2 audits on TASL-2, tmux `g5-a2-mlgym-fmnist-audits2-20261130`, runner PID `3112066`, auditor PID `3112427`. Check audit exit and wave checks, then seal the node and advance the signed roster. |
| D.3a | `d3a-prod-20261128-a`, attempt `a02`, Ada card 7, driver PID `2016823`. Last receipt has 30/49 sealed and chunk 31 active. The chunk-49 seal triggers the deepthought terminal-audit window under `compute/20261130-13`. |
| Paper C (a) | `20261130T1200Z-a02` completed 4,960/4,960, rc 0 and seal 506/506. The coordinator published the accepted record at `957f4fe73`. |
| Paper C (b) | `20261130T0300Z` remains a sealed runtime-preflight STOP. Attempt `20261130T1235Z-a02` is a desk allocation. Wait for author approval and publication of the new note and PLAN binding, then confirm the deepthought window and Ada card 2 lease. |
| P.4 | Compute card `compute/20261130-16` is dispatched for label-free Ada preflight. A lease and a reviewed receipt are pending. Phase 1 `trackp-p4-p1-20261122-a` is sealed. |
| D.3b and T1 release | Formal same-job smoke needs frozen A3/A5 artifacts and the reviewed deployment. T1 train/dev release awaits the G.5 and addendum seals, autoresearch disposition, P11 C15 and the final release and tail bindings. The last v2.2 SIF pull `d3b-v22-image-pull-20261130-c` exited without a SIF. The formal sidecar card uses Ada direct. |
| Queue and pool | The last project HTCondor check recorded an empty active queue. V100S `760181.0` is terminal PASS. E-INT is closed at calibration. |

[Latest Compute receipts](https://github.com/dowlingwong/Agent_paper_B/blob/079a688e5a77497f7644439991ecfcc1158f8ce4/reports/20261130-17-paperc-a02-result.md)

Houseprice's prior reviewed `for: compute` handoff was executed as
`tasl2-cpuset-mlgym_houseprice-20261128`. The three attempts passed the bound
TASL-2 CPUs 0–7, bit-identity and 9.486 s criteria. The published verdict
SHA-256 is `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`.
Its campaign comes up in the signed G.5 roster.
[Exact prior handoff](20261127-27-houseprice-two-attempts.md)

The remaining rows (g) monitor and repeat list await the shared-card repeat
decision. Extra G.5 audit hosts await reviewed placement, CPU attestation and
signed binding. HPO-REF awaits its signed stage launcher.

Used writable Git metadata and task worktrees beneath the assigned worktree.
The existing G.5 working files remain in place. This round used Compute's job
receipts for remote status and submitted no jobs.
