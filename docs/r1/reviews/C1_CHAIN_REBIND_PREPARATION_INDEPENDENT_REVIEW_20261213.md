# C1 chain rebind — independent preparation review

**Scope:** preparation only for `local/20261213-03`; this is not approval of a C1 rate, a release, a test/evaluation read, or the pending 576-campaign replacement receipt.

**Reviewer:** fresh independent reviewer (`c1-rebind-reviewer`).

## Candidate and authority read

- Task card: `/Users/wongdowling/.paperb-coordinator/coord13/tasks/local/20261213-03-c1-chain-rebind.md` (the active coordinator copy of `local/20261213-03`).
- Review branch: `review-20261213-03-c1-chain-rebind`.
- Revised candidate source: `local-20261213-03-c1-chain-rebind`.
- Exact candidate SHA: `08cec3b168afb93e0e3ceab651cde6465c77f58c`.
- Base SHA: `9e44891ca0d98675095dc4ad465e47160c8616fe`.
- Candidate ancestry: `9e44891ca0d98675095dc4ad465e47160c8616fe` -> `63824c96380b4771e7bde3bff45a56aa063539bb` -> `aeb5373d60db64974c883a2e0ecd96ccfe2ad493` -> `08cec3b168afb93e0e3ceab651cde6465c77f58c`.
- Prior review: `aeb5373d60db64974c883a2e0ecd96ccfe2ad493`, recorded in review commit `86e6492d1bb9f62171b6ac3835a4732486775183` with `CHANGES REQUIRED`. The revised candidate is a documentation-only descendant of that candidate.
- Signed chain checkout: `3c5d359779cd903bf1a280ca828fec8743137e49`.
- The candidate changes ten paths relative to the base: the restored `r1/c3/dataset.py`, restored runner and runner tests, the dependency comparison, three focused-test artifacts, the unsigned draft, the Compute handoff, and the report README. It changes no PLAN row and no `r1/c3/release.py` or `r1/c3/audit.py` bytes.

I read the task card, the complete base-to-candidate diff, `dependency_comparison.json`, the restored `dataset.py`, runner and tests, the unsigned draft, `COMPUTE_HANDOFF.md`, the report README, and the relevant `c1_rates.py` chain-check/replay/coverage paths. I independently recomputed the dependency hashes from Git blobs. The exact revised candidate was checked in a detached worktree at `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/c1-chain-rebind-recheck-08cec`; `git diff --quiet 63824c96380b4771e7bde3bff45a56aa063539bb..08cec3b168afb93e0e3ceab651cde6465c77f58c -- r1` returned 0, and `aeb5373d60db64974c883a2e0ecd96ccfe2ad493..08cec3b168afb93e0e3ceab651cde6465c77f58c` changes only the draft, handoff, and README.

No SSH, remote compute/data check, live remote-ref query, credential read, full suite, C1 `analyze`, or real label/test/evaluation access was performed during review. The only execution was the focused test command recorded below. The required review-file Git push is separate from those checks.

## Resolved findings from the prior review

### R1 — Execution pin versus documentation tip: RESOLVED

The revised draft (`C1_CHAIN_REBIND_DRAFT_20261213.md:8`), README (`README.md:4`), and handoff (`COMPUTE_HANDOFF.md:6`) now distinguish the branch name from immutable execution commit `63824c96380b4771e7bde3bff45a56aa063539bb`. They explicitly state that later branch commits are documentation-only, are not execution inputs, and that Compute detaches at the code pin. The handoff command tests for exactly `63824c96380b4771e7bde3bff45a56aa063539bb`.

This is accurate: the `r1` tree is identical at `63824c9` and `08cec3b1`, and the only changes from prior candidate `aeb5373d` to `08cec3b1` are the three documentation files. The later decision row should continue to bind the immutable execution pin and replacement receipt, not a documentation tip. No provenance blocker remains.

### R2 — Fail-closed exact command: RESOLVED

The exact command block now begins with `set -euo pipefail` (`COMPUTE_HANDOFF.md:23`). The clean-tree, HEAD, and binding-hash tests therefore abort the script before Python on failure, and `pipefail` prevents a failed `sha256sum` from being masked by `cut`. I extracted the block and ran `bash -n`; syntax check returned 0. The block contains no `analyze` invocation. Coordinator-only preconditions remain procedural as stated, while the machine-checkable execution gates are now fail-closed. No command-safety blocker remains.

## Verified preparation properties

### Dependency hashes and effects

Independent SHA-256 recomputation from the signed chain and base Git blobs matched every `chain` and `main` value in `dependency_comparison.json`. The candidate contains the intended hybrid:

| Dependency | Chain SHA-256 | Base/main SHA-256 | Candidate SHA-256 and source | Effect check |
| --- | --- | --- | --- | --- |
| `dataset.py` | `30a195e2951ee6b842d54268eec097df625ce00df916e5a3cac162856a0eaff1` | `60e8ac92ddde960bf4ceaf84fae8eaa664e44873c46a2aa604de6fba138dd3e3` | `30a195e2951ee6b842d54268eec097df625ce00df916e5a3cac162856a0eaff1` (chain) | Restores signed builder bytes. |
| `release.py` | `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` | `df803881ab972989aa22b0742e9c9cf8e0464af65fefb4bdc4bb2014ee1235fc` | `df803881ab972989aa22b0742e9c9cf8e0464af65fefb4bdc4bb2014ee1235fc` (main) | Keeps current signed row grammar and safeguards. |
| `audit.py` | `31feb07a8fdc737ddf1bda354647744450c5c6844594749f510352fca9ee73ac` | `efab80b206ad34329d6160f07d2a51df7beb880686e2794cbee2a3d53209e286` | `efab80b206ad34329d6160f07d2a51df7beb880686e2794cbee2a3d53209e286` (main) | Diff is confined to bounded `worker_runtime` probe retry. |

The other seven dependencies are byte-identical in chain, base, and candidate:

- `c1_rates.py`: `b74551a42d6d86629a9bd148827b123ce83ab6951965a49c814868e5780f58d3`
- `features.py`: `61309a3b834e8a0902dfcbda904b43cea4ba40790bd0b4dfca69d4e96dc9be33`
- `sweep1_compat.py`: `5c122fdf4199d8d34d8bd77b2451ae6565bfc969cd8eecfc43c5cb7752ed1284`
- `sweep2_batch.py`: `8a7e47a843ff2e55525a21c4aca13c28f726d0cd3f99a33f69ac3056b06a8eca`
- `gate.py`: `a3f7d002b54829c1fa40b7b18a1e2f4c5327749f20ae3ab7e0751b68c009cf23`
- `arms.py`: `4af42c4330e6c9d2ae727c40afa75e13b94786bfa16811b5a8d2344c3b3c8254`
- `p3_split.py`: `fd3e436af4729b3588bb3ae4a9b249f74b7eec734293cf2f7b578241b0be2207`

The binding file hash also independently matches the handoff: `binding-r9.json` is `d17f4d22d1ef57aa903f6d0617b04b6a29b94b4071a62b02a4a8eaefbaf5092f`.

### Necessity of restoring `dataset.py` while retaining current `release.py` and `audit.py`

The restore is necessary. `c1_rates._assert_sweep2_builder` (`r1/c3/c1_rates.py:273-288`) reads `dataset.py` and `features.py` from the signed sweep-2 train/dev receipt's `release_commit` and refuses any byte difference. The candidate's restored `dataset.py` exactly matches the signed chain blob; current main's `60e8ac92...` does not. The base-to-candidate dataset diff is limited to the later P.4 optional published-plan additions and G.5 row decoding; it does not alter the sweep-1/sweep-2 C1 row grammar.

Keeping current `release.py` is consistent with the signed T0-v1/T1-v2 release rows and later historical-reader safeguards. Keeping current `audit.py` is also narrowly justified: the chain-to-main audit diff changes only `worker_runtime`; the C1 replay path calls `audit._verify_replay`, not `worker_runtime`.

### Runner provenance and label-free scope

The restored runner is byte-identical to the accepted signed-chain runner:

- `r1/scripts/c1_chain_check_run.py`: `5351b9413c960baa95a5014c7403912c463ad5c3a3d3bdf49fcdb9bb3e43d33d`
- `r1/tests/test_c1_chain_check_run.py`: `2956b10eeb109c64125c34d073f9e22c54faf6d6c7356f83f0657cb9bee57aab`

The runner verifies both A§7.1 proposal-table pins and the supplied train/dev receipt pins before invoking `c1_rates.main(["chain-check", ...])`; it refuses an existing output directory and records only hashes/counts with both read attestations false. The C1 `chain-check` branch loads source tables/ledgers and receipt metadata, builds the values-free chain receipt, and does not call `run_analysis`, `_load_partitions`, or `analyze`. The draft remains `approved: false` and grants no rate, release, retry, or formal read.

### Denominators, missing flags, eligibility, and coverage

The signed `c1_rates.py` bytes are unchanged. The draft's proposed row and later-analysis plan explicitly preserve:

- separate sweep-1 and sweep-2 denominators;
- seven-primary-node and all-eight-node pooled rows;
- the chain receipt's per-campaign eligibility and failure/missing-campaign flags, with no imputation;
- FK/MK, delta variants, Z, RB/RB_keep, and WR;
- audit, label, ledger, input, and chain-exclusion coverage;
- one later authorized analysis with no outcome-dependent retry or alternate denominator.

These are consistent with the unchanged implementation's per-source summaries, pooled node sets, coverage counters, and `left_out_campaigns` reporting. No rate result was computed in this review.

### Handoff elements that are correct

The revised handoff uses the correct binding path/hash, invokes only the label-free wrapper, uses a fresh `TMPDIR`, sets one-thread BLAS/OpenMP variables, points at the intended harness root, requests a new `attempt-01` output, and requires values-free `chain_check.json`, `SHA256SUMS`, and `run_record.json` returns. The wrapper itself enforces output-path nonexistence.

## Focused independent tests

Environment: exact candidate `08cec3b168afb93e0e3ceab651cde6465c77f58c` in the detached re-review worktree, gate-prep venv `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv`, fresh `TMPDIR=/tmp/c1-rebind-independent-r2.AoWg8v`, `AR_HARNESS_ROOT=/Users/wongdowling/.paperb-coordinator/harness9b`, one-thread BLAS/OpenMP, bytecode disabled, and pytest cacheprovider disabled.

```bash
env TMPDIR=/tmp/c1-rebind-independent-r2.AoWg8v PYTHONDONTWRITEBYTECODE=1 \
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  VECLIB_MAXIMUM_THREADS=1 BLIS_NUM_THREADS=1 \
  AR_HARNESS_ROOT=/Users/wongdowling/.paperb-coordinator/harness9b \
  /Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python -B \
  -m pytest -p no:cacheprovider -q \
  r1/tests/test_c3_c1_rates.py r1/tests/test_c1_chain_check_run.py r1/tests/test_c3_dataset.py
```

Result: **84 passed in 8.50s**, exit code 0. Log: `/tmp/c1-rebind-independent-r2.AoWg8v/focused.log`; exit record: `/tmp/c1-rebind-independent-r2.AoWg8v/focused.exit`.

The C1 rate tests declare all fixtures synthetic. The dataset tests exercise committed pilot-ledger/E1 fixtures only; no real label, test, evaluation, release partition, or C1 analysis input was opened. No full suite was started.

## Pending and not claimed

The 576-campaign replacement chain check was **not** run. The values 576/576 campaigns, 10,011 proposals, and 963 kept proposals are acceptance targets copied from attempt-06, not observed results of this review. No replacement receipt exists or is accepted here. Compute execution and independent receipt review remain pending, and the author decision remains unsigned.

## Non-blocking observation

`git diff --check` reports five trailing-space instances in the draft and handoff. They are Markdown hard-break markers on the task/pin lines, not code whitespace errors, and are not a basis for this verdict.

## Assessment

The revised candidate resolves both prior findings: the immutable execution pin is now unambiguous, and the exact command aborts on failed machine-checkable preconditions. The dependency comparison, builder restore, current release/audit choices, runner provenance, label-free design, and denominator/coverage plan remain sound, and the focused tests pass on the exact revised candidate. There are no remaining preparation blockers.

This verdict is explicitly scoped to preparation only and does not authorize or reject a future C1 rate analysis. The 576-campaign replacement receipt remains pending and is not accepted by this review.

FINAL VERDICT: ACCEPTED
