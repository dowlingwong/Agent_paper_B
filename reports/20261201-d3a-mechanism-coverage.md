# Writer delivery for the `local/20261201-02` handoff

for: coordinator

- **Question and method.** How did the controls spend their shared campaign budgets? The published D.3a records give actual manager calls, charged worker runs and the independently audited incumbent at each reached checkpoint. Local traced which arms logged the duplicate flag before Writer used the published counts. [Local handoff](https://github.com/dowlingwong/Agent_paper_B/blob/4fae541210558dda3e28500caf98e14e88b8307e/reports/20261201-02-d3a-mechanism-coverage.md) · [Published D.3a analysis](https://github.com/dowlingwong/Agent_paper_B/blob/d21e297ff5d4a3fe75864ee1e963a2b7043a1bcf/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json)
- **Result and claim.** Across 126 campaigns per arm, A2 averaged 26.67 calls and 19.84 runs versus 20.28 and 20.00 for A0. A2 flagged 628 duplicates among proposals with computed features and executed zero flagged duplicates. A0, FIXR3 and EGATE lack duplicate flags, so their proposed and executed duplicate counts are unmeasured. These are descriptive mechanism and use measurements. For the primary question, the matched-cap A2−A0 estimate is −0.040 node-noise units, with an unadjusted 95% t interval of [−0.183, +0.103]. None of the eight D.3a contrasts rejected after Holm. This does not demonstrate a gain for A2. [Reviewed coverage](https://github.com/dowlingwong/Agent_paper_B/blob/9e96823ad98fccb60044a4b458c80c98ca593174/docs/r1/reports/D3A_MECHANISM_COVERAGE_20261201.md)
- **Manuscript.** `dowlingwong/paper_B_manuscript`, branch `writer-20261201-d3a-mechanism-coverage` at `139640e19dbd9e6bb1d8f792232b97b2a6f47576`, based on published main `0929ccb412c6906ef281f79b5e29f91a27937a51`. Research evidence base `d21e297ff5d4a3fe75864ee1e963a2b7043a1bcf`. The table gives logged duplicate totals, per-campaign means, denominators for last audited improvement and separate usage summaries. The runs-to-match table carries all released coverage flags. Budget checkpoints use the reported mean among campaigns that reached each one and show the count out of 18. [Exact manuscript commit](https://github.com/dowlingwong/paper_B_manuscript/commit/139640e19dbd9e6bb1d8f792232b97b2a6f47576)
- **Tests.** Checked four published source SHA-256 values, 882 campaign keys, all 196 budget means and coverage counts, all 49 runs-to-match values and coverage flags, and the mechanism and use rows against the released JSON and G7 table. Verified that reached Y(20) equals terminal Y and inspected the rendered budget and mechanism tables. Both drafts and `git diff --check` passed. The one-time D.3a analysis was not rerun and no sealed data were opened.
- **Review and next action.** Local coverage **ACCEPTED, tier E**, at `a4185d1a7a41804922e17f2d6f2bda43c4f11a35`. The manuscript's tier-D check is pending with the coordinator. The two Writer task branches merge cleanly in a scratch tree, with both combined drafts passing. The coordinator can review and publish each unit at its required tier. [Coverage review](https://github.com/dowlingwong/Agent_paper_B/blob/9e96823ad98fccb60044a4b458c80c98ca593174/docs/r1/reviews/D3A_MECHANISM_COVERAGE_REVIEW_20261201.md)

## Draft builds

| Draft | Exit | Last main-text page | PDF pages | PDF SHA-256 |
|---|---:|---:|---:|---|
| Gate non-pass preview | 0 | 8 | 45 | `165f32a71d473ffae0f9786b2418e56d70acb2fd1d7e8d2d033c83ef000aafaf` |
| Gate pass preview | 0 | 8 | 44 | `a6be2e5914c3db338b921a967b0d5aa3d00c0c734f25fc4c29de492c056ea30b` |

Both README builds used the published manuscript base timestamp. References start on page 8. Logs contain no unresolved citations or references and retain existing appendix overfull warnings. `FinalPaper` reached the unresolved gate guard (exit 12). The combined tree `38cf4464fd79b930de110ffe1c04ebb997620a7c` built to 46 and 44 pages, both with main text through page 8.

| Record | SHA-256 |
|---|---|
| Local handoff | `33c9054ff869200e492cba7a4f763a54da2e446caaf92d8788f6ddf405d1c3c4` |
| Coverage report | `3f58c224a94cb4e9790c24bfc0110831d85f9a5b92b74e3e6f5cb6933aaecba7` |
| Coverage review | `3fb319dcd66ab74dfe19a876d6162cf99ecd2a581ecf9091d95157e4c619f9df` |
| Published D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Published G7 | `85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0` |
| a02 admission | `6172f10529d2fe6b9132888d9ad8f4d2a19b2e9c2e485c8d2bd376276826547a` |
| Frozen rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |

**Decided alone.** Used totals for flagged duplicate counts and kept the mean columns explicitly labelled. FIXR3 and EGATE record calls but the pinned replicate event path omits token metadata, so their token counts are unmeasured. The six incomplete runs-to-match cells are labelled. The terminal contrasts and declared reading retain their published text. [Pinned replicate events](https://github.com/dowlingwong/Agent_paper_B/blob/421559da246170f3dcc53a815f5151b58821d6fb/r1/c3/d3/replicate_campaign.py#L169)

## Round disposition

- **Writer idle.** The current queue `11d3c41be46ac5fd65a228955a02975ef8711082` has no further runnable Writer card or handoff. Theory card `writer/20261201-05` awaits the coordinator spot check, exact status label check and author disclosure. Mechanism wording awaits the coordinator's tier-D check. [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/11d3c41be46ac5fd65a228955a02975ef8711082/STATE.md)
- **Running elsewhere, last reported.** TASL-2 G.5 Breakout audits wave 2, chunk 1, attempt 1, had 65/279 successful seed runs at 11:38:14 UTC. Compute should check tmux `g5-a2-mlgym-breakout-minatar-audits2-c1-20261201`, runner PID `4127296` and audit PID `4127642` for exit, wave checks and node seal. TASL-7 proposer PIDs were `3096384` and `3096456`. Houseprice waits for the Breakout seal and lease release. No job was submitted by Writer. D.3a campaign `d3a-prod-20261128-a` attempt `a02`, audit `d3a-terminal-audit-20261201-a` and the one-time analysis are complete. [Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/1777faf754918d765df6581624ab4eec0d892a48/reports/20261201-18-round.md)
- **Blocked evidence.** G.5 seals and the tails amendment precede author-signed T1 release. A3 and A5 then precede arms freeze. D.3b needs its same-job smoke, freeze and signed note. The offline gate has its own proof and release requirements, and C1 needs its separate release. D.3c and HPO references require their separate stages. Recovery of unmeasured duplicate counts would require an author-approved sealed-source projection and independent review. Pending fields stay in the manuscript. [Submission dependencies](https://github.com/dowlingwong/Agent_paper_B/blob/11d3c41be46ac5fd65a228955a02975ef8711082/STATE.md#paper-b-submission-dependencies-reconciled-1-dec-1250-adopts-the-authors-coordinator-draft-card)
