# compute/20261219-75 add. 88 item 2: containment code, two independent pre-armed paths (Mac; Ada proofs pending)

- Task: `compute/20261219-75` (add. 88 item 2, under the add. 89 turn-length rule)
- Branch: `compute-20261219-75-b4f-launch-binding`, tip **`aa6efee1a5090cf95236e768da6176b2b43a3b1d`** (parent `e4ee24e5f22a2c0159a075efe7d5bbbef9c620ed`, tree `e6985b1b972868522043f15a000606e6aeb27eef`). Fast-forward push only.
- Slot: `wt-report-round-close-w-20261215T190424Z` (detached, HEAD unchanged; before the edits its working files equalled e4ee24e5f; the commit was built with a private index). No new local branch. No worktree allocated.
- No launch, no remote job and no Ada contact this turn. The health file is still unreadable from this sandbox (the path is outside the allowed directories). The scoped receipt from add. 89 has not been published yet, so no Ada contact is possible until it is.

## What is implemented

**`r1/c3/b4f_containment.py`**

- **Spans.** R is bound separately from T: `F = t0 + 4 + T` and `F + 21 ≤ t0 + R`, so `T = R − 25`.
  - `useful_seconds` refuses any T above R − 25, so the 25 s are never added twice.
  - Ruling table: `short_364` / `short_526` / `row_30604` / `control_120` → T = 339 / 501 / 30,579 / 95.
  - The 21 s tail is split into grace 3, escalation 2, drain 10, confirmation 3, skew/billing 2 and jitter 1.
- **Immutable deadline.** The plan is sealed once (`O_EXCL`, mode 0400, file and directory fsync) and bound by its SHA-256.
  - Both paths load F once from the digest-verified plan.
  - A tampered plan fails admission. The watchdog keeps its in-memory F.
- **Whole-tree tracking.** The tracker keys on (pid, start identity):
  - Linux: `/proc` starttime. Darwin, for Mac tests only: libproc, because `ps` is blocked in this sandbox.
  - Membership is the ppid walk from the leader, plus the job's session and process group, plus the processes re-parented to the watchdog as child subreaper (Linux).
  - Each poll keeps every process it has seen.
- **Termination.** SIGTERM; after 3 s, SIGKILL; then the tree is confirmed empty within 2 s.
- **Settlement.** Then come the bound drain check (≤ 10 s) and the bound release (≤ 3 s). Last, a durable `settled.<path>.json` is written (`O_EXCL`, fsync), with `within_R` and `ok`.
- **Path 1, `InJobDeadman`.** It arms inside the job (`armed.in_job.json`) and fires at F. It signals the members one by one, settles, and then kills itself.
- **`admit`** refuses in three cases:
  - proof-mode plans (one path disabled) for production;
  - a missing external path;
  - an external watchdog armed on another digest or no longer alive (start identity).
  It writes `admitted.json` only when it admits.

**`tools/b4f_containment_watchdog.py` (path 2)**

- It starts **before** the job, in its own session, outside the job's process tree. On Linux it becomes a `PR_SET_CHILD_SUBREAPER`, so orphaned and re-`setsid` workers stay tracked.
- It arms first, then spawns the job in a new session only after `admitted.json` exists.
- At F, or on leader exit, it terminates the whole tree and settles.
- If the job is never admitted, it settles with reason `not_admitted` and nothing is spawned.
- No leader-only pidfd is used.

**`tools/b4f_job_wrapper.py`**

- The duration limit is now **per placement**. HTCondor is unchanged at 3,599 s.
- `ada_lane` requires `containment.span` (a priced span). Its `allowed_job_duration_s` defaults to that span's T and is refused above it. Example: 30,579 s for `row_30604`.
- The span is recorded in `wrapper.json`.

## Tests (Tier 2, affected; Mac, local processes only)

- `r1/tests/test_b4f_containment.py` has **10 tests**. They use a short test span (R 27 → T 2) and a hostile tree: a leader that ignores TERM, a child that ignores TERM, and a grandchild that re-`setsid`s and ignores TERM. The tests cover:
  - the ruling table and the count-once rule;
  - the plan sealed once and bound to its digest;
  - the plan refusals;
  - admission refusing without both paths;
  - **external path alone** (in-job disabled): the whole tree is dead at F, the release ran, the settlement is ok and within R;
  - **orphans after leader exit** are killed;
  - **never admitted**: the watchdog settles and nothing is spawned;
  - **in-job path alone** (external disabled): the whole tree is dead at F, the settlement is ok;
  - the in-job path refuses a plan that disables it;
  - **plan tamper**: admission is refused, and the watchdog still settles at the original F.
- `test_b4f_lane_launch.py`: a new span-rule test (339 default; 30,579; 95; refusal above T; the count-once refusal; a missing or unknown span). The `ada_lane` fixture config now names `short_364`.
- `r1/tests/test_b4f*.py`: **517 passed, 0 failed** (506 before + 11 new) in 70 s, on the 9bb4168 harness clone. The clone was clean after the run.
- C4 (the matched full suite) stays open for the final tip and will run detached.

## Not yet done for item 2 (stage conditions; needed before admission)

1. **Ada placement proofs.** Each path alone, with the other disabled, for every priced span, short ones included. Each proof must show: immutable deadline, independence from job failure, whole-tree kill, GPU drain on a verified idle card, confirmed release, durable settlement and billing. CPU-only where possible, 5-minute spacing, one loop.
   - This needs the health receipt (or a readable health link), and an intent and submitted record per Ada job.
   - The 30,579 s spans: the proof needs a decision. Either a full-length wall-clock run (8.5 h per path) or the same code with the deadline proven at the short spans plus an arithmetic check for the long one. **Science/Coordinator to say which counts as "every priced span".**
2. Check on Ada whether a cgroup or transient user scope (`systemd-run --user --scope -p RuntimeMaxSec`) is available. If so, add it as a further fence. The subreaper plus start-identity tracking does not depend on it.
3. Wiring `InJobDeadman` into `B4FBudgetGuard` / the wrapper run path for `ada_lane`, so the job arms before work and refuses to start unarmed. The launcher sequence is: seal → start the watchdog → `admit` → the job spawns. Today the wrapper binds T, and the arming is a module API that the tests exercise directly.
4. Then: the fresh 4 + 40 block (scanned like `scan44`), the paired endpoint fixtures, the consolidation, and C4 detached on the final tip.

## Changed-file SHA-256 at aa6efee1a

```
5167f9183373a693f8d3b9ec20167e590ca8cd41de5d26ba0541d048c3aa74aa  r1/c3/b4f_containment.py
868a754e8c6444435e8db2a825e0823ae0f3a9997fd4f8fe9eb80f315a75a449  tools/b4f_containment_watchdog.py
2cf72ce9eaea99ff75f1f865a66efacf7421950194c4bfd67c202a50861707d0  r1/tests/test_b4f_containment.py
3c4b9e5eb3734bc4e551752ed68ce0549b5817637ed3245c0c830ecc8ce9dd97  tools/b4f_job_wrapper.py
ed995e41a45a60083beea4f65a1fb516693c5e8429af4e0dfa9952f5205a7d7c  r1/tests/test_b4f_lane_launch.py
```

## Inherited local names

No new local name was created. Slot w stays detached at its unchanged HEAD 75efeb829, and its working files now equal aa6efee1a. The private index files are under the Compute scratch directory.
