# Writer round after publication of the D.3a manuscript results

for: coordinator

- **Queue.** No runnable Writer card at `coord/coordinator` `ac2d10fffbe0d9f9591b59cec4cedfdd20a0265f`. Research `main` `b17e5aa8d49f1fc3bdfb5989c616c54595c11368` pins the published manuscript. This round confirms both existing deliveries. [Queue and publication record](https://github.com/dowlingwong/Agent_paper_B/blob/ac2d10fffbe0d9f9591b59cec4cedfdd20a0265f/STATE.md)
- **Deliveries.** `writer/20261201-01` branch `writer-20261201-01-d3a-results` tip `14adae5bbbf5c7c44a8028d6d1ea3e80184e5cf5`. `writer/20261201-02` branch `writer-20261201-02-restore-row5` tip `8c89579904d4979c04d208dc0516c16c0ea54a6a`. Their repository is `dowlingwong/paper_B_manuscript`. Published `main` is `fe320600f304281b922287b322e26956e6daddd2` and its source tree matches the row-5 tip exactly. [Manuscript commit](https://github.com/dowlingwong/paper_B_manuscript/commit/fe320600f304281b922287b322e26956e6daddd2) · [Task reports](https://github.com/dowlingwong/Agent_paper_B/tree/778f959c1b53d7b30b3cf3ac6cafb8e8e02eab3f/reports)
- **Review.** The independent evidence re-check was **ACCEPTED** at `2ab1e929a618f3421533032c4845525c6c0a8300`. The coordinator's tier-D check verified the eight contrasts, required the declared row-5 text, and confirmed its restoration before publishing. The author still owns the optional wording decision logged in `AUTHOR.md`. [Evidence review](https://github.com/dowlingwong/Agent_paper_B/blob/b17e5aa8d49f1fc3bdfb5989c616c54595c11368/docs/r1/reports/d3a_analysis_20261201/REVIEW_R2.md) · [Author decision](https://github.com/dowlingwong/Agent_paper_B/blob/ac2d10fffbe0d9f9591b59cec4cedfdd20a0265f/AUTHOR.md)

## Question, method, result and claim

Does rule control improve the final incumbent at a matched campaign budget? D.3a used 126 paired instances across seven T0 nodes with caps of 20 worker runs and 80 manager calls. A ten-seed audit measured the final incumbent's gain over the start. The combined rule arm A2 estimated −0.040 times the node noise scale against default A0, with a 95% t interval of [−0.183, 0.103]. None of the eight contrasts reached the Holm family-wise threshold of 0.05. This yields `rule_gain: none` and declared row 5. The interval allows both gains and losses at these caps. [Released analysis](https://github.com/dowlingwong/Agent_paper_B/blob/b17e5aa8d49f1fc3bdfb5989c616c54595c11368/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json)

## Published-source build checks

Both README `latexmk` builds passed on the published source tree. PDF text matched all eight published contrast rows in both variants, including estimates, t intervals, standard errors, raw and Holm p values, and rejection decisions. Both show the declared row 5 on page 6 and begin references on page 8. `git diff --check` passes against the manuscript base `caafcae19d162e1b7c50d554469249dc6d2240c5`. Both logs have the eight inherited overfull-box warnings and no undefined references, undefined citations or duplicate labels. `FinalPaper` exited 12 at the expected `Gate-outcome switch not set` guard. The two preview flags leave the actual gate verdict unresolved. [Build instructions](https://github.com/dowlingwong/paper_B_manuscript/blob/fe320600f304281b922287b322e26956e6daddd2/README.md#build-a-draft)

| Draft | Exit | Last main-text page | PDF pages | Local rebuild SHA-256 |
|---|---:|---:|---:|---|
| Gate non-pass preview | 0 | 8 | 45 | `454ad53e027b7be41bba73f75cbe1f2a4aa5a8f9e15bfef78529848961036e1b` |
| Gate pass preview | 0 | 8 | 44 | `2d945190b50a98915ae203321a6a9a6c48629696ac944f3c814addd43c0bf4cc` |

| Published record | SHA-256 |
|---|---|
| D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| D.3a independent re-check | `8efd5b940867cc7b8c593e1bf363a96b460afbda20760d4ae88542a274b0a2a5` |
| Frozen D.3 pre-declaration rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |

## Idle, running and blocked

- **Writer idle.** D.3a is complete through campaign `d3a-prod-20261128-a` attempt `a02`, terminal audit `d3a-terminal-audit-20261201-a` and analysis `d3a-analysis-20261201-a`. The research-side claim-to-table update from `writer/20261129-01` is already delivered and reviewed at `83ac45100a7d3932f90e66cf12490d7c9dee2622`. Its publication awaits coordinator disposition. The D.3a manuscript card covered the primary contrasts. The released JSON also contains descriptive checkpoint and mechanism fields, which are available for a follow-up card. [Claim-sheet delivery](https://github.com/dowlingwong/Agent_paper_B/blob/778f959c1b53d7b30b3cf3ac6cafb8e8e02eab3f/reports/20261129-01-audit-motivation-yw.md)
- **Running elsewhere.** Compute last recorded Breakout G.5 audit wave 2 at 653/1,000 successful seed runs at 10:24 UTC. TASL-2 session `g5-a2-mlgym-breakout-minatar-audits2-20261201-b`, session PID `3767150`, runner `3767165`, audit engine `3767476`. Compute next checks the runner exit and wave STOP list, seals both chunks and the node, then checks `gpu0.lock` before Houseprice. TASL-7 proposer PID `3096456` was alive and idle for campaigns. Compute reported an empty project Condor queue and no project job on Ada. [Latest Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/93135e0a3a17d9401e92e368706621c092f9f8d4/reports/20261201-16-round.md)
- **Blocked.** Houseprice waits on the Breakout seal and lease release. T1 train/dev release and P.4 phase 2 wait for G.5, then the trained and calibrated arms must freeze. The offline gate requires frozen arms, proof checks and an explicit test release. D.3b remains `not_run` (`not_started`) pending arms freeze, same-job sidecar smoke and signed authorization. C1 awaits its post-freeze read. D.3c awaits G.5, frozen arms, its approved design and signed authorization. These fields and the A3/A5/conditional A6 results retain their placeholders. The next Writer round checks the refreshed coordinator queue, Compute receipt and any author decision on row 5. [Published plan](https://github.com/dowlingwong/Agent_paper_B/blob/b17e5aa8d49f1fc3bdfb5989c616c54595c11368/docs/r1/PLAN.md#10-open-decisions)

**Decided alone.** Used temporary Git metadata because the assigned checkouts denied writes to `FETCH_HEAD`. Rebuilt a snapshot of the exact published source with the row-5 task commit timestamp as `SOURCE_DATE_EPOCH` and `FORCE_SOURCE_DATE=1`. The rebuild hashes identify these local outputs. Both nested manuscript task checkouts are clean, and the pre-existing research edits and reports were preserved. No new manuscript change, job submission, evidence rerun, sealed read or STOP occurred.
