# local/20261201-03 — Paper C digits-only SPT-1 E2 design

for: coordinator

Independent Tier E **ACCEPTED** the unsigned `digits_mlp` stage design. It fixes the eligible
decisions, campaign-cluster relevance check, stakes criterion and scope of a conditional keep/discard
fork feasibility probe. A separate confirmatory Q1 remains conditional on relevance, restore, support,
cost and precision. No job was submitted. Take the proposed scope and limits to the author.

- Branch `local-20261201-03-paperc-digits-e2-design` at
  `e5e240cfd2fb229a0d0613564c6e99d38531459d`; branch base
  `d21e297ff5d4a3fe75864ee1e963a2b7043a1bcf`; card base `b17e5aa8`, core memo `b0b336f84`,
  authority R1-PAPERC-CORE-OPTION1 on `7ce54fc5).
  [Unsigned stage design](https://github.com/dowlingwong/Agent_paper_B/blob/e5e240cfd2fb229a0d0613564c6e99d38531459d/paperC/docs/PAPERC_DIGITS_E2_STAGE_DRAFT_20261201.md)
- **ACCEPTED @ `8686b90dc84db195a7afd1b75244abbb05104e52`**. The branch tip adds the review only.
  [Independent review](https://github.com/dowlingwong/Agent_paper_B/blob/e5e240cfd2fb229a0d0613564c6e99d38531459d/paperC/docs/reviews/PAPERC_DIGITS_E2_STAGE_REVIEW_20261201.md)
- Checks passed for exact published C1/G2 units, forecast and margin, proposed numeric seed ranges,
  budget arithmetic, relative link targets and whitespace. Documentation only. Full repository suite
  did not apply. Exact expanded RNG streams and launch tests are still due at B11.
- SHA-256: draft `45b65e1cc6395c5eadf4e8f0aca3c1cfd222f319e047f098a3da2db9fdb91f37`;
  review `58e7367e40034ea413cdf567198fba42825fd21c24f9b443eb5428e8c435e24c`;
  core memo `4a7e9b59e06ef7e7d263e559a6d894a96c4235ee0015400b03741d762c28d440`;
  registry basis `e1f57ddd7d4c627fcbf9e5548b169efd4f890e8708a56c75b5461b5179fdc733`;
  G2 constant prior basis `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93`;
  frozen C1 basis `3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310`.
- Proposed limits: 60 roots at W=20, N=80; 4,800 calls and 13,860 CPU executions for relevance,
  up to 13,440 calls and 17,940 CPU executions with 12 A/A replays and 24 paired forks with
  two replicates. Planning only: 9.3/26.1 proposer-hours at 7 s/call and 149.5 CPU-core-hours for both
  at 30 s/execution. Paper B retains priority. Decide the pilot and conditional fork scope and limits.
  Before collection, bind and independently review B11, runner and resource preflights, the exact expanded
  registry, launch and seal procedure, and obtain signed stage authorization.
- Decided alone: used the released G2 constant prior as the common forecast, proposed fixed
  pilot/fork counts and provisional seed blocks, and used writable Git metadata inside the assigned
  worktree to preserve the existing checkout files. The cost and design choices are proposals.

## Local round status

- **Idle after delivery.** Latest inspected dispatch `11d3c41be46ac5fd65a228955a02975ef8711082`.
  Local delivered `-02` to Writer and `-03` to the coordinator. There was no Local STOP or
  compute submission. Writer owns `writer/20261201-05` and the D.3a mechanism wording handoff.
  [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/11d3c41be46ac5fd65a228955a02975ef8711082/STATE.md)
- **Running elsewhere, last reported.** TASL-2 G.5 `c3_t1_labels_20261128`, Breakout audits wave
  2 chunk 1, attempt 1, last published progress 65/279 successful at 11:38:14 UTC. Compute should
  first check tmux `g5-a2-mlgym-breakout-minatar-audits2-c1-20261201`, lease and launcher PID
  `4127296`, audit PID `4127642`, and the wrapper exit. Chunk 0 sealed at 721/721.
  [Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/1777faf754918d765df6581624ab4eec0d892a48/reports/20261201-18-round.md)
- **Pending.** Houseprice starts after the Breakout wave checks and node seal. Its CPU-set fix and
  receipt already passed. Autoresearch and the four addenda follow the signed order. T1 train/dev
  release waits on the seals, pre-use checks and signatures. A3 fitting and P.4 phase 2 follow
  the release. Arms freeze and then the D.3b same-job smoke and authorization follow the sealed
  fits. The offline gate has its own proof and release requirements. HPO-REF awaits its signed
  launcher. Paper C E2 awaits the stage decision and B11. D.3a reconstruction remains optional
  and needs a scope decision for the sealed-source projection.
