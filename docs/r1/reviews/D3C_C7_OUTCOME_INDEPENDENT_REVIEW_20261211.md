# Independent Tier E review — D.3c C7 outcome table, accounting and descriptive analysis

Task `local/20261210-05`. **ACCEPTED for the ENGINEERING_ONLY C7 unit** at exact candidate `21405d93905037a0f9c739d1327efb56b0d3b44d` on base `7cfb99b4c87f3ccf76748a16a3595e7870e7c883`.

| Item | Exact value |
|---|---|
| Final candidate | `21405d93905037a0f9c739d1327efb56b0d3b44d` |
| Base | `7cfb99b4c87f3ccf76748a16a3595e7870e7c883` |
| Accepted harness | `0af0a49c4bee598231ab6f2193d3e25a93838a9b` |
| Review branch | `review-20261211-d3c-c7-outcome` |
| Candidate worktree | `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/d3c-c7-outcome-20261211` |
| Accepted harness worktree | `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/d3c-harness-20261211` |

## Scope and hashes

The candidate diff adds only `r1/c3/d3c_outcome.py` and `r1/tests/test_d3c_outcome.py`. `git diff --check 7cfb99b4..21405d939` passes.

| File | SHA-256 |
|---|---|
| `r1/c3/d3c_outcome.py` | `da298be13b8a38a8339dfa1c3de67484da7a4031cd2d58cc36e65faa717466ca` |
| `r1/tests/test_d3c_outcome.py` | `d4fdc64573ae796e5fb724b4706301567bf4b7b51e6344af81b058a0692e26c9` |

No credential, sealed tree, label file or evaluation-value file was opened. The review used source, synthetic tests, the accepted harness fixture contract and the supplied matched-suite evidence.

## Findings

No open blocking finding remains at the final candidate. The review iterations closed the following substantive issues before acceptance:

1. **Baseline policy is explicit and does not silently select a design.** `counted_in_w` matches accepted C2: the executed baseline is inside `W = 20`. `separate_shared_setup` forbids per-campaign baseline runs/seconds and baseline ledger entries, requires exactly one ordered receipt per each of the 36 instances, binds its configuration and GPU model to all four arms, and reports the shared charge once. A zero-run campaign is accepted only under the separate policy; counted policy requires an executed baseline.
2. **Accepted harness accounting is represented.** Controller-reported LLM calls may exceed proposal count. `infrastructure_failure_final` is a counted failed proposal, not a stopped campaign. Executed terminal proposals labelled `no_fundable_candidate`, `llm_call_cap` or `worker_runs` are counted once in `executes`; `terminal_no_run` is partition-only and `unfundable` counts every no-fundable decision. Complete verify blocks require an executed OK, non-terminal kept/discarded proposal.
3. **Configuration and outcome provenance is fail-closed.** Start/final hashes derive only from executed run-record `code_state_sha256` values. A configuration hash in `final_outcome` is refused. Decision/outcome-kind mappings are enforced for baseline, kept, discarded, divergent, infrastructure-failure and terminal decisions. The final hash must equal the last kept run state, or the start state when nothing was kept.
4. **Verify policy is explicit and namespace-bound.** A0 is verify-less and cannot declare seeds, a call index or a verify block. Controlled arms share one table policy. `per_call` derives the declared instance/call pair; `fixed_pair` requires an authorized call index and exact `N.verify_seed` pair, records all 36 pairs, enforces cross-arm consistency and rebinds the mapping on table load and analysis. Verify schema, planned/actual runs, pair records, seeds, values and four-run charge are validated.
5. **Roster, audit and hardware checks are complete for this unit.** The table must contain exactly 144 rows in A0/A2/A3/A5 × node × inclusive instance-seed order. Production instance, audit and verify namespaces exclude smoke seeds. Audit rows require ten exact audit seeds, finite metrics, matching start/final hashes, matching GPU model and the pinned node metric direction. Identical start/final configurations require zero delta for every audit seed. Arms of one instance share GPU model and direction.
6. **Termination and descriptive analysis are sound.** `ended_on` follows the accepted precedence: over-cap refusal, `worker_runs` at `W`, otherwise `llm_call_cap` at 80, otherwise controlled-arm `no_fundable_candidate` with the required final ledger decision. The analysis uses paired whole-instance differences within node, one PCG64 stream in declared node/contrast order, 10,000 default draws and linear 95% percentile intervals. It emits no Holm, p-value or verdict. The analysis writer validates exact nested schemas and recursively refuses confirmatory keys.
7. **CLI and write-once behavior are adequate.** Build and analyse require the sigma source bytes; the source hash and values are checked before use. Outputs use exclusive create, are validated before writing, and partial writes are removed. The CLI returns a JSON protocol failure and exit status 2 on refusals.

### Non-blocking observations

- `build_row` is an accounting helper; full table construction, loading and writing apply `_check_row` and table-level invariants.
- `_check_verify` compares `r` and `charged_worker_runs` by value rather than explicit integer type; the accepted harness emits integers and the semantic charge is fixed at four.
- `_validate_analysis` is primarily a schema guard for writer-produced reports; it does not recompute descriptive statistics from a table. CLI analysis always generates the report through `analyse`.

## Test evidence

### Independent focused C7 run

Run once after matched-suite completion, from the exact candidate worktree:

```text
TMPDIR=/tmp/d3c-c7-review.BnW1Lb
AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/d3c-harness-20261211
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PYTHONDONTWRITEBYTECODE=1
python -m pytest -q -p no:cacheprovider r1/tests/test_d3c_outcome.py
```

Result: **43 passed in 2.89s**, exit status 0. Fresh `TMPDIR`, no cacheprovider and one-thread BLAS/OpenMP settings were used. Log: `/tmp/d3c-c7-review.BnW1Lb/pytest.log`, SHA-256 `b093bae8d96642983c1f1ddda735a55df2fbd90b9b429e2fc733371eca6ddf42`.

### Matched full-suite evidence

Supplied job `bash-15177cce25e64225` completed at the exact final candidate.

| Lane | Commit | Passed | Failed | Skipped | Warnings | Errors |
|---|---|---:|---:|---:|---:|---:|
| Base | `7cfb99b4c87f3ccf76748a16a3595e7870e7c883` | 5392 | 173 | 183 | 2 | 27 |
| Tip | `21405d93905037a0f9c739d1327efb56b0d3b44d` | 5435 | 173 | 183 | 2 | 27 |

The exact FAILED/ERROR ID sets contain 200 IDs in each lane: **0 new, 0 missing**. The suite return code is 1 because the same 200 baseline failures/errors remain; this is not a C7 regression.

Evidence root: `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/d3c-c7-final-evidence-20261211`.

| Evidence file | SHA-256 |
|---|---|
| `suite-summary.json` | `7b02a28ce3825ad7efd68277af40b96c01c08303aee812af790f79c353e4059b` |
| `base.log` | `b850690c70b87949979cb07f2b8e346f30495080ecdd965b65eebfa2d56da6f6` |
| `tip.log` | `70f2a02dd911303fec72e3ab7362c7caf7ede92bd0aa667c6bf5f3db49aad677` |
| `base-failure-ids.txt` | `6a383a62c2ce3d9a8212bb7e6260ea83647dc54f58496f653604f99c91c1905d` |
| `tip-failure-ids.txt` | `6a383a62c2ce3d9a8212bb7e6260ea83647dc54f58496f653604f99c91c1905d` |
| `run_matched_suites.py` | `237467c8900f15ff7e66005f5016bed190e880bfc49bfd6627fcc16316d8955a` |

All six named evidence files above verified against `SHA256SUMS`. The same checksum command reported a mismatch only for unrelated `.DS_Store` metadata (`bd92f56d9293cd35c29b9aeb8129979efa5a16f85770a029180e1b6a8998744e` actual versus `b6bdfe6175dfc174272d4d5be9e2fd4c8fe9ce4ce6e5fca1710a6feefbdb58ae` listed); it is not review evidence and was not used.

## Acceptance boundary and pre-launch conditions

This acceptance is for the engineering unit only. It is not a D.3c launch authorization or an evidence verdict.

- A signed D.3c pre-declaration and launch note must bind the exact module hash and choose `baseline_policy`.
- If `separate_shared_setup` is chosen, the accepted C2 harness still needs a reviewed adaptation that emits baseline-free campaign ledgers and the shared per-instance receipt.
- If `fixed_pair` is chosen, the author must approve reuse of one authorized pair instead of the draft's fresh per-call pairs; `per_call` requires harness support for per-step seed selection.
- The final evidence run must use the chosen, authorized policies and exact pins. No confirmatory inference is assigned by this module.

FINAL VERDICT: ACCEPTED @ 21405d93905037a0f9c739d1327efb56b0d3b44d
