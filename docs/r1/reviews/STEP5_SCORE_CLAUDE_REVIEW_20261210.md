# Step5 blinded dev test — score record review (Claude)

**Reviewed:** `compute-20261210-step5-score` @ `c19246993549d97f6a5fd87bd7d86e8ae2ca4798`: one commit on `origin/main`
`b6a7e461` that adds `docs/r1/reports/step5_score_20261210/`.
**Against:** the accepted producer `7d77b4de` (recheck 7, `fbfdfe3e`) and the accepted freeze `5cdb43dc…`
(review `d4c38f27`).
**Method:**
- Committed bytes only, in my scratch clone.
- I read the scorer path at `7d77b4de`: `step5_dev_blind.score`, `qwen4_pilot._safe_path`,
  `arms_freeze.load_traindev`, `release.open_partition` and `analysis_guard.require_d8_confirmation`.
- I verified the public JSON hash, ran the publication guard from `7d77b4de` on it, and compared every table
  value in `RECORD.md` with the JSON.
- I recomputed no score. I read no private score, prediction, target, label or credential, and called no
  external API.

## Verdict in brief

**Accepted, with one correction to the record:**
- The public JSON is the one recorded (`7411ced8…`). It passes the guard and is aggregate-only.
- Every number in `RECORD.md` equals the JSON.
- Suppression is applied exactly where the protocol says.
- `reference_check` and the denominators are consistent with the freeze and the Qwen4 roster.
- The record makes no interpretive claim.
- Attempt `b` is the only scoring.

**The correction.** The record says attempt `a` stopped "before any label read". At `7d77b4de` that is not
literally true. Before the D8 check fired, `score` had already **loaded and hash-verified the roster's
`train.targets.jsonl` and `dev.targets.jsonl`**. It stopped before opening the Sweep 2 fresh-seed label
partition. This does not affect §5 (below), but the record must say so.

## (1) Attempt `a` and §5

The order in `score` at `7d77b4de`, lines 1474–1512, is:
1. The freeze digest and schema are checked.
2. The code-hash equality is checked.
3. The RUN, predictions, failures and attempts bytes are checked.
4. The Qwen4 and Kev-4B bytes are checked.
5. `load_roster` runs.
6. The Qwen4 124-ID and Kev-4B 181-ID contracts are checked.
7. **`pilot.read_rows(roster/train.targets.jsonl)` and `pilot.read_rows(roster/dev.targets.jsonl)`** run, each
   bound by the manifest hash.
8. `arms_freeze.load_traindev` calls `release.traindev_labels`, which calls `release.open_partition`. That
   function calls `require_d8_confirmation()` (release.py line 827) **before** it reads `RECEIPT.json` or the
   label block.

`require_d8_confirmation` is the only D8 call on this path: `_safe_path`, `refuse_sealed`, `refuse_input_path`
and `evidence_root` do not call it. With `docs/r1/PLAN.md` absent from the sparse checkout, it raises
`STOP: R1-BX-D8-CONFIRM or gate code absent` at step 8. So attempt `a` read the roster targets (soft labels and
the decision inputs) into memory, computed nothing, printed no value, wrote no file, and never opened the Sweep 2
`label_block.traindev.jsonl`.

**§5 still holds.**
- §5 forbids changing prompt, model, decoding, roster or predictions, and forbids re-running rows, **after dev
  scores are visible**.
- Attempt `a` produced no score and displayed no value.
- The predictions were sealed by the accepted freeze, and attempt `b` re-verified them byte for byte, along with
  every other input, before its own reads.
- Attempt `b` is the first and only computation of any score. Nothing could have been tuned between the two
  attempts.

**Condition S1 (record correction).**
- Replace "stopped before any label read" with: "loaded and hash-verified the roster train/dev target files, then
  stopped at the D8 authority check in `release.open_partition` before opening the Sweep 2 label partition; no
  score was computed, displayed or written".
- Commit attempt `a`'s console or stderr capture, which should show only the STOP traceback.

## (2) Public JSON

- `shasum -c SHA256SUMS`: all 4 files OK. `step5-score-public-20261210b.json` has SHA-256
  `7411ced84ba2d349f0815c7deadb7beb040011c4382160190c9ce5fd21fbe9c5`, matching `scored.txt` and `RECORD.md`.
- `_assert_publication_guard`, taken from `7d77b4de`, passes on the committed JSON.
- **Decision values.** Only `full_181` `step5_vs_train_mean` and `step5_vs_kev-4b` publish a pooled `net_utility`.
  The reference and all three `qwen4_124` decision blocks carry counts, tables and a suppressed pooled value
  only.
- **Decision supports.** xor actual-keep supports are 35 and 21. The gain-level `c1 − c2` support is 24. All are
  at least 5.
- **RPS.** Every RPS task cell has at least 7 rows; the smallest is `openml_breast_w`, 7 in `qwen4_124`. So the
  per-scope RPS complement rule correctly suppresses nothing.
- **Content.**
  - There are no proposal IDs, start IDs, `rows_private`, `gain_z`, vectors or prompts.
  - The only appearances of `delta_label`, `sigma_node` or `prompt` are inside fixed description strings
    (`retained_gain`, `privacy`).
  - `test_or_evaluation_rows_read` is 0.
  - The freeze, predictions and failures digests equal the accepted freeze.

## (3) RECORD tables against the JSON

I checked every RPS row (12), every decision row (6, including the run and keep flips and the supports) and the
coverage table against the JSON at 6-decimal display. All are equal; there are no differences.

## (4) Reference and denominators

- **`reference_check.ok` is true.** The observed Kev-4B − mean pooled RPS is 0.002731605, against 0.002732, a
  difference of 3.95e-7 (within 1e-6).
- The reference pooled interval [0.000179, 0.005268] and the equal-task value 0.001889 [−0.000564, 0.004059]
  reproduce the accepted Exp 1 scoring record exactly.
- **`full_181`.** The reference has 181 rows. Both Step5 comparisons have 174, which equals the freeze `valid`.
  Step5 valid by task is 15/16/28/29/23/25/38, which equals the freeze.
- **`qwen4_124`.** There are 119 rows: 124 − 5 Step5 invalids inside the Qwen4-valid set (`step5_missing_by_task`
  is 2 in digits, 1 in climate and 2 in sonar). Per task, Qwen4's 13/7/16/21/15/21/31 minus those gives
  11/7/15/21/15/19/31, the published task rows. Qwen4 coverage of 124 (56 `invalid_output`, 1 `truncated`) equals
  Exp 1.
- All 21 starts remain in every comparison, and there are no single-start tasks.

## (5) Claims

`RECORD.md` states the bindings, hashes, tables, coverage and disclosures, and makes no interpretive or
scientific claim. C2 from the freeze review is met: whether reasoning tokens are included is "unknown through the
relay".

**Still open from the freeze review (C1).** The relay amendment `660bb7be` is not an ancestor of `c1924699`, nor
of `3447f499`. Merge it with the freeze and score records, so the protocol on the record line names the relay
endpoint.

## Readout for the author

Plain numbers, in the protocol §6 order. Contrasts are left minus right. For RPS, a negative difference favours
Step5. For net utility (node-noise units per edit), a positive value favours Step5. Each line gives point,
[95% interval] and rows.

**1. Primary roster, 181 dev edits.** Step5 valid on 174 (7 `invalid_output`); 21 starts; 7 tasks.

| Contrast | RPS pooled | RPS equal-task | Net utility pooled |
|---|---|---|---|
| Step5 − train mean | 0.008421 [0.004893, 0.012344], n=174 | 0.007560 [0.004306, 0.011443] | −0.019004 [−0.047815, 0.006010], n=174 |
| Step5 − Kev-4B | 0.005909 [0.001177, 0.011206], n=174 | 0.006225 [0.002317, 0.011136] | 0.016543 [−0.048212, 0.094060], n=174 |

| | Step5 vs train mean | Step5 vs Kev-4B |
|---|---|---|
| Pooled RPS, left / right | 0.030406 / 0.021985 | 0.030406 / 0.024497 |
| Run flips | 76 | 74 |
| Keep flips (both ran) | 16 | 6 |

**2. Fixed Qwen4-valid subset, 124 edits.** Step5 valid on 119 (5 missing: digits 2, climate 1, sonar 2).
Decision values are private here.

| Contrast | RPS pooled | RPS equal-task |
|---|---|---|
| Step5 − Qwen4 | 0.002264 [0.000622, 0.004055], n=119 | 0.002516 [0.000855, 0.004403] |
| Step5 − Kev-4B | 0.001985 [−0.002562, 0.006857], n=119 | 0.003589 [−0.000444, 0.008859] |
| Step5 − train mean | 0.007241 [0.004821, 0.009522], n=119 | 0.007169 [0.003896, 0.009809] |

| | Step5 vs Qwen4 | Step5 vs Kev-4B | Step5 vs train mean |
|---|---|---|---|
| Run flips | 45 | 49 | 50 |
| Keep flips | 3 | 3 | 13 |

**3. Frozen reference, 181 edits.**

| Contrast | RPS pooled | RPS equal-task | Net utility |
|---|---|---|---|
| Kev-4B − train mean | 0.002732 [0.000179, 0.005268] | 0.001889 [−0.000564, 0.004059] | private |

The reference check passes: 0.0027316 against 0.002732. The reference has 23 run flips and 24 keep flips.

**Cost:** CNY 1.340184 of a CNY 30 cap. There were 182 requests in total (181 dev + 1 smoke) and 0 retries. The
served model ID is `step-5`, as reported by the relay.

**Disclosures:**
- The 124-row subset is selected by Qwen4 validity.
- All 21 dev starts also appeared in Kev Phase 1 selection data.
- The intervals are whole-start bootstrap (2,000 draws, seed 20261206) and do not include audit-label noise.
- Whether reasoning tokens are included is unknown through the relay.

FINAL VERDICT: ACCEPTED WITH CONDITIONS — public score 7411ced8 verified (guard passes, aggregate only, all RECORD numbers equal the JSON, suppression as specified, reference_check ok 0.0027316 vs 0.002732, denominators 181/174 and 124/119 consistent with freeze and Qwen4 roster, no interpretive claim; attempt b is the single scoring); S1: correct the record — attempt a loaded and hash-verified the roster train/dev targets before stopping at the D8 check in release.open_partition (Sweep 2 label partition never opened, nothing computed or shown) and commit its stderr; freeze-review C1 (merge relay amendment 660bb7be) still open @ c19246993549d97f6a5fd87bd7d86e8ae2ca4798
