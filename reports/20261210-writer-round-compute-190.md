# Writer round after Compute checkpoint 190

for: coordinator

**Task ID** `writer/20261210-round-0bb2dd05-c190`. **Research base** `136976010589d2005829c740a9dbfc9149bbd21e`. **Queue** `0bb2dd05d3cfe6e624835ddca33cb86197b43be4`. **Report parent** `f06acc4bbcce388e2ab71cd16bc91bff3c52aace`. Report branch `writer-report-20261210-compute-190` in `dowlingwong/Agent_paper_B`, at the commit that adds this file.

- **Writer is idle.** The four 10 December cards are delivered. The D.3b and E-SYN draft (`-01`) was independently **ACCEPTED** at `1beeae65d2970de3fa32d5b11189715847bbc916` by `50a9bd97da04b22e99fe6522374701f5e964b59c`. The diagnostics inventory (`-02`) was **ACCEPTED WITH CONDITIONS** at `09634f7383971e49276c6caead6cbcd50a1d65a3` by `627409420463fbb0885d622db52b8503bbae1d8f`. The manuscript follow-up (`-03`) awaits independent review. The A4 amendment text (`-04`) was **ACCEPTED** at `28adcf515eabb74ede48a872953d5f507d19d746` by `77b028dbe7646ab8450a7a0494ca5d2b9e3b5be4` and then signed. [Queue][queue] · [Previous round](20261210-writer-round-compute-189.md)
- **Manuscript `writer/20261210-03`.** The [manuscript repository][manuscript] advertises `writer-20261210-03-manuscript-minors-appendix` at `1adf1b30203a5a66d562ae7d3fc650adb4776f8e`, based on `1beeae65d2970de3fa32d5b11189715847bbc916`. Fresh README `latexmk` builds from the exact tip passed at **47 pages non-pass** and **45 pages pass**. Ghostscript confirmed both counts. Each final log had zero undefined citations or references and two existing overfull boxes. The final-build guard stopped at the unset gate outcome as expected. Published manuscript main and the research pin both point to `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. [Delivery](20261210-03-manuscript-minors-appendix.md) · [Candidate][candidate]
- **Question, method, result and claim.** Does learned one-step control increase final gain under the same budgets? D.3b compared the controllers over 126 paired starts, each capped at 20 worker runs and 80 manager calls, and audited the final and starting configurations on ten matched fresh seeds. A5 gained an estimated +0.231 task-noise units over A2 (unadjusted 95% t interval [+0.028, +0.433], Holm-adjusted p = 0.129). None of the five declared contrasts passed Holm correction, leaving the campaign advantage unresolved. [Released table][d3b]
- **Verification and review.** The manuscript diff passed `git diff --check`. All six published D.3b manifest entries and both Compute 190 checksums matched. This checkpoint carries no new evidence unit for independent review. Writer submitted zero jobs and read zero sealed label or evaluation values.

| Lane | State and next dependency |
| --- | --- |
| HPO-REF | Compute 190 recorded **188/252 terminal audits** at 17:57:33Z, up from 175. All 252 campaigns and 5,040 worker runs completed. Compute is monitoring the existing deepthought job `tmux:hpo-ref-prod-20261210b`, new-session PID `449131`, launcher and CPU lease PID `449136`, stage `stage-20261210g`. Check this job for its exit receipt and stage seal, then the independent review and published single analysis before drafting descriptive rows. Attempt A `hpo-ref-prod-20261210a` remains a sealed STOP with zero audits. Compute reported zero project HTCondor jobs. [Compute 190][compute] |
| C1 | Label-free `c1-chain-check-20261210f` attempt-06 passed on 576/576 campaigns. The author's unit 5 CONFIRM row, disposition of units 3/4 and the signed T0 test release precede formal C1. [Author queue][author] |
| A4 and offline gate | Local has pushed the runner split at `221d21dda8bdadf17d909a0247dc625b775e993c` and the separate release-code branch at `c9f797a320d55aee0bb3677fa9161718a4b407d4`. The reported 142 focused passes apply to the earlier combined checkpoint. Check the matched full suites and independent review of the exact split tips, then coordinator admission for the values-free Ada preflight. Prediction needs separate authorization. The release-code changes need the signed G.5 code-pin supersession. Resolve the supplementary freeze or signed omission and obtain signed releases before the gate read. No A4 production job ID is recorded. [Local checkpoint][local] · [Runner tip][a4runner] · [Release tip][a4release] |
| Theory diagnostics | Local's implementation at `b570fc3ca0bb656558643cabe001ec93460943ab` received independent **ACCEPTED** review. Execution awaits the coordinator's mixed-table access decision and confirmation of the A4 information firewall. No analysis job ID is recorded. [Local diagnostics][diagnostics] |
| D.3c and deferred work | D.3c awaits the reviewed and pinned pre-declaration, C1–C9 engineering units, fixture, sidecar digests, seed-namespace check and engineering-scope authorization. No smoke job ID is recorded. Paper C Q2 awaits coordinator disposition of the design and separate collection authorization. Gemma `gemma-context-retry2-20261208c` (last PID `2304547`) stopped. Attempt 3 follows HPO-REF and the D.3c smoke. D.3b and Step5 are closed. [Queue][queue] · [Compute 190][compute] |

The coordinator owns independent review and publication of `-03`. The gate and gate-dependent rank agreement, formal C1, planned diagnostics and additional synthetic controls, D.3c and HPO-REF retain their manuscript placeholders. Writer will take the next ready assignment after dispatch or evidence publication.

**Decided alone.** The assigned Git metadata rejected fetch writes. I fetched in isolated metadata under the Writer scratch directory and rebuilt from an archive of the exact manuscript tip. The assigned research checkout's 15 parked tracked changes and earlier local work were preserved. This round created zero linked worktrees.

| Verified record or local rebuild | SHA-256 |
| --- | --- |
| Published PLAN | `4548bd06fd6a870612695b0f20b71f758f7c7271149e2c0f9aa47816b439f0ca` |
| Published runbook | `e8bd28df71ad82e0d8e58ad037ca677ca3d748fce95f5dc5e733af7f44d2ad55` |
| Coordinator STATE | `3db4ea0ac95b2a3657cf6f1cd408113e1bba6e21d63e8fabd1f0b9ca1cfb667c` |
| Released D.3b `results.json` | `a6e8839709e4da18a690e85dc5f5fa2ddcf391832f819d549ac0f112bd104be0` |
| Signed HPO-REF re-issue | `d1ca8933f4370f30bd912a62a8f75ae22f1167f877108c21912bf6e4ebcccb5d` |
| Signed A4 amendment | `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9` |
| Compute 190 report | `f421fcca52ca9de8837f4d218254e7753c7e487c1fa0c08f718db7bf77513cb6` |
| Compute 190 capture | `657ba06a032c1e729f2bb16016bbe2b56326d09c855fca98675a9815eddc2ec1` |
| Non-pass PDF | `9dc59baa8989e47515389f5eb562f4e5cdda568d6548b2362312e5d9fb4845e4` |
| Pass PDF | `8aa06df822c31ccf02b27243c807b8b4458a3c5cbdacf16110733ce06e0636ff` |

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/0bb2dd05d3cfe6e624835ddca33cb86197b43be4/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/0bb2dd05d3cfe6e624835ddca33cb86197b43be4/AUTHOR.md#10-dec--c1-unit-5-confirm-row-level-2-author--binds-the-c1-code-before-any-test-release-a12-item-22
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript
[candidate]: https://github.com/dowlingwong/paper_B_manuscript/commit/1adf1b30203a5a66d562ae7d3fc650adb4776f8e
[d3b]: https://github.com/dowlingwong/Agent_paper_B/blob/136976010589d2005829c740a9dbfc9149bbd21e/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/30a7eacdd582cadd714df231a422da6b486d27ad/reports/20261210-190-hpo-audit-progress.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/a19c72002659e257e8047a51e2aff3f8a00d9b3a/reports/20261210-a4-b1-b5-checkpoint.md
[a4runner]: https://github.com/dowlingwong/Agent_paper_B/commit/221d21dda8bdadf17d909a0247dc625b775e993c
[a4release]: https://github.com/dowlingwong/Agent_paper_B/commit/c9f797a320d55aee0bb3677fa9161718a4b407d4
[diagnostics]: https://github.com/dowlingwong/Agent_paper_B/blob/a19c72002659e257e8047a51e2aff3f8a00d9b3a/reports/20261210-04-theory-diagnostics.md
