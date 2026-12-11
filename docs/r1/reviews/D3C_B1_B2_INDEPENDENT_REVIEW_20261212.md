# D.3c D3C-B1/B2 independent tier-E review — 2026-12-12

## Scope and identity

I reviewed the exact candidate as a fresh independent reviewer; I did not write or edit the candidate.

| Item | Value |
|---|---|
| Candidate branch | `local-20261212-d3c-bundle-b1-b2` |
| Exact candidate tip | `dbad0b6c53e65af6117ef05d4be2ca89773c0406` |
| Candidate tree | `668b5b5833b41a43a10aece858cba12d8022dcdb` |
| Published base | `88821f8647346cc7f120683336a62dd9d918a5cc` (`origin/main`) |
| Original D.3c bundle candidate | `318fb9a74c67c69839b6626584f20d7ec8440eac` |
| Pristine D.3c harness | `0af0a49c4bee598231ab6f2193d3e25a93838a9b` |
| Harness tree | `2f978b934612cbd09ca9999ab9db901b86b918d0` |
| Review worktree | `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/d3c-b1-b2-review-20261212` |
| Review branch | `review-20261212-d3c-b1-b2` |

The candidate worktree and branch were not modified. The review branch starts at the exact candidate tip, and this review record is its only intended commit.

## Changes inspected

The complete candidate delta against published `origin/main` is five files:

- `sweep2/t1_tasl/g5_features.py`
- `r1/tests/test_t1_features.py`
- `r1/tests/test_d3c_c4_features.py`
- `r1/tests/test_d3c_fixed_smoke_fixture.py`
- `r1/tests/test_d3c_outcome.py`

I inspected the full diff, the original pre-D.3c STOP strings, the harness implementations of `code_state_hashes`, `semantic_form`, `_tree_manifest`, and `pin_tree`, the fixture bytes and tracked modes, and the G.5 assembly call site.

## D3C-B1 assessment

**PASS.**

- `featurize_ledger` now delegates to `_featurize_ledger(..., allow_diff_application=False)`. Before any ledger processing, that helper rejects every dictionary entry with the top-level `diff_application` key, including `None`, empty objects, malformed values, and entries at baseline or later steps. The refusal is by key presence, not truthiness.
- `featurize_d3c_ledger` is a separate explicit D.3c offline oracle using `allow_diff_application=True`. The C4 online/offline identity tests and the controlled-skip `g5_assemble.node_rows` oracle were routed to it explicitly.
- The G.5 production assembly still calls `F.featurize_ledger`, so the fence is on the actual G.5 entry point rather than only in tests.
- The two original G.5 STOP texts are restored exactly:
  - `the baseline line has no code state or no finite value`
  - `ledger step 1 ran without a code state`
- The 30,000-ledger differential was rerun against the exact current published base `88821f8647346cc7f120683336a62dd9d918a5cc`, not the older `dfe96682` file used by the candidate's retained evidence. Result: **IDENTICAL**; 17,873 successful featurizations and 12,127 matched refusals; outcome-stream SHA-256 `e42f48bd6bdf1aa7a9bb254db38376acaa075b80b589b15d1911dc68bbd34a07`.

## D3C-B2 assessment

**PASS.**

The two failures have distinct, valid root causes:

1. **Complete-tree digest modes.** The pinned harness `_tree_manifest` hashes each entry's `stat.S_IMODE` mode. A normal Git checkout materializes fixture files as `0644`, while the reviewed golden complete-tree hashes were generated with `0600` files and `0755` directories. `pin_fixture_modes` normalizes only the temporary copied node tree; it does not alter the committed fixture or the golden bytes. The new parametrized test demonstrates that `0600` reproduces the golden directly and `0644` does not, and that both normalize to the same reviewed tree hash.
2. **Python-version-dependent normalized code-state hashes.** The harness hashes Python files through `ast.dump(ast.parse(text), include_attributes=False)`. CPython 3.11, 3.12, and 3.13 emit different AST text for this fixture, while the raw byte hashes remain fixed. The test now pins normalized goldens per supported minor version and fails clearly for an unrecorded version. C7 binds campaign metadata to the actual harness ledger hashes and separately asserts the per-version goldens, rather than comparing a 3.13 run to 3.11-only constants.

The fixture digest manifest still verifies the original committed bytes. The repository-default Python 3.13 path passes.

## Independent test evidence

### Fresh clone setup

I created a fresh local paper clone and checked out the exact candidate:

```text
git clone --no-local --no-checkout <candidate-worktree> \
  /Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/d3c-b1-b2-review-fresh-20261212/paper
git -C <fresh-paper> checkout --detach dbad0b6c53e65af6117ef05d4be2ca89773c0406
```

I verified the supplied local pristine harness source was clean at `0af0a49c4bee598231ab6f2193d3e25a93838a9b`, with all three accepted C1/C2/C3 commits ancestral, then made a fresh local shared clone and exact detached checkout:

```text
git clone --shared --no-checkout --single-branch \
  --branch local-20261212-d3c-per-call-verify-seeds \
  <pristine-harness-source> <fresh-root>/harness-shared
git -C <fresh-root>/harness-shared checkout --detach 0af0a49c4bee598231ab6f2193d3e25a93838a9b
```

The fresh paper and harness checkouts both reported clean status at the required tips. A first non-shared harness clone attempt aborted because the supplied source is a partial clone and an unrelated promisor object (`e62f10ea88ac9552d6f27868256e95c13090b283`) is absent locally. No candidate or pristine-harness file was changed; the local shared clone avoided any fetch and reproduced the exact pin. This was a test-setup limitation, not a candidate failure.

### B2 fresh-clone tests

Interpreter: repository-default Python **3.13.4**, pytest 9.2.0, NumPy 2.5.5. Environment included `AR_HARNESS_ROOT=<fresh-root>/harness-shared`, `PYTHONDONTWRITEBYTECODE=1`, `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`, `COPYFILE_DISABLE=1`, `-p no:cacheprovider`, one-thread BLAS/OpenMP, offline flags, and no CUDA device.

```text
python -m pytest -q -p no:cacheprovider \
  r1/tests/test_d3c_fixed_smoke_fixture.py \
  r1/tests/test_d3c_outcome.py::test_accepted_harness_fixture_accounting_matches_c7
```

Result: **6 passed in 2.70s**. This executes the whole fixed-smoke fixture module, including the `run_fixture` ledger/accounting path at lines 145–157, plus the named C7 accounting test.

The same fresh-clone command also passed on the other supported interpreters:

| Python | Result |
|---|---|
| 3.12.8 | **6 passed in 2.25s** |
| 3.11.5 | **6 passed in 2.89s** |

### Focused B1/B2 regression suite

On Python 3.13.4, same fresh paper/harness checkouts and environment:

```text
python -m pytest -q -p no:cacheprovider \
  r1/tests/test_t1_features.py \
  r1/tests/test_d3c_c4_features.py \
  r1/tests/test_d3c_fixed_smoke_fixture.py \
  r1/tests/test_d3c_outcome.py
```

Result: **103 passed, 1 skipped, 2 warnings in 15.27s**. The skip is the optional LightGBM test; the warnings are the expected NumPy invalid-value warnings in non-finite noise tests.

An initial run without `COPYFILE_DISABLE=1` produced nine macOS `tar` AppleDouble metadata failures in pre-existing G.5 seal tests. Re-running one failing case with `COPYFILE_DISABLE=1` passed, and the complete focused suite then passed as above. This is an environment portability issue, not a candidate regression.

### Differential fuzz and static checks

- Extracted `sweep2/t1_tasl/g5_features.py` from exact published base `88821f8647346cc7f120683336a62dd9d918a5cc` (blob `2ee3db70e84673766a572616e9b93e10c84e0a7d`; file SHA-256 `2f0b609ba677f9c5a916126469f12a693773257baf8415d2ff5d3387dd97f35b`).
- Ran the retained deterministic 30,000-case generator with that exact base file and the fresh candidate file, seed `20261212`.
- Result: **IDENTICAL**, counts `17873 ok / 12127 error`, zero mismatches, outcome-stream SHA-256 `e42f48bd6bdf1aa7a9bb254db38376acaa075b80b589b15d1911dc68bbd34a07`.
- `git diff --check 88821f8647346cc7f120683336a62dd9d918a5cc..dbad0b6c53e65af6117ef05d4be2ca89773c0406`: **PASS**.
- Candidate worktree final status: clean on `local-20261212-d3c-bundle-b1-b2` at the exact candidate tip.

## Findings by severity

### Blocking

None.

### Major

None.

### Minor

None.

### Non-blocking notes

- The per-minor normalized golden map intentionally fails closed on an unrecorded Python minor. The repository pin is 3.13.4, and all required 3.11/3.12/3.13 paths passed.
- The earlier retained fuzz evidence used a `dfe96682` base file that is not byte-identical to the current published `88821f86` file. This review did not rely on that evidence: the direct rerun against exact `88821f86` produced the same IDENTICAL verdict and outcome-stream digest.
- This is focused engineering acceptance for D3C-B1/B2, not a full-suite result and not authorization for a D.3c smoke or any production run.

FINAL VERDICT: ACCEPTED
