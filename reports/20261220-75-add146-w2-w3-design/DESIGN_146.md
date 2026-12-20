# Compute -75 add. 146: W2 CPU design and payload, W1 revised table with its gate (code + tests), W3 elapsed-time inputs, TASL-7 exclusivity evidence. Design only, CPU, no GPU

- **Card:** -75 add. 146 (Science `B4F_ISOLATION_REASSESSMENT_SCIENCE_RULING.md`, REVISE) plus add. 147 (cite the TASL-7 preflight read). Balances are from `ENGINEERING_BALANCE_RECONCILIATION_20261220.md`: remaining 63,318.746, reserved 63,228, headroom **90.746 GPU-s**.
- **Order:** add. 142 is finished, published at `85cee344e` (code `c5f968ba5`, full b4f suite 1002 passed / 5 skipped / 0 failed). This is the next item.
- **Nothing ran on any host.** Nothing was submitted and no host was contacted. No GPU was used.
  - **Both long GPU proofs stay binding** until Science rules otherwise.
  - The W2 runs below are a **design for Science**. They are not authorized and not scheduled.
- **Code (inactive, CPU tests only):**
  - `r1/c3/b4f_w1_chain.py` and `r1/tests/test_b4f_w1_chain_146.py`: 11 passed (`t146-new.log`);
  - branch `compute-20261219-75-b4f-launch-binding` fast-forward `c5f968ba5` → **`6f3876b59afe67a882309fd3e30b74a819ac501c`**;
  - **the full b4f suite ran once on that tip, alone: 1013 passed, 5 skipped (the same host-only skips), 0 failed** (`b4f-suite-146.log`). At `c5f968ba5` it was 1002; the 11 new tests make 1013, so there are zero new failing IDs.
  - The module is imported by no launch path.

## 1 · W2: full-real-duration CPU runs, one per watchdog design (item 1)

### 1.1 The two designs, as deployed (from the code at `c5f968ba5`)

| | Path 2, external watchdog | Path 1, in-job sentinel |
|---|---|---|
| Process | `tools/b4f_containment_watchdog.py`. Started before the job in its own session and delegated scope (`launch_contained`). Spawns the job in a new session and is its Linux child subreaper | `tools/b4f_injob_sentinel.py`. Exec'd by `InJobDeadman.arm` from the job host before any workload. Own session and own cgroup leaf. Ignores HUP, INT, TERM and PIPE |
| Deadline clock | `time.time()` (CLOCK_REALTIME) against the sealed F. Loop `sleep(min(POLL_S = 0.25, F − now))` | `time.time()` against F. `select(ctl, SENTINEL_POLL_S = 0.05)`; host start identity re-checked every poll |
| Fires on | F, leader exit, in-job not armed (production), watchdog error | F, host exit (pipe EOF or identity change), disarm with the tree alive, sentinel error |
| Then | `terminate_tree` (TERM, GRACE 3 s, KILL, ESCALATION 2 s, 3 empty scans), drain, exactly-once release, `settled.external.json` | the same, writing `settled.in_job.json` |

**Finding (duration-relevant, no code change proposed here).** Both paths compare the **wall clock** with F. A CLOCK_REALTIME step or slew during an 8.5 h hold moves the TERM instant in elapsed terms. A short proof cannot expose this. The CPU runs below measure it. A monotonic-deadline variant would be a separate proposed change for Science, because it changes the frozen containment code.

### 1.2 Run design (each path alone, the other inert, full real duration)

- **Durations, per path, from the ruling:** T = 30,579 s, F = t0 + 30,583 s, R = 30,604 s.
- **Run A** = external alone (plan `disabled_path = "in_job"`). **Run B** = in-job alone (`disabled_path = "external"`).
- The other path stays inert. This is the existing add. 108 B check `other_path_inert`: no armed, settled or disarmed record of the other path, and no scope or process of it.

| Condition (ruling item 1) | Run A: external | Run B: in-job |
|---|---|---|
| Workload failure | the hold service ignores TERM (sleeping, so no CPU load). Ends only by the KILL escalation | the host **holds the GIL** in a busy loop from t0 + 600 s until F. This tests the sentinel's separate interpreter and timer. One core busy |
| Controller loss | SIGKILL of the launcher (`b4f_proof_launch.py run`) at t0 + 3,600 s. The watchdog must still fire at F and settle. The receipt is rebuilt afterwards by the read-only verdict reader | the same, at t0 + 3,600 s. The host and sentinel continue |
| Re-sessioned descendants | at t0 + 7,200 s the daemon member double-forks and `setsid`s. It must stay tracked (subreaper) and be killed at F | the same at t0 + 7,200 s. It must stay in the sentinel's walk and be killed |
| Deadline race | the leader exits at F − 0.2 s while a member forks at F − 0.5 … F + 0.5 s. Either branch (leader exit or deadline) must end empty and settled by F + 21 | the host is SIGKILLed at F − 0.5 s (`host_exit` racing `deadline`), after 8.5 h of age |
| Delegation and privileges | the deployed systemd user manager, b4f-lane scope and cgroup v2 delegation on Ada; our account only; no root | the same |
| Monitoring load | the independent recorder (below) at 1 Hz, plus the deployed occupancy monitor at its production rate. That rate is not in the records I read; pin it from the stage record before the payload is frozen | the same |
| Lease | **the lane lock is held** (flock on a `proof-` lane run root) for the whole run. **No card is bound**, so this exercises the Ada lease mechanism's duration without a GPU | the same |

**Independent recorder** (`tools/b4f_w2_recorder.py`, to be written):
- **Placement:** its own `systemd-run --user` scope, outside both paths' cgroups and sessions.
- **Read-only:** it never signals anything and never writes into the run directory.
- **Each second,** on an absolute CLOCK_MONOTONIC schedule, it records:
  - CLOCK_MONOTONIC, MONOTONIC_RAW, REALTIME and BOOTTIME;
  - the **wake-up error** (actual − scheduled);
  - the **UTC drift**: (REALTIME − MONOTONIC_RAW) minus its value at t0;
  - the start identity and state of every tree member.
- **Hourly, plus at t0 and at the end:** the NTP state, read-only (`timedatectl show`, or `chronyc tracking` if permitted).
- **Signal delivery:** each hold member's TERM handler appends REALTIME and MONOTONIC to an fsynced log before it exits. For TERM-ignoring members and KILL, the recorder logs when they disappear.
- **Storage:** a hash-chained fsynced journal (`b4f_durable.DurableLog`), about 9 MB per run.

**Frozen tolerances.** These are proposed. Science freezes them before any run, with the digest bound in the payload.

| Measure | PASS if |
|---|---|
| TERM issued | term_at − F ∈ [0, 1.0] s (JITTER_S) |
| TERM delivered | every live member logs TERM ≤ term_at + 0.5 s |
| Tree empty | 3 empty scans by F + 5 |
| Settlement | durable by F + 21; exactly one; other path inert |
| Wake-up error | p99 ≤ 0.25 s, max ≤ 1.0 s; no sample gap > 5 s |
| UTC drift | \|drift\| ≤ 0.5 s over the run, and **no step** (no 1 s change > 0.01 s). A step makes the run **INCONCLUSIVE**, never PASS |
| Elapsed t0 → TERM (MONOTONIC_RAW) | 30,583 s ± (drift + 1.0 s) |
| Lane lock | held continuously t0 → release; released exactly once by the settlement |

### 1.3 Exact payload, rehearsal and host

- **Host: Ada CPU.**
  - It is the only authorized CPU route from this worker (B4F-PLACEMENT-20 item 3).
  - It is also the deployed host for the Ada proofs, so the clock sources, scheduler, systemd delegation and privileges match.
  - The two runs go in parallel in separate run roots and scopes, which gives 30,604 s wall (8 h 30 min 4 s).
  - **The result does not carry over to TOpAS A100.** That host has a different scheduler, cgroup policy and eviction behaviour, and would need its own run.
- **Payload.** A `git archive` of the containment chain at the SHA pinned for the long pair, plus these new parts, each inactive and with tests:
  - (a) `b4f_proof_hold --cpu`: no CUDA import, the same four members, TERM-logging handlers, and the fault schedule hooks;
  - (b) a launcher `--no-card` mode: no probe, binding, lease of a card, C8 marker or billing. A no-card plan is refused for GPU and production, the same way the existing proof-mode refusal works;
  - (c) the recorder;
  - (d) the fault injector `tools/b4f_w2_faults.py` (the scheduled controller kill, re-session, race and GIL hang);
  - (e) `w2_tolerances.json` with its digest;
  - (f) a verdict reader that rebuilds the receipt from the durable records after the controller loss.
  - **None of (a)–(f) exists yet.** The exact byte digests follow when they are committed.
- **Replaced parts.** The matrix therefore cannot show:
  - CUDA context creation, hold and cleanup;
  - the pinned busy/idle probe and its F − 5 busy row;
  - the GPU drain;
  - card binding, the C8 billing marker and card release.
  - These are exactly the GPU-specific paths in §1.4.
- **Rehearsal of every part against the exact payload bytes:**
  - one short **real-clock** run per path on Ada CPU at T 95 (F = t0 + 99, R = 120);
  - the same fault kinds, compressed: controller kill at t0 + 20, re-session at t0 + 40, race at F;
  - the recorder, the injector and the verdict reader all run;
  - one contact to start it and one to read it, at least 5 min apart.
  - It counts **only** as a rehearsal, never as duration evidence. Then the two full runs: one attempt each, with intents journaled before submission and no retry.
- **Cost:**
  - **0 GPU-s**, because no card is held or reserved;
  - 61,208 aggregate elapsed s;
  - about 8.5 CPU-h, from the run B GIL hang (run A sleeps);
  - under 1 GiB of RAM and about 20 MB of disk.
  - **No existing line names Ada CPU engineering time.** The Coordinator should confirm that it needs no line. I do not invent one.

### 1.4 GPU-specific paths whose duration independence would have to be shown

| Path | Ada (RTX 6000) | TOpAS (A100) | CPU runs show | Still needed |
|---|---|---|---|---|
| Lease expiry and renewal | the lane lease is a `flock` plus a journal. **No TTL or renewal** in our code, and no site scheduler lease | HTCondor claim and job lease (`job_lease_duration`), backfill preemption (site rules) | Ada: lock survival and release over 8.5 h, including controller loss | TOpAS: scheduler and lease records over a real duration, or a verified policy and implementation showing no age-dependent branch |
| Renewal under controller loss | none exists on Ada (the property reduces to lock-holder survival) | shadow/schedd lease renewal when the submitter is lost | Ada: yes | TOpAS: site-specific |
| Aged CUDA context cleanup | a context held about 8.5 h, killed at F. Driver teardown and drain by F + 15 | the same, plus the slot cgroup | no | evidence that teardown and drain time do not depend on age. W1 gives ages of 95–501 s only. Extrapolating to 30,583 s is not a demonstration |
| Probe responsiveness at F − 5 after hours | nvidia-smi or NVML after a long hold (persistence off on TASL-7, unknown on Ada) | the same | no | target GPU |
| Device mapping stability | UUID, index, PCI and node through the window | the same | no | continuous occupancy and mapping monitor evidence |
| Billing across time | our ledger only (no site billing) | `RemoteWallClockTime` across renewal and time boundaries | arithmetic and recovery only | TOpAS site records |

**For Science (proposal):**
- If both CPU runs PASS, the remaining GPU-specific uncertainty is mostly common to both paths: aged-context teardown, probe responsiveness and mapping stability. The same hold tree and context are killed whichever path fires.
- The path-specific part (who kills, from which cgroup leaf) is what the CPU runs cover.
- That is the ruling's condition for **one** full GPU duration (30,604 GPU-s R), provided the common terminal behaviour is shown age-invariant.
- **Zero** long GPU proofs would need direct evidence on aged-context cleanup that we do not have.
- On TOpAS, lease and renewal are path-common but site-specific, so they need site records either way.

## 2 · W1: revised six-slot table (item 2)

- **Order and identities are kept:** `proof-01c-t95-injob` → `proof-02c-t95-external` → `proof-03b-t339-injob` → `proof-04b-t339-external` → `proof-05b-t501-injob` → `proof-06b-t501-external`.
- Single use, zero retries, and the existing failure escalation.

| # | Proof | T / R (s) | Held R (GPU-s) | Then: gate (all must resolve, else the next receipt is blocked) |
|---|---|---|---|---|
| 1 | 01c in-job | 95 / 120 | 120 | gate 1 |
| 2 | 02c external | 95 / 120 | 120 | gate 2 |
| 3 | 3b in-job | 339 / 364 | 364 | gate 3 |
| 4 | 4b external | 339 / 364 | 364 | gate 4 |
| 5 | 5b in-job | 501 / 526 | 526 | gate 5 |
| 6 | 6b external | 501 / 526 | 526 | written hand-back |
| | **Total** | 1,870 useful / 2,020 R | **2,020** | |

**Gate content** (`b4f_w1_chain.gate`; each item is a refusal key, tested):
- the previous proof is a durable PASS (receipt digest re-checked). A FAIL is a **chain STOP**, with escalation and never a retry;
- the release is attributed: exactly one, by the containment settlement, on the bound UUID. A **duplicate receipt** refuses;
- settlement completed by F + 21 (a **delayed settlement** refuses);
- an idle probe after the release, at most 30 s old, on the bound card, with 0 processes and 0 contexts. **Foreign occupancy** refuses;
- the ledger is reconciled, with the previous proof charged exactly once and ≤ R, and remaining allowance ≥ the next R. A **stale lease** refuses;
- the **device-mapping recheck** (index 5, UUID, PCI, node);
- privileges unchanged;
- the administrative exclusion is effective through the window end;
- no **monitoring gap** above 5 s (no monitoring evidence counts as a gap);
- **remaining time** ≥ the next R + the gate bound + the hand-back.

Every unresolved condition blocks the next receipt (11 tests).

**Window, costed at its full guaranteed duration** (`window_s`; reservation billing is unverified):

| Bounds (proposed; none measured yet) | Window | Fits 1 h? | GPU-s beyond the 2,020 R |
|---|---|---|---|
| entry 300 + 5 gates × 120 + hand-back 300 | **3,220 s** | yes (overhead 1,200 ≤ 1,580) | **1,200** |
| entry 300 + 5 × 200 + 300 | 3,620 s | no (1,600 > 1,580) | 1,600 |
| 2 h window | 7,200 s | — | 5,180 |

**Funding:**
- The W1 line holds 2,020 GPU-s (R).
- A window billed in full costs at least **3,220 GPU-s**. The 1,200 GPU-s beyond R are not covered: headroom is 90.746.
- So compressed W1 is **unfunded as a billed window** unless the actual reservation billing is shown to be per held card-second. On Ada there is no site billing, so this is the owner's and Coordinator's accounting rule to set.
- Replacing the Coordinator's per-proof receipt with this gate is a **protocol change** for Science and the owner.
- The gate bounds (300 / 120 / 300 s) need one measured rehearsal on the target before they are frozen.

## 3 · W3: elapsed-time inputs per pass criterion (item 3)

**Sources:**
- the 8h stage record (`reports/20261219-75-63/8h.md`, profile `4de5bfd2…`);
- the qualification r4 ruling;
- held allowances from the 8h ledger at 1.25: rows 364, 364, 526, 6,688, 120 and 4 × 6,702 = 34,870 GPU-s (+ 3,024 charged = 37,894).

| Stage · criterion | Elapsed-time inputs | Class | Shareable after equivalence? |
|---|---|---|---|
| Calibration · runtime projection (r6 formulas, r5 strata: input/output length, state ceiling, concurrency, cold load, reset, controller, worker, negative control, residual) | per-request latency, prefill and decode rates, cold-load and reset time, worker time, under concurrency | timing | **no.** It needs exclusive target-host measurement |
| Calibration · pricing W = max(T, ⌈T_proj⌉) + 25, rounded to the quantum | T_proj (from the projection), the billing quantum | timing-derived | the arithmetic is portable; its inputs are exclusive |
| Calibration · sample size and coverage | none (inherited frozen sizing) | non-timing | n/a |
| Qualification · completion deadline per job (within T; W = T + 25) | job wall time t0 → completion | timing | **no** |
| Qualification · component and matched-mean ×1.25 gates | measured / projected duration per component, matched means | timing | **no** |
| Qualification · exact CPU render and token IDs; greedy IDs identical across starts | none decision-effective, **but** a request timeout or a length stop fails the job | functional, timeout-exposed | **candidate:** only if, under the admitted contention envelope (×1.25 / ×1.5 / ×3), no request nears its timeout and the outputs are identical |
| Qualification · 50/50 complete sampled exchanges; 25/25 parse and legality with the domain validator; 16 deterministic cases | request completion within timeouts; the **600 s worker cutoff** | functional, timeout-exposed | candidate, on the same condition |
| Qualification · K/P forecasts and decisions (sealed CPU references) | **K's `worker_seconds_used`** is decision-effective (production item 2) | **timing enters a decision** | **no**, until the trace shows identical decision-effective inputs under contention |
| Rehearsal (T 95 / R 120) · deployed timing, containment and capacity (F, TERM, drain, release, billing within D/L/E) | every phase time | timing | **no** |
| Rehearsal · bounded functional replay (sealed inputs → identical outputs) | none, if bounded separately | functional | yes, but it **cannot certify live timing gates** |

**Held allowances and windows:**
- unchanged and exclusive: the 9 rows above, 34,870 GPU-s of R;
- each window = its R + entry and exit overhead, costed in full.
- The functional checks run **inside** the same jobs as the timing gates. Moving them to a shared run reduces exclusive time only if the exclusive jobs are re-scoped to timing alone. That is a new design, not a saving the current records can certify. **No numerical saving is claimed.**

## 4 · TASL-7: the target-specific exclusivity evidence the ruling requires (item 4)

**Target-host record:** `reports/20261220-isolation/TASL7_PREFLIGHT_COORDINATOR_READ_20261220.md`, one Coordinator read at 20:21:09Z, per add. 147.

| Required evidence | TASL-7 as observed |
|---|---|
| Independently enforceable reservation | **none.** Our `flock` locks bind only cooperating processes |
| Stable device identity | one card, nodes present since 7 Dec. Stable as far as observed |
| Denial of existing and new competing access, by controlled tests | **fails.** The device nodes are 0666 (`ModifyDeviceFiles 1`), and a GPU-group inference service is present |
| Continuous occupancy evidence | none (snapshots only) |
| Workload-conflict clearance, including §4A | §4A is not seen on TASL-7 in our records (absence, not proof). Paper C's §4E line can claim the card. 3 other users are logged in |
| Restoration through hand-back | possible for our own processes and lock only |

- **Owner-reported exclusivity is an arrangement, not an enforced property.**
- TASL-7 GPU observations cannot certify Ada or A100 lease policy, delegation, CUDA cleanup, deadlines, memory fit, numerics, throughput, release or billing (ruling).
- Every TASL-7 GPU check stays held: isolation fails, and the budget gate is a STOP (90.746 < 120).

## Next

- **Science** (`20261220-4f-isolation-reassessment`, changed inputs only):
  - the W2 run design and tolerances (§1);
  - one or zero long proofs (§1.4 proposal);
  - the W1 gate and costing (§2);
  - the W3 classification (§3).
- **Coordinator / owner:**
  - the W1 billing rule (window billed in full against R only);
  - Ada CPU time for W2;
  - the protocol change of the automated gate.
- **Compute, after Science accepts:** build (a)–(f) of §1.3 inactive with tests, then the exact payload digests and the rehearsal request. Nothing runs before then.
- **Unchanged:** no contact, no GPU, no submission. A100-Q is held. The STOPs are kept and both long proofs stay binding.
