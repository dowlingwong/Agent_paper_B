# D.3b launch commit (second): independent coverage review (Claude, tier E)

Code-Commit: ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3
Verdict: ACCEPTED

## What was reviewed

The smoke at `e00be061` stopped on a driver defect. Main merge commit `ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3`
replaces it as the D.3b `paper_commit`. Its three parents are:
- main `59c34d2b`, which is `e00be061` plus my first launch-commit review;
- Local's fix review `132846bd`;
- Compute's smoke STOP record `e2fb1614`.

This review supersedes `D3B_LAUNCH_COMMIT_REVIEW_20261208.md` (ACCEPTED @ `e00be061`, sha256 `1a0a7702…`) for the new
commit. The earlier file is carried byte-identically on main. Its sha256 at `ee80538c` is still `1a0a7702…`.

## Method

- I read committed bytes only, in a scratch clone of `dowlingwong/Agent_paper_B`, after fetching all refs. I opened no
  sealed payload, label or credential.
- I compared Git tree and blob IDs.
- Tests ran on Anaconda Python 3.11, with no torch, lightgbm or ConfigSpace.
- `AR_HARNESS_ROOT` was a clean harness clone at `9bb416805175149eb87b71f28d77530572aa4bce`, with an empty
  `git status`.

## 1. Coverage

**Ancestry.** `e00be061` → `59c34d2b` → `8ab31934` → `ee80538c`, and `ee80538c` is on `origin/main`.

**The `r1/` tree.**
- At `59c34d2b`, `r1/` is identical to `e00be061`. Both trees are `e42ae92c…`, the tree accepted in the first review,
  which equals reviewed `c6c579b1`.
- At `ee80538c`, `r1/` is identical to Local's fix `8ab31934`. Both trees are `2a5909ca3d6a7abf59d84f10e3b23a51a49a9e50`.
- `docs/r1/proposals/` is also byte-identical between `8ab31934` and `ee80538c`.

**Every change from `e00be061` to `ee80538c` outside `docs/r1/reports/`:**

| File | Blob @ `e00be061` | Blob @ `ee80538c` | Equals | Review |
|---|---|---|---|---|
| `r1/c3/d3/d3b_smoke.py` | `d82d796d8f1e` | `a0e9bacc1fe8` | `8ab31934` | `D3B_SMOKE_NAN_FIX_CLAUDE_REVIEW_20261208.md` (`132846bd`; `Code-Commit: 8ab31934…`, ACCEPTED WITH MINORS) |
| `r1/c3/d3/d3b_smoke_cases.py` | `d11c64a9b078` | `6f33d019de19` | `8ab31934` | same |
| `r1/c3/d3/d3b_smoke_fixture.py` | `8b27e2498c03` | `86af05e008e0` | `8ab31934` | same |
| `r1/tests/test_d3b_smoke.py` | `73b01aaf155a` | `f2f81954bfdc` | `8ab31934` | same |
| `docs/r1/proposals/d3b_same_job_smoke_20261208/PROTOCOL.md` | `39f44f10a2ef` | `3c9fe0dfb96f` | `8ab31934` | same |
| `docs/r1/reviews/D3B_LAUNCH_COMMIT_REVIEW_20261208.md` (added) | n/a | sha256 `1a0a7702…` | `2bad379c` | my first review (docs only) |
| `docs/r1/reviews/D3B_SMOKE_NAN_FIX_CLAUDE_REVIEW_20261208.md` (added) | n/a | n/a | `132846bd` | the fix review (docs only) |

The five changed files total 157 insertions and 13 deletions. They are exactly the five files the fix review lists,
and that review's base is main `59c34d2b`, which has the same `r1/` tree as `e00be061`.

These are byte-identical to what my first review covered:
- `d3b_launch.py`, `learned.py`, `assemble.py`, `campaign_chunk.py`, `job_gpu.py`, `summary.py`, `launch.py`,
  `endpoint_guard.py`, `d3b_smoke_reference.py`;
- `d3_analysis.py`, `analysis_guard.py`, and every other `r1/` file;
- `run.sh`, `fixture.json` (so the fixture sha256 is unchanged), `staging.json`, and the launch-prep drafts.

**Never accepted: none.**

**Other additions.** Compute's STOP record added 29 files under `docs/r1/reports/d3b_smoke_20261208/`. They include the
capture scripts `captures/diagnose_a3_nan.py`, `run_smoke_20261208a.sh` and `run_smoke_20261208b.sh`. These are
record captures outside `r1/` and outside the smoke package. No launch or smoke module imports or executes them.

## 2. Tests

The D.3 family is `r1/tests/test_d3*.py`, 27 files, with the clean harness at `9bb41680`.

| Commit | Passed | Failed | Skipped |
|---|---|---|---|
| `ee80538c` | 603 | 9 | 4 |
| Parent `59c34d2b` | 599 | 9 | 4 |

- The four extra passes are the new smoke tests.
- **Failure IDs are identical** to the parent's, and to my `e00be061` run. All are environment-only:
  - 8 in `test_d3_gate_output.py`, `GateStop: NumPy 1.24.3 is not the pinned NumPy 2.4.4`;
  - `test_d3_hpo_runner.py::test_g6_default_runner_uses_the_bound_openml_cache`, a worker interpreter mismatch.
- **The skips are identical:** torch, `/proc`, and ConfigSpace/SMAC (two).
- **Targeted run.** `test_d3b_smoke.py`, `test_d3b_stage_b_launch.py` and `test_d3b_launch_prep.py` gave 44 passed,
  0 skipped.
- `git status -- r1` was clean after the runs.

## 3. Gate lookup

The gate code is `verify_checkout` in `r1/c3/d3/d3b_launch.py` (unchanged). It needs four things:
- `review_path` under `docs/r1/reviews`, passing the path, sealed and refused-name guards;
- the sha256 of the bytes on `origin/main` equal to the note's `review_sha256`;
- the whole line `Code-Commit: <paper_commit>`;
- the whole line `Verdict: ACCEPTED` or `Verdict: ACCEPTED WITH MINORS`.

This file's lines 3 and 4 are exactly `Code-Commit: ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3` and `Verdict: ACCEPTED`.

I simulated the gate with a detached checkout at `ee80538c` and this review's commit standing in for `origin/main`:

| `review_path` used | Result |
|---|---|
| this file | `verify_checkout` passes |
| the first review (`Code-Commit: e00be061…`) | refused: "published independent review does not accept the exact D.3b code" |

The commit message records the sha256 used.

## Notes (non-blocking)

- **N1.** The signed note must bind this file's sha256 as merged on main. The file must not be edited afterwards.
- **N2.** The fix review's minors stand as recorded there. Its m1 host-path sweep was accepted as the sweep record in
  the merge message. The smoke-driver review's m1 Ada pre-checks still apply to the run. This review does not revisit
  them.
- **N3.** The `CalledProcessError` on the non-ancestor check is unchanged. It is first-review N2, and it still fails
  closed.

FINAL VERDICT: ACCEPTED (r1/ tree at ee80538c equals reviewed fix 8ab31934; the only r1/ or smoke-package changes since e00be061 are the five files accepted by D3B_SMOKE_NAN_FIX_CLAUDE_REVIEW (132846bd), and everything else is byte-identical to the first launch-commit review's coverage; D.3 failure IDs are identical to parent 59c34d2b and environment-only; gate lookup simulated PASS) @ ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3
