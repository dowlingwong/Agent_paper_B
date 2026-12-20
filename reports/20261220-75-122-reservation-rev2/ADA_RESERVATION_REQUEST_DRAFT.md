# DRAFT rev 2 · Ada GPU reservation request (for the owner to send; NOT sent)

Prepared by Compute (compute/20261219-75 add. 122, 20 Dec 2026). Rev 1 was add. 121 (coord/compute f573782de).
Rev 2 applies the Science ruling `20261220-4f-ada-reservation-draft` (REVISE), items 1–4 and 6. The changes are
listed at the end. **Compute has contacted no one.** The Coordinator puts this to Science and then to the owner. The
owner decides whether, when and how to send it. Nothing in it is a commitment until the administrator has confirmed
the dates, the enforcement and the charges in writing (§2, §3, §5).

---

## Request (text for the administrator)

We ask for an administrator-managed exclusive reservation of **one GPU on Ada** for **two conditional, dated
windows** (W1, W2). The card is reserved for **one identified reservation and its authorized workload**, not just
for our user account (§3). We do not ask for any change to the compute mode, to the other seven cards or to any
other user's work, and we will not touch any of it ourselves.

**Conditional** means that a window is committed only when all of these hold. If any is missing, that window does
not take place, and we ask for a new date instead.
- you have confirmed its exact dates in writing (the dates below are proposals);
- the enforcement of §3 is deployed and verified by you before our protected entry;
- the dated policy and denial evidence of §3.3 exist;
- all charges and the payer are confirmed (§5).

### 1 · The card (verified read-only on 20 Dec 2026, 14:05:05Z; device attributes re-read 14:14:02Z)

| Field | Value |
|---|---|
| nvidia-smi index | **5** |
| Full UUID | **`GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d`** |
| PCI bus address | **`00000000:A1:00.0`** (driver view `0000:a1:00.0`) |
| Device node | **`/dev/nvidia7`**, character device **major 195, minor 7** |
| Model / driver | NVIDIA RTX 6000 Ada Generation, open kernel module 545.23.08, compute mode Default, persistence mode Enabled |

**The index is not the minor number.** `nvidia-smi -q` ("Minor Number") and the driver's own
`/proc/driver/nvidia/gpus/0000:a1:00.0/information` ("Device Minor") both give minor **7** for this UUID. Any
device rule must name **195:7** (or the UUID / PCI address), never "GPU 5".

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

### 2 · The windows (exact UTC proposals; setup and cleanup margins are part of the reservation)

Each window runs in three stages:
- **Setup margin.** You apply the restriction and verify it. We verify it read-only.
- **Use.** Our work, serial, one job at a time on the card.
- **Cleanup margin.** The reservation still holds through our written hand-back. Then you restore, and we verify
  the restoration.

| Window | Setup from | Use | Cleanup until | Total | Content |
|---|---|---|---|---|---|
| **W1** | Tue 22 Dec 2026 **07:30:00Z** | 08:00:00Z → 14:00:00Z | **14:30:00Z** | 7 h 00 min (25,200 s) | proof 2c (R 120 s), then 3b–6b serial (R 364, 364, 526, 526 s) |
| **W2** | Wed 23 Dec 2026 **05:30:00Z** | path 1 t0 ≤ 06:00:00Z, R end ≤ 14:30:04Z; **path 2 t0 ≤ 15:45:00Z**, R end ≤ Thu 24 Dec 00:15:04Z; idle check and written hand-back ≤ 00:50:00Z | Thu 24 Dec **01:20:00Z** | 19 h 50 min (71,400 s) | long pair, serial: per path F = t0 + 30,583 s, R = 30,604 s |

- **Please confirm the exact dates before anything is committed.** If you cannot meet these dates, propose
  revised ones. We then re-date both windows with the same internal timings and send the revised table back for
  your written confirmation. A window is never moved without that confirmation.
- **W1 detail.** The use span is 6 h for 5 proofs, ≤ 1 h each. Each hour covers read-only entry checks, the receipt,
  the job, settlement, the evidence read and the post-release idle check, with each Ada contact ≥ 5 min apart. The
  last hour is slack for receipt latency. The R values inside W1 sum to 1,900 s.
- **W2 detail.** The two long proofs run strictly one after the other. **From the latest first settlement
  (14:30:04Z) to the latest second start (15:45:00Z) there are at most 74 min 56 s.** That interval holds the
  post-release idle check, the evidence read and the next receipt. **If path 2 has not started by 15:45:00Z, it does
  not start in W2.** The rest of the window is then handed back early in writing, and path 2 needs a new dated
  window. There is no automatic replay.
- **Later work (indicative only; not requested).** A later W3 for the 8h r3 stage would need about
  164,194 s ≈ 45.6 GPU-h on one card plus review pauses, not before 28 Dec 2026. It would come as a separate dated
  request after that stage is accepted. **The production campaign is excluded from this request.**
- **§4A is not touched.** §4A runs on the DeepThought hosts and their queue and storage. Nothing here uses them.
- **No holiday exception.** Every step of W1 and W2 falls inside the stated windows, including the restoration in
  the cleanup margin. The bounded arrangements in §3.4 govern a failure, an expiry or a delayed hand-back.

### 3 · The enforcement we ask for

**3.1 Scope of the exclusion.** For the whole of each window, setup and cleanup margins included, only the
identified reservation may open character device **195:7**. The identified reservation is our account plus the
authorized workload (`/dev/nvidia7`, UUID `GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d`, PCI 0000:a1:00.0).
The authorized workload is one job at a time, running as **one process tree with its two cooperating services**.
**Everything else is excluded**:
- other users;
- **unrelated jobs of our own account**;
- existing and future login and systemd sessions;
- containers;
- **alternate access paths** (any other node or path that resolves to 195:7);
- privileged or root-run workloads, apart from your own verification.

A rule by uid alone is therefore **not enough**. Please tell us how the authorized workload is identified, for
example a dedicated cgroup or slice that only our authorized launch enters. We will launch inside it.

**3.2 Enforcement form.**
- **Durable through node re-creation.** On Ada a plain `chmod`/`chown` of `/dev/nvidia7` does not hold.
  The driver runs with `NVreg_ModifyDeviceFiles=1` and `DeviceFileMode=0666`, so `nvidia-modprobe` re-creates or
  re-modes the node. We do not ask for `ModifyDeviceFiles=0`, because the module reload it needs would interrupt
  other users.
- **What we expect.** On Ada (cgroup v2, `cgroup2fs`) we expect a cgroup v2 device policy that:
  - denies `c 195:7 rwm` everywhere except the authorized workload's cgroup;
  - also applies to sessions and containers started during the window.

  This does not depend on the node's mode bits or path, so it survives node re-creation and covers alternate paths.
  Any other mechanism with the same scope and durability is equally acceptable.
- **Verified by you before our protected entry.** You confirm in writing that the restriction is deployed. **After
  enforcement, no foreign handle may remain open on 195:7**: no other process, context or memory on the card,
  including from sessions that were open before the rule. If any remains, the window does not start. We do not ask
  anyone's work to be stopped; we take a new date.
- **Kept unchanged:**
  - compute mode **Default** on every card. Our two services share the card: `EXCLUSIVE_PROCESS` would block the
    second one, and MPS would change our timing basis;
  - both of our services;
  - persistence mode;
  - every other card's nodes and settings.

**3.3 Evidence and protection (required, not optional).**
- **Dated deployed-policy evidence:** the exact rule or configuration, its scope (which cgroups, slices, runtimes
  and sessions), and the times it took effect and was removed.
- **Controlled-denial evidence:** one controlled denial test of your own, for example an open of 195:7 from outside
  the authorized workload that is refused. **An existing denial record that matches this rule and scope is enough.**
  We do not probe other users or test the restriction against anyone's work.
- **Protection period.** Protection runs from **before our entry inspection** through all of the following. It
  holds **independently of our job's own release or failure**:
  1. our job's termination;
  2. GPU drain by F + 15 s;
  3. confirmed release by F + 18 s;
  4. durable settlement within R;
  5. our post-release idle check;
  6. our **written hand-back**.

  Our release or failure never ends the reservation by itself.

**3.4 Bounded failure, expiry and delayed hand-back (no premature reassignment).**
- **Our failure.** If our job fails or we stop early, the reservation and its protection continue until our written
  hand-back. We hand back in writing within 60 min of the failure, after the drain, release, settlement and
  idle-check evidence is read. We then start nothing else in that window.
- **Expiry.** We start nothing after the use span ends. A window ends only by our written hand-back. The card is
  not reassigned before it.
- **Delayed hand-back.** If our written hand-back has not arrived by the cleanup end, the reservation stays in force
  for at most a further **2 h** (W1 until 16:30:00Z, W2 until Thu 24 Dec 03:20:00Z), still without reassignment.
  You may restore only after that bound. We record such a restoration as an incident on our side, and the timing
  of any affected run is invalid.
- **Failure on your side.** If the restriction is lost or cannot be verified during a window, please tell us at
  once. We stop useful work, keep the evidence, and treat the window as failed. There is no replay without a new
  dated window.

**3.5 Restoration (documented).** After our written hand-back and within the cleanup margin, you remove the
restriction and tell us in writing exactly what was restored: which device rules were removed from which cgroups or
slices, and any node state returned to `root root 0666`. We then verify it read-only (§4.6).

### 4 · What we verify ourselves, read-only, at every use (dated evidence kept for each)

At the start of the use span, and again at the end:
1. **Identity.** The reserved card's UUID, PCI address and minor are unchanged. Sources: `nvidia-smi -q` and
   `/proc/driver/nvidia/gpus/0000:a1:00.0/information`, plus the node's major:minor. Our launcher also refuses any
   card whose UUID, PCI address, minor or actual worker binding is not the reservation's (STOP, no substitution).
2. **Effective policy on 195:7.** The device policy as far as we can read it from our side, compared with your
   dated policy and denial evidence.
3. **Other cards unchanged.** UUID, PCI address, minor, mode bits and compute mode of the other seven, compared
   with the 14:05:05Z baseline.
4. **Clean entry.** Occupancy is zero on the reserved card: no process, context or memory above the idle
   baseline. We check this with our pinned whole-card probe before our first job. The continuous
   privacy-preserving occupancy monitor runs over the whole use span. It records counts only, never other users'
   names or commands.
5. **Hand-back.** Our post-release idle check, then our written hand-back.
6. **Restoration evidence.** After your restoration, the node and policy state equal the baseline, dated and kept
   with your restoration statement.

Every use leaves one dated evidence file (raw capture SHA-256, redacted copy) in our reports.

### 5 · Charges (please confirm before anything is committed)

**Please confirm all charges for the reservation and who pays them before any window is committed.** That covers
reserved time, unused reserved time and the setup and cleanup margins. Without that confirmation we do not commit.

---

## For the owner (not for the administrator)

- **Our internal ledger** charges only the card-seconds from our job's marker to its confirmed release
  (`b4f-engineering-ledger.json`, "summed actual card-seconds"). The planned proofs consume **63,108 of the
  63,198.746 GPU-s** left in the proof increment, leaving **90.746 GPU-s**. **The internal ledger does not settle
  site billing.**
- **If the site charges the reserved windows in full**, W1 + W2 = 25,200 + 71,400 = **96,600 GPU-s**. That
  **exceeds the remaining allowance by 33,401.254 GPU-s**. A cap increase would go to the owner before any
  commitment. Compute does not assume one.
- Site billing is unknown to Compute: Ada has no scheduler or accounting that Compute can see.

## Conditions on our side before W1 (for the Coordinator; not for the administrator)

- **Admission guard (Science item 6).** Compute add. 122 B delivers the code; it is inactive until Local accepts.
  The binder keeps its first-idle order 5 → 6 → 7 → 4. Before use, the launch path requires:
  - the selected UUID = the active reservation's UUID;
  - matching PCI address and device minor, read fresh from three sources plus the device node;
  - the actual worker binding: the wrapper's `CUDA_VISIBLE_DEVICES`, each service's environment, and NVML showing
    every service pid on the reserved card only.

  A missing, stale or mismatched identity is a STOP with no substitution. Local verifies the guard before any
  receipt is issued.
- **Launch inside the authorized workload's cgroup (§3.1).** Today our runner starts the job with
  `systemd-run --user --scope`. If the administrator names a dedicated cgroup or slice, the runner must enter it,
  which is a launcher change. That change goes to Local before 2c.
- **Before `proof-2c.txt` (Science item 4).** All of the following are verified:
  - the deployed exclusion (evidence §3.3);
  - the expiry and failure arrangements (§3.4);
  - our per-use checks (§4);
  - the reconciliation of jobs, intents, leases, receipts and spend.
- **1b carry-over to index 5.** Compute add. 122 C compares cards 5 and 6 for the 1b portability question; see that
  report. If Science does not accept it, there are two alternatives:
  - reserve index 6 (`GPU-3b36edea…`, PCI C1:00.0, `/dev/nvidia5`, 195:5) under the same terms, with the guard's
    reservation record naming it. Reserving 6 cannot justify skipping an idle 5: the guard then STOPs whenever the
    binder selects 5;
  - the owner authorizes a fresh in-job proof on index 5.
- Preserved: the owner pause, the 2b FAIL/STOP, the consumed receipt and its evidence, §4A protection, zero
  retries. Only `proof-02c-t95-external` (T = 95, R = 120) has new authority. 3b–6b stay held. No shared fallback.

## Changes from rev 1 (Science ruling items)

| Item | Rev 1 | Rev 2 |
|---|---|---|
| 1 Windows | W1, W2 and a W3 placeholder; production mentioned as a later W4 | **Two conditional windows only**; W3 indicative, production excluded; written date confirmation before commitment |
| 1 W2 transition | "≤ 75 min" between the proofs (4 s over the allowance) | **≤ 74 min 56 s** from the latest first settlement 14:30:04Z to the latest second start 15:45:00Z; a missed start means no start |
| 1 Holidays | Restoration could wait past W2's end | **Exception deleted**; bounded failure, expiry and delayed hand-back (§3.4) |
| 2 Scope | "Only the requesting uid" | **The identified reservation, account and authorized workload incl. its two services**; same-account unrelated jobs, sessions, containers, alternate paths and privileged workloads excluded; durable through node re-creation; administrator verifies before protected entry; no foreign handles after enforcement |
| 3 Evidence | Denial test "if they are willing" | **Dated policy and controlled-denial evidence required** (a matching existing record is enough); protection from before entry inspection through written hand-back, independent of our release or failure; restoration documented; **charges and payer confirmed before commitment** |
| 4 Per-use checks | §4 items 1–5 | Kept; **restoration evidence** added (§4.6); guard refusal noted in §4.1 |
