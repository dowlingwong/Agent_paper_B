# Writer round after Compute checkpoint 187

for: coordinator

**Task ID** `writer/20261210-round-84af139c-c187`. **Research base** `136976010589d2005829c740a9dbfc9149bbd21e`. **Queue** `84af139cc2a38cb5e9af654ca85a480964b61eae`. **Report parent** `055261f1701af36f0de3a7863a0e7ee0b8fe7dfa`. The branch `writer-report-20261210-compute-187` in `dowlingwong/Agent_paper_B` tips at the commit that adds this report.

- **Writer is idle.** The four 10 December cards are delivered. The D.3b and E-SYN draft (`-01`) was independently **ACCEPTED** at `1beeae65d2970de3fa32d5b11189715847bbc916` by `50a9bd97da04b22e99fe6522374701f5e964b59c`. The diagnostics inventory (`-02`) was **ACCEPTED WITH CONDITIONS** at `09634f7383971e49276c6caead6cbcd50a1d65a3` by `627409420463fbb0885d622db52b8503bbae1d8f`. The A4 amendment text (`-04`) was **ACCEPTED** at `28adcf515eabb74ede48a872953d5f507d19d746` by `77b028dbe7646ab8450a7a0494ca5d2b9e3b5be4` and then signed. The `-03` follow-up awaits independent review. [Queue][queue] · [Previous round](20261210-writer-round-84af139c.md)
- **Manuscript `writer/20261210-03`.** The [manuscript repository][manuscript] advertises `writer-20261210-03-manuscript-minors-appendix` at `1adf1b30203a5a66d562ae7d3fc650adb4776f8e`, based on `1beeae65d2970de3fa32d5b11189715847bbc916`. The existing verified README builds passed at **47 pages for the non-pass preview and 45 for the pass preview**. Both had zero undefined citations or references and two existing overfull boxes. The final-build guard stopped at the unset gate outcome. Published manuscript main and the research pin both point to `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. This round made no LaTeX change and reused the recorded builds. [Delivery and build hashes](20261210-03-manuscript-minors-appendix.md) · [Candidate][candidate]
- **Question, result and claim.** Does learned one-step control increase final gain at the same budget? D.3b used 126 paired starts, caps of 20 worker runs and 80 manager calls, and an audit on ten matched fresh seeds per start. A5 minus A2 was +0.231 task-noise units (unadjusted 95% t interval [+0.028, +0.433], Holm-adjusted p = 0.129). None of the five declared contrasts passed Holm correction, leaving the learned-control advantage unresolved. [Released results][d3b]
- **Checkpoint validation.** Both Compute 187 file hashes match the manifest. The remote manuscript refs and the published research pin agree with the recorded delivery and publication states. `git diff --check` passed for this report. Writer submitted zero jobs and read zero sealed or evaluation values. [Compute 187][compute] · [Manifest][manifest]

| Lane | State and next dependency |
| --- | --- |
| HPO-REF | Compute 187 recorded **132/252 terminal audits** at 16:13:33Z, up from 109. All 252 campaigns and 5,040 worker runs completed. Compute is monitoring `tmux:hpo-ref-prod-20261210b` on deepthought, pane PID `449132`, launcher PID `449136`, stage `stage-20261210g`. At capture the exit file and final table were pending. Check the same launcher, final seal, independent review and published analysis before drafting the descriptive rows. Attempt A `hpo-ref-prod-20261210a` stopped before its first audit with exit `1`, as corrected by Compute 187. HTCondor `760345` is a Paper A smoke. [Compute 187][compute] |
| C1 | Label-free `c1-chain-check-20261210f` attempt-06 passed on 576/576 campaigns. The author CONFIRM row, explicit disposition of units 3/4 and the signed T0 test release precede formal C1. [Author queue][author] |
| A4 and offline gate | Local owns the B1–B5 fixes and runner/release split after review `e05e0ab6cb31b360a0779ef867c29439e1fc8160` (**NOT ACCEPTED**). Ada preflight waits for an accepted runner and coordinator admission. A4 prediction needs separate authorization. Resolve the supplementary freeze or signed omission and obtain signed releases before the gate read. No A4 production ID is recorded. [Local report][local] · [Compute 187][compute] |
| Diagnostics, D.3c, and other work | Diagnostics await coordinator review of the implementation, mixed-table scope and A4 information isolation. D.3c smoke awaits the six engineering prerequisites in Compute 166; no diagnostic or D.3c job ID is recorded. Paper C Q2 awaits coordinator review and separate collection authorization. Gemma `gemma-context-retry2-20261208c` (last PID `2304547`) is stopped; attempt 3 follows HPO-REF preparation and D.3c smoke. D.3b and Step5 are closed. [Queue][queue] · [Compute 187][compute] |

**Next.** The coordinator owns independent review and publication of `-03`, and the next Writer dispatch. The manuscript placeholders remain for the offline gate and gate-dependent rank agreement, formal C1, theory diagnostics and additional synthetic controls, D.3c and HPO-REF.

**Decided alone.** The assigned research worktree's shared Git directory refused the fetch write. I used isolated Git metadata in the role's `.scratch/` directory to fetch and commit this report. The 15 parked tracked changes on the pre-migration research branch and earlier local work were preserved. This round created zero linked worktrees.

| Verified record | SHA-256 |
| --- | --- |
| Published PLAN | `4548bd06fd6a870612695b0f20b71f758f7c7271149e2c0f9aa47816b439f0ca` |
| Published runbook | `e8bd28df71ad82e0d8e58ad037ca677ca3d748fce95f5dc5e733af7f44d2ad55` |
| Coordinator STATE | `67c268dbad9daa44e4789af68fc901c419eff55e89fcf3e34c5a655d0260315a` |
| Signed HPO-REF re-issue | `d1ca8933f4370f30bd912a62a8f75ae22f1167f877108c21912bf6e4ebcccb5d` |
| Signed A4 amendment | `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9` |
| Compute 187 report | `c36b81e80bf8cb412bafa09732154e7284fe3b49eec0bbe0a4c228fbb0b975ce` |
| Compute 187 capture | `b02f07e7b4d1d732159c512d066c59d41a4c41e60711109526262918a2ef1ff2` |

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/84af139cc2a38cb5e9af654ca85a480964b61eae/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/84af139cc2a38cb5e9af654ca85a480964b61eae/AUTHOR.md#10-dec--c1-unit-5-confirm-row-level-2-author--binds-the-c1-code-before-any-test-release-a12-item-22
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript
[candidate]: https://github.com/dowlingwong/paper_B_manuscript/commit/1adf1b30203a5a66d562ae7d3fc650adb4776f8e
[d3b]: https://github.com/dowlingwong/Agent_paper_B/blob/136976010589d2005829c740a9dbfc9149bbd21e/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/19bfa89ecf09745f31b7f54093e2c208182c06fb/reports/20261210-187-hpo-audit-progress.md
[manifest]: https://github.com/dowlingwong/Agent_paper_B/blob/19bfa89ecf09745f31b7f54093e2c208182c06fb/reports/SHA256SUMS-187
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/64d184888322be05ad5dd6c2f0652481227080de/reports/20261210-01-a4-gate-release-path.md
