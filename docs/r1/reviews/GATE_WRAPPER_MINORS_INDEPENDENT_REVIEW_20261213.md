# Independent review: gate-wrapper coordinator minors (local/20261213-10)

**Reviewer.** Fresh independent reviewer; I did not author or modify the candidate code.
**Candidate.** `local-20261213-10-gate-wrapper-minors` @ `62c3ef44ce27c1f4e072d9dc76d6eeac6bd1afe7`.
**Base.** `bc28e7230b702b65a851fe38c546a7e01ad27e2e`.
**Task card.** `origin/coord/coordinator:tasks/local/20261213-10-gate-wrapper-minors.md`, coordinator branch
`coord/coordinator` @ `1f74f8644c5e17a30ca63db8843de4eaf969d769`.
**Coordinator review.** `docs/r1/reviews/GATE_WRAPPER_RECOVERY_TIER_E_REVIEW_20261213.md` (tier-E review
`1d9d2ae2`, ACCEPTED WITH MINORS @ `80a31224e`).
**Re-review history.** The first independent review at candidate `d2122bc9f` found blocking B1 (the A5 schema
refusal). This record re-reviews the exact revised candidate `62c3ef44c`, whose only changes from `d2122bc9f`
are the M2 schema fix and its regression tests.

## Verdict

**ACCEPTED.** B1 is fixed: the wrapper accepts the documented exact A5 `{schema, predictions}` predict-only
shape, while A3 still requires exact `{schema, arm, predictions}` with `arm == "A3"`. Byte hashing, strict JSON,
build pins and the pre-builder refusal order remain intact. M1, M3, M4 and M5 are unchanged and remain correct.
There are no remaining blocking findings. No code was changed during this review.

## Scope and integrity checks

- Reviewed the complete `bc28e7230..62c3ef44c` diff: the wrapper, its tests, the execution plan and the
  `gate_wrapper_minors_20261213` evidence files only.
- The revision `d2122bc9f..62c3ef44c` changes only `r1/c3/d3_gate_output.py` and
  `r1/tests/test_d3_gate_output.py` (19 insertions, 7 deletions).
- All 11 files pinned by `R1-G5-TAILS-CODE-PIN-SUPERSESSION` are unchanged:
  `r1/c3/{gate,gate_input_builder,labels,arms_freeze,arms_constants,fold_analysis,release,release_prerequisites,a4_freeze,a4_contract}.py`
  and `r1/c3/train/sft_data.py`.
- `git diff --check bc28e7230..62c3ef44c` is clean.
- Exact revised artifact hashes:
  - wrapper `bb4998f1323ebfc23016875c2cdcd5c85ee8025ebb0f5b484d5a5a834472ecc6`;
  - tests `337cb298ca94c9e10c65123c655e8778a7a8df54144f62a5af3692b8b9ae2550`;
  - plan `686d8c5f024ec92a40dee7cf2ca92e4ffa7e3c682af4d16c56f3f87059899053`.

## Requirement checks

### M1 — published-primary ordering: PASS

Unchanged from the reviewed implementation. `capture` fetches first
(`r1/c3/d3_gate_output.py:326`), refuses an existing local or published run path (`:328-333`), then for every
non-primary run requires a non-empty published `results/r1/evidence/d8_gate_step6/primary` entry
(`:334-337`). The same branch covers both `dup_secondary` and `wdbc_sensitivity`. The focused regression at
`r1/tests/test_d3_gate_output.py:466-473` confirms a secondary is refused before `gate.main` and before its
capture directory is created.

### M2 — prediction-file byte hashing, schema and build pins: PASS (B1 resolved)

`_prediction_files` still reads each file, hashes its bytes against `PREDICTION_PINS`, parses strict JSON, and
returns the loaded predictions plus hashes (`r1/c3/d3_gate_output.py:127-143`). The revised schema condition
(`:136-140`) now uses:

- A5: exactly `{"schema", "predictions"}`, with schema `r1_c3_arm_predictions/v1`;
- A3: exactly `{"schema", "arm", "predictions"}`, with the same schema and `arm == "A3"`.

This matches the documented A5 producer (`r1/scripts/htcondor/trackp_p4/p4_predict_only.py:358-378,761-764`),
the P.4 review (`docs/r1/reviews/P4_A5_PREDICT_FIX_CLAUDE_REVIEW_20261208.md:57-58`) and runbook II-P5, while
retaining the stricter A3 arm binding. `stage_inputs` passes the loaded predictions to the pinned builder and
records the hashes in `build.json.predictions` (`r1/c3/d3_gate_output.py:216-237`); `_build_receipt` still
requires the frozen constants (`:255-268`).

The fixtures now use the documented A5 two-key shape and A3 three-key shape
(`r1/tests/test_d3_gate_output.py:108-118,152-162`). The explicit acceptance regression at `:323-327` verifies
both loaded prediction dictionaries and both recorded hashes. A separate values-free schema matrix confirmed:

```text
documented_a3_and_a5: accepted=True expected=True
a3_missing_arm: accepted=False expected=False
a3_wrong_arm: accepted=False expected=False
a5_extra_arm: accepted=False expected=False
a5_wrong_schema: accepted=False expected=False
```

No real prediction bytes were used.

### M3 — host receipt path, release root and committed copy: PASS

Unchanged. `_verify_receipts` requires the exact receipt-key and release-root-key sets; absolute host/root
paths; a host path outside `REPO`; exact resolved equality with
`<release_root>/<source>/test/RECEIPT.json`; the plan hash; strict JSON with matching `source`/`stage`; and byte
equality plus hash equality with the committed `RECEIPT_*_test.json` copy
(`r1/c3/d3_gate_output.py:93-124`). Focused tests cover a committed copy supplied as the host path and a host
receipt outside its declared root (`r1/tests/test_d3_gate_output.py:297-320`), plus the pre-existing byte,
duplicate-key, source/stage and committed-copy mismatch cases. The plan template uses the same `release_roots`
values for `builder_source` (`docs/r1/proposals/C3_GATE_C1_READ_EXECUTION_PLAN_20261212.md:113-142`).

### M4 — published-step-5 refusal: PASS

Unchanged. `stage_inputs` fetches before its local-directory check, published `ls-tree` check, release
validation, receipt/prediction validation or builder call (`r1/c3/d3_gate_output.py:209-217`). A non-empty
published `STAGING_ROOT` raises before the builder (`:213-214`). The focused published-step-5 test forbids the
builder and confirms no staging directory is created (`r1/tests/test_d3_gate_output.py:346-361`).

### M5 — exact plan text: PASS

Unchanged and rechecked. The plan identifies base `bc28e7230`, says the three receipt copies are committed,
and cites `R1-GATE-RECEIPTS-AND-ARTIFACT-PUSH` (`:3-16,94-98`); names `R1-A4-CALIBRATION-DISCLOSURE` for
step-7 A4 (`:62-65`); gives the concrete commit/push/fetch/`HEAD == origin/main` route without moving captures
or pulling over them (`:182-197`); gives hash-only `SHA256SUMS` and step-5 input/pin checks (`:194-197`); gives
an exclusive `ATTEMPT.json` command using `open("x")` (`:199-224`); states **ANY refusal is a STOP** under
`R1-TEST-RELEASE-ATTEMPT-2-DEVIATIONS` (`:226-231`); and states that the coordinator's reviewer, never Compute,
first opens `gate_report.json` (`:172-180`).

## Tests run on exact candidate 62c3ef44c

Environment: gate-prep venv
`/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python`; Python 3.11.5,
NumPy 2.4.4, SciPy 1.17.1, pytest 7.4.0; fresh `TMPDIR`; `AR_HARNESS_ROOT=/Users/wongdowling/.paperb-coordinator/harness9b`;
`OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=NUMEXPR_NUM_THREADS=VECLIB_MAXIMUM_THREADS=BLIS_NUM_THREADS=1`;
`PYTHONDONTWRITEBYTECODE=1`; `COPYFILE_DISABLE=1`; empty `CUDA_VISIBLE_DEVICES`; no `PYTHONPATH`; `-p no:cacheprovider`.

| Check | Result |
|---|---|
| `test_d3_gate_output.py` + `test_gate_c1_read_prep.py`; fresh TMPDIR `/tmp/pb-gate-minors-focused-rereview.lof8Gu` | **50 passed in 10.64s**, 0 skipped |
| Release-parser matrix (`test_c3_release.py -k 'release_row_and_freeze_refusals or test_row_text_round_trips or test_test_release_row_matches_the_review_clause_literally'`); fresh TMPDIR `/tmp/pb-gate-minors-release-rereview.vin6l6` | **29 passed, 31 deselected in 29.80s**, 0 skipped |
| Synthetic exact-schema matrix | **5/5 expected outcomes** |
| Diff integrity and pinned-file comparison | **Clean**; all 11 pinned files unchanged |

I did not start the matched full suite, as instructed; it is running separately. I opened no real label,
evaluation, prediction, receipt, gate statistic or C1 rate, and ran no remote job, SSH command or credential
access.

## Non-blocking documentation note

The candidate's committed plan §7 (`:401-402`) and `gate_wrapper_minors_20261212` evidence README/log still carry
the pre-fix wrapper/test hashes and the earlier 49-test result. This re-review records the exact revised hashes
and the independent 50-pass run above. Refreshing those committed evidence values before final delivery is
recommended, but it is not a code or safety blocker: the plan grants no run authority, and the coordinator's
execution card must pin the final published commit and wrapper hash.

## Remaining blockers

None. B1 is resolved, all requested safeguards pass, and both focused lanes pass on the exact revised candidate.

FINAL VERDICT: ACCEPTED
