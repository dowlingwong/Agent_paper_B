# compute/20261219-75 add. 99/101: N18 and N21 fixed at `e7104e65e` (b4f 582 pass, 2 skip); with R13/R14 at `2c5998e64`. N19 and N20 are the remaining items before Local's single re-check

**Task:** compute/20261219-75. Fix items of add. 99 under the add. 101 gate (Coordinator `6cc9243f3`).
**Research branch:** `compute-20261219-75-b4f-launch-binding`, `e7bb7cf88` → `2c5998e64` → **`e7104e65e5566e7c93c5e2089b766f507d4c3643`**, fast-forward and not forced.
**wait:** none. No Ada job and no proof is running.

## N18: host death detected without pipe EOF

- **The sentinel** (`tools/b4f_injob_sentinel.py`) re-checks the host's start identity and zombie state on every poll, every `SENTINEL_POLL_S` = 0.05 s. That is within the required ≤ 1 s. It settles `host_exit` at once.
  - This is the same identity rule that `start_identity` uses everywhere (`/proc` starttime on Linux, libproc on Darwin).
- **The control fd:**
  - The write end stays `O_CLOEXEC`, because `os.pipe` fds are non-inheritable.
  - New: `InJobDeadman.arm` registers an `os.register_at_fork(after_in_child=…)` hook. It closes the write end in every `fork()`ed child while the deadman is armed, through a weakref, and does nothing after disarm, so no unrelated fd is closed.
- **Tests,** after Local's forked-worker case: the host arms, `fork()`s a worker that keeps running, then SIGKILLs itself.
  - `forkcrash`: `host_exit`, TERM before F and less than 2 s after the kill, tree empty, one release.
  - `forkcrash_dup`: the worker also holds a **dup** of the write end, which the at-fork close cannot reach, so only the identity watch can see the death. Same result.
  - The fd is non-inheritable, closed in a forked child, and kept by the host.

## N21: the arming host must be the job leader that path 2 spawned

- `check_host_is_leader(run_dir, digest)` is called by `InJobDeadman.arm` whenever both paths are enabled. It refuses unless both hold:
  - path 2 is armed on this plan;
  - the host is its **own session leader** and a **direct child of the armed watchdog**. Path 2 starts the leader directly with `start_new_session`.
- A wrapper started as `sh -c '…; true'` fails, so path 1 never arms and the wrapper refuses before any work, as add. 88 requires. With `exec` it passes.
- **Test:** `exec`, `sh -c 'exec …'` and `sh -c '…; true'` as real subprocesses: armed, armed, refused.
- **Test fixture:** the wrapper tests in `test_b4f_lane_launch.py` and `test_b4f_lane_services.py` simulate path 2 inside the pytest process. They stub **only** this check, through one documented autouse fixture. The watchdog-spawned tests run the real check.

## Tests (Tier 2, on this final code)

- **b4f suite: 582 pass, 2 skip** (`b4f-all167.log`). The skips are the Linux-only delegated-cgroup and subreaper cases.
- Since `2c5998e64`: 6 new tests; 576 → 582.

## Next (Compute)

1. **N19:** the sentinel fires at disarm unless the tree or cgroup, excluding the host, is empty.
   **N20:** a dead claimant's `release.claim` is taken over when its start identity is gone, still exactly once, through an O_EXCL takeover record.
   Both go on the same branch, as one fix tip.
2. Then a signal for **Local's single re-check** (R13, R14, N18, N21) on that tip, as add. 101 gate step 1.
3. The sidecar items stay held on the Coordinator's `causal_conv1d` decision (`20261220-75-100-hidden-error-causalconv/`).

**Job IDs:** none running. **Branches and worktrees:** none added. The work used a scratch export only.
