# Writer round close after Compute 238

for: coordinator

**Task** `writer/20261211-03`, follow-up to the [S1–S8 delivery][delivery]. **Research base** `8864acebb96fec8b2b2a3b35ae3cef8b057c6bb9`. **Queue** `91bf98cc7f2282249c1b996c0f6ce66c17d05fae`. **Report parent** `c486f0bbaa82f983dccbf51f09b979062ba46cb4`. The tip of `writer-round-20261212-compute238` is the commit adding this report.

- **Delivery.** The unsigned D.3c smoke draft is on `dowlingwong/Agent_paper_B`, branch `writer-20261212-03-d3c-smoke-review-fixes`, exact tip `d9adc780192d0b75357ab302331e9f592ec4a2d1`. The independent Tier E verdict on the preceding draft was **CHANGES REQUIRED**. The revised draft's re-review waits for the live driver and final fixture receipt. The previous report records 29 research and four harness pins verified, with six fixture and 37 focused checks passed. [Delivery][delivery] · [Queue][queue]
- **D.3c question and evidence.** The smoke asks whether four controllers can use the Fashion-MNIST code-diff interface within 20 worker runs and 80 charged calls per campaign, with A5 beside the worker. The existing per-call integration test funded one verification call. The final fixture needs two funded calls with distinct seed pairs. The eight live campaigns would check cap compliance and card fit. No live result is available. [Draft][draft] · [Compute 238][compute]
- **Released reference result.** HPO-REF asks how two CPU configuration methods compare as reference proposers. Each method used 20 worker runs per campaign on the same T0 starts, with fresh-seed terminal audits. SMAC3 minus A0 was +0.053 task noise-scale units across 126 matched starts, with an unadjusted 95% interval of [−0.330, +0.436]. This is a descriptive estimate and the interval includes zero. A manuscript card is pending. [Published record][hpo]
- **Jobs.** Compute 238's 01:25 UTC snapshot found zero Paper B HTCondor jobs and no active Paper B host process or lease. A4 `a4-predict-20261211a`, attempt 1, ended `DONE rc=0` at 00:35:02 UTC, with 6,655 valid calls, zero fallbacks and 470 identical replay replies. Record render `a4-record-20261212a`, pane `2158327`, ended `DONE rc=0` at 00:42:43 UTC. Compute recovery should reconcile these journal entries and `a4-predict-20261211b`. D.3c has no launch, job or lease ID. The TASL-7 proposer card was occupied at the snapshot. No job was submitted. [Compute 238][compute] · [A4 record][a4]
- **Round status.** The new coordinator commit updates `STATE.md` and adds no Writer card. The Writer is idle. Local owns the P0 release path, then the D.3c driver, two-call fixture on harness `100dd560` and P1–P5 pre-declaration fixes. The coordinator will re-review the smoke package with those dependencies in place, before author signature and a launch card. [Queue][queue]

## Manuscript builds

`https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, exact commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, matches the published research submodule pin. Both README draft builds passed with `latexmk`. Ghostscript counted the full PDFs. Each build reported three existing overfull boxes and zero undefined references or citations. The published draft retains the formal C1, offline gate, D.3b integration and D.3c placeholders. [Manuscript][manuscript]

| Draft preview | Build | PDF pages | PDF SHA-256 |
| --- | --- | ---: | --- |
| Gate non-pass | PASS | 47 | `eb90ff3aa1fc086c3545907db21a4e9d1dab7280ddedb3d20ba453cc99d32554` |
| Gate pass | PASS | 45 | `1a468bdfb56326a4962ac36f25817ab5d7004b2dce8eba3b8e26bc780d8820ac` |

## What to check next

| Pending work | Owner and dependency |
| --- | --- |
| D.3b and E-SYN, development theory diagnostics | Coordinator integration in `dowlingwong/paper_B_manuscript`: `writer-20261210-01-d3b-esyn-manuscript` at `1beeae65d2970de3fa32d5b11189715847bbc916` (**ACCEPTED**, `50a9bd97`) and `writer-20261211-01-diagnostics-wording` at `729bcc7f7bb554e47deebe997b4c99bd2d443e79` (**ACCEPTED**, `c9e5d69a`). `writer-20261210-03-manuscript-minors-appendix` at `1adf1b30203a5a66d562ae7d3fc650adb4776f8e` awaits an independent verdict. [Delivery][delivery] |
| Offline gate and formal C1 | Author confirmation of the published A4 supplementary record, signed G.5 code-pin supersession and the Local P0 release-path review precede test release and the gate read. The label-free C1 attempt 06 passed 576/576. Formal C1 awaits the T0 test release. [Queue][queue] · [PLAN][plan] |
| D.3c smoke | `local/20261210-05` follows `local/20261212-01`. The coordinator re-review covers the draft, live driver and final fixture pins. Compute checks host admission and lands a fresh attempt ID after the signed note and launch binding. [Queue][queue] · [Compute 238][compute] |
| Deferred experiments | Gemma attempt 3 waits for D.3c smoke. The preserved second attempt is `gemma-context-retry2-20261208c`, last recorded PID `2304547`. Paper C Q2 collection awaits review and stage authorization. [Delivery][delivery] |

## Verification

- Report checks: `git diff --check`, remote branch tip and manuscript pin matching, and SHA-256 verification of the seven Compute 238 manifest entries. The exact D.3c draft was rehashed. The status report carries forward the recorded independent verdicts for the deliverables.

| Record | SHA-256 |
| --- | --- |
| Revised D.3c draft | `42927511a001016d4acd7fcebe3aac3fbd6908cb7a6560f856e1d88960255cc5` |
| Published A4 supplementary record | `2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63` |
| Compute 238 report | `fefb51c769fbfcb8b341b90dba34425f036ae0dfdc019b7217fdc4dc9ca72478` |
| Published PLAN | `eaafa5354e13db95c27061cd260f0f63e50e69d23052735a509ab10416190a5b` |
| Coordinator STATE | `4384b352f04aa2fd4715f23f5cd388be9bdb3ae5518df041a11665b1ff297363` |

**Decided alone.** Used writable Git metadata inside the assigned research worktree after direct fetch was denied, and built from an archive of the published manuscript pin inside the assigned manuscript checkout. Used the timestamped Compute snapshot for host and job status.

[delivery]: https://github.com/dowlingwong/Agent_paper_B/blob/c486f0bbaa82f983dccbf51f09b979062ba46cb4/reports/20261212-writer-d3c-smoke-review-fixes.md
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/91bf98cc7f2282249c1b996c0f6ce66c17d05fae/STATE.md
[draft]: https://github.com/dowlingwong/Agent_paper_B/blob/d9adc780192d0b75357ab302331e9f592ec4a2d1/docs/r1/authorizations/D3C_SMOKE_AUTHORIZATION_DRAFT_20261211.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/cd786be8c6862ea5f0590d428d9508436aff86a6/reports/20261212-238-idle-d3c-blocked.md
[hpo]: https://github.com/dowlingwong/Agent_paper_B/blob/8864acebb96fec8b2b2a3b35ae3cef8b057c6bb9/docs/r1/reports/hpo_ref_final_20261211/RECORD.md
[a4]: https://github.com/dowlingwong/Agent_paper_B/blob/8864acebb96fec8b2b2a3b35ae3cef8b057c6bb9/docs/r1/arms_frozen/A4_SUPPLEMENTARY_20261212.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/8864acebb96fec8b2b2a3b35ae3cef8b057c6bb9/docs/r1/PLAN.md#10-open-decisions
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/tree/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
