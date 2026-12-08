# D.3b launch commit: independent coverage review (Claude, tier E)

Code-Commit: e00be06169abf36a9e6d8cf181ab4f38991b3b45
Verdict: ACCEPTED

**Reviewed.** Main merge commit `e00be06169abf36a9e6d8cf181ab4f38991b3b45`. Its parents are main `8afef317` and two
other commits:
- `07d57e42`, the smoke-driver review on `c6c579b1`;
- `9a4965a3`, Compute's frozen-artefact staging.

The official D.3b smoke runs at this commit, and the launch binds it as `paper_commit`.

**Question.** `d3b_launch.verify_checkout` needs a published review that accepts this exact commit. This review asks
whether every byte under `r1/` at `e00be061` is either byte-identical to a commit an earlier review accepted, or
covered by an accepted review. It also checks the rest of the code the D.3b launch, smoke, learned binder, `job_gpu`,
`campaign_chunk`, `summary`, `assemble` and analysis use.

**Method.**
- I read committed bytes only, in a fresh scratch clone of `dowlingwong/Agent_paper_B`, after fetching all refs. I
  opened no sealed payload, label or credential.
- I compared Git tree and blob IDs, which are content hashes, so "same ID" means byte-identical.
- Tests ran on Anaconda Python 3.11, with no torch, lightgbm or ConfigSpace. `AR_HARNESS_ROOT` was a fresh, clean clone
  of the harness at `9bb416805175149eb87b71f28d77530572aa4bce`.

## 1. Coverage of `r1/` at `e00be061`

**The headline result.** The `r1/` tree at `e00be061` is byte-identical to the tree at `c6c579b1`. The tree ID is
`e42ae92ce984eff82432b1adc5f28a110f9a3467` at both commits.

The merge changes only files under `docs/` relative to `c6c579b1`. There are 23 added files, and no file is modified
or deleted:
- the staging record `docs/r1/reports/d3b_artefact_staging_20261208/**`;
- the review `D3B_OFFICIAL_SMOKE_DRIVER_CLAUDE_REVIEW_20261208.md`.

Nothing changes outside `docs/`. The smoke package `docs/r1/proposals/d3b_same_job_smoke_20261208/` (`run.sh`,
`fixture.json`, `staging.json`, `PROTOCOL.md`) and the launch-prep drafts are unchanged from `c6c579b1`.

**The review chain.** Each step below was checked with `git merge-base --is-ancestor`. Each `r1/` diff falls inside an
accepted review's scope.

| Step | `r1/` change | Accepted review |
|---|---|---|
| `d667fc34` → `1f93a8ff` | D.3 launch-prep code in `assemble`, `campaign_chunk`, `job_gpu`, `learned`, `summary` and `test_d3b_launch_prep`. Unrelated `r1/` files arrived through main merges and have their own reviews. | `D3B_ENV_AND_PREP_CLAUDE_REVIEW_20261208.md` (launch-prep code ACCEPTED WITH MINORS @ `1f93a8ff`) |
| `1f93a8ff` → `8be8f38a` | `job_gpu.py`, `summary.py`, `test_d3b_launch_prep.py` | `D3B_ENV_AND_PREP_CLAUDE_RECHECK_20261208.md` (ACCEPTED WITH MINORS @ `8be8f38a`) |
| `8be8f38a` → `ee04e1b9` | `campaign_chunk.py`, `d3b_launch.py` (new), `job_gpu.py`, `learned.py`, `test_d3b_stage_b_launch.py` | `D3B_STAGE_B_LAUNCH_CLAUDE_REVIEW_20261208.md` (`Code-Commit: ee04e1b9…`, ACCEPTED WITH MINORS) |
| `ee04e1b9` → `5c5ef7e8` | `d3b_launch.py`, `learned.py`, `test_d3b_stage_b_launch.py` | `D3B_STAGE_B_LAUNCH_CLAUDE_RECHECK_20261208.md` (`Code-Commit: 5c5ef7e8…`, `Verdict: ACCEPTED`) |
| `5c5ef7e8` → `8afef317` (main) | Six Track-P P.4 files only, listed in the next table. | Per file, below. |
| `8afef317` → `c6c579b1` | `d3b_launch.py` (10 lines), `learned.py` (17 lines), and the new `d3b_smoke.py`, `d3b_smoke_cases.py`, `d3b_smoke_fixture.py`, `d3b_smoke_reference.py`, `test_d3b_smoke.py` | `D3B_OFFICIAL_SMOKE_DRIVER_CLAUDE_REVIEW_20261208.md` (`Code-Commit: c6c579b1…`, ACCEPTED WITH MINORS). Its scope is exactly these three commits on `8afef317`, and it names both production edits. |
| `c6c579b1` → `e00be061` | none (same tree ID) | n/a |

**Track-P files that main added after `5c5ef7e8`.** I compared each file's blob at `e00be061` with the blob at the
reviewed commit.

| File | Blob @ `e00be061` | Same bytes as | Review |
|---|---|---|---|
| `r1/scripts/htcondor/trackp_p4/p4_a5_kernel_sweep.py` | `62427025` | `00de608a` | `P4_A5_L1L2_CLAUDE_RECHECK_20261208.md` (ACCEPTED WITH MINORS @ `00de608a`) |
| `r1/scripts/htcondor/trackp_p4/p4_a5_replay_probe.py` | `08f37ec9` | `00de608a` | same |
| `r1/tests/test_trackp_p4_a5_replay_probe.py` | `35e5f47e` | `00de608a` | same |
| `r1/scripts/htcondor/trackp_p4/p4_predict_kernels.py` | `966584a1` | `bd7c2189`, also unchanged at `12789891`, `a7215f6c` and `1a52f36b` | `P4_A5_KERNEL_PINS_CLAUDE_REVIEW_20261208.md` (ACCEPTED WITH MINORS @ `bd7c2189`) |
| `r1/scripts/htcondor/trackp_p4/p4_predict_only.py` | `f36209e7` | `eba246c2` = `a7215f6c` = `1a52f36b` | `P4_A5_PREDICT_FIX_CLAUDE_REVIEW_20261208.md` (ACCEPTED WITH ONE MAJOR AND MINORS @ `a7215f6c`; M1 closed by Compute's Ada torch run `ea63463d`, 24 passed @ `eba246c2`) and `P4_A5_TORCH_FREE_REGRESSION_CLAUDE_REVIEW_20261208.md` (ACCEPTED @ `1a52f36b`) |
| `r1/tests/test_trackp_p4_predict_only.py` | `c12c5aca` | `1a52f36b` | `P4_A5_TORCH_FREE_REGRESSION_CLAUDE_REVIEW_20261208.md` (ACCEPTED @ `1a52f36b`) |

The `r1/` tree at `1a52f36b` differs from `e00be061` only in the seven files the smoke-driver review covers.

**D.3b launch-path modules at `e00be061`.** These are 12-hex blob IDs. Each module is identical either to
`c6c579b1` (all of them) or to `5c5ef7e8` (all except `d3b_launch.py` and `learned.py`).

| Module | Blob |
|---|---|
| `d3b_launch.py` | `81d8dea0b79a` |
| `d3b_smoke.py` | `d82d796d8f1e` |
| `d3b_smoke_cases.py` | `d11c64a9b078` |
| `d3b_smoke_fixture.py` | `8b27e2498c03` |
| `d3b_smoke_reference.py` | `0fda22872040` |
| `learned.py` | `599bf959f6e5` |
| `assemble.py` | `67901182d1d0` |
| `campaign_chunk.py` | `0b0278bcbf2e` |
| `job_gpu.py` | `bb47220822bf` |
| `summary.py` | `3586ddcaa938` |
| `launch.py` | `7fca588ec49c` |
| `endpoint_guard.py` | `b2560a918701` |

`r1/c3/d3_analysis.py` (`5b3306368bc5`) and `r1/c3/analysis_guard.py` are unchanged since before `5c5ef7e8`. The
frozen analysis and its tests are also pinned by SHA-256 in the deployment, and `read_authority` checks those pins.

**Never accepted: none.** Every `r1/` byte at `e00be061` traces to an accepted reviewed commit by identical blob or
tree ID.

## 2. Tests

The D.3 family is `r1/tests/test_d3*.py`, with the clean harness at `9bb41680`.

| Commit | Files | Passed | Failed | Skipped |
|---|---|---|---|---|
| `e00be061` | 27 | 599 | 9 | 4 |
| Parent `8afef317` (no `test_d3b_smoke.py`) | 26 | 584 | 9 | 4 |

- **Failure IDs are identical** between the two commits:
  - 8 in `test_d3_gate_output.py`, all `GateStop: NumPy 1.24.3 is not the pinned NumPy 2.4.4`;
  - 1 in `test_d3_hpo_runner.py::test_g6_default_runner_uses_the_bound_openml_cache` (worker interpreter or package
    mismatch).
  - All nine are local-environment failures.
- **Skips are environment-only:**
  - torch (`test_d3_learned.py:124`);
  - `/proc` (`test_d3_endpoint_guard.py:225`);
  - ConfigSpace/SMAC (`test_d3_hpo_ref.py:297`, `test_d3_hpo_runner.py:67`).
- **Targeted run.** `test_d3b_smoke.py`, `test_d3b_stage_b_launch.py` and `test_d3b_launch_prep.py` gave 40 passed,
  0 skipped.
- After the runs, `git status -- r1` was clean.

## 3. Gate lookup of this review

How `verify_checkout` in `r1/c3/d3/d3b_launch.py` (blob `81d8dea0`) finds the review:
- It reads `fields["review_path"]` from the signed note through `published_bytes(root, main, path, "docs/r1/reviews")`.
  The path must be relative, contain no `..`, and sit under `docs/r1/reviews`.
  - `refuse_sealed` rejects any `r1_sealed` part.
  - `refuse_input_path` rejects the names in `REFUSED_NAMES` and a name or parent equal to `test`.
- The bytes come from `git show <origin/main>:<path>`.
- It then requires `sha256(bytes) == fields["review_sha256"]`.
- Finally, it requires the set of `splitlines()` lines to contain the exact line `Code-Commit: <paper_commit>` and one
  of the exact lines `Verdict: ACCEPTED` or `Verdict: ACCEPTED WITH MINORS`. Whole-line equality applies, so no
  trailing text or whitespace is allowed.

How this file meets each check:
- The path `docs/r1/reviews/D3B_LAUNCH_COMMIT_REVIEW_20261208.md` passes all the path guards. Its parent is `reviews`,
  and its name is not refused.
- Lines 3 and 4 are exactly `Code-Commit: e00be06169abf36a9e6d8cf181ab4f38991b3b45` and `Verdict: ACCEPTED`.
- The file is ASCII/UTF-8.
- I ran `published_bytes` and the line test against the review branch commit, used as `main`, and both pass (see the
  commit message).
- After merge, the signed note's `review_sha256` must be the SHA-256 of this file's bytes as merged on main.

## Notes (non-blocking)

- **N1.** Once the note is signed, these bytes must not be edited. Any change breaks `review_sha256`. The merge must
  carry this file byte-identically, with no line-ending or whitespace normalisation.
- **N2.** `git merge-base --is-ancestor` in `verify_checkout` uses `check_output`. A non-ancestor therefore raises
  `CalledProcessError`, not `LaunchStop`. The gate still stops, but with a less descriptive message. This is
  unchanged since `ee04e1b9` and was within that review's scope.
- **N3.** The smoke-driver review's m1 still applies to the run itself. Those are the listed Ada pre-checks before
  dispatch. m2 and m3 are recorded as coordinator-acknowledged deviations in the merge message. This review does not
  revisit them.
- **N4.** The staging record adds `captures/check_stage.py`. It is a docs capture script that no launch or smoke
  module imports, and it lies outside `r1/`. It was part of Compute's staging record (`9a4965a3`), which the
  smoke-driver review read as authority.

FINAL VERDICT: ACCEPTED (r1/ tree at e00be061 byte-identical to reviewed c6c579b1; the full chain d667fc34 → 1f93a8ff → 8be8f38a → ee04e1b9 → 5c5ef7e8 → main Track-P files → c6c579b1 is covered by accepted reviews, with no unreviewed r1/ bytes; D.3 tests have the same failure IDs as parent 8afef317, all environment-only; the gate's exact header lines are present) @ e00be06169abf36a9e6d8cf181ab4f38991b3b45
