# D.3c S2 live smoke driver — third independent recheck

**Task:** `local/20261210-05` · D.3c S2 live smoke driver  
**Classification:** `ENGINEERING_ONLY` · static recheck plus requested focused tests  
**Candidate rechecked:** `15fbf5f07b9c1a48178a335449a488ef046950c1`  
**Candidate base:** `33e4625f6af8b04a4745f08508b0440cef783d47`  
**Review branch HEAD used for tests:** `048efb628045e1ad9306a4778c640f9f26cb7a63`  
**Prior records preserved:** `3f67d4518`, `b682c4810`, and `5da72fc17`

## Scope and evidence

Reviewed the full `ea6332d7..15fbf5f07` delta, including the new `HarnessCampaign.stop_on_record` hook, infrastructure validation, cgroup reserve conversion, final-fixture and matched-suite validation, proposer attestation, prior-attempt seal checks, FMNIST semantic checks, and authority-path guards. `git diff --check` passed.

Focused command run once with a fresh temporary directory:

```text
TMPDIR=/tmp/d3c-s2-third-recheck.reFJO3 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/harness-100dd560 /Users/wongdowling/anaconda3/bin/python -m pytest -q -rs -p no:cacheprovider -rfE r1/tests/test_d3c_smoke.py r1/tests/test_d3c_smoke_harness.py r1/tests/test_d3c_runner.py
```

Result: **54 passed, 2 skipped in 23.01s**.

The `-rfE` later on the command line overrode the earlier `-rs` skip summary, so I ran the two skipped nodes directly with `-rs`:

```text
TMPDIR=$(mktemp -d /tmp/d3c-s2-skip-check.XXXX) OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/harness-100dd560 /Users/wongdowling/anaconda3/bin/python -m pytest -q -rs -p no:cacheprovider r1/tests/test_d3c_smoke.py::test_cgroup_reserve_compares_bytes_to_mib r1/tests/test_d3c_smoke.py::test_own_pid_relatives_include_driver_and_parent
```

Result: **2 skipped in 0.66s**, both `Linux process metadata only`:

- `r1/tests/test_d3c_smoke.py:665` — `test_cgroup_reserve_compares_bytes_to_mib`
- `r1/tests/test_d3c_smoke.py:709` — `test_own_pid_relatives_include_driver_and_parent`

The cgroup test is pure arithmetic but is unnecessarily gated on `/proc`; this is a test-portability minor, not a live-path failure.

I did not run the full suite or access any host, GPU, lease, model, network service, live smoke, or label/test/evaluation data. I made no implementation edits. The worktree remained clean.

## Status of the second recheck findings

| Prior finding | Third recheck status |
|---|---|
| N1 infrastructure PASS/delayed STOP | **Closed.** `stop_on_record` runs after the original record gate, `max_infra_reruns=0`, and campaign validation rejects failed/infrastructure outcomes. |
| N2 cgroup reserve units/reserve | **Closed.** Bytes are converted to MiB and compared with the signed/placement worker reserve. |
| N3 final-fixture launch tree/coverage | **Partially closed.** Exact candidate commit/tree and static/per-call verify coverage are now bound; the remaining card-level fixture outputs are not. |
| N4 matched full-suite command | **Open.** The command must end in `r1/tests` and carry two flags, but filters/parallel/ignore options are still accepted. |
| N5 proposer identity | **Partially closed.** A host/GPU/lease/hash attestation is now required, but authorized host/GPU semantics and live endpoint/PID binding are incomplete. |
| N6 prior attempts | **Closed for the requested same-launch and preserved-seal hash checks.** Duplicate-root/seal-content validation remains a minor. |
| N7 unknown sidecar memory | **Closed.** Both inference sampling and co-tenancy monitoring fail closed on unknown memory. |
| N8 FMNIST node semantics | **Closed.** Name, suite, metric direction/name, and 9,380-step budget are checked. |
| N9 protected paths | **Open.** Authority/receipt reads now use the guard, but the guard remains lexical rather than resolved. |

## Remaining blocking findings

### R1 — The matched-suite command still accepts filtered or parallel runs

`_validate_matched_suite_receipt` tokenizes the command and requires the last token to be `r1/tests`, `--continue-on-collection-errors`, and `-p no:cacheprovider` (`r1/c3/d3c_smoke.py:455-484`, especially `:466-473`). It does not reject `-k`, `--ignore`, `--deselect`, `-n`/`--numprocesses`, `-x`, `--maxfail`, or other selectors. For example, a command with `-k d3c_smoke` or `-n auto` and final token `r1/tests` passes as a serial full-suite receipt.

This directly leaves the full-suite requirement bypassable.

**Required fix:** validate the exact reviewed serial argv shape (or an allowlisted canonical form), reject all filtering/parallel/early-exit options, and add focused-filter and xdist negatives.

### R2 — Proposer attestation is not bound to the authorized TASL-7/RTX-4090 endpoint

`_validate_proposer_attestation` requires a nonempty host different from the worker host, a GPU-UUID-shaped string, a lease path/held flag, a positive PID, matching static hashes, and a timestamp (`r1/c3/d3c_smoke.py:223-239`). It does **not** require:

- host `TASL-7` (or another explicitly signed expected proposer host);
- proposer GPU model RTX 4090;
- a proposer GPU UUID different from the worker UUID;
- a lease path distinct from the worker lease;
- a fresh/live PID or lease observation;
- any binding between the attested PID/host/GPU and the server at `runtime["proposer"]["base_url"]`.

`_validate_live_proposer` then checks only `/health` status and `/models` membership (`:242-260`). A different server exposing `gemma4_31b`, paired with a stale or wrong-host attestation, can pass.

**Required fix:** bind the expected proposer host/GPU model/UUID/lease and endpoint/PID in the signed launch evidence, verify freshness/liveness where required, and reject same-host/same-card substitutions. Add wrong-host, wrong-GPU, stale-attestation, and endpoint/PID-mismatch negatives.

## Remaining major findings

### R3 — The final-fixture receipt still does not bind all card-required fixture outputs

The exact candidate commit/tree checks (`r1/c3/d3c_smoke.py:424-440`) and static/per-call verify accounting (`:445-451`) are now sound. However, the required receipt fields still contain no bound outputs for:

- diff parse/apply-check/equivalent no-op/duplicate/E1/E2 fixture results;
- offline/live feature bytes, excerpt, model input, and cache-key identity at calls 20, 21, 79, and 80;
- noise-floor import closure and T0 loop identity;
- audit-readiness/smoke-seed-refusal checks.

Those remain attested only by `pass: true` and a pytest count. The new `per_call_provider_calls` check also filters out non-dict rows instead of rejecting them (`:448-450`).

**Required fix:** bind and semantically validate the complete fixed-fixture coverage receipt, including exact test/output identities and the feature/noise-floor/T0/audit checks. Reject malformed/extra provider-call rows.

### R4 — Protected-path validation remains lexical and parent-symlink bypassable

Authority and receipt reads now go through `_read_authority_bytes` (`r1/c3/d3c_smoke.py:263-265`), but `_refuse_protected_runtime_path` checks only lexical `path.parts` (`:85-103`). A safe-looking path whose parent directory is a symlink into a `labels`, `test`, or `evaluation` tree bypasses the protected-name check; `_read_file_bytes` rejects only a symlink at the final path (`:71-82`). Prior-attempt seal reads also use `sha256_file` without a resolved protected-path check (`:502-504`).

**Required fix:** check both lexical and fully resolved path components before every authority/receipt/prior-attempt read, while preserving reviewed code-pin and synthetic-fixture exceptions. Add a parent-symlink bypass test.

## Minors and residuals

- Prior-attempt rows now require the same launch ID and matching preserved `SHA256SUMS` hash (`r1/c3/d3c_smoke.py:487-505`), but duplicate prior roots are not rejected and the seal's listed files are not re-verified.
- The cgroup reserve unit test is skipped on macOS despite being pure arithmetic (`r1/tests/test_d3c_smoke.py:665`).
- The summary still lacks explicit `classification: ENGINEERING_ONLY` / `evidence_authority: false` fields (`r1/c3/d3c_smoke.py:1737-1753`).
- `out_root` is not required to be outside the paper checkout, harness, or node tree (`:1657-1669`).
- Note signature/date handling remains attestation-only (`:316-320`), and the independent-review commit is not verified as an existing accepted review object.
- The sidecar port-free check remains pre-start only (`:807`), and `stop()` signals only the direct process (`:866`).
- Proposer intervals time HTTP transport, not full prompt construction/parsing (`:1367-1374`).
- Runtime/receipt JSON parsers still accept duplicate keys and most unknown keys.
- Matched-suite environment and `missing_failure_error_ids` are not semantically validated.

## Closed behavior confirmed

- `HarnessCampaign.stop_on_record` calls the original snapshot/record gate before raising, so the charged run is preserved and no later harness work proceeds (`r1/c3/d3c_runner.py:817-835`).
- `TimedRunner` sets infrastructure/shared-loss state, `max_infra_reruns=0`, and the record-gate predicate aborts immediately (`r1/c3/d3c_smoke.py:1323-1328`, `:1397-1401`).
- `validate_smoke_campaign` rejects `failed_proposals` and infrastructure outcomes (`:1464-1471`).
- `_require_cgroup_reserve` converts bytes to MiB and uses the signed/placement worker reserve (`:559-561`, `:587-589`).
- Final-fixture candidate commit/tree must equal the signed launch commit/tree, with static and two-pair per-call coverage (`:415-452`).
- Matched-suite FAILED/ERROR IDs and counts reconcile (`:474-484`).
- Prior attempts require the same launch ID and preserved seal hash (`:487-505`).
- Unknown sidecar memory fails closed in both sampling paths (`:992-998`, `:1043-1059`).
- FMNIST name/suite/metric/9,380-step semantics are checked (`:1263-1267`).
- Authority/receipt reads use the protected-path guard (`:263-265`), subject to R4.
- All earlier closures for single-read binding, code-only snapshots/frozen-code rechecks, A5 counting, PASS invalidation, namespace retention, relative own PIDs, timing seals, and structured STOP remain intact.

## Tests reviewed and requested recheck

The final focused suite passes **54 tests with 2 platform skips**, but it does not cover R1–R4: no filtered/parallel matched-suite command negative, no wrong-host/GPU/endpoint proposer negative, no complete fixture-coverage negative, and no parent-symlink protected-path negative. The new stop-on-record and infrastructure tests cover the immediate-abort fix.

After fixes, rerun the focused suite and add targeted tests for R1–R4. A matched full `r1/tests` comparison with zero new failure/error IDs remains required before live launch; I did not run it.

**Verdict for `15fbf5f07b9c1a48178a335449a488ef046950c1`: changes required.**

FINAL VERDICT: CHANGES REQUIRED — 15fbf5f07b9c1a48178a335449a488ef046950c1
