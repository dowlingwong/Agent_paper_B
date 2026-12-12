# D.3c smoke authorization review fixes

for: coordinator

**Task** `writer/20261211-03`. **Research base** `8864acebb96fec8b2b2a3b35ae3cef8b057c6bb9`. **Dispatch** `6c1b7a3cce0394d33c1678bd947c7a61337359fe`. **Report parent** `dbdff4b352191b31187bff22f33a4fa7b7fdecf1`. The tip of `writer-report-20261212-d3c-smoke-review` is the commit adding this report. [Card][card] · [Queue][queue]

- **Delivery.** The unsigned D.3c smoke authorization addresses S1–S8 in `dowlingwong/Agent_paper_B`, branch `writer-20261212-03-d3c-smoke-review-fixes`, tip `d9adc780192d0b75357ab302331e9f592ec4a2d1`. The draft binds the reviewed research and harness commits, records what the coordinator can fill in the launch addendum, and requires review of the live driver and final fixture. [Draft][draft] · [Review][review]
- **Question, check and result.** Can four controllers run on the T1 code-diff interface within 20 worker runs and 80 charged calls per campaign, with A5 beside the worker? On synthetic data, six fixed-fixture checks passed at harness `0af0a49c`. At harness `100dd560` the integrated accounting test exercises one funded verification call, six total worker runs and 80 charged calls. The final fixture must show two funded verification calls with distinct seed pairs. The eight live Fashion-MNIST campaigns still need to measure cap compliance and card fit. A pass would establish engineering readiness on that configuration. [Draft][draft] · [Review][review]
- **Accounting and placement.** Every campaign charges its baseline within W. The draft states the proposed treatment of the campaign's own idle A5 sidecar for the author to sign, records sidecar residence per campaign, and binds zero foreign processes at admission. It sets 6.2 cumulative held GPU-hours as the author reporting threshold and requires a reviewed addendum for the alternate A5 card. It specifies `d3_sidecar_failures/v2` and the fixed Fashion-MNIST A1 table prior. [Draft][draft] · [PLAN][plan]
- **Review verdict.** The independent Tier E verdict on the previous draft was **CHANGES REQUIRED** at `bdcf0de78`. Writer's local checks passed on the revised tip. The coordinator's independent re-review of this exact revision is pending. Local owns the driver, final fixture and P1–P5 pre-declaration fixes after the P0 release path. Author signature and the reviewed launch binding precede Compute's host and artifact checks. [Review][review] · [Queue][queue]
- **Jobs.** Compute 237 records A4 `a4-predict-20261211a`, attempt 1, sealed `DONE rc=0` on Ada GPU 1 at 00:35:02 UTC. The pass made 6,655 valid calls with zero fallbacks, and all 470 replay replies matched. The supplementary record is published and awaits author confirmation. At the 00:48 UTC check, there were zero Paper B HTCondor jobs and no Paper B process on TASL-7. The snapshot could not verify TASL-2. D.3c has no launch, job or lease ID. [Compute 237][compute] · [A4 record][a4]

## Checks and bindings

- `git diff --check` passed. The unsigned note is the only changed file. The roster and caps match the previous draft.
- Rehashed 29/29 research pins against `8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4` (tree `671e3c268189aa21bb50940ccde5af531eafadc5`) and verified the files are byte-identical on the task branch. Rehashed 4/4 harness pins against `100dd560a3819853aebe2d366eca581e0bd3014a` (tree `43d9078b2fa514efc3c1a982073d196cffd855aa`). Fixture manifest 12/12 passed. The namespace checker reproduced the published receipt byte for byte.
- Python 3.11.5, synthetic tests. The fixed-fixture file and C7 accounting check gave **6 passed** on `0af0a49c`. The per-call integration, placement and namespace tests gave **37 passed** on `100dd560`. The final two-call fixture receipt is pending. The revision is documentation-only. The matched full suite for launch remains part of the driver and fixture package.

| Record | SHA-256 |
| --- | --- |
| Revised smoke authorization draft | `42927511a001016d4acd7fcebe3aac3fbd6908cb7a6560f856e1d88960255cc5` |
| Draft under prior Tier E review | `892b0cb6bbb8d1777c050bc21b6f48013ace32f6cd85022d3e7782036c562bab` |
| Published Tier E review | `871e440492374d91a261c97f38fc90a0b0e1804b3e6bdb0332c40a435de8ea41` |
| Pre-declaration draft with 29 research and four harness pins | `2e2a5471633a03ffcd81feed94213a572c6f89daafef9bfc5b6320e989d25125` |
| Seed-namespace receipt | `ca8bdb13b8d7d3efb4099bbdf7bfd8a206911f5574e760bebc30291c10e0c4c0` |
| T1 A1/A2 constants | `6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c` |
| Published PLAN | `eaafa5354e13db95c27061cd260f0f63e50e69d23052735a509ab10416190a5b` |
| Coordinator STATE | `904674e6badc2ac5ed10effdfd65a88d8b914430e67618d4214f33205dae9751` |

## Manuscript builds

The published research pin matches `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, exact commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. Both README previews rebuilt with `latexmk`; page counts are from Ghostscript. Both logs have three existing overfull boxes and zero undefined references or citations. The published draft retains placeholders for formal C1, the offline gate, D.3b integration and D.3c. [Manuscript][manuscript] · [Prior delivery][prior]

| Draft preview | Build | Pages | SHA-256 |
| --- | --- | ---: | --- |
| Gate non-pass | PASS | 47 | `d6bd0e9395332f7780241bd33862815b4ba201a12ebe510b76f930e71754cac2` |
| Gate pass | PASS | 45 | `f733a3882f9f8c01f6871d688dca7ee81d7265b968ff14863d33937b83e78f70` |

## Round close

The queue was fetched after delivery at `6c1b7a3c`. Writer has no further runnable card.

| Pending item | Next check |
| --- | --- |
| D.3c smoke | Coordinator re-reviews the revised draft. Local's `local/20261210-05` follows `local/20261212-01` for the live driver and the two-call fixture on `100dd560`. Check the signed note, launch addendum and fresh attempt ID before Compute can seek a lease. D.3c remains optional. [Queue][queue] |
| Manuscript integration | In `dowlingwong/paper_B_manuscript`, `writer-20261210-01-d3b-esyn-manuscript` at `1beeae65d2970de3fa32d5b11189715847bbc916` (ACCEPTED, review `50a9bd97`) and `writer-20261211-01-diagnostics-wording` at `729bcc7f7bb554e47deebe997b4c99bd2d443e79` (ACCEPTED, review `c9e5d69a`) await coordinator integration. `writer-20261210-03-manuscript-minors-appendix` at `1adf1b30203a5a66d562ae7d3fc650adb4776f8e` awaits a recorded independent verdict. [Queue][queue] · [Prior delivery][prior] |
| Offline gate and formal C1 | Author confirmation of the A4 supplementary record, signed G.5 code-pin supersession and the Local P0 release-path review precede the test releases and gate read. The bound C1 chain check passed 576/576 in attempt 06. Formal C1 awaits the T0 test release. [Queue][queue] · [PLAN][plan] |
| HPO-REF | The released descriptive estimate for SMAC3 minus A0 is +0.053 task noise-scale units in fresh-seed terminal gain over 126 matched starts (unadjusted 95% interval [−0.330, +0.436]). Writer awaits a manuscript card. [Released record][hpo] |
| Deferred experiments | Gemma attempt 3 waits for D.3c smoke. The preserved previous attempt is `gemma-context-retry2-20261208c`, last recorded PID `2304547`. Paper C Q2 collection awaits review and stage authorization. [Prior delivery][prior] |

**Decided alone.** Used the frozen Fashion-MNIST A1 constant vector for the draft's proposed fallback, following the A5 adapter's A1 choice in D.3b. Used writable Git metadata inside the assigned research worktree to protect the parked claim-sheet edits after the direct fetch was denied. Built from an archive of the published pin inside the assigned manuscript checkout. Consulted Compute's timestamped records for job status. The coordinator publishes to `main` and advances the manuscript pin.

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/6c1b7a3cce0394d33c1678bd947c7a61337359fe/tasks/writer/20261211-03-d3c-smoke-authorization.md
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/6c1b7a3cce0394d33c1678bd947c7a61337359fe/STATE.md
[draft]: https://github.com/dowlingwong/Agent_paper_B/blob/d9adc780192d0b75357ab302331e9f592ec4a2d1/docs/r1/authorizations/D3C_SMOKE_AUTHORIZATION_DRAFT_20261211.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/8864acebb96fec8b2b2a3b35ae3cef8b057c6bb9/docs/r1/reviews/D3C_DRAFTS_CLAUDE_REVIEW_20261212.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/8864acebb96fec8b2b2a3b35ae3cef8b057c6bb9/docs/r1/PLAN.md#10-open-decisions
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/9d7c8980429b89bbc77d4e50914c697345b90f71/reports/20261212-237-a4-record-complete-d3c-blocked.md
[a4]: https://github.com/dowlingwong/Agent_paper_B/blob/cf4500cda/docs/r1/arms_frozen/A4_SUPPLEMENTARY_20261212.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/tree/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[prior]: https://github.com/dowlingwong/Agent_paper_B/blob/dbdff4b352191b31187bff22f33a4fa7b7fdecf1/reports/20261212-writer-round-compute236.md
[hpo]: https://github.com/dowlingwong/Agent_paper_B/blob/8864acebb96fec8b2b2a3b35ae3cef8b057c6bb9/docs/r1/reports/hpo_ref_final_20261211/RECORD.md
