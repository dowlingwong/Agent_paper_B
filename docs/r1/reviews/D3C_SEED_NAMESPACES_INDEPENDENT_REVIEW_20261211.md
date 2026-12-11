# Independent Tier-E review — D.3c seed namespaces

## Target and scope

- Task: `local/20261210-05`, ordered unit (4), D.3c seed-namespace check.
- Candidate branch: `local-20261211-d3c-seed-namespaces`.
- Exact reviewed tip: `546ae9bf6b0e6e9f51c2db01f84d068f0513fc7a`.
- Reviewed tip tree: `a4478bdddbd6a65c7c1eeda5cad99fd31a35170c`.
- Base: `831672570512ea52c7f3ab5fcacb9470257610dd`, the merge of accepted sidecar `d514a6259e3aadc717361bf84b414b29f32decb2` with published main `8ca9f302cff69940f9906e5aaa5addea28f0a00b`.
- Review branch: `review-20261211-d3c-seed-namespaces`.
- Scope: the complete three-file addition in `r1/c3/d3c_namespaces.py`, `r1/tests/test_d3c_namespaces.py`, and `docs/r1/reports/d3c_seed_namespaces_20261211.json`.

The reviewer did not write or edit candidate code, tests, or the record. Review used the D.3c draft and smoke specification, the published Paper B/Paper C registries and E2 extension, the pinned P3 mapping, read-only source/diff inspection, one focused pytest run, and synthetic temporary registry probes. No label, test-partition, evaluation, sealed, host, or job data was read. The root-owned matched full-suite job was not duplicated or polled.

## Verdict

**FINAL VERDICT: CHANGES REQUESTED**

The seed arithmetic, range-boundary semantics, actual committed-registry audit, P3 mapping, and deterministic record are correct. However, the checker is not fail-closed for incomplete or malformed registries: it can return `PASS` after omitting the entire `paper_c_claims` section, and it can return `PASS` when a registered scalar claim is moved outside its parent block to a colliding D.3c seed. Those behaviors violate the required full-registry and malformed/missing-refusal contract. A matched full-suite pass on this tip would not remove this blocking issue.

## Findings

### B1 — Major / blocking: claim coverage can be silently omitted, including a colliding scalar claim

`_registry_ranges` defaults a missing `paper_c_claims` section to `[]` (`r1/c3/d3c_namespaces.py:138`). A synthetic registry with that section deleted returned `PASS` with only 62 checked ranges instead of 72. The checker therefore certifies an incomplete inventory rather than refusing it.

The same function validates claim `index_ranges` but never validates a claim's scalar `value` against its named `block` parent, nor adds that scalar to the checked ranges. In a synthetic copy of the real registry, changing `esyn_rng_root.value` from `60001` to the D.3c instance seed `71001` still returned `PASS` with `ranges_checked == 72`. The collision is invisible because the checker assumes the parent range covers every claim value. The committed-record equality test would notice an accidental default-file deletion of `paper_c_claims` unless the record were also regenerated, but it does not make the checker fail closed and does not cover this out-of-parent scalar case because the range count stays 72. The real committed registry is internally valid, but the required malformed-registry refusal is absent.

Required fix: require `paper_c_claims` to be a list; validate each claim's `name`, `block`, and integer `value`; require the block to be a declared Paper C block and the value to lie in its half-open parent range, or explicitly check every scalar claim value. Add regression tests for a missing claims section and an out-of-parent scalar claim at `71001`.

### M1 — Minor: extension parent and containment validation is incomplete

The extension parent set is built from both `paper_b` and `paper_c` names (`r1/c3/d3c_namespaces.py:132`), and the reservation range is not checked against its parent's bounds. Synthetic extensions returned `PASS` both when a reservation named a Paper B parent (`e2e_worker_seed_999`) and when a `paperc_instances` reservation used `[71050, 71060)`, outside that parent. The absolute reservation range is still collision-checked, so this is not a second direct collision blind spot, but it accepts malformed E2 registry structure.

Required fix: require an extension parent to be a `paper_c` block and require `parent.lo <= reservation.lo < reservation.hi <= parent.hi`, preserving half-open semantics. Add refusal tests for a Paper B parent and an out-of-parent range.

### m1 — Minor: committed tests do not cover several required refusal paths

The focused file covers one internal overlap, one closed reserved collision, a Paper B half-open boundary/collision, one extension collision, malformed range/parent/schema cases, and record equality. It does not commit regression cases for a missing registry file, missing `paper_c_claims`, Paper C or claim-index collisions, an out-of-parent scalar claim, extension parent/containment, or the closed upper endpoint of a reserved interval. The reviewer exercised these paths directly, but the B1/M1 refusals need permanent tests.

## Accepted checks

1. **Production and smoke formulas — correct.** The three inclusive instance blocks are exactly `71001–71012`, `71013–71024`, and `71025–71036` on `mlab_cifar10`, `mlgym_fmnist`, and `mlgym_breakout_minatar`. The checker implements `72001 + 10i + k` for `k = 0..9`, `73001 + 160i + 2(j-1) + p` for `j = 1..80` and `p = 0..1`, smoke instances `79001/79002`, and `79201 + 160i + 2(j-1) + p` for smoke index `i = 0..1`. Boundary tests give audit `72001..72360`, verify `73001..78760`, and smoke verify `79201..79520` with the declared cardinalities.
2. **Half-open versus closed semantics — correct.** Paper B, Paper C, extension, and claim-index ranges use `range(lo, hi)`. D.3 reserved intervals use `range(lo, hi + 1)`. A registry range ending at `71001` passes, one beginning at `71001` refuses, and an injected closed reserved singleton `(71012, 71012)` refuses.
3. **Internal and injected collision checks — correct for the exercised paths.** The seven declared blocks are pairwise disjoint. Injected internal, reserved, Paper B, Paper C, claim-index, and extension collisions all refused at the expected seed. The full committed registry contributes 45 Paper B ranges, 5 Paper C ranges, 12 E2 extension reservations, and 10 claim-index ranges, totaling the recorded 72.
4. **P3 node mapping — correct.** The hard-coded three-node roster and suite values agree with `p3_split.T1_SUITES`: `mlab_cifar10 -> MLAgentBench`, `mlgym_fmnist -> MLGym`, and `mlgym_breakout_minatar -> MLGym`.
5. **Deterministic committed record — correct.** A fresh checker invocation produced bytes identical to the committed JSON. Both files have SHA-256 `82c4f28e3843cc5d575357d6773982b3dd427a3baa63514dd46fdf75eb25d878`.
6. **Frozen/signed scope — correct.** The candidate delta contains exactly the three authorized new regular files and no deletions or mode changes. `git diff --check 83167257..546ae9bf` passed. The registries, `d3_analysis.py`, `p3_split.py`, authorization documents, and frozen report inputs are unchanged from the base.
7. **Data boundary — accepted for the reviewed path.** The checker's data inputs are only the two seed registries and the code bytes it hashes for itself, `d3_analysis.py`, and `p3_split.py`. The reserved sweep universe is computed from node names and seed arithmetic. Importing `analysis_guard` only imports `r1.harness` definitions; no harness checkout, host inventory, scheduler/job state, label, test, evaluation, or sealed payload is accessed.

## Evidence

### Focused suite and deterministic record

Command (run once):

```text
TMPDIR=<fresh /tmp/d3c-seed-review.Cy5MDH> PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 /Users/wongdowling/anaconda3/bin/python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_namespaces.py
```

Result: **17 passed in 1.20s**.

A separate invocation of `python -m r1.c3.d3c_namespaces` under the same fresh `TMPDIR`, no-bytecode, and one-thread limits was compared with `cmp` against the committed record: **byte-identical**.

### Synthetic registry probes

Each probe used temporary JSON derived only from registry metadata; no outcome or label data was used.

| Probe | Observed | Required |
|---|---|---|
| Missing `paper_b` | REFUSE | REFUSE |
| Missing `paper_c` | REFUSE | REFUSE |
| Missing `paper_c_real_reservations` | REFUSE | REFUSE |
| Missing registry file | REFUSE | REFUSE |
| Missing `paper_c_claims` | **PASS, 62 ranges** | **REFUSE** |
| Paper B collision `[71001,71002)` | REFUSE at `71001` | REFUSE |
| Paper C collision `[71001,71002)` | REFUSE at `71001` | REFUSE |
| Claim-index collision `[71001,71002)` | REFUSE at `71001` | REFUSE |
| Extension collision `[72001,72002)` | REFUSE at `72001` | REFUSE |
| Closed reserved singleton `(71012,71012)` | REFUSE | REFUSE |
| Claim scalar `value = 71001` outside parent | **PASS, 72 ranges** | **REFUSE** |
| Extension with Paper B parent | **PASS** | **REFUSE** |
| Extension `[71050,71060)` outside Paper C parent | **PASS** | **REFUSE** |

### Matched full suite

Root reported matched base/tip job `bash-503395938b414178` running with accepted D3c harness `0af0a49c`. The reviewer did not duplicate or poll it. Its result is pending and is not treated as acceptance evidence here. Because B1 is blocking, the current tip requires a registry-validation fix and a new matched comparison after that fix.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| Base commit | `831672570512ea52c7f3ab5fcacb9470257610dd` |
| Exact reviewed tip | `546ae9bf6b0e6e9f51c2db01f84d068f0513fc7a` |
| `r1/c3/d3c_namespaces.py` | `61d69df463f7ebbf97e511ae4c9432a4e52829a5b427fd1281dd42fba93371a5` |
| `r1/tests/test_d3c_namespaces.py` | `6486ff053f55d4d1b27cd5279d99875e5f5548ed6d839346f3621bf9c3fa54a1` |
| `docs/r1/reports/d3c_seed_namespaces_20261211.json` | `82c4f28e3843cc5d575357d6773982b3dd427a3baa63514dd46fdf75eb25d878` |
| `paperC/seeds/registry_v1.json` | `e1f57ddd7d4c627fcbf9e5548b169efd4f890e8708a56c75b5461b5179fdc733` |
| `paperC/seeds/registry_e2_extension_v1.json` | `de958af79eb73647f795305bcfe5a309ef55116fafc1d6f2cb25eeb7a2cdc68f` |
| `r1/c3/d3_analysis.py` | `e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb` |
| `r1/c3/p3_split.py` | `fd3e436af4729b3588bb3ae4a9b249f74b7eec734293cf2f7b578241b0be2207` |

## Disposition

Fix B1 and M1, add the missing refusal regressions, and rerun the focused suite plus a matched full base/tip suite on the revised exact commit. This review does not authorize a D.3c smoke or production launch.
