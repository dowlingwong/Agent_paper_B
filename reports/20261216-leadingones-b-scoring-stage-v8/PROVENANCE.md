# Authority, publication, exposure and resources · LeadingOnes B scoring (16 Dec 2026)

As in v7, with one new row on the release ledger.

## Authority in force

Source: `docs/r1/PLAN.md` section 10 on research main `910f19f98abf7804943dbc82645086e3f1794ef3`, file SHA-256 9b9ad18ca472be60059f9fcc357f7a8a36964292c168868e69f53694cec0a3ab. Rows verbatim:

| R1-B-LEADINGONES-FIT-V3 | **Author, 16 Dec 2026:** one additional formal serial CPU attempt on deepthought2 under the v3 manifest, zero retries; all other scientific conditions, seeds, budgets and data-access limits unchanged; the v2 failure record is kept; validation scoring and data release are not included. **Science ACCEPT, 16 Dec 2026** (case 20261216-b-leadingones-fit-v3-authority, request digest `5e626feefd1b9f40860fdc7a4d80cf14a6086ee091fb8cb45feb5fb8bf35dd27`). Scope: [stage record v3](https://github.com/dowlingwong/Agent_paper_B/blob/1fa31f19f767f6f243e794ccb1658000ba0112a2/reports/20261216-leadingones-b-fit-stage-v3/STAGE_RECORD.md), [manifest](https://github.com/dowlingwong/Agent_paper_B/blob/1fa31f19f767f6f243e794ccb1658000ba0112a2/reports/20261216-leadingones-b-fit-stage-v3/manifest.json), SHA-256 `70a1c23886e43001c2cf972d494655fa1dfff479e2ef5904ab7d2696a6943839`, source `1f905999d76082e8bb3665b0b5aabed4e1c0f066`, [attempt ledger with the author's words](https://github.com/dowlingwong/Agent_paper_B/blob/75df42ffa624c18d5ff77914d1071460be499547/reports/20261216-leadingones-b-fit-stage-v3/ATTEMPT_LEDGER.md). Exactly 32 refits, 2,621,440 training offers, 3,072 price-independent prediction rows; no GPU or model call. The v2 attempt under R1-B-LEADINGONES-FIT is spent (refused at its runtime check, nothing computed). After a verified DONE commit only `prediction-receipt.json`, `SHA256SUMS` and `attempt-01.terminal.json`, checked to hold metadata only. `screen.jsonl`, `training.jsonl` and `fits.jsonl` stay sealed on the host. Any refusal, drift, failure or incomplete seal is a STOP. |

| R1-B-LEADINGONES-SCORING | **Author, 16 Dec 2026:** (1) publish the frozen `screen.jsonl` unchanged on research main after checking its SHA-256 against the record; `training.jsonl` and `fits.jsonl` stay sealed; (2) the commit that really contains `screen.jsonl` is the prediction commit, and the scoring record and the time order are updated to it; (3) after the Science decision is ACCEPT and the PLAN record is complete, one formal validation scoring on deepthought2, one CPU lane, at most 30 CPU minutes, zero retries; (4) statistics, decision criteria and failure rules unchanged; positive, negative and inconclusive results are all kept. **Item 1 done:** prediction commit `c5770f95b981e9d1149601964d4080588409b0fb`, pushed 16 Dec 2026, 11:48 UTC, `screen.jsonl` SHA-256 `5bf09989987052c7ae74354943d090cce645a067422fa387b814cf214f02fb27`, equal to the receipt on main since `218bf1daa`. **Scoring is not yet cleared:** it waits for the Science decision, which is added here as a separate row. |

**Added on main 53b62e0610a23cab4fb7997f310e38bf398c5e98, verbatim:**

| R1-BC-STAGE-SCOPE | **Author, 16 Dec 2026** ([words](https://github.com/dowlingwong/Agent_paper_B/blob/aa868884f830d836aeb414bbc68e5e9f22468a80/reports/20261216-author-stage-scope/AUTHOR_WORDS.md)). Standing rule for Papers B and C. (1) Approval of an experiment covers, by default, its execution under the fixed protocol, scoring, reading of the specified results, statistical analysis, the full report and publication of the artifacts that may be public. The stage approval names these permissions once. (2) Science reviews scientific validity, leakage, statistics and conclusions. The Coordinator handles execution, technical acceptance and publication. Normal results need no separate author approval. (3) Synthetic tasks, benchmarks with computable truth and development-set experiments get engineering checks in proportion to their risk. No excessive defensive engineering, no repeated reviews. (4) Frozen designs, one-time reads, raw evidence, budgets and failure records stay. No choice of experiments, change of metrics or selective reporting after seeing results. (5) The author decides only on a new research direction, a change of a core hypothesis or main conclusion, a budget increase, access to protected data without authorization, an irreversible operation and a major anomaly that affects the validity of evidence. (6) No STOP of an earlier experiment is lifted and no consumed test set is reopened. Priority: Paper B's ICML evidence; auxiliary synthetic work must not delay §4A. Procedure: [decision rules](../../canon/SCIENTIFIC_AUTHORITY.md#what-a-stage-approval-covers). |

| R1-B-LEADINGONES-RESULT | **Author, 16 Dec 2026** ([words](https://github.com/dowlingwong/Agent_paper_B/blob/aa868884f830d836aeb414bbc68e5e9f22468a80/reports/20261216-author-stage-scope/AUTHOR_WORDS.md)). After the one formal scoring is complete and sealed and Science has accepted, read the result once and publish all specified results in full on research main, whether positive, negative or inconclusive. The original training data (`training.jsonl`), `fits.jsonl` and every other unauthorized file stay protected. This row clears no scoring start. |

The first two rows are byte-identical on today's main 974f215c081b0fa46dbe215d45f17586ca9c52ef.

**Owner restart.** The owner lifted the pause on 16 Dec 2026. `COORDINATOR` on coord/coordinator records "explicit owner restart authorization of 2026-12-16" and the holder, session 76a2b79d, since 02:45Z. The queue's PAUSED marker is absent. The Coordinator checks both again directly before the start. The approval above was given after the restart.

**Publication restriction, reconciled.** Row FIT-V3 and your ruling 5e626fee… kept `screen.jsonl` sealed because the author had excluded data release at that time. The author then approved its publication (item 1 of the second row). `training.jsonl` and `fits.jsonl` stay sealed under both rows.

**Final fit clearance.** Case 20261216-b-leadingones-fit-v3-authority, ACCEPT, request digest 5e626feefd1b9f40860fdc7a4d80cf14a6086ee091fb8cb45feb5fb8bf35dd27. The ruling is an input of this case. The run stayed inside it: one start, DONE, 103.04 CPU seconds, 32 refits, 2,621,440 offers, 3,072 rows.

## Publication

| Step | Evidence |
|---|---|
| Seal on the host, 10:24:27Z | terminal record 64ae7877…; `sha256sum -c SHA256SUMS` passed for all four sealed files at 10:31Z |
| Digest of the forecasts public, 10:31:50Z | receipt, sums and terminal record on main at `218bf1daaad0fb51d788d930e55b1c5b5d7558af`; no forecast in that commit |
| Forecasts public, commit 11:47:58Z, push confirmed and read back 11:48:01Z | `c5770f95b981e9d1149601964d4080588409b0fb`, one added file, descends from the freeze source `1f905999d76082e8bb3665b0b5aabed4e1c0f066` |

Blobs read from the prediction commit; each equals the host seal:

| File | SHA-256 |
|---|---|
| `screen.jsonl` | 5bf09989987052c7ae74354943d090cce645a067422fa387b814cf214f02fb27 |
| `prediction-receipt.json` | 6d9f4ac53711875dbb91908c4449c8f3c05911193cac8f514f27351aea89acef |
| `SHA256SUMS` | dc2cdfe7360f5119283ab7dbddb779ff635ce7480277bda85a31bc1b47f5fa1c |
| `attempt-01.terminal.json` | 64ae78779d8a0e9b16bc8edcd1d66a5b6ffb8ad51ba51a83363731c7b66f5b6d |

The operator repeats this comparison from the Git objects at admission. The forecast digest was public 76 minutes before the forecasts, and both before any scoring admission. Order is resolved; there is no incident to escalate.

## Exposure up to scoring admission

| Activity | Lengths | Stored forecasts |
|---|---|---|
| All 51 tests of the kernel, fit, independent and scorer files, rerun at the scorer commit under `lengthguard.py.txt`, which aborts at 16 or 32 before any computation | 1 to 8, 10, 20, 50; no hit | not read |
| `scorer_checks.py.txt` v2 to v7, own guard | 10, 20, 50; sampler at 6 to 50 | not read |
| `operator_test.py.txt` v2 to v7 | evaluation grid replaced by 10 and 20, random forecasts, its own replay stream | not read |
| Cost timing on Mac and host | fit grid 10, 20, 50, random forecasts, its own replay stream | not read |
| Matched full suites of 16 Dec | contain the same 51 tests and no other file that imports these modules | not read |
| Publication of `screen.jsonl` | none computed | copied, hashed, row count, field names, field types, list of lengths |
| v1, v2, v5 and v6 admission checks | none computed | hashed only |

No gain, price, action, error, payoff or verdict at length 16 or 32 has been computed by recorded project code. The queue forbids everyone to run the scorer. The forecasts are public since 11:48Z, so nobody can exclude arithmetic by an outside reader; all choices were frozen before.

## Attempts, leases, charges, reservations (16 Dec, 17:50 CET, after the v7 tests)

| Item | State |
|---|---|
| Formal fit | two starts allowed in total, both spent (v2 failed at admission, 0.93 CPU s; v3 DONE, 103.04 CPU s) |
| Formal scoring | one start allowed, none used. `scoring/` is empty, mode 0700. `scoring-records/` is empty too, mode 0700. A start record in the second directory is the ledger: whatever manifest is named, a second start finds it |
| Release reading | one allowed, none used. Ledger directory `scoring-release/`, mode 0700, created empty at 17:58 CET |
| R1-BC-CPU-ADMISSION-RETRY | does not apply: the rule excludes validation and scoring, and the author set zero retries |
| Jobs and leases | no project job or tmux session of this stage; no lease. Engineering tests have ended; one stalled test process may remain on deepthought2 since its storage failed at 16:31, it is checked and ended before any start |
| Other project work on the host | none running; another stage (§4A) will use this host under its own approval, on a fixed CPU set; the two do not run at the same time |
| Charges of this stage | 0 formal CPU seconds; engineering tests and timing about 2 CPU hours, outside the allowance; no GPU, model call or money |
| Quota | 214,748,364,800 B, available 36,561,747,968 B |
| Reservations | 1 GiB for this stage, 1 GiB unrelated reports, 5 GiB margin: 7 GiB required |
| Remaining | one start, 1,800 CPU seconds, zero retries |

## Admission rehearsal

16 Dec, 17:55 CET, on deepthought, because deepthought2 did not answer. `admit` of the unmodified operator with the v7 manifest (v8 differs in case id, paths, release binding and texts), the pinned interpreter and flags, in a real clone at `910f19f98`, against the real remote (main `974f215c0`, coord/coordinator `a1b51a7bb`). Passed: checkout, clean tree, the four published files from the prediction commit, remote address, both branch tips, ancestry. It stopped at the first file of the Science receipt, which does not exist yet. The checks after that point (receipt, PLAN rows, host name, threads, free space, empty roots) have run only in the tests. Nothing was written: `scoring/` and `scoring-records/` are empty, mode 0700.

The same rehearsal is repeated on deepthought2, with the receipt and the PLAN row present, before the start.
