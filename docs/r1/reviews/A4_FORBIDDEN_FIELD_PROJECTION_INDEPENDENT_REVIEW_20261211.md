# Independent tier-E review — A4 forbidden-field projection

## Target and scope

- Task: `local/20261210-01`
- Candidate branch: `origin/local-20261211-a4-forbidden-field-projection`
- Exact reviewed tip: `0a050c22a8a84b2f5babab483354a71f6e0a4bee`
- Base: `origin/main` `e2fceb08d605fb26fbab086b166c4923242f11d3`
- Review branch: `review-20261211-a4-forbidden-field-projection`
- Scope: the complete one-commit delta for load-time projection of forbidden A4 table fields, per-source dropped-field accounting, raw-byte hash preservation, leakage prevention, G.5 `"-Infinity"` handling, regression tests, and the unsigned authorization-draft wording change.

The reviewer did not write or edit candidate code, did not run pytest or any other test suite, and did not open label or credential files. Review consisted of read-only diff/source inspection, `git diff --check`, AST parsing, and verification of the supplied matched evidence and its hashes.

## Findings and disposition

1. **Blocker: none. Major: none. Minor: none.**
2. **Load-time projection — accepted.** `a4_run._project_table_rows` drops every top-level field in `FORBIDDEN_TABLE_FIELDS`, including `metric`, before `_validate_table_rows` and before any A4 consumer receives the row. The same helper is used by `build_inputs`, `load_signed_manifest`, and `a4_freeze._check_sources`.
3. **Fail-closed accounting — accepted.** The manifest requires `dropped_forbidden_fields` with exactly `sweep1`, `sweep2`, and `g5`; each entry admits only known forbidden field names with positive, non-boolean integer row counts. The loader and supplementary checker rederive the counts from the hash-verified raw tables and refuse any mismatch. Runner and checker `MANIFEST_KEYS` are identical.
4. **Raw-byte preservation — accepted.** Raw table SHA-256 checks still precede parsing. The bundle stores the original Sweep 1, Sweep 2, and G.5 bytes unchanged, and the source/repeat-key pins remain the raw-byte hashes. Projection affects only in-memory rows.
5. **No leakage into A4 consumers — accepted.** `ManagerQuestionPrior.prompt` serializes only declared `FEATURES` and `edit`; `delta_hat` and top-level `metric` are not prompt inputs. `arms_freeze.training_rows` constructs a fixed field set plus `features`, and PRE-SELECT/calibration consume the resulting soft labels and typed answers, not dropped fields. The new end-to-end test injects `metric` and `value` sentinels, checks raw bytes/counts, compares prompts and calibration populations against baseline, exercises prediction/replay/scoring, and confirms the sentinels are absent from calls, PRE-SELECT, calibration, and predictions.
6. **G.5 string `"-Infinity"` — accepted.** It remains a string in the raw and projected row. It is absent from `FEATURES`; A4 prompt, PRE-DUP population, training-row, PRE-SELECT, and calibration paths do not read `delta_hat`. A3/A5 sentinel decoding is unchanged. The regression test exercises the string sentinel through the A4 load/predict/replay/score path.
7. **Test adequacy and matched full suite — accepted.** Focused evidence is **111 passed, 7 skipped**. The matched full suite has **230 failed, 5264 passed, 182 skipped, 2 warnings, 27 errors** at the tip versus **230 failed, 5262 passed, 182 skipped, 2 warnings, 27 errors** at base. Both runs have the same **257 FAILED/ERROR IDs**, with **0 new** and **0 missing** IDs; the two additional passes are the new projection tests. `git diff --check` passed, and all four changed Python files parsed successfully.
8. **Signed-condition impact — none beyond the future run binding.** The only document change is to the unsigned authorization draft, which remains `approved: false` with placeholder signature/commit/manifest fields. `release.py` and `arms_freeze.py` are byte-identical to base, and no G.5 code-pin file changed. The signed A4 amendment is unchanged. The eventual signed run authorization must bind this reviewed execution `code_commit` and the new input-manifest digest, as the draft states.

This verdict accepts the code delta only. It does not authorize an A4 run, a supplementary freeze, or any test/evaluation release.

## Evidence

All paths below are relative to `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/a4-metric-evidence-20261211/`.

| Evidence | Result / SHA-256 |
| --- | --- |
| `base-full-suite-with-harness.log` | `230 failed, 5262 passed, 182 skipped, 2 warnings, 27 errors`; SHA-256 `4cfab780aca24ec0956733126dc562ddc0ad37eb2840dc78cfbc39616bbde901` |
| `tip-full-suite.log` | `230 failed, 5264 passed, 182 skipped, 2 warnings, 27 errors`; SHA-256 `61e19505fabe6a8a793bd00025e62467e118f65f0671a79e9bdbe73217a7c1a5` |
| `failure-id-comparison.json` | 257 base IDs, 257 tip IDs, 0 new, 0 missing; SHA-256 `5721f247018607d6e5877e580659377bd972b75a1476b45c1ff5d02f6f8ab37d` |
| `focused-r2.log` | `111 passed, 7 skipped`; SHA-256 `82605c1be130d462fe89d5be9d44e771f899f11dba265594ad33069013d9a8c4` |

Candidate code hashes at the reviewed tip:

- `r1/c3/a4_run.py`: `ef6e4933fe08eaaffb7af3ac46872e42184fff93c2880ed1a115c8c35a9f58fe`
- `r1/c3/a4_freeze.py`: `c1056a486aa31f6ec13ab84489392ef3891066bd5039078f02be505b53082c36`
- `r1/c3/a4_contract.py`: `8eebc6e83e28f28b9748796e79ea419fa0e3a183ec67077b5961e5c7a4070287`
- `r1/c3/release.py`: `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993`
- `r1/c3/arms_freeze.py`: `2676cff80a52f727d9a30576124956010d22836e08663ef76cadeb1b12c18ecd`

## Structured binding

```json
{
  "schema": "r1_c3_independent_review_binding/v1",
  "verdict": "ACCEPTED",
  "code_commit": "0a050c22a8a84b2f5babab483354a71f6e0a4bee",
  "code_sha256": "c1056a486aa31f6ec13ab84489392ef3891066bd5039078f02be505b53082c36",
  "base_commit": "e2fceb08d605fb26fbab086b166c4923242f11d3",
  "candidate_branch": "origin/local-20261211-a4-forbidden-field-projection",
  "a4_run_sha256": "ef6e4933fe08eaaffb7af3ac46872e42184fff93c2880ed1a115c8c35a9f58fe",
  "a4_freeze_sha256": "c1056a486aa31f6ec13ab84489392ef3891066bd5039078f02be505b53082c36",
  "test_evidence": {
    "focused": {
      "summary": "111 passed, 7 skipped",
      "log": "focused-r2.log",
      "sha256": "82605c1be130d462fe89d5be9d44e771f899f11dba265594ad33069013d9a8c4"
    },
    "full_suite": {
      "base": {
        "summary": "230 failed, 5262 passed, 182 skipped, 2 warnings, 27 errors",
        "failure_error_ids": 257,
        "log": "base-full-suite-with-harness.log",
        "sha256": "4cfab780aca24ec0956733126dc562ddc0ad37eb2840dc78cfbc39616bbde901"
      },
      "tip": {
        "summary": "230 failed, 5264 passed, 182 skipped, 2 warnings, 27 errors",
        "failure_error_ids": 257,
        "log": "tip-full-suite.log",
        "sha256": "61e19505fabe6a8a793bd00025e62467e118f65f0671a79e9bdbe73217a7c1a5"
      },
      "new_failure_error_ids": 0,
      "missing_failure_error_ids": 0,
      "comparison_log": "failure-id-comparison.json",
      "comparison_sha256": "5721f247018607d6e5877e580659377bd972b75a1476b45c1ff5d02f6f8ab37d"
    }
  }
}
```

FINAL VERDICT: ACCEPTED @ 0a050c22a8a84b2f5babab483354a71f6e0a4bee
