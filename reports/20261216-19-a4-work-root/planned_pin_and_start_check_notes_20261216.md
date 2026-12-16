# compute/20261216-19 planned pin and start-check notes (tier 2, NO launch)

## Waiting gate

Item 2 (create `/work/dwong/pbc-20261216-19-a4` and final pins) waits until Coordinator
accepts Local -18, because the pins change once more (new Local -18 pin fields and final
code commit).  Nothing was written under `/ceph/dwong`; the `/ceph/dwong/pbc-20261216-16-a4`
packet remains unchanged as record.

## Planned layout on acceptance of Local -18

- `durable_root`: `/work/dwong/pbc-20261216-19-a4`
- `batch_output_root`: `/work/dwong/pbc-20261216-19-a4/batch-output`
- one research checkout `repo_root`: `/work/dwong/pbc-20261216-19-a4/src` at the newly
  published code commit (no second environment copy)
- read in place from the unchanged -16 packet: worker venv
  `/ceph/dwong/r1_prepare_20261025/venv`, controller pydeps
  `/ceph/dwong/pbc-20261216-16-a4/pydeps`, pinned harness
  `/ceph/dwong/pbc-20261216-16-a4/harness` (commit 9bb416805175149eb87b71f28d77530572aa4bce),
  plus the pinned x model copy in the new root with the same sha256
- copy into the new root: pins, roster, x_model, `launch_wrapper.py`,
  `lease_runner.py`, at-rest observed/lease record; keep the -16 root as record
- keep all Local -18 new pin fields, limits, roster, 112 manifests, X model digest and
  D.3b template unchanged except paths and the storage/lease bindings named here

## Lease binding (item 4)

- `pins.observed_path` points to the single observed/lease record path in the new root.
- At rest that file is an at-rest record with `lease: false`, `lease_path: null` (and the
  pinned host/model/proposer/memory_check fields); released `check_hardware` refuses it
  because `lease is not True`, which is correct.
- Every start/resume of the batch or audit runner goes through `lease_runner.py`
  (`sha256 886f5a010f7378a15561522ac642bedf4448f2096711d49e54d0ff59128445c4`, tested
  locally as a tier 2 unit test with fake nvidia-smi/cards only):
  1. refuses if `observed_path` at rest is not `lease: false` (preserves stale bytes);
  2. takes own-job cooperative per-card `flock` leases on the two pinned L40S cards under
     `<durable_root>/r1_locks/<GPU-UUID>.lock` and proves a separate process is blocked;
  3. snapshots GPUs/apps, checks both pinned free-memory floors and model/proposer pins;
  4. atomically replaces `observed_path` with the running-job lease record (`lease: true`,
     `lease_path`, `sidecar_lease_path`, `lease_scope`, `lease_holder`, `leases`, fresh
     memory fields, `lease_job_id`, wrapper pid/start ticks, `memory_check: pass`) and
     saves an immutable copy under `<durable_root>/lease-records/`;
  5. runs the exact command after `--` while locks are held;
  6. releases locks, restores the exact at-rest bytes of `observed_path`, and writes a
     release record with lock-blocked/available probes and the restored sha256.
- The running record contains `model`, `proposer_model`, `memory_check: pass`, `lease: true`
  required by released `check_hardware`; the at-rest record is `lease: false` and refused.
- Planned pin addition: `lease_runner: {path, sha256}`, `lease_lock_dir`,
  `lease_record_dir`, `lease_scope`; `observed_path` points to the at-rest/running
  observed record. `launch_wrapper.py` / executor is invoked through `lease_runner.py`.

## Admission numbers and start check (item 3)

Measured values and projections are in `admission_numbers_20261216.json`:

- Per campaign conservative: **853,754 bytes / 127 entries**; for **112 campaigns:
  95,620,448 bytes (91.2 MiB) / 14,224 entries**.
- Per audit fit worst measured: **7,460.5 bytes / 5.3 entries** plus cache row 227.57 B;
  for **2,240 fits: 19,221,276 bytes (18.3 MiB) / 11,972 entries** (includes <= 2 MB
  audit-record/SHA output allowance).
- Combined **114,841,724 bytes (109.5 MiB) / 26,196 entries**.
- `/work/dwong` at 2026-12-16T15:0xZ: 200 GiB quota, **36,699,111,424 bytes free**
  (34.18 GiB); **71,678,137 entries free** of 73,678,160 (`df -B1` / `df -i`).
- Commands giving both numbers (run against the actual root):
  - free bytes: `df -B1 --output=avail ROOT`, or
    `python3 -B -c 'import os; s=os.statvfs(ROOT); print(s.f_bavail*s.f_frsize)'`
  - free entries: `df -i ROOT` (IFree), or
    `python3 -B -c 'import os; s=os.statvfs(ROOT); print(s.f_favail)'`
  - `statvfs` on `/work/dwong` returns the project quota; on `/ceph` `f_favail` is -1 and
    the ceph entry quota is `getfattr -n ceph.quota.max_files` minus
    `getfattr -n ceph.dir.rfiles`.
- Proposed start check: before first campaign/audit and every resume, `statvfs(ROOT)` must
  give `f_bavail*f_frsize >= 2 * remaining_projected_bytes` and
  `f_favail >= 2 * remaining_projected_entries`; record both raw values and the command
  output in the start receipt.  For the full 112+2240 plan this is >= 229,683,448 bytes
  (219 MiB) and >= 52,392 entries, well below current headroom (0.31% bytes, 0.037% entries
  consumed by the projection).
