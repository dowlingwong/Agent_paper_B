# Independent Tier-E review — D.3c seed namespaces

## Target and scope

- Task: `local/20261210-05`, ordered unit (4), D.3c seed-namespace check.
- Candidate branch: `local-20261211-d3c-seed-namespaces`.
- Exact reviewed tip: `7cfb99b4c87f3ccf76748a16a3595e7870e7c883`.
- Reviewed tip tree: `432bffe137151edfcaddfca4e9d2cf774a1df9e8`.
- Base: `831672570512ea52c7f3ab5fcacb9470257610dd`, the merge of accepted sidecar `d514a6259e3aadc717361bf84b414b29f32decb2` with published main `8ca9f302cff69940f9906e5aaa5addea28f0a00b`.
- Review branch: `review-20261211-d3c-seed-namespaces`.
- Scope: the complete three-file addition in `r1/c3/d3c_namespaces.py`, `r1/tests/test_d3c_namespaces.py`, and `docs/r1/reports/d3c_seed_namespaces_20261211.json`.
- Recheck history: the prior review commit `2f02c8f5e5ad12542e1668beee57317561164682` recorded `CHANGES REQUESTED` at `546ae9bf6b0e6e9f51c2db01f84d068f0513fc7a`. Local merge `ddaf2e9a6e84b36e1010dd07794ebef6aa7c8051` combines that review with revised candidate `7cfb99b4c`; the three candidate files in the merge are byte-identical to `7cfb99b4c`.

The reviewer did not write or edit candidate code, tests, or the record. Recheck used the exact revised diff, the D.3c draft and smoke specification, the published Paper B/Paper C registries and E2 extension, the pinned P3 mapping, one focused pytest run, and synthetic temporary registry probes. No label, test-partition, evaluation, sealed, host, or job data was read. No matched full suite was started.

## Verdict

**FINAL VERDICT: ACCEPTED CONDITIONAL ON MATCHED FULL SUITE**

The blocking B1 and minor M1 findings from the first review are resolved at `7cfb99b4c`. No blocking issue remains in the revised checker. Final acceptance requires a matched full base/tip suite on this exact candidate with the accepted D3c harness and zero new failures or errors relative to the base. The root coordinator will run that suite after this recheck.

## Findings and disposition

### B1 — Resolved: claim coverage is now required and fail-closed

`_registry_ranges` now requires `paper_c_claims` to be a list (`r1/c3/d3c_namespaces.py:142-144`). Each claim must name a declared Paper C parent and carry an integer scalar `value` inside that parent's half-open range (`:151-157`). The scalar value is also appended as a checked singleton range (`:158`). The committed registry now records 81 checked ranges: the prior 72 plus nine scalar claim values.

The added regression test removes `paper_c_claims` and moves a fixture claim value to `71001`; both paths refuse. Independent probes against the real registry metadata likewise refused a missing claims section and an out-of-parent `esyn_rng_root.value = 71001`.

### M1 — Resolved: extension parents and containment are validated

The extension parent set now contains only `paper_c` names (`r1/c3/d3c_namespaces.py:132`). A reservation with a Paper B or unknown parent refuses (`:134-135`), and its half-open range must satisfy `parent.lo <= lo < hi <= parent.hi` (`:136-140`). Added regressions cover both a Paper B parent and an out-of-parent range. Independent probes confirmed both refusals.

### m1 — Minor, nonblocking: some refusal paths remain manual-only tests

The revised focused file now commits regressions for the four B1/M1 probes. It still does not commit separate cases for a missing registry file, a Paper C range collision, a claim-index collision, or the closed upper endpoint of a reserved interval. The reviewer exercised all four directly during this recheck and observed the expected refusals. This is a test-coverage note only; no blocking code issue remains.

**Major findings: none. Blocking findings: none. Minor findings: m1 only.**

## Accepted checks

1. **Production and smoke formulas — correct and unchanged.** The three inclusive instance blocks are exactly `71001–71012`, `71013–71024`, and `71025–71036` on `mlab_cifar10`, `mlgym_fmnist`, and `mlgym_breakout_minatar`. The checker implements `72001 + 10i + k` for `k = 0..9`, `73001 + 160i + 2(j-1) + p` for `j = 1..80` and `p = 0..1`, smoke instances `79001/79002`, and `79201 + 160i + 2(j-1) + p` for smoke index `i = 0..1`. Boundary tests give audit `72001..72360`, verify `73001..78760`, and smoke verify `79201..79520` with the declared cardinalities.
2. **Half-open versus closed semantics — correct.** Paper B, Paper C, extension, scalar-claim, and claim-index ranges use half-open bounds. D.3 reserved intervals remain closed. A registry range ending at `71001` passes, one beginning at `71001` refuses, and an injected closed reserved singleton `(71012, 71012)` refuses.
3. **Full registry coverage — correct.** The committed registry contributes 45 Paper B ranges, 5 Paper C ranges, 12 E2 extension reservations, 9 scalar claim values, and 10 claim-index ranges, totaling the recorded 81.
4. **Internal and injected collision checks — correct.** The seven declared blocks are pairwise disjoint. Injected internal, reserved, Paper B, Paper C, claim-index, and extension collisions refuse. The revised manual probes reconfirmed Paper C, claim-index, reserved-upper-bound, and missing-file refusals.
5. **P3 node mapping — correct.** The hard-coded three-node roster and suite values agree with `p3_split.T1_SUITES`: `mlab_cifar10 -> MLAgentBench`, `mlgym_fmnist -> MLGym`, and `mlgym_breakout_minatar -> MLGym`.
6. **Deterministic committed record — correct.** A fresh checker invocation produced bytes identical to the committed JSON. Both files have SHA-256 `ca8bdb13b8d7d3efb4099bbdf7bfd8a206911f5574e760bebc30291c10e0c4c0`.
7. **Frozen/signed scope — correct.** The revised candidate delta still contains exactly the three authorized new regular files and no deletions or mode changes. `git diff --check 83167257..7cfb99b4` passed. The registries, `d3_analysis.py`, `p3_split.py`, authorization documents, and frozen report inputs are unchanged from the base.
8. **Data boundary — accepted for the reviewed path.** The checker's data inputs are only the two seed registries and the code bytes it hashes for itself, `d3_analysis.py`, and `p3_split.py`. The reserved sweep universe is computed from node names and seed arithmetic. Importing `analysis_guard` only imports `r1.harness` definitions; no harness checkout, host inventory, scheduler/job state, label, test, evaluation, or sealed payload is accessed.

## Evidence

### Focused suite and deterministic record

Command (run once on the revised candidate):

```text
TMPDIR=<fresh /tmp/d3c-seed-recheck.B8E5XB> PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 /Users/wongdowling/anaconda3/bin/python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_namespaces.py
```

Result: **19 passed in 1.04s**.

A separate invocation of `python -m r1.c3.d3c_namespaces` under the same fresh `TMPDIR`, no-bytecode, and one-thread limits was compared with `cmp` against the committed record: **byte-identical**.

### Synthetic registry probes

Each probe used temporary JSON derived only from registry metadata; no outcome or label data was used.

| Probe | Observed | Required |
|---|---|---|
| Missing `paper_c_claims` | REFUSE — claims section missing or malformed | REFUSE |
| Claim scalar `value = 71001` outside parent | REFUSE — value lies outside parent | REFUSE |
| Extension with Paper B parent | REFUSE — unknown Paper C parent | REFUSE |
| Extension `[71050,71060)` outside Paper C parent | REFUSE — lies outside parent | REFUSE |
| Paper C collision `[71001,71002)` | REFUSE at `71001` | REFUSE |
| Claim-index collision `[71001,71002)` | REFUSE at `71001` | REFUSE |
| Closed reserved singleton `(71012,71012)` | REFUSE at `71012` | REFUSE |
| Missing registry file | REFUSE — cannot read seed registry | REFUSE |

### Matched full suite

No matched full suite was started during this recheck, as instructed. The earlier root-owned job `bash-503395938b414178` was for superseded tip `546ae9bf6` and cannot finalize this revised candidate. Root will restart the matched base/tip comparison for exact tip `7cfb99b4c87f3ccf76748a16a3595e7870e7c883` with accepted D3c harness `0af0a49c`.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| Base commit | `831672570512ea52c7f3ab5fcacb9470257610dd` |
| Exact reviewed tip | `7cfb99b4c87f3ccf76748a16a3595e7870e7c883` |
| `r1/c3/d3c_namespaces.py` | `72dbf25d3fbcd7e6225c6149a8209dec70b176977dd2b8a141e0fc5dae6dc165` |
| `r1/tests/test_d3c_namespaces.py` | `bcda8f8c542c5b2818439eb96b6d9dfa0cede56bbedd699d7bd148beb01c04f0` |
| `docs/r1/reports/d3c_seed_namespaces_20261211.json` | `ca8bdb13b8d7d3efb4099bbdf7bfd8a206911f5574e760bebc30291c10e0c4c0` |
| `paperC/seeds/registry_v1.json` | `e1f57ddd7d4c627fcbf9e5548b169efd4f890e8708a56c75b5461b5179fdc733` |
| `paperC/seeds/registry_e2_extension_v1.json` | `de958af79eb73647f795305bcfe5a309ef55116fafc1d6f2cb25eeb7a2cdc68f` |
| `r1/c3/d3_analysis.py` | `e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb` |
| `r1/c3/p3_split.py` | `fd3e436af4729b3588bb3ae4a9b249f74b7eec734293cf2f7b578241b0be2207` |

## Disposition

The revised code delta is accepted conditional on the matched full suite. Finalization requires zero new failures or errors on exact tip `7cfb99b4c` relative to base `831672570512ea52c7f3ab5fcacb9470257610dd`. This review does not authorize a D.3c smoke or production launch.
