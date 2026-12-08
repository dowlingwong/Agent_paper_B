# Claude review: A5 predict-only dev-replay measurement (follow-up 2)

Task `local/20261208-01`. Branch `local-20261208-01-a5-dev-replay`, commit
`28fc6676b8540e99f67d72a58b94400353be1fd5`. Its parent is `617017c1`, which my recheck accepted with
MINOR-A (the dev-replay tolerance had never been measured) and three NITs.

Digests: runner `525c7256…`; `INPUTS.json` `42b60676…` (unchanged).

Method:
- A fresh clone, using committed bytes only.
- No host path, sealed payload, label file or credential was opened.

## Gate questions for the Ada measurement

### Q1. What the dev-only measurement reads and writes, and under what authority

It runs as two commands. The verdict differs between them.

**`prepare-dev-replay --arm <full arm>` (CPU, data host).**
- **Reads.** It reads `PLAN.md` and the phase-2 note at fetched `main` (`dev_scope`). It then reads `INPUTS.json`,
  the pin, the PRE-SELECT file, the selection and the split, each checked against its digest. Last, it reads
  the selected cell's phase-2 `full/<variant>/data/sft_data.json`, checked against `data_sha256`, and that
  directory's `rows.jsonl`.
- **The `rows.jsonl` check.** `p4_phase2._data_rows` verifies `rows_sha256`, refuses evaluation fields, and
  refuses any split other than `train`, `val` or `val_seen`.
- **What this means.** This step reads released train/dev label rows (`y`, `label_kind`) in process. It never
  reads a test row or test feature. It keeps only `val` rows and writes three fields per row: `proposal_id`,
  `prompt`, and `noop` (from `rule_noop`, which phase-2 calibration also uses). Targets are stripped.
- **Checks on the projection.**
  - The prefix is a gate source: `c3_20261121T013137Z_<mode>` or `g5.history`. I checked both against the
    committed sweep 2 index and the A3 addendum.
  - The P3 split is `dev`, IDs are unique, and the rows are in sorted proposal-ID order.
  - The ID count and membership digest equal the manifest's `counts.val` and `predup_primary_sha256`.
- **Writes.** `PHASE2_ROOT/trackp-p4-p2-a5-dev-replay-20261208/prompts/<arm>.json`, exclusive create.
- So the claim "impossible to read any label" holds for the GPU step. It does not hold for this preparation
  step, which reads released train/dev labels and discards them. It reads no test label. The PROTOCOL describes
  this accurately ("projects … strips targets").

**`predict --dev-replay-only --dev-prompts-sha256 <digest>` (GPU).**
- **Refusals.** The CLI requires a full arm and a 64-hex digest. It refuses `--replay-root` before any data
  access (tested).
- **Reads.**
  - The pinned code, inputs, pins and split.
  - Host, runtime and staged weights, with `verify_pin` on the checkpoint.
  - The projection, checked against the supplied digest and re-validated to dev-only.
  - The hash-pinned phase-2 `calibrated/predictions.json`, which holds probabilities only. Its keys must equal
    the projection's IDs.
- **Does not read.** No table, sweep 2 index or ledger, G.5 row, `rows.jsonl`, label or evaluation file.
  Reading a test proposal feature is not reachable in this mode.
- **Writes.** `…/trackp-p4-p2-a5-dev-replay-20261208/<arm>/attempt-NN/{lease-start,lease-receipt,complete}.json`.
  It writes no `predictions.json` or `qwen-bin-logits.json`. These paths are separate from the production
  `trackp-p4-p2-a5-predict-20261208-a` tree.

**Authority.**
- `dev_scope` needs no new author row. It requires all of the following:
  - the published R1-P4-PHASE2-A5-LAUNCH row with the phase-2 note SHA `a86a3398…`;
  - an approved note with `paper_commit = a951e25c` and the phase-2 run ID;
  - no T0 or T1 test-release row;
  - a clean checkout.
- **My view.** The data scope is right: only released train/dev artifacts and dev probabilities, with no new
  release. Calling it "under the phase-2 note" is too strong, however. That note binds its own launcher, run ID
  and threshold. Here the phase-2 note provides provenance, and the authority is the train/dev release scope plus
  the coordinator's Compute card. The PROTOCOL says this correctly: "provenance … outside the signed evidence
  grid … The coordinator's Compute card must bind the reviewed executable, scope and admission."

### Q2. Batching and collation match phase 2

- **Phase 2.** `run_stage_s` scored `val_prompts` in `rows.jsonl` order through `sft.predict_logits(model, …)`
  (default `batch_size=16`) after `model.load(best)`. `build_sft_data` writes rows sorted by `proposal_id`, so
  phase-2 dev batches are the sorted primary-dev IDs in chunks of 16, rule-inert rows included.
- **This branch.** `score_in_order` scores `sorted(dev_ids)` first, in chunks of 16, rule-inert dev prompts
  included. It then scores the remaining prompts separately.
  - Kev uses `sft.predict_logits(..., batch_size=16)`.
  - Qwen uses `model.forward(batch, return_state=True)` per chunk of 16. `return_state` only adds the
    returned state and does not change the computation.
- **Same code.** The forward, padding (right-pad with an attention mask), dtype and attention are the same
  `model.py`. `verify_inference_code` now byte-checks 17 modules against `a951e25c`. I ran it here and it passes.
- **ID set.** In measurement mode the projection IDs must equal the calibrated reference keys. In the
  production run `dev_ids` is exactly that reference key set. Rule-inert rows get their point mass after
  calibration, as in `calibrate`.
- **Remaining differences.** The process is fresh (strict load from disk instead of the post-training object
  reloaded from the same `best/`), and the card or driver may differ. No global determinism or TF32 flag was set
  in phase 2. So I expect a bit-identical result or bf16-level noise.

**Q1 and Q2 pass. The four-arm dev-only measurement may run now,** with the conditions in "Command for Compute"
below.

## Other checks

- **0.001 STOP.** It is retained. In production the tolerance comes from the signed note
  (`dev_replay_tolerance`). It must satisfy 0 < t ≤ 0.001, and the placeholder refuses. In measurement mode the
  runner writes `complete.json` with `max_abs_error` and `within_ceiling`, and it exits STOP if the error is
  above 0.001. The draft note requires a tolerance strictly above the measured maximum, at or below 0.001, with
  the measured maximum, the margin and the measurement manifest digest stated before signature.
- **NIT-1 (identity list): fixed.** `r1/c3/train/metrics.py` and `r1/c3/arms.py` are added.
- **NIT-2 (attempt 2 after output): fixed.** Attempt 2 is refused if attempt-01 holds `predictions.json` or
  `complete.json` (tested).
- **NIT-3 (checkpoint-verification tests): fixed.** `verify_pin` refusals are tested for a missing tree, a
  changed tree, and a changed manifest/file digest.
- **Production path.** It is otherwise unchanged: author-row gate, A3 counts, Qwen native logits for
  non-inert rows, attempt rules.
- **No label path in the production run.** The production run still reads no label.
- **Manifests.** The package manifest passes 15/15 and the pin manifest 23/23. `git diff --check` is clean.
- **Tests.**
  - `test_trackp_p4_predict_only.py`: 16 passed, 1 skipped. The skip is the Qwen batch test, because `torch`
    is absent here.
  - The arms-freeze and phase-2 launch tests show the same lightgbm failure and error IDs and the same torch
    skips as on base.

## Findings

### BLOCKING

None.

### MAJOR

None.

### MINOR

**MINOR-1. Keep the tolerance margin robust to a different card. Compare the prompt digests.**
- **Margin.** The measurement uses one process and card per arm. The signed tolerance then governs a later run,
  possibly on another card. A dev-check STOP in production has no retry. If the measured maximum is 0 or around
  1e-7, a tolerance of a few times that could fail on a different card. Use, for example,
  tolerance = min(0.001, max(10 × measured, 1e-4)), and state it.
- **Prompt digests.** Both modes record `dev_replay.dev_prompt_sha256` over the same sorted dev IDs. The
  measurement uses phase-2's own prompts; production uses the replayed prompts. The coordinator should require
  the two digests to be equal at freeze assembly. That makes prompt identity a recorded check, not only an
  inference from byte-identical code.

**MINOR-2. Bind the projection digest in the measurement report.** `--dev-prompts-sha256` is supplied by the
operator from the `prepare` output, and no committed document pins it. Compute should publish each arm's
`dev_prompts_sha256` from `prepare` together with the measurement receipt digest. The note's "measurement
manifest SHA-256" should cover both.

### NIT

1. `dev_scope` does not require the engineering checkout to be on `main`. Compute should use a clean
   checkout of exactly `28fc6676` (or its reviewed merge).
2. `inputs_sha256` in measurement mode is the file's own hash, which is trivially true. It is harmless, because
   `INPUTS.json` is also committed in the checked-out tree.

## Command for Compute (after the Compute card)

`CODE` is a clean checkout of `28fc6676b8540e99f67d72a58b94400353be1fd5`. `ASSETS` and `AR_HARNESS_ROOT` are
as for phase 2. Run once for each `ARM` in `A5`, `A5-kev-0.8b`, `A5-qwen3.5-0.8b-base`, `A5-qwen3.5-4b-base`:

```bash
PY=/data1/zli538/paperb_p4_20261127/venv/bin/python
ENTRY="$CODE/r1/scripts/htcondor/trackp_p4/p4_predict_only.py"
export AR_HARNESS_ROOT HF_HOME="$ASSETS/hf" HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
"$PY" -IB "$ENTRY" prepare-dev-replay --arm "$ARM"      # prints {"arm":…, "dev_prompts_sha256": …}
DEV_PROMPTS_SHA256=<dev_prompts_sha256 printed above>
CUDA_VISIBLE_DEVICES="$GPU_UUID" "$PY" -IB "$ENTRY" predict --arm "$ARM" --attempt 1 \
  --assets "$ASSETS" --harness "$AR_HARNESS_ROOT" --dev-replay-only \
  --dev-prompts-sha256 "$DEV_PROMPTS_SHA256"
```

Publish per arm:
- `dev_prompts_sha256`, `n_compared`, `max_abs_error`, `dev_prompt_sha256`;
- the `complete.json` digest;
- held device-hours.

Nothing else is published.

FINAL VERDICT: ACCEPTED WITH MINORS @ 28fc6676b8540e99f67d72a58b94400353be1fd5
