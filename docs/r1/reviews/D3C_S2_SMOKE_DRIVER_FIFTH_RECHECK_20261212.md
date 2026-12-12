# D.3c S2 live smoke driver — fifth independent recheck

**Task:** `local/20261210-05` · D.3c S2 live smoke driver  
**Classification:** `ENGINEERING_ONLY` · static recheck plus requested focused tests  
**Candidate rechecked:** `9296a121ce77d3e01d2e73297c6eb65e57fe54c0`  
**Candidate base:** `33e4625f6af8b04a4745f08508b0440cef783d47`  
**Review branch HEAD used for tests:** `5c9268ca1199f78bb8c4d3493033e4383390c7a2`  
**Prior records preserved:** `3f67d4518`, `b682c4810`, `5da72fc17`, `996826341`, and `01c880a01`

## Scope and evidence

Reviewed the full `f8b091ff7..9296a121` delta: file/hash-backed focused evidence, proposer attestation lower-bound freshness, resolved prior-seal reads, terminal seal presence, `T.verify_seal` verification, and duplicate-root rejection. `git diff --check` passed.

Focused command run once with a fresh temporary directory:

```text
TMPDIR=/tmp/d3c-s2-fifth-recheck.C6TUHD OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/harness-100dd560 /Users/wongdowling/anaconda3/bin/python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_smoke.py r1/tests/test_d3c_smoke_harness.py r1/tests/test_d3c_runner.py
```

Result: **55 passed, 1 skipped in 22.46s**. The sole skip is `test_own_pid_relatives_include_driver_and_parent`, reason `Linux process metadata only`, on macOS.

I did not run the full suite or access any host, GPU, lease, model, network service, live smoke, or label/test/evaluation data. I made no implementation edits. The worktree remained clean.

## Status of the fourth recheck findings

| Prior finding | Fifth recheck status |
|---|---|
| N1 focused evidence semantics | **Partially closed.** Evidence is now a real path/SHA-256 file with schema/check/pass validation, but command matching and output/digest reconciliation remain open. |
| N2 prior terminal seals | **Partially closed.** Resolved guarded reads and `T.verify_seal` now verify listed files; terminal schema/identity and same-hardware-class retry remain open. |
| N3 proposer attestation | **Partially closed.** A lower bound against the signed note is enforced; upper freshness, PID liveness, and endpoint/PID binding remain open. |
| N4 prior protected-path bypass | **Closed.** Prior seals now use `_read_authority_bytes` and the resolved guard. |
| Prior duplicate roots | **Closed.** Resolved duplicate roots are rejected. |

## Remaining blocking findings

### R1 — Focused evidence files are authenticated but their commands/outputs are not validated

`_validate_matched_suite_receipt` now requires `evidence_path`/`evidence_sha256`, reads the file through `_json_pin`, and checks `schema`, matching `check`, `pass: true`, and a nonempty `command` (`r1/c3/d3c_smoke.py:484-496`). This closes arbitrary-string evidence and binds the file bytes.

However, the command is not compared with any expected command for the check, and the evidence payload need not contain the actual fixture/feature/noise-floor/T0/audit outputs or digests. The synthetic evidence for every check is only `schema/check/pass/"synthetic focused command"` (`r1/tests/test_d3c_smoke.py:154-160`). No gate reconciles the focused feature/prompt/model-input evidence with the real-sidecar digests sealed at `r1/c3/d3c_smoke.py:1617-1619`.

A correctly hashed but semantically empty receipt can therefore satisfy the focused readiness requirement.

**Required fix:** define and validate the expected command/output schema for each focused check, require the actual output digests/identities, and reconcile feature/prompt/model-input evidence with the real-sidecar fixture record. Add wrong-command, missing-output, and digest-mismatch negatives.

### R2 — Prior terminal records are not semantically validated and retry hardware class is unchecked

`_validate_prior_attempts` now reads the seal through the resolved guard, checks its hash/path text, selects `STOP.json` or `smoke-summary.json`, and calls `T.verify_seal` (`r1/c3/d3c_smoke.py:510-546`). This verifies that listed files exist and match their hashes.

It does not parse the terminal record or validate its schema, launch ID, attempt number, verdict, or binding to the prior row. The positive test writes `old_stop.write_text("{}\n")` and a matching seal, and it passes (`r1/tests/test_d3c_smoke.py:624-633`). The driver also does not inspect prior run/admission records to enforce the card's same-hardware-class retry rule.

**Required fix:** parse and validate the terminal record against the prior attempt/launch identity, and verify the prior worker host/GPU class matches the current signed worker. Replace the `{}` positive fixture with a real terminal record and add wrong-launch, wrong-attempt, wrong-hardware, and malformed-terminal negatives.

## Remaining major findings

### R3 — Proposer attestation has no upper freshness bound or live PID/endpoint binding

`_validate_proposer_attestation` now rejects `observed_utc < note.signed_utc` (`r1/c3/d3c_smoke.py:226-245`, called with `not_before` at `:671`). It does not reject future timestamps or enforce a maximum age, and it does not verify that the attested PID/lease is live. `_validate_live_proposer` still checks only `/health` status and `/models` model-ID membership (`:248-270`); nothing binds the attested PID/host/GPU to the process actually serving `base_url`.

A future-dated attestation, or a stale-after-note attestation paired with a different server exposing the same model ID, can still pass.

**Required fix:** enforce a valid time window (not before the note and not after a bounded launch time), verify PID/lease liveness through the reviewed host channel, and bind the live endpoint listener to the attested process/host/GPU. Add future/stale and endpoint/PID-mismatch negatives.

## Minors and residuals

- `per_call_provider_calls` still filters out non-dict rows instead of rejecting malformed/extra rows (`r1/c3/d3c_smoke.py:458-460`).
- The prior seal text check uses substrings such as `"data/"`, which can false-positive on legitimate code paths such as `metadata/` (`:536-537`).
- The summary still lacks explicit `classification: ENGINEERING_ONLY` / `evidence_authority: false` fields.
- `out_root` is not required to be outside the paper checkout, harness, or node tree.
- Note signature/date handling remains attestation-only, and the independent-review commit is not verified as an existing accepted review object.
- The sidecar port-free check remains pre-start only, and `stop()` signals only the direct process.
- Proposer intervals time HTTP transport, not full prompt construction/parsing.
- Runtime/receipt JSON parsers still accept duplicate keys and most unknown keys.
- Matched-suite environment and `missing_failure_error_ids` are not semantically validated.

## Closed behavior confirmed

- Focused evidence is now a real path/SHA-256 file with schema/check/pass validation (`r1/c3/d3c_smoke.py:484-496`), subject to R1.
- Proposer attestation has a signed-note lower time bound (`:242-243`, `:671`), subject to R3.
- Prior seals use the resolved protected-path guard (`:528-530`).
- Prior seals require a terminal record and verify listed files through `T.verify_seal` (`:538-545`), subject to R2.
- Duplicate prior roots are rejected (`:518-520`).
- All earlier closures for exact matched-suite argv, immediate infrastructure STOP, cgroup reserve units, exact launch-tree fixture binding, static/per-call verify coverage, unknown sidecar memory, FMNIST semantics, single-read binding, code-only snapshots/frozen-code rechecks, A5 counting, PASS invalidation, namespace retention, relative own PIDs, timing seals, real-sidecar digests, receipt-hash bindings, and structured STOP remain intact.

## Tests reviewed and requested recheck

The final focused suite passes **55 tests with 1 platform skip**, but it does not cover R1–R3: no wrong-command/missing-output/digest-mismatch focused-evidence tests, no malformed/wrong-launch/wrong-hardware prior-terminal tests, and no future/stale/endpoint-mismatch proposer tests. The current synthetic focused evidence and `{}` prior terminal are accepted positives.

After fixes, rerun the focused suite and add targeted tests for R1–R3. A matched full `r1/tests` comparison with zero new failure/error IDs remains required before live launch; I did not run it.

**Verdict for `9296a121ce77d3e01d2e73297c6eb65e57fe54c0`: changes required.**

FINAL VERDICT: CHANGES REQUIRED — 9296a121ce77d3e01d2e73297c6eb65e57fe54c0
