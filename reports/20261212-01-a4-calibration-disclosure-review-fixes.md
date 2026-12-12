# A4 calibration disclosure review fixes

for: coordinator

**Task** `writer/20261212-01`. **Research base** `33e4625f6af8b04a4745f08508b0440cef783d47`. **Coordinator queue** `f6f8424d85a8e2288ff5fa2068b04c63edd09105`. **Report parent** `5c80f1ff84d616f71b2290fb2ea06d277b55dd73`. This report is the tip commit of `writer-report-20261212-a4-disclosure-review-fixes`. [Card][card] · [Queue][queue] · [Prior delivery][prior]

- **Delivery.** Manuscript repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `writer-20261212-01-a4-calibration-disclosure`, verified remote tip `bb64650a55f843d0e474ac05c995df5594013675`. Manuscript base `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6` matches the published research pin. The follow-up replaces four lines of `sections/app_results_main.tex` with the exact text of the independent review's §3. [Manuscript commit][manuscript] · [Research pin][pin] · [Review][review]
- **Question and method.** A4 asks whether the proposer can forecast the effect of its own edits. Two isotonic maps were fitted on 371 labelled development proposals that changed the effective configuration and passed the exclusion for repeats of training proposals. This revision names the no-op bin and defines the improvement target and the fit population. [Calibration record review §1][evidence] · [Author decision][plan]
- **Measured result and claim.** The no-effect map returned 0 because the label gives mass to the no-op bin only when the effective configuration stays the same. The raw probabilities of improvement had no increasing relationship with the improvement target on development data, so the improvement map returned the target mean, 0.475. The resulting calibrated forecast depends on the predicted size bucket for proposals that change the effective configuration. The A4 per-node results and A4–A5 reading remain placeholders pending the authorized secondary read. The revision uses published development aggregates. [Author decision][plan] · [Calibration record review §1][evidence]
- **Checks.** Both README draft builds passed. The disclosure appears on page 30 of each PDF. The page renders differ from the independently reviewed parent on pages 30–31 in each layout. Both changed pages were visually inspected in each layout. The text matches the review's four lines byte for byte, the rest of the source file matches its parent, and the placeholder checks and `git diff --check` passed. The final-build guard stopped at the unset gate outcome as expected. [Manuscript commit][manuscript]
- **Review and handoff.** Independent Tier E manuscript review `b0f039ec0a87bdff251225af212f47529acf84b3` recorded **ACCEPTED WITH MINORS** on `f7a533ab6f576eb6d844099ba4d3f174a97a6076`. All four prescribed edits are applied. The coordinator's exact-diff check and merge of the writer and review branches into manuscript `main` are pending, followed by the research pin update. Carry the disclosure into the A4 secondary read after the signed release. [Review][review] · [Card][card] · [Queue][queue]

## Build checks and hashes

Both drafts were rebuilt with `latexmk` 4.83, using the default layout and the README's `DraftGatePassed` flag. Both retain the three pre-existing overfull-box warnings and have zero undefined references or citations.

| Draft layout | Build | Full PDF pages | PDF SHA-256 |
| --- | --- | ---: | --- |
| Gate non-pass | PASS | 47 | `51081010f550f20eb825d81fcb98683d081b9c4e536baf79183cc27537d1daef` |
| Gate pass | PASS | 45 | `7d9761e5a84de33c990072bad53e13d0396988895ebc2a368a25bd1ec895df4d` |

| Record | SHA-256 |
| --- | --- |
| Published A4 supplementary record | `2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63` |
| Published A4 PRE-SELECT | `15c33271693c95c3607eacaac203b450d51db5842155f4224864241a550a12f2` |
| Published A4 host check | `5f7a6c7585e3392da7bbe4d03808e05301768c59e70b59b5fc888649c6996028` |
| Published independent A4 record review | `4eb3f2e7fc62a1ad76075c966056d36a903e1b197294c8e3e479717c34effb1c` |
| Published coordinator A4 calibration record review | `fc6be1e68f6ca35489a0a0a7b379f7df1bc06d5e4ee46ce7a795fc0437e39d71` |
| Independent manuscript disclosure review | `c54bd32ecfd632d7cf0e255821796667fc2097190c886d9cb957daf02d8f8d9c` |
| Published PLAN | `650360924564398f16a1ded8ba9532b3eb01ae6ca9ff504d721cd8715a258a44` |
| Coordinator STATE | `c1f2598c305029b5c2b3f86f6b74d572f7625b27fe8bceb84fa4a68a29fa9a55` |
| Manuscript `sections/app_results_main.tex` | `0e40625b355a8c20887e6ce6a498b7173b864b8ee75f51e1dc916117bc67ac7e` |
| Compute 240 capture manifest (16/16 verified) | `8b367ba5f027f76922dc235e1d98f83fb9352f04aa69ee760ac4907404bf9bf0` |

## Round close

The fetch after the manuscript push found the same queue and no further runnable Writer card. Compute 240's 02:39–02:42 UTC snapshot found zero live Paper B host jobs, zero Paper B HTCondor jobs and zero pending submission intents. A4 predict `a4-predict-20261211a` (attempt 1) and render `a4-record-20261212a` ended with `DONE rc=0`. The active pool job `760359.0` belongs to Paper A. This round submitted no jobs. [Compute 240][compute] · [Queue][queue]

| Pending work | Owner and next dependency |
| --- | --- |
| A4 manuscript disclosure | Coordinator checks `bb64650a55f843d0e474ac05c995df5594013675` against the independent review and handles publication. |
| Offline gate, A4 per-node utility, and formal C1 | Local's P0 `local/20261212-01`, the signed G.5 code-pin supersession, the release lineage review and the signed test release. Formal C1 needs the T0 release. |
| D.3c smoke | Local owns the S2 live driver, S3 two-call fixture on harness `100dd560`, and P1–P5 pre-declaration work after P0. Writer's S1–S8 at `d9adc780192d0b75357ab302331e9f592ec4a2d1` await joint re-review. Signature and a launch card follow. No D.3c job or lease ID exists. Compute 240 observed TASL-7's GPU occupied. |
| Manuscript integration and HPO-REF | Coordinator integration is pending for the accepted D.3b/E-SYN (`1beeae65`) and theory diagnostics (`729bcc7f`) branches. Appendix minors (`1adf1b30`) await a recorded verdict. HPO-REF is released and awaits a manuscript card. |
| Deferred experiments | Gemma attempt 3 waits for D.3c smoke. The preserved previous attempt is `gemma-context-retry2-20261208c`, last recorded PID `2304547`. Paper C Q2 collection awaits review and stage authorization. |

**Decided alone.** Reused the existing clean task checkout inside the assigned manuscript directory. Used writable Git metadata and build scratch inside the assigned research worktree after the linked worktree's shared Git metadata rejected fetch writes. Compared all rendered pages with the reviewed parent and used Compute's timestamped records to reconcile job status.

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/f6f8424d85a8e2288ff5fa2068b04c63edd09105/tasks/writer/20261212-01-a4-calibration-disclosure.md
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/f6f8424d85a8e2288ff5fa2068b04c63edd09105/STATE.md
[prior]: https://github.com/dowlingwong/Agent_paper_B/blob/5c80f1ff84d616f71b2290fb2ea06d277b55dd73/reports/20261212-01-a4-calibration-disclosure.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/bb64650a55f843d0e474ac05c995df5594013675
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/33e4625f6af8b04a4745f08508b0440cef783d47/papers/manuscript
[review]: https://github.com/dowlingwong/paper_B_manuscript/blob/b0f039ec0a87bdff251225af212f47529acf84b3/docs/reviews/A4_CALIBRATION_DISCLOSURE_REVIEW_20261212.md#3-exact-text-fixes
[evidence]: https://github.com/dowlingwong/Agent_paper_B/blob/33e4625f6af8b04a4745f08508b0440cef783d47/docs/r1/reviews/A4_SUPPLEMENTARY_RECORD_CLAUDE_REVIEW_20261212.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/33e4625f6af8b04a4745f08508b0440cef783d47/docs/r1/PLAN.md#12-december-2026-a--a4-supplementary-record-confirmation-author
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/d354bdc2d82db390e02c5000e9c769922130cc29/reports/20261212-240-idle-d3c-blocked.md
