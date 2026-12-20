# compute/20261219-75 add. 138 / add. 137 G5 / add. 129 item 7 · full b4f suite and code tip 4e0aa53a7

**Code tip:** `4e0aa53a782e28256627ae10725cc68bd3d3b304` on `compute-20261219-75-b4f-launch-binding`. It is a
fast-forward 847790dee → 4e0aa53a7, with no force push.

**Full b4f suite (detached, once, final code):** **919 passed, 5 skipped, 0 failed**, 18:34:48–18:42:39Z, Mac,
`r1/tests/test_b4f*.py`. These are the 5 known Linux/Ada-only skips: cgroup v2 ×2, F3 subreaper, `/proc` format,
`ps` in the sandbox. The suite promised in 7f379138c (add. 138) and ce4f0157c (G5) is reported here.

**Its tree.** HEAD `f53db9877` plus one uncommitted test edit. Untracked Local files `local_80_add45_*` were present but not collected. The tree had two parts.
- **The uncommitted edit.** `r1/tests/test_b4f_timing_fixtures_r3.py` adds the matched fields to the r3 per-arm rows: `endpoint_status`, `retry_allowed`, `n_decisions`, `n_actions`, and the decisions/actions/audit-gains sha256. This is add. 129 item 7, "reconcile the outstanding r3 matched fields". The timed-out 17:32Z turn wrote it, and it was never committed. It is now committed alone as **4e0aa53a7** (test only; affected file **14 passed**). The fields are populated in the fixture output: `endpoint_status: PRESENT` ×43, with `n_decisions` and `decisions_sha256` present.
- **The G5 commit 847790dee.** It added `b4f_htcondor_limits.py`, which nothing imports, and its test. That test was not in the suite's file list and passed separately: **30 passed** with `test_b4f_ladder_r4.py` (`t-g5.log`).

So **the content at 4e0aa53a7 is covered**: the suite ran on the same files, and the one added module ran separately.

Next: Local -80 add. 47 reviews T1/W1 and G5 at this tip, together with the r3 fields. For Compute, the A100-Q draft (add. 137) comes next.
