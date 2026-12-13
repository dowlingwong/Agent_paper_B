# Independent review: gate-wrapper coordinator minors (local/20261213-10)

**Reviewer.** Fresh independent reviewer; I did not author or modify the candidate code.
**Candidate.** `review-20261213-10-gate-wrapper-minors` @ `d2122bc9feaf901dabd74552d492ec18d0affd2a`.
**Base.** `bc28e7230b702b65a851fe38c546a7e01ad27e2e`.
**Task card.** `origin/coord/coordinator:tasks/local/20261213-10-gate-wrapper-minors.md`, coordinator branch
`coord/coordinator` @ `1f74f8644c5e17a30ca63db8843de4eaf969d769`.
**Coordinator review.** `docs/r1/reviews/GATE_WRAPPER_RECOVERY_TIER_E_REVIEW_20261213.md` (tier-E review
`1d9d2ae2`, ACCEPTED WITH MINORS @ `80a31224e`).

## Verdict

**CHANGES REQUIRED.** M1, M3, M4 and the requested M5 plan text are present, and both required focused lanes
pass. M2 is not release-safe: its new schema check rejects the documented, pinned A5 predict-only file format.
Because the plan makes every refusal a STOP, this defect would stop the one-time gate preparation before the
builder or primary read. No code was changed during this review.

## Scope and integrity checks

- Reviewed the complete `bc28e7230..d2122bc9f` diff: the wrapper, its tests, the execution plan and the
  `gate_wrapper_minors_20261213` evidence files only.
- All 11 files pinned by `R1-G5-TAILS-CODE-PIN-SUPERSESSION` are unchanged:
  `r1/c3/{gate,gate_input_builder,labels,arms_freeze,arms_constants,fold_analysis,release,release_prerequisites,a4_freeze,a4_contract}.py`
  and `r1/c3/train/sft_data.py`.
- `git diff --check bc28e7230..d2122bc9f` is clean.
- Candidate artifact hashes match the execution plan:
  - wrapper `dcb08b24bfeb84ca451a106a9f7aad3d26db4563a9ccc86dd3b40aeaf25e08b8`;
  - tests `2f077dc2c689d9282b6c38d74fde817f74364906f4555b210735550196ffd9eb`;
  - plan `686d8c5f024ec92a40dee7cf2ca92e4ffa7e3c682af4d16c56f3f87059899053`.

## Requirement checks

### M1 — published-primary ordering: PASS

`capture` fetches first (`r1/c3/d3_gate_output.py:325`), refuses an existing local or published run path
(`:327-332`), then for every non-primary run requires a non-empty published
`results/r1/evidence/d8_gate_step6/primary` entry (`:333-336`). The same branch therefore covers both
`dup_secondary` and `wdbc_sensitivity`. The focused regression at
`r1/tests/test_d3_gate_output.py:455-462` confirms a secondary is refused before `gate.main` and before its
capture directory is created.

### M2 — prediction-file byte hashing, schema and build pins: FAIL (blocking)

The byte-hashing path is real: `_prediction_files` reads each file, hashes its bytes against
`PREDICTION_PINS`, parses strict JSON, and returns the loaded predictions plus hashes
(`r1/c3/d3_gate_output.py:127-142`). `stage_inputs` passes those loaded predictions to the pinned builder and
records the hashes in `build.json.predictions` (`:215-236`); `_build_receipt` still requires the frozen constants
(`:254-267`). However, the new schema condition at `:136-139` requires exactly `schema`, `arm` and `predictions`,
and requires `arm` to equal the dictionary key.

That is not the frozen A5 format:

- The pinned A5 producer's `predictions()` returns only `schema` and `predictions`
  (`r1/scripts/htcondor/trackp_p4/p4_predict_only.py:358-378`) and writes those bytes at `:761-764`.
- The independent P.4 review explicitly records the file as
  `{"schema": "r1_c3_arm_predictions/v1", "predictions": {...}}`
  (`docs/r1/reviews/P4_A5_PREDICT_FIX_CLAUDE_REVIEW_20261208.md:57-58`). The runbook II-P5 states the same
  two-key A5 schema (`docs/r1/runbooks/DEEPTHOUGHT_T0_ARMS_RUNBOOK_20261123.md:171`).
- The frozen record pins `a5-predict-only/A5/predictions.json` at
  `662991fa1ee027a20b268f5e0527b510e957417ab22d033645f268caa6bad701`
  (`docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md:1073-1076`), and the A5 result record carries the same hash
  (`docs/r1/reports/a5_predict_only_b_result_20261208/RECORD.md:135`).

A values-free synthetic probe using that documented A5 shape, with its synthetic hash installed as the pin,
produced:

```text
SYNTHETIC_A5_SCHEMA_REFUSED: A5: prediction file has the wrong schema or arm
```

The new fixture masks this by giving both A3 and A5 an `arm` field
(`r1/tests/test_d3_gate_output.py:108-116,150-158`); there is no accepting regression for the actual two-key A5
format. The wrapper must accept the documented A3 and A5 schemas without altering the pinned files, and the
test fixture must exercise both real schemas. Until then `stage_inputs` will refuse the frozen A5 file before
the builder, which is a STOP under the updated plan.

### M3 — host receipt path, release root and committed copy: PASS

`_verify_receipts` now requires the exact receipt-key set and exact release-root-key set; absolute host/root
paths; a host path outside `REPO`; exact resolved equality with
`<release_root>/<source>/test/RECEIPT.json`; the plan hash; strict JSON with matching `source`/`stage`; and byte
equality plus hash equality with the committed `RECEIPT_*_test.json` copy
(`r1/c3/d3_gate_output.py:93-124`). Focused tests cover a committed copy supplied as the host path and a host
receipt outside its declared root (`r1/tests/test_d3_gate_output.py:293-317`), in addition to the pre-existing
byte, duplicate-key, source/stage and committed-copy mismatch cases. The plan template uses the same
`release_roots` values for `builder_source` (`docs/r1/proposals/C3_GATE_C1_READ_EXECUTION_PLAN_20261212.md:113-142`).

### M4 — published-step-5 refusal: PASS

`stage_inputs` calls `_fetch_origin()` before its local-directory check, published `ls-tree` check, release
validation, receipt/prediction validation or builder call (`r1/c3/d3_gate_output.py:208-216`). A non-empty
published `STAGING_ROOT` raises before the builder (`:212-213`). The focused published-step-5 test forbids the
builder and confirms no staging directory is created (`r1/tests/test_d3_gate_output.py:335-350`).

### M5 — exact plan text: PASS

The updated plan now:

- identifies base `bc28e7230`, says the three receipt copies are committed, and cites
  `R1-GATE-RECEIPTS-AND-ARTIFACT-PUSH` in the authority table (`:3-16,94-98`);
- names `R1-A4-CALIBRATION-DISCLOSURE` for the step-7 A4 handoff (`:62-65`);
- gives the concrete `git add` / `git diff --cached --check` / `git commit` / transfer-branch `git push` /
  `git fetch` / `HEAD == origin/main` route without moving captures or pulling over them (`:182-197`);
- gives hash-only `SHA256SUMS` and step-5 input/pin checks (`:194-197`);
- gives an exclusive `ATTEMPT.json` create command using `open("x")` (`:199-224`);
- states **ANY refusal is a STOP** under `R1-TEST-RELEASE-ATTEMPT-2-DEVIATIONS` (`:226-231`);
- states that the coordinator's reviewer, never Compute, first opens `gate_report.json` (`:172-180`).

## Tests run

Environment for both lanes: gate-prep venv
`/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python`; Python 3.11.5,
NumPy 2.4.4, SciPy 1.17.1, pytest 7.4.0; fresh `TMPDIR`; `AR_HARNESS_ROOT=/Users/wongdowling/.paperb-coordinator/harness9b`;
`OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=NUMEXPR_NUM_THREADS=VECLIB_MAXIMUM_THREADS=BLIS_NUM_THREADS=1`;
`PYTHONDONTWRITEBYTECODE=1`; `COPYFILE_DISABLE=1`; empty `CUDA_VISIBLE_DEVICES`; no `PYTHONPATH`; `-p no:cacheprovider`.

| Check | Command / evidence | Result |
|---|---|---|
| Focused wrapper + C1 guards | `python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3_gate_output.py r1/tests/test_gate_c1_read_prep.py`; fresh TMPDIR `/tmp/pb-gate-minors-focused-review.gnss32` | **49 passed in 8.68s**, 0 skipped |
| Release-parser matrix | `python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_c3_release.py -k 'release_row_and_freeze_refusals or test_row_text_round_trips or test_test_release_row_matches_the_review_clause_literally'`; fresh TMPDIR `/tmp/pb-gate-minors-release-review.YxSSah` | **29 passed, 31 deselected in 24.36s**, 0 skipped |
| Documented A5 schema probe | Synthetic two-key A5 payload with matching synthetic pin; no real prediction bytes | **Refused** with `A5: prediction file has the wrong schema or arm` |
| Diff integrity | `git diff --check bc28e7230..d2122bc9f`; pinned-file diff | **Clean**; all 11 pinned files unchanged |

I did not start the matched full suite, as instructed; it is running separately and its result was not present in
the reviewed candidate evidence. I opened no real label, evaluation, prediction, receipt, gate statistic or C1
rate, and ran no remote job, SSH command or credential access.

## Blocking finding and required follow-up

**B1 — M2 rejects the frozen A5 prediction schema.** Accept the documented A5 two-key schema (while retaining
strict hashing and JSON validation), add an accepting regression for both the A3 three-key and A5 two-key
formats, and rerun the focused lanes. This is a code change; I made none. The separate matched full-suite
result should be attached to the revised delivery before merge.

FINAL VERDICT: CHANGES REQUIRED
