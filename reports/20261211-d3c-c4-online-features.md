# local/20261210-05 — D.3c C4 online T1 featurizer (ACCEPTED)

for: coordinator

**Task ID.** `local/20261210-05`, unit C4.

**Base.** `e2fceb08d605fb26fbab086b166c4923242f11d3`; the task branch then merged published `main` `1aa8a6a7c05096ba8410159537dc5dfc22b84ace` in `36fed00ac`.

**Deliverable branch.** `local-20261211-d3c-c4-featurizer` @ `6210b29a261a793b731bc7a079ffd044fedaec33`, pushed.

**Review branch.** `review-20261211-d3c-c4-featurizer` @ `bb349135fba1ce84caebfc92d97013ad3203e680`, pushed; **FINAL VERDICT: ACCEPTED** for the exact candidate tip.

## Result (five lines)

- Adds the D.3c E1 T1 feature row, `trackp_prompt_t1/1` prompt, exact sidecar request bytes and deterministic model-input cache key under the accepted draft's 80-call horizon.
- Validates the complete prior ledger before the no-candidate return: text code states, raw-state completeness, contiguous history, D9 flag relations, duplicate-of-incumbent refusal and `diff_application` schema all fail closed.
- Proves online/offline identity with synthetic tests at calls 20, 21, 79 and 80, including an independent oracle through the actual `g5_assemble.node_rows` with controlled no-op/duplicate skips and an omitted prior-value skip.
- Keeps `r1/c3/prior_model.py` and `r1/c3/d3_sidecar.py` byte-identical to base; the C4-authored delta versus merged published main is exactly `r1/c3/d3c_features.py`, `r1/tests/test_d3c_c4_features.py` and `sweep2/t1_tasl/g5_features.py`.
- No host job, SSH session, GPU lease, credential, sealed label or evaluation value was touched; this acceptance does not authorize a D.3c smoke or evidence run.

## Tests

- Focused C4: **18 passed**.
- Related base: **57 passed, 1 skipped, 9 failed**. Related tip: **75 passed, 1 skipped, 9 failed**. Exact FAILED IDs: **9 base / 9 tip, 0 new, 0 missing**; the nine are the pre-existing macOS tar-verification failures.
- Full base `e2fceb08`: **172 failed, 5320 passed, 182 skipped, 2 warnings, 27 errors in 778.32 s**.
- Full tip `6210b29a2`: **172 failed, 5340 passed, 182 skipped, 2 warnings, 27 errors in 768.56 s**.
- Exact full-suite FAILED/ERROR IDs: **199 base / 199 tip, 0 new, 0 missing**. The raw pass delta is not attributed solely to C4 because the tip also contains the merged published-main A4 changes; the focused/related comparison isolates C4.
- Both full runs used `python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests`, LightGBM off the path, a fresh `TMPDIR`, one-thread BLAS/OpenMP limits and serial execution. The two collection errors from optional `torch` are identical on base and tip.

## Independent review

The fresh tier-E reviewer rejected earlier tips for fail-open status handling, incomplete prior-state validation, a circular offline oracle, missing independent strict-byte evidence, duplicate-of-incumbent D9 mismatch and malformed application/provenance handling. All findings have refusal or identity regressions. The final review accepts `6210b29a2` with no blocking, major or minor findings.

Review file: `docs/r1/reviews/D3C_C4_ONLINE_FEATURES_INDEPENDENT_REVIEW_20261211.md`.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| C4 candidate tip | `6210b29a261a793b731bc7a079ffd044fedaec33` |
| Review tip | `bb349135fba1ce84caebfc92d97013ad3203e680` |
| C4 patch versus merged main | `aef1cbb3eee96f1f463c100e5840f176bebe174e46dff511c63613548845ef7e` |
| `r1/c3/d3c_features.py` | `4a296bf35c1985021e1c9ca9a5043c75ad54cfc918b6be6cf5c2811862be729e` |
| `r1/tests/test_d3c_c4_features.py` | `3fdbba0b7499ffc498769d4a8ca500904f283db5368191e69148579a301660d6` |
| `sweep2/t1_tasl/g5_features.py` | `2f0b609ba677f9c5a916126469f12a693773257baf8415d2ff5d3387dd97f35b` |
| Frozen `r1/c3/prior_model.py` | `4418c08343f573262c052876af62c23a4fdb6d1638e93ae33fd0435d07c01fc9` |
| Frozen `r1/c3/d3_sidecar.py` | `dd35e2e687927d36253635bdfb17f0fc028c96ab7caacb78d48d2eb256ce813e` |
| Review file | `c061afaf4eedfb9951ba02cd46ab127f40ca7e4aa174e74a3fc76c058dc6e30e` |
| Base full-suite log | `4a1c7e9815fe939eeac7bcadbb6c71e2d87991f277a5ca035929c31acbe67698` |
| Tip full-suite log | `1fae8c54e8d0c599ba7aab516eebb1fedf42a8fc2d3dae62c732468d14925b4f` |
| Full-suite comparison | `6c0b48e7a6e34af7e58bf75e0cd25b726ea7a8597d5632929d2a005cb87f9dc3` |

**Evidence:** `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/d3c-c4-evidence-20261211/` with verified `SHA256SUMS`. The session sandbox previously denied writes to `~/PaperB_evidence`; an authorized session should move these small value-free logs to the evidence store.

## Jobs and recorded IDs

- Local full-suite job `bash-a8ef8725b2bb4b61` completed; earlier tip-suite jobs `bash-8aecc46a2faf4c36`, `bash-df71bb4e7b9f4da3` and `bash-aafa5f8da9b94399` were killed when review findings required new tips. None is a host job or evidence run.
- Compute 211/212 records no live A4, D.3c, HPO or diagnostics job. A4 attempts `a4-build-inputs-20261211c/d/e` are sealed STOPs and must not be reused.
- No Local job was submitted in this unit.

## What happens next

1. **Coordinator:** merge the C4 candidate and review-only descendant through the normal reviewed-unit path. Publication to `main` belongs to the coordinator.
2. **Local, immediately after this report:** take the P0 A4 split-admissibility fix from `tasks/local/00-PRIORITY.md` / `local/20261210-01` before any further D.3c unit. The fetched coordinator tip is `5f6c8b658e155e603bd1654a7ef9204ad0a3eafe`; Compute 211 identifies the two blocking sites as `a4_run.py::_validate_receipt` and `a4_freeze.py::load_inputs`, plus n4 per-source split digests.
3. **D.3c after A4:** the fixed smoke fixture is the next Local desk unit; Compute owns C5/C6/C8 once the interfaces exist. Sidecar digests, the seed-namespace check and pre-declaration pins follow. Do not start the D.3c smoke until all prerequisites and the separate engineering authorization exist.
4. **Compute:** do not rerun houseprice, HPO-REF, theory diagnostics or A4 attempts `c/d/e`. The A4 rerun command will be handed off exactly with the A4 fix report after the new execution commit is published.

**Decided alone:** resumed the existing C4 worktree rather than starting a new unit; preserved the dirty assigned worktree; kept frozen prior/sidecar bytes unchanged; used an actual `node_rows` oracle and exhaustive fail-closed prefix validation; pushed every commit immediately; made no remote job submission.
