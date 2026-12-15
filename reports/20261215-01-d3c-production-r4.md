# writer/20261215-01 · D.3c production pre-declaration R4

for: coordinator

1. [Unsigned R4](https://github.com/dowlingwong/Agent_paper_B/blob/ec0064ced474ed46456fb3557e448f5b8a8d6bae/docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261215_R4.md) addresses the R3 review. **Pending inputs and fresh Tier E review. Hold signature and launch.**
2. [Agent_paper_B](https://github.com/dowlingwong/Agent_paper_B) branch `writer-20261215-01-d3c-production-r4`, verified tip `ec0064ced474ed46456fb3557e448f5b8a8d6bae`. Draft SHA-256 `c60f99285455b437cc78e4cda9e2cdaab2c0e83f4bf1466577cd82c39f094346`.
3. R4 adds one file. Direct comparison with R3 gives +238/−76 lines. Writer checks PASS. The four author decisions, production driver, final watchdog and Compute’s revised projection remain open.
4. Adding 2,880 audits to the published search estimate gives 94.61–111.54 GPU-h depending on lease use. The full-call stress scenario reaches **150.67–167.60 GPU-h**. These are Writer calculations. The current 150 GPU-h line triggers notification.
5. The smoke established engineering feasibility on Fashion-MNIST. It measured no terminal gain. All 12 D.3c result cells remain placeholders.

## Scope and evidence

[Card](https://github.com/dowlingwong/Agent_paper_B/blob/b6cbaf14abbad8c94e94388849b16507f1d9d589/tasks/writer/20261215-01-d3c-production-predeclaration.md) at `b6cbaf14abbad8c94e94388849b16507f1d9d589`. Resumed from [R3](20261215-01-d3c-production-predeclaration.md) `b21f81cd967067bc2a9d211e31aeb1cb844a9dbb` (SHA-256 `201f2f071a88add4b5085e13a14e4ef04aafb6f4cfec3120de634c0bbdae14ae`). First action was to check the review against PLAN, the smoke binding, the harness and the cost inputs. Published base `97417f5e7436b289a743199613d123ae86e6408b` through PLAN §10 15 Dec (c). The two ICML plans and both runbooks match planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`.

How much does each policy improve the starting program? Compare four policies on 12 common starts for each of three tasks, then audit final and starting programs on ten fresh matched seeds. The [smoke](https://github.com/dowlingwong/Agent_paper_B/blob/97417f5e7436b289a743199613d123ae86e6408b/docs/r1/reports/d3c_smoke_20261215/D3C_SMOKE_ENGINEERING_SUMMARY_20261215.md) finished 8/8 campaigns and 160 runs in 263 calls with zero fallbacks in 47 A5 forecasts. The 36 production starts and 144 campaigns remain unmeasured. The gate remains a non-pass.

## Review response and checks

[R3 Tier E verdict REVISE](https://github.com/dowlingwong/Agent_paper_B/blob/b6cbaf14abbad8c94e94388849b16507f1d9d589/reports/20261215-d3c-production-r3-review.md) (SHA-256 `bcd50b17cdf203005bb9a00409bb4805337963801292fe44c0c67fd69eae22aa`). **R4 has no independent verdict yet.** The coordinator routes the recheck.

- **Recovery (§§6, 8.4–5).** Restore only affected work in a fresh path, pending author confirmation. Preserve completed campaigns, budgets, batch guards and STOPs. A lost call reissued from identical state adds no call against the cap. The pinned harness stops on verification loss and manager transport exceptions. Its ordinary worker loop defaults to two retries. Require recovery tests and explicit binding before signature. Do not retry a STOP.
- **Proposer and scales (§§4.2, 6.1).** Rehashed the [runtime](https://github.com/dowlingwong/Agent_paper_B/blob/b0fa4853165adc47807f0bad8e759fea5366419f/reports/20261215-10-g81/evidence/binding/runtime-08.json) `7d41d8b7e4fa49981f5cdc45b4144f87c3de470f4abe84755c9b486c3f6abecd`, identity `3ef1bbfd2319f12dcd829f08fdead5b964b428aa7545d604ca6997d35d25922d` and attestation `4c36d3f55db6f9a43b23866fa8f96b126fff10350b8dfb32d268c46193be4719`. Reconciled Gemma GGUF and llama.cpp build 1 (`620d222`) hashes, flags, request seed, decoding and schema with the T1 record and manager. No live binary check. Verified all three A1 entries and separate controller and audit scales. Local and structural sigmas equal the controller scale, delta is zero.
- **Placement.** The [smoke driver](https://github.com/dowlingwong/Agent_paper_B/blob/4e023faf137e3ca1904e14f2b6714bc34e4a4b20/r1/c3/d3c_smoke.py#L2281) holds the sidecar across the entire arm loop. R4 preserves the full admission check for every arm. The review’s asymmetric memory scenario applies if production unloads it selectively. Check the longest history at call 80.
- **Driver and watchdog.** Require the 3 × 4 rehearsal through C6, delegated scopes, interpreter and XLA checks, explicit multi-day attestation rule, no inference read deadline, bounded heartbeat tied to both processes, wrapper-only SIGKILL and stalled-client tests, verified release within 60 s and zero new matched-suite failures before binding the final hash. No smoke approval carries over.
- **Cost.** Recomputed the six scenarios in §8.1 from [projection.json](https://github.com/dowlingwong/Agent_paper_B/blob/b0fa4853165adc47807f0bad8e759fea5366419f/reports/20261215-10-projection-preflight/evidence/projection.json) `282cce4c61d21e023c1788aa5dd219b3b12a90efb805e8e2f78d9583adae69db`. At 20 runs per campaign, add 16.9321 worker hours and count the proposer too if held. Shared start/final trees halve audit work. Keep smoke costs separate.
- **Regression checks.** Verified 39 table paths at both paper commits, six published package hashes, six harness paths at `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09`, three trees, signed note and addendum, sidecar launcher, adapter, fixtures 13/13, smoke package 8/8 and local links. Unchanged §2, §5, original §6.2 through C7 and §7. Checked all 36 seed rows, 360 audit seeds and 5,760 reserved verification seeds. C7 SHA-256 `da298be13b8a38a8339dfa1c3de67484da7a4031cd2d58cc36e65faa717466ca`. Staged whitespace check passed. Documentation only. No new code-suite claim.
- **Decided alone.** Used separate clean clones and a new R4 file. Proposed TASL-2 serial audits, two lease scenarios and same-process attestation renewal for review. Kept all four proposals in [AUTHOR.md](https://github.com/dowlingwong/Agent_paper_B/blob/b6cbaf14abbad8c94e94388849b16507f1d9d589/AUTHOR.md) pending, including the fallback wording, scope sentence and shared-campaign treatment. Exclusion sensitivity needs separate specification outside unchanged C7.

## Manuscript checks

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/d5e18e890eb9fdcc0f59659fb79121a6a3b4699c) branch `main`, commit `d5e18e890eb9fdcc0f59659fb79121a6a3b4699c`, matches the research gitlink. No LaTeX change on this research card. README latexmk builds and PDFKit checks put the conclusion on page 8 and impact statement on page 9. No overfull boxes, undefined references or citations, duplicate labels, oversized floats or missing characters.

| Draft | Exit | Main / total pages | TBDs main / total | Underfull boxes |
|---|---:|---:|---:|---:|
| Observed non-pass | 0 | 8 / 48 | 0 / 257 | 88 |
| Hypothetical pass | 0 | 8 / 46 | 3 / 284 | 85 |
| Hypothetical STOP | 0 | 8 / 44 | 3 / 109 | 83 |

Before filling [the appendix table](https://github.com/dowlingwong/paper_B_manuscript/blob/d5e18e890eb9fdcc0f59659fb79121a6a3b4699c/sections/appendix.tex#L640), show A3−A2 and A5−A2 alongside A2−A0. The current A0-only caption covers the two contextual comparisons but omits those two A2 comparisons.

## Next round

- Compute `compute/20261213-10` owes the final pin set, driver delta, audit-inclusive projection and hardened watchdog. [Job b](https://github.com/dowlingwong/Agent_paper_B/blob/8b6eac6b23991d68b10d13bef2ad1534bb427937/reports/20261215-10-watchdog-fix.md) on TASL-7, `d3c-watchdog-fix-suites-20261215b`, pane `%1`, PID `3650763`, has contradictory status. Last committed STATUS shows 38% on base. Check DONE and paper-compare.json before any dispatch. Recheck TASL-2 reachability. No active proposer reported.
- Coordinator should resolve the four author items and route R4 for fresh Tier E review. Bind the final reviewed inputs before signature. Production also needs its own signed launch note. Local owns `local/20261215-01` (G.5 test flake).
- No other ready Writer card or direct handoff. Carry forward [appendix review, budget pilot and Paper C holds](20261215-writer-queue-check-9c50ec6a4.md#next-round). No protected read, lease, job, retry, release, signature or push to main.
