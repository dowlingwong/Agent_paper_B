# Independent Tier E review of the deepthought2 retry

Code-Commit: 527c4fabdbc8f47e6e21c4c7ebcc69da4948aba5

Verdict: ACCEPTED

This is a fresh Tier E review of the executable merge `527c4fab` against base `0b5b4b04` (the base equals `origin/main`), and of the unsigned note `86fa6017`. I read only Git-tracked objects. I did not run pytest, did not write any files, and touched no server, secrets, sealed data or models. The separate base/tip test suite is still pending.

**What I checked myself**

1. **Merge integrity.** The merge differs from the base in exactly four files: the runner, its test, the draft note and the preparation review. All four are identical to the branch tip `fdf0d1c2`. The runner and test files are also identical to the commit the preparation review covered (`42469096`); later branch commits changed only documents. The unsigned note commit changes only the note file.
2. **Signed a01 and the base runner.** The signed a01 note `paperc_measure_a_20261127.md` is unchanged: the same file version sits at the merge and on `origin/main`. The base runner is unchanged from the a01 code pin `9f8edcc1`. The a01 STOP record commit `1746c12a` is part of `origin/main`. Its record matches what the new note says carries over: plan `3638543c…`, runtime `fdf2fbf3…`, registry `15ed0260…`, 16 workers, three 600 s `digits_mlp` timeouts on 40 CPUs.
3. **PLAN row R1-PAPERC-A-DT2.** The row asks for deepthought2, a CPU set of at most 64, a reserve of 10 inside the set, all four thread caps set to 1, a new launch row, and nothing else in (a) changed. The code meets each point:
   - The host check is now `deepthought2`, and the worker count must be 1 to 54.
   - The affinity width must be between workers + 10 and 64. On a host without affinity support the width reads as zero, so the check refuses.
   - The runtime's `free_cpu_floor` must equal 10.
   - The note path and launch row are now `paperc_measure_a_20261130.md` and `R1-PAPERC-MEASURE-A-RELAUNCH`. The note says the coordinator publishes it under R1-PAPERC-A-DT2 and binds its digest in the RELAUNCH row, which matches the code.
   - The plan, seeds, harness `6adf385`, `K`, the audit rules and the summary are untouched.
4. **Where the guard runs.** The host and CPU check runs after the note, review, PLAN and pin checks, and before `prepare`, `scratch.mkdir()` and `out.mkdir()`. A refusal therefore creates no attempt paths.
   - For the bound values (16 workers, 63-CPU mask, floor 10), the bounds work out as 1 ≤ 16 ≤ 54 and 26 ≤ 63 ≤ 64, so the check passes.
   - The tests cover each edge on both sides: 0 and 55 workers, widths 57 and 65, floor 9, the wrong host, and accepted cases (1,11), (48,58) and (54,64).
   - Splitting the hostname on the first dot accepts the full name `deepthought2.etp.kit.edu`.
5. **Thread caps reaching the node processes.** Each pool worker sets all four caps to 1 when it starts. The test confirms that a fresh child process sees the caps as 1 while the parent keeps its own value of 8. The node processes are launched by `r1/c3/audit.py:321` through the pinned harness with the seed variables added.
6. **Semantics.** The key block keeps the task `local/20261127-19a` that the code expects, and the plan digest, runtime digest and review path match what the code checks. The run still requires `approved: true`, a non-TODO signer, the exact `Code-Commit` and `Verdict: ACCEPTED` lines in the review, the note's digest in the PLAN row, and the code commit being an ancestor of `origin/main`.
7. **Compute attestation.** The attestation ref `13aadb02` reports the runtime as byte-identical (`fdf2fbf3…`). Its 63-CPU list has 63 entries and leaves out CPU 86, plus 9, 23, 56 and 64, which were busy. It reports six timings from 0.7222 s to 33.5363 s and two extra runs of 1.9362 s and 2.9560 s, and it hands over 16 workers. Its review ref `5254b807` ends with `Verdict: ACCEPTED`.
8. **The note against the attestation.** `paper_commit` is the full merge SHA, `runtime_sha256` matches, and `workers: 16`. The note's statements about the 63-CPU set, re-sampling, the six timings on the 64-CPU mask, the extra jobs under 3 s, the absence of a 16-way concurrency test and the 600 s budget all match the attestation. The link to `13aadb0` points at a ref that is published.
   - The only remaining placeholders are `review_sha256: TODO_EXACT_REVIEW_DIGEST` and `signed_by: TODO_COORDINATOR_R1_PAPERC_A_DT2`, plus `approved: false`. The coordinator sets `approved: true` when signing, as was done for a01.

**Minor points (none blocks acceptance)**

- **The code allows a 64-CPU set; the note binds 63.** The code matches the row's "at most 64" wording, while the note's 63 meets the stricter "fewer than 64" reading. The note's 63 is the operating limit. A 64-CPU mask would pass the code but would break the signed note.
- **Harness inheritance of the caps is not shown in this repo.** The harness at `6adf385` is outside this repository, so I couldn't check its code. The claim that it passes the worker's environment through to node processes rests on the preparation review and on the original Sweep 1 launcher having set the caps the same way. The test shows inheritance only for a plain child process.
- **No concurrency test yet.** The attestation's timings were sequential and on the 64-CPU mask, as the note itself says. At dispatch, Compute still needs to re-sample the CPU set, enforce Paper B priority, and stop if the run's load exceeds 64.
