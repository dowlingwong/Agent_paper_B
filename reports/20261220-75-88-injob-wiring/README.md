# compute/20261219-75 add. 88 item 2 (part): the in-job dead-man is wired into the `ada_lane` run path

- Task: `compute/20261219-75` (add. 88 item 2, "Next" step 2 of `20261220-75-88-containment`)
- Branch `compute-20261219-75-b4f-launch-binding`, tip **`7da1e8917124f16155526acc03c06c244655008d`**:
  - parent `665487ba740b9b564d037ba18ef43ead9e15b451` (add. 90 N12/N14);
  - tree `d1318b07109ef8cd3f1e357276af5058c7c0436a`;
  - fast-forward push only.
- Slot `wt-report-round-close-w-20261215T190424Z`: detached, HEAD unchanged at 75efeb829, working files equal 7da1e8917. The commit was built with a private index. No new local branch; no worktree allocated.
- No launch and no remote job. The only Ada contact this turn was the read-only C12 check (`20261220-75-90-c12-ada-env`).

## What is wired (`tools/b4f_job_wrapper.py`)

**Bind time (`__init__`, `ada_lane` only).** The config's `containment` must also name the sealed plan:
- `run_dir` (absolute) and `plan_sha256`;
- the plan is loaded with `b4f_containment.load_plan`, which verifies the digest and the arithmetic.

Binding is refused for any of these:
- a missing or malformed field;
- a digest mismatch;
- a plan whose span or T differs from the config's span and T (so `useful_s` must agree with the plan);
- a proof-mode plan (a path disabled).

**Run time (`run()` → `_arm_in_job_deadman`).** This runs **before any lane, card, service or storage step**. The job refuses to start unless all of these hold:
1. It carries the external watchdog's spawn environment for **this** plan: `B4F_CONTAINMENT_RUN_DIR` and `B4F_CONTAINMENT_PLAN_SHA256`, which `tools/b4f_containment_watchdog.py` sets. A job not spawned by the armed watchdog is refused.
2. `admitted.json` exists and matches the digest, with `disabled_path` null.
3. The dead-man's F equals the bound F, and `time.time() < F`.
4. `InJobDeadman.arm()` succeeds. `armed.in_job.json` is O_EXCL, so there is one job per plan, and a second start on the same plan is refused.

On every exit (complete, held, refusal or exception), the dead-man is disarmed in `finally`. If F is reached first, it fires as before: it kills the whole tree, settles, then SIGKILLs itself.

`wrapper.json` now records `containment` (run_dir, plan_sha256, span, R, T, F) and the `in_job_armed` record.

**Launcher sequence (unchanged module API):** seal → start the external watchdog (its own session, armed) → `admit` → the watchdog spawns the wrapper → the wrapper arms path 1 → work.

## Tests (Tier 2, affected; Mac, local only)

- `test_b4f_lane_launch.py` has 3 new tests:
  - **`binds_the_sealed_plan`** covers the span and T binding, the F arithmetic, a missing digest, a missing or relative run_dir, a digest mismatch, another span, another T, and a proof-mode plan.
  - **`arms_the_in_job_deadman_before_any_work`** runs a full unit:
    - `armed.in_job.json` exists before `lane.acquire` and at every arm;
    - the armed record carries the digest, F and this pid;
    - `wrapper.json` records the binding;
    - the dead-man thread ends after the run, and it never fired.
  - **`refuses_to_start_unarmed`** covers five cases: no spawn environment, a spawn environment for another digest, a plan not admitted, a second arming on the same plan, and F already past. In every case: no arm, no runner, no lane record and no lease.
- The shared fixture `_wrapper_config` now seals and admits a real plan. The external record names the live test process, and `CT.admit` writes `admitted.json`. `_load_wrapper` installs a test-only spawn-environment descriptor, which a test can override per instance.
- `r1/tests/test_b4f*.py`: **527 passed**, 0 failed (524 + 3 new) in 72 s, on the 9bb4168 harness clone. The clone was clean after the run.
- Firing at F is covered by the existing `test_b4f_containment.py` in-job-alone proof (R 27 test span), which this change leaves alone. It is not repeated in-process here, because the dead-man SIGKILLs its own process.

## Changed-file SHA-256 at 7da1e8917

```
1617dd332f866238fe493016270246516cc8512df0296cba48875226ee25d493  tools/b4f_job_wrapper.py
a8d217daeb230c717cf51b3df5d3f98b8d976f1587848910243a25eeecd70de3  r1/tests/test_b4f_lane_launch.py
```

## Open or needed

1. **Ada containment proofs** for each path alone, at the deployed placement. The prerequisites:
   - a content-verified checkout of 7da1e8917 in the private b4f root;
   - the bound release command and the drain probe for the proof plans;
   - a verified idle card for the GPU drain.

   The 30,579 s proof standard still needs the ruling (`20261220-75-88-containment`). These go in a later turn, as detached tmux sessions with intent and submitted records, at least 5 minutes apart.
2. **C12:** two Coordinator choices are open: the llama-server cwd/RUNPATH rule, and the sidecar torch runtime (`20261220-75-90-c12-ada-env`).
3. Then the paired endpoint fixtures, the consolidation (block digest `7da15791…`), and C4 detached on the final tip.

## Inherited local names

None created. Slot w stays detached at 75efeb829, with its working files equal to 7da1e8917. The private index files are in the Compute scratch directory.
