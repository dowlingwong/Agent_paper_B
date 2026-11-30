# compute/20261130-09 — D.3a a02 charged-failure rate by chunk, node and arm

**Task:** `compute/20261130-09` (read-only breakdown; no STOP is declared by the card).
**Base:** `origin/main` `e42e2c2c80b5598bad71527b8b073604ff35ed10`.
**Signed authority:** D.3 pre-declaration revision 7
(`docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md`, sha256
`259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af`) and the D.3a
authorization (`docs/r1/authorizations/d3a_20261129.md`, sha256
`80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a`).
**Snapshot:** `2026-11-30T05:22:18Z` on `ada_server` (`ucrtasl`, user `zli538`), with
the a02 driver (`pid 2016823`) and `llama-server` (`pid 2017115`, card 7) still running.
**Result: no STOP.** Of the **17/49** finalized chunks, **6,048** charged worker runs hold
**632** charged failures = **10.4497 %**, below the **18.53 %** stage STOP. All three
projections to 49/49 stay below the STOP; the remaining 11,340 charged runs would need
**22.84 %** failures for the pooled rate to cross it.

## Definitions

Fixed by the card, the frozen revision 7 §10 and the existing monitor:

- **Charged worker runs** = `summary.json["worker_runs"]` for the chunk.
- **Charged failure** = one `campaigns/<id>/runs.jsonl` record with
  `execution_status == "failed"` and `failure_category` in
  `{"invalid_config", "runtime_error"}`, deduplicated within a campaign by
  `(campaign_id, budget_index)`.
- **Not charged**: `proposal_precondition_failed` records (75 precheck rejections) and
  the 397 control-plane skip records (`execution_status="failed"`,
  `failure_category=null`, `worker_mode="control_plane"`, `decision="skipped"`, wall 0);
  both are outside the charged worker-run denominator. `degraded_metric` records are
  discarded trials inside charged runs, not failures.
- **Replicate schema**: the EGATE/FIXR3 `runs.jsonl` uses the G1 replicate ledger
  (`campaign_kind="replicate"`, `success`/`failure_class`, `role`/`j`/`step`, no
  `execution_status`). The classifier branches on `success` for that schema and counts a
  failed replicate run, as rev 7 §10 requires. In this snapshot all 1,368 replicate
  records are `success=true`, so the replicate contribution is zero.
- **STOP**: the pooled stage worker-failure rate above **18.53 %**
  (R1-D3-REV5: Sweep 2 `append_only_summary` 341/2,520 = 13.53 % on the seven D.3
  nodes + 5 pp; frozen revision 7 §10).

The reproduction gives exactly the monitor's 17-chunk basis: 6,048 charged runs and
632 failures (`622 invalid_config + 10 runtime_error`). All ten `runtime_error`
records are the pre-admitted truncated-mapping YAML `ParserError`
(`FAILURE_MESSAGE=ParserError: while parsing a flow mapping`); there are **no
unadmitted runtime errors**.

## Per finalized chunk

| chunk | arm | node | charged runs | invalid_config | runtime_error | failures | rate % |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | A0 | digits_mlp | 360 | 0 | 0 | 0 | 0.00 |
| 2 | A0R | digits_mlp | 360 | 0 | 0 | 0 | 0.00 |
| 3 | A1 | digits_mlp | 360 | 0 | 0 | 0 | 0.00 |
| 4 | A2 | digits_mlp | 360 | 0 | 0 | 0 | 0.00 |
| 5 | EGATE | digits_mlp | 360 | 0 | 0 | 0 | 0.00 |
| 6 | FIXR3 | digits_mlp | 324 | 0 | 0 | 0 | 0.00 |
| 7 | LADDER | digits_mlp | 360 | 0 | 0 | 0 | 0.00 |
| 8 | A0 | openml_breast_w | 360 | 94 | 1 | 95 | 26.39 |
| 9 | A0R | openml_breast_w | 360 | 97 | 1 | 98 | 27.22 |
| 10 | A1 | openml_breast_w | 360 | 90 | 1 | 91 | 25.28 |
| 11 | A2 | openml_breast_w | 360 | 90 | 1 | 91 | 25.28 |
| 12 | EGATE | openml_breast_w | 360 | 0 | 0 | 0 | 0.00 |
| 13 | FIXR3 | openml_breast_w | 324 | 0 | 0 | 0 | 0.00 |
| 14 | LADDER | openml_breast_w | 360 | 63 | 1 | 64 | 17.78 |
| 15 | A0 | openml_climate | 360 | 62 | 1 | 63 | 17.50 |
| 16 | A0R | openml_climate | 360 | 65 | 1 | 66 | 18.33 |
| 17 | A1 | openml_climate | 360 | 61 | 3 | 64 | 17.78 |
| **total** | | | **6,048** | **622** | **10** | **632** | **10.4497** |

Chunk 18 (`A2__openml_climate__r0`) started at `04:36:29Z` and had no `summary.json`
at the snapshot, so it is pending and excluded. It finalized after this snapshot
(`summary.json` observed at the ~05:40Z re-run); the next monitor report starts from
18/49, while this record and its captures remain the `--max-chunk 17` snapshot. FIXR3
chunks charge 324 runs because they end at `no_fundable_candidate` after 18 charged runs
per campaign; every other finalized chunk charged 360.

## Per node against the revision 7 basis

| node | chunks finalized | charged runs | invalid_config | runtime_error | failures | observed rate % | basis failures/trials | basis rate % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| digits_mlp | 1–7 | 2,484 | 0 | 0 | 0 | 0.00 | 0/360 | 0.00 |
| openml_breast_w | 8–14 | 2,484 | 434 | 5 | 439 | 17.67 | 88/360 | 24.44 |
| openml_climate | 15–17 | 1,080 | 188 | 5 | 193 | 17.87 | 84/360 | 23.33 |
| **pooled** | | **6,048** | **622** | **10** | **632** | **10.4497** | **341/2,520** | **13.53** |

Nodes not yet started: `openml_credit_approval` (basis 71/360 = 19.72 %),
`openml_ionosphere` (51/360 = 14.17 %), `openml_sonar` (47/360 = 13.06 %) and
`tabular_mlp` (0/360 = 0 %). `openml_wdbc` is the pre-declared sensitivity node and is
not one of the seven D.3 nodes.

## Per arm

| arm | chunks finalized | charged runs | invalid_config | runtime_error | failures | rate % |
|---|---:|---:|---:|---:|---:|---:|
| A0 | 1, 8, 15 | 1,080 | 156 | 2 | 158 | 14.63 |
| A0R | 2, 9, 16 | 1,080 | 162 | 2 | 164 | 15.19 |
| A1 | 3, 10, 17 | 1,080 | 151 | 4 | 155 | 14.35 |
| A2 | 4, 11 | 720 | 90 | 1 | 91 | 12.64 |
| EGATE | 5, 12 | 720 | 0 | 0 | 0 | 0.00 |
| FIXR3 | 6, 13 | 648 | 0 | 0 | 0 | 0.00 |
| LADDER | 7, 14 | 720 | 63 | 1 | 64 | 8.89 |

Failures are concentrated rather than uniform: the finalized `digits_mlp` chunks have
zero, and on both openml nodes the A0/A0R/A1/A2 (and LADDER on `openml_breast_w`)
chunks carry the failures, while **EGATE and FIXR3 have zero charged failures** in
their finalized chunks. Both replicate arms are checked on their own `success` field
(1,368/1,368 true), so this zero is established, not assumed from a missing field.
This is a property of the arm/node mix so far, not a new STOP.

## Projection to 49/49

The 32 pending chunks are `A2`, `EGATE`, `FIXR3`, `LADDER` on `openml_climate` and all
seven arms on the four nodes not yet started. The projection costs a remaining FIXR3
chunk at the observed 324 runs and every other at 360: 11,340 remaining charged runs,
17,388 at 49/49.

| projection | remaining chunks | remaining runs | projected remaining failures | total projected failures | projected rate % | crosses 18.53 % |
|---|---:|---:|---:|---:|---:|---|
| **P1** node observed so far; basis for nodes not yet run | 32 | 11,340 | 1,417.00 | 2,049.00 | **11.784** | no |
| **P2** basis rate for every remaining chunk | 32 | 11,340 | 1,493.70 | 2,125.70 | **12.225** | no |
| **P3** current pooled observed rate for every remaining chunk (sensitivity) | 32 | 11,340 | 1,185.00 | 1,817.00 | **10.450** | no |

P1 applies each started node's observed rate (climate 17.87 %) and the basis rate for
the four nodes not yet run. P2 is the same form with the basis rate everywhere. P3 is
the flat-current-rate sensitivity. **No projection crosses 18.53 %.** The break-even is
**22.84 %** on the remaining 11,340 runs (2,590 failures); P1's projected remaining
rate is 12.50 % and P2's is 13.17 %.

## Evidence and hashes

| Item | Value |
|---|---|
| `analysis.py` | `426d7fc01813a882c502e5591502607c1b2e294d715f1ec9bd88a34df39b498f` |
| `render_tables.py` | `04ef477c2733e8f2a982ebc49f9537f2f12d045048fe6ef914d3b3fd6cc3f5d2` |
| `basis.json` | `a5e6c66da4f7a403a368cf1ce930942e711a9b896ad795ee3caa3494ac853d61` |
| `captures/analysis.json` | `cee3f2d618565a7eb044fe5b23bedb8f5dddd96cc15d206e901b0a2595ba2455` |
| `captures/tables.md` | `6ac304e029e9b83c145fbd86d8b672b0dd806eff24454a8b15e97ab1d8f349d6` |
| `captures/inputs_sha256.txt` (360 lines: header + `chunks.tsv`, `driver.log`, 17 launch/chunk/summary triples, 306 campaign `runs.jsonl`) | `a08eed8defecff46a9376d7fb2fb5a7b3da2a7d004beba1d5dbbe9d7a0f5b655` |
| `captures/runtime_error_logs.txt` (all ten `ParserError` messages) | `ce5c56a509bdff3333939c6addae37a30d17b26cff2529c025776fcb4bb61251` |
| `captures/remote_state.txt` | `65033362eda99ef26cb7067578f4fca26ac690adb2a4bb6a7ab296903b3306fd` |
| `chunks.tsv` | `2114b8817cc5757e7ad5acedfd58adb9646b93e34f0a56bebb3601c8f0d1b2f4` |
| `driver.log` (05:22 snapshot manifest; live at the 05:35Z re-run `a7be4e6e4989ac65818f04ad696584653abff933e9a1de67a9be886c0c0f03f9`) | `3a5c3c050c74b7ee40a830356a1c6d6053f487ce757964ff8cde91b9a6fb027a` |
| Sweep 2 chunk table (basis source) | `30f77a321a3127e1953f9f95052e661d4eeba64c4fd7b333455bf9ae50c41523` |
| Threshold sheet (`origin/coord/coordinator` `d919f20f0`; not on `main`) | `dec26e8b3e1937aa9f479f67281dc28a2401b7293e89c8fbb5b4507ed84a46ed` |

The input hash list is absolute-path keyed under
`/data1/zli538/paperb_d3a_20261129/`; it verifies with `sha256sum -c` on Ada from the
record's working directory. `captures/inputs_sha256.txt` is the **05:22 snapshot** manifest: its
`driver.log` entry is `3a5c3c05…`. `captures/analysis.json` was regenerated at `05:35:30Z` with
`--max-chunk 17`; its `driver_log_sha256` is `a7be4e6e…`, the live log after chunk 18 finished at
`05:33:06Z` and chunk 19 started. The frozen 17-chunk counts use tags 1–17, whose events are
unchanged; all 17 chunk-level manifests (17,702 entries) and the other 358 snapshot-manifest entries
verify. This is a provenance note, not a numeric change. The full marker list (632 charged-failure IDs) is inside
`captures/analysis.json` under `by_chunk[].failure_ids`, so the count is independently
recountable without re-reading labels or outcomes.

## Decided alone

- Projection costing: a remaining FIXR3 chunk takes the observed 324 charged runs and
  every other remaining chunk 360 (18 campaigns × 20 runs). This is stated above so a
  different denominator can be applied openly.
- Adding P3 (flat pooled observed rate) as a sensitivity beside the two the card asks
  for; all three are reported.
- Deduplicating `runs.jsonl` records by `(campaign_id, budget_index)` and excluding
  `proposal_precondition_failed` from charged runs, matching the established monitor
  definition.
- Taking the snapshot while chunk 18 was running; the card is read-only and no STOP is
  declared. Nothing on Ada was written except `/tmp` copies of the script and outputs.

## What next

- No STOP and no action on the running driver. Continue the D.3a a02 cadence; the next
  monitor report should include chunk 18 once `summary.json` and `chunk_rc=0` exist.
- If later chunks fail at more than 22.84 % on average, the pooled rate crosses
  18.53 %; report that immediately under the stage STOP rule. The four unseen nodes
  are the main uncertainty, and their basis rates are 0–19.72 %.
- The independent review of this record is on branch
  `compute-20261130-09-d3a-failure-breakdown-review` (see `REVIEW.md` there).
