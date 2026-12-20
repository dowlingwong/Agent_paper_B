# compute/20261219-75 add. 115 + 116 · attribution facts, isolation facts, owned-resource diagnostic, monitor and rule (CPU only)

for: coordinator (Local review of the code; owner for the isolation route; Science for the missing-data draft)

- **Task.** compute/20261219-75, add. 115 (14:06 CET) and add. 116 (14:09 CET). Card from origin/coord/coordinator
  cc44ffc59, re-fetched abcc464c6 before the Ada contact. Base for the report: origin/coord/compute c6e69a7b2.
- **GPU: none.** No submission, no lease, no journal intent. 3b–6b and the fresh 2b stay held until the owner decides.
  Ledger unchanged: 3,233.254 GPU-s charged, 63,018.746 GPU-s of the increment left.
- **Code:** `compute-20261219-75-b4f-launch-binding` fast-forwarded 1efe727b8 → **3ad517e9c5f8d3315d31aea24ace7bd9c599a79c**.
  Two new files only, `r1/c3/b4f_occupancy.py` and `r1/tests/test_b4f_occupancy.py`. **Inactive.** Nothing is wired
  into the launcher, the binder, either containment path or the proof verdict.

## 1 · One read-only Ada check (13:09:47Z, CPU only)

`attr_probe.sh` / `attr_probe.out`. This was one contact, 323 s after the previous one, stamped. Round phase was
`work`, and both the round link and the fresh health link equal the round's connection id, with no issues. The
script makes no writes, acquires no device and sends no signals. It prints classes and flags only: no other user's
name, uid, command or cgroup path. All 9 pids listed at the time belonged to other users.

| Fact | Observed |
|---|---|
| `/proc` mount options | `rw,nosuid,nodev,noexec,relatime`: **no `hidepid`** |
| `kernel.yama.ptrace_scope` | 1 |
| Other users' `/proc/<pid>/stat` (start time), `/status` (Uid), `/cgroup` | **readable** (9/9) |
| Other users' `/proc/<pid>/exe`, `/fd` | **unreadable** (9/9) |
| Other users' cgroup under our `user@<uid>.service` | no (9/9) |
| `--query-compute-apps=gpu_uuid,pid,used_memory` for other users' pids | per-pid MiB visible (no `[N/A]`) |
| `nvidia-smi pmon` per-pid sm% for other users' pids (non-root) | visible |
| Compute mode, cards 4, 5, 6, 7 (`-q -d COMPUTE`) | **Default** on all four (shared, not exclusive) |
| Our uid is root | no |
| NVML Python bindings (`pynvml`) in any b4f runtime | absent in all 9; `libnvidia-ml.so.1` is present |

## 2 · How the pinned probe could attribute (add. 115)

For every pid that `--query-compute-apps` lists on the bound UUID, read `/proc/<pid>/stat` (start), `status` (real
and effective uid) and `cgroup` (the `0::` line), then `stat` again:

- **own**: real and effective uid are ours, the cgroup is under one of our bound `.scope` roots (lane scope
  `b4f-lane-<digest16>.scope`, which contains the job and path-1 leaves, and the launcher scope), and the start is
  unchanged across the read. If the pid is in our recorded identities, its start must also match.
- **foreign**: the real uid is not ours. This is positive evidence, and it is readable on Ada today.
- **unknown** (fails closed): anything else. This covers a pid absent from `/proc`, any unreadable or unstable
  field, our uid outside our roots, a recorded pid of ours that now has another start (**never** classed as
  foreign), and our own memory reported as `[N/A]`.
- **Memory.** Per-pid `used_memory` gives own, foreign and unknown sums. Card `memory.used` above the frozen idle
  baseline that no listed pid accounts for is *unattributed*. It fails closed above 16 MiB (candidate tolerance).

**Not observable for another user's pids:**
- `exe` and `fd`: the binary and the open device files.
- Any per-pid share of `utilization.gpu`, which is card-level only. `pmon` sm% is a coarse sample and is not used.
- A context still held by the driver after its process is gone. It shows only as unattributed memory, which
  fails closed.
- Pids in another PID namespace, or after an administrator turns on `hidepid`. Both become unknown and fail
  closed. The mount options must be read again at each start.
- Whether a foreign process slowed our kernels. Attribution says who was there, not what it cost.
- A pid can exit and be reused between the nvidia-smi sample and the `/proc` read. Our recorded pids are covered
  (unknown). An unrecorded descendant of ours that is reused by another user within that window could be classed
  foreign. This is a residual risk, so the lane's tree identities should be recorded.

**2b retroactively:** the retained records keep counts per row, not pids. The ownership of the residual process
at F + 13.1 s cannot be established from them, which agrees with the ruling's rationale.

## 3 · Code at 3ad517e9c (add. 116 items 1–3), for Local

- `classify` / `attribute` / `diagnostic` (item 2). The result is `diagnostic_only: true` and carries the binding
  whole-card row unchanged as `binding_whole_card`. There is **no pass field**.
  - `own_resources_released` requires no own and no unknown process, no own memory, and unattributed memory
    within tolerance.
  - `ownership_reconciled` is false on any unknown occupancy.
- `Monitor` (item 3). It runs at ≤ 1 s cadence (default 0.5 s) and appends JSONL to its own file. Each tick
  records counts and memory per class, card memory and utilization, and **our own pids only**. Sampler failures
  and late samples (> cadence + 0.5 s) are recorded as gaps. It returns an end summary (ticks, gaps,
  gap-seconds) and has an `on_event` hook for foreign, unknown or unattributed occupancy and for gaps.
  - The nvidia-smi sampler never queries `process_name`.
  - The module imports no `r1`/`b4f` code; a test enforces this. It holds no lease, starts or stops nothing, and
    no verdict reads its file.
- `occupancy_rule` (item 4 mechanics). It is pure. The timing observation is invalid on any of:
  - incomplete coverage of the interval;
  - an overlapping gap;
  - a failed sample, or no sample at all;
  - a foreign or unresolved sample.

  Its output fixes `signal_or_wait_on_foreign: false` and `automatic_replacement: false`.
- **Open for wiring, after the owner's route and Local's review:**
  - where the monitor runs (outside both paths' cgroups, own process);
  - when the rule's stop decision triggers our own bounded cleanup;
  - the per-tick cost of two nvidia-smi calls on Ada (not measured; no GPU-side run was made).

**Tests (Tier 2).**
- Affected: `r1/tests/test_b4f_occupancy.py`, **35 passed** (fake `/proc`, CPU only).
- Full b4f suite on the final code 3ad517e9c: see `tests.txt`.

## 4 · Isolation options (add. 116 item 4), facts only

- **Ada.** All candidate cards are in compute mode `Default`, which lets any user's process open the card.
  - We are not root. Setting `EXCLUSIVE_PROCESS` (`nvidia-smi -c`) needs root, so it is an administrator action
    and was not attempted.
  - Even `EXCLUSIVE_PROCESS` only stops a second process while ours holds a context. It does not reserve the card
    between our processes, so the hand-back gaps stay open. Ada is not an HTCondor execute node
    (survey 0af2f6564).
- **HTCondor pool** (survey 0af2f6564, 18 Dec; not re-queried here, because this sandbox has no route to
  deepthought):
  - A slot assigns GPUs to one HTCondor job. But deepthought2's two L40S also carried **two local non-HTCondor
    processes** (13.2 and 14.1 GiB) while the slot was Owner/Idle. A scheduler slot therefore does not stop local
    users on the physical card.
  - Whether the startd hides or blocks other devices from a job (`STARTER_HIDE_GPU_DEVICES` / cgroup device
    control) is **not verified**. It needs a read-only `condor_config_val` query from the submit host.
  - The TOpAS A100/V100S nodes are dedicated worker nodes, but they carry different hardware and need an
    equivalence check.
- **The owner decides the route.** Compute has made no privileged change and no request to an administrator.

## 5 · Missing-data rule draft (for Science)

`MISSING_DATA_RULE_DRAFT.md`:
- the comparison unit is listwise and symmetric across arms;
- no replacement;
- reports complete-unit estimates with a worst/best-case bound;
- a contrast is not estimable above a missing share m that Science fixes (10 % suggested);
- the invalid label is decided from occupancy records only, before outcomes are read.

## Housekeeping

- Zero new local branches and zero worktrees. The code was built in a `--shared` scratch clone (not a worktree)
  at `.compute-supervisor/work-rbc-75-add116`, pushed straight to the remote task branch.
- The report is published from the fetched origin/coord/compute tip through a private index.
- No inherited temporary local name was created this round. The worker home stays on its inherited branch with
  the existing staged changes untouched.
- **Next:** Local reviews 3ad517e9c. Owner: isolation route, fresh 2b, and the 89.254 GPU-s shortfall. Science:
  missing-data draft. Compute stays off the GPU and continues with independent CPU work.
