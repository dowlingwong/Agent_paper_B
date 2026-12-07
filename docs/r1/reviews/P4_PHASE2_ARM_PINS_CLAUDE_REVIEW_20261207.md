# Independent tier-E review (Claude): P.4 phase 2 A5 arm pins and freeze-decision draft

**Task.** `local/20261207-03` (card on `coord/coordinator`, including the 7 Dec 23:30 coordinator
correction). **Reviewed commit.** `3b801b5019995fe58da2b8599f9dd755627116ae` on
`local-20261207-03-p4-arm-pins` (branch tip `b3e57041`, which adds a separate Codex review I did not rely on).
**Published base.** `f2d018fff83039b6b3decc55ffd03cb4358ad92b` (an ancestor of the reviewed commit and of `origin/main`).
**Method.** Fresh clone, committed bytes only. I did not access the host, open sealed payloads, read labels, or
read any test or evaluation value. I used my own verifier, which recomputes every binding from the committed
exports and seals, and ran the published consumer functions (`r1/c3/arms_freeze.py`, `r1/c3/d3/learned.py`) on the
entries wherever they need no host artifact.

## Summary

The 22 pin entries are correct. Every hash traces to a committed export or seal, the corrected hash mapping is
applied in all 22 entries, the published `a5_pin_binding` resolves every entry, and the primary entry binds the
ratified `attempt-02` cell. The scope text agrees with the PLAN rows and the signed P.4 note and claims no new
authority. One planning-critical omission remains. The draft does not say that every A5-family entry of the
arms-frozen record also needs a `predictions` file covering every gate-source proposal, test split included. No
P.4 step produced those files, and no predict-only path exists on `main` (MINOR-1). Without them the record cannot
be written. The record checker refuses an arm without a predictions pin, so this gap cannot lead to a wrong
freeze.

## What I verified

1. **Package integrity.** `shasum -a 256 -c MANIFEST.sha256` passes 23/23 in a fresh clone, and the manifest
   covers every package file except itself. All 24 package files are tracked and none matches an ignore rule. All
   92 distinct files the pins cite under `sources` are tracked, and every cited sha256 matches its committed bytes.
   The ignored files in the cited export and learning directories (`drivers/scope-test.out`,
   `captures/learning.log`) are force-added and committed, but no pin cites them.
2. **Roster and selection (22 pins).** The pins hold four full-population pins and 18 fold pins (7 `node:` folds
   plus the 2 `suite:` folds, one A5 pin and one companion pin each). Each pin's `(arm, variant)` equals that fold's
   `selection.json` `best_by_arm[arm]`. The roles match `primary_kev`: `primary_A5` in `full` and `fold_A5` in each
   fold use `primary_kev`, while `full_secondary` and `fold_companion` use the other entries. Every fold's
   `best_by_arm` entry has a pin. `attempt`, `lr`, `seed` (0 throughout, as ARMS-A5CKPT A requires),
   `best_tree_sha256` and `data_sha256` equal the selection candidate in all 22 pins. The roster table and links in
   `ARMS_FREEZE_DRAFT.md` (21 links plus `[primary]`) agree with the pin files.
3. **Hash mapping (the 23:30 correction).** In all 22 pins:
   - `best_manifest` is `{"name": "manifest.json", "sha256": <selection checkpoint_sha256>}`. It equals the grid
     seal's entry for `<run_dir>/stage_s/best/manifest.json` and never equals `data_sha256`.
   - `data_sha256` equals `manifest_sha256` in both the run receipt (`build/run/build-<fold>-<variant>.json`) and the
     launcher receipt (`build/launcher/<fold>/<variant>/build-receipt.json`). It also equals the calibration
     output's `data_sha256`. Per `p4_phase2.py` L439 this is sha256(`sft_data.json`), the same quantity as v2's
     `data_sft_data_sha256`.
   - `bind_a5` (`learned.py` L131) hashes `checkpoint/manifest.json` against `run["best_manifest"]["sha256"]`. The
     entries therefore carry the right value for the D.3b binder.
4. **Checkpoint trees.** For every pin I recomputed `best_tree_sha256` from the grid seal
   (`SEAL_MANIFEST.sha256`, 8,851 unique paths, sha256 `e702c1a2…65a3`). I took the seal entries under
   `<run_dir>/stage_s/best/` and hashed them with `arms_freeze.tree_sha256`'s formula (sorted
   `<relpath>\0<sha>\n`). All 22 match. `best_json_sha256` and `sft_report_sha256` match the seal entries for
   `stage_s/best.json` and `stage_s/sft_report.json`.
5. **Temperatures.** `temperature_sha256` equals the sha256 of the exported `calibrated/temperature.json`, the
   seal entry, and the calibrated `complete.json`'s `temperature_sha256`. The `complete.json` also matches its seal
   entry and binds the same `best_tree_sha256`. Each `temperature.json` has `mode: temperature` and binds the same
   `checkpoint_sha256`, `data_sha256`, `selection_sha256` (the fold's exported selection) and
   `source_predictions_sha256` (the candidate's `prediction_sha256`). `temperature_path` equals
   `<run_dir>/calibrated/temperature.json`.
6. **Seals and launch.** `grid_seal_sha256 = e702c1a2…` and `learning_seal_sha256 = 0288f5e5…` match the committed
   seal files. `spec_sha256 184cf414…` and `note_sha256 a86a3398…` match the committed spec and signed note.
   `project_signed_launch_commit 4b79adc3`, `paper_commit a951e25c` (it equals the build receipts'
   `guard.paper_commit`) and `published_main b9a8c612` are on `origin/main`. `launch` equals each pin's calibrated
   `complete.json` `launch` block.
7. **Primary entry (`full/kev-4b.json`).** It binds `full/pooled/kev-4b-lr0.0001-s0/attempt-02` with
   `retry_disposition: R1-P4-PHASE2-RETRY-A`. That cell is one of the seven `full/pooled/kev-4b` `attempt-02` dirs
   in `seal/grid_attempt_dirs.txt`. Its `attempt-01` is preserved in the seal as a STOP tree: lease files only, no
   `complete.json`. The temperature (1.0393 on 371 non-inert rows) is fitted on the ratified attempt. The other 21
   pins are `attempt-01` with `retry_disposition: null`. The `full/kev-0.8b` secondary is one of the two
   pre-relaunch cells (`c5d50921…`), which the grid records review already accepted.
8. **Host config and staged weights.** `host_config_sha256 bb0c7251…` is the committed
   `r1/scripts/configs/trackp_ada_v1.json`. Its bytes are identical at `a951e25c`, `b9a8c612` and the base. Each
   pin's `base` equals `host["bases"][arm]` on every key it carries. `staged_weights_sha256` equals the
   `registry.yaml` (`e60cdb28…`, also unchanged since `a951e25c`) file pins for the arm's adapter and base models.
   For corroboration, it also equals `model_files` in all 72 committed learning-cell `complete.json` (one distinct
   set per model) and in the two committed grid `complete.json` captures (`full/pooled/kev-{0.8b,4b}-lr1e-05-s0`).
   One of those captures is the selected `full/kev-0.8b` fit itself.
9. **Consumer checks run on the entries.**
   - For each pin I built the A5-family record entry the runbook prescribes and passed it through
     `arms_freeze._pin`. The entry held `p4_arm_pin` (the committed file and its sha256), `checkpoint`
     (`<run_dir>/stage_s/best`, `best_tree_sha256`) and `calibration` (`temperature_path`, `temperature_sha256`).
   - `arms_freeze.a5_pin_binding(entry, root)` returned exactly the pin's grid run for all 22. A changed temperature
     raised `ArmsFreezeError` in all 22 negative controls.
   - I ran `bind_a5`'s checks that need no host bytes on all 22 pins: host-config sha256, `base` against
     `host["bases"][arm]`, a unique registry match on `(base_repo, base_revision)`, the required
     `config.json`/`tokenizer.json`/`tokenizer_config.json` pins, and staged base digests equal to the registry
     pins. All passed.
   - Only the prefix of `schema: trackp_p4_arm_pin/v3` is checked, and every field the consumers read is present
     (see NIT-1).
10. **Freeze identifiers.** `freeze_arm` is `A5` for the primary and `A5-<arm>` for the full secondaries, as in the
    runbook's `secondary_arms` example and the checker tests. Fold A5s are `A5@lono:<node>` and
    `A5@loso:<suite>`, matching `arms_freeze.fold_plan`. The seven `lono` folds equal the seven T0 primary nodes,
    with `openml_wdbc` excluded per R1-S2C3B-WDBC. The two `loso` folds equal the suites left in T1 after
    R1-G5-NODE8-EXCLUDED. Companion pins have `freeze_arm: null` and are not record arms.
11. **Scope text against the PLAN rows and the signed note.**
    - **Qwen controls.** Both read primarily through the fresh LayerNorm plus linear head, and the bin-token
      readout is a secondary row. This matches R1-CONTROL-READOUT. `head_form` is `linear12` for the Qwen pins
      and `softmax12` for the Kev pins (launcher L237).
    - **A5 readout.** A5 is read on the native readout used for selection, descriptively, as R1-CONTROL-READOUT
      says.
    - **Secondary arms.** The other Kev base and both Qwen controls are secondaries under R1-ARMS-DECISIONS
      ARMS-SECONDARY A. The draft says it covers only the P.4 portion, so leaving out A4 and TabPFN is correct.
    - **Fold A5s.** These match ARMS-A5FOLD A and R1-FOLD-DECISIONS (fold arms selected on the fold's dev
      instances).
    - **`suite:autoresearch` STOP.** It is recorded under R1-BX-D8-CONFIRM-V31, and the two computable suite folds
      are kept. The signed note (L40–41) says the same.
    - **Learning curves.** They stay a secondary development diagnostic.
    - **Authority.** The draft says it is a draft for coordinator assembly. It keeps the existing read and launch
      boundaries in force and leaves the test/evaluation release, the proof checks with the single gate read, and
      the D.3b smoke and launch to separate decisions. It creates no PLAN row and claims no signature.
    - **Card link.** The cited card commit `e20ffa80` is on `coord/coordinator` and contains the correction.

I also ran `r1/tests/test_c3_arms_freeze.py` locally: 50 passed. The 3 failures and 3 errors come only from
`lightgbm` missing in my environment and are unrelated to the pins. `test_d3_learned.py` needs the external
harness checkout and was not run.

## Findings

### BLOCKING

None.

### MAJOR

None against the pin package. MINOR-1 is the planning-critical item.

### MINOR

**MINOR-1. The draft understates what the arms-frozen record still needs: A5-family `predictions` (and the
`preselect` records).**
- **Where the requirement comes from.**
  - `arms_freeze.ARM_FIELDS` requires `predictions` (and `preselect`, `code_commit`) for every arm, and
    `check(..., artefact_root=…)` rehashes `predictions` along with the checkpoint, calibration and pin.
  - Runbook II-P5 and `A5_T1_PROMPT_20261123.md` §8–§9 require each A5-family predictions file to cover every
    non-no-op sweep-2 and G.5 proposal, test included, at the frozen temperature. Main and secondary arms cover
    every proposal; fold arms cover their held-out nodes' rows. `missing_for_gate` must be empty.
- **What exists today.**
  - §9 step 4 of that report says this "needs the not-yet-drafted evidence-phase predict-only path".
  - No such path exists on `main` at the base.
  - The P.4 phase-2 launcher writes dev (`pred_val_logits`) predictions only (`p4_phase2_launch.py` L397–404,
    L508–528).
  - The launch handoff keeps proposal-level predictions on the data host.
- **The gap in the draft.**
  - "Bindings and next decision" says that once the package verifies, "the coordinator can then prepare the full
    arms-frozen record". The list of things to assemble names "other arms, constants and amendment bindings".
  - It omits the A5-family predictions, which need a reviewed predict-only path and a host GPU inference job for 13
    record arms (A5, three secondaries, nine fold A5s). Whoever cards that job must decide whether the signed P.4
    note covers it.
  - It also omits the PRE-SELECT `preselect` records (`choice` plus dev values per candidate). These can be derived
    from the committed `selection.json` files.
- **Why it matters.** The gap fails safe, since the checker refuses an arm without a predictions pin. It is
  still the largest remaining dependency before the R1-ARMS-FREEZE-CUTOFF (20 Dec).
- **Fix.** Add one paragraph to the draft's next-decision section naming these dependencies.

**MINOR-2. `launch.published_main` is the calibration step's value, not the launch's.**
- **Where the value comes from.** Every pin carries `published_main b9a8c612…`, copied from the calibrated
  `complete.json`.
- **Records that disagree.**
  - The launch record (`LAUNCH.md` L40) and all 20 build receipts carry `bb65b23d…`, the published main that
    `authorize` read.
  - The committed grid `complete.json` of the selected `full/kev-0.8b` fit also carries `bb65b23d…`.
  - `GRID_FINAL.md` L26 gives three values across the grid's fit cells.
- **Effect.** No consumer reads this field, so the binding is unaffected. Under the key `launch`, though, it
  disagrees with the launch record.
- **Fix.** Either rename the field (for example `calibration_published_main`) or record the build/launch value and
  the calibration value separately.

**MINOR-3. The timing of the bin-token artifact binding is left open.**
- **What the draft says.** The bin-token row "remains unpopulated in this package" and is "subject to a reviewed
  artifact binding and the applicable post-freeze release". This agrees with R1-CONTROL-READOUT and the signed note
  ("recorded separately when the arms are frozen").
- **What it leaves open.** The draft does not say whether the bin-token artifact is bound in the arms-frozen
  record or after it.
- **Fix.** So that the secondary row cannot be specified after test values are visible, state that its identity is
  fixed at or before the arms-frozen record. The identity is the code commit, the source checkpoint (the frozen
  Qwen pins or the base models) and the readout definition. The draft may instead state explicitly that it is a
  deterministic function of the frozen Qwen pins and a named code commit.

### NIT

- **NIT-1.** `trackp_p4_arm_pin/v3` is defined only by these files. `p4_phase1.PIN_SCHEMA` and runbook II-P5 still
  say `v2`. v3 drops `data_sft_data_sha256` (now `data_sha256`, same quantity), `micro_batch`,
  `mean_best_val_rps`, `learning_curve` and `label`, and it adds `fold`, `variant`, `role`, `freeze_arm`, `sources`
  and the seal hashes. Both consumers check only the prefix and read fields that are present. A short field list in
  the draft, or a note in the runbook, would prevent a later reader from expecting the v2 fields.
- **NIT-2.** The Qwen pins omit `adapter_repo` and `adapter_revision`, while the learning receipts record them as
  `null`. This is harmless: `bind_a5` compares only the keys present, and only `A5` (Kev) goes through it.
- **NIT-3.** For the Qwen pins, `head_form` comes from the launcher rule, not from committed per-run evidence. The
  sealed `stage_s/best/manifest.json` carries it, and `bind_a5` reads it on the host.
- **NIT-4.** "D.3b proceeds under either gate verdict" would read better as "D.3b may proceed under either gate
  verdict once its smoke and launch authorization are in place" (R1-D3B-UNCONDITIONAL).
- **NIT-5.** "Record the `suite:autoresearch` STOP … Retain the computable MLAgentBench and MLGym suite folds" could
  say that the retained `loso` folds are the descriptive fold arms `fold_plan` requires. Under R1-BX-D8-CONFIRM-V31
  the preregistered leave-one-suite-out report itself still STOPs.

## Open items (committed evidence vs host verification)

The host-config and staged-weight digests are **committed evidence, not placeholders**. The config and registry
files are committed and unchanged since the signed caller. The digests are corroborated by 72 learning receipts and
two grid receipts. The following still need host verification or new work before the arms-frozen record can be
written and checked:

1. **A5-family predictions (MINOR-1).** This needs a reviewed predict-only path, then host inference on every
   sweep-2 and G.5 proposal at the frozen temperatures, with `missing_for_gate == []`. Fold arms cover their
   held-out nodes. Any authorization this needs must be decided when the job is carded.
2. **Record fields not in the pins.**
   - `preselect`, derivable from the committed `selection.json`.
   - `code_commit`, on `main`.
   - `p4_arm_pin.path` relative to the artefact root. The committed pin files must be placed under `$A` with
     unchanged bytes.
3. **Host checks of the private trees.**
   - `arms_freeze.check(..., artefact_root=$A)` rehashes each `stage_s/best` tree, `temperature.json`, predictions
     file and pin.
   - `bind_a5` checks for the primary: `manifest.json` `family == kev`, `pointer_temperature == 1.0`, `head_form`,
     and the `adapter/adapter_model.safetensors` and `heads.safetensors` entries. The staged base directory's file
     set must equal the registry pins, the staged bytes must hash to them, and the host config must be the
     committed file.
4. **Data-directory check for each A5-family entry.** Runbook / A5_T1 §8: `sft_data.json` (sha256 =
   `data_sha256`) carries the `t1` record with `trackp_prompt_t1/1`, `g5_t1_features/1` and the chosen
   `diff_shown`.
5. **Remaining parts of the record.** The rest of the arms-frozen record (A3, A1/A2 constants, post-freeze
   amendment bindings) and its independent check. After that, the separate author decision on test and evaluation
   release that binds the exact freeze SHA, and the D.3b same-job smoke plus its own launch note.

FINAL VERDICT: ACCEPTED WITH MINORS @ 3b801b5019995fe58da2b8599f9dd755627116ae
