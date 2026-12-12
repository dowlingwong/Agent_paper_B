# D.3c S2 live smoke driver — fourth independent recheck

**Task:** `local/20261210-05` · D.3c S2 live smoke driver  
**Classification:** `ENGINEERING_ONLY` · static recheck plus requested focused tests  
**Candidate rechecked:** `f8b091ff7fecd4562a6377b1bad2b279969f630f`  
**Candidate base:** `33e4625f6af8b04a4745f08508b0440cef783d47`  
**Review branch HEAD used for tests:** `31040b816595f0f1112f9e35ee8cbf5fae9adcf7`  
**Prior records preserved:** `3f67d4518`, `b682c4810`, `5da72fc17`, and `996826341`

## Scope and evidence

Reviewed the full `15fbf5f07..f8b091ff7` delta: exact matched-suite argv, focused readiness evidence fields, proposer attestation hardening, resolved authority-path checks, prior-attempt duplicate/terminal checks, real-sidecar feature/prompt/model-input digests, and summary/STOP receipt-hash bindings. `git diff --check` passed.

Focused command run once with a fresh temporary directory:

```text
TMPDIR=/tmp/d3c-s2-fourth-recheck.7NCVJD OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/harness-100dd560 /Users/wongdowling/anaconda3/bin/python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_smoke.py r1/tests/test_d3c_smoke_harness.py r1/tests/test_d3c_runner.py
```

Result: **55 passed, 1 skipped in 22.59s**. The sole skip is `test_own_pid_relatives_include_driver_and_parent` (`r1/tests/test_d3c_smoke.py:712`), reason `Linux process metadata only`, on macOS. The pure cgroup reserve test now runs and passes.

I did not run the full suite or access any host, GPU, lease, model, network service, live smoke, or label/test/evaluation data. I made no implementation edits. The worktree remained clean.

## Status of the third recheck findings

| Prior finding | Fourth recheck status |
|---|---|
| R1 matched-suite filtered/parallel bypass | **Closed.** The command must equal the exact serial token list. |
| R2 proposer identity | **Partially closed.** TASL-7, RTX 4090, distinct GPU, base_url, lease/PID/hash fields are now required, but freshness/liveness and endpoint/PID binding remain absent. |
| R3 fixture/readiness evidence | **Partially closed.** Focused check keys and real-sidecar digests are now bound, but the focused `evidence` values are truthiness-only and are not validated or compared. |
| R4 protected paths | **Partially closed.** Authority/receipt guards now check resolved parents, but prior-attempt seal reads bypass that guard. |
| Prior duplicate roots | **Closed.** Resolved duplicate roots are rejected. |
| Prior terminal seal contents | **Open.** The check is textual and does not verify the sealed terminal record or listed files. |

## Remaining blocking findings

### N1 — Focused readiness evidence is not semantically validated or compared

`_validate_matched_suite_receipt` now requires the five focused keys and a truthy `evidence` value (`r1/c3/d3c_smoke.py:482-486`), but it does not require evidence to be a path/hash, read it, verify its digest, or compare it with the real-sidecar fixture digests. The synthetic receipt uses the literal `"synthetic focused receipt"` for every check and passes (`r1/tests/test_d3c_smoke.py:164-165`).

The real-sidecar fixture now seals feature/prompt/model-input digests (`r1/c3/d3c_smoke.py:1617-1619`), and summary/STOP bind the matched-suite receipt hash (`:1764`, `:1804`), but no gate compares those digests with the focused feature-byte evidence. A receipt with arbitrary nonempty evidence can therefore satisfy the readiness requirement without binding the claimed outputs.

**Required fix:** require structured evidence references (path plus SHA-256, or equivalent canonical digests), verify the referenced outputs, and reconcile the focused feature/prompt/model-input evidence with the real-sidecar fixture record. Add an arbitrary-string/evidence-mismatch negative.

### N2 — Prior-attempt terminal seal validation accepts fabricated seals

`_validate_prior_attempts` checks the preserved `SHA256SUMS` file hash, rejects duplicate roots, and scans the seal text for `STOP.json`/`smoke-summary.json` plus absence of `data/` and `../` (`r1/c3/d3c_smoke.py:500-526`). It never verifies that the terminal file exists, that its hash matches the seal line, that every listed file is present/hash-correct, or that paths are safe. The test writes a fake seal containing only `a*64  STOP.json` with no `STOP.json` file and expects acceptance (`r1/tests/test_d3c_smoke.py:620-625`).

The check also does not establish the card's same-hardware-class retry condition from prior run/admission records.

**Required fix:** verify the prior attempt with the accepted seal checker, require a real terminal record and matching listed hashes, reject unsafe/absolute paths, and validate the prior worker host/GPU class against the current signed worker. Replace the fabricated-seal positive test with a real sealed prior attempt and add missing-terminal/bad-hash/wrong-hardware negatives.

## Remaining major findings

### N3 — Proposer attestation remains static and is not bound to the live server process

The attestation now requires TASL-7, the RTX 4090 model, a distinct GPU UUID, exact base_url, lease/PID/hashes, and a timestamp (`r1/c3/d3c_smoke.py:225-243`). However, `observed_utc` is only regex-checked, the PID/lease are not checked for liveness or freshness, and nothing binds the attested PID/host/GPU to the process serving `base_url`. `_validate_live_proposer` checks only `/health` status and `/models` model-ID membership (`:246-268`). A stale attestation plus a different server exposing `gemma4_31b` can still pass.

**Required fix:** require a fresh attestation window and a reviewed live binding between the endpoint listener/PID, host, GPU, lease, and server/build identity. Add stale-attestation and endpoint/PID-mismatch negatives.

### N4 — Prior-attempt seal reads bypass the resolved protected-path guard

Authority and receipt reads use `_read_authority_bytes` (`r1/c3/d3c_smoke.py:271-273`), and the guard now checks resolved parent components (`:86-105`). But `_validate_prior_attempts` reads the prior seal through `sha256_file` and `_read_file_bytes` (`:518-521`), which do not apply `_refuse_protected_runtime_path`. A prior receipt can therefore point into a protected tree, including through a parent symlink, and the driver will read its `SHA256SUMS`.

**Required fix:** route prior-attempt root/seal reads through the resolved protected-path policy and reject protected/aliased prior roots before reading. Add a prior-root parent-symlink negative.

## Minors and residuals

- `per_call_provider_calls` still filters out non-dict rows instead of rejecting malformed/extra rows (`r1/c3/d3c_smoke.py:456-458`).
- The prior seal text check uses substrings such as `"data/"`, which can false-positive on legitimate code paths such as `metadata/` and does not parse seal entries (`:521-525`).
- The summary still lacks explicit `classification: ENGINEERING_ONLY` / `evidence_authority: false` fields (`:1762-1778`).
- `out_root` is not required to be outside the paper checkout, harness, or node tree (`:1681-1693`).
- Note signature/date handling remains attestation-only (`:324-328`), and the independent-review commit is not verified as an existing accepted review object.
- The sidecar port-free check remains pre-start only, and `stop()` signals only the direct process.
- Proposer intervals time HTTP transport, not full prompt construction/parsing.
- Runtime/receipt JSON parsers still accept duplicate keys and most unknown keys.
- Matched-suite environment and `missing_failure_error_ids` are not semantically validated.

## Closed behavior confirmed

- Exact serial matched-suite argv equality, rejecting filters/parallel/early-exit options (`r1/c3/d3c_smoke.py:474-481`).
- Required focused check keys (`:57`, `:482-486`), subject to N1.
- Proposer TASL-7/RTX-4090/distinct-GPU/base_url/lease/PID/hash attestation fields (`:225-243`), subject to N3.
- Resolved protected-parent checks for authority/receipt reads (`:86-105`, `:271-273`), subject to N4.
- Prior duplicate-root rejection (`:508-510`).
- Real-sidecar feature/prompt/model-input digests (`:1617-1619`).
- Summary/STOP binding of final-fixture, matched-suite, and prior-attempt receipt hashes (`:1764-1766`, `:1804-1806`).
- All earlier closures for immediate infrastructure STOP, cgroup reserve units, exact launch-tree fixture binding, static/per-call verify coverage, unknown sidecar memory, FMNIST semantics, single-read binding, code-only snapshots/frozen-code rechecks, A5 counting, PASS invalidation, namespace retention, relative own PIDs, timing seals, and structured STOP remain intact.

## Tests reviewed and requested recheck

The final focused suite passes **55 tests with 1 platform skip**, but it does not cover N1–N4: no arbitrary-evidence negative, no real prior-seal verification, no stale/endpoint-mismatch proposer negative, and no protected prior-root negative. The fabricated prior seal is currently a positive test.

After fixes, rerun the focused suite and add targeted tests for N1–N4. A matched full `r1/tests` comparison with zero new failure/error IDs remains required before live launch; I did not run it.

**Verdict for `f8b091ff7fecd4562a6377b1bad2b279969f630f`: changes required.**

FINAL VERDICT: CHANGES REQUIRED — f8b091ff7fecd4562a6377b1bad2b279969f630f
