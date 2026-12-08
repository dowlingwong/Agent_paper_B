# Independent Claude tier-E review: P.4 A5-family predict-only package

Task `local/20261208-01`. Branch `local-20261208-01-a5-predict-only`. Published base `5766d5a0`.
Reviewed executable commit `ee414a9bcfd1431c791097eae8dfd5ae2e51300e`. The branch tip `f7441db0` adds only the Codex
tier-E review. I formed this view independently and checked the Codex review's claims afterwards.
Runner SHA-256 `6437f021…ed26`. `INPUTS.json` SHA-256 `cad79750…778a`.

Method: a fresh clone, committed bytes only, `/Users/wongdowling/anaconda3/bin/python3.11`. I opened no sealed
payload, label file, host path or credential. I printed no label value.

## Summary

I found no label access and no binding defect. The runner opens only feature tables, Sweep 2 search-phase replay
files, the split assignment, pins, checkpoints, temperatures, staged weights and publication metadata. Inference
uses the same modules and functions as phase 2. Those modules are byte-identical between the phase-2 caller
`a951e25c` and `ee414a9b`. Calibration uses the same arithmetic on the same 11 conditional bins. The roster
equals the gate-source population and the fold held-out populations. The 13 PRE-SELECT records reproduce
independently. The pin edits are exactly the MINOR-2 rename.

The main gap is that nothing checks the output against phase 2. The package does not compare the new
predictions with the phase-2 dev predictions it should reproduce. This can be fixed without new authority, and
I list it as the first MINOR. The other MINORs concern retry mechanics, disclosure and the signature materials.

## Checks

### 1. No label access

I traced every read in `p4_predict_only.py`:

- **Publication.** `authorize`/`binding` read `PLAN.md` and the note with `git show` at the fetched `main`.
- **Inputs and pins.** `INPUTS.json`, the 13 pins and PRE-SELECT files, and the committed selection
  exports. Each read is checked against its digest.
- **Tables.** The two tables: `build.json`, `proposals.jsonl` and, for Sweep 2, `configs.json`. Each is
  hash-checked against `INPUTS.json`, which equals the phase-2 `DATA_SPEC.json`. They are Sweep 2
  `379b17ca…97d9` and G.5 `e00dcaaa…4e88`. These are the tables that the A3 entries in `arms_t1_20261206` bind.
- **Sweep 2 replay.** The Sweep 2 index `b4697c49…`. Then, for each wanted campaign only, three files:
  `sweeps/<mode>/manifest.json`, `ledgers/<inst>/root_trials.jsonl` and `roots/<inst>.json`. All three are
  checked against the published `EXTRACT.json` `82c76052…` before they are parsed. The extract has 594 entries:
  288 ledgers, 288 root records, 18 manifests. It has no audit, label or evaluation file.
- **Replay resolver.** `D.sweep_replay_inputs` reads the index, the mode manifests, the E1 noise summary
  pinned by the index, and the D8 confirmation in `PLAN.md`/`gate.py`. It globs, but does not read, the
  ledger set.
- **Split.** The P3 v2 split file. It holds instance assignments only.
- **Model.** The checkpoint `best/` tree, its `manifest.json`, the listed files and `temperature.json`.
  Then `registry.yaml` and the staged weights (`model_config`), and the HF tokenizer cache.
- **Runtime.** The host config, the env3 freeze and the tokenizer record (`assets_and_runtime`).

No path under `inputs/release`, no `label_block*`, no `evaluation_block*` and no `runs.jsonl` is named,
opened, staged or hash-probed. There are three further layers. `safe_path` refuses `r1_sealed`, label and
evaluation names, any `test` component and aliased paths. `require_feature_records` refuses label and evaluation
keys in table and ledger rows (`TABLE_VALUE_KEYS`, `EVAL_KEYS`, `EVAL_COLUMNS`). `refuse_exam` runs on ledgers
and roots. The runner needs no labels: no-op status comes from the row's `noop` field or from
`features.active_equals_incumbent`, not from `label_kind`.

**Where the test features come from.**
- **T1.** From the assembled G.5 table. The run uses no sealed reader. R1-G5-T1-TRAINDEV-SEALED-READER covered
  the assembly. R1-T1-LABELS-UNSEAL released train/dev labels only. This run reads neither the reader nor
  any partition.
- **T0.** From the Sweep 2 table, and by re-rendering prompts from the test campaigns' search ledgers.

The PROTOCOL says plainly that using test proposal features needs this signature. That is the right reading,
and slightly conservative. The A3 run (`arms_t1_20261206`, `A3.n_predictions = 6658`) already scored test rows of
the same two tables under existing rows. The new elements are GPU inference of A5 on test prompts and reading the
test campaigns' raw ledgers. See MINOR-4.

### 2. Binding and equivalence with phase-2 inference and calibration

- **Checkpoint and model.** `verify_pin` checks:
  - `best_tree_sha256` with `AF.tree_sha256`;
  - `best_manifest.sha256`, which is the checkpoint `manifest.json`;
  - every file the manifest lists, with no extra file;
  - the family, `head_form` (`softmax12` Kev, `linear12` Qwen) and the Kev pointer temperature 1.0;
  - `temperature_sha256`, with the temperature's `checkpoint_sha256`, `data_sha256`, `selection_sha256` and
    `mode`;
  - the registry digest;
  - `staged_weights_sha256` through the phase-2 `model_config`.
- **Host.** `host_config_sha256` is checked before `assets_and_runtime`. That function enforces the host
  `ucrtasl`, the account `zli538`, the venv Python 3.12.10, the env3 freeze, the clean harness `897d83c8`
  and the tokenizer record.
- **Refusals.** There is no training, selection or calibration path. The only subcommands are `authorize`
  and `predict`. Inference runs under `torch.no_grad` in eval mode. The output directory is created without
  `exist_ok`.
- **Prompts.**
  - T1 uses `serialize_t1.table_prompts` on the decoded full G.5 table, with `budget_w=20` and the pool
    tokenizers, as `p4_phase2.build_data` does.
  - T0 uses `SD.campaign_prompts` with the same `NodeContext`. The start files come from `roots/<inst>.json`,
    which is what `D._start_files(strict=True)` reads. `runs` and `memory_mode` come from the replay spec. The
    proposal-ID form is the same. Replayed features must hash-equal the table's (`features_hash`), as in
    `build_sft_data`.
  - `git diff a951e25c ee414a9b` is empty for `serialize.py`, `serialize_t1.py`, `sft_data.py`, `features.py`,
    `dataset.py`, `model.py`, `sft.py`, `trackp.py`, `registry.yaml`, `trackp_ada_v1.json`,
    `gate_input_builder.py` and `arms_freeze.py`.
- **Readout.** `trackp._build` and `model.load` are the same as in phase 2. The load is strict for heads and
  adapter, including the Qwen trainable bin-token rows. The Qwen controls use their LayerNorm+Linear `linear12`
  head. The Kev arms use the native `softmax12` readout. There are 12 bins.
- **Calibration.** The softmax of float32 logits uses the same operations as `sft._softmax`. Then
  `AF.apply_calibration` runs with all rendered rows live. No-ops get the `INERT=0` one-hot. This equals
  `p4_phase2_launch.calibrate`, which applies `apply_calibration` and then sets no-ops inert. The one difference
  is batch size: 1 here, 16 in `run_stage_s`. With bf16, the logits are therefore close but not bit-identical.
- **Schema and coverage.** The output is `{"schema": "r1_c3_arm_predictions/v1", "predictions": {id: 12 floats}}`,
  as runbook II-P5 specifies. `B._rule_layer` would accept it (finite values, sums within 1e-10).
  - Full arms cover every Sweep 2 and G.5 row, including no-ops, duplicates and divergent rows.
  - LONO arms cover their T0 node. LOSO arms cover their suite's T1 nodes.
  - The roster is the same as A3's (`fold_plan`; runbook "a fold arm covers its held-out nodes' rows only").
- **Dev replay.** None is included. See MINOR-1.

### 3. Pin edits

All 22 pin diffs are exactly one line each: `launch.published_main` becomes `launch.calibration_published_main`.
The value is unchanged (`b9a8c612…`). No other field changes. The arm-pin `MANIFEST.sha256` updates the 22 pin
digests and the `ARMS_FREEZE_DRAFT.md` digest. It still has 23 entries, and `shasum -c` passes 23/23 in a fresh
clone. All 26 digests in `INPUTS.json` (13 pins and 13 PRE-SELECT files) match. No file at the tip still cites a
superseded pin or draft digest. No code reads the renamed key: `a5_pin_binding` reads only `grid`, and the
selection files keep their own `launch` blocks.

### 4. PRE-SELECT records

I recomputed all 13 from the committed selections without the runner's code. Each choice is the highest
`score`: among the Kev candidates for A5 and the folds, within the arm for the secondaries, and A5's choice for
the Kev base it selects. `dev_values` is the full candidate→`score` map: 8 candidates in full, 4 in a fold. Each
choice equals the pin's `arm/variant`. `best_tree_sha256`, `checkpoint_sha256 = best_manifest.sha256`, `lr` and
`attempt` match the pin. A5 binds `kev-4b/pooled` attempt-02 (R1-P4-PHASE2-RETRY-A), with a Kev margin of 0.0513.
The smallest fold margin is 0.0010 (`openml_sonar`), above the 1e-9 tie band. All files are byte-identical to
`json_bytes(preselect_record(...))`.

### 5. Signature materials

The draft note has `approved: false` and `signed_by: <pending author>`. The runner refuses unless all of the
following hold:
- exactly one PLAN §10 row `R1-P4-PHASE2-A5-PREDICT-ONLY` appears in a dated author table on fetched `main`,
  with the exact cell text and the note's SHA-256;
- the published note is approved and signed;
- `code_commit` is HEAD of a clean checkout and an ancestor of `main`;
- the run ID and the threshold of 12 match;
- the scope string is exact;
- no `R1-S2-LABELS-TEST-RELEASE` or `R1-T1-LABELS-TEST-RELEASE` row exists, rechecked inside every predict
  process.

The draft is not self-authorizing. The draft row text matches the runner's regex. The note binds `INPUTS.json`
by digest. The PROTOCOL, the estimate and the stop rules are bound only through the code-commit tree; see
MINOR-6. The arithmetic of the estimate is correct: 5,760 + 1,920 proposals, 37,680 slots, 2.62–7.85 forward
hours, 4.6–11.2 held device-hours. The threshold is reporting-only under R1-NO-TIMEOUT. The stop rules are
stated: coverage, artifact mismatch, invalid vector, resource refusal. The note also states that the predictions
are frozen before release and that nothing else is released.

`ARMS_FREEZE_DRAFT` changes. MINOR-3 is addressed: `INPUTS.json` binds the bin-token definition, the `model.py`
digest `d53a5260…` (it matches the tree) and the two source arms, and the note signs `INPUTS.json` before the
arms-frozen record. The text on folds and the next steps is accurate.

### 6. Tests and manifests

- **Focused test.** `r1/tests/test_trackp_p4_predict_only.py` passes 8/8.
- **Wider tests.** With `test_c3_arms_freeze.py` and `test_trackp_p4_phase2_launch.py`, the tip gives 63 passed,
  3 failed, 3 errors and 3 skipped. Base `5766d5a0` gives 55 passed. The 3 failures and 3 errors have the same
  test IDs on both, all `ModuleNotFoundError: lightgbm`. The 3 skips are `torch`.
- **Manifests.** The package manifest passes 15/15 and the pin manifest 23/23, in a fresh clone.
  `git diff --check` is clean.
- **Coverage of the tests.** They exercise roster coverage including test IDs, single application of the
  temperature with no-ops, path and field refusals, table digests, refusal on a prompt or feature mismatch,
  draft, dirty and post-release refusal, PRE-SELECT reproduction, and extract-before-parse. `verify_pin`
  refusals, `prediction_lease` and `execute` have no committed test (NIT-4).

## Findings

### BLOCKING

None.

### MAJOR

None.

### MINOR

**MINOR-1. Nothing checks the output against phase 2.** Equivalence with the phase-2 inference that selection
and calibration evaluated rests on reading the code and on today's empty module diff. The irreversible step is
the freeze followed by test release. A silent mismatch could come from code drift if `code_commit` is a later
merge, from tokenizer or model staging, or from load behaviour. Such a mismatch would corrupt the single primary
gate read. A cheap guard needs no labels and no new authority:
- The four full arms already score every dev row.
- The committed calibration exports pin the phase-2 calibrated dev predictions: `calibrated/complete.json`
  carries `predictions_sha256`. That file holds probabilities only.
- **Fix.** Before `complete.json` is written, or as a mandatory coordinator check before the predictions are
  bound into the arms-frozen record, compare the full arm's dev-row vectors with that hash-pinned file. Use a
  stated tolerance, for example max |Δp| ≤ 1e-3 for bf16 at batch 1 versus 16. Any excess is a STOP.
- **Also.** Either have the coordinator set `code_commit` to `ee414a9b` exactly, or have the runner assert that
  the inference modules listed in §2 are byte-identical to those at `P4.CALLER`.

**MINOR-2. Retry mechanics are undefined. The likeliest failure blocks an arm for good.**
- **The mechanism.** `execute` creates `PHASE2_ROOT/<RUN_ID>/<arm>` before the lease. A refusal from the
  memory floor or the card class then raises before the lease's `try`. The directory remains, and the fixed
  `RUN_ID` makes a retry impossible without deleting evidence or changing the code, which means a new note.
- **Consequences.** That refusal writes no `lease-receipt.json`. Errors inside the lease leave no `stop` or
  `stop_class` in the receipt, unlike `fit_lease`.
- **Precedent.** Phase 2 needed the author's R1-P4-PHASE2-RETRY-A for exactly this class of STOP.
- **Fix.** Use attempt-numbered subdirectories, create them after the card checks, and record the stop class.
  Alternatively, state the retry rule in the note.

**MINOR-3. The bin-token row still needs an undefined later inference pass over test features.**
`BinTokenWrapper.forward` already computes the native bin-token logits in the same forward pass, and the runner
discards them. Writing them now for the two Qwen arms, as a separate private file whose hash goes in the receipt,
costs no GPU time. It would freeze the secondary row with the primary predictions. Otherwise, name the authority
and stage that will run that pass, and require that it run before any test release. As written, it says only
"its stage and applicable release govern".

**MINOR-4. The disclosure of what "features" means for T0 test campaigns is incomplete.** The runner reads the
raw search ledgers of the test campaigns. Each row includes that proposal's own search-seed outcome:
`val_score`/`parsed_metrics`, `delta_vs_best`.
- By the project's definitions these are not labels: labels are audit and label-seed reruns, and evaluation
  seeds 7006–7010 are separate.
- They are the source of the table features and of later rows' history.
- The runner reads them only to filter rows and to build history, never as the current row's input.
- **Fix.** The PROTOCOL should still say this plainly, cite the T0-side basis (the published Sweep 2
  EXTRACT/precondition2 and R1-S2-LABELS-TRAINDEV-RELEASE), and note the A3 precedent. The author would then be
  signing exactly that.

**MINOR-5. Coverage is self-referential. The runbook check is T0-only.**
- **Self-referential.** Coverage is the runner's own table roster. The committed A3 run on the same two tables
  gives independent per-arm counts: full 6,658; LONO 684/596/600/585/610/637/684; LOSO 541/1,105, which is
  32,674 slots against the 37,680 upper bound.
- **Fix for coverage.** Bind these counts as the expected `n_predictions`, and use them for the estimate.
- **T0-only.** Runbook II.2's command `set(P) == ids($T2)` covers Sweep 2 only. With T1 frozen, a full-arm file
  that correctly includes the G.5 IDs fails that literal check.
- **Fix for the runbook.** State the combined coverage check (Sweep 2 ∪ G.5) and flag the runbook line for
  update before Run II.

**MINOR-6. The note text carries little of the scope.** The note states the run ID, the inputs digest, the scope
string and the threshold. The 13 arms, the host (`ucrtasl`, one RTX 6000 Ada per process, the Track P venv), the
estimate of 4.6–11.2 held device-hours and the stop rules appear only in the PROTOCOL, bound through
`code_commit`. No draft of the dated-heading prose is provided; the phase-2 note had one.
- **Fix.** Add one paragraph to the note naming these items.
- **Fix.** Supply the heading prose for PLAN §10.

### NIT

1. `predictions()` hard-codes `[1.0] + [0.0] * 11` rather than using `labels.INERT`.
2. Some files are checked and then re-read by helpers rather than parsed from the checked bytes: the mode
   manifests in `sweep_sources`, and the host config in `assets_and_runtime`. This is a minor TOCTOU on the host.
3. The outputs land under the sealed phase-2 root as a new sibling run directory, and the arm names place `@`
   and `:` in directory names. Note this for any later re-verification of the phase-2 seal.
4. No committed test covers the `verify_pin` mutation refusals, `prediction_lease`, or an end-to-end `execute`
   with a tiny model.

## What the author would be authorizing

One frozen-checkpoint inference pass for each of 13 A5-family arms under run `trackp-p4-p2-a5-predict-20261208-a`:
- **Arms.**
  - The full-population arms are A5 = `kev-4b/pooled` (attempt-02), A5-kev-0.8b = `kev-0.8b/pooled`,
    A5-qwen3.5-0.8b-base = `sweep2_only`, and A5-qwen3.5-4b-base = `pooled`. Both Qwen arms use the
    LayerNorm+linear head.
  - There are seven LONO folds and two LOSO folds (MLAgentBench, MLGym).
  - Each arm uses exactly the pinned checkpoint and phase-2 temperature. There is no training, selection or
    calibration.
- **Inputs.** Features only: the Sweep 2 table `379b17ca`, a replay of the Sweep 2 campaign ledgers and roots
  pinned by `EXTRACT.json` `82c76052`, the G.5 table `e00dcaaa` and P3 split v2. This includes all test proposals.
  No label or evaluation path and no sealed reader is used.
- **Output.** Private 12-bin prediction files and receipts over every gate-source proposal: at most 37,680
  slots, about 32,674 by the A3 counts.
- **Compute.** An estimated 4.6–11.2 held device-hours, with a 12 held-device-hour reporting threshold under
  R1-NO-TIMEOUT. It is not a stop.
- **Host.** `ucrtasl`, one RTX 6000 Ada card per process, account `zli538`, the Track P venv.
- **Freeze.** The prediction files are sealed and hashed into the arms-frozen record before any T0 or T1 test
  label release. The runner refuses to run if a test-release row already exists. No label or other release is
  authorized.

FINAL VERDICT: ACCEPTED WITH MINORS @ ee414a9bcfd1431c791097eae8dfd5ae2e51300e
