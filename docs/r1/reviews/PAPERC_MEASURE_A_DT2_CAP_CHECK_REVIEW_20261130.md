# Independent Tier E re-check of the deepthought2 retry

Code-Commit: c388646f6f5099690dfd634121c6a5acaf0e6a19

Verdict: ACCEPTED

I read only Git-tracked objects. I edited nothing and ran no audit. I tried to run the Paper C tests at the base and the merge in temporary worktrees, but the session's permission mode blocked that command. So this review is static, and the base-vs-merge test run is still to do.

**What I checked**

1. **The merge brings in only the cap check.** Compared with its first parent `e29d969b` (the reviewed note plus the earlier review), the merge changes only `paperC/src/paperc/incumbent_audits.py` (+2 lines) and `paperC/tests/test_incumbent_audits.py` (+9 lines). Those two files match the branch tip `d94f5801`, and `d94f5801` differs from `527c4fab` only in the same two files. So the runner is the accepted `527c4fab` plus this one check, and nothing else.
2. **The note commit changes only the note.** `eecf0d66` touches only `docs/r1/authorizations/paperc_measure_a_20261130.md`. Across `527c4fab..eecf0d66`, the only files that change are the runner, its test, this note and the earlier review. The signed a01 note, the runtime binding and the a01 STOP record are not touched.
3. **The check itself** (`incumbent_audits.py:119-120`):
   - It is the first statement in `_audit_config`, before the task is unpacked or any cache, scratch or node process is touched.
   - It compares all four entries in `WORKER_THREAD_LIMITS` (OMP, MKL, OPENBLAS and NUMEXPR, each `"1"`) against `os.environ`. An unset variable reads as `None`, so it is refused too.
   - In a real run it should pass, because the pool's initializer `_limit_worker_threads` (line 202) sets exactly that dict in every worker before `pool.map(_audit_config, …)` (lines 257-259).
   - If it raises, the error reaches `run` through `pool.map`, which writes `out/STOP.json` and re-raises. That is the same STOP path the a01 record describes.
4. **The refusal tests** (`test_incumbent_audits.py:96-102`):
   - They are parametrized over all four variables. Each case sets three caps to `1` and one to `8`, then expects the `"all four one-thread caps"` error.
   - Each case calls `_audit_config(None)`. Getting the ValueError rather than a TypeError from unpacking proves the check runs before the task is touched.
   - `pytest` is already imported (line 8), and `monkeypatch` restores the environment afterwards.
5. **The note changes are correct:**
   - `paper_commit` is the full merge SHA `c388646f…`.
   - `plan_sha256` (`3638543c…`), `runtime_sha256` (`fdf2fbf3…`), `workers: 16`, the task, `approved: false` and the TODO `signed_by` are unchanged.
   - The new `review_path` `docs/r1/reviews/PAPERC_MEASURE_A_DT2_CAP_CHECK_REVIEW_20261130.md` matches the runner's pattern `docs/r1/reviews/[A-Z0-9_]+\.md`.
   - `review_sha256: TODO_FINAL_REVIEW_DIGEST` is the placeholder to bind. The runner refuses to launch until it equals the digest of a review that contains this exact `Code-Commit` line and `Verdict: ACCEPTED`.
   - The new sentence ("The runner checks all four values before it starts each audit configuration") matches the code. The rest of the prose is unchanged, including the 63-CPU set, the timings, the 600 s budget and the Sweep 1 cap history.

**Minor points (none blocks acceptance)**

- **No test that the check passes when all four caps are `1`.** It is covered only indirectly: the initializer applies the same dict, and the existing fresh-process test confirms the caps reach a new process.
- **The check runs after `scratch` and `out` are created.** A cap failure therefore leaves attempt paths plus a `STOP.json`. This can't happen while the initializer is in place, and the earlier host and CPU checks still run before anything is created.
- **Neither commit is on `origin/main` yet.** The local `origin/main` (`449cbb15`) contains neither `c388646f` nor `527c4fab`, and this ref may be out of date. The runner refuses unless `paper_commit` is an ancestor of `origin/main`, so the coordinator has to merge `c388646f` before Compute launches.
- **The full-suite base-vs-merge test run is still needed** before signing.
