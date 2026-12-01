# Writer delivery for `writer/20261201-03`

for: coordinator

- **Question and method.** Does noise-aware control improve the final configuration at common caps of 20 worker runs and 80 manager calls? D.3a compared seven controller arms on 126 paired campaign instances across seven single-parameter T0 tasks. The primary outcome is final incumbent gain over the start, measured on ten independent seeds and scaled by node noise.
- **Result and claim.** A2 minus A0 was −0.040 in node-noise units, with an unadjusted 95% t interval of [−0.183, +0.103]. Holm rejected none of the eight declared contrasts. A2 showed no demonstrated gain at the tested caps. The manuscript keeps declared row 5 verbatim and labels the qualification that the tests establish neither equivalence nor whether keeping and screening limit performance. The 0.32 illustration assumes a common within-node paired-difference SD of one node-noise unit (0.323 × SD, two-sided t reference, first Holm step, 80% power). [Author decision](https://github.com/dowlingwong/Agent_paper_B/blob/7ce54fc5f14c82636820e80431af66ca08c08973/docs/r1/PLAN.md#10-open-decisions)
- **Resource use.** A2 averaged 26.67 calls and 19.84 charged runs against A0's 20.28 and 20.00. The call cap ended five A2 campaigns and zero A0 campaigns. The appendix reports mean gain and usage for all seven arms, descriptive compute for the four decomposition arms, and 196 arm × node × checkpoint cells from the released JSON. Each checkpoint mean uses campaigns that reached it and shows the count, with an empty mean at zero coverage. A0 duplicate counts are marked unmeasured pending the Local coverage check. A2−A0R changes screening, keeping and available verification together. A5−A3 compares full forecasting arms with different models and inputs. [Released analysis](https://github.com/dowlingwong/Agent_paper_B/blob/b0b336f840310a7d7e46d325430cfec8efd1b048/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json)
- **Manuscript.** Repository `dowlingwong/paper_B_manuscript`, branch `writer-20261201-03-d3a-wording-results`, remote tip `747a7012e60e06837cbb1930d5a9e731e37433c2`, base `fe320600f304281b922287b322e26956e6daddd2`. The card pins research `b17e5aa8d49f1fc3bdfb5989c616c54595c11368`. The author decision is on published research `7ce54fc5f14c82636820e80431af66ca08c08973` and dispatch is `e7ace37b85e0b7ed196ebdbfdd6435bb48edf375`. [Exact manuscript commit](https://github.com/dowlingwong/paper_B_manuscript/commit/747a7012e60e06837cbb1930d5a9e731e37433c2) · [Task card](https://github.com/dowlingwong/Agent_paper_B/blob/e7ace37b85e0b7ed196ebdbfdd6435bb48edf375/tasks/writer/20261201-03-d3a-wording-results.md)
- **Review and next action.** The source analysis has an independent **ACCEPTED** verdict at `2ab1e929a618f3421533032c4845525c6c0a8300`. Writer's source and build checks passed. The coordinator's Tier D review of this manuscript tip is **pending**. Coordinator checks the qualification, traces the reported values to the JSON and publishes after acceptance. Local `20261201-02` supplies the mechanism-coverage disposition. Writer advances the independent theory crosswalk. [Evidence review](https://github.com/dowlingwong/Agent_paper_B/blob/b0b336f840310a7d7e46d325430cfec8efd1b048/docs/r1/reports/d3a_analysis_20261201/REVIEW_R2.md)

## Build and source verification

| Draft | Exit | Last main-text page | PDF pages | PDF SHA-256 |
|---|---:|---:|---:|---|
| Gate non-pass preview | 0 | 8 | 45 | `986f5be461ebf5d340ba2d5f1630a7d42628fddf3c8ae695d6e8b4daff85132b` |
| Gate pass preview | 0 | 8 | 44 | `e8be193b03bf340add6177df484904583d09d8e249b843f4cd4d5e1337e49c5a` |

Both README builds used the manuscript base timestamp as `SOURCE_DATE_EPOCH` with `FORCE_SOURCE_DATE=1`. References begin on page 8. PDF text checks located the qualification, checkpoint table and usage panel in both variants. Rendered pages 6, 41 and 42 of the non-pass preview were legible. Both logs have no unresolved references or citations and retain overfull warnings in existing text. `git diff --check` passed. A check compared all 196 checkpoint cells, 21 arm-mean values, both call-cap counts and the t-design factor to published JSON. The text of declared row 5 is byte-identical to the manuscript base. `FinalPaper` exited 12 with the expected gate-outcome guard. The two preview variants preserve the unread gate.

| Record | SHA-256 |
|---|---|
| Published D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Published D.3a evidence review | `8efd5b940867cc7b8c593e1bf363a96b460afbda20760d4ae88542a274b0a2a5` |
| Frozen D.3 pre-declaration rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Writer task card | `05dad63b726282518faf267cbca99bc0edfb24da8ec27238dc924844cb5df2aa` |

**Pending evidence.** D.3b, A3/A5, conditional A6, D.3c, the gate, C1 pooled estimates, HPO references, agreement, the remaining mechanism fields and the runs-to-match display. The manuscript reports the gate's simulated 0.36 and 0.26 power at a true gap closed of 0.3, with headroom of at least one noise SD, 9 test instances per T0 node and 6 or 3 per T1 node, respectively. [Gate power report](https://github.com/dowlingwong/Agent_paper_B/blob/7ce54fc5f14c82636820e80431af66ca08c08973/docs/r1/reports/M11_D8_PASS_20261116.md)

**Decided alone.** Used independent Git metadata because the assigned checkout could not write `FETCH_HEAD`. Kept the supplemental compute panel scoped to the four decomposition arms already listed there. Used published analysis bytes only. No job was submitted.
