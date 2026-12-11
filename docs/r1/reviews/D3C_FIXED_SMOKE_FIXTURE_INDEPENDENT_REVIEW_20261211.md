# D.3c fixed smoke fixture — independent tier-E review

**Task:** `local/20261210-05`, fixed fixture for D.3c smoke acceptance check 1.
**Candidate:** `b8081b6a4477dc9cb045430a935b90f085ec245f` on `local-20261211-d3c-fixed-fixture`.
**Candidate base:** accepted C4 tip `6210b29a261a793b731bc7a079ffd044fedaec33`.
**Harness integration:** `0af0a49c4bee598231ab6f2193d3e25a93838a9b` on `local-20261211-d3c-c123-integration`.
**Review branch:** `review-20261211-d3c-fixed-fixture`.

## Result

The candidate is a synthetic, value-free fixture and test for the fixed-smoke acceptance path. It drives the real integrated C1–C3 harness rather than a mock campaign: `V2DiffManager` parses the scripted proposals, the normal runner applies them, C3 records no-op/duplicate rules and executes the A0 duplicate, and C1/C2 provide E1, E2, verify and capped accounting.

The A0 sequence covers an applicable edit, an equivalent no-op and an executed duplicate of the baseline. The controlled sequence covers an E1 skip, an executed candidate with `r=2` candidate/incumbent verification and four charged runs, the post-verify E2 `continue`, keep, and a rule-layer duplicate skip. Both sequences use the same fixed baseline receipt and assert the C2 summary counts.

I found no blocking, major or minor findings. No fix is required for this candidate tip.

## Exact scope reviewed

### Candidate files

All 14 files added by `b8081b6a4477dc9cb045430a935b90f085ec245f` were reviewed:

- `r1/tests/test_d3c_fixed_smoke_fixture.py`
- `r1/tests/fixtures/d3c_fixed_smoke/README.md`
- `r1/tests/fixtures/d3c_fixed_smoke/SHA256SUMS`
- `r1/tests/fixtures/d3c_fixed_smoke/a0_proposals.json`
- `r1/tests/fixtures/d3c_fixed_smoke/controlled_proposals.json`
- `r1/tests/fixtures/d3c_fixed_smoke/expected.json`
- `r1/tests/fixtures/d3c_fixed_smoke/baseline_receipt.json`
- `r1/tests/fixtures/d3c_fixed_smoke/node_spec.json`
- `r1/tests/fixtures/d3c_fixed_smoke/node/config.yaml`
- `r1/tests/fixtures/d3c_fixed_smoke/node/data/train.csv`
- `r1/tests/fixtures/d3c_fixed_smoke/node/evaluate.py`
- `r1/tests/fixtures/d3c_fixed_smoke/node/model/metric.py`
- `r1/tests/fixtures/d3c_fixed_smoke/node/model/net.py`
- `r1/tests/fixtures/d3c_fixed_smoke/node/train.py`

The candidate diff against `6210b29a261a793b731bc7a079ffd044fedaec33` contains only those files. In particular, `r1/c3`, the accepted C4 feature/sidecar bytes, and `docs/r1/authorizations`, `docs/r1/proposals` and `docs/r1/reports` are unchanged.

### Harness integration files

The integration commit and its merge resolutions were reviewed in `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/d3c-harness`:

- `src/autoresearch/trackg/campaign_v2_diff.py`
- `src/autoresearch/trackg/controller_v2_diff.py`
- `tests/trackg/test_trackg_d3c_c1.py`
- `tests/trackg/test_trackg_d3c_c2.py`
- `tests/trackg/test_trackg_d3c_c3.py`
- `tests/trackg/test_trackg_d3c_c123_integration.py`

The integration merge has parents `da1ccec9aafa7a973ff68c58fd89a5aa48546bd5` and `3e25782732103c85ebf5114ec830732582b56a7f`. I verified that accepted C1 `c9d26a8decd7c7f7e1dfc5502fe20bac338ee48e`, C2 `6228840445490527768513207b5a4af0ddd88866` and C3 `3e25782732103c85ebf5114ec830732582b56a7f` are all ancestors of `0af0a49c4bee598231ab6f2193d3e25a93838a9b`.

### Governing documents and prior reports

- `local/20261210-05` task card.
- `D3C_CODE_DIFF_SIDECAR_SMOKE_SPEC_20261130.md`, especially acceptance check 1.
- `D3C_SCOPING_MEMO_20261127.md`, especially §2 and Q1/Q2/Q4.
- C1 report `20261211-d3c-c1-controller-hook.md`.
- C2 report `20261211-d3c-c2-budget-caps.md`.
- C3 report `20261211-d3c-c3-diff-rule-layer.md`.
- C4 report `20261211-d3c-c4-online-features.md`.

## Checks performed

I did not run pytest or any other test suite, in accordance with the one-suite-at-a-time instruction. Checks were limited to static inspection, Git history/diff/ancestry/status inspection, conflict-marker search, `git diff --check`, and `sha256sum -c`.

1. Verified the candidate parent is the accepted C4 tip and that the candidate is exactly one commit above it.
2. Verified the candidate and harness branch tips match their `origin` refs.
3. Verified the harness worktree is clean at `0af0a49c4bee598231ab6f2193d3e25a93838a9b`.
4. Ran `git diff --check` on the candidate diff, both integration merge-parent diffs, and the cumulative harness diff; all passed.
5. Searched reviewed source/test files for conflict markers; none were present.
6. Ran `sha256sum -c SHA256SUMS` in the fixture directory; all 12 manifest entries passed.
7. Computed the required file bindings directly from the exact Git commits.
8. Confirmed `diff_support.py`, `runner.py` and `noise_floor` are byte-unchanged in the cumulative harness diff.
9. Confirmed the accepted C1, C2 and C3 test files are byte-identical in the integration commit.

The supplied execution evidence was not rerun: focused fixture **2 passed**; focused harness C1–C3 plus integration **98 passed**; matched harness full suites **95 FAILED/ERROR IDs on both base and tip, 0 new and 0 missing**. The matched full `r1` suite remains the author's running job and is not claimed as independently observed here.

## Acceptance-check audit

### Fixed start and shared baseline receipt

`baseline_receipt.json` fixes the harness commit, train/split seeds, metric, synthetic baseline value and start tree/raw-code-state digests. Both tests call `assert_baseline`, which requires an executed baseline, the receipt value, the receipt seeds and the exact raw start-code-state hash. The controlled E1 assertions additionally bind the complete candidate trees derived from that start.

### Real parse/apply/no-op/duplicate path

`run_fixture` calls `run_v2_diff_campaign` with `V2DiffManager` and the default `WorkingCopyRunner`; it does not monkeypatch campaign decisions, diff application or worker execution. The A0 ledger statuses are `applied`, `inert`, `applied`; the controlled `diff_application` statuses are `applied`, `applied`, `duplicate`.

### A0 applicable duplicate

The A0 test requires the third proposal to run, sets `duplicate_executed`, retains `duplicate_of: s000_baseline`, and returns to the exact baseline raw code state. Its summary charge is three worker runs: baseline, applicable edit and duplicate; the no-op is uncharged.

### Controlled E1, verify, E2 and keep

The controlled test requires:

- E1 `skip` on step 1 with no run record;
- E1 `execute` on step 2;
- `r=2`, seeds `[201, 202]`, two candidate/incumbent pairs, `charged_worker_runs=4` and `complete=true`;
- E2 actions `verify` then `continue`;
- keep-rule action `keep`;
- six total worker runs: baseline, candidate and four verify runs;
- three manager calls, including the skipped and duplicate proposals.

### Controlled duplicate skip

The final controlled proposal is detected as a duplicate of `s000_baseline`, has `executed=false`, and is not charged as a worker run. Its manager call remains included in the three-call total.

### Exact hashes and fixture integrity

The controlled test compares all three E1 candidate complete-tree hashes to fixed golden values. The baseline and A0/duplicate assertions compare exact raw code-state hashes. `expected.json` and `baseline_receipt.json` are static golden inputs; no expected value is derived from the campaign output at runtime, so the assertions are not circular. Each scenario re-verifies every `SHA256SUMS` entry before running.

### Harness pin and skips

The test requires the harness `HEAD` to equal `0af0a49c4bee598231ab6f2193d3e25a93838a9b` and uses `check=True` for each accepted-C1/C2/C3 ancestor check. A missing or off-pin harness is refused before import/execution by a module-level skip; on the exact pin neither skip condition is true. The supplied focused result is **2 passed**, not skipped. The exact harness reviewed here is clean.

### C2 accounting and summary

Both tests require the on-disk ledger to equal the returned entries, the scripted manager payload count to equal the expected LLM calls, and the summary to report the expected worker runs, LLM calls, `ended_on` and best value. The expected totals are A0 `3/3` and controlled `6/3`, both ending on `llm_call_cap`.

### Independence and maintainability

Each test receives its own `tmp_path`, copies the fixture node into it, and uses a fresh campaign root and scripted chat. There is no shared mutable campaign state between tests. Helpers are small and scenario data is externalized in JSON. The fixture trainer is deterministic and synthetic; it uses no project label, sealed partition, model, GPU or network resource.

## Harness merge-resolution audit

The merge preserves the accepted unit implementations rather than reimplementing them:

- C1's callback isolation, complete-tree pinning, verify and promoted-state checks remain present.
- C2's paired caps, early charging, summary write-once behavior and `ended_on` logic remain present.
- C3's `ExecuteDuplicateStates`, rule records, A0 duplicate switch and controller/A0 fail-closed guard remain present.
- The C1, C2 and C3 test files are byte-identical to their accepted tips.
- The two added composition tests cover A0 duplicate execution with caps and controller verify/caps with the default duplicate skip.
- The C2 no-result path is guarded before C3's rule-layer dereference (`if result is not None`), so a cap-refused `run_with_retries` return cannot raise an attribute error.
- The frozen diff-support/runner/noise-floor closure is unchanged.

I found no semantic regression in the C1/C2/C3 merge resolution.

## Findings by severity

- **Blocking:** none.
- **Major:** none.
- **Minor:** none.

## Required fixes

None.

## Structured binding

```json
{
  "candidate_commit": "b8081b6a4477dc9cb045430a935b90f085ec245f",
  "candidate_base_commit": "6210b29a261a793b731bc7a079ffd044fedaec33",
  "harness_integration_commit": "0af0a49c4bee598231ab6f2193d3e25a93838a9b",
  "accepted_ancestors": {
    "C1": "c9d26a8decd7c7f7e1dfc5502fe20bac338ee48e",
    "C2": "6228840445490527768513207b5a4af0ddd88866",
    "C3": "3e25782732103c85ebf5114ec830732582b56a7f"
  },
  "sha256": {
    "r1/tests/test_d3c_fixed_smoke_fixture.py": "9d40675291c63b6ed97ea2c60ea9fc5ee45ba65dff3d074fd0fdf1edefa91f3a",
    "r1/tests/fixtures/d3c_fixed_smoke/SHA256SUMS": "bcc3a2409e174540b5564594c288ab292288b34cf6b1c2d4b1c9ee9570f1afb9",
    "r1/tests/fixtures/d3c_fixed_smoke/expected.json": "ce106d9e09f3398e0081496211ca90ca8acf2b67d2b5ccb850a6863f70bd9a01",
    "r1/tests/fixtures/d3c_fixed_smoke/baseline_receipt.json": "7fd5c303180a1226945170661f5383b1875c46b035f23d22b542301f7a65aee1",
    "src/autoresearch/trackg/campaign_v2_diff.py": "7ac14cc23e67b554ee02f4aa3ea02978e166c02359da8881df97116559dc32e9",
    "src/autoresearch/trackg/controller_v2_diff.py": "dd5bfbd2e1524530e2c9f3ffcfe2c7447eea2059bf3bc2983147489f3025c746"
  }
}
```

This acceptance is limited to the exact candidate and harness bytes above. It does not authorize a D.3c smoke, evidence run, host job, GPU lease or pre-declaration launch.

FINAL VERDICT: ACCEPTED
