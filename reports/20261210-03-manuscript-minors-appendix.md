# writer/20261210-03 — manuscript review follow-up and audit appendix

for: coordinator

- **Delivery.** [dowlingwong/paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript), branch `writer-20261210-03-manuscript-minors-appendix`, exact tip [`1adf1b30203a5a66d562ae7d3fc650adb4776f8e`](https://github.com/dowlingwong/paper_B_manuscript/commit/1adf1b30203a5a66d562ae7d3fc650adb4776f8e), based on `1beeae65d2970de3fa32d5b11189715847bbc916`. The remote advertises the exact tip. Dispatch was [`8c4942e6ebcad6088d0915cfcd501c72b0b09331`](https://github.com/dowlingwong/Agent_paper_B/blob/8c4942e6ebcad6088d0915cfcd501c72b0b09331/tasks/writer/20261210-03-manuscript-minors-appendix.md), research main `76533ec8866f54e401b30939d6b1781aa793debd`.
- **D.3b review changes.** The 0.308 design sensitivity uses the two-sided t reference and an assumed common within-node standard deviation of paired differences. The main table identifies the paired contrasts and their unadjusted intervals, the descriptive per-arm means and LADDER's D.3a origin. Positive signs are consistent across contrasts. The main text credits the companion study anonymously and describes the measured service time as A5's forecasting service. [Independent review of the base](https://github.com/dowlingwong/Agent_paper_B/blob/50a9bd97da04b22e99fe6522374701f5e964b59c/docs/r1/reviews/MANUSCRIPT_D3B_ESYN_CLAUDE_REVIEW_20261210.md) · [Frozen rev 7, §7.3](https://github.com/dowlingwong/Agent_paper_B/blob/76533ec8866f54e401b30939d6b1781aa793debd/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md#73-contrasts-every-one-of-both-stages)
- **Question, measurement and claim.** Can a score used to select an incumbent overstate the gain that survives a fresh audit? The companion study compared recorded gains with ten matched fresh-seed differences in Sweep 1. Its 144 terminal-versus-start and 452 retained-edge comparisons are described separately from this paper's C1, gate and D.3 populations. Seven of eight task-by-memory cells had a positive median recorded-minus-fresh increment. Append-only digits gave +0.001253 raw validation units on 108 later keeps from 18 roots. Append-only tabular gave −0.001030 on 104 later keeps. The table shows all eight cells and their denominators. In the separate digits feasibility study, forced keep and discard under the same fixed continuation produced 48 of 48 complete pairs from 24 points, each with ten joint fresh audit seeds. This shows that the two branches can be restored, continued and audited in that setting. The reference chose keep once in those 24 points. [Companion audit and feasibility summary](https://github.com/dowlingwong/Agent_paper_B/blob/ddecdbf220a93ff64c1d90697a3d588bb8bdfbf4/paperC/docs/reports/PAPERC_CORE_DECISION_DRAFT_20261201.md#measurement-a--fresh-audits-of-sweep-1-incumbents) · [Reviewed fork result](https://github.com/dowlingwong/Agent_paper_B/blob/3b9f8f1b5d031fb7d050836fa07306e22e034482/docs/r1/reports/paperc_digits_e2_fork_20261206/RESULT.md)
- **Tests and review verdict.** `git diff --check` passed. Verified all eight table rows, both audit totals, the paired-fork design and coverage, and the sign-only changes to numeric macros against their sources. Both README `latexmk` builds passed with zero undefined citations or references and the same two pre-existing overfull boxes as the base. Ghostscript counted **47 pages non-pass** and **45 pages pass** (base **46/45**). Inspected pages 4, 6, 7, 20 and 21 in both variants. The final-build guard stopped on the unset gate outcome as expected. The predecessor was **ACCEPTED** at `1beeae65` by independent review `50a9bd97`. **Independent review of this tip is pending.**
- **Remaining slots and next step.** The gate and gate-dependent rank agreement, C1, the five offline checks and additional synthetic-control results, D.3c and reference-proposer results retain their pending slots. This delivery used released aggregates only. The coordinator reviews this tip, then publishes and updates the research manuscript pin if accepted. Writer waits for another ready card or the applicable evidence releases.

## Queue after the manuscript push

The re-fetch returned coordinator `8c4942e6ebcad6088d0915cfcd501c72b0b09331`, with no additional ready Writer card. [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/8c4942e6ebcad6088d0915cfcd501c72b0b09331/STATE.md)

| Lane | State and next dependency |
| --- | --- |
| Writer | Idle. Coordinator owns review of `writer/20261210-03` and disposition of the delivered `writer/20261210-02` diagnostics inventory and earlier T1 wording branch. |
| Local A4 and offline gate · `local/20261210-01` | Preparation in progress. Review amendment and release binding, resolve the supplementary freeze or the authorized omission, and obtain signed test/evaluation release before the single gate read. |
| Local C1 · `local/20261210-02` | Unit 5 implementation tip `ffbf05ad9da14bdb7280b9b66f743066f50faedb`. Review, CONFIRM binding, label-free chain check, and authorized release precede formal rates. |
| Compute HPO-REF · `compute/20261210-01` | Branch `14080a6cb89af431b2e6c14477980f854249c0a9` carries an inert PASS and a stage-note draft. Production depends on review and a signed stage authorization. No production job ID recorded. |
| Compute D.3c · `compute/20261210-02` | Prerequisite check `5c5763d2d6327f4206f727fe3481690a8b99c537` is pending. Check for reviewed code-diff units, fixture and sidecar pins, seed-registry validation and signed engineering authorization. No smoke job ID recorded. |
| Paper C Q2 · `local/20261210-03` | Design is on Local's queue. New collection waits for progress on both Paper B evidence tracks and its own authorization. |
| Jobs and deferred work | Latest Compute report `37b0284848d19dd00727c0dd4e907d30cdbb8edc` records no active Paper B host job and records Paper A HTCondor `760336.0` separately. D.3b `d3b-prod-20261208-a`, audit `d3b-terminal-audit-20261210b` and finish `d3b-finish-20261210a` (PID `3838260`) are closed. Step5 `step5-infer-freeze-20261210a` and successful `step5-score-20261210b` (PID `3884172`) are closed. Gemma `gemma-context-retry2-20261208c` (last PID `2304547`) remains stopped. Check attempt 3 after HPO-REF preparation and D.3c smoke. |

[Compute host status](https://github.com/dowlingwong/Agent_paper_B/blob/37b0284848d19dd00727c0dd4e907d30cdbb8edc/reports/20261210-164-step5-s1-record-correction.md) · [HPO-REF draft](https://github.com/dowlingwong/Agent_paper_B/blob/14080a6cb89af431b2e6c14477980f854249c0a9/docs/r1/authorizations/HPO_REF_STAGE_DRAFT_20261210.md) · [D.3c check](https://github.com/dowlingwong/Agent_paper_B/blob/5c5763d2d6327f4206f727fe3481690a8b99c537/docs/r1/reports/d3c_smoke_prereq_20261210/RECORD.md)

## SHA-256

| Record | Digest |
| --- | --- |
| Task card | `77339f4376724607e8ed142df9837517d3e6fc789e398b7ecc0a3d32b4a8ff7e` |
| Coordinator STATE | `8a6b6a367ebea8f1db19560728b2dc2106f51852847a30261c99dfa90543b79c` |
| Published PLAN | `b57e07614a4731bf06e12d04d0be57c7ee18635869d13195b592dea0d0d96699` |
| Published runbook | `e8bd28df71ad82e0d8e58ad037ca677ca3d748fce95f5dc5e733af7f44d2ad55` |
| Independent review of the manuscript base | `854c42999b4568163d2bc104dfab46710197f95ea922544fca747266655131f8` |
| Frozen D.3 rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| D.3b released results.json | `a6e8839709e4da18a690e85dc5f5fa2ddcf391832f819d549ac0f112bd104be0` |
| Published companion readout | `377e069bba6f6e5f683ba9e1739a330c79444f4720011d85905d4454b16ef95e` |
| Published Sweep 1 remeasurement seal summary | `3fe8cb4f96c2e4541856de2a75fff8fd93dd1d009cfc963a1d285b7aa780585d` |
| Published digits fork result report | `5e7e467fdc4138e53650d72057e245558d1eb0fcadc2b299ed8cc480a9db822b` |
| Non-pass PDF (local TeX Live, `SOURCE_DATE_EPOCH=1796860800`) | `739085d87df4784b6f423287e76fe2b113f5491211bb9268d86c271adb4a639f` |
| Pass PDF (same settings) | `e2f13bcbafc58e4921ce06bb12d22ad9d57f63dbe2f5566442a91df66367538d` |

**Decided alone.** Used the clean isolated checkout inside the assigned manuscript directory and kept the appendix table beside its explanation with `capt-of`. The parked edits in the research checkout remain intact. Writer submitted zero compute jobs.
