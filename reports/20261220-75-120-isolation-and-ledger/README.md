# compute/20261219-75 add. 120 · owner decision B4F-2B-180: ledger line committed; isolation check (read-only): no route verified exclusive yet

for: coordinator (route decision with Science and Local; owner for an administrator reservation)

- **Task.** compute/20261219-75, add. 120 (14:39 CET). The card is from origin/coord/coordinator 0f725e3c9
  (re-fetched 3c5e77fc2). The decision is `reports/20261220-owner/OWNER_DECISION_B4F_2B_180.md`. The report is
  based on origin/coord/compute 26afb9be5.
- **GPU: none. No submission, lease, receipt use or journal intent.** Ada: two read-only contacts (13:51:21Z
  tool presence; 13:57:01Z device facts), spaced ≥ 300 s, through the authorized transport. No administrator was
  contacted, no privileged setting was changed, no other user's process was read beyond counts.

## 1 · Ledger (committed once, citing B4F-2B-180)

`reports/b4f-engineering-ledger/b4f-engineering-ledger.json` (was at add. 109):
- `cap_history` + one line: **64.062778 GPU-h**, source B4F-2B-180 (0f725e3c9). Exactly +180 GPU-s, once.
- Proof increment **63,228 → 63,408 GPU-s** (`allowance_history` lists both grants).
- The 1b and 2b debits, already reported in 37fa10a87 and c6e69a7b2, are now carried into the file:
  1b 101.265 s (PASS), 2b 107.989 s (FAIL/STOP; evidence, marker and debit kept). Charged **3,233.254 GPU-s**;
  increment left **63,198.746 GPU-s**.
- Planned list + `proof-02c-t95-external` (R 120). Remaining program at R: 2c 120 + 3b–6b 1,780 + long pair
  61,208 = **63,108**; **headroom 90.746 GPU-s**; retry room 0. Rule: 02c is the only new attempt; no automatic
  replay; a failure is a STOP back to the owner; `proof-2c.txt` only after verified isolation.
- The script `update_ledger.py` asserts the starting state (cap 64.012778, increment 63,228, no B4F-2B-180 line)
  and the owner's figures (3,233.254; 63,198.746; 90.746), so it cannot add the line twice.

**Reconciliation before any resource is committed:** journal 815 records, **0 in status `intent`**; proof jobs
01 (STOP, read), 01b (PASS, read), 02b (STOP, read) all settled in their reports; receipts on coord/coordinator:
proof-1, proof-2 (both REVOKED copies kept), proof-1b, proof-2b (consumed). **No proof-2c receipt exists.** No
lease is held by Compute. Nothing was submitted.

## 2 · Isolation, read-only

### (a) HTCondor first: not executable from Compute's routes

- This sandbox has **no route to the deepthought submit host** (the 18 Dec survey `0af2f6564` used it; today
  only the Ada socket is allowed).
- **Ada has no HTCondor client:** `condor_status`, `condor_config_val`, `condor_q`, `condor_submit` absent; no
  `/etc/condor` or `/etc/htcondor` (13:51:21Z). Ada is not an execute node (0af2f6564).
- So the five questions of (a) are **not answered today**. `htcondor_readonly_queries.txt` gives the exact
  read-only queries for whoever holds the submit-host route (Coordinator or Codex): startd configuration for
  device hiding, cgroups and PID namespaces; slot type and per-job GPU claims; local-user use; hand-back; card,
  driver and CUDA versions. They project machine attributes only and read nothing of §4A.
- **Known from 0af2f6564 (18 Dec), not re-verified:**

| Node | Cards | Slot model | Local non-HTCondor use | Fit for §4F |
|---|---|---|---|---|
| deepthought2 (ETP) | 2× L40S 46 GB, driver 570.211.01, SM89 | 1 pslot, advertises `GPUs = 1` | **yes**: 2 local processes (13.2 / 14.1 GiB) while the slot was Owner/Idle | **excluded**: §4A's L40S pair, protected; and a slot does not stop local users |
| deepthought (ETP) | 4× TITAN X 12 GB | 1 pslot, `GPUs = 2` | 0 seen | no: 12 GB, not representative |
| c03-001-167/175/179 (TOpAS) | 8× A100-PCIE-40GB each, SM80 | pslot + dynamic slots, `GPUs = 1` per dynamic slot (2 seen on -179) | dedicated workers (no interactive use known; **not verified**) | different hardware from Ada; all claimed by others on 18 Dec; earlier §4F qualification r1–r4 ran on -175 (HTCondor 760391–760398) |
| c03-001-159 (TOpAS) | V100S 32 GB | 7 pslots | not verified | no: not representative |

- HTCondor assigns a slot's GPUs to one job (`AssignedGPUs`). Whether the starter **hides the other devices**
  and whether a **non-HTCondor process can still open the assigned card** is the open question; on deepthought2
  it could.

### (b) An equivalently verified exclusive reservation (what the Coordinator would put to the owner)

**Ada facts, read-only, 13:57:01Z** (`ada_device_facts.txt`):
- All eight cards are `NVIDIA RTX 6000 Ada Generation`, driver 545.23.08, compute mode `Default`.
- **Every device node is world-writable:** `/dev/nvidia0`–`7`, `nvidiactl`, `nvidia-uvm` are
  `crw-rw-rw- root root`.
- **The driver manages the nodes itself:** `/proc/driver/nvidia/params` has `ModifyDeviceFiles: 1`,
  `DeviceFileUID: 0`, `DeviceFileGID: 0`, `DeviceFileMode: 438` (= 0666). With `ModifyDeviceFiles = 1`, the
  setuid `nvidia-modprobe` that any user's CUDA start may call re-creates or re-modes the nodes to those values. A
  manual `chmod` of one node would therefore not hold. A udev rule `71-nvidia.rules` is also present.
- **Index ≠ minor number.** The bound card of 1b/2b (index 6, `GPU-3b36edea…`, PCI C1:00.0) is
  `/dev/nvidia5`; index 5 (`GPU-5357dc5f…`) is `/dev/nvidia7`; index 4 is `/dev/nvidia6`; index 7 is
  `/dev/nvidia4`. Any device-level binding must use the minor number from `nvidia-smi -q`, never the index.
- `nvidia-cuda-mps-control` is installed. No `nvidia-persistenced` process is running.

Options, each needing an Ada administrator (root); Compute contacts no one:
1. **Device-node restriction for the whole interval.** For the bound card only, `/dev/nvidia<minor>` is made
   openable by our uid alone. This must happen while the card has no process and no context, and it must hold from
   before the entry probe until after our hand-back and the post-release idle probe. Afterwards the node is
   restored. It blocks every non-root user without changing the compute mode, so **our two services (proposer and
   sidecar) can still share the card**.
   **But on Ada today it is not enforceable by `chmod` alone**, because `ModifyDeviceFiles = 1` lets the driver
   restore 0666. It would need the administrator to load the driver with `NVreg_ModifyDeviceFiles=0` (a module
   reload: every card on Ada idle, so other users' work is interrupted; not something to ask lightly), or to keep
   the 0666 nodes and enforce the restriction for other users' sessions with a cgroup device rule (`c 195:<minor>`
   denied), which needs a per-session or system-wide policy. Either way the owner and the administrator decide.
   The request must name the window (start and end), the bound UUID **and minor number**, and confirm that no
   other user process runs as root.
2. **`EXCLUSIVE_PROCESS` compute mode** (`nvidia-smi -i <UUID> -c EXCLUSIVE_PROCESS`, root). It admits **one**
   process context per card. Our design runs **two** services on one card, so this mode would block our own
   sidecar unless both run under an MPS server. MPS changes the execution path and the timing basis
   (Science), and the mode still leaves the card open between our processes (hand-back). **Not equivalent on
   its own.**
3. **A scheduler on Ada** (none exists): not available.

Compute verifies, read-only, for any granted reservation: the device-node owner, group and mode on the bound
minor (and that other minors are unchanged); no other user's process or context on the card at entry; the
continuous occupancy monitor (182da5b23, after Local's re-check) over the whole interval; the post-release idle
probe; and the restoration after hand-back. The whole-card drain, release, settlement and idle criteria stay
binding.

### (c) Bindings to revalidate per candidate

| Binding | Ada + device-node reservation | TOpAS A100 via HTCondor (if (a) shows enforced hiding) |
|---|---|---|
| Hardware | unchanged (bound UUID among cards 4–7, RTX 6000 Ada, SM89) if the card is one of the validated candidates | **changes**: A100 SM80; the 8h interchangeability evidence and every Ada-card binding are void; needs Science |
| Driver / CUDA | unchanged (545.23.08 / 12.3) | changes (survey read 580.173.02 on the TOpAS V100S node; the A100 nodes' driver is query 5 of (a)) |
| Runtime image and sidecar | unchanged (sidecar runtime from the A100 timing image freeze, built on Ada) | image `@49dd9900` runs natively; the Ada-built runtime and its digests do not apply |
| Busy probe | unchanged; plus a device-node check | must run inside the job against `AssignedGPUs`; whole-card probe of the physical node needs the starter's view |
| cgroup delegation | unchanged (lane scope under our user manager) | **changes**: HTCondor's job cgroup, not ours; F3 (lane cgroup) proof does not carry over |
| Containment paths | unchanged | in_job and external paths must be re-proved under the starter (the external path's host-side pieces, lane cgroup and host watchdog, are not ours inside an HTCondor job) |
| 1b evidence carry-over | carries (same card set, same chain) if the reservation does not change the code path | does not carry |
| R / T timing | unchanged (T 95 / R 120); add the reservation's set-up and restore outside the billed interval | re-derive; HTCondor start-up and hand-back add time |

### (d) Conclusion

- **No route has verified full-duration exclusivity today.** Ada: compute mode Default, no scheduler, other users
  active. deepthought2: excluded (§4A) and not exclusive against local users. TOpAS A100: slot-level assignment
  only; device hiding and local use unverified, and different hardware. Others are not representative.
- **No shared fallback is proposed.** 3b–6b stay held; `proof-02c-t95-external` waits for verified isolation.
- The only candidate that keeps every §4F binding is option (b)1 on Ada. On Ada today it needs an administrator
  change beyond a `chmod` (the driver's `ModifyDeviceFiles = 1`; a module reload or a cgroup device policy).
  That disturbs other users, so it is for the owner and the administrator, not for Compute. The HTCondor facts of
  (a) still need the submit-host route.

## Housekeeping and next

- Zero new local branches and zero worktrees; published from the fetched origin/coord/compute tip through a
  private index. Worker home unchanged.
- **Next:** Coordinator runs (or routes) the (a) queries and decides the route with Science and Local; owner for an
  administrator reservation. Local re-checks 182da5b23 (add. 119). Compute stays off the GPU.
