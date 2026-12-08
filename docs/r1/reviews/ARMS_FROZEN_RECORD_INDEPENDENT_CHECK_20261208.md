# Independent check: arms-frozen record, Run II (Claude, 8 December 2026)

**Object.** Branch `compute-20261208-01-arms-frozen-run2` @ `3177f02d7b7b8f071c83d3b627f6720d5329b06e`
(one commit on published `main` `0d15df339bccee37fb7d8f622904d4ee022ca755`). It adds the rendered record
`docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md`, the Run II report and captures under
`docs/r1/reports/arms_frozen_20261208/`, and the M5 recovery addendum under
`docs/r1/reports/a5_predict_only_b_result_20261208/`. It changes no code (`git diff --stat 0d15df33 3177f02d`: 13 docs
files).

**Method.** I worked in a fresh scratch clone and used only committed bytes, with
`/Users/wongdowling/anaconda3/bin/python3.11`. I opened no sealed payload, label block, private prediction vector,
bin-logit file or credential. "Host-only" below means a check that needs files that exist only on deepthought or
Ada. For those I checked the committed outputs and cross-checked them against the committed authority.

## Summary

The record is byte-for-byte reproducible from committed bytes alone, and the result is exactly `4818c70b…d178`.
I regenerated `postfreeze-fields` from the committed constants and the frozen amendment. The output is
`4f17d115…ab32`, the same bytes as on the host. I merged it into `record-draft.json` with the README's merge script,
which gave `record.json` (82,045 bytes, as on the host), and ran `arms_freeze render`. The result is identical to
the committed record (`cmp`).

The strict `arms_freeze check` passes on committed bytes for every check that does not need the artifact root or
the release roots. The A3 and A5 bindings agree with `entries.json`, the merged arm pins, the PRE-SELECT files,
the committed `-b` recovery manifest and the committed private-tree checksums.

Nothing in the record is a test label or an evaluation value. No private prediction or logit file is committed.
The D.3b binder (`r1/c3/d3/learned.py`) and the release row template (`r1/c3/release.py`) both accept the record.

I found no blocking or major issue. The two minors and four nits below concern documentation and later steps. None
of them requires a change to the record or a rerun.

## 1. Rendered record = f(draft, post-freeze fields)

| Item | Result |
|---|---|
| `sha256(docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md)` | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` (equals `captures/render-sha256.txt`, `p4-supplementary.json.record_sha256`) |
| `render_record(parse_record(file)) == file` | true (canonical form: one sorted-key JSON block, `indent=1`) |
| `postfreeze-fields` regenerated locally (`--constants-root .`, the committed `a1_a2_constants.json` and `d3_constants.json`, the committed amendment) | exit 0; output `4f17d115193b7222dba6e0f3ddaafe1c4ce790c04419ad4f922c53b13298ab32` (= host); stdout identical to `captures/postfreeze-check.json` except the `out` path |
| Draft + fields → README merge script → `render --constants-root .` | `record.json` 82,045 bytes; rendered file **byte-identical** to the committed record |

**Diff of record vs `record-draft.json` (0d15df33).** There is exactly one difference:
`amendments[0].sha256` changes from `null` to `ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51`.
Each other key is unchanged.

- `rule_arms` is identical to the draft. The draft already carried the exact `postfreeze-fields` output for the
  committed constants `6cb2199b…` and D.3 constants `4f5f686b…`. `update` replaced it with equal bytes.
- Neither the draft nor the record has a top-level `code_commit`, so the stale field in M4 of 201d6ab5 is gone.
  The per-arm `code_commit`s are the same in both: `282b8574…` for the ten A3 entries and `eba246c2…` for the
  thirteen A5-family entries.
- The host rehashes do not enter the record bytes. They are evidence only.

So the record is a pure function of the reviewed draft plus the two post-freeze fields, and those fields are a
pure function of committed files.

## 2. `arms_freeze` checks

**Run on committed bytes** (`python -m r1.c3.arms_freeze check --record … --constants-root .`, git verification on):
`pass: true`, 23 arms, `constants_files_rehashed: 2`, `amendments_rehashed: 1`, code commits `282b8574…` and
`eba246c2…`, both ancestors of `origin/main`. This covers:

- schema and required top-level fields
- preregistration `aa1a961b…`, gate `a3f7d002…` and builder `0feed789…` (equal to the preregistration block)
- split v2 `4dd46796…`, together with the split-v2 amendment check
- noise source and G.5 tail amendment `edcd696a…`
- T0 nodes (the seven C3b nodes)
- T1: 8 nodes, 96 instances (12 per node), mode `history`, `d3_k6` false
- G.1b summaries rehashed in the checkout
- label and feature table consistency, and FEAT-ONE identity
- all ten decisions cite PLAN §10 rows; ARMS-T1FEAT is `R1-T1-A5-DECISIONS` with D7-FORM A
- disclosures, `fold_arms`, `secondary_arms`, and the arm roster from `required_arms`
- per-arm roles and fields; A3 `inputs` equal `label_tables`/`feature_tables`
- `rule_arms` structure, and constants rehash with bitwise vector comparison against the committed constants
  (the A1 fitter `ec0c8aa5…` is checked at its commit `282b8574`)
- the committed-amendment check: the file is `ef35a349…`, its final A§13 block reads `frozen: true`,
  `signed_utc 2026-11-23T23:36:56Z` ≤ `frozen_utc 2026-12-08T14:36:28Z`, `constants_fitter_sha256 ec0c8aa5…` and
  `arms_freeze_sha256 2676cff8…`, and both equal the files in the checkout
- the R1-POSTFREEZE-READS row is on PLAN

The amendment at `c67cbd9d` hashes to `ef35a349…`. Neither PLAN, `arms_freeze.py`, `arms_constants.py` nor the
amendment changes between `c67cbd9d` and `0d15df33`. `arms_freeze.py` is also unchanged between the A3/constants
fit commit `282b8574` and `0d15df33` (empty `git diff --stat`).

**Committed half of `check_a5.py`, also run here.** This passed:

- the recovery manifest equals the bytes at `9a56fd6a` and is an ancestor of main
- `check_authority`: the note `2a7de336…` is published and matches the R1-P4-PHASE2-A5-PREDICT-ONLY-B text; no
  test-release row is on PLAN; run id, inputs `1447c879…`, the dev-replay manifest `b780654f…` and tolerance 1e-4
  agree; `published_main 04de8763` is on main
- roster equality: record = INPUTS = recovery = 13 arms; dev-prompt roster = 4 full arms
- `verify_coverage_binding`
- per arm: the pin's single grid run equals the entry's tree and temperature, `freeze_arm` equals the arm, the
  entry's PRE-SELECT equals the committed PRE-SELECT file, `code_commit` equals the authority, the counts agree,
  and the dev-prompt equalities equal the measurement

**Host-only checks, with the committed output showing PASS for each:**

| Host-only check | Committed output |
|---|---|
| II-P2: `sha256sum --check` of the read-only Run I root `arms_t0_20261123` | `II-P2-sha256sums.txt`: 47 `OK`, 0 non-OK |
| `STATIC.sha256` under the artifact root (40 files). The repository side is verified here: 40/40 match on main, manifest `95cb083a…` | `check.sh` runs it before both checks under `set -e`; `strict-check.json` exists only if it passed |
| Artifact rehash: 23 arms × {checkpoint, calibration, predictions} + 13 `p4_arm_pin` = **82**, plus `a5_pin_binding` against the staged pins. The 13 pin files are committed and I rehashed them; `a5_pin_binding` passes against the committed pins | `strict-check.json` `pass: true`, `artefacts_rehashed: 82` |
| Train/dev release receipts and partitions for sweep1, sweep2 and g5 | `receipts_rehashed: 3` |
| Constants under `$A` (2 files) | `constants_files_rehashed: 2`. The committed copies give the same result here |
| Amendment (committed file) | `amendments_rehashed: 1`. Also reproduced here |
| `check_a5.py`, host half: the 13 `complete.json` receipts' contents (authority, `run_pin`, pin, PRE-SELECT, counts, `missing_for_gate == []`, kernel replay with `autotune_lines 0` and assignments equal to observed); the 13 `predictions.json` digests; the 2 bin-logit digests; the four dev replays (371 rows at `max_abs_error 0.0`); feature-table bytes against INPUTS; **II.2 coverage**: prediction keys equal the arm's population (combined Sweep 2 + G.5, or the held-out fold) and `gate_input_builder._rule_layer` validates; `sha256sum --check --strict` of the 15 receipt and logit files | `p4-supplementary.json` `pass: true`, 13 arms, `supplementary_files_rehashed: 15`, `record_sha256 4818c70b…`, `recovery_manifest_sha256 01943d4a…`, `supplementary_sums_sha256 46d61eac…`. `check_a5` raises on any coverage or `_rule_layer` failure, so `pass: true` means it passed for all 13 arms |

I cross-checked the host outputs against committed authority:

- `p4-supplementary.sha256` (15 lines) equals the record's completion-receipt and bin-logit pins exactly.
- Each `predictions_sha256`, `complete_sha256` and `n_predictions` in `p4-supplementary.json` equals the record.
- The 28 A5 private-file digests in the record (13 predictions, 13 receipts, 2 logits) equal the committed
  `private-SHA256SUMS` of the `-b` result.

Hashes of the committed captures (all recomputed):

- `strict-check.json` `f2db8f6d9fe8982a8219d5a5ecc79ce30046599764c92cc292547117806c89aa`
- `p4-supplementary.json` `57ea81eba7c2912d0cc1a8f80b5d9f5a9cc51077d822ab629a84566f81193857`
- `p4-supplementary.sha256` `46d61eac064c4ab1aabcbc3a6e5897021e07357eac2ea604884fa972e2827e8b`
- `postfreeze-check.json` `317dbe51d173eb20225ea7a7d4dc6872109c19269735c7f7cda075ed2b1696e4`
- `render-sha256.txt` `1a5dccaa57ab3060dcb03974a1f3566d17473510750dc937909e196aef420708`
- `checker-commit.txt` `f0bee8984f8be4fce72aa7ef7929a0e15b12e585e2ee33c0ccf6687cd3ecfa6f` (contains `0d15df33…`)
- `II-P2-sha256sums.txt` `46d0a3553640918f881c69973d64fc85e642e840d9507ed19000c168ab3700c3`

## 3. Content

### A3

The ten A3 entries are equal, field for field, to `docs/r1/reports/arms_t1_20261206/entries.json`
(`8c2ca995…`). The constants are `6cb2199b…`, the fitter `ec0c8aa5…` (code commit `282b8574`), and the settings
temperature / `mode_group`. The PRE-SELECT choices are `sweep2_only`, except `pooled` for `A3@loso:MLAgentBench`;
each is the argmax of its dev values.

### A5 family

There are 13 entries:

- A5: `kev-4b/pooled`, the pin's attempt-02 run under R1-P4-PHASE2-RETRY-A
- three full secondary arms: `A5-kev-0.8b`, `A5-qwen3.5-0.8b-base`, `A5-qwen3.5-4b-base`
- seven LONO fold arms and two LOSO fold arms

For each arm:

- The checkpoint tree and temperature equal the unique grid run of its merged P.4 pin. The pin's
  `best_manifest`, `data_sha256`, `host_config_sha256` and `staged_weights_sha256` are bound transitively through
  `p4_arm_pin.sha256`, and `bind_a5` re-checks `best_manifest` and `host_config` at launch.
- The predictions and completion digests equal `run-manifest.json` `01943d4a…` @ `9a56fd6a`.
- The counts are 4 × 6,658 for the full arms and 684/596/600/585/610/637/684/541/1,105 for the fold arms.
- The PRE-SELECT entry equals the committed PRE-SELECT file named in `STATIC.sha256`, and each choice is the
  argmax of its dev values for primary and fold arms. Each secondary arm's choice is the better pool for that
  arm's fixed base.
- The two Qwen controls carry bin-logit digests `741928d1…` and `4216c9da…`.
- The four full arms carry dev-prompt equality `50961a5d…`, with replay 371 rows at 0.0 against tolerance 1e-4.

### A4

A4 is absent from `arms` and from `secondary_arms`, which is exactly `[A5-kev-0.8b, A5-qwen3.5-0.8b-base,
A5-qwen3.5-4b-base]`. `decisions.ARMS-SECONDARY` is `R1-A4-STAGED-FREEZE`, a PLAN §10 row. TabPFN in-context
needs no row: ARMS-SECONDARY A made it conditional (A4 blocker analysis, L160).

### Scopes and reporting

- `p4_predict_only.kernel_config_scope` records the scope: only the four full-arm dev projections reproduced
  phase-2 logits; the shapes were B=16/NB=7 and B=3/NB=2; test and fold forecasts use the pinned configs.
- `qwen_bin_token_readout` records the definition, the implementation `r1/c3/train/model.py` `d53a5260…` (verified),
  and the two source arms.
- `reporting.learning_curves` reads "Secondary development diagnostic."
- `reporting.suite_autoresearch` is `STOP`, citing R1-G5-NODE8-EXCLUDED, with `computable_t1_fold_suites`
  `[MLAgentBench, MLGym]`, which matches the two LOSO folds built.

## 4. Labels and private data

The only numbers in the record are these:

- PRE-SELECT dev values: 68 for A5 and 20 for A3, computed on dev labels as PRE-SELECT A prescribes.
- `rule_arms` A1/A2 vectors: 2 × 16 nodes × 12 values. These are means of released dev soft labels, required in
  the record by A§9, and checked bitwise against the committed constants.
- LightGBM parameters, counts, the identity-check counts and the replay tolerance.

No key names a test or evaluation quantity. `label_block_sha256` values are digests only.

The branch adds no prediction, logit or label file. The M5 attempt-1 manifest
(`13185d16…`) differs from the accepted `01943d4a…` only in `recovery.checks[167]` (the `rc` literal), `utc` and
`verdict`. All per-arm digests are identical. The attempt-1 → attempt-2 script diff is exactly the two lines the
addendum states, and attempt 2 is byte-identical to the committed `seal_a5_b.py`. This closes M5 of 201d6ab5.

## 5. Consumers

- **D.3b binder.** `learned._record(path, "4818c70b…")` accepts the committed file: sha256 match, schema
  `r1_c3_arms_frozen/v1`, and it returns `arms`. `load_a3` reads `arms["A3"]`: checkpoint
  `arms_t1_20261206/a3/A3/model.txt`, calibration, and `calibration_mode` `temperature`. `bind_a5` reads
  `arms["A5"]`: the `p4_arm_pin` `full/kev-4b.json`, which carries `host_config_sha256`, `base`, `arm` and 29
  `staged_weights_sha256` entries; the checkpoint tree and the temperature; and the `a5_pin_binding` run's
  `best_manifest`. The file contents behind these paths are host-side and are verified when the binder runs.
- **Release machinery.** The path satisfies `RECORD_PATH_RE` and the `arms_path` group of
  `release.row_pattern(…, "test")`; a filled `row_text` round-trips through the pattern. `release.py` cites
  exactly one record.
- **Staged A4 supplementary record.** R1-A4-STAGED-FREEZE puts the A4 supplementary record and the binding of both
  records at the test release outside this record (see m1).

## Findings

### BLOCKING

None.

### MAJOR

None.

### MINOR

- **m1 (forward; not a defect of this record).** R1-A4-STAGED-FREEZE says that "the test release row binds the
  SHA-256 of both records". However, `release.row_pattern`/`row_text` and the test-stage path in `release.py`
  accept exactly one `arms_path`/`arms`. If A4 freezes in time, the test release needs a reviewed change to the row
  template and to the release step, together with the A4 preregistration amendment the row requires, before the
  test release row. If A4 does not freeze in time, the one-record template already fits, with the omission
  disclosed. The coordinator should track this as a pre-test-release item. It does not affect D.3b.
- **m2 (report).** Run II report row II-P2 cites the Run I T0 root (`arms_t0_20261123`, 47 OK). It does not state
  the runbook's II-P2 diff check of `arms_freeze.py` between the operative A3 code commit and `$C2`. The A3 entries
  actually frozen come from the T1 fit (`arms_t1_20261206`, code `282b8574`), and the strict check rehashed them
  (30 of the 82). I verified that `arms_freeze.py` and `arms_constants.py` are unchanged from `282b8574` to
  `0d15df33`, so there is no gap. A one-line note in the next Compute report, or on publication, would make the
  report self-contained. The record is unaffected.

### NIT

- **n1.** `strict-check.json` does not name the record's sha256 or the checker commit. Its link to `4818c70b…`
  rests on `check.sh` running both checks on one `$record` in one invocation, together with
  `p4-supplementary.json.record_sha256`. Cite the two receipts together, as the confirmation line below does.
- **n2.** The exit codes, and `render.err` being empty, are stated in the report but not captured as files. The
  existence of `strict-check.json`, written by `exec` under `set -euo pipefail` with `pass: true`, implies success.
- **n3.** The A5-family `code_commit` is the predict-only caller `eba246c2`, not the P.4 training commit that the
  runbook II.2 template names. The README declares this convention, and the training provenance is bound through
  the sha-pinned arm pin. It is consistent with 201d6ab5.
- **n4.** The run report says that the protected-host receipt `51c3566d` was "pending review". It was merged at
  `0d15df33` without a separate review. Its content is superseded by the Run II `check_a5.py` host check checked
  above, so nothing depends on it. Do not cite it as reviewed. (The role-vocabulary difference in
  `freeze_inputs.draft.json`, N3 of 201d6ab5, remains. No code consumes that draft; the A3 entries there equal
  the record.)

## What the coordinator does to publish

1. Merge `3177f02d` (or this review branch, which contains it) to `main`. `main` is at its parent `0d15df33`, so
   the merge is a fast-forward or a merge with no conflicts. The record must not be edited, and its sha256 on main
   must remain `4818c70b…d178`.
2. Put the proposed reply below to the author. **It is not yet given.**
3. After the author confirms, fill `docs/r1/proposals/d3b_launch_prep_20261208/deployment.draft.json`
   `arms_frozen_sha256 = 4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178`, regenerate its
   `SHA256SUMS`, and card the D.3b same-job smoke (Compute) and then the author's D.3b launch line.
4. Track m1, and units 3–5 of the amendment through the A§12 item 22 CONFIRM route, before any test release.

## Proposed reply (NOT yet given by the author)

> 按 R1-A4-STAGED-FREEZE 确认冻结 A3 与完整 A5 族（不含 A4）：记录 `docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md`（sha256 `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178`），检查器提交 `0d15df339bccee37fb7d8f622904d4ee022ca755`（arms_freeze.py `2676cff80a52f727d9a30576124956010d22836e08663ef76cadeb1b12c18ecd`），冻结修正案 `ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51`，A5 -b 恢复清单 `01943d4a21eb9cd82ef63c5421447b5b5736e51f02fdace7fbfc1e71c9d605a4` @ `9a56fd6a9afcf53ca7c3493d21044c026fcd1cca`，预测代码/输入 `eba246c2a8788a862f0577f4c9b5ad0622fac1a3` / `1447c8793cdbbfe8055330a2b03d3b3ed010fe4e4abbbaf382d7bff461cbe50f`，A3 entries `8c2ca995395c97935669f1faff896ceff9f6447c906551c5b54a885ff55e9eed`，常量拟合器 `ec0c8aa5b180ef6d878361ac1f9caad0560674c67fdf3c7429b048ee6251f7ef`，主机检查输出 strict-check `f2db8f6d9fe8982a8219d5a5ecc79ce30046599764c92cc292547117806c89aa`、A5 补充检查 `57ea81eba7c2912d0cc1a8f80b5d9f5a9cc51077d822ab629a84566f81193857`（校验和文件 `46d61eac064c4ab1aabcbc3a6e5897021e07357eac2ea604884fa972e2827e8b`）、postfreeze-check `317dbe51d173eb20225ea7a7d4dc6872109c19269735c7f7cda075ed2b1696e4`；测试/评估发布与 D.3b 启动各需单独授权。

FINAL VERDICT: ACCEPTED WITH MINORS @ 3177f02d7b7b8f071c83d3b627f6720d5329b06e
