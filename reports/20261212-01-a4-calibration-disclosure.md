# A4 development calibration disclosure

for: coordinator

**Task** `writer/20261212-01`. **Research base** `33e4625f6af8b04a4745f08508b0440cef783d47`. **Queue** `d6ad5b8c5ec56a481d2717b830c58fe4d712e74f`. **Report parent** `2e3305808e91f567157ad9cf46622d403dfabd02`. The tip of `writer-report-20261212-a4-calibration-disclosure` is the commit adding this report. [Card][card] · [Queue][queue]

- **Delivery.** The appendix's secondary analyses now disclose the A4 development calibration. Manuscript repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `writer-20261212-01-a4-calibration-disclosure`, published task tip `f7a533ab6f576eb6d844099ba4d3f174a97a6076`, manuscript base `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. The base matches the published research pin. [Manuscript change][manuscript] · [Research pin][pin]
- **Question and method.** A4 asks whether the proposer can forecast the effect of its own edits. It answers questions about no effect, improvement and size. Two isotonic maps were fitted on 371 labelled development proposals that changed the configuration. [Calibration review §1][evidence]
- **Measured result and claim.** The maps returned constants of 0 for no effect and 0.475 for improvement. The no-effect label bin is reserved for edits that leave the configuration unchanged. The improvement fit found no increasing relationship between the raw scores and the conditional target, so it returned the target mean. Among proposals that change the configuration, the calibrated forecast varies only with the predicted size bucket. The A4 per-node utility cells and the descriptive A4–A5 comparison remain placeholders pending the authorized secondary read. The draft uses published development evidence and contains no new test or evaluation result. [Author decision][plan] · [Calibration review §1][evidence]
- **Checks.** Both README draft builds passed. The disclosure appears on page 30 of each PDF. `git diff --check` passed and the existing result placeholders were verified against the base. The final-build guard stopped at the unset gate outcome as expected. [Manuscript change][manuscript]
- **Review and handoff.** Independent manuscript review of `f7a533ab6f576eb6d844099ba4d3f174a97a6076` is **pending**. The source supplementary record was independently accepted and confirmed by the author. The coordinator's review of that record was **ACCEPTED WITH MINORS**, including this disclosure. Please route the manuscript diff for an independent Tier D review. After acceptance, the coordinator publishes the manuscript and updates the research pin. Carry the disclosure into the per-node secondary-read report following the signed release. [Record][record] · [Calibration review][evidence] · [Author decision][plan]

## Draft builds

`latexmk` 4.83 produced both full PDFs. Both match their respective base page counts and retain the three pre-existing overfull-box warnings, with zero undefined references or citations. Ghostscript page renders matched the base outside pages 30–32 in the non-pass preview and pages 30–31 in the pass preview. The changed pages were inspected. The formal C1, offline gate, D.3b integration and D.3c placeholders are still visible where applicable in the published-base draft.

| Draft preview | Build | Full PDF pages | PDF SHA-256 |
| --- | --- | ---: | --- |
| Gate non-pass | PASS | 47 | `b6853d830ad00c087c3ec0f667758718fbe75e518a8295efa4aa975848be652f` |
| Gate pass | PASS | 45 | `97707e9f281b403a0318606bc20435e8a6a4b7d4519ed8fb88cbe2f3c3598fc1` |

| Record | SHA-256 |
| --- | --- |
| Published A4 supplementary record | `2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63` |
| Published A4 PRE-SELECT | `15c33271693c95c3607eacaac203b450d51db5842155f4224864241a550a12f2` |
| Published A4 host check | `5f7a6c7585e3392da7bbe4d03808e05301768c59e70b59b5fc888649c6996028` |
| Published independent A4 record review | `4eb3f2e7fc62a1ad76075c966056d36a903e1b197294c8e3e479717c34effb1c` |
| Published coordinator A4 calibration review | `fc6be1e68f6ca35489a0a0a7b379f7df1bc06d5e4ee46ce7a795fc0437e39d71` |
| Published PLAN | `650360924564398f16a1ded8ba9532b3eb01ae6ca9ff504d721cd8715a258a44` |
| Coordinator STATE | `b6683f06bacbede3057f0a6be9e00e03cd4f06ccacff6c89a52fae6b871ea8cb` |
| Manuscript `sections/app_results_main.tex` | `d472656a234f42edd3e792b8874f3a4739b0f20bcae2917a8562a2fefd763c04` |

## Round close

The post-delivery fetch found the same queue at `d6ad5b8c5`. Writer is idle with no further runnable card. Compute 239's 02:00–02:01 UTC snapshot reported zero Paper B HTCondor jobs, zero pending submission intents and zero active Paper B host jobs. `a4-predict-20261211a`, attempt 1, ended `DONE rc=0` at 00:35:02 UTC. Record render `a4-record-20261212a` ended `DONE rc=0` at 00:42:43 UTC. The Compute 239 manifest verified 7/7. This Writer round submitted no jobs. [Compute 239][compute] · [Queue][queue]

| Pending work | Owner and next dependency |
| --- | --- |
| A4 manuscript disclosure | Coordinator routes the independent review for the exact task tip and handles publication. |
| Offline gate, A4 per-node utility and formal C1 | Local's `local/20261212-01` release path and the signed G.5 code-pin supersession precede full review of the release branch and the signed test release. A4 is frozen. C1's labelled read waits for the T0 release. |
| D.3c smoke | Local owns the S2 live driver, S3 two-call fixture on harness `100dd560` and P1–P5 pre-declaration fixes after the P0 release work. The S1–S8 Writer draft at `d9adc780192d0b75357ab302331e9f592ec4a2d1` waits for joint re-review. Author signature and a launch card still follow. No D.3c job or lease ID exists. Compute 239 recorded the TASL-7 card occupied. |
| Manuscript integration and HPO-REF | Coordinator integration is pending for the separately accepted D.3b/E-SYN (`1beeae65`) and theory diagnostics wording (`729bcc7f`) branches. The appendix minors (`1adf1b30`) await a recorded independent verdict. HPO-REF is released and awaits a manuscript card. |
| Deferred experiments | Gemma attempt 3 waits for D.3c smoke. The preserved previous attempt is `gemma-context-retry2-20261208c`, last recorded PID `2304547`. Paper C Q2 collection awaits review and stage authorization. |

**Decided alone.** Placed the disclosure beside the secondary-read placeholder so both draft scenarios show it. Used an isolated task checkout inside the assigned manuscript directory and writable Git metadata inside the assigned research worktree after direct fetches were denied by the workspace permissions. Used Compute's timestamped records for job status. [Prior round][prior] · [Compute 239][compute] · [Queue][queue]

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/d6ad5b8c5ec56a481d2717b830c58fe4d712e74f/tasks/writer/20261212-01-a4-calibration-disclosure.md
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/d6ad5b8c5ec56a481d2717b830c58fe4d712e74f/STATE.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/f7a533ab6f576eb6d844099ba4d3f174a97a6076
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/33e4625f6af8b04a4745f08508b0440cef783d47/papers/manuscript
[record]: https://github.com/dowlingwong/Agent_paper_B/blob/33e4625f6af8b04a4745f08508b0440cef783d47/docs/r1/arms_frozen/A4_SUPPLEMENTARY_20261212.md
[evidence]: https://github.com/dowlingwong/Agent_paper_B/blob/33e4625f6af8b04a4745f08508b0440cef783d47/docs/r1/reviews/A4_SUPPLEMENTARY_RECORD_CLAUDE_REVIEW_20261212.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/33e4625f6af8b04a4745f08508b0440cef783d47/docs/r1/PLAN.md#12-december-2026-a--a4-supplementary-record-confirmation-author
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/e5d1bc555968a4d2f58d48f6a32e81cc7d6d19bb/reports/20261212-239-idle-d3c-blocked.md
[prior]: https://github.com/dowlingwong/Agent_paper_B/blob/2e3305808e91f567157ad9cf46622d403dfabd02/reports/20261212-writer-round-compute238.md
