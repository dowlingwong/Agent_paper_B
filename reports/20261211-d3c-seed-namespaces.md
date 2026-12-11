# local/20261210-05 — D.3c seed-namespace check (DONE, accepted)

for: coordinator

**Task ID.** `local/20261210-05`, ordered unit (4): seed-namespace check against
the full registry and node mapping.

**Base.** `831672570512ea52c7f3ab5fcacb9470257610dd` — accepted sidecar
`d514a6259e3aadc717361bf84b414b29f32decb2` merged with published `main`
`8ca9f302cff69940f9906e5aaa5addea28f0a00b`.

**Deliverable branch.** `local-20261211-d3c-seed-namespaces` at
`7cfb99b4c87f3ccf76748a16a3595e7870e7c883`, pushed.

**Review branch.** `review-20261211-d3c-seed-namespaces` at
`e0d52f10865fa57c177522dd4d3ba79dd3b30a9b`, pushed;
**FINAL VERDICT: ACCEPTED @ 7cfb99b4c87f3ccf76748a16a3595e7870e7c883**.

## Result (five lines)

- Adds a deterministic checker for the D.3c production and engineering-smoke
  instance, audit and verify blocks, with the exact draft/spec indexing laws.
- Checks internal disjointness, the D.3 reserved namespaces, all Paper B and
  Paper C registry ranges, E2 extension reservations, Paper C claim scalar/index
  ranges, and the pinned P3 node mapping.
- Preserves the registry's half-open `[lo, hi)` semantics and the D.3 table's
  closed-interval semantics; malformed registries and every injected collision
  class fail closed.
- Commits a reproducible PASS record with source/code hashes and all block
  min/max/counts. No label, test/evaluation value, credential or host was touched.
- This check does not authorize the D.3c smoke or fill/sign the final pre-declaration.

## Checked blocks

| Block | Min | Max | Count |
|---|---:|---:|---:|
| `mlab_cifar10` instances | 71001 | 71012 | 12 |
| `mlgym_fmnist` instances | 71013 | 71024 | 12 |
| `mlgym_breakout_minatar` instances | 71025 | 71036 | 12 |
| Production audit | 72001 | 72360 | 360 |
| Production verify | 73001 | 78760 | 5760 |
| Smoke instances (`mlgym_fmnist`) | 79001 | 79002 | 2 |
| Smoke verify | 79201 | 79520 | 320 |

The committed record is
`docs/r1/reports/d3c_seed_namespaces_20261211.json`; it checks **81** registered
ranges plus the D.3 reserved table and returns `verdict: PASS`.

## Tests

- Focused suite independently rerun by the reviewer: **19 passed in 1.04 s**.
- Root static checks: `py_compile`, deterministic record byte comparison and
  `git diff --check 83167257..7cfb99b4`: **PASS**.
- Matched full `r1/tests`, serial, fresh `TMPDIR` per lane, no cacheprovider,
  one-thread BLAS/OpenMP, accepted D.3c harness `0af0a49c`, LightGBM absent:
  - Base `8316725705`: **173 failed, 5373 passed, 183 skipped, 2 warnings,
    27 errors**.
  - Tip `7cfb99b4c`: **173 failed, 5392 passed, 183 skipped, 2 warnings,
    27 errors**.
  - Exact FAILED/ERROR IDs: **200 base / 200 tip, 0 new, 0 missing**.
  - Job `bash-daa5da3f28e64e19` completed. The 19 additional passes are the
    seed-namespace tests. Logs and ID lists are retained under
    `reports/20261211-d3c-seed-namespaces-evidence/`.

## Independent review

Fresh tier-E reviewer `d3c-seed-final-reviewer` did not write or edit the
candidate. The reviewer verified the exact three-file addition, all 81 ranges,
closed reserved intervals, formulas, P3 mapping, deterministic record and
matched-suite evidence. Review file:
`docs/r1/reviews/D3C_SEED_NAMESPACES_INDEPENDENT_REVIEW_20261211.md`, SHA-256
`06962b65d17ee14f22e1afc555c6bacf04c5c2b27e3feb57cf361949ee455869`.
The review branch is a review-only descendant of the exact candidate.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| Base commit | `831672570512ea52c7f3ab5fcacb9470257610dd` |
| Candidate tip | `7cfb99b4c87f3ccf76748a16a3595e7870e7c883` |
| Candidate tree | `432bffe137151edfcaddfca4e9d2cf774a1df9e8` |
| Candidate patch versus base | `5bbeb9766acbe576cb175028604eab944f53920b3842e63226f0285365944801` |
| `r1/c3/d3c_namespaces.py` | `72dbf25d3fbcd7e6225c6149a8209dec70b176977dd2b8a141e0fc5dae6dc165` |
| `r1/tests/test_d3c_namespaces.py` | `bcda8f8c542c5b2818439eb96b6d9dfa0cede56bbedd699d7bd148beb01c04f0` |
| Committed PASS record | `ca8bdb13b8d7d3efb4099bbdf7bfd8a206911f5574e760bebc30291c10e0c4c0` |
| Review tip | `e0d52f10865fa57c177522dd4d3ba79dd3b30a9b` |
| Review file | `06962b65d17ee14f22e1afc555c6bacf04c5c2b27e3feb57cf361949ee455869` |
| Base full-suite log | `0b5ac16e3e95d8263a18bfa69a0b8698c0f77e42bd5286add3f2d2c11f62b7ac` |
| Tip full-suite log | `b6ecdc8e754f00cdf0f433dd3555f590478bd5c853bcc637824a1f3e953a87a5` |
| Failure IDs (base = tip) | `6a383a62c2ce3d9a8212bb7e6260ea83647dc54f58496f653604f99c91c1905d` |
| Suite summary | `4f79a753469cfd1ee5ddb83c317e0c42f8d69f2dc2ea27a38dca09fc0a566185` |

## Jobs and recorded IDs

- Local matched-suite job `bash-daa5da3f28e64e19`: completed; 0 new IDs.
- No Local host job, SSH session, GPU lease or remote submission exists.
- Compute 222 records no Paper B job. D.3c has no smoke job; C5/C6/C8 and the
  live smoke remain blocked on the remaining interfaces, pins and separate
  engineering authorization.

## What happens next

1. **Coordinator:** review/merge the accepted checker, record and review-only
   descendant; publication to `main` belongs to the coordinator.
2. **Local:** C7 outcome/accounting/analysis is now in progress on
   `local-20261211-d3c-c7-outcome`. The final pre-declaration pins remain pending
   the remaining prerequisites and the baseline-policy author decision.
3. **Baseline decision for the coordinator/author:** accepted harness C2 counts
   the baseline inside `W = 20`, while the D.3c draft proposes one shared baseline
   per root outside campaign budgets. C7 supports both explicit policies; the
   separate policy requires once-per-instance receipts and a reviewed C5/harness
   adapter because accepted C2 currently emits a per-campaign baseline.
4. **Compute:** do not start the D.3c smoke until C4, fixture, sidecar digests,
   this seed check, C7, filled pre-declaration and the separate engineering
   authorization are published.
5. **Do not rerun** houseprice, HPO-REF, theory diagnostics or A4 attempts `c`–`k`.

**Decided alone:** finalized the revised candidate with the missing matched
suite, preserved the prior review trail, kept the checker deterministic and
host-free, and left the dirty assigned worktree untouched.
