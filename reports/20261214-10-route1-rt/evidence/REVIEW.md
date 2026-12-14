# Independent Desk Review — Paper B compute/20261213-10 (D.3c route 1, RT-1 and RT-2)

Reviewer statement: I am an independent reviewer for this change. I did not write the code under
review, made no edits to the reviewed code, and used no lease, GPU, model call, sidecar, campaign,
release, protected/sealed read, or attempt 6. Work was desk-level inspection plus the local unit
tests listed below.

**Verdict: ACCEPTED**

No blocking issues and no minors requiring change.

## Targets

- Task card: `origin/coord/coordinator` `f43688a4d`, `tasks/compute/20261213-10-d3c-launch.md`
  lines 336-347 (RT-1 launcher, RT-2 chain supersessions); prior review `dd3fe54d5`.
- Code branch `compute-20261214-10-route1-rt` (also `origin/compute-20261214-10-route1-rt`):
  tip `d50ef40e1d9d2dd39d7559a68fbf8d7e24f3059e` (tree
  `1cdc577b64c7ecdadcd6057d56a55f4dd874581c`), base
  `53a37b475a322cda08619902daa569cdec6a05b9`.
- Diff: 4 files, +524/-41: `r1/c3/d3c_smoke.py`,
  `docs/r1/reports/20261214-10-consolidated/evidence/d3c_sidecar_launcher.py`,
  `r1/tests/test_d3c_smoke.py`, `r1/tests/test_d3c_sidecar_launcher.py`.
  `git diff --check 53a37b475..d50ef40e1` clean.
- File SHA-256 checked: launcher
  `feb9e25097e7434d0c682d267d89ac37992700d6cf85c60cb89009182696622c` (matches the
  pinned `LAUNCHER_SHA256` in the launcher test); `r1/c3/d3c_smoke.py`
  `c03b6dd9ce2473a9304b33432557c50d93eb1649d0db2c9c01a22d6ccca80687`;
  `r1/tests/test_d3c_smoke.py`
  `e867ddde43631be9417d2feb36af52819c555593bd940832b2013ec166f0eeba`;
  `r1/tests/test_d3c_sidecar_launcher.py`
  `253187295ad4d744fe400634eaf427baeabd528b48196fd9fe148b339bc7c1a7`.

## Findings

### Blocking issues

None.

### RT-1 (launcher): PASS

- The diff removes only `HARNESS = "100dd560..."` and replaces its two uses with
  `spec["harness_commit"]`; `GPU`, `LEASE`, `MANIFEST`, `PROC`, and all other checks are
  unchanged.
- `verify()` requires `harness_commit` to be a 40-hex literal (fail-closed on non-string,
  malformed, or missing values) and still binds the spec/runtime/pins by SHA-256.
- `main()` checks the live harness checkout `git rev-parse HEAD == spec["harness_commit"]`
  (and clean checkout), in the same fail-closed loop as the paper checkout; it resolves
  `runtime["harness_root"]` with `strict=True`, so a missing/bad path refuses before the
  sidecar imports or starts. A spec commit that differs from live HEAD is refused.
- C-1-style mismatch tests added for both paper HEAD and harness HEAD
  (`test_main_refuses_commit_head_mismatch`, `test_main_refuses_harness_head_mismatch`);
  bad-shape refusals covered by `test_verify_rejects_bad_paper_commit_shape` and
  `test_verify_rejects_bad_harness_commit_shape`.
- No residual `HARNESS` commit constant remains in the launcher.

### RT-2 (driver chain supersessions): PASS

- `_pin_supersessions` accepts either the legacy single transition object or a non-empty
  list of transitions per allowlisted key (`sidecar`, `worker_runtime`, `harness_commit`),
  requiring exactly `from_sha256`, `to_sha256`, `plan_row` on every row; harness rows must
  be 40-hex and other pins 64-hex; every `plan_row` must match the published `R1-...`
  form; no-op transitions are refused.
- Chain checks enforce adjacency (`row[i].to == row[i+1].from`) and a simple path (unique
  nodes, so cycles/repeats are refused). `_check_pin_supersessions` requires the final
  `to_sha256` to equal the launch spec value.
- `effective_harness_commit` requires the chain's first `from_sha256` to equal the signed
  note's harness commit, checks `git merge-base --is-ancestor from to` for **each** link
  in the runtime harness checkout, and returns the final `to_sha256`; callers
  (`validate_bindings`, `_validate_matched_suite_receipt`, `_validate_prior_attempts`,
  and the final-fixture tool) compare the resolved value with `spec.harness_commit`.
- `_validate_prior_attempts` allows each prior record's pin value when it appears in the
  recorded chain (the `from` set covers all intermediate values; the final value equals
  the spec pin and is accepted by the equality path), and allows prior harness commits
  that are either the effective harness or an intermediate chain value.
- Legacy single-transition addenda remain accepted and are normalized to a one-row chain;
  all pre-existing single-row tests still pass.
- Tests cover chain PASS, gap STOP, branch STOP, no-op STOP, prior value not in chain STOP,
  `harness_commit` chain with per-link ancestry, and a non-descendant link STOP. An
  independent probe also confirmed refusal of no-op, cycle/repeat, gap, and non-`R1-`
  plan rows.

### 40-hex literal grep in launch paths (at `d50ef40e1`)

- Driver `r1/c3/d3c_smoke.py:93`:
  `STATIC_FIXTURE_HARNESS_COMMIT = "0af0a49c4bee598231ab6f2193d3e25a93838a9b"`.
  Retained intentionally: the static fixture lane keeps its reviewed golden harness
  `0af0a49c`; it is not the launch-lane harness (allowed by the B-2 ruling / task card).
- Launcher `docs/r1/reports/20261214-10-consolidated/evidence/d3c_sidecar_launcher.py`:
  none. (Remaining `MANIFEST` is a 64-hex SHA-256; `GPU`/`LEASE` are not commit literals.)
- Runner `r1/c3/d3c_runner.py`: none.
- Tools `tools/d3c_final_fixture_receipt.py`: none.
- Wrapper template: no launch wrapper template exists in the reviewed code branch. The
  latest report-branch wrapper script
  (`reports/20261214-10-launch05-prep/evidence/binding/run-launch-05.sh` on
  `compute-report-20261214-10-route1`) contains only 64-hex SHA-256 pins, no 40-hex commit
  literal. Older report evidence artifacts (for example
  `d3c-consolidated-20261214e.sh` and old launcher copies) still contain historical
  commits, but they are evidence, not launch paths on this branch.
- Test/fixture-only 40-hex literals (not launch paths): `PAPER_COMMIT`/`HARNESS_COMMIT`
  and `LAUNCHER_SHA256` in `r1/tests/test_d3c_sidecar_launcher.py`; the static-lane
  `0af0a49c...` fixture values and `.scratch/harness-100dd560` path in
  `r1/tests/test_d3c_smoke.py`; ancestor gates `c9d26a8d...`, `62288404...`, `3e257827...`
  in `r1/tests/test_d3c_final_fixture_receipt.py` and
  `r1/tests/test_d3c_fixed_smoke_fixture.py`; `PER_CALL_HARNESS = "dca9a396..."`
  in `r1/tests/test_d3c_per_call_integration.py`; `0af0a49c...` in
  `r1/tests/fixtures/d3c_fixed_smoke/{expected,baseline_receipt}.json`; and historical
  note/evidence commits in `r1/tests/fixtures/d3c_smoke_note_d9adc780_signed.md`.

## Commands and test counts

Run from the clean review checkout `.wt-review-route1-rt` at `d50ef40e1`:

```sh
AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/harness-100dd560 \
PYTHONDONTWRITEBYTECODE=1 /Users/wongdowling/Documents/agent_paper_B-workers/compute/.venv/bin/python \
  -m pytest -q -p no:cacheprovider \
  r1/tests/test_d3c_sidecar_launcher.py r1/tests/test_d3c_smoke.py
# 90 passed, 1 skipped in 26.86s
```

Per file:

- `r1/tests/test_d3c_sidecar_launcher.py`: **27 passed** in 1.91s.
- `r1/tests/test_d3c_smoke.py`: **63 passed, 1 skipped** in 27.40s.
  Skip reason: `r1/tests/test_d3c_smoke.py:1530: Linux process metadata only` (macOS).
- Additional `r1/tests/test_d3c_runner.py`: **20 passed**; combined three-file run
  **110 passed, 1 skipped** in 32.39s.

## Scope note

TASL-2 focused/matched suites are running separately in job
`d3c-route1-rt-20261214a` (paper tip `d50ef40e1`, harness `51c4a169`). I did not run or
accept those remote suites; this review is desk-level inspection plus the local tests
above only.
