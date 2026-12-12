# D.3c S2 live smoke driver — seventh independent recheck

**Task:** `local/20261210-05` · D.3c S2 live smoke driver  
**Classification:** `ENGINEERING_ONLY` · static recheck plus requested focused tests  
**Candidate rechecked:** `35d5951a03797b844dd1824e9d83d03695381ba1`  
**Candidate base:** `33e4625f6af8b04a4745f08508b0440cef783d47`  
**Review branch HEAD used for tests:** `0a88db39e3fdaa0428114680a41a3933b4eebfc0`  
**Prior records preserved:** `3f67d4518`, `b682c4810`, `5da72fc17`, `996826341`, `01c880a01`, `8a3a8d7f5`, and `1c8e149ca`

## Scope and evidence

Reviewed the full `f744ef342..35d5951a0` delta: existing fixture test paths, exact focused argv, fixture log-hash fields, and prior terminal pins/campaign-ID/runtime/admission checks. `git diff --check` passed.

Focused command run once with a fresh temporary directory:

```text
TMPDIR=/tmp/d3c-s2-seventh-recheck.Hy1KLF OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/harness-100dd560 /Users/wongdowling/anaconda3/bin/python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_smoke.py r1/tests/test_d3c_smoke_harness.py r1/tests/test_d3c_runner.py
```

Result: **55 passed, 1 skipped in 25.53s**. The sole skip in this three-file lane is `test_own_pid_relatives_include_driver_and_parent`, reason `Linux process metadata only`, on macOS.

The lead reported **55 passed, 2 skipped** for a lane including the static fixture module on `100dd`, plus regenerated readiness results: static fixture 5 passed on `0af0`, launch per-call 1 passed on `100dd`, feature 18, noise 2, T0 2, audit 12. I did not independently run those separate readiness lanes.

I did not run the full suite or access any host, GPU, lease, model, network service, live smoke, or label/test/evaluation data. I made no implementation edits. The worktree remained clean.

## Status of the sixth recheck findings

| Prior finding | Seventh recheck status |
|---|---|
| N1 missing fixture test file | **Closed.** The nonexistent final-fixture path was removed. |
| N2 focused command/fixture lanes | **Partially closed.** Exact focused argv is enforced, but the single fixture command cannot represent the two required harness lanes and log hashes are not verified. |
| N3 prior pins/coverage/hardware | **Partially closed.** Pins, campaign-ID subset, runtime GPU/model, and admission host are checked, but PASS coverage is not exact and early STOPs/no-admission failures are rejected. |

## Remaining blocking findings

### R1 — Fixture evidence cannot represent the two required harness lanes

`FOCUSED_EXPECTED_TESTS["fixture"]` now contains only existing files (`r1/c3/d3c_smoke.py:61-62`), and the focused command must match an exact single pytest argv (`:525-529`). However, that one command contains both:

- `r1/tests/test_d3c_fixed_smoke_fixture.py`, which skips unless the harness is `0af0a49c...` (`r1/tests/test_d3c_fixed_smoke_fixture.py:56-62`); and
- `r1/tests/test_d3c_per_call_integration.py`, which skips unless the harness descends from the later per-call commit (`r1/tests/test_d3c_per_call_integration.py:17-24`).

No single harness invocation can run both files with zero skips. The evidence schema nevertheless has one `command` and asserts both harness commits plus `skipped: 0` (`r1/c3/d3c_smoke.py:533-540`). The new `static_log_sha256`/`launch_log_sha256` fields are only checked for hex shape; the driver never reads the logs, verifies their hashes, or binds each output to a specific command/harness run.

The lead's actual readiness results came from separate static and launch lanes, but the validated receipt format cannot faithfully encode or verify that provenance.

**Required fix:** model fixture evidence as separate per-harness command records, each with an exact argv, log path/SHA-256, harness commit, test counts, and zero skips; verify the referenced logs and reconcile both lanes. Add a regression that executes both declared lanes and rejects single-lane/forged-log evidence.

### R2 — Prior PASS coverage is only a subset of the campaign roster

`_validate_prior_attempts` computes the expected campaign IDs (`r1/c3/d3c_smoke.py:585-586`) but accepts any subset for both STOP and summary records (`:623-624`, `:631-632`). A prior `smoke-summary.json` with `verdict: PASS` and zero or partial campaigns therefore passes. Duplicate campaign IDs are also ignored by the set conversion.

**Required fix:** require PASS summaries to contain the exact ordered eight-campaign roster with no duplicates; for STOP, validate the recorded subset against the sealed campaign directories and failed unit. Add partial-PASS and duplicate-campaign negatives.

## Remaining major findings

### R3 — Legitimate early/first-campaign STOPs are rejected for having no admissions

After terminal validation, the driver requires a runtime attestation with matching GPU/model and at least one admission whose worker host matches the receipt row (`r1/c3/d3c_smoke.py:634-640`). The driver's own STOP payload can legitimately have `runtime_attestation: null` and/or `admissions: []` when runtime validation, lease acquisition, sidecar startup, pre-campaign admission, or the first campaign fails before an end admission is appended (`:1921-1937`). Such a sealed STOP would be rejected as a prior attempt, preventing the authorized fresh-attempt retry path.

**Required fix:** allow empty admissions when no campaign completed/admission was recorded, while still requiring hardware provenance from the signed receipt/runtime attestation and any available prior records. Add early-lease, sidecar-startup, and first-campaign STOP retry tests.

### R4 — Prior hardware fields are not bound to prior campaign records

The receipt row's worker host/GPU/model are compared with the current spec (`r1/c3/d3c_smoke.py:588-596`), and the terminal payload's runtime attestation/admission are checked for internal agreement (`:634-640`). The driver does not inspect the prior sealed campaign `run.json`/worker-admission records to prove that the prior attempt actually ran on that hardware. A self-consistent receipt/terminal pair can therefore attest hardware that differs from the preserved campaign records.

**Required fix:** derive and verify prior hardware provenance from the sealed prior run/admission records, not only the receipt and terminal summary. Add receipt-versus-run-record mismatch negatives.

## Minors and residuals

- `per_call_provider_calls` still filters out non-dict rows instead of rejecting malformed/extra rows (`r1/c3/d3c_smoke.py:482-484`).
- The prior seal text check uses substrings such as `"data/"`, which can false-positive on legitimate code paths such as `metadata/` (`:605-606`).
- Prior terminal JSON parsing is not guarded for non-object payloads or malformed JSON before `.get` (`:615-633`).
- The summary still lacks explicit `classification: ENGINEERING_ONLY` / `evidence_authority: false` fields.
- `out_root` is not required to be outside the paper checkout, harness, or node tree.
- Note signature/date handling remains attestation-only, and the independent-review commit is not verified as an existing accepted review object.
- The sidecar port-free check remains pre-start only, and `stop()` signals only the direct process.
- Proposer intervals time HTTP transport, not full prompt construction/parsing.
- Runtime/receipt JSON parsers still accept duplicate keys and most unknown keys.
- Matched-suite environment and `missing_failure_error_ids` are not semantically validated.

## Closed behavior confirmed

- Fixture expected tests now reference existing files (`r1/c3/d3c_smoke.py:61-70`).
- Focused commands must match the exact serial pytest argv, preventing echo/collect-only/marker-filter forms (`:525-529`).
- Fixture outputs require both harness commits, exact verify pairs, zero skips, and log-hash fields (`:533-540`), subject to R1.
- Feature/prompt/model-input/cache digests are compared with the real-sidecar fixture before campaigns (`:1831-1834`).
- Proposer attestation enforces 24h maximum age, 5min future skew, and live PID/GPU/lease echo (`:57-58`, `:259-265`, `:285-289`).
- Prior terminals validate paper/harness commits, pins, launch/attempt, campaign-ID subset, runtime GPU/model, and admission host (`:615-640`), subject to R2–R4.
- Canonical `e1_record.json` remains sealed in the fixture tree.
- All earlier closures for exact matched-suite argv, immediate infrastructure STOP, cgroup reserve units, exact launch-tree fixture binding, static/per-call verify coverage, unknown sidecar memory, FMNIST semantics, single-read binding, code-only snapshots/frozen-code rechecks, A5 counting, PASS invalidation, namespace retention, relative own PIDs, timing seals, receipt-hash bindings, and structured STOP remain intact.

## Tests reviewed and requested recheck

The final three-file focused suite passes **55 tests with 1 platform skip**, but it does not cover R1–R4: no two-lane fixture evidence execution/log verification, no partial-PASS or duplicate-campaign negative, no early/first-campaign STOP retry, and no prior receipt-versus-run-record hardware mismatch. The synthetic fixture command and prior terminal remain accepted positives.

After fixes, rerun the focused suite, execute both fixture evidence lanes, and add targeted tests for R1–R4. A matched full `r1/tests` comparison with zero new failure/error IDs remains required before live launch; I did not run it.

**Verdict for `35d5951a03797b844dd1824e9d83d03695381ba1`: changes required.**

FINAL VERDICT: CHANGES REQUIRED — 35d5951a03797b844dd1824e9d83d03695381ba1
