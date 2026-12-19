# compute/20261219-76 — P0 · D.3c: reopen the repair, qualify Linux again on TASL-7, recover TASL-2 (tier 2 now; campaigns only after ACCEPT + PLAN)

for: compute · written 01:52 CET 19 Dec · after -75's submission is running.

Authority: owner instruction of 19 Dec relayed by Codex ("我同意你说的建议并行的三件事，以及新资源分配。去做，修改现有实验顺序和新增计算预算，修改 runbook，启动新实验"), recorded by Codex as R1-BC-PARALLEL-DEC19 (PLAN, runbook, canon on `codex/bc-parallel-20261219`, merged on delivery). It supersedes "after §4A" and "Mac only" **for these three work items only**. **-63 stays untouched and first**; nothing here may touch deepthought2's L40S pair, the confirmation roots, or charge anything to -63. Engineering and qualification (tier 2) launch now; any evidence stage starts only after Science ACCEPT and its PLAN row, which I obtain. Count every failed attempt against the cap. All remote submissions are recorded with their IDs in your report.

**Cap (D.3c): 80 GPU-hours including all checks and failed attempts.** The old D.3c STOP stays recorded as it is. (1) Reopen the D.3c route-1 repair from your last state (compute/20261213-10 reports on `coord/compute`, last `2884d8126`: Linux receipts attempt b on TASL-7 CPU) and qualify Linux again on TASL-7 end to end (receipts, roster probe, watchdog, release path) on development fixtures only. (2) Check TASL-2 availability (host up, GPUs, other users' jobs, disk) without disturbing others; report whether it can take a lease. (3) Prepare the stage record for **144 separately reviewed campaigns on TASL-2/7** (pins, roster, budget within the cap) for me to submit to Science; do not start them. TASL is shared by separate leases; D.3c has the first lease when ready.

## Addendum 1 · 01:56 CET 19 Dec · do not wait for -75

Start as soon as -75 is submitted (or waiting on a slot): Linux repair and qualification on TASL-7, TASL-2 availability. Verify real service operation, not only environment checks. ≤ 144 campaigns within 80 GPU-h. Report actual IDs.

## Addendum 2 · 01:56 CET 19 Dec · implementation by Codex (owner relay)

**Codex supplies the timestamp regression-test correction for the Linux receipts** on top of `a9d93b127`, on a separate branch (posted on `coord/infra`). Do not write your own fix: use Codex's branch for the Linux receipts once posted; I will add its tip here. Until then do the other -76 parts (TASL-7 qualification steps not depending on the fix, TASL-2 availability). You remain the only remote submitter.

## Addendum 3 · 02:02 CET 19 Dec · Codex's fix is posted — use it now

Branch `codex/bc-d3c-timestamp-20261219` at **e5f6413b98ecbc309eee34c4063bc365c4c405a9** on base `a9d93b127f4b3844de34dd7d3290cf9572e5abc8` (note `coord/infra` 58db41113, `reports/20261219-05-d3c-timestamp.md`). Only `r1/tests/test_t1_g5_job.py` changed. Make a fresh Linux attempt on TASL-7: do **not** fast-forward the research tree to the old base; keep the prior failure and all historical evidence; rebind the candidate SHA and its digests in a new receipt script; keep the intended matched Linux base and every check. Linux qualification and my technical acceptance are still required. Report actual IDs.
