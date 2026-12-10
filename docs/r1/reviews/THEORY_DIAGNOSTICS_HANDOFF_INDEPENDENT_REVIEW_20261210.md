# Tier-E independent review: theory diagnostics Compute handoff activation

- **Candidate:** `local-20261210-04-theory-diagnostics` at `e35fbd69b9e88d9c2180c91e603d0c9a39e3e14c`
- **Parent accepted implementation:** `b570fc3ca0bb656558643cabe001ec93460943ab`
- **Review branch:** `review-20261210-04-theory-diagnostics-handoff`
- **Authorizing coordinator commit:** `3bc3eba98df33ef61a5c825b37a4fd01512a40f1` on `origin/coord/coordinator`
- **Prior independent acceptance:** `review-20261210-04-theory-diagnostics-r3` at `f98e75f361c50b2ef7ca1a2c8318a0e4d70229a9`, accepting `b570fc3ca` with NO RUN pending the F4/A4 decision

## Scope and method

This was a read-only review of the candidate delta, followed by creation of this review file on the dedicated review branch. I did not modify the candidate branch, run a real diagnostics preflight or analysis, open real labels/test/evaluation/sealed data, use SSH, access credentials, run the full suite, or publish `main`.

`git diff --stat` and `git diff --raw` confirm that the candidate changes exactly two regular files:

- `docs/r1/reports/theory_diagnostics_20261210/PREFLIGHT.md`
- `r1/tests/test_c3_theory_diagnostics.py`

No analysis implementation file is in the delta.

## Checks performed

### 1. Candidate scope and unchanged analysis semantics

`b570fc3ca0bb656558643cabe001ec93460943ab` is the direct parent of `e35fbd69b9e88d9c2180c91e603d0c9a39e3e14c`. The complete diff was inspected. `git diff --quiet b570fc3ca..e35fbd69b -- r1/c3/theory_diagnostics.py` returned 0, and SHA-256 checks of the parent blob, candidate blob, and review worktree file all returned:

`3ca473f3549387abc176520acbda90864febfc679083a7370a0bdccd206cd601`

Thus `r1/c3/theory_diagnostics.py` is byte-identical and no analysis semantics changed.

### 2. Authorization and active handoff

The coordinator card `/tmp/pb-local-automl-inspect/coord/tasks/local/20261210-04-theory-diagnostics-p1-p2.md` records the 10 Dec 23:15 decision authorizing the F4 mixed-table full-byte integrity read, confirming the A4 firewall, and directing that the Compute handoff be uncommented on accepted tip `b570fc3c`, run from a detached checkout, with no test data. I inspected commit `3bc3eba98df33ef61a5c825b37a4fd01512a40f1`; its task-card addition matches that decision. The commit is an ancestor of the current `origin/coord/coordinator` tip.

The candidate documentation now states `AUTHORIZED FOR COMPUTE; NO LOCAL RUN`, cites the authorizing commit, and leaves every nonempty command line in the handoff block active. The changed regression test verifies the active status, authorization SHA, presence of a `PYTHONPATH=` command, and presence of the real `theory_diagnostics run` invocation. The prior NO RUN/commented-block regression was replaced rather than left contradictory.

The handoff requires Compute to reconcile its journal and recorded active job IDs before submission and to refuse a duplicate equivalent P1/P2 job. It directs use of a clean detached checkout at the accepted handoff tip, checks `git status --porcelain` before execution, prints `HEAD`, and creates independent fresh output directories with `mktemp -d` for preflight and run. The detached-checkout and duplicate-job requirements are operator preconditions stated in the handoff; the shell block enforces cleanliness and records the revision but does not itself query the job journal or assert detached HEAD. That is acceptable for this human Compute handoff and does not weaken the code's data gates.

The preflight command precedes the real run. The run independently repeats preflight and receipt verification before label access, so the absence of `set -e` in the paste block does not permit a failed preflight to bypass the implementation's label-read gates.

### 3. CLI, roots, and evidence boundary

I compared the handoff arguments with `theory_diagnostics.py` and checked both subcommands' live `--help` output. The documented options match the actual CLI:

- both commands: `--paper-root`, `--sweep`, `--sweep1-index`, `--sweep2-index`, `--sweep1-table`, `--sweep2-table`, `--output-dir`;
- `run` additionally: `--sweep1-release-root` and `--sweep2-release-root`.

The handoff passes the documented per-source release roots directly:

- sweep 1: `/work/dwong/s2_release_20261123/release_sweep1_traindev`
- sweep 2: `/work/dwong/s2_release_20261122/release_sweep2_traindev_v2`

It does not copy or symlink those roots and does not use the common-parent fallback. The sweep-1 table path is the receipt-bound `b2-ab79b4ce-20261119T002306Z/table` path already documented in the release/runbook evidence and covered by the coordinator's F4 decision.

No test/evaluation route was added. The only label path remains `r1.c3.release.traindev_labels` on `<release_root>/<source>/traindev`; `run_all` preflights every selected source and verifies each receipt before label access. The proposal-table full-byte hash read remains explicitly disclosed, with non-train/dev lines skipped by proposal id before JSON parsing and retention. The A4 firewall remains stated in the handoff and unchanged implementation: diagnostics stay on the diagnostics branch/evidence store and do not inform A4 design or selection before the supplementary record or signed omission.

### 4. Focused test suite

I ran only the requested focused suite, serially, with a fresh `TMPDIR`, no cacheprovider, bytecode disabled, and one-thread BLAS/OpenMP limits:

```bash
REVIEW_TMP="$(mktemp -d "${TMPDIR:-/tmp}/pb-diag-handoff-focused.XXXXXX")"
env TMPDIR="$REVIEW_TMP" PYTHONDONTWRITEBYTECODE=1 \
  OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
  /Users/wongdowling/anaconda3/bin/python -m pytest -q -p no:cacheprovider -rfE \
  r1/tests/test_c3_theory_diagnostics.py
```

Actual fresh `TMPDIR`: `/var/folders/y6/2zvmjscx2s18w96j7qx32nnr0000gn/T//pb-diag-handoff-focused.89oWfI`

Result: **28 passed in 2.25s** (exit 0), matching the expected count. I did not run the full suite.

### 5. Diff hygiene

`git diff --check b570fc3ca..e35fbd69b` passed with exit 0. The review worktree was clean before this review file was created.

## Findings

No blocking finding was identified in the documentation/test delta. The activation is authorized, the analysis implementation is unchanged, the handoff arguments match the real CLI, the per-source train/dev roots and label boundary are preserved, and the focused suite passes. The operator must still perform the documented detached-checkout and duplicate-active-job checks before submitting the Compute job; this review does not itself run or submit that job.

FINAL VERDICT: ACCEPTED
