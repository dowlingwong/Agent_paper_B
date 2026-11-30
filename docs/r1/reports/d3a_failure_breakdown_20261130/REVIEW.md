# Independent review — compute/20261130-09 (D.3a a02 charged-failure breakdown)

**Reviewer independence.** I did not write the deliverable, `analysis.py`, `render_tables.py` or the
record. This review is a read-only re-check against the Ada evidence and the committed record. I
did not signal, stop or restart the running driver or `llama-server`.

**Base and tip.** Deliverable tip `8fb774b00f6a404e9e5f24d96829094b52a09d14`, parent
`e42e2c2c80b5598bad71527b8b073604ff35ed10` (= `origin/main`). The diff adds exactly 12 files,
all under `docs/r1/reports/d3a_failure_breakdown_20261130/`; no file outside that directory
changed and no other branch was modified. The record is only under `docs/r1/reports/`.

**Scope note — no labels/outcomes read.** The analysis reads `chunks.tsv`, `driver.log`,
`summary.json` (`worker_runs`, `campaigns`, `arm`, `node`), `campaigns/*/runs.jsonl`
(`execution_status`, `failure_category`, `campaign_id`, `budget_index`, and the replicate-arm
`success` field), and the `run.log` `FAILURE_MESSAGE` for runtime errors. No test label,
evaluation value, outcome field, sealed value or T1 label was read or used. Every path in
`captures/inputs_sha256.txt` is under `/data1/zli538/paperb_d3a_20261129/{runs,work}`; a grep for
`label|sealed|/test|eval|outcome|truth` over that list returns nothing. I did not use any metric
field. The only remote write in this review was a `/tmp` re-run output; the evidence tree was not
written.

**Snapshot / running driver.** Snapshot `2026-11-30T05:22:18Z`. The a02 driver (`pid 2016823`)
and `llama-server` (`pid 2017115`) were still running during this review. Chunk 18
(`A2__openml_climate__r0`) had no `summary.json` at the snapshot and still had none at review
time; its campaign directory was still filling. Tags 1–17 in `driver.log` each have `chunk_rc=0`;
tag 18 has a `chunk_start` at `2026-11-30T04:36:29Z` and no `chunk_rc`; no tag ≥ 19 has started.
Chunk 18 is therefore correctly excluded as pending.

## What I re-ran, and with which commands

1. **Full hash check of the 17 finalized chunks** (not a sample):

   ```sh
   cd docs/r1/reports/d3a_failure_breakdown_20261130
   ssh ada_server 'sha256sum -c -' < captures/inputs_sha256.txt
   shasum -a 256 -c captures/deliverable_sha256.txt
   ```

   Result: `inputs_sha256.txt` has 360 lines (1 header + 359 entries: `chunks.tsv`,
   `driver.log`, 17 launch records, 17 `chunk.json`, 17 `summary.json`, 306 `runs.jsonl`) and
   **359 OK / 0 FAILED**, exit 0. `deliverable_sha256.txt` is **11 OK / 0 FAILED**, exit 0.

2. **Independent raw-data aggregation** (not the deliverable's `analysis.py`), piped to Ada over
   stdin so it wrote nothing in the evidence tree:

   ```sh
   ssh ada_server 'python3 -' < /tmp/d3a09review/recompute2.py
   ```

   It read `chunks.tsv`, each `summary.json`'s `worker_runs`, and each
   `campaigns/*/runs.jsonl`; it deduplicated within a campaign on
   `(campaign_id, budget_index)` when the key is non-null, counted
   `execution_status=="failed"` with `failure_category in {invalid_config, runtime_error}`,
   separated `proposal_precondition_failed` and the control-plane `skipped` records, and for the
   replicate arms (EGATE/FIXR3) counted `success` rather than `execution_status`. It then summed
   by chunk, node and arm and re-derived the three projections and the break-even from
   `chunks.tsv` order with FIXR3 costed at 324 and all other chunks at 360.

3. **Reproduction of the delivered script**: I ran the committed `analysis.py` unchanged on Ada
   with the same arguments (`--runs-root`, `--chunks-tsv`, `--driver-log`, `--out /tmp/...`) and
   compared the JSON to `captures/analysis.json`. All totals, `by_chunk`, `by_node`, `by_arm` and
   all three projections are equal (only the volatile `generated_utc`/snapshot label differ).

4. **Driver-log parse** for `chunk_start tag=N` / `chunk_rc=… tag=N`.

5. **Authority/basis hashes** via `git show origin/main:<path> | shasum -a 256`.

6. **Runtime-error logs**: for every `runtime_error` record I opened its `raw_log_ref` and read
   `FAILURE_MESSAGE`.

## Exact observed vs expected

### Pooled

| quantity | observed | record |
|---|---:|---:|
| finalized chunks | 17/49 | 17/49 |
| charged worker runs | **6,048** | 6,048 |
| `invalid_config` | **622** | 622 |
| `runtime_error` | **10** | 10 |
| charged failures | **632** | 632 |
| pooled rate | **10.449735 %** (`632/6048`) | 10.4497 % |

Record-level reconciliation (independent): 6,520 raw `runs.jsonl` records = 5,152 harness-schema
(A-family) records + 1,368 replicate-schema (EGATE/FIXR3) records. The 5,152 harness records are
4,680 charged runs + 75 `proposal_precondition_failed` + 397 control-plane skipped records; the
1,368 replicate records are all `success=true`. Thus 6,048 = 4,680 + 1,368, and for every
finalized chunk `summary.worker_runs` equals the harness records minus the 75 preconditions and
397 skips (e.g. chunk 9: 437 − 12 − 65 = 360). There are **zero duplicate non-null
`(campaign_id, budget_index)` keys**, so the dedup does not remove any charged failure.

### Per chunk (all 17 rows matched; independent values)

| chunk | arm | node | charged | invalid | runtime | failures | rate % |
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

### Per node

| node | charged | invalid | runtime | failures | observed % | basis f/t | basis % |
|---|---:|---:|---:|---:|---:|---:|---:|
| digits_mlp | 2,484 | 0 | 0 | 0 | 0.00 | 0/360 | 0.00 |
| openml_breast_w | 2,484 | 434 | 5 | 439 | 17.6731 | 88/360 | 24.44 |
| openml_climate | 1,080 | 188 | 5 | 193 | 17.8704 | 84/360 | 23.33 |
| **pooled** | **6,048** | **622** | **10** | **632** | **10.4497** | **341/2,520** | **13.53** |

### Per arm

| arm | charged | invalid | runtime | failures | rate % |
|---|---:|---:|---:|---:|---:|
| A0 | 1,080 | 156 | 2 | 158 | 14.6296 |
| A0R | 1,080 | 162 | 2 | 164 | 15.1852 |
| A1 | 1,080 | 151 | 4 | 155 | 14.3519 |
| A2 | 720 | 90 | 1 | 91 | 12.6389 |
| EGATE | 720 | 0 | 0 | 0 | 0.00 |
| FIXR3 | 648 | 0 | 0 | 0 | 0.00 |
| LADDER | 720 | 63 | 1 | 64 | 8.8889 |

### Projections to 49/49 and break-even

Remaining: 32 chunks = 4 on `openml_climate` (A2, EGATE, FIXR3, LADDER) + 28 on the four unseen
nodes (7 arms each). Costing: 5 remaining FIXR3 chunks × 324 + 27 other chunks × 360 =
1,620 + 9,720 = **11,340** remaining runs; 6,048 + 11,340 = **17,388** at 49/49 (also
7 × (6×360 + 324) = 17,388). The two observed FIXR3 chunks are 324 each: 18 campaigns × 18 runs,
all 18/18 `ended_on=no_fundable_candidate`; every other finalized chunk is 18 × 20 = 360.

| projection | remaining runs | remaining failures | total failures | total runs | rate % | crosses 18.53 % |
|---|---:|---:|---:|---:|---:|---|
| P1 node observed so far; basis for unseen | 11,340 | 1,417.00 | 2,049.00 | 17,388 | **11.783989** | no |
| P2 basis rate for every remaining chunk | 11,340 | 1,493.70 | 2,125.70 | 17,388 | **12.225098** | no |
| P3 current pooled observed rate | 11,340 | 1,185.00 | 1,817.00 | 17,388 | **10.449735** | no |

Break-even: `(0.1853 × 17,388 − 632) / 11,340 = 2,589.9964 / 11,340 = 22.839474 %`, i.e. 2,590
integer failures on the remaining runs. P1's remaining rate is 12.4956 %, P2's 13.1719 %.
**No projection crosses 18.53 %.** The record's 22.84 %, 11.784 %, 12.225 %, 10.450 % and
2,590-failure figures are all correct.

## Basis (rev 7) verification

- Rev 7 `docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md` sha256
  `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` — **matches**.
- D.3a note `docs/r1/authorizations/d3a_20261129.md` sha256
  `80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a` — **matches**.
- Sweep 2 report `docs/r1/reports/sweep2_20261116/SWEEP2_REPORT_20261121.md` sha256
  `30f77a321a3127e1953f9f95052e661d4eeba64c4fd7b333455bf9ae50c41523` — **matches** on
  `origin/main`.
- Sweep 2 `append_only_summary` rows on `origin/main`: digits 0/360, breast_w 88/360,
  climate 84/360, credit_approval 71/360, ionosphere 51/360, sonar 47/360, tabular 0/360;
  wdbc 68/360 is excluded as the pre-declared sensitivity node. Sum 341/2,520 = 13.531746 %;
  +5 pp = 18.531746 %, frozen as 18.53 % (`0.1853`). `basis.json` and `analysis.py` use exactly
  these seven nodes.
- Threshold sheet `sheets/D3_WORKER_FAILURE_THRESHOLD_SHEET_20261128.md` sha256
  `dec26e8b3e1937aa9f479f67281dc28a2401b7293e89c8fbb5b4507ed84a46ed` — matches on
  `origin/coord/coordinator` (commit `d919f20f0`); see M4.

## Runtime errors

All ten `runtime_error` records (5 on `openml_breast_w`, 5 on `openml_climate`) have a readable
`raw_log_ref` and exactly `FAILURE_MESSAGE=ParserError: while parsing a flow mapping`. They are
the pre-admitted truncated-mapping YAML `ParserError` class; there are **zero** records with any
other failed `failure_category` (the only other `execution_status=failed` records are the 397
null-category control-plane skips, which are not worker runs). Rev 7 §10 says these admitted
runtime errors are counted as `invalid_config` failures; the record keeps the production label in
a separate `runtime_error` column but includes them in the 632 total, so the STOP numerator is
unchanged.

## Findings

**M1 — 397 control-plane skips are not disclosed in `RECORD.md` (minor, documentation; no
numeric impact).** Seven chunks contain a total of 397 `runs.jsonl` records with
`execution_status="failed"`, `failure_category=null`, `worker_mode="control_plane"`,
`decision="skipped"`, `wall_clock_seconds=0.0`, `raw_log_ref=""` (9 + 9 + 65 + 64 + 174 + 25 + 51
on chunks 2, 4, 9, 10, 11, 16, 17). They are controller skips (`rule_duplicate`/`prior_no_gain`),
not charged worker runs. `captures/analysis.json` correctly records them under `other_failed`,
but `RECORD.md`'s "Not charged" paragraph names only `proposal_precondition_failed` and
`degraded_metric`. The arithmetic is right (`summary.worker_runs` = harness records − 75
preconditions − 397 skips), but the record should name these 397 so a reader reconciling
`runs.jsonl` is not surprised.

**M2 — replicate-arm failure schema is not handled (minor, robustness; no current numeric
impact).** The EGATE/FIXR3 `runs.jsonl` is the G1 replicate ledger (`campaign_kind="replicate"`)
with `success`, `failure_class`, `role`, `j`, `step`, and no `execution_status`/`failure_category`.
`analysis.py`'s `if status == "failed"` therefore can never fire for these records, and the
`(campaign_id,budget_index)` dedup collapses each replicate campaign's 20/18 records to one key
(`budget_index` is absent). In this snapshot all 1,368 replicate records are `success=true`
(2×360 EGATE + 2×324 FIXR3), so the reported zero is correct; the constant
`failure_class="runtime_error"` on those records is the `RunAttempt` default, not an outcome.
Rev 7 §10 says failed replicate runs count, so the classifier should branch on `success` for
`campaign_kind="replicate"`, and the record should state that the zero was established that way.

**M3 — `captures/tables.md` pending-climate wording (minor, documentation; no numeric
impact).** The rendered capture says "the last two chunks of `openml_climate`, plus `A2` on it,
are pending"; climate actually has four pending chunks (A2, EGATE, FIXR3, LADDER). `RECORD.md`
and the 32-chunk projection are correct. The sentence in `render_tables.py` should say "the last
three chunks … plus A2" (or simply list the four).

**M4 — threshold-sheet provenance (minor, provenance; no numeric impact).** `basis.json` and
the `RECORD.md` evidence table cite `sheets/D3_WORKER_FAILURE_THRESHOLD_SHEET_20261128.md` at
`dec26e8b…`; that path is not on `origin/main`. It is on `origin/coord/coordinator` (commit
`d919f20f0`) and the hash matches there. `basis.json` says "(coord/coordinator)", but the record's
table does not name the branch. Rev 7 and the Sweep 2 report on `origin/main` independently
establish the 18.53 % threshold, so this is provenance only.

**No material error found** in the arithmetic, dedup, classification of the counted failures,
denominator, rounding or STOP rule. All 17 per-chunk rows, the per-node and per-arm tables, the
three projections and the break-even match the raw evidence.

## STOP-rule audit

The rule is the pooled stage worker-failure rate **above 18.53 %**. Observed 632/6,048 =
10.449735 %, far below; the highest projection is P2 at 12.225098 %. The no-STOP conclusion is
also robust to the classification of the non-worker `failed` records: even if all 397
null-category control-plane skips and all 75 preconditions were added to the 632 numerator while
keeping the 6,048 charged-run denominator (deliberately over-inclusive), 1,104/6,048 = 18.254 %
is still below 18.53 %. The record's "no STOP" conclusion is correct.

## Verdict

**ACCEPTED WITH MINORS.** The record's numbers, tables, projections, basis and hashes are
correct, and the no-STOP conclusion is right. M1–M4 are documentation/provenance/robustness
fixes only; none changes a reported value or the STOP conclusion.

## Re-check after minors (6232c2a83)

**New deliverable tip.** `6232c2a837b7efe9fb9a03b32ec2d67ebc40414f`, parent
`8fb774b00f6a404e9e5f24d96829094b52a09d14`. The minor commit modifies 7 files, all under
`docs/r1/reports/d3a_failure_breakdown_20261130/` (`RECORD.md`, `analysis.py`, `commands.sh`,
`render_tables.py`, `captures/analysis.json`, `captures/tables.md`,
`captures/deliverable_sha256.txt`); no path outside the record directory is touched. I merged
this tip into the review branch (merge commit `0aab98896`) before adding this section.

**Static checks.**
- `bash -n commands.sh` — OK.
- `python3 -m py_compile analysis.py render_tables.py` — OK.
- Synthetic test of the new replicate branch: a campaign with `success=false,
  failure_class=invalid_config`, `success=false, failure_class=oom`, a harness
  `runtime_error`, and a control-plane null-category record gives `invalid_config=1`,
  `runtime_error=2`, `other_failed=1`, `replicate_records=3`; the branch counts replicate
  failures and maps an unknown failure class to `runtime_error`.

**Re-run with `--max-chunk 17`.** I ran the committed `analysis.py` on Ada with
`--max-chunk 17` (same `--runs-root`, `--chunks-tsv`, `--driver-log`), writing only `/tmp`.
It reproduces the new `captures/analysis.json` on all substantive fields: `max_chunk=17`,
`total_replicate_records=1,368`, 6,048 charged / 622 invalid / 10 runtime / 632 failures /
10.449735 %, P1 11.783989 %, P2 12.225098 %, P3 10.449735 %. Chunk 18 is
`finalized=false`, `charged_runs=null`, so it is excluded even though its `summary.json` now
exists and the live `driver.log` records `chunk_rc=0` at 05:33:06. The 17/49 tables are
unchanged.

**Hash checks after the minor commit.**
- `captures/deliverable_sha256.txt`: 11/11 entries OK.
- All 17 finalized chunk-level `SHA256SUMS`: 17/17 manifests verify, 17,702 entries,
  0 FAILED.
- `captures/inputs_sha256.txt`: 358/359 OK, 1 FAILED — only the live `driver.log` entry
  (`3a5c3c05…` in the manifest, `a7be4e6e…` now). The live log advanced when chunk 18
  finished (rc at 05:33:06) and chunk 19 started; the 17 chunk inputs
  (launch/chunk/summary/runs.jsonl) still verify. The new `captures/analysis.json` records
  `driver_log_sha256=a7be4e6e…` and `generated_utc=05:35:30`, while `inputs_sha256.txt`
  and the `RECORD.md` evidence table list the snapshot `3a5c3c05…`; see M5.

**M1–M4 resolution.**
- M1 fixed: `RECORD.md` now names the 397 control-plane skips and states they are outside the
  charged denominator.
- M2 fixed: `analysis.py` branches on `success` for the replicate schema; `RECORD.md` states
  1,368/1,368 replicate records are true and the zero is established on that field. The
  synthetic test above confirms the branch.
- M3 fixed: `captures/tables.md` now lists the four pending climate chunks (A2, EGATE, FIXR3,
  LADDER).
- M4 fixed: `RECORD.md` names `origin/coord/coordinator` `d919f20f0` in the threshold-sheet
  row; the hash `dec26e8b…` still matches there.

**M5 — snapshot `driver.log` entry no longer verifies (minor, provenance; no numeric
impact).** `captures/inputs_sha256.txt` is the 05:22 snapshot manifest and still lists
`driver.log` at `3a5c3c05…`; the live file is now `a7be4e6e…` (chunk 18 rc at 05:33:06,
chunk 19 started). The 17 chunk inputs and `chunks.tsv` still verify, all 17 chunk-level
`SHA256SUMS` verify, and the 17-chunk totals are unaffected. The new
`captures/analysis.json` was generated at 05:35:30 with `driver_log_sha256=a7be4e6e…`, so the
capture's `driver_log_sha256` and the `RECORD.md`/manifest `driver.log` hash no longer agree.
The record should either freeze the snapshot
`driver.log` and hash that copy, or state that the `driver.log` entry is snapshot-time and
that the capture's `driver_log_sha256` is the later live log.

**Verdict after minors: ACCEPTED WITH MINORS (unchanged).** The minor commit fixes M1–M4 and
does not change any of the 17-chunk numbers, tables, projections, break-even or the no-STOP
conclusion. M5 is a provenance note on the live `driver.log` only.
