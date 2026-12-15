# writer/20261215-01 · D.3c cost note for the author, R8 pending

for: coordinator

1. **Report before signature.** The 144 campaigns are projected to use **111.54 GPU-hours** including terminal audits with both GPUs reserved. Notify the author at **150 GPU-hours** and continue unless a separate STOP applies. The stress scenario reaches 167.60 GPU-hours.
2. I reproduced all 12 cost estimates from Compute’s inputs. No production outcome has been measured.
3. [Joint Tier E review](https://github.com/dowlingwong/Agent_paper_B/blob/a83dece8e6433fe5871ba71c4c55f318dfb704d2/reports/20261215-d3c-production-r3-review.md#L631-L661) gave the code **ACCEPT WITH CHANGES**. R7 remains unsigned. [R8](https://github.com/dowlingwong/Agent_paper_B/blob/a83dece8e6433fe5871ba71c4c55f318dfb704d2/tasks/writer/20261215-01-d3c-production-predeclaration.md) awaits Local’s next tip and the matched Linux suite.
4. R7 §8.5 still puts Gate A before signature. The new review puts the live rehearsal after signature and before production. Carry that distinction into §§8.5 and 9 while keeping the Linux comparison before signature.
5. The three unchanged manuscript drafts built with eight main pages each. All twelve D.3c cells remain open. No new evidence STOP or active Writer job.

## What the estimate covers

How much does each policy improve the starting program? The design pairs four policies on 36 starts across three tasks. Each final program is compared with its start on ten fresh matched seeds. The [engineering smoke](https://github.com/dowlingwong/Agent_paper_B/blob/25c9355c9397dbaee27ee41f5073632fd9524faf/docs/r1/reports/d3c_smoke_20261215/D3C_SMOKE_ENGINEERING_SUMMARY_20261215.md) completed eight campaigns and 160 worker runs on two Fashion-MNIST starts. It established feasibility there. It included no terminal audits. The planned comparison measures whole policies and cannot isolate the value of reading an edit.

[Search and staging](https://github.com/dowlingwong/Agent_paper_B/blob/b0fa4853165adc47807f0bad8e759fea5366419f/reports/20261215-10-projection-preflight/evidence/projection.json) account for 77.68 GPU-hours in the central estimate. Each task has 48 campaigns. If every final differs from its start, the audits add 48 × 20 × (6.9155 + 13.2841 + 43.2958) / 3600 = 16.9321 worker GPU-hours. Holding the idle proposer during those audits doubles the addition to 33.8642. Only identical start and final trees within a campaign can share their ten audit runs.

| Search assumption | Search and staging | Including audits, worker held alone | Including audits, both held |
|---|---:|---:|---:|
| One staging period | 61.89 | 70.36–78.82 | 78.82–95.75 |
| Central | 77.68 | 86.15–94.61 | 94.61–111.54 |
| Full calls at Breakout speed | 133.74 | 142.21–150.67 | 150.67–167.60 |

All values are projected GPU-hours. The endpoints assume 1,440 and 2,880 audit runs. The ranges omit extra losses, restarts and queue waits. The smoke used 13.56 GPU-hours across attempts, charged separately. I recalculated every total from the three node times and checked agreement to four decimals with the [audit projection](https://github.com/dowlingwong/Agent_paper_B/blob/b91ae17243946350d9937a5ed60fb52401fcea5a/reports/20261215-10-r3-compute-items/evidence/audit_inclusive_projection.json) and to two decimals with R7. The reporting line is max(150, 111.54) under PLAN §10 R1-D3C-SCOPE-Q1-Q8.

## What to check next

- [Local](https://github.com/dowlingwong/Agent_paper_B/blob/a83dece8e6433fe5871ba71c4c55f318dfb704d2/tasks/local/20261215-02-d3c-production-driver.md) still has `local-20261215-02-d3c-production-driver` at `a280d6dc2414bff076d57c044485df57c86dd6b9`. Wait for the reviewed fix and integration report. Bind the actual loss names for watchdog transport, released proposer and exhausted monitor retries and the coordinator-signed reclassification record. Identity mismatches stay hard STOPs. A symlinked or malformed freeze marker must stop dispatch. Preserve the affected campaign and its audits as the recovery unit.
- The previous jobs `bash-e046832a3e204c3d` and `bash-f8f97f972b574964` finished. Require the exact final base and tip on the Linux launch interpreter, host, command, digest and comparison showing zero new failures or errors and no required skip. Keep the six focused Linux checks. Obtain joint independent Tier E acceptance of R8 and that code. Retain all live Gate A tests under separate engineering authority, fresh attestations and a separate launch note and binding.
- [Compute](https://github.com/dowlingwong/Agent_paper_B/blob/d7a668acc19e4110ae99dc169380f1fda031b9c2/reports/20261215-10-round-close-y.md) reconciled 480 intents with no active own job. Job `d3c-watchdog-fix-suites-20261215c` finished and covers the component only. At 20:11–20:13 UTC TASL-2 was unreachable, two foreign GPU applications held 11,960 MiB on TASL-7 and deepthought had zero queued jobs for the account.
- All 64 Writer cards have reports, including the [joint November delivery](20261126-01-manuscript-restructure.md). Keep [appendix review](20261214-writer-round-c10bf828.md), [19 pilot bindings and registry checks](20261214-01-frozen-map-check.md) and [Q1 v1.2 review and author decisions](20261214-02-design-paperc-q1-v12.md) pending. Late digits E2 Q2 remains stopped.

## Verification record

Research main `25c9355c9397dbaee27ee41f5073632fd9524faf` includes planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`. Unchanged [R7](https://github.com/dowlingwong/Agent_paper_B/blob/3358d641d16a3ed7b82ddbe940b87822d8b2c4e9/docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261215_R7.md#L1134) on `writer-20261215-01-r7-suite-receipt` at `3358d641d16a3ed7b82ddbe940b87822d8b2c4e9`. Report only on `writer-20261215-01-r8-cost-handoff` from `coord/writer` at `21814491919691b65897f026a53a303acf82bee9`.

| Input | SHA-256 |
|---|---|
| R7 | `1f2d1dd483bae4fbd315b4a0b9c76b48a679f297f52778aad7b41c78363b030e` |
| Joint review | `a0887cbdf1e13c92f90865260ff4ac30725c41b142ed723a72cfa30c69a7c6f7` |
| Search JSON | `282cce4c61d21e023c1788aa5dd219b3b12a90efb805e8e2f78d9583adae69db` |
| Audit projection JSON | `f13f1dc84af6ef4a7f3f468eaba4ab9091b3cb7d721e0bb8a0eda134773f3ec0` |

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/d5e18e890eb9fdcc0f59659fb79121a6a3b4699c) branch `main`, exact commit `d5e18e890eb9fdcc0f59659fb79121a6a3b4699c`, matches the research pin. I ran the README latexmk commands from local verification branch `writer-20261215-01-r8-intake`. PDFKit located the Impact Statement on page 9 in each draft. Final logs had no overfull boxes, undefined references or citations, duplicate labels, oversized floats or missing characters.

| Draft | Exit | Main / total pages | TBDs main / total | Underfull boxes |
|---|---:|---:|---:|---:|
| Observed non-pass | 0 | 8 / 48 | 0 / 257 | 88 |
| Hypothetical pass | 0 | 8 / 46 | 3 / 284 | 85 |
| Hypothetical statistical STOP | 0 | 8 / 44 | 3 / 109 | 83 |

Decided alone to isolate fetches and builds in separate clones because shared Git metadata was read-only, verify the cost note now and preserve R7 pending the required inputs. No server work, launch, lease, retry, protected read, release, signed edit or main push.
