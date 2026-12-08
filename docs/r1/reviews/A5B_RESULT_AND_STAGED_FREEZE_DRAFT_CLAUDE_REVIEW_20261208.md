# Review: A5 predict-only reissue -b result and the staged arms-freeze draft (Claude, tier E)

**Reviewer.** Claude (independent tier-E reviewer). I worked from committed bytes only, in a fresh scratch clone of
`dowlingwong/Agent_paper_B` with all branches fetched. I opened no sealed payload, label, evaluation value, private
prediction vector or credential.
**Python.** `/Users/wongdowling/anaconda3/bin/python3.11`.
**Base.** `origin/main` `04de87637c377080a5b77553ebc835851aae2a04`. This is the merge base of both deliveries.

| Delivery | Branch | Tip |
|---|---|---|
| (a) Compute A5 predict-only `-b` result | `compute-20261208-a5-predict-b-result` | `9a56fd6a9afcf53ca7c3493d21044c026fcd1cca` |
| (a) Compute report 104 | `coord/compute` | `50ee5ee924e2b12f794928d7e251c431a8d976b3` (`reports/20261208-104-a5-b-result.md`) |
| (b) Local staged arms-freeze draft | `local-20261208-03-freeze-recovered-b-draft` | `d11dbd7df9d16fa73d86281c714469f8819a1c2a` |
| (b) ancestors (all verified ancestors of `d11dbd7d`) | `…-freeze-reissue-b-binding` / `…-staged-freeze` / `…-arms-frozen-assembly` / `…-arms-freeze-review-chain` | `031ca40b` / `925b24c6` / `4a4f7159` / `c62fdb8f` |

This branch is `review-20261208-a5b-and-freeze-draft-claude`. It starts at `d11dbd7d` and merges `9a56fd6a` with
`--no-ff`. The merge was clean because (a) only adds new files under
`docs/r1/reports/a5_predict_only_b_result_20261208/`.

## Verdicts

- **(a) A5 `-b` result @ `9a56fd6a`: ACCEPTED with minors.** The 13 arms ran under run `-b` at `eba246c2`, with the
  authorize binding on published main `04de8763`. All committed digests are mutually consistent. The 169 recovery
  checks are real checks of the sealed receipts and private files. The recovery reran no arm and changed no file.
  The record discloses the deadlock honestly.
- **(b) Staged freeze draft @ `d11dbd7d`: ACCEPTED with minors** as the staged A3 + full A5-family draft. It passes
  every check that committed bytes can run. Only two things fail: the expected `amendments[0].sha256: null`
  placeholder, and the A§13 `frozen` STOP. When I simulated the A§13 freeze in a throwaway worktree, the draft passed
  the strict checker with both file checks enabled.

There are no BLOCKING or MAJOR findings.

## What I checked, and how

### (a) Compute result

1. **Committed bytes and hashes.** Every hash in the RECORD and report 104 equals a recomputed `sha256sum` of the
   committed captures:
   - `run-manifest.json` `01943d4a…`
   - `private-SHA256SUMS` `7fda54cb…`
   - `run-SHA256SUMS` `35abcc3d…`
   - `driver-hang.txt` `efc8514e…`
   - `recovery-SHA256SUMS` `7d1686dd…`
   - `seal_a5_b.py` `a8803d36…`, which is the attempt-2 script hash the record states

   `recovery-SHA256SUMS` lists the other four capture files with exactly these hashes.
2. **Authority.** The signed note on main hashes to `2a7de336…`, and its key block gives:
   - code `eba246c2`
   - inputs `1447c879…`
   - tolerance `0.0001`
   - measured max `0.0`
   - measurement manifest `b780654f…`
   - threshold `12`

   I read `binding()` in `eba246c2:r1/scripts/htcondor/trackp_p4/p4_predict_only.py`. It refuses to run unless all
   of the following hold:
   - exactly one PLAN §10 row `R1-P4-PHASE2-A5-PREDICT-ONLY-B` on published main carries the note's sha256
   - the published note bytes equal that hash
   - the checkout is clean and HEAD is the note's `code_commit`
   - run ID, scope and threshold match
   - the tolerance does not exceed the reviewed ceiling
   - no test-release row exists
   - HEAD is an ancestor of published main

   The returned authority (code, published_main, note_sha256, inputs_sha256, run_id, tolerance, threshold) is
   written into every receipt. The launch capture `authorize.json` (`e8c9515c…`, on
   `compute-20261208-a5-predict-b-launch` @ `f8616887`) has exactly these values with `published_main` `04de8763`.
   Its hash equals the `preflight/authorize.json` line in `run-SHA256SUMS`.
3. **Per-arm receipts (run-manifest).** All 13 arms PASS on each of the following:
   - authority code, note, inputs, main, run ID and tolerance all equal the signed values
   - `n_predictions` matches
   - the prediction file hash equals the receipt
   - `missing_for_gate == []`
   - `autotune_lines == 0`
   - kernel assignments equal the observed configs

   The 169 checks break down as 13×11 + 2 (Qwen bin-logits) + 4×4 (full-arm dev n, dev max, dev prompt, settings)
   + 2 (arm count, held hours) + 6 (driver log and leg rc files) = 169. The manifest has 169/169 `pass: true` and
   verdict PASS.
4. **Counts.** The counts are 4 × 6,658; LONO 684/596/600/585/610/637/684; LOSO 541/1,105. They equal `INPUTS.json`
   `n_predictions` and the bound A3 totals in `arms_t1_20261206/fit-summary.json`, arm by arm.
5. **Dev replay.** All four full arms compared 371 rows at `max_abs_error 0.0` with tolerance `0.0001`. Each
   production `dev_prompt_sha256` is `50961a5d…`, equal to each arm's `dev_prompt_sha256` in the signed measurement
   manifest (`b780654f…`). Each full arm's `kernel_settings_sha256` equals the measurement manifest's
   `settings_sha256`.
6. **Kernel source per fold arm.** The receipts give `kernel_source_arm` A5-kev-0.8b for the openml_breast_w and
   openml_sonar LONO arms and A5 for the others. This is consistent with each fold's pinned base in `INPUTS.json`:
   kev-0.8b pins for those two nodes, kev-4b elsewhere. The settings digests equal the bound
   `INPUTS.kernel_settings` digests.
7. **Attempt and no -a artifact.** `private-SHA256SUMS` covers the private root
   `…/paperb_p4_phase2_20261206/trackp-p4-p2-a5-predict-20261208-b`. Its 93 files contain only `attempt-01` for
   each of the 13 arms; there is no `attempt-02` and no run-a path. The dev reference is the sealed phase-2
   calibrated digest per arm, not a run-a output. `private-SHA256SUMS` reproduces every complete, prediction and
   bin-logit hash in the manifest (0 mismatches).
8. **Qwen bin-logits.** `741928d1…` (0.8b) and `4216c9da…` (4b), each equal to its file hash.
9. **Recovery script.** `seal_a5_b.py` reads `complete.json` and hashes files under the private and run roots. It
   writes only into a fresh recovery directory and refuses to start if that directory exists. It never opens a label
   or evaluation path and prints only digests and verdicts. It reruns nothing and alters nothing. The driver log and
   `status` hashes in the manifest (`0c370616…`, `5b740eb5…`) equal the corresponding `run-SHA256SUMS` lines.
10. **Deadlock disclosure.** The disclosure is honest and specific:
    - the hang capture shows `do_wait`/`do_wait`/`pipe_read` for the main/process-substitution/`tee` chain, with 13
      `STEP_END rc=0` and 4 `LANE_DONE`
    - the `status` file was left `RUNNING` as evidence
    - attempt 1's bookkeeping FAIL is disclosed and kept separate
    - a fix is given for future reuse
11. **Fresh-clone manifests.** All four committed SHA256 lists, the inputs manifest and the measurement manifest
    verify in the fresh clone.

### (b) Staged freeze draft

I wrote a script that cross-checks `record-draft.json` against the Compute manifest at `9a56fd6a`, `INPUTS.json`,
the committed arm pins, the P.4 phase-2 seal manifest, the build receipts and the PRE-SELECT files. It found no
errors for any of the 13 A5-family arms:

- **Predictions and receipts.**
  - `arms[*].predictions.sha256` equals Compute's `predictions_sha256`, and the paths are
    `a5-predict-only/<arm>/predictions.json`.
  - `p4_predict_only.arms[*].completion_receipt` equals Compute's `complete_sha256`.
  - `bin_logits` appears for the two Qwen arms only and matches.
  - `n_predictions` matches.
  - `code_commit` is `eba246c2` on every A5 entry.
- **Pins.** `p4_arm_pin` equals the `INPUTS.json` pin (path and sha), and the committed pin bytes hash to it.
  `pin.freeze_arm` equals the arm name.
- **Checkpoint and temperature.** Each binds exactly one pin grid run (`a5_pin_binding` logic). Primary A5 is
  attempt-02 as ratified; the other 12 are attempt-01. For each run:
  - the checkpoint path is `run_dir/stage_s/best`
  - the calibration path is the run's `temperature_path`
  - the checkpoint-tree sha recomputed from `SEAL_MANIFEST.sha256` lines equals `best_tree_sha256`
  - `best_manifest.sha256` equals the sealed `stage_s/best/manifest.json`
  - `data_sha256` equals the bound run build receipt's `manifest_sha256`
  - the committed temperature export hashes to `temperature_sha256`
- **PRE-SELECT.** The entry's `preselect` is byte-for-byte the committed PRE-SELECT file content. The file sha
  equals both `INPUTS.json` and `p4_predict_only.arms[*].preselect`.
- **Roles.** A5 is primary, the three controls are secondary, and the nine folds are fold.
- **Dev prompt equality.** Present for exactly the four full arms. Measurement digest = production digest =
  `50961a5d…`, `production_complete_sha256` equals Compute's, and `equal: true`.
- **Signed note, inputs and measurement manifest.** Hashes and paths are correct.
  `recovery_manifest = {9a56fd6a, run-manifest.json, 01943d4a…}`.
- **Scope statements.** The kernel-pin scope statement records the dev-only phase-2 reproduction and the Kev-4B
  `B=16/NB=7` and `B=3/NB=2` shapes, as the note requires ("Record this scope at freeze"). The Qwen bin-token
  definition and implementation pin `d53a5260…` are carried.
- **A3.** The ten A3 entries equal `arms_t1_20261206/entries.json` exactly; `STATIC.sha256` pins that file at
  `8c2ca995…`. `rule_arms.A1/A2.constants` is `6cb2199b…`. The fitter is `ec0c8aa5…` at `282b8574`, and the D.3
  constants are `4f5f686b…`.
- **ARMS-SECONDARY and A4.** `secondary_arms` is the three full-population A5 controls, and `decisions.ARMS-SECONDARY`
  is `R1-A4-STAGED-FREEZE`. No arm, secondary entry or stub names A4.
- **STATIC.** `STATIC.sha256` (`95cb083a…`; 22 pins + 13 PRE-SELECT + entries + 2 constants + 2 predict-only
  manifests = 40 lines) passes `sha256sum --check --strict` in the clone. `static_artefacts` pins it.
- **D.3b launch prep.** `SHA256SUMS` passes 5/5. `freeze_inputs.draft.json` A3/A5 arm bindings equal the record
  draft's except for role vocabulary (NIT N3). `a5_inputs` is `eba246c2` / `1447c879…`, and `postfreeze_amendment`
  is `current db62eb18…, frozen null`. I found no other file that pins `db62eb18` or the launch-prep `SHA256SUMS`
  hash.

**Strict checker (published `r1/c3/arms_freeze.py`, sha `2676cff8…` = A§13 `arms_freeze_sha256`).**

- As committed, `check_record` stops at `amendments entry: needs {path, sha256}`. That is the intended `null`
  placeholder.
- With the current committed amendment hash filled in and `constants_root=repo, verify_git=True,
  verify_committed=True, require_file_checks=True`, it stops only at
  `final block does not give the values the record needs for ['frozen']`. That is the expected A§13 STOP.
- In a throwaway detached worktree (not pushed) I changed only the two A§13 lines to `frozen: true` and
  `frozen_utc: 2026-12-08T16:00:00Z` and committed. Then:
  - `postfreeze_fields(...)` regenerated `rule_arms` byte-equal to the draft's.
  - The full check passed: `{'pass': True, 'constants_files_rehashed': 2, 'amendments_rehashed': 1, 'code_commits':
    [282b8574…, eba246c2…]}`.
  - Adding `artefact_root` stops at the first unstaged artefact (A3 `model.txt`), as expected off-host.
  - `render_record`/`parse_record` round-trip.
  - The `docs/r1/arms_frozen/*.md` record path passes `RECORD_PATH_RE`.
- `r1/tests/test_c3_arms_freeze.py`: 50 passed. The 3 failures and 3 errors are all `ModuleNotFoundError:
  lightgbm` on this Mac. No code changed in either delivery.

**Still host-side (cannot run on committed bytes):**

- `check.sh`'s clean-checkout and `HEAD ⊂ origin/main` gate at the published `$C2`
- STATIC copy into `ARTIFACT_ROOT`
- rehash of the 10 A3 checkpoint, calibration and prediction files
- rehash of the 13 A5 `stage_s/best` trees and `temperature.json`
- `a5_pin_binding` on the staged pins
- rehash of the 13 staged `-b` prediction files
- rehash of the 13 staged `complete.json` and 2 `qwen-bin-logits.json`, plus receipt-content checks; see M1, because
  the checker does not do these
- prediction coverage and builder validation (runbook II.2)
- rehash of the three train/dev receipts and partitions under the sweep1, sweep2 and g5 release roots
- `postfreeze-fields` and `render` on the published frozen amendment
- the record's final sha256

## Findings

### BLOCKING

None.

### MAJOR

None.

### MINOR

**M1 (b): the supplementary predict-only bindings are recorded but not machine-checked.**
`check_record` ignores the extra `p4_predict_only` block. It rehashes `arms[*].predictions` and the arm pins under
`--artefact-root`, but not the 13 completion receipts, not the two bin-logit files, and not the dev prompt equality.
The signed note requires that "a missing digest or mismatch stops assembly". README steps 3–4 state those checks
only in prose.

Add a scripted host step and keep its output with the two check outputs. For example:

```bash
"$ARMS_PYTHON" -I -c 'import json,sys; r=json.load(open(sys.argv[1])); [print(v[k]["sha256"]+"  "+v[k]["path"]) for v in r["p4_predict_only"]["arms"].values() for k in ("completion_receipt","bin_logits") if k in v]' "$WORK/record.json" > "$WORK/p4-supplementary.sha256"
(cd "$ARTIFACT_ROOT" && sha256sum --check --strict "$WORK/p4-supplementary.sha256")
```

The receipt-content fields (authority, arm, `n_predictions`, `missing_for_gate`, `autotune_lines`, dev replay) can
be checked from the staged `complete.json` with the same logic as `seal_a5_b.py`'s per-arm checks, pointed at
`ARTIFACT_ROOT/a5-predict-only/<arm>/`. Step 3 should also cite the runbook II.2 builder `_rule_layer`/coverage
command explicitly, run over both the Sweep 2 and G.5 tables, and use the fold populations for fold arms.

**M2 (b): the A§13 publication sequence in the README needs two details from runbook II-P7.**

- (i) The `frozen:` value must be exactly `true`, with the trailing parenthetical removed. The checker compares the
  stripped value to `"true"`, so `frozen: true (…)` fails.
- (ii) II-P7 says the `status:` line "should say at the freeze that the code sha256 fields are filled". Units 3–5
  stay pending, so give exact wording, for example
  `status: SIGNED (rules; A§12 settled by R1-POSTFREEZE-READS-CHOICES); units 1–2 code sha256 filled; units 3–5 pending (A§12 item 22 CONFIRM route)`.
  The checker does not read this line.

Also state:

- `frozen_utc` must use the `YYYY-MM-DDTHH:MM[:SS]Z` form, with no offset or fraction, and must be ≥
  `signed_utc 2026-11-23T23:36:56Z`.
- Every other A§13 line stays byte-identical, including `signed_utc`, both code shas and the `<pending: unit N>`
  lines.
- The edit goes to main before the Run II clone (`$C2`), because `postfreeze-fields` and `check` read the committed
  file of the checkout.

My simulation confirms that these two line edits are sufficient for the checker. The full sequence is given below.

**M3 (b): add the missing digests to the one-line author confirmation.** The draft names STATIC `95cb083a…`, A1/A2
constants `6cb2199b…`, D.3 constants `4f5f686b…`, the frozen amendment `<SHA-256>` and the -b note `2a7de336…`. The
record hash binds the rest transitively, but the author should also see:

- the recovery manifest `01943d4a…` at Compute commit `9a56fd6a`, with this review's verdict
- the predict code / inputs `eba246c2` / `1447c879…`
- the A3 entries `8c2ca995…`
- the constants fitter `ec0c8aa5…` and checker `arms_freeze.py` `2676cff8…`
- the M1 supplementary-check receipt hash

**M4 (b): the top-level `code_commit` in `record-draft.json` is stale.** The field holds `6c11a03a…`, a pre-reissue
main merge. The checker ignores it, but it predates the -b note and could be misread as "the checker commit" in the
confirmation. At render, set it to `$C2` (the published commit with the frozen amendment) or drop it.

**M5 (a): commit the attempt-1 recovery artefacts.** Attempt 1's script bytes and its manifest hash are described
but not committed. The risk is low: it wrote to its own `…T1358Z` directory, and attempt 2's manifest and private
sums show the private tree unchanged. For a complete chain, commit attempt 1's script sha256 and output manifest
sha256, or the diff from `seal_a5_b.py` (the rc-string check).

**M6 (a): merge the launch record with the result.** The launch record (`f8616887`, branch
`compute-20261208-a5-predict-b-launch`) carries the committed `authorize.json` capture. It is an ancestor of neither
main nor the result branch. Merge it together with `9a56fd6a` so that the published chain includes the authorize
evidence. I verified it by hash here.

### NIT

- **N1 (a).** The RECORD's sentence "equal to the signed measurement manifest's per-arm `dev_prompt_sha256`
  (`b780654f…`)" reads as if `b780654f` were the prompt digest; it is the manifest file's hash.
- **N2 (a).** The recovery's `driver:13_rc0` counts the substring `rc=0` anywhere in `driver.log`. It is correct
  here (13), but fragile. `kernel_assignments_match_observed` would also be true if both fields were absent. The
  code at `eba246c2` always writes both, so this is cosmetic.
- **N3 (b).** `freeze_inputs.draft.json` uses the pin role vocabulary (`primary_A5`, `full_secondary`, `fold_A5`)
  while the record uses the checker's (`primary`, `secondary`, `fold`). No code consumes the draft, and the
  difference predates this delivery.
- **N4 (b).** Runbook II-P5 still says arm pin schema `trackp_p4_arm_pin/v2`. The pins are `v3`, and the checker
  accepts the prefix.
- **N5 (b).** After the merge, the README can link the recovery manifest relatively instead of through the
  `9a56fd6a` blob URL. The README's `db62eb18` sentence goes stale once A§13 is frozen; update it in the same
  commit.

## Exact remaining steps to a published arms-frozen record

1. **Merge to main** (coordinator), with this review:
   - (a) `9a56fd6a` together with launch record `f8616887` (M6)
   - (b) the `d11dbd7d` chain

   Optionally fold in the README fixes for M1–M4 and N5 first; they are documentation only and do not touch
   `STATIC.sha256` or the record draft's bound values.
2. **Publish the A§13 freeze on main** (coordinator, under R1-POSTFREEZE-READS-CHOICES "frozen when the arms-frozen
   record pins it"). In `docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md` change only
   these lines:
   - `frozen: true`, with nothing after `true`
   - `frozen_utc: <actual UTC, YYYY-MM-DDTHH:MM:SSZ, ≥ 2026-11-23T23:36:56Z>`
   - optionally the `status:` wording from M2

   Keep `signed_utc: 2026-11-23T23:36:56Z`, `signed_by`, `amends`, `plan_row`, `constants_fitter_sha256 ec0c8aa5…`,
   `arms_freeze_sha256 2676cff8…` and the three `<pending: unit N>` lines unchanged. Then:
   - Compute `F = sha256sum` of the committed file.
   - Verify with a parse of the final block: `frozen == "true"`, `signed_utc <= frozen_utc`, and both code shas equal
     `sha256sum r1/c3/arms_constants.py` and `r1/c3/arms_freeze.py` in the checkout. Both currently equal the A§13
     values, and `arms_constants.py` is also byte-identical at fitter commit `282b8574`.
3. **Refresh the dependent digests in the same commit or the next one:**
   - in `docs/r1/proposals/d3b_launch_prep_20261208/freeze_inputs.draft.json`, set
     `postfreeze_amendment.current_sha256 = F` and `frozen_sha256 = F`
   - regenerate `d3b_launch_prep_20261208/SHA256SUMS` (5 lines) and check it with `sha256sum -c`
   - update the README's `db62eb18` sentence

   `record-draft.json` keeps `amendments[0].sha256: null`; `postfreeze-fields` fills it on the host. Nothing else in
   the repository pins `db62eb18`, and `STATIC.sha256` does not include the amendment.
4. **Run II on deepthought:**
   - Fresh clone of main at `$C2`, which contains steps 1–3.
   - Pass II-P1..P7. II-P7 now passes on `F`.
   - Stage per README steps 1–3:
     - the STATIC files
     - the A3 `arms_t1_20261206` artefacts
     - the 13 P.4 `stage_s/best` trees and `temperature.json`
     - the 13 unchanged `-b` `predictions.json` and `complete.json`, plus 2 `qwen-bin-logits.json`, from Ada
       `attempt-01` via the protected transfer path
   - Run the M1 supplementary hash and receipt-content checks and the II.2 coverage validation.
   - Run `postfreeze-fields` with the `--d3-constants` argument shown in the README.
   - Merge the fields into the record JSON; set or drop the top-level `code_commit` (M4).
   - `render` to a new `docs/r1/arms_frozen/<name>.md`.
   - Run `check.sh` with the three release roots and record the record's sha256 and both check outputs.
5. **Independent tier-E review** of the rendered record, the check outputs and the supplementary-check receipt.
6. **Author's one-line confirmation**, using the README draft extended per M3. After it, the coordinator publishes
   the record on main and fills `deployment.draft.json` `arms_frozen_sha256`. Then the D.3b same-job smoke follows
   (when carded), and finally the author's D.3b launch line. Test-label and evaluation release, and the A4
   supplementary record under R1-A4-STAGED-FREEZE, remain separate authorities.

(a) at `9a56fd6a9afcf53ca7c3493d21044c026fcd1cca`: ACCEPTED with minors (M5, M6, N1, N2).

FINAL VERDICT: ACCEPTED WITH MINORS @ d11dbd7df9d16fa73d86281c714469f8819a1c2a
