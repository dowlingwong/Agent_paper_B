# Compute -75 add. 143 / 144 / 145 — isolation evidence from existing records; TASL-7 fit; W1/W2 inputs; TASL-7 preflight status

- **Cards:** -75 add. 143 (non-contact isolation evidence), add. 144 (B4F-ISOLATION-REVIEW-20 feasibility; note 21:02) and add. 145 (B4F-PLACEMENT-20), as of coord c108f3938.
- **Read with:** Science `B4F_ISOLATION_REASSESSMENT_SCIENCE_RULING.md` (REVISE), `TASL7_READONLY_FACTS_20261220.md` and `ENGINEERING_BALANCE_RECONCILIATION_20261220.md`.
- **Records only.**
  - No host was contacted in this item: no TASL-7, no Ada, no DeepThought. No web access, GPU probe, deployment, contact or spending.
  - Raw network details are left out. Other users' identities are not named.
- **Order on the card:** add. 140 PASS was reported at `fe4a2ef7c`. Add. 141 was already finished when add. 144/145 arrived, so it was published at `fb3558f5e` and not held back. Add. 142 is next.

## 0 · Summary

1. **Production fit on TASL-7: none.**
   - The pinned single-card co-resident peak is 30,709 MiB (r4 760398, `co_ba`; `co_ab` 30,699). The 4090 has 24,564 MiB in total.
   - **No pinned §4F configuration fits one RTX 4090.**
   - The proposer alone (21,583 MiB) leaves 2,981 MiB of the total and 2,442 MiB of the 24,025 MiB free. That is a different, unqualified deployment.
2. **Proof portability: the memory fits easily.**
   - The minimal proof context that passed on Ada (1b) held **≈ 500 MiB** above idle on a compute-capability 8.9 card. That is the same sm_89 as the 4090, with the same torch 2.6.0+cu124 runtime.
   - Memory is not the obstacle. The obstacles are the host-specific mechanisms (§2) and exclusivity (§3).
3. **Isolation: no route has enforceable isolation in our records.**
   - Ada: the 2b FAIL shows that a foreign process can start on our leased card.
   - TOpAS A100: device enforcement is unknown.
   - TASL-7: our only mechanism is a cooperative file lock. Its idle snapshots show no foreign apps at three instants, which is not exclusivity.
4. **TASL-7 preflight (add. 145 item 1): STOPPED for this worker. There is no TASL-7 route in this sandbox** (§5).
5. **TASL-7 GPU check gate (add. 145 item 2): STOP at the budget gate.** No existing line funds it. Headroom is 90.746 GPU-s, below the 120 GPU-s R of the smallest proof shape.

## 1 · TASL-7 RTX 4090 fit

### (a) Proof portability (minimal proof context, not the §4F services)

| Need | From records | 4090 (owner facts 20:01:02Z) |
|---|---|---|
| GPU memory of the proof hold | Ada 1b `proof__receipt.json`: pre-F busy row `excess_memory_bytes 524,288,000` (500 MiB); after clear `memory_allocated/reserved 0` | 24,025 MiB free → fits by about 48× |
| Compute capability / runtime | 1b `proof__hold.json`: capability [8, 9], torch 2.6.0+cu124, CUDA runtime 12.4, `cuda_ok true`, init 0.703 s | sm_89, same capability. The driver is 580.196.07 (Ada's is 545.23.08 / CUDA 12.3, which ran the cu124 wheel). The 580 driver is newer, so the cu124 runtime should load. **Not yet observed on TASL-7** |
| Held time per proof | 1b: launch → release 103.1 s, billed 101.265 card-s (R 120). 2b: 110.1 s, 107.989 card-s | the same shape. R allowance per proof 120 GPU-s (§4) |
| CPU, RAM, disk | the proof needs one hold tree + an observer | TASL-7: 59 GiB RAM available, 288 GB disk free (owner). 19 Dec (-77 add. 13): 60,744 MiB available, 307 GB free; CPUs 4–7 lockable |

**Host-independent** (portable, and already covered by CPU tests at 7854f96b2): the ladder arithmetic; the control logic of the in-job dead-man and external watchdog; release-claim exclusivity (`release.claim`, `release.json` claimed_by); settlement and accounting arithmetic; the fault fixtures; the decision-invariance tests.

**Host-specific** (each needs a target-host check, per the ruling: TASL-7 results cannot certify Ada or A100):
- systemd user-scope delegation and cgroup v2 kill/empty (`cgroup_killed_empty`, b4f-lane scope);
- the re-sessioned orphan sweep (`re_sessioned_orphan`), which relies on the Linux /proc and subreaper behaviour (Mac skips);
- the busy/idle probe on the target driver (pinned producer `3085c279…`): nvidia-smi fields, memory baseline, context and lease rows;
- CUDA context creation and cleanup timing (init 0.7 s on Ada) and drain;
- device-node permissions and compute mode (TASL-7: Default);
- the lease mechanism itself: on Ada the b4f lane lock; on TASL-7 a cooperative file lock; on TOpAS an HTCondor slot;
- release, hand-back and billing semantics. TASL-7 has no site billing; our ledger is the only record.

### (b) Production fit

- **None.** 30,709 MiB is 6,145 MiB above 24,564 MiB total, and 6,684 MiB above 24,025 free.
- Either service fits alone: proposer 21,583 MiB, sidecar 9,119 MiB. A split, offload or precision change would be a different deployment, needing its own qualification, Science acceptance and a bridge before any pooling.
- Per the owner's rule, the two-service production stack is never placed here.

### Workload conflicts on TASL-7 (from our records)

- **Paper C:** the -77 SGD-DL pilot ran on this GPU on 19 Dec (`pbc-20261219-77-pilot-01`, lease 870.4 s, GPU `GPU-ab72fb4a…`). Paper C's §4E balance there is 1.990 GPU-h left, so further Paper C GPU work may claim the card.
- **D.3c:** the TASL-7 lane is deferred (P2, owner 19 Dec 23:32). Its STOPs are kept.
- **§4A:** in the records I read, §4A runs on DeepThought (`/work/dwong` relay), not TASL-7. I found no §4A record on TASL-7. This is absence in the records I read, not a proof.
- **Other users:** our snapshots show 0 foreign compute apps at 2026-12-11T16:39Z (48 MiB used), 2026-12-19T06:39Z (-77 admission) and 2026-12-20T20:01Z (owner). These are three instants. They are not occupancy evidence.

## 2 · Isolation evidence per route (add. 143), from attributable records only

| Route | Record (source) | What it shows | What it cannot establish |
|---|---|---|---|
| Ada RTX 6000 | 1b PASS receipt (`reports/20261220-75-114-proof01b-read/`, 20/20) | our own tree contained and killed (cgroup empty, tree gone by F+5), own CUDA memory 0 after clear, release by F+18, bound UUID = hold = billing = post-probe UUID | that no other user can use the card. A PASS with an idle card is consistent with non-exclusive access |
| Ada | 2b FAIL receipt (`…-114-proof02b-read/`, 17/20) | **a foreign process started on our leased card 6** between acquisition (F − 89 s) and F − 5 s, and was still running at F + 13 s. Ada has no exclusive compute mode | n/a. It is positive evidence that the lane lease is **not** enforced against other users |
| Ada | idle-card probes before 1b/2b (pinned producer `3085c279…`; captures redacted) | card occupancy at the probe instant | exclusivity at any later instant |
| TOpAS A100 | r4 job 760398 record (19 Dec, `reports/20261219-75-*`): one start, no restart, `AssignedGPUs`, wall 613 s (274 s input transfer), co-resident peak 30,709 MiB | slot assignment and the no-restart pattern worked once | **device denial**. Slot assignment is not enforcement (ruling: AssignedGPUs insufficient). The owner's host evidence (add. 135) failed the startd config query on all three nodes, so enforcement is **UNKNOWN** |
| TOpAS A100 | A100-Q rev 2 draft (`23fb34ffc`, not submitted) | the designed in-job G0 gate (non-assigned `/dev/nvidiaN` stat-only) | anything. It was never run, and it is held by B4F-NOCONTACT-20 |
| TASL-7 | -77 add. 13 (19 Dec): GPU lock + CPUs 4–7 lock held, then released; `MemoryMax=8G` cgroup; 0 foreign apps at admission | our cooperative locks and our own cgroup limits | denial of other users or sessions. The file lock binds only cooperating processes. **Owner-reported exclusivity alone is insufficient** (ruling) |
| TASL-7 | owner facts 20:01:02Z | the snapshot inventory, Default compute mode, display off | exclusivity or isolation (stated in the facts file itself) |
| all | CPU tests (b4f suite 972/0 at 7854f96b2) | control logic and arithmetic | isolation. **Idle cards, slot assignment and CPU tests cannot establish isolation** |

**The target-specific exclusivity evidence the ruling requires** (add. 146 item 4; none of it exists in our records for any route):
- an independently enforceable reservation;
- stable device identity (UUID, PCI and device node through the window);
- **denial** of existing and new competing access, by controlled tests;
- continuous occupancy evidence through the window;
- workload-conflict clearance, including §4A and Paper C on TASL-7;
- restoration through a written hand-back.

## 3 · W1 inputs (six short slots, compressed): held time and windows separately

- **Order and shapes:** 01c → 02c → 3b → 4b → 5b → 6b. Two proofs each at T/R 95/120, 339/364 and 501/526.
- **Held allowance (R):** 2 × (120 + 364 + 526) = **2,020 GPU-s**; useful 2 × (95 + 339 + 501) = 1,870 s. I recomputed both and they match Science. Through release deadlines 2,002 s is as Science gives it.
- **Observed actual holds** for the 95/120 shape: 101.265 and 107.989 card-s (1b/2b). Launch → release 103.1 and 110.1 s.
- **Window components from records** (Ada, 20 Dec):
  - service start ≈ 7.9 s per proof;
  - the ≥ 5 min contact rule. The 2b cycle was idle probe 12:53:53Z → submit 12:59:10Z → read 13:04:20Z: three contacts, 627 s from probe to read, for a 110 s hold.
  - Coordinator receipts between proofs. 1b's read came 52 min after its submit, while waiting on the queue.
- **Window as operated on 20 Dec:** 3 contacts × 300 s per proof ≥ 900 s before receipts → 6 × 900 = **5,400 s minimum**, before entry, receipts and the final hand-back. This **does not fit 1 h**. It fits 2 h only if receipts between proofs are automated.
- **Compressed (one detached on-host chain, automated gates between proofs, one contact to start it and one to read it):**
  - per proof ≈ R + gate time;
  - window ≈ 2,020 s + 5 × gate + entry + hand-back.
  - It fits 1 h only if entry + 5 gates + hand-back ≤ 1,580 s. That is Science's figure: about 4.5 min per gate if entry and hand-back take 120 s each.
  - Every gate must do on-host what the ruling lists: durable PASS, attributed release, idle verification, settlement, ledger reconciliation, fresh admission with the next identity, and the device-mapping recheck.
  - The Coordinator's receipt between proofs would have to be replaced by these automated checks. That is a protocol change for Science and the owner.
- **Funding:** the W1 lines sit inside the reserved 63,228 GPU-s. Headroom is 90.746 GPU-s (reconciled balance). The billable minimum of a reservation window is unverified, so a window billed in full (1 h = 3,600 GPU-s) is not covered by headroom.

## 4 · W2 inputs: safety property → existing evidence, and cost

| Property | Existing CPU tests (b4f suite at 7854f96b2) | Existing GPU receipts | Gap |
|---|---|---|---|
| lease continuity, renewal, exclusion | `test_b4f_lane_launch`, `test_bc_lease_guard` (lane lock, fail-closed release) | 1b/2b, about 100 s holds | **no multi-hour lease record on any route**; Ada exclusion fails (2b); site renewal semantics unknown |
| clock drift, wake-up, signal delivery | `test_b4f_clock_map_133/138` (controlled clocks), W1 expiry race (real fork) | 1b: TERM at F, `term_at_F` | no real-duration drift or wake-up record. Accelerated or controlled clocks do not count (ruling) |
| eviction | `test_b4f_htcondor_limits` (design; F1 fixed), controller cut and recovery tests | r4 760398: one start, no restart | no eviction was ever observed on an A100. Ada has no scheduler eviction |
| process-tree cleanup | `test_b4f_containment` (+ cgroup; Ada-scope cases skip on the Mac), `test_b4f_proof_launch` | 1b/2b: tree gone by F+5, cgroup empty, re-sessioned orphan | an aged tree (hours) and an aged CUDA context were never tested |
| release | runner/guard release tests, lease-release module (-81) | 1b/2b release by F+18 | release after hours of holding |
| billing | `test_b4f_accounting_version_140`, `test_b4f_clock_map_138`, ledger tests | 1b/2b C8 marker → release billing (101.265 / 107.989) | site billing semantics (TOpAS `RemoteWallClockTime` read once in r4; Ada none) |

**Cost of the W2 substitute** (both designs, real duration, CPU):
- 2 runs × R 30,604 s = **61,208 CPU-elapsed s**, or 30,604 s (8 h 30 min 4 s) wall if run in two independent environments in parallel.
- **0 GPU-s, provided no card is held or reserved.**
- Host: the only authorized CPU route from this worker is Ada CPU (B4F-PLACEMENT-20 item 3). Its payload and rehearsal are the design of add. 146 item 1 (after add. 142).
- The Ada CPU A/S/δ STOP (no attempt 3) is about that measurement only. A W2 CPU run is a new, separately authorized item with an exact payload and one attempt.
- **Short real GPU tests:**
  - the ruling allows matching W1 proofs to be reused if they exercise the same dependencies, so the cost is inside W1's 2,020 GPU-s;
  - an extra per-path short test at the 95/120 shape costs 120 GPU-s R each (240 GPU-s for both). That **exceeds the 90.746 GPU-s headroom**.
- **Long GPU proofs:** both stay binding (ruling), at 61,208 GPU-s R. Each one dropped would save 30,604 GPU-s, but only after duration independence of the GPU-specific paths is shown. Those paths are lease expiry, aged CUDA context cleanup and renewal under controller loss.

## 5 · TASL-7 preflight (add. 145 item 1): STOPPED for this worker. What is missing

- This sandbox has **one** authorized remote transport: the literal scoped-socket ssh to Ada given in the round prompt. It also forbids key reads, socket management and other routes.
- **There is no TASL-7 route in this worker.** The access, device-node and cgroup/systemd policy, other-sessions, memory and hand-back checks therefore cannot be done from here.
- Per add. 145, this sub-item stops. No other route was tried.
- **What is missing:** a supervisor-provisioned, scoped TASL-7 transport like the Ada one. That means a round-prompt literal command and a socket allowed by the sandbox, with its health link verified, or a Coordinator or owner read under the same no-poll rule.

## 6 · Gates before any TASL-7 GPU check (add. 145 item 2)

| Gate | Status |
|---|---|
| Science disposition of host-specific checks | REVISE (ruling). W2 first. TASL-7 is a conditional engineering candidate only |
| technical clearance | none |
| PLAN row | none |
| fresh single-use identities | none issued (the Ada-only attempts 01c, 02c, 3b–6b and the long pair stay Ada-bound and are never spent here) |
| verified isolation | none (§2) |
| **budget line within the existing caps** | **none.** Headroom 90.746 GPU-s < 120 GPU-s, the R of the smallest proof shape. Paper C's §4E line cannot be borrowed. **STOP at this gate** |

## Next

- **Compute:** -75 add. 142 (Q3–Q7 in Compute's modules, inactive), then add. 146 (the W2 CPU design and payload, W1 table revision, W3 elapsed-time inputs).
- **Coordinator / owner:** whether a scoped TASL-7 transport is provisioned for the add. 145 preflight; any funding line for a TASL-7 GPU check.
- **Unchanged:** nothing submitted, no remote job, no contact. A100-Q is held (B4F-NOCONTACT-20). The Ada CPU A/S/δ STOP and D.3c deferral are kept.
