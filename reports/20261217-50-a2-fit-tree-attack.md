# local/20261217-50 — A2 read-only attack on the fit-tree code (tier 2)

for: coordinator / science

## Stated before the work

- **Task ID.** `local/20261217-50` A2 (P0, read-only attack under the Coordinator's 14:31/14:44 notes): new tree code `e65f9afee` (merge of `8499823ee` on `coord-20261217-51-a4-fit-tree`) in `r1/c3/a4_audit_runner.py` and `r1/tests/test_a4_v8_tree.py`. No change to the runner; report only. Linux synthetic fits/test seeds only; no real seed, campaign data, outcome or protected read.
- **Pause and holder.** Checked immediately before: `.work-edits/paperbc-flow/PAUSED` absent, `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`, fetched `origin/coord/coordinator:COORDINATOR` names session 76a2b79d; latest `STATE.md` 14:47/14:44/14:31 read. No blocker.
- **Base SHAs.** `origin/main` `5fc5b56d5` (documents only; code candidate `e65f9afee`), `origin/coord/coordinator` `650d1472a`, `origin/coord/local` `ad4f8e634`. A2 ran in `/tmp/pbc-card51-attack` on deepthought Linux CPUs 8-23 (`e65f9afee` runner + tests extracted read-only; no worktree/branch allocated for A2).
- **Next action.** Attack the four named tree/scan surfaces, report each trigger, real-worker/harness/proposal reachability, consequence and smallest remedy at once. Part B branch `local-20261217-50-a4-confirmation-pair-check` @ `c26af63a3` was already pushed before the 14:44 order; its full suite was already running on the Mac and is being left to end and reported separately, no other suite started.

## Findings (2 cases, one root: runner-side non-fit processes are taken into the fit tree)

Trigger in all cases: `_run_fit_in_group` snapshots `_FIT_TREE["not_fit"]` as only the **direct children of the runner at start**. `_linux_fit_members` then treats every process with `ppid == runner` (and every descendant of a member) as the fit unless it is in that snapshot. A non-fit descendant of the runner whose parent ends during the fit is reparented to the subreaper (the runner) and enters the fit tree.

### A2-1. Pre-existing child's orphaned grandchild is taken into the fit, charged and killed

**Trigger/repro.** The runner process starts a pre-existing child `P` (not a fit) which forks grandchild `G`; `G` records its pid and sleeps/burns CPU. `P` exits during the fit, so `G` is reparented to the runner and has `ppid == runner`. `not_fit` contains only `P` (not `G`).
- With sleeping `G`: fit returns `kind="ok"`, `cpu=0.017`; `G` is **gone** after `_run_fit_in_group` (killed by `_kill_group` as a fit member).
- With `G` burning 1.2 CPU-s after reparenting and a 1.0 CPU-s fit reservation: `_run_fit_in_group` raises **`_FitCpuLimit`** (cpu 1.0) although the fit itself used no CPU; the non-fit `G` was charged and killed. Repro script: `.scratch/card50-work/exp_a2_wrong.py` and `exp_a2_wrong_charge.py`.
- Same root in the opposite direction: a **new direct child of the runner** created during a fit by another thread (not in `not_fit`, `ppid == runner`) is also taken into the fit and killed (experiment: `new_child_during_fit`: fit `ok`, `new_pid` not alive after). Repro in `.scratch/card50-work/exp_a2_wrong.py`.

**Reachability.** The released production entry point is the standalone `python -m r1.c3.a4_audit_runner` process: while `_run_fit` runs it has only the fit child and the guard child (guard is added to `not_fit`), and it starts no thread or other child. The real worker, harness and proposals run **inside** the fit tree, so they cannot make a non-fit process of the runner. Not reachable by the released CLI path. It is reachable if `run_audit_plan` is called as a library in a process that already has other children/threads (not the released audit CLI). Per the 14:44 rule this is advice; not a blocker for the pilot.

**Consequence.** An unrelated process of the host/runner is killed; if it burns CPU, its CPU is charged to the fit and can stop the audit (`_FitCpuLimit` -> `AuditBudgetStop`). If it were doing work of another owner in the same runner process, that work is lost.

**Smallest remedy (for the Coordinator to decide).** At fit start include **all existing descendants of the runner** (the whole `below` table from `_linux_fit_members(runner)`, not only `rec[0] == runner`) in `not_fit`; then `P`'s `G` stays excluded even after reparenting. A new unrelated child of the runner created during a fit remains indistinguishable from a reparented fit orphan by `ppid == runner`; avoiding creating any other child/thread in the audit runner process during a fit (true for the released CLI) or a kernel cgroup/scope per fit is the robust boundary. Candidate commit stays under Coordinator ownership.

## No finding on the other named surfaces (attempts and numbers)

- **Processes that leave the tree or the count:** `a4_v8_tree.py` and `a4_v8_points.py` baseline on `e65f9afee` Linux: **25 passed in 34.68 s**. Own attacks: fit spawns a detached spawner (`setsid`) that continuously forks short grandchildren; grandchildren also detach with `setsid`; fit returns while they are starting new children. 5 + 30 runs (without) and 20 runs (with `setsid` grandchildren): **0 survivors** after `_run_fit_in_group`, all fits `kind="ok"`, charged CPU 0.13–0.19 s on a 1.0 CPU-s limit with children's visible clocks inside the limit. No tree/count escape found.
- **A fit that ends while children start new children:** same spawner runs above; `_kill_group` and the confirmation loop ended every recorded grandchild and the spawner; no survivor in 55 runs. No finding.
- **False stops on a busy host:** **250 normal fits** (0.05 CPU-s, limit 1.0 CPU-s) beside **6 shell loops** launching `/bin/true` and detached `(/bin/true &)` short processes that are **not children of the runner** (launched via `setsid ... &` from a shell that exited before the fits): **250 ok, 0 limit, 0 AuditRunError, 0 other** in 37.36 s. No false stop reproduced.

## Slots, jobs, next

- A2 used no worktree/branch; scripts and logs are in `.scratch/card50-work/` and `/tmp/pbc-card51-attack` (test copy only). No remote scheduler job/submission/billing ID created or changed; all remote experiments ran foreground under `taskset -c 8-23` and exited.
- Part B branch `local-20261217-50-a4-confirmation-pair-check` @ `c26af63a36e56dd5e5a67fa0d0ff55acfcdaf0e1` (base `b4e7e76d6`) remains pushed; its already-running full suite (local job `bash-09702c0f2fc543dc`) is left to end per the 14:44 note and will be reported; no other suite started. Report slot `.scratch/local-report-20261213-90-storage-inventory` updated from `ad4f8e634` to this report and pushed to `HEAD:refs/heads/coord/local` without force.
