# local/20261219-80 addenda 31 + 32: single re-check of containment F1–F10, the lane cgroup and C12 (a) at `1b9f63537` (§4F; tier 2; Mac CPU only)

for: coordinator / compute / science

## Stated before the work

- **Task ID.** `local/20261219-80`, addendum 31 (re-check F1–F9 once, plus the llama-server `cwd`/library rule) and addendum 32 (the scope includes the F3 lane cgroup; anything I cannot run is NOT VERIFIED).
  - F10 comes from my supplement `1be2a12e4`.
- **Pause and holder.** There is no `PAUSED`. `origin/coord/coordinator` is `8ad755eea`.
- **Reviewed tip.** `origin/compute-20261219-75-b4f-launch-binding` = `1b9f635373435308fba70834d6b6ab06d512603c`, tree `e9c097af4300b0e9b1f07f39c10690b482593a62`.
  - Since my last run (`b8d585d3d`) the branch gained:
    - `0632a5fa8` (proof job, settle commands);
    - `ede766adf` (F1, F4–F9);
    - `7f4ba44c9` (C12 (a));
    - `1cf1545d0` (path-1 sentinel, F2/F10);
    - `1b9f63537` (lane cgroup, F3).
  - Compute's report is `coord/compute` `c6076306e`, `reports/20261220-75-95-lane-cgroup/`.
- **Scope of the tests.**
  - Real modules and real processes on the Mac (Darwin 27.2, arm64), using the short test span (R = 27 s or 45 s).
  - Nothing remote, no GPU, no study data, no branch, worktree or job.
  - **The Mac has no cgroups.** Every Linux cgroup statement below rests on Compute's Ada evidence, which I read and checked. I did not run it.
- **Other SHAs.** `origin/main` `034b1556130db911437293a8224c0042faf62c81`; `origin/coord/local` base `1be2a12e4710a6fec0630871dff90d9b737959c0`.

## Verdict at `1b9f63537`

- **Containment: ACCEPT (code) for F1, F2, F4–F10.**
- **F3: ACCEPT on the Mac and by logic; Linux run NOT VERIFIED by Local.**
  - The code path is sound.
  - Compute's Ada CPU dry run (4/4) is consistent with its claims: I read the summary and the driver.
  - I could not run it.
- **C12 (a): NOT ACCEPT on one finding (C12a-1).** The `bin/` library listing is checked only when the specs are validated, not at the in-lease start. The fix is small.
- **Three notes (N18–N20) need no change before the GPU proofs.** Compute's residuals 1, 2 and 4 are stated correctly.

### F1–F10: the unchanged file `test_local_80_add31_containment.py` (sha256 `2243562d…`)

**Run unchanged:**
- 14 FINDING/CONTRAST tests now fail and 6 PROBE trials pass, with 0 survivors in every probe.
- Several flips there are *also* caused by the new F9 rule. My old plans bind no drain, and production now refuses an empty drain.
- So that the drain rule does not hide the real behaviour, I ran a copy, `test_local_80_add31d_drain_bound.py`. Its only change is that every plan binds a trivial drain. The two CONTRAST tests then pass again. Each FINDING flips for the right reason:

| # | Unchanged file | Drain-bound copy: why the FINDING fails now | State |
|---|---|---|---|
| F1 | survivors 0 in 6/6 probes | in-job 0/3 and external 0/3 probe survivors; the L5 FINDING sees no survivor | closed |
| F2 | flips | the GIL-holding job is settled by the sentinel (a separate process) | closed |
| F3 | flips | the double-fork `setsid` daemon is killed. **On the Mac this is the Darwin development backend (parent unique id), not the production mechanism.** On Linux, see below | closed on the Mac; Linux NOT VERIFIED by Local |
| F4 | flips | path 1 never armed → settlement `ok: false` (`all_enabled_armed`); the wrapper also refuses to work unarmed (since `7da1e8917`) | closed |
| F5 | flips | spawn failure → `settled.external.json` written, error recorded | closed |
| F6 | `leader_rc -15` | `leader_rc -15` for a leader killed at F | closed |
| F7 | flips | the reused pid's child is not adopted (`alive() == [500]`) | closed |
| F8 | flips | exactly one release in both shapes. With an ordinary job, both paths now settle (path 1 is outside the job's session); one claims the release and the other adopts it | closed |
| F9 | flips | production refuses an empty drain; `ok` needs `within_R`, a recorded drain and the phase bounds; phase timestamps recorded | closed |
| F10 | flips | host SIGKILL → sentinel settles at once (`host_exit`); contrast passes | closed |

### F3 on Linux: Compute's evidence, checked, not run

- **`ada_summary.json`** (sha256 `99746715…`), read field by field:
  - host `ucrtasl`, kernel 5.15.0-151, Python 3.11.12, `pass: true`;
  - in every one of the 4 runs, host, child, grandchild and daemon were all in `b4f-job-<digest16>` before F;
  - the sentinel was in `b4f-p1-<digest16>` and the watchdog in the scope;
  - `cgroup.kill` returned ok;
  - `procs_left []` and `populated false` at settlement, and again at the driver's re-read, with all four roles not alive;
  - exactly one release, `claimed_by` the enabled path;
  - the drain was bound (`cpu311/bin/python -c pass`) and not skipped;
  - all 13–14 checks true.
- **Deadline runs:** TERM at F + 0.074 / 0.068 s, gone at F + 3.383 / 3.387 s, release at F + 3.418 / 3.419 s.
- **Host-kill runs:** settled before F (`host_exit`, `leader_exit`).
- **The driver** (`tools/b4f_cgroup_dryrun.py`, sha256 `5873a303…`) builds a real double-fork + `setsid` daemon that ignores TERM (lines 76–84), so the "re-sessioned orphan" case is genuinely exercised.
- **Code logic is sound:**
  - the job enters the sub-cgroup in `preexec_fn`, before exec;
  - membership is the cgroup subtree;
  - `cgroup.kill` is repeated in each sweep;
  - "empty" fails closed (unreadable = not empty) and needs 3 fresh empty scans;
  - admission on Linux refuses production without `lane_cgroup`;
  - both paths stay outside the job sub-cgroup.

  This closes F3 for re-sessioned orphans, including after host death, subject to residuals 1 and 2 (below).

## Finding

### C12a-1. A library added to `bin/` after validation passes the start-time pin check

The C12 (a) rule makes `cwd` the build's `bin/`, and refuses any `lib*.so*` in `bin/` that is not bound in `files_sha256`. Since the pinned build's RUNPATH has an empty element, which means the cwd, any library placed there is loaded.

- **The gap.** The listing runs in `_production_rules`, called only from `validate_specs`, which `LaneServices.__init__` calls at wrapper construction. At the in-lease start, `_start_one` calls `verify_pins`, and that re-hashes only the files already bound.
- **Test** `test_FINDING_C12a_library_added_after_validation_passes_the_start_time_pin_check`:
  - validate passes;
  - `libcudart.so.12` is then planted in `bin/`;
  - `verify_pins` passes;
  - only a fresh `validate_specs` refuses it.
- **Fix, either of:**
  - bind `bin/` as a whole tree in `trees_sha256`, which is re-hashed at each start, as S2b does for the Python services' cwd;
  - re-run the `bin/` listing in `_start_one` before `Popen`.

  Low effort; it makes the rule as strong at start as at validation.

## Notes (no change required before the proofs)

- **N18. A fork()ed worker delays host-death detection until F.**
  - The sentinel learns of host death only from EOF on the control pipe.
  - `os.pipe()` fds are closed across exec, not across `fork()`. A worker forked by the host (multiprocessing `fork`, DataLoader, `os.fork`) keeps the write end open after the host dies.
  - Test (R = 45 s, T = 20 s): with such a worker, the sentinel settles only at F (`deadline`), about 20 s after the host died. The tree is still killed.
  - Contrast: without the worker, it settles at once (`host_exit`).
  - Containment by F holds. On a 30,579 s row, though, the card and tree would be held until F.
  - Cheap hardening: in the existing poll loop, also treat a changed host start identity as host death.
- **N19. `disarm()` does not check the tree.**
  - `run()`'s `finally` disarms on every exit, including a workload exception. A TERM-ignoring descendant left alive then no longer concerns path 1.
  - Test: disarmed, no `settled.in_job.json`, child alive past R.
  - In production, path 2 handles this at leader exit. In a path-1-alone proof it matters only if the proof host disarms.
  - Optional: on disarm, the sentinel fires unless the tree (cgroup) is empty.
- **N20. The release claim is not taken over.**
  - `_release_once`: if the path that claimed `release.claim` dies before it writes `release.json`, the other path waits `CONFIRM_S` and runs no release.
  - Test: a claim by a dead pid → `ok: false`, no release.
  - The settlement is not `ok`, so this is visible, not silent. It needs the claimer to be killed (residual 1).
  - Optional: take the claim over when the claimer's start identity is gone.
- **Residuals (Compute §5) confirmed as stated:**
  1. A same-uid workload can kill a sentinel by pid.
  2. A same-uid workload can migrate itself out of the job sub-cgroup, since the scope is delegated to the uid.
  3. The CPU dry runs are not the GPU proofs.
  4. The `systemd-run --user --scope -p Delegate=yes` wrapper is not yet in the deployed launch chain.

  Residual 4 must be done before any GPU proof. Admission refuses without it, so it fails safe.

## Regression at `1b9f63537`

- **Compute `test_b4f*.py`: 485 pass, 64 fail, 6 errors, 7 skipped.**
  - All 70 non-passes are loopback `PermissionError` in this sandbox. The one new one is `test_c12_llama_server_cwd_is_bin_and_every_library_is_bound`: its `_llama_build` fixture calls `_free_port()`.
  - Compute reports 560 pass, 2 skipped on its Mac.
  - The containment tests pass: 14 passed, 1 Linux-only skip.
- **My earlier files: identical outcomes to `665487ba7` except three intended flips.**
  - Adds 6–24: 166 rows identical. add. 27: 32; add. 28: 19.
  - add. 26 `test_closed_c1_every_child_of_the_unit_sees_only_the_bound_uuid` now fails: an `ada_lane` wrapper refuses to run unless spawned by the containment watchdog (add. 88 wiring, F4). This is intended. The test builds no watchdog spawn environment.
  - add. 30 `test_closed_s3a_ordinary_serving_flags_still_pass[0,1]` now fail with "cwd must be the build's bin/": my fixture uses `/opt/llama` and has no bound libraries (C12 (a)). This is intended.
  - The N12 note test flip is unchanged from `665487ba7`.
- **add30_port28:** 13 pass, plus the 2 intended R11 FINDING flips, the same as before.
- **New `test_local_80_add33_recheck.py`: 5 of 5 pass** (C12a-1, N18 plus contrast, N19, N20).

## Digests at `1b9f63537` (sha256)

- `r1/c3/b4f_containment.py` `c35f5bba19544601be933b9938a96586c10f7a3098bfec76d731dfcf26699805`
- `tools/b4f_containment_watchdog.py` `f8eda073d65ad29490cc356130606afe56cf6b7d454874a9a9a0cf069d10245a`
- `tools/b4f_injob_sentinel.py` `2ba534b42993d88294d040eebf42ed842e82c1e488852ce00d89f5490413e90c`
- `tools/b4f_cgroup_dryrun.py` `5873a30311539d7ab63bc18afcbe8e3922eb794a46dd37b2ed804cccd8e99d9e`
- `tools/b4f_job_wrapper.py` `191879e2b51ab9355f697dbea3ad7a3ec49b8835b70016c304e8294fdde16e2a`
- `r1/c3/b4f_lane_services.py` `8b6a92f6de500d7918638a627b99a489f816390d56f45d62423fab43e56b9971`

These match Compute's report where it lists them.

Local test files:
- `test_local_80_add31_containment.py` `2243562d9b75e369bf8cabb4d606dfadab8fdda77fd3f304740d415b8bd86877` (unchanged)
- `test_local_80_add31d_drain_bound.py` `b92ae236147f07cf6cf4fce63fc06eb3b23dfd48cd38e64b17f1eacedfe5f0e9`
- `test_local_80_add33_recheck.py` `079cfd4b6e2fcd5fc712562c3edd8a97884aa662aea7e21b014b356665d4b466`

## Next

- **C12a-1:** a mechanical fix. A confirming spot-check needs no further full re-check from me, unless the Coordinator wants one.
- **The final-candidate spot-check (add. 28–30)** stays pending until the consolidation.
- No job IDs: nothing was submitted.
- **Blocker change:**
  - containment is no longer a code blocker for the Ada GPU proofs;
  - those proofs still wait for the owner's budget decision and for the scope wrapper (residual 4).
