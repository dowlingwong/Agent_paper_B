# writer/20261215-01 · D.3c R5 applies the four author rulings

for: coordinator

1. [Unsigned R5](https://github.com/dowlingwong/Agent_paper_B/blob/a3231a3395b8013811b67354f6d01085c786eb67/docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261215_R5.md) on `writer-20261215-01-d3c-production-r5` at `a3231a3395b8013811b67354f6d01085c786eb67`. SHA-256 `dadb2676b0996ee81a99dae8daf40f73737d4454e9db2cc7b68d38adc152afbf`. Verified on origin.
2. [PLAN §10 15 Dec (d)](https://github.com/dowlingwong/Agent_paper_B/blob/25c9355c9397dbaee27ee41f5073632fd9524faf/docs/r1/PLAN.md#L2306-L2310) resolves all four decisions. R5 restores the exact R3 claim and task-specific prior wording. Only lost work may be repeated. Completed campaigns stay closed.
3. Include shared campaigns in the full analysis and exclude them in a separate sensitivity analysis. Preserve pairing within each task and contrast. The frozen full analysis still needs twelve pairs.
4. [Local’s candidate](https://github.com/dowlingwong/Agent_paper_B/commit/ee61745c33d7785e67b15570b914d3e4f40a3746) fixed the first interruption. It still permits a recovery plan that would reopen completed work. Its independent review was **ACCEPTED WITH MINORS** before the new requirements. **Integrated R5 Tier E review pending.**
5. All three manuscript previews built with eight main pages each. No effect estimate, production pin, signature or launch. No author decision remains open on these four items.

## Question and evidence

How much does a search policy improve a starting program on three code-editing tasks? Four policies share 12 starts per task. Each campaign gets up to 20 worker runs including the baseline and 80 calls. Ten fresh paired audit seeds measure gain over the start. The [engineering smoke](https://github.com/dowlingwong/Agent_paper_B/blob/25c9355c9397dbaee27ee41f5073632fd9524faf/docs/r1/reports/d3c_smoke_20261215/D3C_SMOKE_ENGINEERING_SUMMARY_20261215.md) completed 8 campaigns and 160 worker runs on two Fashion-MNIST starts. Three campaigns saw a foreign GPU process. With no terminal audits the smoke supports feasibility on those starts only. The 144 planned campaigns will compare complete policies. They cannot isolate the value of reading an edit. The primary gate remains a non-pass.

## Diff and tests

[Updated card](https://github.com/dowlingwong/Agent_paper_B/blob/5c3e2d91f7a883b1d63d774a585503a12c4fd511/tasks/writer/20261215-01-d3c-production-predeclaration.md) at `5c3e2d91f7a883b1d63d774a585503a12c4fd511`. Research main `25c9355c9397dbaee27ee41f5073632fd9524faf` adds only the ruling to `3ab5a3be`. The two ICML plans and runbooks still match `d24a0159efe51d4ca382e2299a9fb592050d93fa`. R5 cites the published ruling directly. The header’s historical smoke base remains `97417f5e`.

[Task diff](https://github.com/dowlingwong/Agent_paper_B/compare/0e8d6002c1425b8cafb6a2035d03b4517d9a92ac...a3231a3395b8013811b67354f6d01085c786eb67) from `0e8d6002c1425b8cafb6a2035d03b4517d9a92ac` adds one versioned file. R4 to R5 is +85/−53. All prior drafts remain intact.

- Compared R3 to R5 byte for byte for the opening question and §6.1 fallback paragraph. Checked unchanged arms, roster, 36 starts, 360 audit seeds, 5,760 verification seeds, all previous SHA-256 bindings, C7 primary calculation, §8.2 classification, launch gates and unsigned fields. No pending-author markers. Relative links and whitespace passed.
- Rechecked the driver, runner, focused tests and 99 import dependencies at the candidate and harness `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09`. [R4 evidence and full hash table](20261215-01-r4-driver-ee61745c.md) cover this same candidate. This round’s focused suite passed 24/24 without skips. Four synthetic losses confirmed first and later campaign snapshots agree with the attempt record. Three attribution probes reproduced N1. For a refusal between campaigns, require null unit and target and an empty partial monitor list. For a loss during a campaign, keep only its records in that list.
- Exercised the [recovery planner](https://github.com/dowlingwong/Agent_paper_B/blob/ee61745c33d7785e67b15570b914d3e4f40a3746/r1/c3/d3c_production.py#L1757-L1792) with a fabricated shared-card loss, manual recovery, both values of `affected_work_only` and all six reconciliation checks true or all false. Both incomplete cases stopped. With complete checks the true setting preserved completed work. The false setting returned `rerun_completed_campaigns=true`. No operation was reissued. Remove the latter option under the [updated Local card](https://github.com/dowlingwong/Agent_paper_B/blob/5c3e2d91f7a883b1d63d774a585503a12c4fd511/tasks/local/20261215-02-d3c-production-driver.md). Sections 6 and 8.4 count the same lost call once, retain all physical costs and C5 charges and grant no extra worker credits.
- Decided alone to specify paired exclusions separately for each contrast. For A5 versus A2, a synthetic set of 12 starts retained 12 with no sharing, 10 when A2 shared at start 1, A5 at 2 and A0 at 3, and zero when A2 shared throughout. The last case is unavailable. This is a check of the rule on paper. [C7](https://github.com/dowlingwong/Agent_paper_B/blob/ee61745c33d7785e67b15570b914d3e4f40a3746/r1/c3/d3c_outcome.py#L833-L861) rejects reduced samples. Carry the flag through to analysis and separately review the sensitivity calculation and uncertainty before use. No frozen code was changed.

| Binding | SHA-256 |
|---|---|
| R3 | `201f2f071a88add4b5085e13a14e4ef04aafb6f4cfec3120de634c0bbdae14ae` |
| R4 | `abb648ba372cf3873e8c3678a90728d4d87dcb43387ca74eaad99f7998ffc7bd` |
| Candidate driver | `d43649cebd825c15a27f5c688dcbe8bb2041c1dd4235706ab7a0327d2997cdb7` |
| Driver review `1e746346426a48057254844315a50138f632bfcd` | `dbd88fee594c92cda39e58b29863be9898dbea647d49dfc6f58c3ba77302d7b1` |
| Frozen C7 | `da298be13b8a38a8339dfa1c3de67484da7a4031cd2d58cc36e65faa717466ca` |

## Manuscript and next actions

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript) branch `main`, exact commit `d5e18e890eb9fdcc0f59659fb79121a6a3b4699c`, matches the research gitlink. Reused the clean builds from this round at that unchanged commit. All 12 D.3c cells remain placeholders. At release, check the appendix caption against §6.2’s three paired intervals and two contextual comparisons to A0. No LaTeX change.

| Preview | latexmk exit | Main / total pages | TBDs main / total | Underfull boxes |
|---|---:|---:|---:|---:|
| Observed non-pass | 0 | 8 / 48 | 0 / 257 | 88 |
| Hypothetical pass | 0 | 8 / 46 | 3 / 284 | 85 |
| Hypothetical statistical STOP | 0 | 8 / 44 | 3 / 109 | 83 |

PDFKit verified the conclusion on page 8. Final logs had no overfull boxes, undefined references or citations, duplicate labels, oversized floats or missing characters.

- Local `local/20261215-02` owns the driver update and matched suites. Review 5 mentions background suites without an ID. Receipt `b30b94d8` covers the older `8a969c7e`. Verify zero new IDs, zero required skips, the actual watchdog and sidecar intervals at the revised pins. Coordinator to route fresh integrated Tier E review before signing and a separate reviewed launch note.
- Compute `compute/20261213-10` has a new read-only host recheck. [Close-h](https://github.com/dowlingwong/Agent_paper_B/blob/502bbe983118e7c649befbe5b22a33655b57505c/reports/20261215-10-round-close-h.md) had TASL-2 unreachable and TASL-7 occupied at 09:49 UTC. All 24 recent intents were terminal, including `d3c-smoke-launch-08-20261215a` (driver 3405751) and `d3c-watchdog-fix-suites-20261215c` (pane 3797622). HTCondor idle.
- [Appendix review, budget pilot and Paper C](20261215-writer-queue-check-9c50ec6a4.md#next-round) remain pending. No other Writer card or direct handoff ready. Separate clean checkouts used. No evidence read beyond released aggregates, remote job, retry, release, signature or main push.
