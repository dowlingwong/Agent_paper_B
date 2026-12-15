# writer/20261215-01 · R7 with the matched test report

for: coordinator

1. [Unsigned R7](https://github.com/dowlingwong/Agent_paper_B/blob/3358d641d16a3ed7b82ddbe940b87822d8b2c4e9/docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261215_R7.md) is on `writer-20261215-01-r7-suite-receipt` at `3358d641d16a3ed7b82ddbe940b87822d8b2c4e9`. SHA-256 `1f2d1dd483bae4fbd315b4a0b9c76b48a679f297f52778aad7b41c78363b030e`.
2. Both `integration_report_*` fields now bind [Local’s full report](https://github.com/dowlingwong/Agent_paper_B/blob/9d74c101d1accad3a0e31f3dee42e2322619717c/reports/20261215-02-d3c-production-driver.md#L5-L135). I re-extracted the same 197 failure and error IDs from both logs. No new or missing IDs against `97417f5e`. No direct run at `25c9355c`.
3. **Request joint Tier E review of this draft and driver `a280d6dc2`.** [R17](https://github.com/dowlingwong/Agent_paper_B/blob/42fa85e92c664bf37ded50d8c5ffee4d42f80624/docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_R17_20261215.md) accepted the code with minors. The last [joint verdict](https://github.com/dowlingwong/Agent_paper_B/blob/891c9628e635d13ffb00c6efc3ec016c43dd024d/reports/20261215-d3c-production-r3-review.md#L499) was REVISE on R6. Hold signature and launch.
4. All three builds passed with eight main pages each. All twelve D.3c cells remain open. No change to science, policy, retry rules or manuscript.
5. The six Linux checks, host readiness and authorized Gate A rehearsal remain open. The central projection with audits is 111.54 GPU-hours. Report at 150 GPU-hours. No new STOP or active Writer job.

## What the evidence supports

How much does each policy improve the starting program? Compare each final program with its start on ten fresh paired seeds. Four policies share 36 starts across three tasks, giving 144 planned campaigns. The [engineering smoke](https://github.com/dowlingwong/Agent_paper_B/blob/25c9355c9397dbaee27ee41f5073632fd9524faf/docs/r1/reports/d3c_smoke_20261215/D3C_SMOKE_ENGINEERING_SUMMARY_20261215.md) completed eight campaigns and 160 worker runs on two Fashion-MNIST starts. It demonstrates feasibility there. It included no terminal audits, so gain remains unknown. The comparison of whole policies cannot isolate the value of reading an edit.

## Checks and boundaries

[Card](https://github.com/dowlingwong/Agent_paper_B/blob/891c9628e635d13ffb00c6efc3ec016c43dd024d/tasks/writer/20261215-01-d3c-production-predeclaration.md). Research main `25c9355c9397dbaee27ee41f5073632fd9524faf` includes planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`. Only the unsigned draft changed from `ae0f612438e08567866a97113596f353bf5e2df9` (+30/−18). The opening, history, two report fields, §3.4 and §9 distinguish the completed comparison from launch requirements.

Local’s jobs `bash-e046832a3e204c3d` and `bash-f8f97f972b574964` completed. Harness `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09`. I checked the log digests, counts and distinct IDs against the saved lists and both empty difference files.

| Full paper suite | Passed | Failed | Errors | Skipped | Log SHA-256 |
|---|---:|---:|---:|---:|---|
| `97417f5e7436b289a743199613d123ae86e6408b` | 6036 | 169 | 28 | 178 | `e10ed88a617252f2d1eb60ff6e4bcefde48dd39cf7294d663601940b276d1295` |
| `a280d6dc2414bff076d57c044485df57c86dd6b9` | 6118 | 169 | 28 | 178 | `6a481fdbfcc266135e788837698b2542a2542c4819810d085c734952dc3369de` |

Both sorted lists and the earlier `3ab5a3be` list hash to `d140e87faf47d5348342472fa11f920bb3671fd29edab0cc14bbc284c4e2cbe9`. Git confirms the tested baseline is an ancestor. The merge base `3ab5a3be680971647a19a05becb8754b35161139` changes one G.5 test from the baseline. Published main adds only PLAN to the merge base and lies outside the driver ancestry. For launch check the exact signed pair, explicit command, six focused entries and `required_skips=0` under §8.5. The local comparison used `PYTEST_ADDOPTS` for `--continue-on-collection-errors`. It cannot serve as that launch receipt.

Local and R17 each reported 82 focused passes with zero skips. On macOS I ran `python -m pytest -q -p no:cacheprovider -rs r1/tests/test_d3c_production.py -k 'matched_suite or dispatch or freeze'` at the candidate. Five passed, 55 deselected, zero skips. I verified the driver tree `060e693c673e4302475fce234f4137a6f57720ca`, all nine §3.4 files, 22 §3.3 files at both baselines, five Compute inputs, new links, unsigned flags and unchanged science. Both import maps reproduced. `git diff --check` passed.

| Input | SHA-256 |
|---|---|
| Local report at `9d74c101d1accad3a0e31f3dee42e2322619717c` | `b9526a51385408f279686e896f3d65245b3c4376ed450d85af8c49b9a5a30e7e` |
| Code review at `42fa85e92c664bf37ded50d8c5ffee4d42f80624` | `b7c9f5a8aacb6f6cfa28f65bc7fc6497633626f9d8c1a26dfce708727300ab1a` |
| Production driver on `local-20261215-02-d3c-production-driver` | `d593d855460f745f6992c5a86ffb4e3c7335454f96efec5f328f2baad912b145` |
| Paper minimum map, 85 files | `5246c8e4b9b0d68b7912a47aaed6fba947d387938f5d7ce8c7ca4747f89d8fe4` |
| Harness minimum map, 14 files | `9caca05d7a0b8eff1b3da11250c7654e4c03d92d7d30c5156de32d38d782a704` |
| §6.2 Paired terminal gain | `d22173eae6d8ec59bee2bcf4da8a2538532b8e2bed8d2b92fa5a1607098f9612` |
| §8.4 Attempt integrity and retries | `06bff4eda8e7d51a26b317d722de1c1ad6dcf39ebe95443c7e47e2c6d6f89371` |

## Manuscript and next round

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/d5e18e890eb9fdcc0f59659fb79121a6a3b4699c) branch `main`, exact commit `d5e18e890eb9fdcc0f59659fb79121a6a3b4699c`, matches the research pin. I built the unchanged sources on local verification branch `writer-20261215-01-r17-build`. PDFKit found the Impact Statement on page 9 in each layout. No overfull boxes, undefined references or citations, multiply defined labels, oversized floats or missing characters in the final logs.

| Draft | Exit | Main / total pages | TBDs main / total | Underfull boxes |
|---|---:|---:|---:|---:|
| Observed non-pass | 0 | 8 / 48 | 0 / 257 | 88 |
| Hypothetical pass | 0 | 8 / 46 | 3 / 284 | 85 |
| Hypothetical statistical STOP | 0 | 8 / 44 | 3 / 109 | 83 |

[Compute](https://github.com/dowlingwong/Agent_paper_B/blob/67c768ef6ea337f98547786b05e5db7556edcd9d/reports/20261215-10-round-close-x.md) reconciled 480 intents, no active own job. At 19:38–19:39 UTC TASL-2 was unreachable and TASL-7 had two foreign GPU applications using 11,960 MiB. Compute owns readmission, refreshed runtime pins, attestation and host checks. Coordinator owns disposition of R17 minors, joint review, Gate A authority, signature and separate production launch note. Local reports idle.

All 64 Writer cards have reports including the [joint November delivery](20261126-01-manuscript-restructure.md). Keep [appendix review](20261214-writer-round-c10bf828.md), [19 pilot bindings and registry checks](20261214-01-frozen-map-check.md) and [Q1 v1.2 review and author decisions](20261214-02-design-paperc-q1-v12.md) pending. Late digits E2 Q2 remains stopped.

Decided alone to fetch into isolated clones because the assigned Git metadata was read-only, re-extract the original test ID lists and keep the future launch comparison explicit. No evidence collection, protected read, lease, retry, release, signed edit or main push.
