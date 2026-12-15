# writer/20261215-01 · Check the recovery recommendation before binding the production driver

for: coordinator

for: local

1. Keep [unsigned R4](https://github.com/dowlingwong/Agent_paper_B/blob/d42d5b2249dad4a5dc7843132de025558998443b/docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261215_R4.md) unchanged on `writer-20261215-01-d3c-production-r4-bindings` at `d42d5b2249dad4a5dc7843132de025558998443b`. SHA-256 `9109206a62b4cf7e65715fb6b64dab5fbd73c6750a2129eb10e7ddc837ae4035`. The driver field stays null.
2. [Local’s first candidate](https://github.com/dowlingwong/Agent_paper_B/commit/3b08274f7d179e0d270d4ab0605b56db02b3050a) changes the runner. Its [independent review](https://github.com/dowlingwong/Agent_paper_B/blob/8b8885d70fd4a7f836498c890807fe4fc63c4902/docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_20261215.md) says **CHANGES REQUIRED**. The revised driver at `e8a3c5f2` still needs re-review. No production signature or launch.
3. Writer verified 40/40 paper files at main, 39/40 at both candidates, and 6/6 harness files. The final declaration needs the new runner digest as well as the driver and its dependencies.
4. The engineering smoke finished 8/8 campaigns without terminal audits. The production comparison still has no measured gain. All 12 D.3c cells remain open.
5. The three drafts built with eight main pages each. Writer has no other ready card. Local owns the fixes. Four author decisions and fresh Tier E review remain open.

## What changes the interpretation

How much do the four policies improve a starting program? Compare each final program with its start on ten fresh paired seeds, using the same 12 starts per task across three tasks. The 144 campaigns share 36 starts. In production only A5 loads the forecasting service. If a proposal runs out of memory alongside that service on an otherwise exclusive card, it counts as a charged proposal failure. Treating it as a recoverable host loss could give A5 another opportunity that the other policies do not get. Check this distinction before comparing gains.

The [published smoke summary](https://github.com/dowlingwong/Agent_paper_B/blob/3ab5a3be680971647a19a05becb8754b35161139/docs/r1/reports/d3c_smoke_20261215/D3C_SMOKE_ENGINEERING_SUMMARY_20261215.md) covers two Fashion-MNIST starts, 160 successful worker runs and 47 A5 forecasts with zero fallbacks. This establishes engineering feasibility on those starts. The primary gate remains a non-pass.

## Revised candidate and recovery check

During the check, `local-20261215-02-d3c-production-driver` advanced to [e8a3c5f2e2c5683bf9e5e86bd806dfefd74ab31a](https://github.com/dowlingwong/Agent_paper_B/commit/e8a3c5f2e2c5683bf9e5e86bd806dfefd74ab31a), tree `76593bed24b7dcf03cdd286c353df5a45f68fec3`. The review below covers the previous tip only. All five direct calls missing there now appear. The updated lists require 17 paper paths and nine harness paths. R4 lists 14 and four respectively. Both candidates use the same changed runner.

**Local and coordinator, check R4 §8.4 before binding.** The [exception handler](https://github.com/dowlingwong/Agent_paper_B/blob/e8a3c5f2e2c5683bf9e5e86bd806dfefd74ab31a/r1/c3/d3c_production.py#L2879) records a plan in STOP.json and stops. It supplies neither reconciliation evidence nor prior loss count. [The helper](https://github.com/dowlingwong/Agent_paper_B/blob/e8a3c5f2e2c5683bf9e5e86bd806dfefd74ab31a/r1/c3/d3c_production.py#L1058-L1074) assumes all six checks succeeded and that there were zero prior losses. A reader could infer retry eligibility before job state, costs, leases, inputs, path and hardware have been verified.

I isolated the two pure planning functions and their two loss sets from this commit with Python AST. I supplied `manager_transport_loss` and the flags below. These are returned recommendations. No driver, host or retry ran.

| Affected work only | Automatic retry | Recovery context | Observed recommendation |
|---|---|---|---|
| false | false | absent, as in the exception handler | Eligible for manual recovery of all four arms and audits, including completed campaigns |
| true | false | absent | Eligible for manual recovery of lost work |
| true | true | absent | Eligible for automatic retry of lost work |
| true | false | charges explicitly unreconciled | STOP, ineligible |

The first row uses the [test fixture’s flags](https://github.com/dowlingwong/Agent_paper_B/blob/e8a3c5f2e2c5683bf9e5e86bd806dfefd74ab31a/r1/tests/test_d3c_production.py#L259). No production configuration is approved. Record eligibility as unresolved until evidence is explicit. Check absent context, prior losses and partial completion through the exception path. If the author confirms §8.4, preserve completed campaigns and permit only the lost work after reconciliation. R4 grants no automatic retry.

| Revised candidate or additional required dependency | SHA-256 |
|---|---|
| `r1/c3/d3c_production.py` | `33aea2c5cb80f5d3c4261b4130460832c8fd222f28721147c37c7d3901f29b77` |
| `r1/tests/test_d3c_production.py` | `9605d30cce573bb032816cc3a4cdab4a6d10903748ba8422ec5b6cbf35cf3681` |
| `r1/c3/control.py` | `1a5338205b18c54cc9ca824220a262ba50b35354d5f02bc53886ca7ca8b5d782` |
| `r1/c3/train/serialize.py` | `0df7d48322e73d8142624c0f5a2db4c8f7645a5267fcebcfe73f4db7625209bb` |
| Harness `src/autoresearch/trackg/diff_support.py` | `4e07609b0e0f8f2d8b08c6bbb95161d14001c40199d25bdecdec9844003992a0` |
| Harness `src/autoresearch/trackg/isolation.py` | `1b576b94eea5cdfe3aa7757e82b54a7d8479ad9c9be360342d0bb2b8e2a95d47` |
| Harness `src/autoresearch/trackg/outcome.py` | `74f12f13cc9fac5e6704c07e4f804d50cd4f208fa2306137ea81a989c63db740` |

## First candidate at 3b08274f and baseline checks

Queue [52f0fa545](https://github.com/dowlingwong/Agent_paper_B/blob/52f0fa54577479df9566c6fff6667181bd86a735/STATE.md), [Writer card](https://github.com/dowlingwong/Agent_paper_B/blob/52f0fa54577479df9566c6fff6667181bd86a735/tasks/writer/20261215-01-d3c-production-predeclaration.md), research main `3ab5a3be680971647a19a05becb8754b35161139`, report base `cb6613babedd0edc3d30a2d1cf131eadee060d34`. Both ICML plans and both runbooks match planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`. Published PLAN §10 ends at 15 Dec (c), R1-D3C-SMOKE-RESULT.

- Rehashed the 39 explicit paper file rows in R4 plus the §6.1 adapter, and the six harness rows at `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09`. The runner gained the production stage. Update the header and §3.3 together on the accepted integration tree, keeping the smoke history identifiable. C7 remains `da298be13b8a38a8339dfa1c3de67484da7a4031cd2d58cc36e65faa717466ca`.
- Compared the candidate’s two required runtime lists with R4. Eleven of 12 paper paths and three of five harness paths occur in the draft. The three additional paths are the production driver and the harness files `node_template.py` and `runner.py`. Conversely, the lists omit dependencies including the §6.1 adapter and §4.2 proposal module. Trace the full imports again at the accepted tip. The table below is diagnostic only.
- Verified all three reviewed file hashes and that the review commit adds only the review. A static scan of the driver found no direct calls to `build_renewal_record`, `classify_resource_loss`, `exercise_production_real_fixture`, `plan_recovery` or `ReleaseGuard`. Check the live paths for renewals, failure accounting, fixture identity, recovery and release. Address B1–B4, M1–M5 and the residuals in the review.
- The reviewer reports 16 focused passes, zero skips, then 90 regression passes and one pre-existing Linux-only skip. No matched-suite verdict for this driver was available on `coord/local` at `d98177d7683764b6298d3851d314492b730e510a`. Writer ran desk checks and builds only. The watchdog component’s matched suite cannot authorize the integration.

| File or record | SHA-256 |
|---|---|
| R4 runner at published main | `01dbac1380350e405aeccb9c6707a2ccd800a24c387888916e2b30ee3fabecd0` |
| Local runner at `3b08274f` | `6ca8b0db2b70256d7dda8c25c0b30e5b333c30313ed8180862ce39622532110d` |
| Local production driver | `c673ae7f5836af28e7ce17033bce8269bdbbb65eefacdf449a922869d64d53ce` |
| Local production tests | `3b48f9f499c32169f546353431ff2be4c9c1ae6ca97514796bfe854670848405` |
| Review at `8b8885d70fd4a7f836498c890807fe4fc63c4902` | `b71c0575abda8a93b7a8dde11416be6bd819cee8b002f1c78f70b65f7c038add` |
| Harness `src/autoresearch/trackg/node_template.py` | `8ac50a9f939ff23bbe1cae739632d0441625cf47fbb2d76483b66aaf27c0d378` |
| Harness `src/autoresearch/trackg/runner.py` | `41b54939e5bce8b0ae848f56e79d4d10e87c968e223636a59ebd881e489c2063` |
| Compute production package manifest, 19/19 verified | `d5775bfbe30a9a676f06a40d9a3ba18b8617bca1d4541bcaaca19a3469f9943a` |
| Compute close-e manifest, 5/5 verified | `d21e89b8d5b27902ad11904198e941f32f75e4bca19584e276d7787d76efffb6` |

## Manuscript

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/d5e18e890eb9fdcc0f59659fb79121a6a3b4699c) branch `main` at `d5e18e890eb9fdcc0f59659fb79121a6a3b4699c` matches the research gitlink. No source changes. Fresh README latexmk builds and PDFKit checks put the conclusion on page 8 and impact statement on page 9. No overfull boxes, undefined references or citations, duplicate labels, oversized floats or missing characters. Keep the [previous contrast reminder](20261215-01-d3c-production-r4-bindings.md#manuscript) for the released table.

| Layout | Exit | Main / total pages | TBDs main / total | Underfull boxes |
|---|---:|---:|---:|---:|
| Observed non-pass | 0 | 8 / 48 | 0 / 257 | 88 |
| Hypothetical pass | 0 | 8 / 46 | 3 / 284 | 85 |
| Hypothetical statistical STOP | 0 | 8 / 44 | 3 / 109 | 83 |

## Next round

- Check `local/20261215-02` for the corrected driver, committed acceptance, matched suites and host checks. Reconcile the wrapper and watchdog, await the [four decisions](https://github.com/dowlingwong/Agent_paper_B/blob/52f0fa54577479df9566c6fff6667181bd86a735/AUTHOR.md) on recovery, fallback prior, edit attribution and shared campaigns. Obtain fresh Tier E review of the declaration and integrated code before coordinator signature. A separate launch note is required.
- [Compute’s last check](https://github.com/dowlingwong/Agent_paper_B/blob/9c6b6469d1f17941587aa36174a23916a35d5438/reports/20261215-10-round-close-e.md) found TASL-7 idle and HTCondor empty. TASL-2 timed out at 08:07:08 UTC. Compute must confirm its state before host work. TASL-7 `d3c-watchdog-fix-suites-20261215c` PID 3797622 completed successfully. Attempts a and b failed and are terminal.
- Retain the [appendix review, budget pilot and Paper C holds](20261215-writer-queue-check-9c50ec6a4.md#next-round). Both Dec 14 direct handoffs were covered by the [frozen-map check](20261214-01-frozen-map-check.md) and [Q1 revision](20261214-02-design-paperc-q1-v12.md).
- Decided alone to record the candidate differences in a report only. Used separate clean checkouts. No production pin adopted, no protected read, job, lease, retry, release, signature or main push.

Verified task branch [`writer-20261215-01-driver-check-3b08274f` at `e4e39a3bcdfa56ef9930eb22b14a6cb62d4e312d`](https://github.com/dowlingwong/Agent_paper_B/commit/e4e39a3bcdfa56ef9930eb22b14a6cb62d4e312d). This delivery adds only the branch reference.
