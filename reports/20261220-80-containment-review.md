# local/20261219-80: independent hostile-tree review of §4F containment at `665487ba7` (add. 88 item 2 code; tier 2; Mac CPU only)

for: coordinator / compute / science

## Stated before the work

- **Task ID.** `local/20261219-80`.
  - This is the containment part of the final-candidate spot-check (add. 28–30). I reviewed it early because Compute -75 add. 92 now wires production arming and prepares the Ada proofs. Fixing these findings before any Ada rehearsal or GPU proof avoids spending proofs on code that cannot pass the Science standard.
- **Pause and holder.** There is no `PAUSED`. `origin/coord/coordinator` is `7e892b447`, RUNNING.
- **Reviewed tip.** `origin/compute-20261219-75-b4f-launch-binding` = `665487ba740b9b564d037ba18ef43ead9e15b451`, tree `01c7458ff6ab3ce193d5892368ed587b57e91b76`.
  - Its parent is `aa6efee1a` (add. 88 item 2), whose parent is `e4ee24e5f`, which I accepted in add. 30.
  - The Compute reports are `coord/compute` `afb342474` and `d55fa7b35`.
- **The standard applied.** `reports/20261219-sci-packets/B4F_CONTAINMENT_PROOF_STANDARD_SCIENCE_RULING.md`:
  - each path alone;
  - TERM-resistant descendants, re-sessioned orphans and survival of a workload failure;
  - the whole tree gone by F+5, the GPU drained by F+15 and the release confirmed by F+18;
  - durable settlement within R;
  - production refused before useful work unless both paths are armed.
- **Scope of the tests.**
  - Everything ran on local processes on the Mac (Darwin 27.2, arm64), using Compute's own short span (R = 27 s, T = 2 s).
  - The tests used the real `b4f_containment.py` and the real watchdog `tools/b4f_containment_watchdog.py`, started as Compute starts them (`start_external_watchdog`, `admit`, `InJobDeadman.arm`).
  - Nothing remote, no GPU, no study data, no branch or worktree.
- **Other SHAs.** `origin/main` `034b1556130db911437293a8224c0042faf62c81`; `origin/coord/local` base `6539c5fe2c8796e93584b5c79daa2e256bfd728a`.

## Verdict

**NOT ACCEPT for the containment code as the Ada proof candidate.** There are nine findings, all reproduced. Three of them make a "path alone" proof that the Science ruling requires fail or pass falsely: F1, F2 and F3.

**N12 and N14 (add. 90) are closed.** `--rpc` and `--rpc=` are refused, and the Python service argv is exactly `-B`.

No regression in anything previously accepted.

| # | Finding | Path(s) | Science element hit | Test (all pass while the defect is present) |
|---|---|---|---|---|
| F1 | A whole-tree kill can leave survivors and still report `empty: true` | in-job: 8/8 trials; external: 2/7 trials | tree gone by F+5; TERM-resistant descendants | `L5` |
| F2 | Path 1 is a Python thread: a GIL-holding workload stops it entirely | in-job | each path alone; workload failure | `L3` (+ contrast) |
| F3 | Path 1 alone misses a double-fork + `setsid` daemon | in-job | re-sessioned orphans, path alone | `L4` |
| F4 | Production settles `ok` though path 1 never armed | both | production refusal unless both armed | `L2` |
| F5 | A spawn failure kills the watchdog: no settlement, no release | external | workload failure; durable settlement | `L9` |
| F6 | A leader killed at F is recorded as `leader_rc 0` | external | settlement record / billing evidence | `L1` |
| F7 | A reused tracked pid makes an unrelated process's children members | both | (kill outside the job) | `L6` |
| F8 | Both paths armed: the release runs twice, or path 1 is killed before it settles | both | confirmed release | `L7` ×2 |
| F9 | `ok` ignores `within_R` and a missing drain; no phase timestamps | both | GPU drain by F+15, release by F+18, settlement within R | `L8` ×2 |

## Findings

### F1. A tree can survive an "empty" settlement

`terminate_tree` takes its last snapshot before SIGKILL. It then computes `left` from `alive()` over the already-seen pids, without a fresh snapshot.

- **The failure.** A child forked after that snapshot is never signalled and is not reported. If it is in its own process group, `killpg(sid)` misses it as well.
- **Test.** A TERM-ignoring parent forks a child every 20 ms. Each child calls `setpgid(0,0)` and ignores TERM.
- **Path 1 alone.** It failed in every trial, 8 of 8, while the settlement said `empty: true, ok: true`. The six counted trials left 2 to 4 survivors each.
  - Path 1 excludes its own process from every signal until after `settle()`. So the job's own main thread keeps running through termination, drain and release: it keeps forking (or spawning executors).
- **Path 2 alone.** It failed in 2 of 7 trials, with 1 survivor each, again under `empty: true`.
  - On Linux the survivor re-parents to the subreaper watchdog. But the watchdog settles and exits without looking again, so the survivor outlives it.
- **Required.**
  - Loop {fresh snapshot → SIGKILL every member} until a fresh snapshot is empty, within ESCALATION_S.
  - Compute `left` from a fresh snapshot.
  - In path 1, stop the hosting process's own work before the sweep (see F2).

### F2. GIL starvation disables path 1

`InJobDeadman` is a daemon thread in the job process.

- **Test.** The main thread runs a regex with catastrophic backtracking. The C `re` engine never releases the GIL.
- **Result.** Nothing happens at F:
  - no TERM, no release, no `settled.in_job.json` by F + TAIL_S + 3 s, which is past t0 + R;
  - the job keeps running.
- **Contrast.** Path 2 alone kills the same job on time: `ok`, `empty`, `within_R`.
- **Why it matters.** Any long C call that holds the GIL defeats path 1 alone, which is exactly the "workload failure without assistance from the disabled path" case in the Science standard.
- **Suggested.** Make path 1 a separate small process forked at `arm()`, inside the job's session.
  - At F it SIGKILLs the job leader first, then sweeps.
  - It does not depend on the workload's interpreter.
  - This also removes F1's self-exclusion.

### F3. Path 1 alone misses a re-sessioned daemon

Path 1 finds members through three routes: the ppid walk from pids it has seen, its session, and its process group.

- **Test.** A double fork: the middle process forks, the grandchild calls `setsid()`, and the middle exits at once. Neither process is ever seen.
- **Result.** At F path 1 settles `empty/ok` and the daemon lives on.
- **Why Compute's proofs do not show this.** Their hostile tree keeps the middle process alive, so the re-sessioned grandchild stays reachable by the ppid walk.
- **On Linux.** Path 1 does not set `PR_SET_CHILD_SUBREAPER`, so such a daemon re-parents to init, or to the external watchdog. The watchdog is disabled in a path-1-alone proof.
- **Required.** Path 1 needs its own catch-all, for example the path-1 process as child subreaper. Note that the Science ruling says a cgroup "cannot establish that another path passed independently".
- **Path 2 on Linux.** Not testable here; its subreaper is meant to cover this case, and this should be part of its Ada proof. On the Mac, path 2 has no subreaper and also misses this case. That does not matter for production.

### F4. Production settlement does not require path 1

`admit()`'s docstring says the external settlement "fails the run if it never did [arm]". The watchdog never reads `armed.in_job.json`.

- **Test.** A production plan (`disabled_path None`) was admitted with `production=True`, and the job never armed. The result was `settled.external.json` with `ok: true`, with no trace of path 1.
- **Required.** Add. 92 item 1 wires the arming. It must:
  - refuse useful work, failing the settlement, if `armed.in_job.json` for this digest is absent within a bound;
  - prove that refusal.

### F5. A workload spawn failure leaves no settlement and no release

- **Test.** `job_argv` pointing at a missing executable.
- **Result.** `Popen` raises `FileNotFoundError` in the watchdog, and the watchdog exits 1. There is no `settled.external.json`, and `release_argv` never runs.
- **Wider cause.** Any exception after `admitted.json` has the same effect: spawn, snapshot, `job.external.json`, or a full disk. The watchdog has no `try/finally`.
- **Required.** Wrap the spawn and the loop so that terminate → drain → release → settle always runs. Record the error in the settlement record.

### F6. `leader_rc` is wrong

`terminate_tree` calls `reap_children()`, which is `waitpid(-1)`, and this reaps the leader. `job.poll()` then gets ECHILD and CPython sets `returncode = 0`.

- **Result.** Every deadline settlement in my runs records `leader_rc: 0` for a leader killed by a signal.
- **Also.** The same race exists at leader exit: `poll()` → `reap_children()` between two polls.
- **Why it matters.** Any receipt or billing step that reads `leader_rc` sees a clean exit.
- **Required.** Take the leader's status from its own `waitpid(leader)`, or keep the status that `reap_children` collects for that pid.

### F7. Pid reuse adopts unrelated processes

`snapshot()` walks the children of every pid in `seen` without re-checking the pid's start identity.

- **Result.** When a tracked worker exits and its pid is reused by an unrelated process, the reused pid itself is protected by the identity check. Its children are not: they are recorded as members and killed at F. Shown with a deterministic table.
- **Exposure.** This is rare. The exposure grows with process churn over a 30,579 s span and with a small `pid_max` on Ada (not checked).
- **Required.** Descend only from pids whose current start identity equals the recorded one.

### F8. Both paths armed (the production shape)

The external watchdog and path 1 share the same F.

- **TERM-ignoring tree** (the shape of Compute's hostile proofs): both paths settle about 0.06 s apart, and `release_argv` runs twice, concurrently.
- **Ordinary tree:** the external SIGTERM kills the process that hosts path 1, so path 1 never writes its settlement. Which path settles is a race.
- **Required.** One of the following:
  - `release_argv` is idempotent and bound to this run's lease token, so a second release cannot touch a lease that someone else has acquired since;
  - the paths claim the release (for example `O_EXCL release.claim`).

  Also: production evidence must not expect `settled.in_job.json` when both paths are armed.

### F9. The settlement does not carry what the standard asks for

- **`ok` ignores `within_R`.** A settlement at `hard_end + 60` is `ok: true`.
- **An empty drain is accepted.** A production plan with an empty `drain_argv` is admitted, and its drain is `skipped`, which is counted as `ok`.
- **No phase timestamps.** The record has only `terminate_s` and `settled_at`. The ruling asks for timestamped TERM at F, the tree gone by F+5, the drain by F+15 and the release by F+18.
- **Required.**
  - Production refuses an empty `drain_argv`.
  - `ok` requires `within_R`.
  - The record carries absolute times for TERM sent, tree confirmed empty, drain done and release done.

## Notes (no change required by me)

- **N15.** The watchdog spawns the job with the whole `os.environ`. S2c guards the services, not the job. C12 (no `LD_*` on Ada) covers this only if the starter environment is clean.
- **N16.** F and every comparison use `time.time()`, the wall clock. An NTP step moves the deadline for both paths alike. `CLOCK_MONOTONIC` is host-wide on Linux and could be sealed alongside.
- **N17.** The watchdog's pid is in `armed.external.json` inside the run directory, so a same-uid job can kill it. This relies on the executor sandbox.

## Regression at `665487ba7` (unchanged test files)

- **Compute `r1/tests/test_b4f*.py`: 450 pass, 63 fail, 6 errors.** All 69 non-passes are `PermissionError` on a loopback bind (this sandbox).
  - At `e4ee24e5f` the count was 62. The 7 new ones are the add. 90 parametrized cases, which fail at `_free_port()` before the code under test runs.
  - The 10 tests in `test_b4f_containment.py` pass.
- **My earlier files have the same per-test outcomes as at `e4ee24e5f`.**
  - Adds 6–24: 166 rows identical.
  - add. 26: 37; add. 27: 32; add. 28: 19.
- **add. 30: 37 of 38.** The one flip is my `test_note_s3a_rpc_backend_flag_is_not_a_model_flag_and_passes`. `--rpc` is now refused, so N12 is closed.
- **add30_port28: 13 pass, plus 2 intended R11 FINDING flips**, the same as at `e4ee24e5f`.
- **New file `test_local_80_add31_containment.py`: 18 pass.**
  - 12 FINDING/CONTRAST tests.
  - 6 PROBE trials, whose printed counts are in the log.

## Digests at `665487ba7` (sha256)

- `r1/c3/b4f_containment.py` `5167f9183373a693f8d3b9ec20167e590ca8cd41de5d26ba0541d048c3aa74aa`
- `tools/b4f_containment_watchdog.py` `868a754e8c6444435e8db2a825e0823ae0f3a9997fd4f8fe9eb80f315a75a449`
- `tools/b4f_job_wrapper.py` `3c4b9e5eb3734bc4e551752ed68ce0549b5817637ed3245c0c830ecc8ce9dd97`
- `r1/c3/b4f_lane_services.py` `9ae7b66dba4418d6875c57889b77737bd8760329e7234f8dcf6d46e0c7dc80fd`
- `r1/tests/test_b4f_containment.py` `2cf72ce9eaea99ff75f1f865a66efacf7421950194c4bfd67c202a50861707d0`
- my test file `656cb64ad36eff94fa03614922a2fdfd787e43d2b52d10d9f59d12524f3c7b7d`

## Next

- I re-run `test_local_80_add31_containment.py` once on Compute's fixed containment tip. When a defect is fixed, the corresponding FINDING test is expected to flip to failing.
- The final-candidate spot-check of add. 28–30 stays pending until the consolidation is delivered.
- No job IDs: nothing was submitted. Blocker change: the containment code is not ready for the Ada proofs until F1–F5 and F9 are fixed. F6–F8 can be fixed alongside.
