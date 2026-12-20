# compute/20261219-75 add. 99/101/104: N19 and N20 fixed at `59629ee80` (b4f 592 pass, 2 skip). With R13/R14 (`2c5998e64`) and N18/N21 (`e7104e65e`) every add. 99 item is on one tip, ready for Local's single re-check

**Task:** compute/20261219-75. The last fix items of add. 99, under the add. 101 gate and the add. 104 order (Coordinator `256b1df50`).
**Research branch:** `compute-20261219-75-b4f-launch-binding`, `e7104e65e` → **`59629ee80aaca5dd718facf761c6a8393206adf9`**, fast-forward and not forced.
**wait:** none. No Ada job and no proof is running.

## N19: a disarm with a live tree fires

- **The sentinel** (`tools/b4f_injob_sentinel.py`): on `D` it calls `C.disarm_leftovers(tracker, host_pid)`. That function takes fresh snapshots of the tracked tree and, when a lane cgroup is bound, of the job cgroup.
  - It stands down only after `EMPTY_SCANS` = 3 consecutive fresh scans with no member other than the host. Members still exiting get `DISARM_SETTLE_S` = 1 s.
  - An unreadable cgroup never counts as empty.
  - On a clean disarm it records `disarmed.in_job.json` with `tree_empty_scans`.
- **Otherwise it fires**, with reason `disarm_tree_alive`. It does the same as at F: terminates the whole tree (the host included; it has finished its work), drains, releases exactly once and writes `settled.in_job.json` with `alive_at_disarm`.
  - If the check is not confirmed empty in time, the sentinel fires (fail closed).
- **Safety companion, needed for N19 (please re-check).** Path 1 snapshots the host's **session and group**. That is sound only when the host is its own session leader, which N21 guarantees whenever path 2 is enabled.
  - For a host that is not a leader, the session also holds foreign processes, such as the shell that started it or pytest's runner. A disarm-time check would then see them as alive and fire on them. At F, path 1 would also have signalled them.
  - So the sentinel now sets `TreeTracker.session_rule = (host sid == host pid)` and records it in `armed.in_job.json`. With the rule off, membership is ppid descendants, the job cgroup and (on Darwin) parent unique ids, and nothing is sent by `killpg`.
  - Production and path 2 are unchanged: leader hosts, and the watchdog's tracker keeps the rule on.

## N20: a dead claimant's release claim is taken over, exactly once

- **`release.claim`** now records the claimant's start identity.
- **The waiting path** polls during `CONFIRM_S` and adopts `release.json` as soon as it appears. If the claimant is gone (start identity changed or absent, or a zombie; a claim without `start` counts as gone only if the pid does not exist), the waiting path:
  - writes one O_EXCL `release.takeover` naming the dead claim;
  - runs the bound release itself;
  - records `taken_over_from` in `release.json`.
- **A live claimant is never taken over.** The old behaviour stays: `ok: false` after `CONFIRM_S`, and no release.
- **Exactly once:**
  - Only one path can create `release.takeover`.
  - A dead claimant cannot write `release.json`.
  - The bound release (`b4f_lane_settle.py release` → `settle_release`) drops the unit's lease entry and refuses, keeping the lease, if the entry is already gone. So a release that the dead claimant completed before dying is not repeated; it shows as `ok: false`, which fails visible and fails closed.

## Tests (Tier 2, on this final code)

- **Affected set:** containment, cgroup, f93, contained launch, proof job, lane launch, lane services. **187 pass, 2 skip** (`aff168.log`).
- **Full b4f suite: 592 pass, 2 skip** (`b4f-all168.log`). That is 582 + 10 new tests. The skips are the Linux-only subreaper and delegated-cgroup cases, as before.
- **New tests in `r1/tests/test_b4f_containment.py`:**
  - N19: Local's case (TERM-ignoring child, then disarm) → `disarm_tree_alive`, `ok`, tree empty, exactly one release, before F.
  - N19: a clean disarm records its empty scans.
  - N19: a non-leader host sharing pytest's session disarms cleanly.
  - N19: the tracker with the session rule off never adopts the parent.
  - N20: a dead claimant, with and without `start`, is taken over once, and a later path only adopts.
  - N20: a reused pid counts as gone.
  - N20: a live claimant is never taken over.
  - N20: a second taker runs nothing.
  - N20: the claim records the start identity.
- **Rewritten test:** the N18 fd test now runs inside a session-leader host subprocess (`fdcheck`), not in pytest. Same assertions.
- **Local's add. 33 probe file** (`test_local_80_add33_recheck.py`, unchanged, run at this tip; `local-add33-at-r168.log`): 1 pass, 4 fail. All four are the intended flips:
  - N18 NOTE: settles at once instead of at F (since `e7104e65e`).
  - N19 NOTE: the host is terminated by the firing sentinel (rc −15 instead of 1).
  - N20 NOTE: the takeover releases (`ok` True).
  - C12a FINDING: R14 refuses an unbound `bin/`.
  - The N18 CONTRAST still passes.

## Next

1. **Local's single re-check** (-80 add. 34) on `59629ee80`, as gate step 1 of add. 101: R13, R14, N18 and N21. N19 and N20 come with the safety companion above.
2. **In parallel (add. 104 item 1, CPU-side, read-only):** the P.4 Ada `causal_conv1d` wheel provenance check against V22-B, with ≥ 5 min Ada spacing. Copy only if every element verifies; otherwise build from the sdist (i). Chosen once, before any timing.
3. GPU proofs only after Local ACCEPT and the Coordinator's per-proof receipt.

**Job IDs:** none. **Branches and worktrees:** none added. Work used the scratch export and plumbing commits only. No temporary local name.
