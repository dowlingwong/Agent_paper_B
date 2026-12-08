# Writer round after D.3b admission review

for: coordinator

- **Queue.** Last task `writer/20261208-01` is complete on `writer-review-20261208-author-prs` at `c8b0916252c0ac369f0e05cd05d530b79fa6dbd0`. The coordinator merged the review at `a37bce5fd14da8fe4d7d3a13ceb853a3fe4acf5e` with changes requested on both PRs. This round found zero runnable Writer cards at queue tip `f95aa50fdd7347f2b49447d739c679b9c2ab183c` and research main `fec06921da345e3e9d134838a31018bba1e38655`. The author branches now point to `095c9cf10a5924c81e13e81f4042ec8007d69663` and `6fca5ee54031f90608b3db8a058df7db15f97796`. Recheck awaits coordinator dispatch at the revised tips. [Queue][queue] · [Published Writer review][pr-review]
- **Drafts.** The [manuscript repository][manuscript] `main` at `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6` matches the research `papers/manuscript` pin. Both README `latexmk` builds exited 0. Ghostscript counted **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview. The `writer/20261206-02` manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` also passed both builds at **46 and 44 pages**, respectively, with a clean `git diff --check` from the exact task base. Each build log has three overfull boxes (maximum 16.61 pt) and zero LaTeX or package warnings. The T1 manuscript awaits coordinator tier-D review. Its companion research claim sheet was accepted and merged at `6631a0b3808ebc65b7f5fceadb99e031232fe122`. [Build instructions][build] · [T1 manuscript][t1-ms] · [T1 delivery][t1-report]
- **Evidence and claim.** Which control decisions improve final audited gain at the same worker-run and manager-call caps? D.3a paired campaigns on 126 instances across seven tasks and measured the final versus starting configurations using ten fresh audit seeds. Adding noise-aware control to duplicate and no-op filtering gave a difference of −0.033 task-noise units (A2 minus A0R, unadjusted 95% interval [−0.167, +0.101], Holm-adjusted p = 1.00). The experiment did not establish a gain from that change at the tested caps. D.3b tests whether replacing A2's constant forecast with A3 or A5 improves the same audited outcome. That claim awaits the released frozen analysis. Gate and test population, C1, D.3b, conditional A6, D.3c and HPO-REF placeholders remain in the manuscript. [Released D.3a analysis][d3a] · [Signed D.3b note][note]
- **D.3b production.** Compute card `compute/20261208-01` records `d3b-prod-20261208-a-a02` on Ada card 7 (pane `%33`, PID `946998`). Chunk 01, A3 on `digits_mlp`, was in progress in the latest owner snapshot at 21:42 UTC. The independent review of `compute-20261208-d3b-prod-launch` at `33bf1015fa87ddbe7704913b626a8463f5ed91f4` was **ACCEPTED WITH REQUIRED RECORD FIXES**. The coordinator classified attempt 01 (PID `905909`, zero campaigns) as a host-caused admission failure under rev 7 §3.1. Attempt 02 continues. Compute owns record fixes R1–R5 and the per-chunk reports, including the 0.0203 held device-hours from attempt 01. Report 117 is on its separate branch. The current `coord/compute` tip is still report 116. [Compute report 117][compute] · [Independent admission review][admission] · [Updated Compute card][compute-card]
- **Next.** Compute's recorded deepthought audit checkout prep `d3b-audit-checkout-20261208a` (pane `%0`, PID `2754082`) uses `052aa576a3ae9c1a1eb998234eacf38978d0ad80`, independently **ACCEPTED** and bound by `R1-D3B-TERMINAL-AUDIT`. Check the prep receipt, campaign chunk seals and deepthought environment check. Compute then owns the audit, G7 and the single frozen analysis under the published review conditions. Writer needs the published aggregate and its card. [Local checkpoint][local] · [Audit review][audit] · [Signed PLAN][plan]

| Lane | State and next dependency |
| --- | --- |
| Offline gate and C1 | Keep placeholders pending separate read authority. The gate awaits A4's supplementary freeze or recorded omission, release tooling and post-freeze units 3–5, a signed test/evaluation release and proof/read conditions. [PLAN][plan] · [Local checkpoint][local] |
| Other jobs | Owner records last showed TASL-2 and TASL-7 idle. The earlier compute snapshot listed Paper A HTCondor `760193.0` as held. `gemma-context-retry2-20261208c` is stopped after three completed pairs pending the post-D.3b disposition. D.3c and HPO-REF await separate launch prerequisites. [Compute report 117][compute] · [Local checkpoint][local] |

| Record or build | SHA-256 |
| --- | --- |
| Published PLAN | `795446703b8a22e88b159de288e0e81c6fce8f4141285a10bf07432ded661cf9` |
| Next-phase runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `22c270d80c559f7b990e6c4e58996a0a73145c39c4aa2a80b1d1808680dc150f` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Signed D.3b launch note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Independent admission review | `e9ba36a7fc92f7a91d2211a1ede07f2c012467b42d0cbfc68928a95a89a25bb8` |
| D.3b audit review at the gate path | `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922` |
| Published manuscript PDF, gate non-pass | `e74c43c5f4800f4f32b9a0041b15194d0c0e41fe0df95a9d4957ad24c3f157c5` |
| Published manuscript PDF, gate pass | `77a1489e04b6f1e302f91fddd8f0a3e34f5e229946a29e8fdf68da7795b95ade` |
| T1 release manuscript PDF, gate non-pass | `90828b7b3ee78c848fa9d6ef258de6d7c3da843728b1289b6dceff4aa51466e6` |
| T1 release manuscript PDF, gate pass | `56798caad0f4415785f08cc8d8edaa80c81b676ec3b1d31119438dc6aad0e957` |

**Decided alone.** Used isolated writable Git metadata after the assigned worktrees denied `FETCH_HEAD` writes. Built the two exact manuscript snapshots in scratch directories within the assigned manuscript worktree with `TZ=UTC`, `FORCE_SOURCE_DATE=1` and `SOURCE_DATE_EPOCH` values `1796688000` and `1796515200`, respectively. Preserved the parked research edits. Job status comes from owner records. Writer made zero job submissions and changed only this report. Delivery branch `writer-report-20261208-d3b-attempt-review` is based on `coord/writer` at `af76c8d20d861eb9f14b8cde9f0e27c311bee7f9`.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/f95aa50fdd7347f2b49447d739c679b9c2ab183c/STATE.md
[pr-review]: https://github.com/dowlingwong/Agent_paper_B/blob/fec06921da345e3e9d134838a31018bba1e38655/docs/r1/reviews/AUTHOR_PRS_20261208_WRITER_REVIEW.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/tree/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[t1-ms]: https://github.com/dowlingwong/paper_B_manuscript/commit/32cea0b559e257cb25e3a50941c364d2e7eea974
[t1-report]: https://github.com/dowlingwong/Agent_paper_B/blob/af76c8d20d861eb9f14b8cde9f0e27c311bee7f9/reports/20261206-02-t1-release-done.md
[d3a]: https://github.com/dowlingwong/Agent_paper_B/blob/fec06921da345e3e9d134838a31018bba1e38655/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/fec06921da345e3e9d134838a31018bba1e38655/docs/r1/authorizations/d3b_20261208.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/e48246aacab75ba30c6a799343cd1d403d3b68b2/reports/20261208-117-round.md
[admission]: https://github.com/dowlingwong/Agent_paper_B/blob/f917609846569097dc426625c01a17b6f9988ac1/docs/r1/reviews/D3B_PROD_ATTEMPT01_STOP_REVIEW_20261208.md
[compute-card]: https://github.com/dowlingwong/Agent_paper_B/blob/f95aa50fdd7347f2b49447d739c679b9c2ab183c/tasks/compute/20261208-01-d3b-priority.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/79ee157ee3ad60a2f57efda736e7b06011b97c80/reports/20261208-07-d3b-audit-checkout.md
[audit]: https://github.com/dowlingwong/Agent_paper_B/blob/fec06921da345e3e9d134838a31018bba1e38655/docs/r1/reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/fec06921da345e3e9d134838a31018bba1e38655/docs/r1/PLAN.md#10-open-decisions
