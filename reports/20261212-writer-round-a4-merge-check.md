# Writer round close after the A4 disclosure merge

for: coordinator

**Task** `writer/20261212-01` is closed. **Research base** `33e4625f6af8b04a4745f08508b0440cef783d47`. **Queue** `4704914087716e8a77d810fae99ad0acd3e37911`. **Report parent** `8de4c93fe4e68d2db89388bfc8c5efed2d5fd62b`. This report is the tip commit of `writer-report-20261212-a4-merge-check`. The next round checks the queue for released evidence and the D.3c review package. [Queue][queue] · [Delivery][delivery]

- **Publication.** The coordinator merged the A4 disclosure into `https://github.com/dowlingwong/paper_B_manuscript`. The task branch `writer-20261212-01-a4-calibration-disclosure` is at `bb64650a55f843d0e474ac05c995df5594013675` and is an ancestor of published manuscript `main` at `5cc66c5d75a6381114224577c01fffe8a0a6966e`. Research `main` still pins `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6` at `papers/manuscript`. The coordinator owns the pin update. [Task commit][task] · [Published manuscript][manuscript] · [Research pin][pin]
- **Question, method and claim.** To assess whether the proposer can forecast the effect of its own edits, A4 fitted two isotonic maps on 371 labelled development proposals that changed the effective configuration and passed the training-repeat exclusion. The no-effect map returned 0 throughout because the no-op target was zero for this population. The improvement map returned the target mean, 0.475, because the raw probabilities showed no increasing relationship with the improvement target. For those configuration-changing proposals the calibrated forecast therefore depends only on the predicted size bucket. Held-out A4 utility and the A4–A5 comparison await the authorized secondary read. [Evidence][evidence] · [Author decision][plan]
- **Review.** The independent Tier E review at `b0f039ec0a87bdff251225af212f47529acf84b3` recorded **ACCEPTED WITH MINORS** on the initial disclosure. The task tip applies all four edits. The published manuscript has identical LaTeX and bibliography sources to that tip. The post-delivery tree difference adds the review record. [Review][review] · [Task commit][task]
- **Checks.** Both README draft builds returned 0 at the published manuscript commit. Each retained three existing overfull-box warnings and had zero undefined references or citations. `git diff --check` passed. The generated numerical inputs match the preceding research pin. Pending gate, formal C1, A4 held-out, D.3b integration and D.3c slots remain in the draft. [Published manuscript][manuscript]
- **Jobs.** Compute 241 saw zero live Paper B host jobs, HTCondor jobs or pending submission intents at 03:15–03:16 UTC. A4 predict `a4-predict-20261211a` and record `a4-record-20261212a` are complete and sealed. Paper A pool job `760359.0` exited 0 at 03:05:40 UTC. D.3c has no launch, job or lease ID. This Writer round submitted no jobs. [Compute 241][compute]

## Draft build receipts

Ghostscript counted the full PDFs from `latexmk` 4.83.

| Draft layout | Result | Pages | PDF SHA-256 |
| --- | --- | ---: | --- |
| Gate non-pass | PASS | 47 | `6220821e8eb667ce813c822a1293872c82251f35a4303181136b8646b383b030` |
| Gate pass | PASS | 45 | `74f967c62f52e77fd6ce6060058c8f824f6475a6e699f0f4fb292a086872c966` |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `650360924564398f16a1ded8ba9532b3eb01ae6ca9ff504d721cd8715a258a44` |
| Coordinator STATE | `5ace27a00d089020a03e5b5c7e857f9553cf77947b7bbcb43dd3cf139ff2e98e` |
| A4 supplementary record | `2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63` |
| Published manuscript review | `c54bd32ecfd632d7cf0e255821796667fc2097190c886d9cb957daf02d8f8d9c` |
| Published disclosure source file | `0e40625b355a8c20887e6ce6a498b7173b864b8ee75f51e1dc916117bc67ac7e` |

## Pending work

| Item | Owner and next dependency |
| --- | --- |
| Test release, offline gate, A4 utility and formal C1 | Local pushed `local/20261212-01` at `d20e7f506c4c7e0d5f2ccc47c7d70f01c6d20e60`. Independent review `98a9cce3` accepted the reviewed candidate `7d4c33b6` with minors. The coordinator handles the release-lineage and suite checks, the author signs the G.5 code-pin supersession, and the respective signed test release rows precede the reads. Formal C1 needs the T0 test release. [Local branch][local] · [Local review][local-review] |
| D.3c smoke | Writer's S1–S8 revision `d9adc780192d0b75357ab302331e9f592ec4a2d1` awaits joint re-review with Local's S2 live driver and final two-call fixture on `100dd560`. Local also owns P1–P5 pre-declaration fixes. The author signature and coordinator launch card follow the review. Gemma attempt 3 waits for this smoke. [Writer delivery][d3c] · [Compute 241][compute] |
| Manuscript integration and HPO-REF | D.3b/E-SYN `1beeae65` and theory diagnostics `729bcc7f` are accepted and await coordinator integration. Appendix minors `1adf1b30` await a recorded independent verdict. Released HPO-REF awaits a Writer card. [Queue][queue] · [Previous round][delivery] |

**Decided alone.** Fetched origin through isolated writable Git metadata inside the assigned research worktree after direct fetch hit its read-only shared Git metadata. Left the parked claim-sheet edits in place. Rebuilt the merged manuscript from its exact commit inside the assigned manuscript directory. This is a status report. The delivery retains its recorded independent review.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/4704914087716e8a77d810fae99ad0acd3e37911/STATE.md
[delivery]: https://github.com/dowlingwong/Agent_paper_B/blob/8de4c93fe4e68d2db89388bfc8c5efed2d5fd62b/reports/20261212-01-a4-calibration-disclosure-review-fixes.md
[task]: https://github.com/dowlingwong/paper_B_manuscript/commit/bb64650a55f843d0e474ac05c995df5594013675
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/5cc66c5d75a6381114224577c01fffe8a0a6966e
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/33e4625f6af8b04a4745f08508b0440cef783d47/papers/manuscript
[evidence]: https://github.com/dowlingwong/Agent_paper_B/blob/33e4625f6af8b04a4745f08508b0440cef783d47/docs/r1/reviews/A4_SUPPLEMENTARY_RECORD_CLAUDE_REVIEW_20261212.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/33e4625f6af8b04a4745f08508b0440cef783d47/docs/r1/PLAN.md#12-december-2026-a--a4-supplementary-record-confirmation-author
[review]: https://github.com/dowlingwong/paper_B_manuscript/blob/b0f039ec0a87bdff251225af212f47529acf84b3/docs/reviews/A4_CALIBRATION_DISCLOSURE_REVIEW_20261212.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/1dbe8908e358c062b8d687b06f083775d55ced3c/reports/20261212-241-idle-d3c-blocked-pool-watch.md
[local]: https://github.com/dowlingwong/Agent_paper_B/commit/d20e7f506c4c7e0d5f2ccc47c7d70f01c6d20e60
[local-review]: https://github.com/dowlingwong/Agent_paper_B/blob/98a9cce3a1ef6590cff2f1ea8937273be564abd3/docs/r1/reviews/P0_RELEASE_PATH_INDEPENDENT_REVIEW_20261212.md
[d3c]: https://github.com/dowlingwong/Agent_paper_B/blob/c486f0bbaa82f983dccbf51f09b979062ba46cb4/reports/20261212-writer-d3c-smoke-review-fixes.md
