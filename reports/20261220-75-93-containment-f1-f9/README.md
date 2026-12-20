# compute/20261219-75 add. 93: containment fixes F1, F4–F9 (partial unit; F2/F3 next)

- Task: `compute/20261219-75` (add. 93; Tier 2, development only)
- Research tip **`ede766adf1f096b2567f09f2f1fa73797aecc0ce`** (`compute-20261219-75-b4f-launch-binding`):
  - parent `0632a5fa8` (the add. 92 item 3 proof job, reported in `reports/20261220-75-92-proof-job/`);
  - tree `7e6dd0cc6ae7aa733623d7075f4d0f5cf002fd25`;
  - fast-forward push only, private index.
- Slot w: detached, HEAD unchanged (75efeb829). Working files equal ede766adf. No new local branch; no worktree allocated.
- **No Ada contact, no GPU.** The running CPU rehearsal `pbc-20261220-75-r156-rh-b8d585d3d` (PID 1719569) is informational only (add. 93). It is read next turn and re-run after the full F unit.
- **This is not yet the unit for Local's re-check.** F2 and F3 remain, and Local re-checks once, on the complete fix.

## Fixed at ede766adf

| # | Fix |
|---|---|
| F1 | After the grace, `terminate_tree` **freezes to a fixpoint**: it sends SIGSTOP to every member until a fresh scan finds no new member. It then repeats SIGKILL over **fresh** scans until `EMPTY_SCANS = 3` consecutive fresh scans are empty, within ESCALATION_S. `left` always comes from a fresh scan, and `empty` is reported only after the 3 empty scans. A record carries `empty_scans` and `freeze_sweeps`. |
| F7 | `TreeTracker.snapshot` descends only from pids whose **current start identity equals the recorded one**, so a reused pid never brings in its children. |
| F6 | `reap_children` keeps every wait status (`REAPED`). `child_status` / `exit_code` give the leader's real status, for example −9 for SIGKILL. The watchdog no longer calls `Popen.poll` after `waitpid(-1)`. |
| F5 | From admission on, the watchdog wraps the spawn and the loop. **Every exit** — spawn failure, any exception — runs terminate → drain → release → settlement, records the error, and exits 1. |
| F4 | The settlement records the armings of every enabled path on this digest, and `ok` needs all of them. A production job that has not armed path 1 within `ARM_WAIT_S = 30 s` is stopped with reason `in_job_not_armed`. |
| F8 | **Exactly one release per run.** The first path to claim `release.claim` (O_EXCL) runs `release_argv` and records `release.json` (O_EXCL). The other path runs nothing and adopts that record, waiting at most CONFIRM_S. Production evidence therefore no longer expects two releases. |
| F9 | Production admission refuses an empty `drain_argv`. `ok` needs `within_R`, a **recorded, non-skipped** drain, and every phase inside its bound: TERM ≤ F + 1, tree gone by TERM + 5, drain by TERM + 15, release by TERM + 18. The absolute times sit under `termination` / `drain` / `release`, and the checks under `phases`. |

## Tests

- New: `r1/tests/test_b4f_containment_f93.py`, **9 passed**:
  - F1: a fork storm (a child every 20 ms, each leaving the process group, TERM ignored), external alone. More than 20 children; 0 survivors; `empty` with ≥ 3 scans; `ok`.
  - F6: a killed leader gives `leader_rc` −9; clean and failing exits give 0 and 3.
  - F5: a missing executable gives `watchdog_error`, settled, release run, watchdog exit 1.
  - F4: a production plan whose job never arms gives `in_job` arming None, not `ok`, release run. Plus the `in_job_not_armed` branch.
  - F7: deterministic table.
  - F8: two settlements give one release, claimed and adopted.
  - F9: no `within_R`, skipped drain and late TERM each give not `ok`; production refuses an empty drain.
- The existing fixtures now bind a drain: `test_b4f_containment._plan` and `test_b4f_lane_launch._sealed_plan` (one line each).
- **Full b4f suite at ede766adf: 545 passed, 0 failed** (102 s; 9bb4168 harness clone clean).

## Next (the same unit, before Local's single re-check)

1. **F2 + F3. Path 1 becomes its own process.**
   - `arm()` forks a small sentinel inside the job's session, with its own timer.
   - On Linux the sentinel is a child subreaper of the job's tree. On the Mac (tests only), membership comes by start identity.
   - At F it SIGKILLs the job leader first, then runs the same freeze-and-kill sweep and the settlement.
   - It is proven against a GIL-holding workload (catastrophic regex) and a double-fork + `setsid` daemon, with path 1 alone. This also removes F1's self-exclusion.
2. Then: in-job-alone fork-storm test, the C12 RUNPATH binding (a) plus the `bin/` library digests, and the b4f torch runtime source record (Ada, under a valid receipt).
3. Then the rehearsal re-run on the final tip, the proof launcher, the paired endpoint fixtures, the consolidation, and C4 detached.

## Changed research files at ede766adf (sha256)

```
f0706bd73c281f58095c40235915abaeaa3f6367cadeef40bcee93ae29b4e6d8  r1/c3/b4f_containment.py
c2126f0925f8a0f67bf05265f62e1f45086cf44319b75070ff926bbd3018e54b  tools/b4f_containment_watchdog.py
e4350f83a0b09e8f6b1e835774f80ddedf67b036036aad5317ce539247b4220e  r1/tests/test_b4f_containment.py
aa79daccb6cc597f19f1e10b2b5f51eaaf50409a1d3d6c55d2924cf8355f8c75  r1/tests/test_b4f_lane_launch.py
511cfaf47933927aa6a3a52e53750c056b9b096647d78af83c6e1d780602ed0a  r1/tests/test_b4f_containment_f93.py
```

## Inherited local names

None created. Slot w stays detached at 75efeb829, with working files equal to ede766adf.
