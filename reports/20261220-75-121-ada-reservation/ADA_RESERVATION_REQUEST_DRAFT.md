# DRAFT · Ada GPU reservation request (for the owner to send; NOT sent)

Prepared by Compute (compute/20261219-75 add. 121, 20 Dec 2026) under the Science isolation-route ruling
`20261220-4f-isolation-route` (ACCEPT, route B preferred). **Compute has contacted no one.** The Coordinator puts this
to the owner, and the owner decides whether, when and how to send it. Times below are proposals in exact UTC. If the
administrator cannot meet the first dates, shift all windows by the same offset and keep the order.

---

## Request (text for the administrator)

We ask for an administrator-managed exclusive reservation of **one GPU on Ada** for one user account (ours),
for three dated windows. Inside each window no other user, session, container or privileged workload may open the
card. Outside the windows nothing changes. We do not ask for any change to the compute mode, the driver
configuration of the other seven cards, or any other user's work, and we will not touch any of it ourselves.

### 1 · The card (verified read-only on 20 Dec 2026, 14:05:05Z)

| Field | Value |
|---|---|
| nvidia-smi index | **5** (position 1 of our frozen order 5 → 6 → 7 → 4) |
| Full UUID | **`GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d`** |
| PCI bus address | **`00000000:A1:00.0`** (driver view `0000:a1:00.0`) |
| Device node | **`/dev/nvidia7`**, character device **major 195, minor 7** |
| Model / driver | NVIDIA RTX 6000 Ada Generation, open kernel module 545.23.08, compute mode Default, persistence mode Enabled |

**The index is not the minor number.** `nvidia-smi -q` ("Minor Number") and the driver's own
`/proc/driver/nvidia/gpus/0000:a1:00.0/information` ("Device Minor") both give minor **7** for this UUID. Any
device rule must name **195:7** (or the UUID / PCI address), never "GPU 5". For the record: index 6 (the card our
earlier proofs used) is `/dev/nvidia5`.

The other seven cards were unchanged between the two read-only checks (13:57:01Z and 14:05:05Z): same UUID,
PCI address and minor for every index, all Default compute mode, driver 545.23.08, every `/dev/nvidia*` node
`crw-rw-rw- root root`, driver parameters `ModifyDeviceFiles: 1`, `DeviceFileUID: 0`, `DeviceFileGID: 0`,
`DeviceFileMode: 438` (0666).

| index | UUID | PCI | /dev minor |
|---|---|---|---|
| 0 | GPU-9be33fd1-8eeb-497d-772a-87362d6720be | 01:00.0 | 2 |
| 1 | GPU-aa340032-6f94-9783-8f3d-50a15da47a6f | 21:00.0 | 3 |
| 2 | GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154 | 41:00.0 | 1 |
| 3 | GPU-5d61f1bc-1a65-f322-6feb-3aeaf6051f94 | 61:00.0 | 0 |
| 4 | GPU-379470db-a02e-893a-57a0-71b119173890 | 81:00.0 | 6 |
| **5** | **GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d** | **A1:00.0** | **7** |
| 6 | GPU-3b36edea-1a09-a37e-aa42-8277c7319e77 | C1:00.0 | 5 |
| 7 | GPU-3719bd35-06de-4674-7c7a-e56136fed589 | E1:00.0 | 4 |

### 2 · The windows (exact UTC; setup and cleanup margins are part of the reservation)

Each window = **setup margin** (administrator applies the restriction; we verify it read-only) → **use** (our
work, serial, one job at a time on the card) → **cleanup margin** (our post-release idle check is inside the use
span; the reservation still holds through hand-back; then the administrator restores; we verify the restoration).

| Window | Setup from | Use | Cleanup until | Total | Content |
|---|---|---|---|---|---|
| **W1** | Tue 22 Dec 2026 **07:30:00Z** | 08:00:00Z → 14:00:00Z | **14:30:00Z** | 7 h 00 min (25,200 s) | proof 2c (R 120 s), then 3b–6b serial (R 364, 364, 526, 526 s) |
| **W2** | Wed 23 Dec 2026 **05:30:00Z** | path 1 t0 ≤ 06:00:00Z, R end ≤ 14:30:04Z; path 2 t0 ≤ 15:45:00Z, R end ≤ Thu 24 Dec 00:15:04Z; idle check and hand-back ≤ 00:50:00Z | Thu 24 Dec **01:20:00Z** | 19 h 50 min (71,400 s) | long pair, serial: per path F = t0 + 30,583 s, R = 30,604 s |
| **W3** | placeholder, not before Mon 28 Dec 2026 08:00:00Z | ≥ 45 h 36 min 34 s on the card, plus review pauses | — | placeholder 96 h (to be fixed in a later dated request) | the 8h r3 stage (see below) |

- **W1 detail.** Use span 6 h for 5 proofs (≤ 1 h per proof: read-only entry checks, receipt, the job, settlement,
  evidence read, post-release idle check, each Ada contact ≥ 5 min apart) plus 1 h of slack for receipt latency.
  Sum of R inside W1: 1,900 s.
- **W2 detail.** The two long proofs run strictly one after the other. Between them: post-release idle check,
  evidence read and the next receipt (≤ 75 min). If path 2 cannot start by 15:45:00Z, it does not start in W2;
  the window is handed back early and path 2 waits for a new dated window (no automatic replay).
- **W3 detail (placeholder; length from the 8h r3 plan, `reports/20261220-75-81-8h-r3/8h-r3.md` §7 and the
  Science stage-conditions ruling).** The ordered reservations total **154,394 s** (364, 364, 526, 30,604, 120,
  then 4 × 30,604) and calibration **9,800 s**: **164,194 s = 45.609444 GPU-h on one card**, serial, with the
  rehearsal-release, order-zero and blinded four-campaign checkpoints between them. The two refit liabilities
  (2 × 3,600 s) are separate. W3 is dated only after the stage ACCEPT and PLAN row exist; 96 h is a placeholder
  to show the order of magnitude, not a request yet.
- **Production campaign (not requested now).** The production balance is a separate **260 GPU-h**, sized only at the
  sample-size freeze (`m = min(52, floor(260 / (30.8 c)))`, N = 7m). On one card that is at most about 260 h
  (≈ 10.8 days) of wall time. It would need its own dated request (W4) after N is published.
- **§4A is not touched.** §4A runs on the DeepThought hosts (HTCondor, the deepthought2 L40S pair and the
  `/work/dwong` relay). Nothing in this request uses those hosts, their storage or their queue, and Compute's Ada
  route never queries §4A. W1 starts after the §4A relay's estimated closure (~21 Dec evening), so no review
  attention is shared either.
- **Holidays.** 24–27 Dec are avoided for any window that needs administrator action at its start or end, except
  that W2's end (Thu 24 Dec 01:20Z) needs only the restoration step; if the administrator prefers, the restoration
  may wait until their next working hours, as long as our work has stopped at 00:50:00Z.

### 3 · The enforcement we ask for

1. **Wording.** *"For the whole of each window, including the setup and cleanup margins, only the requesting uid may
   open the character device 195:7 (`/dev/nvidia7`, UUID `GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d`, PCI
   0000:a1:00.0). The restriction applies to every other uid, every login and systemd session, every container
   and every privileged or root-run workload except the administrator's own verification, and it must survive the
   re-creation of the device node."* Two forms are acceptable:
   - **(a) a durable device-node restriction** that the driver cannot undo. On Ada a plain `chmod`/`chown` of
     `/dev/nvidia7` is **not enough**: the driver runs with `NVreg_ModifyDeviceFiles=1` and
     `DeviceFileMode=0666`, so `nvidia-modprobe` (setuid, run by any user's CUDA start) re-creates or re-modes the
     node. Making (a) hold would need `ModifyDeviceFiles=0` (a module reload with every card idle), which interrupts
     other users; **we do not ask for that** unless the administrator sees a way without disruption.
   - **(b) a comprehensive cgroup v2 device denial** (`c 195:7 rwm` denied) applied to every other user's slice,
     every session and every container runtime, including ones started during the window (Ada uses cgroup v2,
     `cgroup2fs`). Because it does not depend on the node's mode bits, it survives node re-creation.
   - **Kept unchanged:** compute mode **Default** on every card (we run two cooperating services on the one card;
     `EXCLUSIVE_PROCESS` would block our second service and MPS would change our timing basis), both of our
     services, persistence mode, and every other card's nodes and settings.
2. **Before each window.** At the start of the setup margin there are **no foreign handles** on 195:7: no other
   user's process, compute context or memory on the card. If there are, the window does not start (we do not ask
   anyone's work to be stopped; we take a new date).
3. **Hand-back.** The outer reservation stays in force **independently of our own release**, until our
   post-release idle check has been read (end of the use span) and we confirm hand-back in writing. It must also
   prevent the card from being reassigned early, even if our job releases it or fails.
4. **Restoration.** After hand-back, within the cleanup margin, the administrator removes the restriction and
   tells us what was restored (for (b): which device rules were removed from which slices; for (a): the node's
   owner, group and mode restored to `root root 0666`). We then verify it read-only.
5. **Evidence from the administrator (scoped).** The exact rule or configuration applied, its scope (which slices,
   runtimes and sessions), the time it took effect and was removed, and, if they are willing, **one controlled
   denial test of their own** (for example, a test account that tries to open 195:7 and is refused). We do not probe
   other users or test the restriction against anyone's work.

### 4 · What we verify ourselves, read-only, at every use (dated evidence kept for each)

At the start of the use span, and again at the end:
1. **Identity.** UUID, PCI address and minor of the reserved card are unchanged (`nvidia-smi -q` and
   `/proc/driver/nvidia/gpus/0000:a1:00.0/information`).
2. **Effective policy on 195:7.** For (a): owner, group and mode of `/dev/nvidia7` and the driver parameters. For (b):
   the device rule as it can be read from our side, plus the administrator's scoped statement and their denial
   test record.
3. **Other cards unchanged.** UUID, PCI, minor, mode bits and compute mode of the other seven, compared with the
   14:05:05Z baseline.
4. **Clean entry.** Occupancy zero on the reserved card (no process, context or memory above the idle baseline),
   through our pinned whole-card probe, before our first job. The continuous privacy-preserving occupancy monitor
   runs over the whole use span (it records counts only, never other users' names or commands).
5. **Hand-back and restoration.** Our post-release idle check, then, after the administrator's restoration, the
   node and policy state equal to the baseline.

Every use leaves one dated evidence file (raw capture SHA-256, redacted copy) in our reports.

### 5 · Budget note (for the owner)

- **Our ledger charges only the card-seconds from our job's marker to its confirmed release**
  (`b4f-engineering-ledger.json`, unit "summed actual card-seconds"). **Reserved-but-unused time is not charged under
  the current ledger rule and does not count against the 64.062778 GPU-h cap.** The ledger needs no new line
  for a reservation.
- **If the owner or the site instead counted reserved hours as GPU time**, the windows would not fit:
  W1 25,200 s + W2 71,400 s = **96,600 GPU-s**, against **63,198.746 GPU-s** left in the proof increment and a
  headroom of **90.746 GPU-s**. That would need a cap decision first. W3 (96 h placeholder = 345,600 s) would
  likewise exceed the stage's unspent quote of 45.609445 GPU-h.
- **Site billing is unknown to Compute.** Ada has no scheduler or accounting that Compute can see. The owner should
  ask the administrator whether the reservation itself is billed, and to whom.

### 6 · Conditions on our side before W1 (for the Coordinator; not for the administrator)

- **Binder and reserved card.** Our first-entry rule picks the first fully idle card in the frozen order
  5 → 6 → 7 → 4. Card 5 is position 1, so with the reservation it is chosen when idle. But if card 5 were busy at
  entry despite the reservation, the unmodified rule would move on to card 6, which is **not** reserved. The receipt
  (or a one-line admission condition) must therefore refuse any card other than the reserved UUID: a mismatch is a
  STOP, never a substitution. Local should confirm this before `proof-2c.txt` is issued.
- **1b carry-over.** 1b and 2b ran on index 6 (`GPU-3b36edea…`, `/dev/nvidia5`). If Science counts the card UUID as
  a "relevant binding" for carrying 1b forward, the alternative is to reserve index 6 instead (identity verified in
  the same check). In that case the binder condition above applies even more strongly, because card 5 comes first.
- Proof-2c receipt only after the reservation is verified in force (Science common gate); 3b–6b stay held until then;
  no shared fallback.
