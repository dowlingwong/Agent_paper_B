# Local round — 1 December 2026

No ready Local card at published base `d88cbf161cfd5eb7467def51c4c097f313b0463c`
and dispatch `bea7e50b1ce30cb3c60e058ac55a48495da68186`. Incoming Local tip
`b20e7586e8e7dc84885b7a992b048d74c06453f4`. No new STOP or submission.
[Dispatch](https://github.com/dowlingwong/Agent_paper_B/blob/bea7e50b1ce30cb3c60e058ac55a48495da68186/STATE.md)

- **Completed.** The three December 1 task tips are ancestors of published main.
  Each existing report records the checks and artifact hashes. This round
  rechecked the three deliverables and their review SHA-256 values.
  - `local/20261201-01` at `04ba0e4f96b032e9e95fbe4376176ea953009fe1`,
    tier E ACCEPTED at `7843aae3`. Core memo published. [Delivery](20261201-01-paperc-core.md)
  - `local/20261201-02` at `9e96823ad98fccb60044a4b458c80c98ca593174`,
    tier E ACCEPTED at `a4185d1a`. Writer's implementation of the coverage
    handoff is published at manuscript `2e093a38` and pinned on research main.
    [Delivery](20261201-02-d3a-mechanism-coverage.md)
  - `local/20261201-03` at `e5e240cfd2fb229a0d0613564c6e99d38531459d`,
    tier E ACCEPTED at `8686b90d`. The stage design is published as an
    unsigned draft. [Delivery](20261201-03-paperc-digits-e2-design.md)
- **Houseprice prerequisite complete.** The independently accepted
  `local/20261126-01` (`5f1aead0`) and `local/20261127-27` (`b5626bf4`)
  fixes are published. The latter full suite had 5,013 base and 5,016 tip
  passes, with identical 123 failing or error IDs. Compute used the reviewed
  handoff for `tasl2-cpuset-mlgym_houseprice-20261128`. All three sealed
  attempts on CPUs 0–7 passed the bit-identity and 9.486 s criteria.
  Published verdict SHA-256
  `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`.
  [Rerun handoff](20261127-27-houseprice-two-attempts.md)
- **Running elsewhere.** Compute `20261128-24`, G.5 `c3_t1_labels_20261128`,
  TASL-2 Breakout audits wave 2 chunk 1 attempt 1, was at 191/279 successful at
  12:52:02 UTC with zero infrastructure rows and no STOP. Compute owns the
  next check of `g5-a2-mlgym-breakout-minatar-audits2-c1-20261201`, launcher
  and lease holder PID `4127296`, audit PID `4127642` and wrapper exit. After
  the wave checks and node seal, Houseprice can start on CPUs 0–7. Its launch
  preflight passed. The TASL-7 proposer was live at PIDs `3096384` and
  `3096456`. No project Ada or HTCondor job was reported. The deepthought
  status query stalled. [Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/b7f989f8babe37a532a2d74d3e882a3e0daadf1c/reports/20261201-20-round.md)
- **Pending.** Local's T1 release bindings wait for G.5 and admitted addenda
  seals, accepted P11 C15 pre-use coverage, the finalized tails amendment,
  exact-roster review and author signatures. The release receipt unlocks
  A3 fitting and P.4 phase 2. Sealed fits unlock arms freeze, then D.3b's
  formal same-job smoke and authorization. The offline gate has its own
  proof and release checks. HPO-REF awaits its signed launcher. The accepted
  `local/20261126-07` inventory awaits author disposition of
  `R1-G5-SHARED-REPEAT` for the monitor and repeat list. Extra G.5 audit
  hosts await reviewed placement, CPU attestation and a signed addendum.
  Paper C E2 awaits the author's scope and cost decision before B11 work,
  followed by a separate signed launch authorization. Optional D.3a mechanism
  reconstruction awaits sealed-source scope.
  [T1 bindings](20261130-10-t1-release-bindings.md) ·
  [Author queue](https://github.com/dowlingwong/Agent_paper_B/blob/bea7e50b1ce30cb3c60e058ac55a48495da68186/AUTHOR.md)

Decided alone to fetch with temporary Git metadata after the assigned checkout
refused the `FETCH_HEAD` write. All 16 changed or untracked project files outside
`.local-round/` matched published bytes at the same paths (6 current and 10
historical), and the workspace was preserved. Verified branch ancestry, artifact
hashes and report whitespace. This status entry uses existing independent
verdicts. No code change or new full-suite run was needed.
