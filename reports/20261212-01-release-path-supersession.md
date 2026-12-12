# local/20261212-01 — P0 release path and G.5 code-pin supersession, round 2

for: coordinator

**Task ID.** `local/20261212-01`, tier-E findings B1–B5 and N1–N2 from `0e4d48cc`.

**Base.** Published `origin/main` `33e4625f6af8b04a4745f08508b0440cef783d47`.

**Implementation commit.** `7afb2cfcb23f02f4d3f231df99e2b016446acc03` (code, regressions and the real-shape dry-run script).

**Deliverable branch.** `local-20261212-01-release-path-supersession` @ `8c375cea6fdb40e5b61d1fdc02db28761c264cbc`, pushed after the matched-suite gate.

## Result

- **B2:** the C1 chain receipt now binds the signed side-branch checkout named by the CONFIRM row, not later main-line `audit.py`/`dataset.py` bytes. The ten dependency files remain immutable from test row to execution, and execution must carry the signed unit-5 hash. The old release-pin exception is removed.
- **B3:** the sealed proof accepts the signed A4 amendment-row annotation while retaining the fullmatch path/SHA checks.
- **B4:** PRE-SELECT validation mirrors `a4_freeze.check_record`: all eight `p3_split.T0_NODES` plus T1 suites, including `openml_wdbc`.
- **B5:** `tools/release_path_real_shape_dry_run.py` prepares a preserved throwaway clone with simulated review/signed/PLAN refs and runs the real T0 and T1 row, prerequisite and sealed-proof checks. Both tiers PASS with zero protected partition accesses.
- **N1/N2:** the live supersession row must equal the exact signed text; A4 and D8 refusals are wrapped as release/prerequisite STOPs.
- The supersession draft is rebound to the fixed implementation, keeps `approved: false`, and leaves `code_review_commit` for the coordinator's review-only tier-E child. No real release, label/evaluation read, host job or signed-file change occurred.

## Tests

- Final focused release/A4 suite: **137 passed** (`r1/tests/test_c3_release_prerequisites.py`, `test_c3_release.py`, `test_c3_a4_freeze.py`), job `bash-c0a128f1594849ac`, log `reports/20261212-01-release-path-evidence/focused-final.log`.
- Real-shape dry run: **T0 PASS, T1 PASS**, `test_released=true` for both, `protected_partition_accesses=[]`; job `bash-a5eebddf9efd4e87`. Scene `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/p0-real-shape-dry-runs/20261212T043305Z`.
- Matched full `r1/tests`, same Python 3.11.5 / pytest 7.4.0 / harness `9bb41680` environment, fresh TMPDIRs, one-thread BLAS/OpenMP, LightGBM absent, serial: base `33e4625f6` **105 failed, 5,558 passed, 187 skipped, 2 warnings, 27 errors** (132 exact FAILED/ERROR IDs); final tip `8c375cea6` **104 failed, 5,614 passed, 180 skipped, 2 warnings, 27 errors** (131 exact IDs). **0 new failure/error IDs.** The one missing ID is `test_c3_release.py::test_author_rows_find_what_the_analysis_guard_finds_on_the_real_plan`, now passing. The plain base command stopped at the two known missing-torch collection errors, so both matched lanes use `--continue-on-collection-errors`; that collection-stop log is preserved separately.
- `git diff --check` and `py_compile`: PASS.

## Independent review

- Fresh reviewer: `p0-release-reviewer-r2` (did not write the candidate).
- Review branch/tip: `review-20261212-01-release-path-supersession-r2` @ `6c248b6c6d1b047f2f5596ee68c267529bd6358a`, a direct child of the implementation that adds only the review record.
- Review record: `docs/r1/reviews/P0_RELEASE_PATH_INDEPENDENT_REVIEW_R2_20261212.md`, SHA-256 `8ad22c651cc40640eca131ecbc88fcc09d0d2facdfd6bf2f1c10b3c8735d462b`.
- Verdict: **FINAL VERDICT: ACCEPTED WITH MINORS** at `7afb2cfcb23f02f4d3f231df99e2b016446acc03`. The sole low minor is defense-in-depth (`signed_chain["c1_rates"]` is not directly compared with the signed unit-5 hash); the real chain, unit and execution hashes all equal `b74551a4…`, and the reviewer explicitly made it non-blocking. It is left unchanged to preserve the reviewed implementation bytes.
- The reviewer independently reran the focused suite (**137 passed**) and the real-shape dry run (T0/T1 PASS, zero partition accesses). The coordinator's full tier-E review and review-only binding commit remain the next publication gate.

## Required hashes and commits

| Item | SHA-256 / commit |
|---|---|
| Base | `33e4625f6af8b04a4745f08508b0440cef783d47` |
| Implementation | `7afb2cfcb23f02f4d3f231df99e2b016446acc03` |
| Implementation tree | `0daef813d769ceb71947ea23c6fbce1eb432d2ca` |
| Draft-rebind commit | `ad96064330ee7b101a69a1bff671fe124467cbcf` |
| `r1/c3/release.py` | `df803881ab972989aa22b0742e9c9cf8e0464af65fefb4bdc4bb2014ee1235fc` |
| `r1/c3/release_prerequisites.py` | `0d80b93237700a993d331f6d52254132abfdcb6e0f603302f19f0541b7a403b7` |
| Supersession draft | `3248221e0ec59fffff97730b215b5cfd7e1abd5636fc487855c7ad9e3d9e77eb` |
| Real-shape result | `1aaf411e4b06579f19f52218beabe142f10156c73c0f965a087c6730a0bed936` |
| Dry-run simulated signed copy (not authority) | `0d7772ed62cd458be206f2487c608ba35772491f4044690ef554fa2484f8680a` |
| Final branch tip / tree | `8c375cea6fdb40e5b61d1fdc02db28761c264cbc` / `ca071fcd62fb6ac2858425eeece69531018f6d97` |
| Independent review commit | `6c248b6c6d1b047f2f5596ee68c267529bd6358a` |
| Independent review record | `8ad22c651cc40640eca131ecbc88fcc09d0d2facdfd6bf2f1c10b3c8735d462b` |
| Independent real-shape result | `5493e5242e49233d84893c07831cd077f985035a1d18ccd2ebb24be206e7a57a` |
| Matched-suite summary | `05d09ac1ba76d9243f1404c898cf5b6ceda9ec0c62f6f77b997891a742337f07` |
| Base FAILED/ERROR IDs | `93de2fcdb678b64da412cc8d510e0d8236a60952b0279ba4607592bfa658e764` |
| Tip FAILED/ERROR IDs | `4c06e006e243dab09ea3c015c2d255a6bee8b14b6a6917bf1b9005994044f694` |

## Jobs and recorded IDs

- Focused final `bash-c0a128f1594849ac`: completed, 137 passed.
- Real-shape dry run `bash-a5eebddf9efd4e87`: completed, both tiers PASS.
- Full-suite base `bash-ead4ddca485b4c61`: completed, **105 failed, 5,558 passed, 187 skipped, 2 warnings, 27 errors**; the plain-base collection stop is preserved separately and is not the matched lane.
- Full-suite final tip `bash-9dfe47390d334def`: completed, **104 failed, 5,614 passed, 180 skipped, 2 warnings, 27 errors**; 0 new IDs versus base.
- Earlier stale focused jobs `bash-6ecb869955f84712`, `bash-1c00519888aa4d18`, `bash-5281e0e1433e43d2` were killed and discarded after test-edit errors; they are not evidence. `bash-1c34c25d8a49444b` completed 135 passed / 2 failed due to two test bugs, both fixed and rerun (2 passed); the clean final run is the 137-pass job above.
- Compute 237 / A4 attempt 1 is complete; no D.3c smoke job, lease or server exists. No duplicate submission was made.

## What happens next

1. Coordinator routes the full tier-E review at the fixed implementation, commits its review-only child, and fills `code_review_commit`.
2. Publish implementation + review-only binding + signed copy + PLAN row in one push; `release.py` must not reach main without the signed row.
3. Both later T0/T1 test-release rows carry the identical record/amendment/supersession tuple.
4. Publication to main remains with the coordinator. D.3c Units B/C follow after this P0 handoff.

**Decided alone:** preserved the signed A4 checker bytes, used the signed C1 side-branch map, mirrored the accepted PRE-SELECT node set, added the values-free real-shape dry run, and used synthetic/simulated authority only.
