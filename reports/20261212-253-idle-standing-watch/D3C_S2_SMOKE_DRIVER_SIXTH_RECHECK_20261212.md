# D.3c S2 live smoke driver — sixth independent recheck

**Task:** `local/20261210-05` · D.3c S2 live smoke driver  
**Classification:** `ENGINEERING_ONLY` · static recheck plus requested focused tests  
**Candidate rechecked:** `f744ef34278b8d04304295d169763cfd457f3951`  
**Candidate base:** `33e4625f6af8b04a4745f08508b0440cef783d47`  
**Review branch HEAD used for tests:** `822af2c30cda86ea0fb88fa0d292b4b6a8c6bafd`  
**Prior records preserved:** `3f67d4518`, `b682c4810`, `5da72fc17`, `996826341`, `01c880a01`, and `8a3a8d7f5`

## Scope and evidence

Reviewed the full `9296a121..f744ef342` delta: focused expected test IDs/output schemas, real-sidecar digest reconciliation, proposer age/skew and live health identity, prior terminal parsing/hardware fields, and the canonical sealed `e1_record.json`. `git diff --check` passed.

Focused command run once with a fresh temporary directory:

```text
TMPDIR=/tmp/d3c-s2-sixth-recheck.ySMUA9 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/harness-100dd560 /Users/wongdowling/anaconda3/bin/python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_smoke.py r1/tests/test_d3c_smoke_harness.py r1/tests/test_d3c_runner.py
```

Result: **55 passed, 1 skipped in 25.06s**. The sole skip in this three-file command is `test_own_pid_relatives_include_driver_and_parent`, reason `Linux process metadata only`, on macOS.

The lead reported **55 passed, 2 skipped** for a lane that also included the static fixture module, and **5 passed** for that static fixture separately on harness `0af0a49c4bee598231ab6f2193d3e25a93838a9b`. I did not run the separate `0af0` lane. The static fixture module skips unless `AR_HARNESS_ROOT` equals its expected `0af0` commit (`r1/tests/test_d3c_fixed_smoke_fixture.py:56-62`; `r1/tests/fixtures/d3c_fixed_smoke/expected.json:3`), which explains the lead's additional skip on `100dd560`.

I did not run the full suite or access any host, GPU, lease, model, network service, live smoke, or label/test/evaluation data. I made no implementation edits. The worktree remained clean.

## Status of the fifth recheck findings

| Prior finding | Sixth recheck status |
|---|---|
| R1 focused evidence semantics | **Partially closed.** Required tests/outputs and real-sidecar digest comparison were added, but the fixture command references a missing test file, focused command validation is bypassable, and the two-harness fixture lane is not represented. |
| R2 prior terminal/hardware | **Partially closed.** Terminal schema/launch/attempt/verdict and receipt hardware fields are checked, but pins, campaign coverage, and binding of receipt hardware to prior records remain open. |
| R3 proposer freshness/live identity | **Closed.** 24h age, 5min future skew, and live PID/GPU/lease echo are enforced. |

## Remaining blocking findings

### N1 — The required fixture evidence command references a nonexistent test file

`FOCUSED_EXPECTED_TESTS["fixture"]` requires `r1/tests/test_d3c_final_fixture_receipt.py` (`r1/c3/d3c_smoke.py:61-63`). That file does not exist in the candidate tree; final-fixture validation currently lives in `r1/tests/test_d3c_smoke.py`. A real pytest invocation containing the required path fails file-not-found, so the fixture readiness command cannot produce the required PASS/zero-skip evidence.

The synthetic test only writes the command string into an evidence file (`r1/tests/test_d3c_smoke.py:171-176`); it never executes it, so the focused suite does not catch this.

**Required fix:** point the fixture evidence at existing test node IDs (including the actual final-fixture receipt test) and execute the exact evidence command in a focused regression. Add a test that every `FOCUSED_EXPECTED_TESTS` entry exists and is collectible on its declared harness.

### N2 — Focused command validation is bypassable and does not model the two fixture harness lanes

The focused validator requires only that `"pytest"` appear somewhere in `argv`, that expected test paths be a subset, and that a short forbidden list be absent (`r1/c3/d3c_smoke.py:512-529`). It therefore accepts non-executing commands such as `echo pytest <required paths>`, `pytest --collect-only <required paths>`, and marker-filtered commands using `-m`. Shell operators and extra behavior-changing options are also not rejected.

In addition, the fixture evidence has one `command` but requires outputs from both static harness `0af0` and launch harness `100dd` with zero skips (`:533-540`). The static fixture module skips on `100dd`, so a single combined invocation cannot establish the claimed two-lane result. The schema does not bind each output to its actual command/harness run.

**Required fix:** validate an exact canonical focused argv (or a strictly parsed list of per-harness commands), reject non-execution/collect-only/filter/shell forms, and bind each fixture output to the correct harness lane and zero-skip result. Add echo, collect-only, `-m`, and wrong-harness-lane negatives.

## Remaining major findings

### N3 — Prior terminal pins, campaign coverage, and hardware provenance are not validated

`_validate_prior_attempts` now checks terminal schema, stage, launch ID, attempt, a `campaigns_done` list for STOP, and PASS/STOP verdict for summaries (`r1/c3/d3c_smoke.py:612-623`). It does not validate:

- terminal `paper_commit`, `harness_commit`, or `pins` against the current signed launch;
- the contents of `campaigns_done` or the summary's campaign roster/coverage;
- that receipt `worker_host`/`worker_gpu_uuid`/`gpu_model` are derived from the sealed prior run/admission records rather than merely asserted in the receipt row (`:585-592`).

A prior terminal from the same launch ID/attempt but a different paper/harness or with incomplete/fabricated coverage can pass, and the hardware row is not bound to the prior evidence.

**Required fix:** validate terminal launch pins and exact campaign coverage against the sealed prior records, and derive/verify prior hardware class from the prior worker admission/run records. Add wrong-pin, partial-coverage, and receipt-versus-record hardware negatives.

## Minors and residuals

- `per_call_provider_calls` still filters out non-dict rows instead of rejecting malformed/extra rows (`r1/c3/d3c_smoke.py:482-484`).
- The prior seal text check uses substrings such as `"data/"`, which can false-positive on legitimate code paths such as `metadata/` (`:602-603`).
- Prior terminal JSON parsing is not guarded for non-object payloads or malformed JSON before `.get` (`:612-623`).
- The summary still lacks explicit `classification: ENGINEERING_ONLY` / `evidence_authority: false` fields.
- `out_root` is not required to be outside the paper checkout, harness, or node tree.
- Note signature/date handling remains attestation-only, and the independent-review commit is not verified as an existing accepted review object.
- The sidecar port-free check remains pre-start only, and `stop()` signals only the direct process.
- Proposer intervals time HTTP transport, not full prompt construction/parsing.
- Runtime/receipt JSON parsers still accept duplicate keys and most unknown keys.
- Matched-suite environment and `missing_failure_error_ids` are not semantically validated.

## Closed behavior confirmed

- Focused evidence now requires expected test paths, forbidden-filter rejection, and semantic output objects (`r1/c3/d3c_smoke.py:508-558`), subject to N1/N2.
- Feature/prompt/model-input/cache digests are compared with the real-sidecar fixture before campaigns (`:1831-1834`).
- Fixture outputs require both harness commits, exact verify pairs, and zero skips (`:533-540`).
- Proposer attestation enforces 24h maximum age and 5min future skew (`:57-58`, `:259-265`).
- Live proposer health must echo the attested PID, GPU UUID, and lease path (`:285-289`).
- Prior terminal records are parsed for schema/launch/attempt/verdict and basic coverage shape (`:612-623`), subject to N3.
- Prior receipt rows carry and compare worker host/GPU/model (`:585-592`), subject to N3.
- Canonical `r1/tests/fixtures/d3c_fixed_smoke/e1_record.json` is added and sealed in the fixture `SHA256SUMS`.
- All earlier closures for exact matched-suite argv, immediate infrastructure STOP, cgroup reserve units, exact launch-tree fixture binding, static/per-call verify coverage, unknown sidecar memory, FMNIST semantics, single-read binding, code-only snapshots/frozen-code rechecks, A5 counting, PASS invalidation, namespace retention, relative own PIDs, timing seals, receipt-hash bindings, and structured STOP remain intact.

## Tests reviewed and requested recheck

The final three-file focused suite passes **55 tests with 1 platform skip**, but it does not execute the focused evidence commands and does not cover N1–N3: no collectibility test for `FOCUSED_EXPECTED_TESTS`, no echo/collect-only/marker-filter negative, no per-harness fixture-lane binding, and no prior pin/coverage/hardware-provenance negatives. The synthetic evidence command and prior terminal remain accepted positives.

After fixes, rerun the focused suite, execute the exact fixture/readiness evidence commands on their declared harness lanes, and add targeted tests for N1–N3. A matched full `r1/tests` comparison with zero new failure/error IDs remains required before live launch; I did not run it.

**Verdict for `f744ef34278b8d04304295d169763cfd457f3951`: changes required.**

FINAL VERDICT: CHANGES REQUIRED — f744ef34278b8d04304295d169763cfd457f3951
