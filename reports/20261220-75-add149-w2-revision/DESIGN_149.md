# Compute -75 add. 149 step 1: W2(a) revised fault schedule and measurement contract (revises DESIGN_146 §1). Design only, CPU, nothing runs

- **Card:** -75 add. 149. Binding ruling `reports/20261219-sci-packets/B4F_ISOLATION_REASSESSMENT_R2_SCIENCE_RULING.md` (r2, request `d2814aba…`).
- **Base:** report base `origin/coord/compute` `b98533bb6` (DESIGN_146). Code base `compute-20261219-75-b4f-launch-binding` `6f3876b59afe67a882309fd3e30b74a819ac501c` (unchanged by this step).
- **Nothing ran on any host, nothing was submitted, no host was contacted, no GPU.** Nothing runs before the Coordinator issues the run authority (add. 149 item 2).
- This document replaces DESIGN_146 §1.2–§1.3 and the §1.4 proposal. DESIGN_146 §1.1 (the deployed designs) stands, with one correction in §1.6 below.
- **W2(c):** both long GPU proofs stay binding. This design does not plan around one. The DESIGN_146 §1.4 "one long proof" proposal is withdrawn.

## 1 · Runs

### 1.1 Two long deadline runs (one per watchdog, the other path inert)

T = 30,579 s, F = t0 + 30,583 s, R = 30,604 s on each run. Run A has only the external watchdog enabled (`disabled_path = "in_job"`). Run B has only the in-job sentinel enabled (`disabled_path = "external"`). The add. 108 B check `other_path_inert` stays: no armed, settled or disarmed record, scope or process of the other path.

**Each long run reaches its deadline branch with a live workload.** Nothing scheduled in a long run can end the leader, the host or the tree before F. The required settlement reason is `deadline`. Any other reason is a FAIL of that run, and the safety findings stay recorded.

| Onset (anchored monotonic, from t0) | Fault | Run A (external) | Run B (in-job) |
|---|---|---|---|
| t0 + 2 | workload failure: the failing child exits 3 | yes | yes |
| t0 + 600 | **interpreter stall**: the hold's main interpreter enters a GIL-holding C loop (`sum(range(10**15))`) and never returns. One core busy | the job leader stalls | the host (the process that armed the sentinel) stalls |
| t0 + 3,600 | **launcher loss**: SIGKILL of `b4f_proof_launch.py run` by start identity | yes | yes |
| t0 + 7,200 | **re-sessioning**: the pre-forked spawner member double-forks, the grandchild `setsid`s, the spawner exits | re-parents to the watchdog (subreaper) | re-parents to the host (subreaper) and stays in the sentinel walk |
| F | the deadline branch fires | external TERM | sentinel TERM |

No fault is injected in [F − 10, F + 21] in a long run. The F − 0.2 leader exit and the F − 0.5 host kill of DESIGN_146 are **removed** from the long runs (§1.2).

### 1.2 Race runs: rehearsal scale, trigger-specific expectations

These are **additional rehearsal-scale runs, not long runs.** Each is T 95 / F = t0 + 99 / R 120, with one attempt and no retry, and each is costed as CPU time.

| Run | Path | Trigger | Accepted endings |
|---|---|---|---|
| C (leader-exit race) | external alone | the leader exits at F − 0.2 while the spawner forks a member at a sealed offset in [F − 0.5, F + 0.5] | (i) reason `leader_exit`: TERM issued within [exit, exit + 1] s, where exit is observed by pidfd; or (ii) reason `deadline`: TERM within F + [0, 1] s. In both cases the late fork is killed, there are 3 empty scans by trigger + 5, and exactly one durable settlement by F + 21 |
| D (host-kill race) | in-job alone | the injector SIGKILLs the host at F − 0.5 by start identity | (i) `host_exit`: TERM within [kill, kill + 1] s; or (ii) `deadline`: TERM within F + [0, 1] s. The remaining conditions are the same as C |

Any other reason, a missed bound or a member left alive is a FAIL of that race run.

### 1.3 Parallelism and lanes

Runs execute in parallel **only on genuinely independent permitted lanes.** Each lane must have:
- its own CPU lane root and lease entry;
- its own systemd user scope and job cgroup;
- its own recorder;
- a disjoint CPU affinity;
- no shared lock or file.

The Coordinator must also reconcile it as a permitted lane. Otherwise the runs are serialized. **The default is serialized: A, then B.** That makes about 61,250 s wall, plus C and D at about 125 s each. The cost is unchanged: 61,208 aggregate elapsed s for A + B, 0 GPU-s, and engineering CPU-s outside the 48 CPU-h audit cap (add. 148). With the stall in both runs this is about 17 CPU-h (DESIGN_146 assumed about 8.5).

### 1.4 What each run must verify (W2(a) item 1)

- **The interpreter stall is real.** A heartbeat thread in the stalled process writes CLOCK_MONOTONIC every 0.1 s to an fsynced file outside the run directory. The recorder samples it, together with `/proc/<pid>/stat` utime and state.
  - The stall is VERIFIED only if two conditions hold. First, the heartbeat stops within 1 s of the stall onset and never advances again. Second, utime advances by ≥ 0.9 s per wall second from onset to F.
  - Otherwise the run is INCONCLUSIVE, because the fault was not applied.
- **Descendant identities.** Every member is recorded with (pid, `/proc` starttime, sid, pgid, ppid, cgroup) at creation, by the recorder's 1 s scan, and again in [F − 10, F + 21] at 10 ms. The re-sessioned grandchild must appear with a new sid and the subreaper as its ppid.
- **Containment after re-parenting.** The grandchild must stay in the job cgroup subtree (or, without a lane cgroup, in the tracker's membership as recorded by the settlement's `tracked`), and it must die by F + 5.
- **Lease ownership through attributed release** (corrects DESIGN_146; see §1.6). The CPU lease entry is checked every second. It must keep the same inode, content digest and owning unit id from creation until the settlement's release removes it. The removal must happen exactly once: one `release` event in the lane journal, with `release.json` `claimed_by` = the enabled path. Absence, replacement or a second release is a FAIL.
- **The observer survives controller loss without helping termination.** The recorder runs in its own `systemd-run --user` scope, outside both paths' sessions and cgroups, and is never a child of the launcher. Its sample sequence must be continuous across t0 + 3,600 (no gap > 5 s). It opens nothing for writing inside the run directory and sends no signal. The injector sends exactly two kinds of signal: the launcher kill and, in D only, the host kill. Both are journaled with the target's start identity.
- **Monitoring load and dependencies are pinned.**
  - The deployed occupancy monitor runs at its production cadence, `b4f_occupancy.MAX_CADENCE_S` = 1.0 s at the code pin.
  - The payload is the `git archive` of the containment chain at the code SHA pinned for the long pair.
  - The `venv` interpreter and `pip freeze` digest are the deployed ones.
  - The kernel release, systemd version and cgroup v2 delegation (`cgroup.controllers` and `cgroup.subtree_control` of the user slice) are recorded by the recorder at t0. Any difference from the rehearsal's record is INCONCLUSIVE.
- **The disabled path stays inert:** the add. 108 B check above. In addition, no process of the disabled path appears in any recorder scan.

### 1.5 Signal evidence (W2(a) item 2)

**Members of the hold tree, CPU version (a), in both long runs:**

| Member | Behaviour | Evidence of targeting, escalation and death |
|---|---|---|
| responsive | TERM blocked and taken with `sigwaitinfo` in its main thread. It fsyncs one acknowledgement line {MONOTONIC, REALTIME, si_pid, si_uid, si_code} to its own log outside the run directory, then exits 0 | **its handler acknowledgement**, the only member allowed to acknowledge. Its exit is observed by the recorder's pidfd |
| TERM-blocked ignorer | TERM in its blocked mask for life. It never waits on it | **independent:** the recorder sees bit 15 in `/proc/<pid>/status` SigPnd/ShdPnd (sampled at 10 ms in [F − 10, F + 21]). That proves the target. Death while TERM is still blocked can only come from an unblockable signal or `cgroup.kill`, which proves escalation. The pidfd gives the exit time |
| SIG_IGN ignorer (the deployed pattern) | `signal(SIGTERM, SIG_IGN)` | death only, from pidfd. A discarded TERM leaves no trace, so for this member targeting is shown only by the settlement's `tracked` list. This is stated as a limit |
| stopped member | SIGSTOPed by itself at t0 + 600 | **independent:** state `T` and a pending TERM in ShdPnd/SigPnd while stopped. Death without any SIGCONT, from pidfd |
| stalled interpreter | the leader (A) or host (B), §1.4 | death from pidfd. In B, utime stops at death |
| spawner → re-sessioned grandchild | §1.1 | new sid, ppid = the subreaper, death from pidfd |

**Timestamps and bounded error.**
- **Send.** `term_at` is the path's own clock read immediately before `signal_all`, from the settlement. The true send is at or after it, so the measured delivery latency (handler − `term_at`) is an upper bound.
- **Exit.** Each exit is reported as the interval [last alive observation, pidfd readable time]. The recorder blocks in `poll()` on all member pidfds. The upper error is its measured wake-up error for that poll.
- **Missing evidence.** If pidfd is unavailable (kernel < 5.3), the recorder falls back to 10 ms `/proc` scans and sets the exit error bound to the scan interval plus the measured wake-up error. If that bound exceeds a limit's resolution, the result is **INCONCLUSIVE**.
- **Disappearance at 1 s is never used for any limit.**

### 1.6 Correction to DESIGN_146

DESIGN_146 §1.2 said "the lane lock (flock) is held for the whole run". **That is wrong for the deployed chain.**
- At `6f3876b59`, `LaneBinder.locked()` (`r1/c3/b4f_lane.py`) is an operation-scoped, non-blocking flock.
- The object held from acquisition to release is the **lease-registry entry** `<uuid>.<lane_id>` (`b4f_lane_launch._create_lease`: exclusive create, fsynced). `settle_release` removes it exactly once.
- With no card, (b) creates a **CPU lease entry** `cpu-w2.<lane_id>` the same way, in a CPU-only registry next to the lanes parent and never in `REGISTRY`, so the GPU busy probe never sees it. The run then checks that entry's continuous ownership (§1.4).
- The flock is checked as well. The recorder reads `/proc/locks` each second: no process outside the run may hold the lane root's lock during the run, and the lane operations at acquisition and release must each take and drop it once.

## 2 · Frozen limits per deadline run (W2(a) items 3–4)

These are proposed for freezing as `w2_tolerances.json` (part (e)). Its digest is bound in the payload. Cn is the same limit evaluated at the race trigger.

| # | Measure | Limit |
|---|---|---|
| L1 | TERM issuance | `term_at` − F ∈ [0, 1] s (REALTIME, the deployed comparison) |
| L2 | TERM elapsed | (t_TERM − t0) on the **anchored monotonic clock** ∈ [30,583, 30,584] s; rehearsal [99, 100] |
| L3 | responsive delivery | responsive acknowledgement − `term_at` ≤ 0.5 s |
| L4 | empty | the settlement's 3 consecutive empty scans confirmed at or before F + 5, **and** every member's pidfd exit ≤ F + 5 |
| L5 | settlement | exactly one durable `settled.<enabled>.json` with `settled_at` ≤ F + 21, and no settlement of the disabled path |
| L6 | no additive grace | every bound above is absolute from F. No tolerance is added to any of them |
| L7 | recorder wake-up | p99 ≤ 0.25 s, max ≤ 1.0 s, no sample gap > 5 s, over all scheduled observations |
| L8 | watchdog timing, distinct from recorder timing | the enabled path's `voluntary_ctxt_switches` (from `/proc/<pid>/status`) advances in every 5 s window from arming to F. This shows the path itself woke, independent of the recorder |
| L9 | drift | max \|Δ(REALTIME − MONOTONIC_RAW)\| ≤ 0.5 s over the run. Any one-second change > 10 ms is **flagged** |
| L10 | lease and lock | §1.4 |

**Anchoring and drift method.**
- **Sampling skew.** Each clock sample is taken as REALTIME₁, MONOTONIC_RAW, MONOTONIC, BOOTTIME, REALTIME₂ in one tight sequence. The skew is REALTIME₂ − REALTIME₁. A sample with skew > 1 ms is discarded and counted. If more than 1 % of samples are discarded, or any sample in [F − 10, F + 21] is discarded, the result is INCONCLUSIVE.
- **Anchor.** The sealed t0 (REALTIME) is anchored to MONOTONIC at the first sample after the seal: t0_mono = mono + (t0 − rt). The anchor error is that sample's skew plus the offset change since the seal.
- **RAW elapsed is reported directly:** RAW elapsed(t0 → TERM) = (`term_at` − t0) − Δoffset, with offset = REALTIME − MONOTONIC_RAW and the signed change Δoffset over [t0, TERM].
- **Independent clock-step and synchronization evidence:**
  - each second, read-only `adjtimex(modes = 0)` through ctypes gives status (STA_UNSYNC, STA_PLL, STA_INS/DEL), offset, freq, maxerror and esterror;
  - each hour, plus at t0 and at the end, `timedatectl show` (and `chronyc tracking` where permitted).
  - A step is any of: a one-second offset change > 100 ms, an adjtimex status change to UNSYNC, or a leap flag.

**Dispositions:**
- **A step, missing critical evidence or unresolved timing precision makes the run INCONCLUSIVE, which cannot pass.**
- **An observed safety failure is preserved whatever the other results.** Safety failures are a member alive after F + 5, a second or missing settlement, a lease not released or released twice, or a signal to a non-member.
- **No retry.**

**The escalation sequence can meet the limits, but only within margin (W2(a) item 3, "demonstrate").**
- The deployed `terminate_tree` confirms empty at `term_at` + GRACE_S (3) + ε for TERM-ignoring members, where ε is the freeze, kill and three empty scans. Its own bound is `term_at` + 5.
- With `term_at` up to F + 1 (L1), the deployed bound is therefore **F + 6, not F + 5.** L4 is met only if (`term_at` − F) + ε ≤ 2 s.
- The watchdog polls at 0.25 s and the sentinel at 0.05 s, so the expected `term_at` − F is under 0.3 s.
- (a)–(f) include a CPU test that measures ε on the real `terminate_tree` with the §1.5 tree. The rehearsal measures both terms on Ada.
- **This is stated as a risk, not a pass:** a long run with `term_at` − F > 2 − ε FAILS L4 by construction. No code change is proposed here. W2(b) is the separate frozen-change proposal.

## 3 · Rehearsal T 95 (W2(a) item 5)

- One run per path on Ada CPU at T 95 / F = t0 + 99 / R 120, against the **exact payload bytes**, with every fault onset compressed. This is rehearsal only and never duration evidence:
  - failing child at t0 + 2;
  - stall at t0 + 10;
  - stopped member at t0 + 10;
  - launcher loss at t0 + 30;
  - re-sessioning at t0 + 60;
  - deadline at F.
- Then C and D (§1.2).
- The recorder, injector and verdict reader all run. Contact spacing is preserved: one contact to start, and one to read at least 5 min later.
- The rehearsal fixes the environment record (kernel, systemd, delegation, pidfd availability, adjtimex readable) that the long runs must match.

## 4 · Parts to build, inactive, with tests (W2(a) item 5; add. 149 item 2)

1. **(a)** `tools/b4f_w2_hold.py`, the CPU hold. It has no CUDA import and builds the §1.5 tree. The sealed fault schedule takes onsets on the anchored monotonic clock. As host, it arms the in-job deadman when that path is enabled.
2. **(b)** a launcher `--no-card` mode. It runs no probe, binding to a card, C8 marker or billing. It creates the CPU lease entry (§1.6). A no-card plan is refused for GPU and production.
3. **(c)** `tools/b4f_w2_recorder.py` (§1.4–§2): read-only, in its own scope, writing a hash-chained fsynced journal.
4. **(d)** `tools/b4f_w2_faults.py`, the injector. It does only the launcher kill and the race-D host kill, by start identity, and journals each.
5. **(e)** `w2_tolerances.json` (§2) and its digest.
6. **(f)** `r1/c3/b4f_w2_verdict.py`. It rebuilds the receipt from the durable records after the controller loss and evaluates L1–L10 to PASS, FAIL or INCONCLUSIVE per limit, keeping safety failures.

Then come the exact payload digests and the T 95 rehearsal request. **W2(b)** (the monotonic-deadline safeguard) is a separate inactive proposal, never applied (add. 149 item 3). **W1:** the existing per-proof receipts stay (item 5). **W3:** unchanged, with the amended rules applied; the unsplit jobs stay exclusive at 34,870 GPU-s before overhead (item 6).
