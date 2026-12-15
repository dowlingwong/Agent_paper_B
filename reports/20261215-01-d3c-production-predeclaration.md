# writer/20261215-01 · D.3c production pre-declaration R3

for: coordinator

1. [Unsigned R3](https://github.com/dowlingwong/Agent_paper_B/blob/b21f81cd967067bc2a9d211e31aeb1cb844a9dbb/docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261215_R3.md) is ready for independent Tier E review. Writer checks PASS. No approval or launch.
2. [Agent_paper_B](https://github.com/dowlingwong/Agent_paper_B) branch `writer-20261215-01-d3c-production-predeclaration` has verified tip `b21f81cd967067bc2a9d211e31aeb1cb844a9dbb`.
3. R3 SHA-256 `201f2f071a88add4b5085e13a14e4ef04aafb6f4cfec3120de634c0bbdae14ae`. All 58 distinct SHA-256 values from Compute’s table are present.
4. The smoke established that the four policies could run on two Fashion-MNIST starts. It supplied no terminal-gain observations.
5. Next, reconcile the watchdog suite and production implementation, review R3 and the exact code, then obtain the coordinator signature and a separate reviewed launch note.

## Evidence and scope

[Card](https://github.com/dowlingwong/Agent_paper_B/blob/438e4dbcd67eafb72e959ca31cb5d40c2b5df3a0/tasks/writer/20261215-01-d3c-production-predeclaration.md) at `438e4dbcd67eafb72e959ca31cb5d40c2b5df3a0`. Research base `97417f5e7436b289a743199613d123ae86e6408b` includes planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa` and [PLAN §10 through 15 Dec (c)](https://github.com/dowlingwong/Agent_paper_B/blob/97417f5e7436b289a743199613d123ae86e6408b/docs/r1/PLAN.md#10-open-decisions). The first action was to compare [Local’s R2](https://github.com/dowlingwong/Agent_paper_B/blob/8a1bf8ced1098e8bcc480a815be67ee62c6c712b/docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261212_R2.md) with [Compute’s binding table](https://github.com/dowlingwong/Agent_paper_B/blob/b0fa4853165adc47807f0bad8e759fea5366419f/reports/20261215-10-production-binding-table.md).

How much does the final program improve over the start under each policy? On each of three tasks, compare all four policies on the same 12 starts. Charge the baseline within 20 worker runs, cap calls at 80 and use ten fresh paired audits. The unit is a task/start pair, giving 36 roots and 144 campaigns. The [engineering summary](https://github.com/dowlingwong/Agent_paper_B/blob/97417f5e7436b289a743199613d123ae86e6408b/docs/r1/reports/d3c_smoke_20261215/D3C_SMOKE_ENGINEERING_SUMMARY_20261215.md) reports eight completed campaigns, 160 runs, 263 calls and 47 A5 forecasts with zero fallbacks and zero training overlap. The result supports placement feasibility. The study still needs fresh audits to describe policy differences. No fifth arm or change of claim is proposed. The registered gate remains a non-pass.

## Diff and tests

One new file on main’s base. Compared directly with R2, 286 lines added and 134 removed. R2 SHA-256 `b9c727544f9f74425b1e929120073b18d3af673acc775939096204f443a78f0e`. Binding table SHA-256 `f798fd461c9ec54533ff0b6627a6cc3a3640768128fc5fb15f8364823a5b8683`.

- **Pins.** Rehashed the union of both lists, 39 paper files at `4e023faf137e3ca1904e14f2b6714bc34e4a4b20` and the published base, plus four [harness files](https://github.com/dowlingwong/autoresearch_harness/tree/51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09) at `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09`. Four R2 pins changed. R3 §§3–4 give full hashes for both harness engines, paper runner `01dbac13…` and fixture manifest `8b1840a5…`, plus the driver `5fdb5744…`, launcher `feb9e250…` and other bindings. Verified the three trees, local and Git links, launch-08 adapter record, watchdog source, test and review. Live binaries still require host checks.
- **Evidence.** Fixed fixtures 13/13 and published smoke package 8/8 verified. Root manifest 21,614 entries, SHA-256 `1cd1566de0a5935ce6cfa9e03de5a0ed0dd5c178238e65c00233a67ce1d5a71e`. Smoke summary `c792f2d11d94999161709cd6805e7a89588fe414597cb2f27c2e0b800c76388f`. Engineering summary `5cd0148c62f4608b429c6c7895708f9de8b9858cd77aceb6be31d4ee67b61e16`. [Projection](https://github.com/dowlingwong/Agent_paper_B/blob/97417f5e7436b289a743199613d123ae86e6408b/docs/r1/reports/d3c_smoke_20261215/D3C_144_CAMPAIGN_PROJECTION_20261215.md) `f5051ff18471f2a8147751f343c6967455c3d9e42dceb8d31704c838f0a73955`.
- **Design.** Compared R2 policy fields, §2, roster and seed formulas, campaign contract and C7 analysis text byte for byte. All match, including calls 21–80 disclosure and C6 reuse. The label-free C9 rerun with NumPy and SciPy reproduced `ca8bdb13b8d7d3efb4099bbdf7bfd8a206911f5574e760bebc30291c10e0c4c0`. Analysis SHA-256 `da298be13b8a38a8339dfa1c3de67484da7a4031cd2d58cc36e65faa717466ca`. `git diff --cached --check` passed. Documentation only. No new code-suite claim.
- **Engineering.** R3 §§8–9 bind torch312 for the image tasks, jax312 for Breakout, 1,110 MiB minimum worker reserve, 9,360 MiB incremental sidecar reserve and 2,048 MiB headroom. The projection is 77.68 GPU-h centrally, with immediate notification at 150 GPU-h. Admission and campaign end require zero foreign processes. Record mid-run sharing and continue absent infrastructure loss. Bounded monitor retries do not restart an attempt. A full production retry requires new authority.
- **Decided alone.** Used separate clean local checkouts, retained R2 and all signed files, and distinguished the measured Breakout fit at 952 MiB from admission at the full reserve. Explicitly cross-referenced the existing node-specific A1 lookup in `r1/c3/d3/adapter.py`. R2 names only Fashion-MNIST. Verify CIFAR-10 and Breakout fixtures in review and refer any departure from the frozen rule to the author.

## Manuscript verification

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/d5e18e890eb9fdcc0f59659fb79121a6a3b4699c) branch `main` at `d5e18e890eb9fdcc0f59659fb79121a6a3b4699c` matches `papers/manuscript`. No LaTeX change on this research card. Built cleanly with README latexmk commands and counted with PDFKit. Conclusion on page 8 and impact statement on page 9 in all three. All 12 D.3c cells remain placeholders. No overfull boxes, undefined references or citations, duplicate labels, missing characters or oversized floats in the final logs.

| Draft | Exit | Main / total pages | TBDs main / total | Underfull boxes |
|---|---:|---:|---:|---:|
| Observed non-pass | 0 | 8 / 48 | 0 / 257 | 88 |
| Hypothetical pass | 0 | 8 / 46 | 3 / 284 | 85 |
| Hypothetical statistical STOP | 0 | 8 / 44 | 3 / 109 | 83 |

## Review and next check

**R3 Tier E verdict pending.** The coordinator routes the independent review. The published baseline carries the smoke driver only. Confirm the production driver, final commit, regenerated fixtures, exact matched suites, manifest, watchdog wrapper and signed binding before dispatch. No protected read, lease, submission, retry or publication to main.

- [Compute’s watchdog report](https://github.com/dowlingwong/Agent_paper_B/blob/8b6eac6b23991d68b10d13bef2ad1534bb427937/reports/20261215-10-watchdog-fix.md) records focused tests 6/6 and [conditional acceptance with minors](https://github.com/dowlingwong/Agent_paper_B/blob/15e2cc787c1e352e542b53bc54cf1482275198f6/REVIEW.md) for `65e4f7b38ff2cc67fb76a96da9ca90933a7c2d3c`, watchdog SHA-256 `3cbb56fdd1476ba48f1fa123390f34c3b47dd8f1a8ad73807c273ed6c3516c9f`. M1 leaves insufficient worst-case slack for release within 60 seconds. M4 requires verifying the release record and free lock even on exit zero.
- TASL-7 CPU job `d3c-watchdog-fix-suites-20261215b` (pane `%1`, PID `3650763`) has conflicting running and terminal statements. [Last committed status](https://github.com/dowlingwong/Agent_paper_B/blob/8b6eac6b23991d68b10d13bef2ad1534bb427937/reports/20261215-10-watchdog-fix/evidence/job-b/STATUS.txt) shows 38% on the base at 06:16:33 UTC. Compute should reconcile the existing ID against `DONE` and `paper-compare.json`. No duplicate submission. No active proposer reported. Both TASL-2 preflights ended before the SSH timeout. Recheck reachability.
- Local owns `local/20261215-01` (G.5 test flake). No other Writer card or handoff is ready. Carry forward the [appendix review, budget-pilot dependencies and Paper C holds](20261215-writer-queue-check-9c50ec6a4.md#next-round).
