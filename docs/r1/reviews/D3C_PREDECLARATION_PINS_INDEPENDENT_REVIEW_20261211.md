# Independent Tier E review — D.3c pre-declaration policy-independent pins

**Task:** `local/20261210-05`, coordinator task-card section “(11 Dec 20:00) Next
Local D.3c unit — pre-declaration pins (no policy choice)”.

**Reviewer:** `d3c-predeclaration-reviewer`, a fresh independent reviewer. I did
not write or edit the candidate. The candidate branch and all signed files were
left unchanged; this review is the only file added on the review-only branch.

## Exact target

| Item | Exact value |
|---|---|
| Candidate branch | `local-20261211-d3c-predeclaration-pins` |
| Candidate tip | `6424341a36a68a3b8d8dc1b165cb9739b42b4bad` |
| Candidate parent / published base | `dfe9668299392abab03a6e05b081f450bf3e6dce` (`origin/main`) |
| Candidate tree | `f8f2ba09a1bf75b3ee2a2c23c3c639e62930e7f6` |
| Reviewed file | `docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261211.md` |
| Reviewed-file SHA-256 | `fb663aa94a698e13ecb9b05e4dfa9a2ce55444f5ab74df9ac9128b8d9de31c01` |
| Candidate delta | One added documentation file, 375 lines; no code or signed-file change |

The review branch `review-20261211-d3c-predeclaration-pins` was created directly
at the exact candidate tip above.

## Verdict and findings by severity

- **Blocking:** none.
- **Major:** none.
- **Minor:** none.
- **Required changes for this docs-only pin-fill unit:** none.

The draft correctly fills the policy-independent pins, leaves all three
policy-dependent slots unresolved, and does not authorize a smoke, evidence run,
host job, model call, signature, or launch. The outstanding items listed in its
§8 are downstream gates, not defects in this unit.

## 1. Authority and policy independence

I checked the coordinator task card, PLAN §10 `R1-D3C-SCOPE-Q1-Q8`, the older
accepted D.3c draft/review, and the accepted C1–C9 review records.

The front matter and §2 preserve all required author decisions verbatim:

```text
baseline_policy: <author decision: counted_in_w | separate_shared_setup>
verify_seed_policy: <author decision: per_call | fixed_pair>
fixed_verify_call_index: <author decision if fixed_pair: integer 1..80; null for per_call>
```

`approved: false` and `frozen: false` remain set. `launch_paper_commit`,
`smoke_receipt_sha256`, and `signed_by` remain pending. The status paragraph says
the file is a review candidate, not a signed pre-declaration, engineering
authorization, launch note, or permission to read a label/test/evaluation value.
§2 describes both baseline policies and both verify policies without selecting
one; the note that `per_call` is recommended is explicitly not a decision.

The current C5 source still refuses `per_call` with
`per_call needs the {PER_CALL_HARNESS_UNIT}`, so the draft does not describe an
unimplemented policy as runnable. No smoke or evidence authorization is implied.

## 2. Commit, tree, review-tip, and SHA-256 verification

I resolved the named refs in the Paper B repository and, read-only, in the
provided harness scratch clone. I also compared every review tip with its exact
candidate and every accepted Paper B interface tip with the integrated stack.

Key results:

- `origin/main` is exactly `dfe9668299392abab03a6e05b081f450bf3e6dce`; the
  candidate is its one-commit child.
- Paper B integrated `origin/compute-20261211-d3c-c5-c6-c8` is exactly
  `717f54500c4a30dc8d184e4d3de195fef35406fa`, tree
  `276e6d92e833852700bdc4dca0022bc924943e15`. It is 29 commits above the
  published base and is not an ancestor of `origin/main`. Compute 227's carried
  list accounts for the 26-commit interface line (including merge/fix commits)
  plus C5, C6, and C8.
- Harness integration is exactly
  `0af0a49c4bee598231ab6f2193d3e25a93838a9b`, tree
  `2f978b934612cbd09ca9999ab9db901b86b918d0`. G5-7 `cbf7a003` and accepted C1
  `c9d26a8decd7c7f7e1dfc5502fe20bac338ee48e`, C2
  `6228840445490527768513207b5a4af0ddd88866`, and C3
  `3e25782732103c85ebf5114ec830732582b56a7f` are ancestors of that integration.
- The Paper B and harness independent-review tips named in the draft match their
  exact remote review branches and descend from their respective candidates.
- The C4, fixed-fixture, A5-sidecar, C9, and C7 files named in the draft are
  byte-identical between their accepted individual tips and `717f54500`.

A read-only verification script checked **264 assertions with zero failures**.
It accounted for every hexadecimal object in the draft: **22 unique 40-hex
commit/tree objects** and **34 unique 64-hex values**. All 40-hex objects matched
the named refs or tree objects. All 64-hex values matched the named file bytes,
except the separately identified A5 composite digest, which matched the
deployment-manifest field.

Representative rebound values include:

| Item | Verified value |
|---|---|
| Arms-frozen record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| A5 deployment manifest | `8f507a54d4b79459236667b65a15db96ba12bbf49705177c508960143f21ffcd` |
| A5 composite digest | `a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e` |
| A5 temperature | `1.0392511862253513` |
| G.1b sigma summary | `945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67` |
| C7 analysis module | `da298be13b8a38a8339dfa1c3de67484da7a4031cd2d58cc36e65faa717466ca` |
| C9 PASS record | `ca8bdb13b8d7d3efb4099bbdf7bfd8a206911f5574e760bebc30291c10e0c4c0` |
| Smoke specification | `7db7efe3bbdbdd5c3a068d4231d96257e2aa16ee021142df795cacf4c089d4d9` |
| Harness `campaign_v2_diff.py` | `7ac14cc23e67b554ee02f4aa3ea02978e166c02359da8881df97116559dc32e9` |
| Harness `controller_v2_diff.py` | `dd5bfbd2e1524530e2c9f3ffcfe2c7447eea2059bf3bc2983147489f3025c746` |
| Harness C1–C3 integration test | `35549596fd32daddac08d3aad9eac03d6dff6240063b466c68bf68a30ee5c3b8` |

The older draft hash
`588c7d6e19e2fd0e2e1e659a9d41851c1c4858b9a83751a8bd57cd8993d22b4a`
also matches the unchanged file on the published base.

## 3. Q1–Q8 scope

| Scope item | Review result |
|---|---|
| Q1(a) engine-file hook | The cumulative `cbf7a003..0af0a49c` harness diff contains only the two v2-diff engine files and four D.3c test files. `diff_support.py`, `runner.py`, and the files imported by `noise_floor.py` are unchanged. |
| Q2(b) A0 executes applicable duplicates | C5 passes `execute_duplicates=(arm == "A0")`; the accepted fixture review exercises the real A0 duplicate path. Inert/no-op handling and controlled-arm rule behavior remain as accepted. |
| Q3 12 instances/node | The draft has exactly 36 roster rows, 12 per named node, and `3 × 12 × 4 = 144` campaigns. |
| Q4(a) W = 20 plus 80-call cap | C7 and C5 use `W = 20` and `LLM_CALL_CAP = 80`. Baseline charging remains explicitly policy-dependent. |
| Q5(a) `history` | C4 and C5 bind `history`; the 80-call horizon and the calls 21–80 transfer beyond the 20-call training horizon are disclosed. |
| Q6(a)/(d) sidecar placement | C8 supports `beside_worker` and `fixed_card`; the draft leaves the final route dependent on the separately authorized smoke and requires the selected route in the final note. |
| Q7(a) outcomes (b)/(d) only | C7 emits arm means, the declared paired contrasts, coverage, compute/accounting, and mechanism counts. It has no Y(w) curve. |
| Q8 150 GPU-h reporting threshold | The draft preserves 150 GPU-h, replaces it by a higher smoke projection, and states that reaching it is a report rather than a STOP. |

## 4. Roster, seed formulas, and C9 rerun

The table and formulas agree exactly:

```text
audit_seed(s, k)     = 72001 + 10*i + k,       k = 0..9
verify_seed(s, j, p) = 73001 + 160*i + 2*(j-1) + p, j = 1..80, p = 0..1
```

Independent arithmetic confirmed:

- 36 instance seeds: `71001..71036`;
- 360 audit seeds: `72001..72360`;
- 5,760 reserved production verify seeds: `73001..78760`;
- two smoke instances `79001..79002` and 320 smoke verify seeds
  `79201..79520`, with no smoke audit block;
- all five declared blocks are pairwise disjoint.

Using the permitted Compute virtualenv from the detached integrated-stack
worktree, I ran only the C9 checker:

```text
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
/Users/wongdowling/Documents/agent_paper_B-workers/compute/.venv/bin/python \
-m r1.c3.d3c_namespaces
```

The output was byte-identical to
`docs/r1/reports/d3c_seed_namespaces_20261211.json`; both SHA-256 values are
`ca8bdb13b8d7d3efb4099bbdf7bfd8a206911f5574e760bebc30291c10e0c4c0`.
The record reports `PASS`, 81 registered ranges, the reserved-table checks, and
the pinned three-node mapping.

## 5. Sigma source, analysis hash, and bootstrap contract

The draft's three values equal the bound summary's `sigma_joint` fields:

| Node | `sigma_joint` |
|---|---:|
| `mlab_cifar10` | `0.018578266872881336` |
| `mlgym_fmnist` | `0.0040357128669948296` |
| `mlgym_breakout_minatar` | `7.7516153743556515` |

The arms-frozen record pins the same summary path/hash for those nodes and pins
the A2 constants file plus the A3/A5 entries. The draft performs no refit,
selection, or calibration.

The analysis pin matches C7 at `21405d939` and `717f54500`. The pinned source has
`BOOT = 10_000`, paired whole-instance resampling within node, one
`numpy.random.Generator(PCG64)` stream in declared node/contrast order, and
linear 95% percentile intervals. The draft fixes the bootstrap seed to
`20261211`. The contrast set is A2−A0, A3−A2, A5−A2, A3−A0, and A5−A0. The
source emits no Holm adjustment, p-value, confirmatory verdict, or D.3a/b
family inference.

## 6. Cross-host receipts

All three named receipts match their draft SHA-256 values and their JSON
`verdict` field is `PASS`:

- CIFAR-10: `G1B_XC2_STEP1_VERDICT_mlab_cifar10_20261122.json`;
- Fashion-MNIST: `G1B_XC3_SHORT_VERDICT_mlgym_fmnist_20261125.json`;
- Breakout: `G1B_XC2_STEP1_VERDICT_mlgym_breakout_minatar_20261122.json`.

The draft correctly makes these node-specific PASS records a precondition for
any TASL-7 audit.

## 7. Publication status and full-suite gate

The draft accurately states that the accepted Paper B unit tips are not yet on
published main. The integrated branch is 29 commits above `dfe96682` and is not
an ancestor of `origin/main`.

Compute 227 and the C5/C6/C8 independent review record only:

- focused C5/C6/C8: 51 passed;
- broad nine-file D.3c suite: 156 passed / 2 failed at tip versus 105 passed /
  2 failed at base, with the same two pre-existing failure IDs;
- no full `r1/tests` base/tip run.

The draft therefore correctly preserves the coordinator's normal full-suite
publication gate. Under PLAN §10 `R1-AUTONOMY` (3), code publication requires the
full `r1/tests` suite to show zero new failures against its base. This review
does not re-claim prior code-suite evidence and does not clear that gate.

## 8. Deferred `per_call` harness-unit scope

§7 is a design note only and is sufficient to start the follow-up immediately
after an author decision. It requires:

1. an optional provider receiving `(instance_seed, proposer_call_index)` and
   returning the two seeds, with the no-provider static path bit-identical;
2. strict pair validation plus call-index/pair recording and no pair reuse;
3. unchanged W = 20, 80-call cap, four-worker verify charges, A0 behavior,
   snapshot/accounting logic, and `noise_floor` import closure;
4. focused tests at calls 1, 2, 79, and 80, malformed/duplicate/out-of-range
   pairs, cap precedence, and no reuse;
5. a matched full harness suite against `0af0a49c` with zero new failure IDs and
   fresh independent review; and
6. C5 wiring to `d3c_namespaces.verify_seed` without outcome/analysis changes.

It also correctly scopes a separate reviewed baseline adapter if
`separate_shared_setup` is selected. No follow-up implementation is included in
this docs-only candidate.

## 9. Checks run and boundaries

Passed lightweight checks:

- `git diff --check origin/main..6424341a36a68a3b8d8dc1b165cb9739b42b4bad`;
- `git diff --check dfe9668299392abab03a6e05b081f450bf3e6dce..717f54500c4a30dc8d184e4d3de195fef35406fa`;
- harness `git diff --check cbf7a003..0af0a49c4bee598231ab6f2193d3e25a93838a9b`;
- exact ref/tree/ancestry checks and the 264-assertion pin/hash/roster check;
- C9 deterministic rerun and byte comparison;
- `sha256sum -c SHA256SUMS` in the fixed fixture directory: all 12 entries OK;
- clean-status checks for the review, integrated-stack, and harness worktrees.

No full suite was run. No host job, SSH, GPU work, lease, server, model call, or
evidence campaign was started. No label/test dataset or evidence value was used
in the verdict. The candidate branch, the author's harness repository, and all
signed files were not modified.

FINAL VERDICT: ACCEPTED — exact docs-only pin-fill candidate `6424341a36a68a3b8d8dc1b165cb9739b42b4bad`; no required changes, and no smoke/evidence/publication authorization is conferred.
