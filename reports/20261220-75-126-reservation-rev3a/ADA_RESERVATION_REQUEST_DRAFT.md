# DRAFT rev 3a · Ada GPU reservation request (for the owner to send; NOT sent; HELD)

**Rev 3a** (compute/20261219-75 add. 126, 20 Dec 2026) is rev 3 (`coord/compute` e53fee134, sha256 `48e3ec6b…`) with
**only the W1 table amended**, as Science ruling `20261220-4f-ada-reservation-draft-r3` specifies:
- six serial hourly slots, with a fresh in-job proof first;
- the amended table needs written administrator confirmation;
- W2 is unchanged.

The W1 variant applies **only if the owner authorizes the additional proof**. The diff to rev 3 is
`rev3_to_rev3a.diff`. Everything below the W1 section is rev 3's text, apart from the two marked lines in the owner
and Coordinator sections.

Prepared by Compute (compute/20261219-75 add. 124 item 2, 20 Dec 2026). Rev 2 was add. 122 (coord/compute a0032c72c), rev 1 add. 121 (f573782de).
- **Rev 3** applies the Science ruling `20261220-4f-ada-reservation-draft-r2` (REVISE; `B4F_ADA_RESERVATION_DRAFT_R2_SCIENCE_RULING.md`): the expiry text verbatim, per-proof checks, per-window written hand-back and restoration evidence, and "missed deadline = no start; redating grants no retry".
- **Held.** Under B4F-SHARE-1 and the Science timing-sensitivity ruling (add. 124), route B is kept for timing-sensitive operations, which today means all remaining ones. The request stays held until the Coordinator puts it to the owner.
- **Compute has contacted no one.** The owner decides whether, when and how to send it.
- Nothing in it is a commitment until the administrator has confirmed the dates, the enforcement and the charges in writing (§2, §3, §5).
- The changes are listed at the end.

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
| **W1** | Tue 22 Dec 2026 **07:30:00Z** | 08:00:00Z → 14:00:00Z, **six serial hourly slots** (table below) | **14:30:00Z** | 7 h 00 min (25,200 s) | a fresh in-job proof (R 120 s), then proof 2c (R 120 s), then 3b–6b serial (R 364, 364, 526, 526 s); total R **2,020 s** |
| **W2** | Wed 23 Dec 2026 **05:30:00Z** | path 1 t0 ≤ 06:00:00Z, R end ≤ 14:30:04Z; **path 2 t0 ≤ 15:45:00Z**, R end ≤ Thu 24 Dec 00:15:04Z; idle check and written hand-back ≤ 00:50:00Z | Thu 24 Dec **01:20:00Z** | 19 h 50 min (71,400 s) | long pair, serial: per path F = t0 + 30,583 s, R = 30,604 s |

- **Please confirm the exact dates before anything is committed.** If you cannot meet these dates, propose
  revised ones. We then re-date both windows with the same internal timings and send the revised table back for
  your written confirmation. A window is never moved without that confirmation.
- **A missed deadline means no start, and redating grants no retry.** A proof whose latest start time inside a
  window has passed does not start. A new dated window only moves a proof that has not started. It never gives a
  second attempt to a proof that has started, failed or been stopped.
- **W1 detail (rev 3a).** The use span is 6 h for six proofs, in **six serial hourly slots** with **no spare hour**:

  | Slot (UTC) | Proof | R | Latest start t0 (proposed: slot end − R − 15 min) |
  |---|---|---|---|
  | 08:00–09:00 | fresh in-job proof (new unique ID, T 95 / R 120) | 120 s | 08:43:00Z |
  | 09:00–10:00 | 2c, external alone (T 95 / R 120); only after a verified PASS of the fresh proof | 120 s | 09:43:00Z |
  | 10:00–11:00 | 3b, in-job (T 339) | 364 s | 10:38:56Z |
  | 11:00–12:00 | 4b, external (T 339) | 364 s | 11:38:56Z |
  | 12:00–13:00 | 5b, in-job (T 501) | 526 s | 12:36:14Z |
  | 13:00–14:00 | 6b, external (T 501) | 526 s | 13:36:14Z |

  - 3b–6b remain subject to their existing holds. A held proof does not start, and its slot is not reused.
  - Each slot covers, with each Ada contact ≥ 5 min apart and the settlement and cleanup margins kept:
    - the per-proof read-only checks (§4 items 1–4);
    - the receipt, the job and settlement;
    - the evidence read and the post-release idle check (§4 item 5).
  - The R values inside W1 sum to **2,020 s**.
  - **A missed deadline means no start, and redating grants no retry.** A proof whose latest start has passed does
    not start in W1. A later proof does not move into an earlier slot.
  - **This amended table needs your written confirmation** before W1 is committed. It replaces the five-proof
    table of rev 3.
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

The authorized workload also includes **our own read-only checks of §4**: the identity read, the occupancy probe,
the continuous occupancy monitor and the post-release idle check. They query the card through `nvidia-smi`/NVML,
which opens the device node, so from an ordinary login session your policy would refuse them. They run as separate
short processes, or for the monitor one long-lived process, inside the authorized cgroup or slice, but **outside
the job's own process tree**, so that ending the job never ends them. They create no GPU context and hold no memory
on the card.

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
  At that point the following applies (text as required by the reviewer, verbatim):

  > At the two-hour delayed hand-back deadline, unresolved release or occupancy passes to documented administrator
  > incident custody under pre-agreed, bounded charging terms. Elapsed time alone never permits restoration or
  > reassignment. Require confirmed safe clearance and written hand-back before restoration. Confirm all
  > contingency charges and their payer before commitment. Record policy deployment and denial evidence before
  > entry and removal evidence after restoration.

  Please state the incident-custody procedure and its bounded charging terms with your date confirmation (§5). We
  record any such custody as an incident on our side, and the timing of any affected run is invalid.
- **Failure on your side.** If the restriction is lost or cannot be verified during a window, please tell us at
  once. We stop useful work, keep the evidence, and treat the window as failed. There is no replay without a new
  dated window.

**3.5 Restoration (documented, per window).** Only after our written hand-back for that window and confirmed safe
clearance, you remove the restriction and tell us in writing exactly what was restored: which device rules were
removed from which cgroups or slices, and any node state returned to `root root 0666`. We then verify it read-only
(§4.7). Each window (W1, W2) has its own written hand-back and its own restoration statement and evidence.

### 4 · What we verify ourselves, read-only (dated evidence kept for each)

**Before each proof** (each of 2c, 3b, 4b, 5b, 6b in W1 and each long path in W2), dated:
1. **Identity.** The reserved card's UUID, PCI address and minor are unchanged. Sources: `nvidia-smi -q` and
   `/proc/driver/nvidia/gpus/0000:a1:00.0/information`, plus the node's major:minor. Our launcher also refuses any
   card whose UUID, PCI address, minor or actual worker binding is not the reservation's (STOP, no substitution).
2. **Effective exclusion on 195:7.** The device policy as far as we can read it from our side, compared with your
   dated policy and denial evidence.
3. **Other cards unchanged.** UUID, PCI address, minor, mode bits and compute mode of the other seven, compared
   with the 14:05:05Z baseline.
4. **Clean occupancy.** Occupancy is zero on the reserved card: no process, context or memory above the idle
   baseline, by our pinned whole-card probe. The continuous privacy-preserving occupancy monitor runs over the
   whole proof. It records counts only, never other users' names or commands.

**After each proof**, dated:

5. **Post-release idle evidence.** Our post-release whole-card idle check on the reserved card.

**Per window:**

6. **Written hand-back.** Our written hand-back after the last proof of the window, or after a failure or a missed
   start (§2, §3.4).
7. **Restoration evidence.** After your restoration, the node and policy state equal the baseline, dated and kept
   with your restoration statement.

Every check leaves one dated evidence file (raw capture SHA-256, redacted copy) in our reports.

### 5 · Charges (please confirm before anything is committed)

**Please confirm all charges for the reservation and who pays them before any window is committed.** That covers
reserved time, unused reserved time, the setup and cleanup margins, **and every contingency charge** (the delayed
hand-back period and any administrator incident custody under §3.4). Without that confirmation we do not commit.

---

## For the owner (not for the administrator)

- **Our internal ledger** charges only the card-seconds from our job's marker to its confirmed release
  (`b4f-engineering-ledger.json`, "summed actual card-seconds"). The planned proofs consume **63,108 of the
  63,198.746 GPU-s** left in the proof increment, leaving **90.746 GPU-s**. **The internal ledger does not settle
  site billing.**
- **(rev 3a)** With the fresh in-job proof (R 120), planned R becomes **63,228 GPU-s** against 63,198.746 GPU-s.
  That needs owner authority for **at least 29.254 GPU-s more, plus applicable overhead**, before commitment.
- **If the site charges the reserved windows in full**, W1 + W2 = 25,200 + 71,400 = **96,600 GPU-s**. That
  **exceeds the remaining allowance by 33,401.254 GPU-s**. A cap increase would go to the owner before any
  commitment. Compute does not assume one.
- Site billing is unknown to Compute: Ada has no scheduler or accounting that Compute can see.

## Conditions on our side before W1 (for the Coordinator; not for the administrator)

- **Admission guard (Science item 6).** Compute add. 122 B delivers the code (21dfb92d8). **Local ACCEPT (code,
  inactive), `coord/local` 22ad4eeb4 (-75 add. 125)**, with launch conditions:
  - **L1:** the real readers are run once on Ada, read-only, before `proof-2c.txt`;
  - **R1:** the 2c template carries `reservation` = {path, sha256} of the record in force;
  - **R2:** the record's `not_after` covers the post-release idle check and the written hand-back.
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
- **Local (r2 ruling, Local paragraph).** Before reliance, Local verifies all of the following:
  - continuous privacy-preserving whole-card monitoring;
  - separate positive ownership reconciliation across process start identities, cgroups, descendants, contexts and
    memory;
  - that monitoring never assists containment;
  - stop rules for foreign or unresolved occupancy and for material monitoring gaps;
  - owned-only cleanup;
  - preserved incident evidence and debit;
  - invalidated affected timing;
  - symmetric missing-pair treatment;
  - the guard's matching and mismatch paths (done: 22ad4eeb4).
- **(rev 3a) Fresh in-job proof required** (Science r3 ruling, add. 126): carry-over is not established. Every
  pre-receipt prerequisite now applies **before the first new receipt**. See `PRE_RECEIPT_PREREQUISITES.md`.
- **1b carry-over to index 5.** The matched comparison of 1b's pinned receipt and dependencies against the final
  guarded launch is `PORTABILITY_1B_VS_FINAL_GUARDED_LAUNCH.md` (add. 124 item 3).
  - **Result: not shown.** The code after admission, the guard's timing, the service bindings and the hardware
    match or differ only by design. The reservation cgroup, the monitor and any GPU run on index 5 cannot be shown
    before the final launch exists.
  - A fresh in-job proof answers the question only inside that launch: in W1, after the policy is verified and
    the launcher change is accepted, and before 2c. It would use W1's slack hour, and the W1 table would then be
    re-issued.

  The options:
  - **(i)** the owner authorizes a fresh in-job proof on index 5. That needs at least **29.254 GPU-s** more than the
    90.746 GPU-s headroom (R = 120).
  - **(ii)** Reserving index 6 (`GPU-3b36edea…`, PCI C1:00.0, `/dev/nvidia5`, 195:5) resolves only the physical
    transfer. It cannot cure an unverified implementation change (r2 ruling). The guard keeps first-idle order and
    STOPs on a mismatch.
- Preserved: the owner pause, the 2b FAIL/STOP, the consumed receipt and its evidence, §4A protection, zero
  retries. Only `proof-02c-t95-external` (T = 95, R = 120) has new authority. 3b–6b stay held. No shared fallback.

## Changes from rev 3 (Science ruling `20261220-4f-ada-reservation-draft-r3`, ACCEPT for owner consideration)

| Ruling point | Rev 3 | Rev 3a |
|---|---|---|
| W1 content | five proofs (2c, 3b–6b), ≤ 1 h each, last hour slack; R 1,900 s | **six serial hourly slots**: fresh in-job proof → 2c → 3b → 4b → 5b → 6b (3b–6b under their holds); **no spare hour**; R **2,020 s**; a proposed latest t0 per slot |
| Confirmation | dates confirmed in writing | the **amended table** needs written administrator confirmation |
| Deadlines | missed deadline = no start; redating grants no retry | kept and applied per slot |
| W2 | — | **unchanged** |
| Owner / Coordinator notes | — | planned R 63,228 GPU-s (≥ 29.254 GPU-s more plus overhead); all pre-receipt prerequisites before the first new receipt (`PRE_RECEIPT_PREREQUISITES.md`) |

## Changes from rev 2 (Science ruling `20261220-4f-ada-reservation-draft-r2`)

| Ruling point | Rev 2 | Rev 3 |
|---|---|---|
| Expiry | §3.4 let the administrator restore after the 2 h delayed-hand-back bound | §3.4 carries the reviewer's expiry text **verbatim**: administrator incident custody under pre-agreed bounded charging terms; elapsed time alone never permits restoration or reassignment; safe clearance and written hand-back before restoration; contingency charges and payer confirmed; deployment/denial evidence before entry and removal evidence after restoration. §5 now names contingency charges |
| Per-proof checks | §4 checked at the start and end of the use span | §4 items 1–4 (identity, effective exclusion, other cards, clean occupancy) **before each proof**; item 5 post-release idle **after each proof** |
| Per-window evidence | hand-back and restoration listed once | §3.5, §4 items 6–7: **written hand-back and restoration statement/evidence per window** |
| Deadlines | W2 "no start after 15:45:00Z" only | §2: **a missed deadline means no start; redating grants no retry** (applies to every proof) |
| Before `proof-2c.txt` | listed | kept; Local's r2 items, add. 125 L1/R1/R2, and the item 3 carry-over comparison (result: not shown) are added to the Coordinator conditions |
| Our read-only checks (found in item 3) | not addressed | §3.1: the authorized workload includes our §4 checks and the monitor (NVML opens 195:7), outside the job's process tree |
| Status | to Science | **HELD** under B4F-SHARE-1 and the add. 124 timing-sensitivity ruling (route B kept for sensitive operations = all remaining) |

## Changes from rev 1 (Science ruling items)

| Item | Rev 1 | Rev 2 |
|---|---|---|
| 1 Windows | W1, W2 and a W3 placeholder; production mentioned as a later W4 | **Two conditional windows only**; W3 indicative, production excluded; written date confirmation before commitment |
| 1 W2 transition | "≤ 75 min" between the proofs (4 s over the allowance) | **≤ 74 min 56 s** from the latest first settlement 14:30:04Z to the latest second start 15:45:00Z; a missed start means no start |
| 1 Holidays | Restoration could wait past W2's end | **Exception deleted**; bounded failure, expiry and delayed hand-back (§3.4) |
| 2 Scope | "Only the requesting uid" | **The identified reservation, account and authorized workload incl. its two services**; same-account unrelated jobs, sessions, containers, alternate paths and privileged workloads excluded; durable through node re-creation; administrator verifies before protected entry; no foreign handles after enforcement |
| 3 Evidence | Denial test "if they are willing" | **Dated policy and controlled-denial evidence required** (a matching existing record is enough); protection from before entry inspection through written hand-back, independent of our release or failure; restoration documented; **charges and payer confirmed before commitment** |
| 4 Per-use checks | §4 items 1–5 | Kept; **restoration evidence** added (§4.6); guard refusal noted in §4.1 |
