# Independent Tier E review of the P.4 phase-2 data path

## Initial review

**Tier E review: `local/20261130-17`**

Code-Commit: `e3986a95c71c6a77565449b1a350c31f1c7fd414`

**Verdict: NOT ACCEPTED**

I reviewed the supplied diff against the card and the phase-2 draft, and read the reused source: `release`, `arms_freeze`, `gate_input_builder`, `sft_data`, `serialize_t1`, `p4_phase1`, `dataset`, `metrics`, `losses`, `trainer` and `run.guard_rows`. I did not edit, launch, use credentials or open any labels. My attempt to run only the new test file was denied, so I have not seen these tests pass. The full suite is separate, as you said.

### What holds up
- **Authorization order.** The build path reads the spec, then checks the live-fetched authority and D8, then the T1 row in published PLAN, the exact launch row and the signed note (`approved`, `phase`, `paper_commit`, `data_spec_sha256`, the G.5 receipt digest, `signed_by`), the tail amendment, the T1 release row and the v2 split amendment. Only then does it read any table or receipt. The absent-release refusal happens before any source is opened, and a test covers it.
- **Live fetch.** The second guard works as specified: it fetches published main without moving local refs, allows PLAN additions only, checks published ancestry of HEAD, byte identity of protected files and the sweep-1 label tree entry. The test covers a stale tracking ref, an allowed append, a changed authority file, a removed PLAN line, a checkout mismatch and a failed fetch.
- **Reused code is called correctly as far as I can read it.** The PRE-DUP population comes from `B.primary_dev_population` over all three sources, including sweep 1 as the key source. Twin weights use `AF.twin_weighted` on (instance, memory mode, key). Base rates use `AF.base_rates`, which is limited to the gate sources and is identical for both variants. The 1GC extra tasks are excluded under split v2.
- **G.5 tails and seeds.** `Tier1(d3_k6=False)` is correct: the G.5 note keeps K = 10 and says no K-check row exists. Sd-matched tails pass through `tails`/`nu` into `soft_target`.
- **Prompts and memory.** D7-DIFF B is enforced through `table_diff_mode`. G.5 must be history-only and T0 must keep both memory modes.
- **Per-suite report.** It has aggregate, per-suite and (suite, node, source, tier) strata with counts, missingness, equal-node RPS skill (zero-reference nodes listed and left out of the mean, same as `preselect_score`), NLL, both ECEs, PIT and the width ratio. Provenance carries fold, variant, arm, LR and seed. A calibrated report requires a prior selection. The weighted loss in `sft.py` equals `stage_s_loss` when every weight is 1.
- **Roster arithmetic is exact.** 72 + 360 + 96 = 528 jobs. Pooled rows 3,443 → 216 steps per epoch; sweep-2-only 2,850 → 179. That gives 67.7 + 332.8 + 27.0 = 427.5 GPU-h, and ×1.25 ≈ 534 (about 535). The learning-curve steps 80/160/315/625 check out. I could not check the 850/593 label counts without labels.

### Findings to fix before acceptance
1. **Major: the preflight does not run on the commit the build will use** (`p4_phase2.py:175`, runbook lines 8, 65 and 127).
   - The build reads the T1 release row from the checkout's own committed PLAN, both directly through `release.release_row("T1", …)` and through `AF.load_traindev` → `open_partition`.
   - So the build always refuses at the pre-release `CODE` that the runbook preflights. It can only run at a later commit whose PLAN already has that row.
   - The runbook says "run the same entry point after publication" and treats the pre-release preflight as the gate. Nothing requires re-running the preflight at the final launch `paper_commit`, and nothing checks that the code there matches the preflighted `CODE`.
   - Fix: re-run the preflight at the launch commit after the release row is in PLAN, or have the receipt bind the code's identity and the build check it.
2. **Major: there is no positive test of the real build path.** The card asks for tests with synthetic T1-shaped fixtures *and the published T0 sources*.
   - The tests call `_assemble` with hand-made fit rows and prompts.
   - None of these run on a successful build: `build_data`, `_table_and_receipt`, `_label_part` (`load_traindev`/`training_rows`), `_t0_inputs`/`sweep_prompts` (including the absolute sweep-2 index outside the repo), `table_prompts`, `bind_g5_tail_laws`, the release-row comparison, and the staging rename. No test uses the published T0 sources.
   - So whether the new caller works with the reusable release, table and serializer code is unproven.
3. **Medium: some refusals exit with rc 1 instead of the rc 2 STOP the guard matrix expects** (`p4_phase2.py:562`, `:196`, `:142`).
   - `P1.P4Stop` is a plain `Exception`, and `AttributeError` (for example a non-dict `counts` at `:142`) is also outside the caught exceptions. Both end in a traceback with rc 1.
   - It still fails closed, but the rc-2 cases in the guard matrix would not hold.
4. **Minor: the preflight does not cover the tail amendment.** `G5_TAILS_AMENDMENT_PATH` is not in `AUTHORITY` (`:34`), so the label-free preflight does not prove its published identity even though the card names the G.5 tails. Only the build checks it.
5. **Minor: missingness lumps two cases together.** `missing_primary_labels` (`:334`) counts within-campaign dev duplicates, which are unlabelled by design, together with divergent rows. Report them separately.
6. **Minor: two undeclared side effects.**
   - `load_training_data` (`:418`) rescales loss weights to mean 1 per data directory. That changes the effective learning rate between pooled and sweep-2-only and should be declared in the manifest or launch spec.
   - A failed build leaves a staging directory of label-derived rows at `:394`.

Findings 1–3 must be fixed and re-reviewed. Findings 4–6 can be fixed in the same pass.

## Re-check

Code-Commit: `e53dc1b5adbb5a28de36c6ad85ae5c96ba5361e6`

**Verdict: ACCEPTED** (subject to the full-suite results you're sending separately)

I read the diff from `e3986a95c` to HEAD and the code it reuses: `arms_freeze.training_rows`, `gate_input_builder.primary_dev_population`, `dataset.sweep_replay_inputs`, `sft_data.load_sft_data` and the exception classes. I did not edit anything, run tests or jobs, use credentials or open any labels. So none of the claims below rely on a test run.

### F1–F6

- **F1 (launch commit and receipt pins): fixed.**
  - `_authorize` (`p4_phase2.py:180-192`) now loads the `--preflight-receipt` file and requires its raw SHA-256 to equal `phase2_second_guard_preflight_sha256` in the signed note.
  - It also requires the receipt to show `paper_commit`, `pinned_plan_sha256` and `spec_sha256` equal to the build's values. Both `t1_release_committed` and `t1_release_published` must be true, `opened_label_files` must be 0, and `protected_sha256` must match the build's live authority dict exactly.
  - All three probes must be present, with receipt digests matching the spec.
  - The new `t1_release_committed` flag (`:129`) forces the final pass onto a commit whose own PLAN already has the T1 row. The receipt therefore cannot come from the pre-release `CODE`.
  - I checked by reading that `preflight()`'s output has every key this check needs. The bytes on stdout are the bytes that get hashed, so the pin holds if `published.json` is passed on unchanged.
  - The order still holds: the receipt check runs after the note and tail checks and before `release_row` and any table or receipt read. The flag combinations are enforced (`--preflight` refuses a receipt; the formal build requires one).
- **F2 (positive integration): fixed for the scope you set.** `test_formal_builder_end_to_end_with_synthetic_released_rows` runs the real code for:
  - receipt metadata and `SD.load_table`;
  - the new build.json ↔ sweep-index binding;
  - `g5_consumer_rows`, `table_diff_mode`, `Tier1` and `bind_g5_tail_laws`;
  - both T0 replays through `_t0_inputs` → `sweep_replay_inputs`, on synthetic T0 indices built with `D.build_from_sweep`, including the absolute sweep-2 index;
  - `AF.load_traindev`/`training_rows`;
  - both prompt replayers (`SD.sweep_prompts` for both sweeps, `serialize_t1.table_prompts` for G.5);
  - `_assemble`, and the staging rename.

  The G.5 side uses the real synthetic G.5 assembler (`A.assemble` through `g5_table`). Only publication, the release-row source, the sweep-1 FEAT-ONE attestation, the noise table, the classification and the tokenizers are substituted. The test asserts both T0 memory modes, a twin weight of 0.5, D7-DIFF B and that no `.partial` directory is left. The real published T0 sources are still exercised only by the Compute guard-matrix row, as you described.
- **F3 (STOP rc 2): fixed.** `P1.P4Stop`, a plain `Exception`, and `AttributeError` are now caught (`:605`). `release.ReleaseStop` is a `RuntimeError`, and every other refusal class I found (`ArmsFreezeError`, `BuilderError`, `SFTDataError`, `T1PromptError`, `SplitError`, `PromptTooLong`, `Phase2Error`) is a `ValueError`. All of them already exit with rc 2. `counts` is now type-checked (`:143-147`). A test covers the `P4Stop` case.
- **F4 (tail authority in the preflight): fixed.** When the tail amendment is in the checkout, its path joins the published byte-identity check and `protected_sha256` (`:114-117`). `_authorize` still compares the published copy with the committed one, and since the receipt's `protected_sha256` must match, the final pass binds the amendment digest.
- **F5 (missingness): fixed and correct.** `training_rows` sets `duplicate` and `label_kind` on every row that isn't a test row. `primary_dev_population` only returns IDs from the gate sources, and sweep2 and G.5 are in both variants, so `by_id[pid]` cannot raise `KeyError`. Divergent, unlabelled-duplicate and other counts are kept separate per node and summed per stratum, suite and aggregate.
- **F6 (side effects): fixed.**
  - The weight rescaling is recorded in the manifest as `loss_weight_normalization` and in the runbook. It is exact: `load_sft_data` returns every train row, so the mean is taken over exactly those rows.
  - Staging now goes to an explicit `<out>.partial` path. It is refused if it already exists, kept after a failure, renamed away on success, and the runbook says retries use a fresh output path.

### Other items you asked about
- **STOP vs. absent release:** when T1 isn't published, `--preflight-receipt` exits with rc 2 at the T1 authorization check, before the receipt or any source is read, and the output path is never created.
- **Both preflight modes (empty-source and full-spec):** both are reachable through the CLI.
- **Shared T0 release row:** sweep1 and sweep2 are both checked against `release_row("T0", "traindev")`.

### Low-severity notes (none block acceptance)
1. No unit test runs `preflight()` on a filled-in spec and feeds the result straight into `_authorize`. The `_authorize` test builds the authority dict by hand, and nothing covers `t1_release_committed: False`. I confirmed by reading that the keys line up, and the final-pass Compute receipt will cover this in practice.
2. The final pass is described in prose ("same command, real `$DATA_SPEC`") rather than written out as its own command block. Compute should record the exact command.
3. sweep-2 replay passes no classification. This was unchanged by the diff and already accepted in the original review. The new check that binds the table to its sweep index makes the gap smaller.
