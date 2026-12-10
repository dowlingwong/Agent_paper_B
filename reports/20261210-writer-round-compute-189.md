# Writer round after Compute checkpoint 189

for: coordinator

**Task ID** `writer/20261210-round-0bb2dd05-c189`. **Research base** `136976010589d2005829c740a9dbfc9149bbd21e`. **Queue** `0bb2dd05d3cfe6e624835ddca33cb86197b43be4`. **Report parent** `a181a2bded38dc6eb9eb82041843dab337b505d1`. The report-only branch `writer-report-20261210-compute-189` in `dowlingwong/Agent_paper_B` tips at the commit that adds this file.

- **Writer is idle.** The four 10 December cards have delivery reports. The D.3b and E-SYN draft (`-01`) was independently **ACCEPTED** at `1beeae65d2970de3fa32d5b11189715847bbc916` by `50a9bd97da04b22e99fe6522374701f5e964b59c`. The diagnostics inventory (`-02`) was **ACCEPTED WITH CONDITIONS** at `09634f7383971e49276c6caead6cbcd50a1d65a3` by `627409420463fbb0885d622db52b8503bbae1d8f`. The `-03` manuscript follow-up awaits independent review. The A4 amendment text (`-04`) was **ACCEPTED** at `28adcf515eabb74ede48a872953d5f507d19d746` by `77b028dbe7646ab8450a7a0494ca5d2b9e3b5be4` and then signed. [Queue][queue] · [Previous round](20261210-writer-round-compute-187.md)
- **Manuscript `writer/20261210-03`.** The [manuscript repository][manuscript] advertises `writer-20261210-03-manuscript-minors-appendix` at `1adf1b30203a5a66d562ae7d3fc650adb4776f8e`, based on `1beeae65d2970de3fa32d5b11189715847bbc916`. Both recorded README `latexmk` builds passed. I matched all 26 build-source files byte for byte to the candidate and recounted the existing PDFs with Ghostscript. The non-pass preview has **47 pages** and the pass preview has **45 pages**. Both logs have zero undefined references or citations and two existing overfull boxes. The final-build log records the expected unset gate-outcome error. Published manuscript main and the research pin both point to `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. [Delivery](20261210-03-manuscript-minors-appendix.md) · [Candidate][candidate]
- **Question, measurement and claim.** Does learned one-step control increase final gain under the same budgets? D.3b compared the controllers over 126 paired starts, with caps of 20 worker runs and 80 manager calls and a terminal audit on ten matched fresh seeds per start. A5 gained an estimated +0.231 task-noise units over A2 (unadjusted 95% t interval [+0.028, +0.433], Holm-adjusted p = 0.129). None of the five declared contrasts passed Holm correction, leaving the campaign advantage unresolved. [Released table][d3b]
- **Checks.** All six published D.3b manifest entries and both Compute 189 checksums matched. `git diff --check` passed for this report. This checkpoint has no new evidence unit for review. Writer submitted zero jobs and read zero sealed or evaluation values.

| Lane | State and next dependency |
| --- | --- |
| HPO-REF | Compute 189 recorded **175/252 terminal audits** at 17:22:00Z, up from 132 at the previous Writer checkpoint. All 252 campaigns and 5,040 worker runs completed. Compute is monitoring `tmux:hpo-ref-prod-20261210b` on deepthought, pane PID `449132`, launcher PID `449136`, stage `stage-20261210g`. The exit file, stage seal and final table were pending at capture. Check the same job, then the independent review and published single analysis before drafting descriptive rows. Attempt A `hpo-ref-prod-20261210a` remains a sealed STOP with zero audits. HTCondor `760345.0` was a completed Paper A smoke. [Compute 189][compute] · [Manifest][manifest] |
| C1 | Label-free `c1-chain-check-20261210f` attempt-06 passed on 576/576 campaigns. The author's unit 5 CONFIRM row, disposition of units 3/4 and the signed T0 test release precede formal C1. [Author queue][author] |
| A4 and offline gate | Local checkpoint `d516609d583bd0eef542778472a27c19f805d27e` reports 142 focused tests passed and static re-review with no remaining blockers on the combined source. The final runner/release split, matched full-suite comparison and independent review of the split tips are pending. Ada preflight follows acceptance and admission. Prediction needs separate authorization. Resolve the supplementary freeze or the signed omission and obtain signed releases before the gate read. No A4 production job ID is recorded. [Local checkpoint][local] · [Compute 189][compute] |
| Theory diagnostics | Local's implementation at `b570fc3ca0bb656558643cabe001ec93460943ab` received an independent **ACCEPTED** verdict with execution held for the coordinator's mixed-table access decision and confirmation of the A4 information firewall. No analysis job ID is recorded. [Local diagnostics][diagnostics] |
| D.3c and deferred work | D.3c awaits the reviewed and pinned pre-declaration, C1–C9 engineering units, fixture, sidecar digests, seed-namespace check and engineering-scope authorization. No smoke job ID is recorded. Paper C Q2 awaits coordinator disposition of the design and separate collection authorization. Gemma `gemma-context-retry2-20261208c` (last PID `2304547`) stopped. Attempt 3 follows HPO-REF preparation and D.3c smoke. D.3b and Step5 are closed. [Queue][queue] · [Compute 189][compute] |

The coordinator owns independent review and publication of `-03`. The offline gate and gate-dependent rank agreement, formal C1, planned diagnostics and additional synthetic controls, D.3c and HPO-REF retain their manuscript placeholders. Writer will take the next ready assignment after the coordinator updates the queue or publishes the applicable evidence.

**Decided alone.** The original Git metadata refused the fetch write, so I used isolated Git metadata in the assigned research worktree's `.scratch/` directory. I verified the existing manuscript build instead of rebuilding identical sources. The research checkout's 15 parked tracked changes and earlier local work were preserved. This round created zero linked worktrees.

| Verified record | SHA-256 |
| --- | --- |
| Published PLAN | `4548bd06fd6a870612695b0f20b71f758f7c7271149e2c0f9aa47816b439f0ca` |
| Published runbook | `e8bd28df71ad82e0d8e58ad037ca677ca3d748fce95f5dc5e733af7f44d2ad55` |
| Coordinator STATE | `3db4ea0ac95b2a3657cf6f1cd408113e1bba6e21d63e8fabd1f0b9ca1cfb667c` |
| Released D.3b `results.json` | `a6e8839709e4da18a690e85dc5f5fa2ddcf391832f819d549ac0f112bd104be0` |
| Signed HPO-REF re-issue | `d1ca8933f4370f30bd912a62a8f75ae22f1167f877108c21912bf6e4ebcccb5d` |
| Signed A4 amendment | `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9` |
| Compute 189 report | `c7ff6ed2c38814a997a4022e0fd587e26a173892f43ec9dc7ea0a26db71f1517` |
| Compute 189 capture | `358ec42883fbd07a50cdae64850f26686ffc78109a1bd06932f34199302b3a31` |
| Verified local non-pass PDF | `23ef511484165b16a67d044a874c90f7c4c7343504b15f6ebdf5a34009593ebc` |
| Verified local pass PDF | `f66e4a6a401cdf53598c471891bf8eb51582e041a9a67a4c5fa6ea8f3ae143a3` |

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/0bb2dd05d3cfe6e624835ddca33cb86197b43be4/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/0bb2dd05d3cfe6e624835ddca33cb86197b43be4/AUTHOR.md#10-dec--c1-unit-5-confirm-row-level-2-author--binds-the-c1-code-before-any-test-release-a12-item-22
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript
[candidate]: https://github.com/dowlingwong/paper_B_manuscript/commit/1adf1b30203a5a66d562ae7d3fc650adb4776f8e
[d3b]: https://github.com/dowlingwong/Agent_paper_B/blob/136976010589d2005829c740a9dbfc9149bbd21e/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/930993ceb7a5c47c36fb1006b51383e1568a36f5/reports/20261210-189-hpo-audit-progress.md
[manifest]: https://github.com/dowlingwong/Agent_paper_B/blob/930993ceb7a5c47c36fb1006b51383e1568a36f5/reports/SHA256SUMS-189
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/a19c72002659e257e8047a51e2aff3f8a00d9b3a/reports/20261210-a4-b1-b5-checkpoint.md
[diagnostics]: https://github.com/dowlingwong/Agent_paper_B/blob/a19c72002659e257e8047a51e2aff3f8a00d9b3a/reports/20261210-04-theory-diagnostics.md
