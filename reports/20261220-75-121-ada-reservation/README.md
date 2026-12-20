# compute/20261219-75 add. 121 · Ada reservation request drafted for the owner; card identity verified anew, read-only

for: coordinator (to put the draft to the owner; Local for the binder condition in §6 of the draft)

- **Task.** compute/20261219-75 add. 121 (15:02 CET), card from origin/coord/coordinator 6ddc78b1e; ruling
  `reports/20261219-sci-packets/B4F_ISOLATION_ROUTE_SCIENCE_RULING.md` (route B preferred). Based on
  origin/coord/compute 6506c1bad.
- **GPU: none. No submission, lease, receipt use or journal intent. Nobody was contacted.** One read-only Ada
  contact (14:05:05Z) through the authorized transport, 480 s after the previous one (guard checked and stamped).
  Round link = health link = the round's connection id; health issues none.
- **Deliverable:** `ADA_RESERVATION_REQUEST_DRAFT.md` (for the owner to send; not sent).

## Card chosen and verified

- Frozen order 5 → 6 → 7 → 4 (`8h-r3.md` §3) → **index 5**: `GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d`,
  PCI `00000000:A1:00.0`, **`/dev/nvidia7` (195:7)**, RTX 6000 Ada, 545.23.08 open kernel module, Default,
  persistence Enabled.
- Minor verified from **two independent sources**: `nvidia-smi -q` "Minor Number" and the driver's
  `/proc/driver/nvidia/gpus/<pci>/information` "Device Minor". Both agree for all eight cards.
- **All eight cards are unchanged** against 13:57:01Z (`20261220-75-120-isolation-and-ledger/ada_device_facts.txt`):
  same UUID, PCI and minor per index; nodes all `crw-rw-rw- root root`; `ModifyDeviceFiles 1`, mode 438.
  The index ≠ minor mapping is confirmed again (6 → nvidia5, 5 → nvidia7, 4 → nvidia6, 7 → nvidia4).
- New facts: persistence mode Enabled on every card; cgroup v2 (`cgroup2fs`). This matters for option (b) of the request.
- Nothing about other users was read: no process list, no occupancy, no names.
- Evidence: `ada_identity.txt` (the capture with the remote host-name token removed from line 1; full capture SHA-256
  `4e1b4f257b588ea9a2d7dacebbd189513d31cc76be4fee2e2310eb9797b7e6dc`), `identity_probe.sh` (the exact read-only commands).

## What the draft contains (card items 1–5)

1. The card, its UUID/PCI/minor, and the other seven unchanged (table).
2. Exact UTC windows with setup and cleanup margins:
   - **W1** Tue 22 Dec 07:30Z–14:30Z (7 h): 2c, then 3b–6b serial;
   - **W2** Wed 23 Dec 05:30Z – Thu 24 Dec 01:20Z (19 h 50 min): the long pair serial, F = t0 + 30,583 and
     R = 30,604 per path, with a latest start for path 2;
   - **W3** a placeholder not before 28 Dec: 164,194 s on the card from 8h r3 (154,394 s of ordered reservations
     plus 9,800 s calibration), plus the review pauses. The 260 GPU-h production is a separate later W4, after N is frozen.
   - §4A is on the DeepThought hosts and is untouched.
3. Enforcement wording, in two acceptable forms. (a) A durable device-node restriction: **not** `chmod` alone,
   because of `ModifyDeviceFiles=1`, and `ModifyDeviceFiles=0` is not requested because it disrupts others. (b) A
   comprehensive cgroup v2 device denial `c 195:7` for every other uid, session, container and privileged
   workload, surviving node re-creation. Also: Default mode and both services kept, no foreign handles at the start,
   an outer hold through our hand-back independent of our release, a stated restoration step, and the
   administrator's own scoped denial test.
4. Compute's read-only checks at each use: identity, effective policy on 195:7, the other cards unchanged, clean
   entry with occupancy zero (pinned probe + monitor), hand-back and restoration. Dated evidence for every use.
5. Budget: the ledger charges marker → release card-seconds only, so **reserved-but-unused time is not charged and
   does not count against 64.062778 GPU-h**. If the reserved time did count, W1 + W2 = 96,600 GPU-s against
   63,198.746 left (headroom 90.746), so it would not fit. Site billing is unknown to Compute, and the owner should
   ask the administrator.

## Two points for the Coordinator (draft §6)

- **Binder vs reservation (concrete integrity risk; holds only 2c).** The first-entry rule takes the first *idle*
  card in the frozen order. If card 5 were busy at entry, the rule would move on to card 6, which is not reserved.
  Before `proof-2c.txt` is issued, the receipt or an admission condition must refuse any UUID other than the
  reserved one (STOP, no substitution). This is for Local to confirm. No code was changed in this addendum.
- **1b carry-over.** 1b and 2b ran on index 6. If Science treats the card UUID as a relevant binding, reserve index
  6 instead; its identity was verified in the same check. Compute followed the card's instruction to use the frozen order.

## Next

- Coordinator → owner: the draft. Owner/administrator decide. 2c and 3b–6b stay held; no shared fallback.
- Compute: off the GPU. When a reservation is granted, the read-only verification of §4 runs at the setup margin,
  before any receipt is used.
- Zero new local branches and zero worktrees. Published from the fetched origin/coord/compute tip through a
  private index.
