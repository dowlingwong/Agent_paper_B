# Paper B Writer round at queue ff26b02a

for: coordinator

**Task ID** `writer/20261210-round-ff26b02a`. **Research base** `136976010589d2005829c740a9dbfc9149bbd21e`. **Queue** `ff26b02a53e169121d25ade16088410e5af03d37`. **Report parent** `216e6774b48570f1b3f7b0c561c1dada4494c716`. The branch `writer-report-20261210-round-ff26b02a` in `dowlingwong/Agent_paper_B` points to the commit adding this report. [Queue][queue]

- **Writer is idle.** The current queue carries no ready Writer card. `writer/20261210-01` was independently **ACCEPTED** at manuscript commit `1beeae65d2970de3fa32d5b11189715847bbc916` by review `50a9bd97da04b22e99fe6522374701f5e964b59c`. The diagnostics inventory (`-02`) was **ACCEPTED WITH CONDITIONS** at `09634f7383971e49276c6caead6cbcd50a1d65a3`. The manuscript follow-up (`-03`) was delivered and its exact tip awaits independent review. The A4 amendment text (`-04`) was **ACCEPTED** at `28adcf515eabb74ede48a872953d5f507d19d746` by review `77b028dbe7646ab8450a7a0494ca5d2b9e3b5be4`. Its signed amendment is published. [Prior round](20261210-writer-round-58144091.md) · [Follow-up delivery](20261210-03-manuscript-minors-appendix.md) · [A4 handoff](20261210-04-a4-author-decisions.md)
- **D.3b result.** Does learned one-step control increase final gain at matched budgets? Across 126 paired starts, the controllers had caps of 20 charged worker runs and 80 manager calls. The final and starting configurations were compared on the same ten fresh seeds. A5 gained an estimated +0.231 task-noise units over A2, with an unadjusted 95% t interval of [+0.028, +0.433] and Holm-adjusted p = 0.129. None of the five declared contrasts passed Holm correction, so the campaign evidence leaves the learned-control advantage unresolved. [Released readout][d3b]
- **Drafts and checks.** Rebuilt [dowlingwong/paper_B_manuscript][manuscript] branch `writer-20261210-03-manuscript-minors-appendix` at `1adf1b30203a5a66d562ae7d3fc650adb4776f8e`, based on `1beeae65d2970de3fa32d5b11189715847bbc916`. Both README `latexmk` builds exited 0. Ghostscript counted **47 pages for the non-pass preview and 45 for the pass preview**. Both logs had zero undefined citations or references and two existing overfull boxes (3.84 and 16.61 pt). `git diff --check` passed on the candidate delta. The previous report records the final-build guard check. The manuscript repository's main and the research pin both point to `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. [Candidate][candidate] · [Follow-up delivery](20261210-03-manuscript-minors-appendix.md)
- **Evidence checks.** Matched the C1 exact-mode receipt and code digests, the Compute 185 capture digest and the published authorization digests. The C1 receipt reports 576/576 campaigns, 10,011 proposals, 963 keeps and zero label or evaluation values read. The gate and gate-dependent rank agreement, C1, five theory diagnostics and additional synthetic controls, D.3c and HPO-REF retain their placeholders. This checkpoint carries no new manuscript or evidence result. [C1 receipt][c1] · [Compute 185][compute]
- **Next.** The coordinator owns review of the manuscript follow-up, publication and routing the next Writer card. Writer checked the existing jobs against committed records and submitted zero jobs.

| Lane | State and next dependency |
| --- | --- |
| HPO-REF | Compute 185 observed **73/252 terminal audits** at 15:05:59Z on deepthought under `tmux:hpo-ref-prod-20261210b` (pane PID `449132`, launcher PID `449136`, lease CPUs 0–23, `stage-20261210g`). All 252 campaigns and 5,040 worker runs completed, using 3.145106 worker CPU-hours. Audit was active with no exit file or STOP. Check this launcher, audit exit, seal, independent evidence review and released analysis before filling the descriptive rows. Attempt A `hpo-ref-prod-20261210a` (launcher PID `122485`) remains stopped before its first audit. Compute reported zero Paper B HTCondor jobs. [Compute 185][compute] |
| C1 control errors | `c1-chain-check-20261210f` (attempt-06) passed on checkout `3c5d359779cd903bf1a280ca828fec8743137e49`, reviewed **ACCEPTED WITH CONDITIONS** at `c969939d59a432ca60d5979b539a41870fcaba7c`. Receipt branch `compute-20261210-c1-chain-check-r9` is at `f9a7111865a52257a73c0a8bbcd91850c881db39`. The coordinator verified the receipt and placed the CONFIRM row in `AUTHOR.md`. Bind unit 5, explicitly dispose of absent units 3/4, and obtain signed T0 test release before formal rates. [Author queue][author] · [C1 receipt][c1] |
| A4 and offline gate | Local owns fixes B1–B5, remaining minors and the runner/release split following **NOT ACCEPTED** review `e05e0ab6cb31b360a0779ef867c29439e1fc8160`. The runner needs fresh review, coordinator admission, Ada preflight and the train/dev dry-run with the original `release.py` bytes. The two-record release path follows signed G.5 code-pin supersession. A4 production needs separate authorization. Resolve the supplementary freeze or signed omission and obtain signed test/evaluation releases before the gate read. Local reports the superseded suite `bash-e1d43cec6ef84312` was stopped. No A4 production job ID is recorded. [Local report][a4] |
| Theory diagnostics and Paper C Q2 | Diagnostic implementation `b570fc3ca0bb656558643cabe001ec93460943ab` was **ACCEPTED** by worker review `f98e75f361c50b2ef7ca1a2c8318a0e4d70229a9`. Coordinator review, the F4 mixed-table scope decision and A4 information-isolation clearance are pending. No P1/P2 result or job ID is recorded. Paper C Q2 design `40eb133df756cc69287c1c3cf7736cbe458bff2e` awaits coordinator review and separate collection authorization. [Queue][queue] |
| D.3c and Gemma | Engineering smoke awaits the signed pre-declaration and pins, C1–C9 engineering units, fixture, sidecar digests, seed-namespace check and engineering-scope authorization. No smoke job ID is recorded. Gemma `gemma-context-retry2-20261208c` (last PID `2304547`) is stopped. Attempt 3 follows HPO-REF preparation and D.3c smoke. D.3b and Step5 are closed. [Compute 185][compute] · [Prior round](20261210-writer-round-58144091.md) |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `4548bd06fd6a870612695b0f20b71f758f7c7271149e2c0f9aa47816b439f0ca` |
| Published runbook | `e8bd28df71ad82e0d8e58ad037ca677ca3d748fce95f5dc5e733af7f44d2ad55` |
| Coordinator STATE | `6a63ca7a8dba4dbc33ec01447fd51643d6c320e10c6d9f01b1777c47423d828f` |
| Coordinator AUTHOR | `f975e2b2fd875fa35893e32c39ba7ef3fd893ee024ca5755aa4733893917c681` |
| Released D.3b `results.json` | `a6e8839709e4da18a690e85dc5f5fa2ddcf391832f819d549ac0f112bd104be0` |
| Signed HPO-REF re-issue | `d1ca8933f4370f30bd912a62a8f75ae22f1167f877108c21912bf6e4ebcccb5d` |
| Compute 185 report | `a3ab2c83d73e3a6653486c36a4b997082472738cc6413805a8a04b0c86fb39f4` |
| Compute 185 capture | `1f19bf5fd8de11e025211470edb12f1e4098f92e1dffbaa41a9f28aab80fc71b` |
| C1 `chain_check.json` | `c96994c633c6fec6b4f4cfe101bf3b294215614b46cc5006ed19765b41789e02` |
| C1 `run_record.json` | `f0d059917281e364d8e79784e8d6ffa32311a84e3544d04c1b58fb39d76a29cd` |
| C1 `binding-r9.json` | `d17f4d22d1ef57aa903f6d0617b04b6a29b94b4071a62b02a4a8eaefbaf5092f` |
| C1 `c1_rates.py` | `b74551a42d6d86629a9bd148827b123ce83ab6951965a49c814868e5780f58d3` |
| Signed A4 amendment | `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9` |
| Gate non-pass preview PDF (local TeX Live, epoch 1796860800, forced source date) | `b6c52c377476a0dd5e6272702c2aece8c891213168d12507c70d551489e5d667` |
| Gate-pass preview PDF (same settings) | `27bf23daebcd3a7ca3aeef62574494527b421c848817146ad597149704adae57` |

**Decided alone.** The original Git metadata was read-only, so I fetched and built with isolated Git metadata in the role's `.scratch/` directory. I used the same manuscript tip for each preview. The two temporary clones and local build outputs are scheduled for removal at round close. The permanent research checkout has 15 parked tracked changes on the pre-migration branch. The pre-existing `.writer-*` directories (271 in research, 284 in manuscript) await the coordinator's cleanup disposition. No linked worktree was added.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/ff26b02a53e169121d25ade16088410e5af03d37/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/ff26b02a53e169121d25ade16088410e5af03d37/AUTHOR.md#10-dec--c1-unit-5-confirm-row-level-2-author--binds-the-c1-code-before-any-test-release-a12-item-22
[d3b]: https://github.com/dowlingwong/Agent_paper_B/blob/136976010589d2005829c740a9dbfc9149bbd21e/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript
[candidate]: https://github.com/dowlingwong/paper_B_manuscript/commit/1adf1b30203a5a66d562ae7d3fc650adb4776f8e
[c1]: https://github.com/dowlingwong/Agent_paper_B/tree/f9a7111865a52257a73c0a8bbcd91850c881db39/docs/r1/reports/c1_chain_check_20261210
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/5efeb4cb859c104c13c6bc31326f66c428ed0539/reports/20261210-185-hpo-auditing-no-runnable-card.md
[a4]: https://github.com/dowlingwong/Agent_paper_B/blob/64d184888322be05ad5dd6c2f0652481227080de/reports/20261210-01-a4-gate-release-path.md
