# Claude review: A5 predict-only production fix and reissue B draft

Task `local/20261208-04`. Branch `local-20261208-04-a5-predict-fix`, head
`a7215f6c3f65250fb1ac8ba64be724aaf175ee08` ("Draft A5 predict-only reissue B for author signature"). Its
parent is the fix commit `eba246c2a8788a862f0577f4c9b5ad0622fac1a3`, and the branch base is main `483a6f42`.
I am the independent tier-E reviewer for this task.

Context: Compute's signed run `trackp-p4-p2-a5-predict-20261208-a` (note `52e6362b…`, code `12789891`) hit a
protocol STOP, `KeyError('sha256')` at `p4_predict_only.py` L757. The STOP record is
`docs/r1/reports/a5_predict_only_stop_20261208/` at `dd4844ca` on `compute-20261208-a5-predict-stop`.

Method:
- A fresh clone, committed bytes only.
- No host path, sealed payload, label file or credential was opened.
- Python `/Users/wongdowling/anaconda3/bin/python3.11`. Torch is not installed on the Mac, so I ran the
  torch-gated tests with a small numpy-backed `torch` stub on `PYTHONPATH` (scratch only, not committed).

## Checks

**1. The fix is minimal and correct.**
- `git diff 483a6f42 a7215f6c -- r1/` touches two files: `p4_predict_only.py` (12 lines) and its test file.
- In `p4_predict_only.py`, three constants change: `ROW` becomes `R1-P4-PHASE2-A5-PREDICT-ONLY-B`, `NOTE`
  becomes `docs/r1/authorizations/trackp_p4_predict_only_b_20261208.md`, and `RUN_ID` becomes
  `trackp-p4-p2-a5-predict-20261208-b` (L32–34).
- The only other change renames the table source. L703–711 now bind `table_source` instead of rebinding
  `source`.
- After the fix, `source` is assigned once in `execute`, at L670 (`kernel_settings`). L757 therefore reads the
  kernel-settings digest, as the dev-replay branch always did.
- `binding()` is byte-identical apart from the constants it reads. No check was removed or loosened.
- `git diff 12789891 eba246c2 -- r1/` gives the same two files, so the bound executable differs from the
  signed `-a` code only by this fix. The other 126 changed paths since `12789891` are docs.
- `INPUTS.json` is unchanged (sha256 `1447c879…be50f`, as the draft binds). Every `INFERENCE_PATHS` module is
  unchanged.

**2. Production branch, read line by line after the fix.**

The STOP record gives runtime evidence for most of this path. In run `-a`, all four full arms and the
`A5@lono:digits_mlp` diagnostic reached L757 on the real data. Every line before L757 has therefore run once in
production:
- `authorize`/`binding`;
- the inputs and roster checks in `main` (L819–831), including `kernel_settings` for the four sources;
- `load_arm`, `verify_pin` and `assets_and_runtime`;
- `table()` for sweep 2 and G.5, and the `arm_rows` count check (6658 full, 684 digits_mlp);
- `read_dev_reference`, then `prompts_for`/`t0_prompts` on the real ledgers, and `table_prompts`;
- the L717 dev-prompt digest equality with the kernel source;
- the real `prediction_lease` and model build;
- `score_in_order`, including `qwen_logits` with the native bin rows;
- `check_trace` and the post-scoring `probe.gpu_check` PID/UUID check (L737);
- `predictions()`;
- `compare_dev_replay` at the signed 0.0001. It passed, because a failure would have stopped with a different
  message before L757.

I read the remaining lines with that in mind:
- **L757.** `source` is now `inputs["kernel_settings"][source_arm]`, which has `path` and `sha256` (checked in
  `INPUTS.json` for all four sources). `settings` is the same object that the pinned dev measurements already
  serialised through this line in measurement mode.
- **L758–764.** `replay` is set for full arms only. `json_bytes(result)` uses `allow_nan=False`, and the
  vectors are finite by L375–377. The file is `{"schema": "r1_c3_arm_predictions/v1", "predictions": {...}}`.
- **L765–771 (Qwen only).** `native` has every scored ID, which is the dev IDs plus all non-inert rows. Inert
  rows, including dev inert rows, are dropped and listed in `inert_proposal_ids`. This matches the signed
  definition ("raw float32 logits for live proposals … rule-inert IDs recorded separately").
- **L772–785.** No key collides between `entry` (`pin`, `preselect`, `n_predictions`), `prompt_pins`
  (`prompt_sha256`, `sweep2_campaign_files_sha256`) and `extra`. `n_predictions` is then overwritten with
  `len(rows)`, which equals the A3 count by L230. `missing_for_gate=[]` is true by construction, because
  `predictions()` requires an exact roster at L373. `lease` and `runtime` were serialised by `P4.write` in
  the dev measurements. `P4.write` creates `complete.pending.json` and then renames it, so the write is
  atomic. `out` still exists after the lease exits.
- **Name scan of `execute`.** No other shadowing:
  - `raw` is reused only in the mutually exclusive capture and production branches.
  - `identity` is only used under `not capture`.
  - `metrics`, `raw_reference` and `logits_sha` are measurement-only.
  - The module `run` is not rebound (`run_pin` at L772).
- **Coverage.** `verify_coverage_binding` passes on the committed `fit-summary.json`. The 13 counts sum to
  32,674, as the note states. For every fold arm, the pin's base maps through `SOURCE_BY_BASE` to a full source
  whose `arm`/`head_form`/`staged_weights_sha256`/`host_config_sha256` are identical (checked against the
  committed pins). The L671 check cannot stop a fold for that reason.
- **Fold arms.** `dev_reference` is `None`, so the L717 and L739 checks are skipped and no `dev_replay` is
  written. In `score_in_order`, the empty dev batch is skipped. For LOSO arms, `t0_prompts` returns early after
  checking the index digest.
- **Attempt 2.** `check_attempt` compares the `-b` attempt-01 receipt and requires
  `stop_class == "infrastructure"` plus `card_loss`. This logic is unchanged.
- **The `-a` attempts.** They live under `PHASE2_ROOT/trackp-p4-p2-a5-predict-20261208-a`. The `-b` code
  never reads that root.
  - The old code cannot be rerun on them: attempt 1 refuses the existing directory, and attempt 2 needs an
    infrastructure STOP, while theirs is `protocol`.
  - The new code ignores the `-a` row, so it cannot run under the `-a` authority.
- **Arms freeze.** `r1/c3/arms_freeze.py` checks A5 `predictions` only as `{path, sha256}` (L1148–1190) plus
  the `p4_arm_pin` binding. It does not parse the payload, so the `-b` file shape is accepted. A3's
  `write_arm` adds an `"arm"` key that the A5 file lacks; nothing reads it (NIT N1).

No other defect was found that a real `-b` run would hit.

**3. The new end-to-end test.**
- `test_production_cli_writes_predictions_and_completion` runs the production path for `A5`,
  `A5-qwen3.5-0.8b-base`, `A5@lono:digits_mlp` and `A5@loso:MLGym`. It goes through `main(["predict", …,
  "--replay-root", …])`, which is the real CLI, roster checks and `execute`.
- Real code runs from `arm_rows`, `prompts_for`, `score_in_order`, `qwen_logits`/`sft.predict_logits`,
  `predictions`, `compare_dev_replay`, L757–785 and `P4.write`.
- It fakes the I/O and GPU layers: the tables, ledgers, dev reference, model, kernels, lease and pins. It
  asserts the `predictions.json`, `qwen-bin-logits.json` and `complete.json` contents and digests.
- The test gives the kernel source a `sha256` that the table source lacks, and asserts it in the receipt. It
  therefore catches this defect class specifically.
- **Fails on the old code.** With the test file at `a7215f6c` and `p4_predict_only.py` from `12789891`, all
  four parametrisations fail with `AssertionError: STOP: 'sha256'`. `test_published_authorization…` also
  fails, as expected, because the old `RUN_ID` is `-a`.
- **Passes on the fix.** On `a7215f6c`, all four parametrisations pass.
- **Without the stub** (the coordinator's Mac), the file gives 19 passed, 5 skipped: the four new
  parametrisations and `test_qwen_uses_one_forward…` skip on `importorskip("torch")`.
- **With the stub**, it gives 23 passed. `test_qwen_uses_one_forward…` fails only because my stub lacks
  `torch.stack`. It fails the same way at the base, and the failure is unrelated.
- Full `r1/tests` base `483a6f42` vs `a7215f6c` (harness `9bb4168`, no torch): Both trees give 138 failed / 4981 passed / 27 errors. These are the Mac's pre-existing environment failures (no torch, no `autoresearch`, absent host files); the fix tree has 4 more skips, the new torch-gated parametrisations. The failure sets are identical except that one `test_t1_tasl_g1b.py` test differs in each run (`test_seal_assemble_summarise` at base, `test_node_job_end_to_end` at the fix). The two suites ran concurrently, and both tests pass on both trees in isolation, so this is a concurrency flake unrelated to this diff. No predict-only test fails in either suite.

**4. Reissue package (`TRACKP_P4_PREDICT_ONLY_REISSUE_B_DRAFT_20261208.md`).**
- **Key block.** It parses with `audit._key_block`, with no duplicate keys. Compared with the signed `-a`
  note, only `approved`, `run_id`, `code_commit` and `signed_by` differ. These fields are unchanged:
  - `inputs_manifest_sha256` `1447c879…`
  - `scope`
  - `reporting_threshold_held_device_hours: 12`
  - `dev_replay_measured_max: 0.0`
  - `dev_replay_measurement_manifest_sha256` `b780654f…`. I re-hashed it: it matches the committed
    `dev-replay-measurement.json`.
  - `dev_replay_tolerance: 0.0001` and `dev_replay_tolerance_margin: 0.0001`
- **Prose.** The scope, inputs, stop and retry text are verbatim from `-a`. The opening paragraph states
  plainly that `-a` stopped on a code defect (shadowed source → `KeyError('sha256')` after scoring, before any
  prediction, native-logit or completion file). It also says the attempts and 0.534046 held device-hours stay
  recorded under `-a`.
- **Which commit the author binds.** `binding()` requires `note.code_commit == HEAD` of a clean checkout,
  and that commit must be an ancestor of published main (L126, L134). The note cannot bind a commit that
  contains the note itself.
  - **Bind `eba246c2a8788a862f0577f4c9b5ad0622fac1a3`**, as drafted. It is the fix commit, and its `r1/`
    and `INPUTS.json` bytes are what I reviewed. `a7215f6c` differs only by the draft doc and would also
    pass.
  - Do not bind the future merge commit on main. It is unknown before merge, it was not reviewed, and it
    carries unrelated main content.
  - This works only if the branch reaches main with history preserved (minor m1).
- **Runner matching.** `binding()` accepts exactly one §10 author row whose ID is
  `R1-P4-PHASE2-A5-PREDICT-ONLY-B` and whose text full-matches the pattern, plus a note sha256 equal to the
  published note.
  - The extended binding test confirms four refusals: a draft; a `-B` row whose note says run `-a`; only the
    old `-a` row; and a duplicated `-B` row.
  - With the `-a` row present alongside `-B`, the binding is accepted.
  - The test-release guard is unchanged.

## Findings

No BLOCKING findings.

**MAJOR**

- **M1. The regression guard skips wherever torch is absent, which includes the coordinator's standard
  suite.**
  - The new test calls `pytest.importorskip("torch")` (test L169). On the Mac it is reported as SKIPPED, so
    "full suite base vs merge" there neither fails on `12789891` nor passes on the fix.
  - This is the gap that let L757 through: a production branch that no routinely run test executed.
  - The torch use is shallow: the fake model's tensors, `torch.no_grad` in `qwen_logits`, and the module
    import in `sft`/`losses`/`trainer`. A `sys.modules` stub fixture (about 25 lines, as I used) would make it
    run everywhere.
  - This does not block signature: I ran the test with a stub, and it fails on the old code and passes on the
    fix.
  - **Required before launch:** Compute runs `r1/tests/test_trackp_p4_predict_only.py` in the Ada Track P
    venv (torch present) at `eba246c2`. The record should show 24 passed and 0 skipped, or name any skip.
  - **Follow-up:** add the stub fixture so the guard runs in the Mac suite.

**MINOR**

- **m1. Merge mode.** `eba246c2` must be an ancestor of the published main that `authorize` fetches (L134).
  The coordinator must merge `local-20261208-04-a5-predict-fix` with a merge commit; a squash, rebase or
  cherry-pick breaks this. Otherwise `authorize` fails closed (`merge-base --is-ancestor` raises), and the
  author's signature is wasted.
- **m2. Downstream drafts still bind run `-a`.** The unmerged arms-frozen assembly drafts
  (`local-20261208-03-arms-frozen-assembly` `4a4f7159`, `local-20261208-03-arms-freeze-review-chain`
  `c62fdb8f`) still bind the `-a` run:
  - `record-draft.json` L1765 `run_id: trackp-p4-p2-a5-predict-20261208-a`;
  - the 13 A5-family `code_commit: 12789891…` entries;
  - `signed_note.path` `trackp_p4_predict_only_20261208.md`;
  - README step 3 ("reconcile … from `trackp-p4-p2-a5-predict-20261208-a`").

  Re-point all of them to `-b`, `eba246c2`, `trackp_p4_predict_only_b_20261208.md` and its sha256 before
  assembly. Otherwise reconciliation correctly finds no successful `-a` attempt.
- **m3. PLAN prose placeholder.** The PLAN prose template keeps `<accepted-executable-review>`. Fill it with
  the commit of the accepted review of this fix (this review's commit), not `a4cac9d8`, which reviewed the
  defective code. `binding()` does not read the prose, but the record should be accurate.
- **m4. Compute's driver.** The `-a` driver (`captures/driver-run_a5_predict_20261208a.sh`) hard-codes
  `COMMIT=12789891…`, `RUN_ID=…-a` and `CODE=$BASE/code-12789891`. A `-b` driver needs all three changed. Its
  preflight `[[ ! -e "$PHASE2/$RUN_ID" ]]` then guards the fresh root. The driver should also stop the lane on
  the first STOP, as before.

**NIT**

- **N1.** A5 `predictions.json` has no `"arm"` key, unlike A3's `write_arm` output (`arms_freeze.py` L474).
  Nothing parses it. Assembly binds the file by path and digest.
- **N2.** `execute` L714 repeats the L710 `dev_ids` assignment. This is harmless and pre-existing.
- **N3.** In draft L8, the two reference links run on after a sentence on one line.
- **N4.** The `[stop]` link is a permalink to `dd4844ca` on a Compute branch. Keep that branch, or merge
  the STOP record, so the link resolves.
- **N5.** The draft could add one sentence: "No `-a` attempt is reusable, and no `-a` artifact enters the
  freeze." The code already enforces this.

## What the author signs

Publish the draft as `docs/r1/authorizations/trackp_p4_predict_only_b_20261208.md` with this key block
(`signed_by` filled in):

```text
approved: true
run_id: trackp-p4-p2-a5-predict-20261208-b
code_commit: eba246c2a8788a862f0577f4c9b5ad0622fac1a3
inputs_manifest_sha256: 1447c8793cdbbfe8055330a2b03d3b3ed010fe4e4abbbaf382d7bff461cbe50f
scope: gate-source proposal features only; freeze before test label release
reporting_threshold_held_device_hours: 12
dev_replay_measured_max: 0.0
dev_replay_measurement_manifest_sha256: b780654f529d48491fae8777585b140cfba05464d24d777a2e230afa926023f7
dev_replay_tolerance: 0.0001
dev_replay_tolerance_margin: 0.0001
signed_by: <author, date, reply>
```

Then add exactly one row under a dated author heading in PLAN §10:

```text
| R1-P4-PHASE2-A5-PREDICT-ONLY-B | Use the signed P.4 phase-2 A5 predict-only authorization `docs/r1/authorizations/trackp_p4_predict_only_b_20261208.md` (sha256 `<sha256 of the published signed note>`). |
```

FINAL VERDICT: ACCEPTED WITH ONE MAJOR (M1: pre-launch torch run of the production test; not blocking signature) AND MINORS @ a7215f6c3f65250fb1ac8ba64be724aaf175ee08
