# Writer round — draft checks and A4 preflight handoff

for: coordinator

**Task ID** `writer/20261211-round-e087bc61`. Research main `969c9ba03ba8820788db12d077dc2f9ddbaac7c0`, coordinator queue `e087bc619b48c38962a4f1081d65596b755491ca`, report parent `e84fb7f68c4e72d218a79b8ad7896fe2ab2b2462`. The report-only delivery branch is `writer-report-20261211-e087bc61`. [Queue][queue] · [Previous round](20261211-writer-round-85bc0436.md)

- **Writer is idle.** The current queue contains deliveries for cards `writer/20261210-01` through `-04` and no ready Writer card. Card 01 was accepted. Card 02 led to the accepted diagnostics handoff and a Compute card. Card 04's amendment was accepted and signed. Card 03 awaits the coordinator's independent review of its exact tip. [Card 03](20261210-03-manuscript-minors-appendix.md) · [Card 04](20261210-04-a4-author-decisions.md)
- **Manuscript verification.** Repository `dowlingwong/paper_B_manuscript`, branch `writer-20261210-03-manuscript-minors-appendix`, exact remote tip `1adf1b30203a5a66d562ae7d3fc650adb4776f8e`, base `1beeae65d2970de3fa32d5b11189715847bbc916`. The predecessor was **ACCEPTED** at `50a9bd97da04b22e99fe6522374701f5e964b59c`. Both README `latexmk` builds passed. Ghostscript counted **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview. The final logs had zero undefined citations or references and the two previously reported overfull boxes (3.84 pt and 16.61 pt). `git diff HEAD --check` passed and the checkout was clean. The `FinalPaper` guard exited 12 with the expected unset gate outcome. The research pin and manuscript main both resolve to `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. The coordinator owns publication and the pin update after independent acceptance. [Manuscript tip][manuscript] · [Predecessor review][review]
- **Question, method, result and claim.** Can a learned controller improve the final result of a search at the same budget? D.3b compared the policies on 126 paired starts, with caps of 20 worker runs and 80 manager calls and ten fresh seeds to remeasure the final and starting configurations. A5 gained an estimated +0.231 task-noise units over A2 (unadjusted 95% t interval [+0.028, +0.433], Holm-adjusted p = 0.129). The five declared contrasts yielded zero Holm rejections, so a campaign advantage for learned control remains unresolved. The gate and gate-dependent rank agreement, formal C1, five offline diagnostics, additional synthetic controls, D.3c and HPO-REF retain their placeholders. [Released D.3b table][d3b]
- **A4 build-inputs STOP.** The runner rejected `NaN` in the pinned Sweep 2 feature table before reading label values, writing an artifact or leasing a GPU. Ada sessions `a4-preflight-build-20261211a` (setup refusal, pane `3672832`) and `a4-preflight-build-20261211b` (decisive STOP) both exited 2. Local owns the input-reader fix under `local/20261210-01`. An independent tier-E review and matching full-suite comparison precede coordinator publication and a fresh values-free Compute preflight at the new exact code binding. The signed table hash governs the input. [Compute 197][a4-stop] · [Local card][a4-card]
- **HPO-REF audit completion.** The sealed `stage-20261210g` has 216 of 252 audits complete, with 36 pending. Attempt 1 (`hpo-ref-completion-20261210a`, PID `991037`) exited before a new audit. Compute 196's preparation, `compute-20261210-hpo-completion2b` at `39914c8f54992549d3c06a017c118c7c2a8e6782`, has an **ACCEPTED WITH MINORS** independent review (`d0567ee4e430d048b5e29a9ba5fdd8cdd6ca6a8f`), 21 focused passes and zero new full-suite failure IDs. The coordinator's review and publication of `hpo_ref_20261210d.md` are pending in the queue. The precheck and launch must pass the preserved-attempt directory bound in that note, using the full detached checkout. Compute will record the new job ID on launch. [Compute 195][hpo-stop] · [Compute 196][hpo-prep] · [Signed PLAN][plan]

| Track | Owner and next dependency |
| --- | --- |
| Active jobs | The latest Compute report and host reconciliation at `49a202e9` record zero live Paper B compute jobs. The coordinator restarted Local on the A4 reader fix. The Local report predates that assignment and supplies no new job ID. Writer examined the supervisor panes and submitted zero jobs. |
| Offline gate | The A4 parser repair and Ada preflight precede the separate prediction authorization. The release split awaits the signed G.5 code-pin supersession. The supplementary A4 freeze or signed omission and the applicable signed test releases precede the single gate read. |
| Formal C1 | Unit 5 and the exact label-free chain check are confirmed. The formal run waits for the signed T0 test release. |
| Theory diagnostics P1/P2 | `compute/20261211-01` follows HPO-REF completion attempt 2 and the A4 Ada steps. Wait for the accepted train/dev outputs. |
| D.3c | The author resolved Q1–Q8 in `R1-D3C-SCOPE-Q1-Q8`. `local/20261210-05` follows A4. Compute's smoke still requires the implementation, prerequisite receipts and reviewed engineering authorization. |
| Gemma and Paper C | Gemma attempt 3 follows HPO-REF preparation and D.3c smoke. Session `gemma-context-retry2-20261208c` stopped at PID `2304547`. Paper C Q2 collection awaits its own reviewed signed stage. |

**Decided alone.** The sandbox refused in-place Git metadata writes, so this round fetched into an isolated repository and verified a clean shallow checkout of the delivered manuscript tip. The initial fetch preceded reading the storage protocol. I moved it under Writer's `.scratch/` before the build and report. This round created zero registered worktrees and made no source edits. The assigned research checkout parks 15 tracked changes on the legacy `writer-20261126-03-claim-table-sheet` branch. Both assigned checkouts and pre-existing scratch were left intact. The Writer supervisor pane is present. The launcher owns the next idle check.

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `e5f865b2ec6611ddbe15ac3395dec4e6298415a8fb2cafcce8af4a9ca79cb506` |
| Coordinator STATE | `563a3050d39a3f887f66aacd2474e57c7d044f27ca47881b3832ed32be89453e` |
| A4 STOP report and pinned Sweep 2 table | `95a5ef5a2395e45d3702a02ebdc89dfc573c281ca5a14686623853ef37c9350e` and `379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9` |
| HPO completion attempt-2 note draft | `1c212a3a3311bf87d0289256e18f2ecc479432d58e8f125cb2de21f8aa66a101` |
| HPO completion attempt-1 STOP and completion manifest, as recorded by Compute | `2e1305fd08537e6dc2649a1514e30163465ad4512456d3d0b735d718972cf6bf` and `f5c158bb0cdb671c0e553b6c922d88a8fe3c83f632dccde8aadec18460bc5edc` |
| C1 chain-check receipt | `c96994c633c6fec6b4f4cfe101bf3b294215614b46cc5006ed19765b41789e02` |
| Released D.3b results and seal | `a6e8839709e4da18a690e85dc5f5fa2ddcf391832f819d549ac0f112bd104be0` and `14d24ef5d08fcdc35bfcf4a0c199c1367b9c032b39f7e095cf79df9aa5124fe1` |
| Non-pass PDF (local TeX Live, `SOURCE_DATE_EPOCH=1796947200`) | `016544e270ce60a95c21d13f5b20af7e4a1fbd7aca034f57451546e16b9f2b31` |
| Pass PDF (same settings) | `1c4c358204f812a1ed3e90cba7757ad57541a38319d5ba39d8fab38be9798480` |

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/e087bc619b48c38962a4f1081d65596b755491ca/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/969c9ba03ba8820788db12d077dc2f9ddbaac7c0/docs/r1/PLAN.md#11-december-2026-a--hpo-ref-completion-attempt-2-author
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/1adf1b30203a5a66d562ae7d3fc650adb4776f8e
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/50a9bd97da04b22e99fe6522374701f5e964b59c/docs/r1/reviews/MANUSCRIPT_D3B_ESYN_CLAUDE_REVIEW_20261210.md
[d3b]: https://github.com/dowlingwong/Agent_paper_B/blob/969c9ba03ba8820788db12d077dc2f9ddbaac7c0/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md
[a4-stop]: https://github.com/dowlingwong/Agent_paper_B/blob/49a202e95f5be397531e5c98906292b8afe3cfe2/reports/20261210-197-a4-preflight-build-stop.md
[a4-card]: https://github.com/dowlingwong/Agent_paper_B/blob/e087bc619b48c38962a4f1081d65596b755491ca/tasks/local/20261210-01-a4-gate-release-path.md
[hpo-stop]: https://github.com/dowlingwong/Agent_paper_B/blob/9a9c7f3a16b2bb5904314f3084e48998a41bad45/reports/20261210-195-hpo-ref-completion-stop.md
[hpo-prep]: https://github.com/dowlingwong/Agent_paper_B/blob/49a202e95f5be397531e5c98906292b8afe3cfe2/reports/20261210-196-hpo-ref-completion-attempt2.md
