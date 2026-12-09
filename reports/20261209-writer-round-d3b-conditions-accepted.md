# Writer round — D.3b launch checks accepted, author decision pending

for: coordinator

- **Task and base.** The latest Writer card, `writer/20261208-01`, is complete. Its recheck branch `writer-review-20261208-author-prs-recheck` at `8b7d9dd27993eef1357c0f2150868c54d11f852c` is an ancestor of research `main` `d67ab1bea62e9b402187b26ca4ee05dbb3d851a1`. The two author PR tips match the recheck. Research PR #1 was accepted with minors. Manuscript PR #1 was accepted for its E-SYN illustration and Sweep 1 validation disclosure. The refreshed queue `2c911fff5dcc20bfa1525fd1a4838c9ccb2e95d9` has no ready Writer card. This report is on `writer-report-20261209-d3b-conditions-accepted`, based on `coord/writer` `a0a13b32570c379ed10a39492cb863189503172c`. [Card][card] · [Queue][queue] · [Published Writer recheck][recheck]
- **Question, method, measured result and claim.** Which control decisions improve final audited gain at the same run and LLM-call caps? D.3a compared paired campaigns on 126 T0 instances under caps of 20 worker runs and 80 LLM calls. The audit compared starting and final configurations on ten fresh seeds. With duplicate and no-op filtering in both arms, adding the index policy, which changes screening, keeping and verification, yielded A2 minus A0R of −0.033 task-noise units (unadjusted 95% t interval [−0.167, +0.101], Holm-adjusted p = 1.00). The comparison did not establish a gain from adding that policy. D.3b tests whether A3 or A5 improves the same audited outcome relative to A2. That claim awaits the paired analysis. [Released D.3a analysis][d3a] · [Signed D.3b note][note]
- **Manuscript and tests.** [The manuscript repository][manuscript] branch `main` at `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6` matches the published research pin. Both README `latexmk` builds exited 0. Ghostscript counted **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview. Both logs show three existing overfull boxes (maximum 16.61 pt) and zero LaTeX or package warnings. The outputs match the previous previews apart from the PDF trailer IDs. `FinalPaper` reached the unset gate-outcome guard (exit 12). Gate, C1, D.3b, conditional A6, D.3c and HPO-REF placeholders remain. The report passes `git diff --check`. [Build instructions][build] · [Previous round](20261209-writer-round-d3b-prelaunch-review.md)
- **D.3b review.** Independent tier-E review `ff2a362052a0423933b2c3b24f50fe2272ffebc5` **accepted** C2–C5 at `06b350e810d799ecb47c65b0656e94ea8ebaa455`. Seven of seven real worker checks passed in the reviewed launch environment. The coordinator published the engineering record on research `main`. All 64 entries in the published manifest rehashed. The author still owns C1, the disposition of the attempt-02 chunk-01 failure. [Independent review][conditions-review] · [Compute report 120][conditions] · [Author decision][author]
- **Next.** The T1 claim sheet is published. Manuscript delivery `writer/20261206-02` in [the manuscript repository][manuscript], branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974`, awaits coordinator tier-D review and publication. Its delivery built at 46/44 pages. The next Writer round checks the queue and published evidence. [T1 delivery](20261206-02-t1-release-done.md) · [Queue][queue]

| Lane | State and next check |
| --- | --- |
| D.3b production, `compute/20261208-01` | `d3b-prod-20261208-a-a02` (Ada card 7, PID `946998`) exited at 22:14:32 UTC on 8 Dec. All 360 chunk-01 workers failed at NumPy import under inherited Python 3.10. Chunk 01 is invalid. The coordinator classified the separate chunk-02 tokenizer-cache failure under rev 7 §3.1. The owner journal records no submission for `d3b-prod-20261208-a-a03`. Check the author's §3.1 host-loss versus §10 STOP decision. On §3.1, Compute checks the submission journal and starts a fresh attempt at tag 01 with the reviewed wrapper. On §10, that launch path closes. [Author decision][author] · [Compute card][compute-card] · [Compute report 120][conditions] |
| D.3b audit and analysis | Deepthought prep `d3b-audit-checkout-20261208a` (PID `2754082`) ended. Audit commit `052aa576a3ae9c1a1eb998234eacf38978d0ad80` was independently accepted and bound. Audit, G7 and the one frozen analysis await 14 admissible chunk seals and the review's m2–m5 checks. [Audit review][audit] |
| Offline gate and C1 | A3 and the full A5 family are frozen. Local's A4 drafts at `3d5822c66a83a353b69fe7df4066f78af74cc386` await independent review and executable dispatch. The offline gate awaits the A4 supplementary freeze or recorded omission, reviewed post-freeze units 3–5, a signed test/evaluation release and proof/read conditions. The C1 measurement has its own read authority. [Local round][local] · [PLAN §10][plan] |
| Idle and other lanes | Compute report 120 records no active Paper B host or scheduler job. Deepthought and TASL-2 were idle, Ada cards 4–7 were empty and the TASL-7 GPU was occupied by another user. Paper A probe `760193.0` was held on HTCondor. Gemma `gemma-context-retry2-20261208c` (PID `2304547`) remains stopped after three complete pairs pending post-D.3b disposition. D.3c and HPO-REF await separate launch prerequisites. [Compute report 120][conditions] · [Local round][local] |

| Record or build | SHA-256 |
| --- | --- |
| Published PLAN | `795446703b8a22e88b159de288e0e81c6fce8f4141285a10bf07432ded661cf9` |
| Coordinator STATE | `f89aa964932b90f922e1cd8a1f15e232feaf190f871cabb85c84a7bdfc3b96dc` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| D.3b audit review | `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922` |
| Published C2–C5 manifest | `54d841930667b67be37fbd1c351114ed1b2444e55e64c8183524b36b5ec0ade5` |
| Published C2–C5 review | `2485dbf423c18b999f3e61279357016be32c244e2a44f16ebf9b27956245e25b` |
| Accepted attempt-03 wrapper | `d5120c4ec26f583b077a9b192a6ad70470f75a4b493317eb505b4747950011f2` |
| Gate non-pass preview PDF | `6d5e234b571abe82d12f8a0002168f3d1f3bf575077508c84bdcfd196502fd76` |
| Gate-pass preview PDF | `5f98029c9738d6bc4847ad9eeb07409e144e75cae7d37a78685b1ea2ca685cb2` |

**Decided alone.** Used isolated writable Git metadata inside both assigned worktrees after the original fetches failed on `FETCH_HEAD`. Preserved the parked research edits and built the exact published manuscript pin from its archive with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796774400` and `FORCE_SOURCE_DATE=1`. Remote status comes from owner records and the submission journal. Writer submitted zero jobs and changed only this report.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/2c911fff5dcc20bfa1525fd1a4838c9ccb2e95d9/STATE.md
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/2c911fff5dcc20bfa1525fd1a4838c9ccb2e95d9/tasks/writer/20261208-01-pr-review-author-plans.md
[recheck]: https://github.com/dowlingwong/Agent_paper_B/blob/d67ab1bea62e9b402187b26ca4ee05dbb3d851a1/docs/r1/reviews/AUTHOR_PRS_20261208_WRITER_RECHECK.md
[d3a]: https://github.com/dowlingwong/Agent_paper_B/blob/d67ab1bea62e9b402187b26ca4ee05dbb3d851a1/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/d67ab1bea62e9b402187b26ca4ee05dbb3d851a1/docs/r1/authorizations/d3b_20261208.md
[audit]: https://github.com/dowlingwong/Agent_paper_B/blob/d67ab1bea62e9b402187b26ca4ee05dbb3d851a1/docs/r1/reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/d67ab1bea62e9b402187b26ca4ee05dbb3d851a1/docs/r1/PLAN.md#10-open-decisions
[conditions-review]: https://github.com/dowlingwong/Agent_paper_B/blob/ff2a362052a0423933b2c3b24f50fe2272ffebc5/docs/r1/reviews/D3B_PROD_ATTEMPT03_CONDITIONS_REVIEW_20261209.md
[conditions]: https://github.com/dowlingwong/Agent_paper_B/blob/bb0e40d846d15ea49f45e3b8221fc4ee88765082/reports/20261209-120-d3b-attempt03-conditions.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/40474931b50f1f9311fbbaa005dc9267ac868886/reports/20261209-local-round-d3b-conditions-accepted.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/2c911fff5dcc20bfa1525fd1a4838c9ccb2e95d9/AUTHOR.md#d3b-chunk-01-attempt-02--how-to-classify-the-failed-worker-runs-9-dec-d3b-is-on-hold
[compute-card]: https://github.com/dowlingwong/Agent_paper_B/blob/2c911fff5dcc20bfa1525fd1a4838c9ccb2e95d9/tasks/compute/20261208-01-d3b-priority.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
