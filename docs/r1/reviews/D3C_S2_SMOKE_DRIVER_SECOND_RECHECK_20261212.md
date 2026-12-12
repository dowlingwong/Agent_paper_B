# D.3c S2 live smoke driver — second independent recheck

**Task:** `local/20261210-05` · D.3c S2 live smoke driver  
**Classification:** `ENGINEERING_ONLY` · static recheck plus requested focused tests  
**Primary candidate rechecked:** `22487c941f79970c183e9a6e9ac95180560fe6f3`  
**Final addendum included:** `ea6332d707a8343665b9a1958836c414a2c74cf3`  
**Candidate base:** `33e4625f6af8b04a4745f08508b0440cef783d47`  
**Review branch HEAD used for final tests:** `5cd3118fd08662dbc78e09db16ac009800cef241` (merge of the addendum)  
**Prior records preserved:** `3f67d4518efec8642375f226999392a5818c3f4f` and `b682c4810e1be119c72426398024595552ec51ce`

## Scope and evidence

Reviewed the full `643283b0..22487c941` hardening delta and the final `22487c941..ea6332d7` addendum. The implementation changes are confined to `r1/c3/d3c_smoke.py`, `r1/c3/d3c_runner.py`, and the two S2 test files. I re-read the hardened driver/runner/tests and the relevant accepted C7/harness behavior. `git diff --check` passed.

Focused runs, each with a fresh temporary directory and no concurrent full suite:

```text
TMPDIR=/tmp/d3c-s2-second-recheck.LHiya4 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/harness-100dd560 /Users/wongdowling/anaconda3/bin/python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_smoke.py r1/tests/test_d3c_smoke_harness.py r1/tests/test_d3c_runner.py
```

Result on `22487c941`: **51 passed, 1 skipped in 21.09s**.

After merging `ea6332d7`, the same command with `TMPDIR=/tmp/d3c-s2-final-recheck.Jt5NkA` returned **51 passed, 1 skipped in 21.68s**. The skip is the Linux `/proc` test on macOS. The worktree remained clean.

I did not run the full suite or access any host, GPU, lease, model, network service, live smoke, or label/test/evaluation data. I made no implementation edits.

## Status of the previous recheck findings

| Prior finding | Second recheck status |
|---|---|
| R1 C7 smoke verify validation | **Closed.** C7 now uses `production=False`, with explicit smoke pair/planned-run checks. |
| R2 A5 empty-forecast counting | **Closed.** Ledger counting now requires a nonempty forecast digest. |
| R3 final-seal PASS invalidation | **Closed.** A canonical PASS is renamed invalid before STOP sealing. |
| R4 data snapshots/frozen code | **Closed.** Non-data code manifests include frozen code, data must be an external symlink, C5 uses a code-only copier, and the addendum rechecks frozen/full code at runner admission. |
| R5 authority-file TOCTOU | **Closed.** Note/addendum/runtime/launch/constants and receipt semantic validators hash and parse the same bytes; the addendum removes the remaining receipt double-read. |
| R6 receipt semantics | **Partially closed.** Suite ID/count reconciliation and fixture tree-to-commit binding improved, but launch-tree binding, full-suite command validation, and fixture coverage remain open. |
| R7 admission/proposer/memory/isolation | **Partially closed.** Relative own-PID checks, proposer health/models, cgroup reserve attestation, and isolated-node refusal were added, but the memory check is unit-incorrect and proposer/FMNIST identity semantics remain incomplete. |
| R8 co-tenancy/timing/infrastructure | **Partially closed.** Inference-time sampling and sealed timing intervals were added, but unknown sidecar memory fails open and infrastructure losses do not immediately abort. |
| R9 STOP context | **Closed.** Attempt/pins/failed unit and timing/admission context are present; the shared-loss `done` boundary still needs correction (N1). |
| R10 prior-attempt receipt | **Partially closed.** A bound receipt and ordered attempt list are required, but prior launch IDs and seals are not verified. |

## Remaining blocking findings

### N1 — Infrastructure failures can still PASS, and shared-resource loss does not abort immediately

The driver passes `max_infra_reruns=0` (`r1/c3/d3c_smoke.py:1334`), but the accepted harness records an ordinary proposal `infrastructure_failure_final` and continues to the next manager call/run (`src/autoresearch/trackg/campaign_v2_diff.py:753-759`, `:1084-1105` in harness `100dd560`). C7 explicitly counts such proposals as failed rather than rejecting them (`r1/c3/d3c_outcome.py:520-536`). `validate_smoke_campaign` computes the account but never checks `account["failed_proposals"]` (`d3c_smoke.py:1397-1398`, `:1422-1430`). An attempt with worker infrastructure losses can therefore reach a capped end and receive PASS.

Shared-resource loss is also delayed: `TimedRunner` sets `state["shared_resource_loss"]` and returns the infrastructure outcome (`d3c_smoke.py:1259-1262`), so the harness can continue charging later proposals. The driver checks the flag only after the whole campaign returns, and it appends the campaign to `done` before that check (`:1450-1453`). The root STOP can therefore list the unresolved shared-loss campaign as completed.

**Required fix:** abort the attempt on the first infrastructure failure while preserving its run record/charge, prevent any subsequent manager call or worker dispatch, and do not mark the failed campaign complete. Add ordinary-infrastructure and mid-campaign shared-loss tests asserting immediate STOP and no later charges.

### N2 — The cgroup reserve check compares bytes to MiB and uses the wrong reserve

`_validate_live_runtime` computes `required_mib` as worker + sidecar + headroom in MiB, then compares it directly to `int(memory_max)` in bytes (`r1/c3/d3c_smoke.py:531-534`). Any realistic byte value is much larger than the MiB number, so the check is ineffective. It also compares the worker cgroup limit to total card placement reserve rather than the signed worker reserve.

The focused resource test still uses an 8G limit with a 16,000 MiB worker requirement (`r1/tests/test_d3c_smoke_harness.py:146-171`) and does not exercise `_validate_live_runtime`.

**Required fix:** compare `memory_max` to the signed worker reserve converted to bytes (and validate the runtime worker limit against that reserve). Keep total worker+sidecar+headroom fit in placement admission, not in the worker-cgroup limit check. Add unit and boundary tests.

### N3 — The final-fixture receipt is not bound to the launch tree and does not prove fixture coverage

`_validate_final_fixture_receipt` verifies that `candidate_tree` matches the receipt's own `candidate_commit` (`r1/c3/d3c_smoke.py:399-407`) but never compares it to `spec.paper_commit`'s tree. The final `_git_ancestor` check (`:412`) allows a stale ancestor receipt with a different tree. The receipt schema also attests only `pass`, two pytest counts, and `distinct_verify_pairs`; it has no evidence fields for the required parse/apply/no-op/duplicate/E1/verify/E2 fixture, feature-byte identities at calls 20/21/79/80, noise-floor/T0 checks, or audit-readiness checks (`:390-411`).

**Required fix:** require the receipt candidate tree to equal the signed launch tree (or the exact candidate commit), and strictly validate the complete fixed-fixture coverage receipt. Add stale-ancestor and missing-coverage negatives.

### N4 — A focused suite can be accepted as the matched full suite

`_validate_matched_suite_receipt` accepts any command string containing `r1/tests` (`r1/c3/d3c_smoke.py:424-426`). A command such as a single `r1/tests/test_d3c_smoke.py` run satisfies the check. ID/count reconciliation is now sound, but it does not establish that the command ran the full matched suite.

**Required fix:** validate the exact reviewed full-suite command/path and environment, and reject focused or partial commands. Add a focused-command-negative test.

## Remaining major findings

### N5 — Live proposer health/models does not establish the authorized proposer identity

`_validate_live_proposer` checks `/health` status and that `/models` contains the model ID (`r1/c3/d3c_smoke.py:221-237`). It does not verify the TASL-7 host, proposer GPU UUID/lease, model-file hash, server-build hash, thinking-off state, schema, or cache behavior. Those fields remain static assertions in the identity file (`:643-655`). A different server exposing the same model ID can pass.

**Required fix:** bind a trusted proposer host/GPU/lease receipt and live server/build/model identity (or an equivalently reviewed identity channel) before manager calls.

### N6 — Prior-attempt rows are not verified against the launch or their seals

`_validate_prior_attempts` checks ordered attempt numbers, nonempty launch IDs/roots, hex seal hashes, and root non-aliasing (`r1/c3/d3c_smoke.py:440-454`). It does not require prior `launch_id == spec.launch_id`, verify that prior roots exist, or recompute their `SHA256SUMS`/seal hashes. A receipt for another launch or a fabricated prior seal passes.

**Required fix:** require the same authorized launch/unit, verify each prior root and seal digest, and reject duplicate/aliased roots. Add wrong-launch and bad-seal negatives.

### N7 — Unknown sidecar memory still fails open as zero

`_sample_sidecar_memory` returns `0` when nvidia-smi reports a nonnumeric memory value (`r1/c3/d3c_smoke.py:985-1001`); the co-tenancy monitor does the same for the sidecar (`:935-940`). The summary does not require a positive measured peak. An unknown measurement can therefore produce a PASS with `sidecar_peak_memory_mib: 0`.

**Required fix:** treat unknown/unavailable sidecar memory as a monitoring failure and STOP; add an N/A-memory test.

### N8 — The node spec is checked for isolation but not for FMNIST semantics

`build_campaign_factory` checks the pinned raw hash and `node_spec.isolation` (`r1/c3/d3c_smoke.py:1199-1204`) but not `node_spec.name == "mlgym_fmnist"`, suite, metric name/direction, run budget, or agreement with `spec.metric_directions`. A signed isolated non-FMNIST node spec could run under FMNIST campaign IDs and seeds.

**Required fix:** validate the node name/suite/metric/budget against the signed FMNIST launch fields before factory construction. Add a wrong-node negative.

### N9 — Protected-path validation is incomplete and lexical

`_read_file_bytes` rejects symlinks and `r1_sealed`, but not test/evaluation/label names (`r1/c3/d3c_smoke.py:69-80`). `_refuse_protected_runtime_path` checks only lexical `path.parts` (`:83-101`) and is applied only to selected runtime artifact paths (`:634-639`), not to the note/addendum/runtime/launch or receipt paths. A parent-directory symlink can also bypass the lexical protected-name check.

**Required fix:** apply a resolved-path protected-boundary policy before every authority/receipt/runtime read, with explicit reviewed exceptions for code pins and the synthetic fixture. Add a parent-symlink bypass test.

## Minors and residuals

- The summary still lacks explicit `classification: ENGINEERING_ONLY` / `evidence_authority: false` fields (`r1/c3/d3c_smoke.py:1661-1677`).
- `out_root` is not required to be outside the paper checkout, harness, or node tree (`:1583-1595`).
- Note signature/date handling remains attestation-only (`:288-292`), and the independent-review commit is not verified as an existing accepted review object.
- The sidecar port-free check remains pre-start only (`:750-766`), and `stop()` signals only the direct process (`:809-825`).
- Proposer intervals time the HTTP transport, not full prompt construction/parsing (`:1301-1307`).
- Runtime/receipt JSON parsers still accept duplicate keys and most unknown keys.

## Closed behavior confirmed

- Single-read hash/parse for authority files and receipt semantic validation, including the `ea6332d7` addendum.
- C7 `production=False` plus explicit per-call smoke verify law.
- A5 empty-forecast filtering and zero/counter reconciliation.
- Complete non-data node-code manifest including frozen code; external data symlink required; code-only C5 snapshots.
- Per-admission harness frozen-pin and initial full-code manifest rechecks in `TimedRunner.__init__` (`r1/c3/d3c_smoke.py:1226-1235`).
- Canonical PASS invalidation on terminal failure (`:1686-1690`).
- Matched-suite FAILED/ERROR ID and count reconciliation (`:427-437`).
- Final-fixture candidate tree-to-commit binding (`:399-407`).
- Namespace precondition result retained in summary/STOP (`:1667`, `:1705`).
- Relative own-PID validation (`:545-554`).
- Proposer health/model preflight (`:221-237`).
- Sidecar inference-time memory sampling and sealed forecast/worker/proposer intervals (`:1272-1291`, `:1670-1672`).
- No in-attempt retry via `max_infra_reruns=0` (`:1334`), subject to N1's delayed-abort defect.
- Structured STOP context with attempt, commits, pins, failed unit, admissions, and timing (`:1696-1712`).

## Tests reviewed and requested recheck

The final focused suite passes **51 tests with 1 platform skip**, but it does not cover N1–N9: no ordinary-infrastructure PASS negative, no immediate shared-loss abort test, no live-runtime memory-unit test, no stale final-fixture tree negative, no focused-command-as-full-suite negative, no proposer host/GPU identity test, no prior-seal verification test, no unknown-sidecar-memory test, no wrong-node test, and no resolved protected-path test. The final addendum also has no dedicated focused regression test.

After fixes, rerun the focused suite and add targeted tests for N1–N9. A matched full `r1/tests` comparison with zero new failure/error IDs remains required before live launch; I did not run it.

**Verdict for `22487c941f79970c183e9a6e9ac95180560fe6f3` including `ea6332d707a8343665b9a1958836c414a2c74cf3`: changes required.**

FINAL VERDICT: CHANGES REQUIRED — 22487c941f79970c183e9a6e9ac95180560fe6f3 (including ea6332d707a8343665b9a1958836c414a2c74cf3)
