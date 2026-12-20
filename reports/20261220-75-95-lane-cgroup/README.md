# compute/20261219-75 add. 95: F3 choice (a), the lane cgroup. Linux proof on Ada (CPU only): PASS 4/4

- **Task:** `compute/20261219-75`, add. 95 items 1–3, with add. 93 (F3) and add. 94 (F10). There is no PAUSED. Holder: `coord/coordinator` `9ea097117` (Coordinator 76a2b79d).
- **Base:** `1cf1545d048b8fdd9e8fcf244253794293237110`. **Branch tip:** `compute-20261219-75-b4f-launch-binding` = **`1b9f635373435308fba70834d6b6ab06d512603c`**, tree `e9c097af4300b0e9b1f07f39c10690b482593a62`. Fast-forward push.
- **Slot:** owner-released slot w (`wt-report-round-close-w-20261215T190424Z`). It is detached and its HEAD is unchanged. The commit was built with a private index. No new branch or worktree.
- **Round link:** `round.json` `verified_link` = `recovery_link` = `16777233:350220246:1797724581403847707`, phase work. This equals the link in Coordinator receipt `receipt-0557.txt` (read at 05:57:42Z, `issues []`). Ada contacts this round: 06:07:15Z (launch) and 06:12:33Z (read). Both were made under that receipt, 5 min 18 s apart, from one loop.

## 1. The detached suite from add. 93/94 (item 1)

- Mac PID 18354 at `1cf1545d0`: **548 passed, 2 failed, 1 skipped.**
- Both failures were thread-era assertions, `armed.pid == os.getpid()`, in `test_b4f_lane_launch.py::test_add88_wrapper_arms_the_in_job_deadman_before_any_work` and `test_b4f_proof_job.py::test_in_job_alone_arms_the_deadman_without_the_external_path`.
- Since add. 94, the arming record names the separate sentinel as `pid` and the job as `host_pid`.
- **Re-baselined by design:** the tests now assert `process is True`, `host_pid == os.getpid()` and `pid != os.getpid()`. No other test changed.

## 2. What changed at `1b9f63537` (item 2)

- **The plan binds `lane_cgroup`.** It is in `plan.json` and under the digest. `load_plan` refuses a plan that does not bind it; there is no default.
- **The job sub-cgroup.** `prepare_job_cgroup` creates `b4f-job-<digest16>` below the caller's delegated cgroup v2 parent and records it once (`cgroup.job.json`, O_EXCL, 0444). It refuses in each of these cases:
  - no cgroup v2;
  - no writable delegated parent;
  - the sub-cgroup already exists;
  - `cgroup.kill` is missing.
- **Path 2** (the watchdog) creates the job sub-cgroup **before arming**. If it cannot, it never arms and writes `refused.external.json` (exit 4). It spawns the job into the sub-cgroup through `preexec` (before exec, so before any fork), records `leader_cgroup`, and stays outside, in the scope.
- **Path 1** (the sentinel) checks that the host is in the job sub-cgroup, then moves itself into its own sibling leaf `b4f-p1-<digest16>` before arming. It verifies that it is outside the job sub-cgroup; otherwise it refuses with `refused.in_job.json`, exit 4. The host learns of a refusal at once (`wait_armed` watches the sentinel's exit) and never starts work.
- **Termination, both paths:**
  - membership includes every pid of the job subtree (`cgroup.procs` over the subtree);
  - at F, TERM goes to every member;
  - after the 3 s grace, `cgroup.kill` is written, then repeated with every SIGKILL sweep;
  - `empty` needs `cgroup.procs` empty over the subtree **and** `cgroup.events` `populated 0`, on 3 consecutive fresh reads. Reads fail closed;
  - start-identity tracking stays the secondary record.
- **Settlement** has a new phase, `lane_cgroup_killed_and_empty`, and `ok` needs it whenever the plan binds `lane_cgroup`.
- **Admission:**
  - refuses a `lane_cgroup` plan unless the recorded job sub-cgroup has the right layout, has `cgroup.kill` and is empty;
  - **refuses production on Linux (Ada) without `lane_cgroup`**;
  - `admitted.json` records the job sub-cgroup.
- **The paths stay independent.** They are separate processes with separate timers and armings. Disabling one does not disable the other. Only the kernel mechanism is shared.
- **New `tools/b4f_cgroup_dryrun.py`:** the CPU-only dry-run driver used below.

## 3. Tests (Tier 2)

- **Affected set** (`test_b4f_containment_cgroup.py` (new, 12 tests), `test_b4f_containment.py`, `test_b4f_containment_f93.py`, `test_b4f_proof_job.py`, `test_b4f_lane_launch.py`): **76 passed, 2 skipped** (`aff95.log`).
- **Full `r1/tests/test_b4f*.py` on the final code `1b9f63537`: 560 passed, 2 skipped, exit 0** (`b4f-all95.log`, 120 s).
- Both skips are Linux-only:
  - the real-cgroup dry run, which needs a delegated, writable cgroup v2;
  - the old host-subreaper daemon case.

  Section 4 runs that same dry run on Ada.
- The new Mac tests cover:
  - the plan binding and the refusal of an unbound plan;
  - admission refusals (no job sub-cgroup; production on Linux without the lane cgroup);
  - the watchdog never arming, and the sentinel refusing at once, without a job sub-cgroup;
  - fail-closed reads: a populated subtree, a nested pid and an unreadable cgroup each count as not empty;
  - termination reporting `empty: false` while the cgroup is populated, even after the tracker killed its own members;
  - settlement `ok` needing the cgroup phase;
  - the layout check of the job sub-cgroup record.

## 4. Ada CPU-only dry run, one per path (item 3): PASS 4/4

- **tmux `pbc-20261220-75-r158-cg-1b9f63537`, pane PID 2007757**, launched 06:07:26Z. It finished with status 0, and the session is gone.
  - Directory: `/data1/zli538/paperbc_ada_20261219/b4f/pbc-20261220-75-r158-cg-1b9f63537/`.
  - Intent and submitted were recorded with this key.
- **Bundle** `deploy.tgz` sha256 `0fda911f964caa6ae38e6caab06aa86558824322915381c1d50832ee97ad0988`. Its sha256 was checked on Ada before extraction, and the manifest was checked again by `cpu.sh`.
  - It contains blobs of `1b9f63537`: `r1/__init__.py`, `r1/c3/__init__.py`, `b4f_containment.py` `c35f5bba…`, `b4f_containment_watchdog.py` `f8eda073…`, `b4f_injob_sentinel.py` `2ba534b4…` and `b4f_cgroup_dryrun.py` `5873a303…`.
  - `cpu.sh` and `manifest` are attached.
- **Environment:**
  - host `ucrtasl`, kernel 5.15.0-151;
  - the private `runtime/cpu311` Python 3.11.12, with `CUDA_VISIBLE_DEVICES=""` and `LD_LIBRARY_PATH`/`LD_PRELOAD` unset;
  - run under `systemd-run --user --scope -p Delegate=yes`, in scope `user@1008.service/app.slice/pbc-20261220-75-r158-cg-1b9f63537.scope`.
  - **No GPU context, no card, no lease.**
- **Each run's tree is hostile** (test span R = 27 s, T = 2 s):
  - the host ignores TERM;
  - a TERM-ignoring child has a TERM-ignoring grandchild;
  - a **double-fork + `setsid` daemon** ignores TERM.

  Each path runs alone with the other disabled, in two variants:
  - `deadline`: the host hangs to F;
  - `host_kill`: the host SIGKILLs itself once the tree is up. For path 1 this is the F10 host death; for path 2 it is the leader exit.

| Path alone | Variant | Reason | TERM − F | cgroup.kill − F | Gone − F | Release − F | Settled ok |
|---|---|---|---|---|---|---|---|
| in_job (sentinel) | deadline | deadline | +0.074 s | +3.152 s | **+3.383 s** | +3.418 s | yes, within R |
| in_job (sentinel) | host_kill | host_exit | −5.744 s | −2.692 s | −2.465 s | −2.432 s | yes, within R |
| external (watchdog) | deadline | deadline | +0.068 s | +3.145 s | **+3.387 s** | +3.419 s | yes, within R |
| external (watchdog) | host_kill | leader_exit | −5.274 s | −2.192 s | −1.969 s | −1.941 s | yes, within R |

All 14 checks per run passed in every run:
- **Before F**, the host, child, grandchild and **daemon** were all in `b4f-job-<digest16>`. The daemon was re-sessioned and re-parented, and it was still a member.
- **The paths were outside it:** the sentinel in `b4f-p1-<digest16>`, the watchdog in the scope.
- `cgroup.kill` succeeded.
- `cgroup.procs` was empty and `populated` was false at settlement, **and again when the driver re-read them afterwards**.
- Every recorded pid was gone.
- There was exactly one release, and the other path was untouched.
- For `deadline`: TERM came at F, the tree was gone by F + 5 and the release came by F + 18.
- Every settlement was within R.

**F3 is closed on Linux for re-sessioned orphans, including after host death.** In `in_job` `host_kill`, the host was gone, and the daemon it had left behind was killed through the job sub-cgroup.

**Old rehearsal `pbc-20261220-75-r156-rh-b8d585d3d`** (Ada PID 1719569; informational only, add. 93; read 06:07Z):
- status 0, `all_pass: true`;
- six runs, `summary.json` sha256 `fe00caa67939011578c77ffd162a1bf3e35c27446028dc84ce5393044a4a88ff`;
- the session has ended.

It ran the pre-fix code at `b8d585d3d`, so it does not count.

## 5. Residuals (stated plainly, for 8h r3)

1. **A same-uid workload can still kill a sentinel by pid** (`kill(pid, SIGKILL)`). The other path is then the backstop, and vice versa.
2. **A same-uid workload can also migrate itself out of the job sub-cgroup.** It can do this by writing its pid to the scope's `cgroup.procs`, because the scope is delegated to the same uid.
   - The start-identity tracker (secondary) still follows such a process by lineage while it is visible.
   - Both residuals need deliberately hostile code. Only privilege separation would remove them.
3. **These are CPU-only dry runs on the short test span.** They do not count as the eight GPU proofs (add. 92), which still wait for the owner's budget decision.
4. **The production placement must run the watchdog inside a delegated user scope.** That is `systemd-run --user --scope -p Delegate=yes` around the path-2 start, as used here. Admission enforces the result (no job sub-cgroup → no admission), but the launch command that wraps the scope is not yet in the deployed chain. That belongs to the proof-harness/launch binding and is the next mechanical step.

## 6. Sidecar runtime source record (add. 93): the versions are NOT fully recorded. Reported before any build

Nothing was built. These are the two candidate source records for the K/P sidecar evidence:
- **Calibration/fit:** `coord/compute` `reports/20261216-12-kev-fit-f0/fit_report.json` `host`. It records TASL-7, venv `/home/dowling/r1_trackp/venvs/trackp-gpu`, Python 3.12.15, **torch 2.6.0+cu124**, CUDA 12.4.
  - transformers and peft are **not** recorded. The run script prints them, but the published log does not contain that line.
- **Sidecar timing on the A100:** `reports/20261219-75-a100-qualification-r3-stop/receipt/` (and `-fail`). The runs used the container `ghcr.io/dowlingwong/r1-htc-gpu@sha256:49dd9900e0bbb004fe1f45573583cf0cffeb9fe3d98f0ef6d3aa16fb4fe75949`, env `/opt/r1/envs/trackp`, Python 3.12.
  - **No torch or transformers version is recorded.** Only a warning shows Triton 3.2.0 and that flash-linear-attention is absent.
- The two records come from different environments, and neither pins the full dependency set.
- **Coordinator choice needed:** which record governs. One option is to read the image's `/opt/r1/envs/trackp` freeze, CPU-only and read-only, and use that freeze as the source. Only then build `/data1/zli538/paperbc_ada_20261219/b4f/runtime/` and run the C12 torch half.

## 7. Next

- Local's single re-check (-80 add. 31) on **`1b9f63537`**, covering F1–F10 and the add. 95 lane cgroup.
- Then the scope wrapper in the deployed launch chain (residual 4).
- The sidecar runtime waits for the choice in §6.
- **GPU proofs wait for the owner.**

**Job IDs:**
- Ada tmux `pbc-20261220-75-r158-cg-1b9f63537` (pane 2007757): finished, status 0.
- Ada r156 rehearsal (1719569): finished.
- No HTCondor job. No local detached job is left (the Mac full suite finished, exit 0).

## Digests at `1b9f63537` (sha256)

- `r1/c3/b4f_containment.py` `c35f5bba19544601be933b9938a96586c10f7a3098bfec76d731dfcf26699805`
- `tools/b4f_containment_watchdog.py` `f8eda073d65ad29490cc356130606afe56cf6b7d454874a9a9a0cf069d10245a`
- `tools/b4f_injob_sentinel.py` `2ba534b42993d88294d040eebf42ed842e82c1e488852ce00d89f5490413e90c`
- `tools/b4f_cgroup_dryrun.py` `5873a30311539d7ab63bc18afcbe8e3922eb794a46dd37b2ed804cccd8e99d9e`
- `r1/tests/test_b4f_containment_cgroup.py` `71983bda4b57b3912b5c30591dce3ec15326487bad989ab07ca7a2a054f674b6`
- `r1/tests/test_b4f_lane_launch.py` `dab8a2a0750b6e845165e759d7c53b1c7016c8026830e9f4cf6f81d4d444735e`
- `r1/tests/test_b4f_proof_job.py` `e4c68c92ceca59664bb139b20868e3fa61cebd1da68df8c43c0da9c46201d741`
- Ada `out/summary.json` `99746715141768bdef9d14f788db0c4d6a53ff2996828c8571a70693bade0156` (attached as `ada_summary.json`)
