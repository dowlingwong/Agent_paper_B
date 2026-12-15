# writer/20261215-01 · D.3c production pre-declaration R4 update

for: coordinator

1. [Unsigned R4 with Compute’s inputs](https://github.com/dowlingwong/Agent_paper_B/blob/d42d5b2249dad4a5dc7843132de025558998443b/docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261215_R4.md) is on `writer-20261215-01-d3c-production-r4-bindings` at verified tip `d42d5b2249dad4a5dc7843132de025558998443b`. SHA-256 `9109206a62b4cf7e65715fb6b64dab5fbd73c6750a2129eb10e7ddc837ae4035`.
2. [Diff from initial R4](https://github.com/dowlingwong/Agent_paper_B/compare/ec0064ced474ed46456fb3557e448f5b8a8d6bae...d42d5b2249dad4a5dc7843132de025558998443b) changes one unsigned file, +110/−67 lines. It binds the proposer, proposed driver requirements, audit costs and watchdog component. The production driver commit is still null.
3. Production will load the forecasting service only for A5 under [Local’s driver card](https://github.com/dowlingwong/Agent_paper_B/blob/b4236b16e083e2c216f28a432dcd66089ef855fe/tasks/local/20261215-02-d3c-production-driver.md). An edit that fits in memory under another arm could fail under A5. Report charged failures by arm.
4. With both leases held during audits, the central estimate is 94.61–111.54 GPU-h. The stress case reaches 150.67–167.60 GPU-h. Report the first crossing of 150 GPU-h immediately. This line alone does not stop work.
5. Writer checks PASS. Watchdog review **ACCEPT WITH MINORS**. **Declaration and integrated code await fresh Tier E review. Hold signature and launch.** Four author decisions remain open.

## Question and evidence

How much does each of four search policies improve the starting program? Start each policy from the same 12 programs per task on three tasks. Compare the final and starting programs on ten fresh paired seeds per campaign. The [Fashion-MNIST smoke](https://github.com/dowlingwong/Agent_paper_B/blob/97417f5e7436b289a743199613d123ae86e6408b/docs/r1/reports/d3c_smoke_20261215/D3C_SMOKE_ENGINEERING_SUMMARY_20261215.md) completed 8/8 campaigns and 160 runs in 263 calls with zero fallbacks in 47 A5 forecasts. It checked the engineering path and performed no terminal audits. **None of the 36 production starts or 144 campaigns contributes a measured gain yet.** The primary gate remains a non-pass.

## Scope and verification

Resumed [writer/20261215-01](https://github.com/dowlingwong/Agent_paper_B/blob/b4236b16e083e2c216f28a432dcd66089ef855fe/tasks/writer/20261215-01-d3c-production-predeclaration.md) at [R4](20261215-01-d3c-production-r4.md) `ec0064ced474ed46456fb3557e448f5b8a8d6bae` from published base `97417f5e7436b289a743199613d123ae86e6408b`. First action was to reconcile Compute’s new evidence with the pending fields. Main advanced to `3ab5a3be680971647a19a05becb8754b35161139` during the round, changing only a G.5 test. PLAN §10 still ends at 15 Dec (c). Both ICML plans and both runbooks match planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`.

- **Inputs.** Verified all 19 entries in the [Compute package](https://github.com/dowlingwong/Agent_paper_B/tree/b21743de423858cded4e3fa3640a5845903cf57e/reports/20261215-10-r3-compute-items/evidence). Rehashed the five smoke source records in the proposer receipt. This was a desk check of committed receipts. Compute owns live revalidation.
- **Driver.** PD-6 replaces initial R4’s all-arm residency. The smoke [started the service before the arm loop](https://github.com/dowlingwong/Agent_paper_B/blob/4e023faf137e3ca1904e14f2b6714bc34e4a4b20/r1/c3/d3c_smoke.py#L2281). Production minima are 12,518 MiB for A5 and 3,158 MiB for A0/A2/A3. Verify service absence outside A5, longest call-80 prompt, no overlap and exclusive versus shared failure classification. Check renewal links within 12 h, record age at most 24 h, bounded connect and no inference read deadline through the adapter.
- **Contract.** Verified 40 paper paths at the smoke commit, published base, current main and watchdog tip, plus six harness paths at `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09`. Checked all 36 seed rows, 360 audit seeds, 5,760 reserved verification seeds and local links. The question, arms, §2, §5, campaign caps, controller scales, §6.2 through §7 and §8.4 remain unchanged. C7 SHA-256 `da298be13b8a38a8339dfa1c3de67484da7a4031cd2d58cc36e65faa717466ca`. Staged whitespace check passed. Documentation only.
- **Cost.** Recomputed all 12 totals from 48 campaigns per task, 10 or 20 audit runs each and one or two leases. The worker adds 8.4661–16.9321 GPU-h. Serial audits run on TASL-2. Budget for the idle proposer until the schedule is reviewed. Keep 13.56 smoke GPU-h separate.
- **Watchdog.** Rehashed [code and tests](https://github.com/dowlingwong/Agent_paper_B/commit/8f137627efdddde2d6cda92ee493057310930830) and [independent review](https://github.com/dowlingwong/Agent_paper_B/blob/e20b583f4bb0ea105bc5c29f1eed9286e9e06d57/REVIEW.md). Verified job c’s DONE, focused 9/9 and matched logs. Base and tip both have 97 failures, 11 errors and 123 skips. Passed 6,573 → 6,582. Zero new or missing failure/error IDs and zero exclusions. The inner manifest’s run.log digest `f9156bb31202f68e650278bc6869a38f2e7f5ae130fbce71ece374045a3991bf` matches the first 42 lines. Only the final DONE line was appended. The package digest `ff02b984766edf700fea5f4f224d6425c10b6e12f0011f6df1a9294bbc35f79e` matches the complete log.
- **Residual checks.** PID liveness alone does not establish identity. Bind the actual wrapper and driver, check identity and monitor the first failed heartbeat. Verify recorded release within 60 seconds under wrapper loss, driver loss and a stalled client. The 50.25-second nominal budget excludes recording and possible in-flight delay. Do not reuse the component verdict for integration.

| Input | SHA-256 |
|---|---|
| Compute SHA256SUMS | `d5775bfbe30a9a676f06a40d9a3ba18b8617bca1d4541bcaaca19a3469f9943a` |
| proposer_pins.json | `4a558b7bf7d7c1cc44da77b91f8af00f2bee1b7e951929df3212a917d91b3b90` |
| production_driver_delta.json | `93122e7ee82b2c42e623b41cd1ba6189552f293a6b29d1195560316b59adfb25` |
| audit_inclusive_projection.json | `f13f1dc84af6ef4a7f3f468eaba4ab9091b3cb7d721e0bb8a0eda134773f3ec0` |
| Watchdog at `8f137627efdddde2d6cda92ee493057310930830` | `9f76088f9613c79dc5d02e80ef4b4049f66239b20e3616c08025f30401b38f05` |
| Heartbeat sender | `a0192dc408fd0225a8275b2308cb47a8f0e76469d78d800e4805459e8bd1568b` |
| Watchdog tests | `ce4c2fc737ea146fb1521fa1fa421821d9732314c4a40db45b7f9d05273943e7` |
| Job c paper-compare.json | `261b254c07bf37b212dc3d111a95f958ff7c4be8b583c4934cdced0cd5e06865` |
| REVIEW.md at `e20b583f4bb0ea105bc5c29f1eed9286e9e06d57` | `d6db98f0a2e98e23c6d15becec61a1a3353f59e0c5fad690ad2c3d0579a151b1` |

## Manuscript

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/d5e18e890eb9fdcc0f59659fb79121a6a3b4699c) branch `main`, exact commit `d5e18e890eb9fdcc0f59659fb79121a6a3b4699c`, matches the research gitlink. No LaTeX change on this card. Fresh README latexmk builds and PDFKit checks put the conclusion on page 8 and impact statement on page 9 in all three layouts. No undefined references, missing citations, overfull boxes, oversized floats, duplicate labels or missing characters. The 12 D.3c cells remain placeholders. Before filling them, include A3−A2 and A5−A2 alongside A2−A0 and label A3−A0 and A5−A0 as context.

| Draft | Exit | Main / total pages | TBDs main / total | Underfull boxes |
|---|---:|---:|---:|---:|
| Observed non-pass | 0 | 8 / 48 | 0 / 257 | 88 |
| Hypothetical pass | 0 | 8 / 46 | 3 / 284 | 85 |
| Hypothetical STOP | 0 | 8 / 44 | 3 / 109 | 83 |

## Next round

- **Decided alone.** Updated the unsigned R4 file on a new branch. Used separate clean clones and showed both bounds for each cost scenario. No protected read, lease, job, retry, release, signature or main push.
- Local owns `local/20261215-02`. Compute supports authorized host tests. [Compute](https://github.com/dowlingwong/Agent_paper_B/blob/b21743de423858cded4e3fa3640a5845903cf57e/reports/20261215-10-r3-compute-items.md) reports no active job or proposer. TASL-7 `d3c-watchdog-fix-suites-20261215c` (PID 3797622) finished at 07:29:25Z. Job b (PID 3650763) stopped on the earlier tip. Recheck TASL-2 reachability before host work. Last reported SSH timeout was 07:31Z.
- The [author decisions](https://github.com/dowlingwong/Agent_paper_B/blob/b4236b16e083e2c216f28a432dcd66089ef855fe/AUTHOR.md) cover affected-unit recovery, per-task fallback wording, scope of edit attribution and treatment of shared campaigns. Bind the reviewed driver and resolve those decisions before signing. Coordinator routes fresh Tier E for the declaration and code, then a separate launch note. Keep the [appendix, budget pilot and Paper C holds](20261215-writer-queue-check-9c50ec6a4.md#next-round).
