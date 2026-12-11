# Compute 20261211-206 — A4 values-free count check: node sets, 6,658-ID roster and non-finite tokens pass; `metric` blocks `build-inputs`; A4 stays blocked

**for: coordinator**

**Task ID.** `compute/20261210-01` — A4 values-free support, the card section
"A4 values-free checks before the next build-inputs (review 8ba9f547)" (queue
`origin/coord/coordinator` `581fd8559`).
**Base.** `origin/main` `8df52bf7446aadaaf3541727446130242c99a650`.
**Report parent.** `origin/coord/compute` `fc4f66c0094e921160a68f87cc63c515d73b885a` (report 205).
**Deliverable branch.** `compute-20261211-round206` — this report, its capture and
`reports/SHA256SUMS-206`. No code, table, label, GPU or model was changed.

## Result (five lines)

- **The three tables are the signed tables and parse.** Sweep 1 sha256 `d0048567…` (4,999 rows),
  Sweep 2 `379b17ca…` (5,012 rows), G.5 `e00dcaaa…` (1,646 rows) — each equals its expected hash.
  No duplicate `proposal_id` within a table.
- **The population is exactly right.** Sweep 2 covers the eight T0 nodes, including
  **616 `openml_wdbc` rows**. Sweep 2 (5,012) ∪ G.5 (1,646) is **6,658 unique IDs**, intersection
  **0**, and the ID-set digest **`9ebc6139ad95c4caec847c5feeabef1ecb800e8d93e639fb102ff4439391e010`**
  equals the A5 roster digest. The eight T1 population nodes are exactly the expected eight.
- **The non-finite token counts are exact and located.** `NaN` appears only as numeric feature values:
  **780** tokens in Sweep 1 and **2,204** in Sweep 2 (per-feature counts below); **0** in G.5.
  `Infinity` is **0** in all three tables. `-Infinity` is **0** in Sweep 1/Sweep 2 and **61** in
  G.5, all as the *string* value `"-Infinity"` in field `delta_hat`, not as a numeric token.
- **A separate blocker remains after the NaN/reader fix.** `metric` is in
  `FORBIDDEN_TABLE_FIELDS` in `r1/c3/a4_run.py` (main `8df52bf7`, unchanged since `394e6102`) and
  appears in **5,012/5,012** Sweep 2 rows and **4,999/4,999** Sweep 1 rows. `build-inputs` will
  therefore STOP at the first Sweep 2 row unless the reader projects/drops `metric` before the
  forbidden-field check, or a reviewed validator change admits it. This is a code decision, not a
  scope change; **A4 Ada preflight remains blocked**.
- **No values were read.** The check read only `proposal_id`, `node`, field names, JSON numeric
  types and token counts. No feature value, `delta_hat` value, metric value, label, model, GPU or
  sealed partition was read or written; no table, label or data value was written on Ada (only the
  run's own script, meta, error log and summary files).

## Requested checks (all pass)

| Check | Observed |
|---|---|
| Sweep 2 node set = 8 T0 nodes | exactly, no missing/extra |
| Sweep 2 `openml_wdbc` rows | **616** |
| G.5 node set = 8 T1 population nodes | exactly the expected eight, no missing/extra |
| Sweep 2 ∪ G.5 | 5,012 + 1,646 = **6,658** unique, intersection **0** |
| ID-set digest vs A5 roster | **match** (`9ebc6139…`) |
| Sweep 1 nodes | 8 (the eight T0 population nodes incl. `openml_wdbc`) |
| Table hashes | all three **OK** |
| Non-finite accounting | all three tables **OK** |

Sweep 2 node counts: `digits_mlp` 684, `openml_breast_w` 596, `openml_climate` 600,
`openml_credit_approval` 585, `openml_ionosphere` 610, `openml_sonar` 637,
`openml_wdbc` **616**, `tabular_mlp` 684.

G.5 node counts: `mlab_cifar10` 202, `mlab_imdb` 202, `mlab_ogbn_arxiv` 137,
`mlgym_breakout_minatar` 237, `mlgym_cifar10` 204, `mlgym_fmnist` 240,
`mlgym_houseprice` 235, `mlgym_titanic` 189.

Sweep 1 node counts: `digits_mlp` 684, `openml_breast_w` 642, `openml_climate` 535,
`openml_credit_approval` 636, `openml_ionosphere` 514, `openml_sonar` 651,
`openml_wdbc` **653**, `tabular_mlp` 684.

## Non-finite tokens by field

| Table | `NaN` (raw) | `Infinity` | `-Infinity` | Where |
|---|---|---|---|---|
| Sweep 1 | 780 | 0 | 0 | numeric features only |
| Sweep 2 | 2,204 | 0 | 0 | numeric features only |
| G.5 | 0 | 0 | **61** | string `delta_hat` = `"-Infinity"` |

Sweep 1 numeric `NaN` by feature: `last_key_delta_z` 491, `last_key_kept` 229,
`direction` 15, `log_ratio` 15, `new_num` 15, `old_num` 15.
Sweep 2 numeric `NaN` by feature: `last_key_delta_z` 766, `last_key_kept` 478,
`direction` 240, `log_ratio` 240, `new_num` 240, `old_num` 240.

The G.5 `-Infinity` tokens are strings in `delta_hat`, not JSON numeric values. This report does
not interpret that string; it may be the T1 negative-infinity sentinel, but that is for the
coordinator to confirm. They are **reported, not parsed**: whether the A4 feature builder may
admit that string is the coordinator's call (the card says an explicit decision is needed if such
a token reaches a nullable field).

## The `metric` blocker

`r1/c3/a4_run.py` (main `8df52bf7`; byte-identical to `394e6102`) has:

```python
FORBIDDEN_TABLE_FIELDS = {
    "delta_true", "delta_audit", "delta_label", "se_label", "delta_evaluation",
    "soft", "y_eval", "y_train", "label_kind", "evaluation", "metric", "value",
}
```

`_validate_table_rows` refuses any row with a forbidden key (line 979) and the Sweep 1 repeat-key
loop does the same (line 1130). The check measured `metric` in every Sweep 2 and Sweep 1 row and
in no G.5 row. Because the check deliberately does not print the field's value, this report does
not say what `metric` contains; the code decision is whether the reader must project only the
admissible feature keys (preferred, no signed-table change) or whether the validator is amended.

As a consequence `build-inputs` will still STOP after Local's NaN/strict-JSON and eight-node fixes.
The pending Local branch `33861bf905` (`local-20261211-a4-sweep1-reader`, reviewed separately) keeps
`metric` in the same `FORBIDDEN_TABLE_FIELDS` set and its `_validate_table_rows` still tests the full
row, so that fix alone does not clear this blocker.
The values-free `build-inputs` retry should wait for that reviewed reader change.

## Evidence

| Item | Value |
|---|---|
| Ada host / account | `ucrtasl` / `zli538` |
| Run (superseding) | `/data1/zli538/a4_valuesfree_20261211b`, rc **0** |
| Run start/end (UTC) | `2026-12-11T04:25:38Z` / `2026-12-11T04:25:40Z` |
| Checker `a4_valuesfree.py` sha256 | `4a6c009ed043cb0cec1c24214989bde5456edd96ba49c745f8a8bf9b6d778cc9` |
| `summary.json` sha256 | `dbd5f2d43c70c71896b20348c4e74be2609cf778b788a9e77813c8d1ce413a5b` |
| Earlier run a (superseded) | rc **3**: its first checker counted raw `-Infinity` tokens but did not classify string occurrences, so its non-finite accounting check refused; no data harm, read-only, same tables |
| Sweep 1 table | `/data1/zli538/paperb_p4_phase2_20261206/inputs/tables/sweep1/proposals.jsonl` @ `d0048567a4bedb8618bc174b0103ba07e71194de853c883d16699dab9afcd1d5` |
| Sweep 2 table | `.../tables/sweep2/proposals.jsonl` @ `379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9` |
| G.5 table | `.../tables/g5/proposals.jsonl` @ `e00dcaaa8590fad716cee165f1cd579dd9efb7f33219e253e705794f4f334e88` |
| A5 roster digest | `9ebc6139ad95c4caec847c5feeabef1ecb800e8d93e639fb102ff4439391e010` |
| Capture | `reports/20261211-206-capture.txt` (run.meta, exit code, exact `summary.json`) |
| Capture sha256 | `9564d0932e060c8ff71fcbb715af4dd5c6c69bbbce9900defa6dca782513ed37` |

## Tests and checks

- No repository code, test, input, table, label or signed file was changed; a docs-only report
  branch has no `r1/tests` base-vs-tip suite.
- The checker script is not committed (only its sha256 `4a6c009e…` is recorded); the committed
  capture itself contains only counts, node/feature names, token labels, paths and hashes, so the "no values read" process claim
  rests on the reviewed script design plus that capture.
- Table hashes were checked inside the run against the expected signed hashes (3/3 OK).
- The non-finite accounting was checked to equal the raw token counts for each table
  (`nonfinite_accounting_ok` = true for all three).
- The superseded run a is disclosed so the rc=3 is not mistaken for a result; run b is the single
  reading.

## Review verdict

**Independent read-only review: ACCEPTED** (fresh reviewer, did not write the check; reviewed only
the committed bytes, the capture, the card and `origin/main:r1/c3/a4_run.py`; no host access and no
data read). It recomputed every total and per-node sum, verified the roster digest, verified that
`metric` is in `FORBIDDEN_TABLE_FIELDS` and that `_validate_table_rows` (line 979) and the Sweep 1
loop (line 1130) reject it, checked `SHA256SUMS-206`, and confirmed the capture leaks no value.
Non-blocking wording notes were applied: "finite" → "exact", the "nothing written on Ada" phrase
narrowed to data values, the checker-source caveat and the live-host-check caveat added, and the
pending Local `metric` note added. The verdict stands on the corrected bytes.

## What happens next

1. Local's reviewed A4 reader must project admissible feature keys (or the validator must be
   amended) so `metric` no longer trips `_validate_table_rows`; the eight-T0-node rule and the
   nullable JSON reader must land in the same reviewed `code_commit`.
2. Compute then retries the values-free `build-inputs` from that exact commit with
   `--roster-sha256 9ebc6139…`; no prediction run before the A4 authorizations.
3. No remote work is running for this task. A live check at 04:41Z (not part of the committed
   evidence) found Ada/deepthought/TASL-2/TASL-7 idle for our account; Ada GPU 7 was empty and
   the others carried other users' processes.
