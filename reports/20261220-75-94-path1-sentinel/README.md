# compute/20261219-75 add. 93 F2/F10 + add. 94: path 1 as an independent sentinel process (partial unit)

- **Task:** `compute/20261219-75`, add. 93 (F2, F3) and add. 94 (F10). There is no PAUSED. Holder: `coord/coordinator` `8b1de8775`.
- **Base:** `7f4ba44c9d31c03df59339b19560b0628d0893d1`. **Branch tip:** `compute-20261219-75-b4f-launch-binding` = `1cf1545d048b8fdd9e8fcf244253794293237110`, tree `eadadf89c`. Fast-forward push.
- **Slot:** owner-released slot w (`wt-report-round-close-w-20261215T190424Z`). The working files equal `7f4ba44c9` plus the four changed paths. There are no new branches or worktrees. The commit was built with a private index.
- **Round link:** `round.json` `verified_link` = `recovery_link` = `16777233:350220246:1797724581403847707`, phase work. No Ada contact this turn and no remote job.

## What changed

- **Path 1 is now a separate process.** `InJobDeadman.arm()` execs `tools/b4f_injob_sentinel.py` (`python -I -B`) before any workload. It runs in a new session and waits until the sentinel has written `armed.in_job.json` naming this host. The four add. 94 conditions:
  - **(i) Independent of the wrapper.**
    - The sentinel has its own session and process group, so the job's `killpg` and session signals cannot reach it.
    - It ignores SIGHUP, SIGINT, SIGTERM and SIGPIPE.
    - It outlives a SIGKILL of its host.
    - If the host dies without disarming (control-pipe EOF), it fires at once with reason `host_exit`.
  - **(ii) Its own timer.** It runs in its own interpreter, so it shares no GIL with the workload.
  - **(iii) Its own whole-tree membership.**
    - It snapshots the host's tree with start identities every 50 ms (F7): ppid walk, the host's session and group.
    - On Linux, `arm()` first makes the host a child subreaper, so double-fork/`setsid` orphans re-parent to the host and stay in the walk.
    - The Darwin development backend also follows `p_puniqueid`.
  - **(iv) Settles through the bound commands,** even with the wrapper gone: F1 fixpoint kill, the bound drain, the exactly-once release (F8 claim) and an O_EXCL `settled.in_job.json`.
- **Disarm.** The host writes `D` to a non-inheritable control pipe. The sentinel then exits without firing and records `disarmed.in_job.json`.
- **Path 2 (`b4f_containment_watchdog.py`).** It excludes the path 1 sentinel from its tree kill (F8) only when the record names this leader (pid and start identity) as host, and the sentinel is alive with that start identity in its own session.
- **`b4f_job_wrapper.py` is unchanged.** It still calls `arm()`/`disarm()`. `arm()` now returns the arming record.

## Tests (Tier 2, affected file)

`r1/tests/test_b4f_containment.py`: **14 passed, 1 skipped** (log `cont.log`). The new tests run path 1 alone, with the external path disabled:

| Case | Result |
|---|---|
| GIL-bound host (F2): C regex holding the GIL | PASS: settled at F, ok, empty, timeline (TERM at F, gone by F+5, drain by F+15, release by F+18, within R) |
| Host SIGKILLed with a TERM-ignoring child (F10) | PASS: sentinel alive after host death; `host_exit`; child killed; one release; ok |
| Host `killpg(0, SIGKILL)` of its own group/session | PASS: sentinel unaffected; settles ok |
| Disarm | PASS: sentinel exits; no settlement, no release |
| **Double-fork + `setsid` daemon (F3) on the Mac** | **SKIPPED: OPEN.** macOS has no subreaper. The middle process exits before a 50 ms snapshot, so its unique id is never seen and the lineage is lost. The daemon survived in the one Mac run (pid 16796, killed by the test cleanup). |

**The full `test_b4f*.py` suite is running detached** (Mac PID 18354, log `roundwork/r158/b4f-all.log`). It will be collected next turn. The wrapper/lane tests have not yet been run against the new `arm()`.

## Open items and residuals (stated plainly)

1. **F3 is not proven.**
   - On Linux the mechanism is the host subreaper, and it has not been tested here (Mac only).
   - **Residual after host death on Linux:** survivors' *new* double-fork orphans re-parent to init or path 2, not to path 1. Path 1 keeps every member it has already seen, by start identity.
   - Full membership independent of the host needs the **lane cgroup**: user cgroup v2 delegation exists on Ada (a0a946d4d). The sentinel would sit outside a job sub-cgroup and use `cgroup.kill` with an empty `cgroup.procs` check.
   - Proposed next step: Coordinator choice between (a) the lane cgroup for path 1 on Ada, and (b) accepting host-subreaper membership with the post-host-death residual disclosed. Either way, one Linux CPU proof is needed: an Ada CPU dry run under a valid receipt.
2. **The sentinel is still killable by an explicit `kill(pid, SIGKILL)` from a same-uid workload.** Only privilege separation or a cgroup fence prevents that. Path 2 stays the independent backstop.
3. **The CPU dry rehearsal `pbc-20261220-75-r156-rh-b8d585d3d`** (Ada PID 1719569) is informational only (add. 93). It was not read this turn because there was no Ada contact. Re-run it after the fixes.
4. **Next:** collect the detached suite, then Local -80 add. 31 re-check on this tip (F1–F10). Then the sidecar torch runtime source record (add. 93). GPU proofs wait for the owner's budget decision.

## Digests at `1cf1545d0` (sha256)

- `r1/c3/b4f_containment.py` `a0f229cb0ef71a46ec9dcf8af96fd4e8ffc1633300edc944a8e86388ce8fc8f4`
- `tools/b4f_containment_watchdog.py` `cda9ee6aad5acfddb47985bdb2185f23ed5f58112874f13dcb72458f5f75aa22`
- `tools/b4f_injob_sentinel.py` `8525400a4ac736ca829c5594e8d30d8defcebc048d4d8b2c15d87f02ef0894b5`
- `r1/tests/test_b4f_containment.py` `54767a6a85b1eded46ed8531438ed436335da55d9b334a08d8e618a22de571c8`

Job IDs: there are no remote jobs. The only local detached job is the Mac pytest PID 18354.
