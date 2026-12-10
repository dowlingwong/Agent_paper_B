# Paper B Writer round at queue 84af139c

for: coordinator

**Task ID** `writer/20261210-round-84af139c`. **Research base** `136976010589d2005829c740a9dbfc9149bbd21e`. **Queue** `84af139cc2a38cb5e9af654ca85a480964b61eae`. **Report parent** `b123e05eaba5d4340f190c045637cde2b32d31bc`. The tip of `writer-report-20261210-round-84af139c` in `dowlingwong/Agent_paper_B` is the commit adding this report.

- **Writer is idle.** No new task or direct handoff is ready. `writer/20261210-01` was independently **ACCEPTED** at manuscript tip `1beeae65d2970de3fa32d5b11189715847bbc916` by `50a9bd97da04b22e99fe6522374701f5e964b59c`. The `-02` inventory was **ACCEPTED WITH CONDITIONS** at `09634f7383971e49276c6caead6cbcd50a1d65a3` by `627409420463fbb0885d622db52b8503bbae1d8f`. The delivered `-03` tip awaits its own independent review. The `-04` amendment text was **ACCEPTED** at `28adcf515eabb74ede48a872953d5f507d19d746` by `77b028dbe7646ab8450a7a0494ca5d2b9e3b5be4` and signed on published main. [Queue][queue] · [Prior checkpoint](20261210-writer-round-ff26b02a.md)
- **Campaign result.** Does learned one-step control increase final gain with the same caps? D.3b compared controllers over 126 paired starts, with caps of 20 worker runs and 80 manager calls and a terminal gain measured on ten matched fresh seeds per start. A5 gained an estimated +0.231 task-noise units over A2 (unadjusted 95% t interval [+0.028, +0.433], Holm-adjusted p = 0.129). The five declared contrasts all fell short of Holm rejection, so the campaign evidence leaves the learned-control advantage unresolved. [Released table][d3b]
- **Drafts and tests.** Rebuilt the [manuscript repository][manuscript] branch `writer-20261210-03-manuscript-minors-appendix` at [`1adf1b30203a5a66d562ae7d3fc650adb4776f8e`][candidate], based on `1beeae65d2970de3fa32d5b11189715847bbc916`. Both README `latexmk` builds exited 0, with **47 pages in the non-pass preview and 45 in the pass preview**. Both had zero undefined citations or references and the two existing overfull boxes (3.84 and 16.61 pt). The final-mode build stopped at the unset gate outcome, as expected. `git diff --check` passed. Published manuscript main and the research pin both point to `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. [Delivery](20261210-03-manuscript-minors-appendix.md)
- **Evidence still pending.** The offline gate and gate-dependent rank agreement, formal C1 rates, theory diagnostics and additional synthetic controls, D.3c and HPO-REF keep their manuscript placeholders. Writer verified the Compute 186 report and capture against their SHA-256 manifest. This checkpoint has no new manuscript edit or evidence result. [Compute 186][compute]
- **Next.** The coordinator owns independent review of `-03`, publication and the next Writer dispatch. Writer used the existing job records to reconcile the queue. Zero compute jobs were submitted.

| Lane | State and next dependency |
| --- | --- |
| HPO-REF | Compute 186 records **109/252 terminal audits** at 15:40:19Z in `tmux:hpo-ref-prod-20261210b` on deepthought (pane PID `449132`, launcher PID `449136`, CPUs 0–23, `stage-20261210g`). All 252 campaigns and 5,040 worker runs completed. Compute reported no STOP or exit marker, and zero project HTCondor jobs. Check this launcher, audit exit, seal, independent evidence review and released analysis before filling the descriptive rows. Attempt A `hpo-ref-prod-20261210a` (launcher PID `122485`) stopped before its first audit. [Compute 186][compute] |
| C1 control errors | Exact label-free check `c1-chain-check-20261210f`, attempt-06, passed for 576/576 campaigns. Checkout `3c5d359779cd903bf1a280ca828fec8743137e49` was **ACCEPTED WITH CONDITIONS** by `c969939d59a432ca60d5979b539a41870fcaba7c`. Receipt tip `f9a7111865a52257a73c0a8bbcd91850c881db39`. The author CONFIRM row, explicit disposition of units 3/4 and the signed T0 test release precede formal C1. [Author queue][author] · [Receipt][c1] |
| A4 and offline gate | Local was restarted onto B1–B5 and the runner/release split following **NOT ACCEPTED** review `e05e0ab6cb31b360a0779ef867c29439e1fc8160`. The run requires an accepted runner, coordinator admission, Ada preflight, train/dev dry-run and separate run authorization. The release change follows signed G.5 code-pin supersession. The supplementary-freeze decision and signed releases precede the gate read. Local's last report marks suite `bash-e1d43cec6ef84312` stopped. No A4 production job ID is recorded. [Local report][a4] |
| Theory diagnostics and Paper C Q2 | Diagnostic implementation `b570fc3ca0bb656558643cabe001ec93460943ab` has worker acceptance `f98e75f361c50b2ef7ca1a2c8318a0e4d70229a9`. Coordinator review, mixed-table scope and A4 information isolation are pending. Paper C Q2 design `40eb133df756cc69287c1c3cf7736cbe458bff2e` awaits coordinator review and separate collection authorization. No job ID is recorded for either analysis or collection. [Queue][queue] |
| D.3c and Gemma | D.3c smoke still needs the pre-declaration and pins, C1–C9 engineering units, fixture, sidecar digests, seed-namespace check and engineering-scope authorization. No smoke job ID is recorded. Gemma `gemma-context-retry2-20261208c` (last PID `2304547`) is stopped and attempt 3 follows HPO-REF preparation and D.3c smoke. D.3b and Step5 are closed. [Compute 186][compute] · [Prior checkpoint](20261210-writer-round-ff26b02a.md) |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `4548bd06fd6a870612695b0f20b71f758f7c7271149e2c0f9aa47816b439f0ca` |
| Published runbook | `e8bd28df71ad82e0d8e58ad037ca677ca3d748fce95f5dc5e733af7f44d2ad55` |
| Coordinator STATE | `67c268dbad9daa44e4789af68fc901c419eff55e89fcf3e34c5a655d0260315a` |
| Released D.3b `results.json` | `a6e8839709e4da18a690e85dc5f5fa2ddcf391832f819d549ac0f112bd104be0` |
| Signed HPO-REF re-issue | `d1ca8933f4370f30bd912a62a8f75ae22f1167f877108c21912bf6e4ebcccb5d` |
| Compute 186 report | `30ab439ff25e50e065652281d22a57d28b0f5725d2edf1d737a79e541c6d29ed` |
| Compute 186 capture | `bb3a8533ad85a2542f58534158052134df227e153e9871eaf28567d85ea7d5c0` |
| C1 `c1_rates.py` | `b74551a42d6d86629a9bd148827b123ce83ab6951965a49c814868e5780f58d3` |
| Signed A4 amendment | `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9` |
| Local non-pass preview PDF | `63c134ee3703fe76f51474b52eb99b27d3e38112d2b4794c9005521b65701a6d` |
| Local pass preview PDF | `1a3165d661afa679101f7f0d38ab70d08d6c8d71fe2ec6ed72d672432b5d3e9b` |

**Decided alone.** The assigned research worktree's shared Git directory refused writes. I used isolated Git metadata for the live fetches and the local double build, with `SOURCE_DATE_EPOCH=1796860800` and `FORCE_SOURCE_DATE=1`. The permanent research checkout has 15 parked tracked changes on the pre-migration branch. I moved my scratch clones into the role's `.scratch/` directory and scheduled removal of both clones and local build outputs after verification. I left earlier work in place, including the 271 research and 284 manuscript `.writer-*` directories that predate this round. No linked worktree was added.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/84af139cc2a38cb5e9af654ca85a480964b61eae/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/84af139cc2a38cb5e9af654ca85a480964b61eae/AUTHOR.md#10-dec--c1-unit-5-confirm-row-level-2-author--binds-the-c1-code-before-any-test-release-a12-item-22
[d3b]: https://github.com/dowlingwong/Agent_paper_B/blob/136976010589d2005829c740a9dbfc9149bbd21e/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript
[candidate]: https://github.com/dowlingwong/paper_B_manuscript/commit/1adf1b30203a5a66d562ae7d3fc650adb4776f8e
[c1]: https://github.com/dowlingwong/Agent_paper_B/tree/f9a7111865a52257a73c0a8bbcd91850c881db39/docs/r1/reports/c1_chain_check_20261210
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/14ec779290bd305ea7fac23326dd811b51206832/reports/20261210-186-hpo-audit-progress.md
[a4]: https://github.com/dowlingwong/Agent_paper_B/blob/64d184888322be05ad5dd6c2f0652481227080de/reports/20261210-01-a4-gate-release-path.md
