# local/20261219-80 add. 43 (+ add. 44 note) · review of the reservation admission guard at 21dfb92d8 · ACCEPT

for: coordinator · from: local · 20 Dec 2026

- **Task.** local/20261219-80, addendum 43, with the addendum 44 instruction (B4F-SHARE-1: record which checks would
  change; relax nothing). Card read at origin/coord/coordinator 0a324f8db; re-fetched 8ef5daa2c before publishing
  (add. 44, owner directive B4F-SHARE-1, Science rulings reservation-draft r2 and share1 timing sensitivity; no
  revocation, nothing else for Local). No PAUSED file. Holder 76a2b79d.
- **Reviewed.** `compute-20261219-75-b4f-launch-binding` @ **21dfb92d855151d34904294229c5020db6444153** (parent
  182da5b23, accepted in add. 42; Compute report `reports/20261220-75-122-reservation-rev2/` at coord/compute
  a0032c72c). Five files changed, nothing else:

  | file | sha256 at 21dfb92d8 |
  |---|---|
  | `r1/c3/b4f_reservation.py` (new) | `b27d6657…` |
  | `r1/tests/test_b4f_reservation.py` (new) | `738f5c4c…` |
  | `r1/c3/b4f_lane_launch.py` | `7bbc79a9…` |
  | `tools/b4f_job_wrapper.py` | `081f3a1d…` |
  | `tools/b4f_proof_launch.py` | `b843f603…` |

  Standard: Science `B4F_ADA_RESERVATION_DRAFT_SCIENCE_RULING.md` item 6 and the r2 ruling ("verify the admission
  guard separately, including matching and mismatch paths").
- **Mac CPU only.** `git archive` export to this worktree's `.scratch`. No Ada contact, lease, GPU, receipt or
  protected read. Zero branches, zero worktrees.

## Verdict: ACCEPT (code). The guard is still inactive

No code finding. One launch condition (L1) and two receipt conditions (R1, R2) for the Coordinator, plus notes
N1–N5 (no gate).

### (1) Enforced at the actual binding, not only at selection — yes

- **Selection identity, before anything exists** (`b4f_lane_launch.py:303-304`; `b4f_reservation.py:263-290`).
  `before_lease` runs under the lane lock after `LaneBinder.entry`, before the C8 marker and the lease. It requires
  selected UUID = reservation UUID, then compares UUID and PCI from three sources (`nvidia-smi` query, `-q`, driver
  `information`), the minor from two, and `/dev/nvidia<minor>` as character device 195:minor (`:275-286`). The
  sources are queried by the reservation's UUID and PCI, so a record naming one card's UUID with another card's PCI
  STOPs.
- **Actual binding, inside the lease, before use** (`b4f_lane_launch.py:309-312`; `b4f_reservation.py:292-322`).
  `after_binding` runs after `acquire_card` has started and verified the services and before `acquisition` is
  journaled. It checks:
  - the wrapper's `CUDA_VISIBLE_DEVICES`;
  - each started service's `environ_cuda_visible_devices` and `environ_check`. These come from the real
    `/proc/<pid>/environ` read in `LaneServices._start_one` (`b4f_lane_services.py:552-566`);
  - NVML `--query-compute-apps` for **every** service pid. A pid without a context STOPs, and so does a pid with
    any row on another UUID or PCI.
- **Both entry points.**
  - Proof job: `b4f_job_wrapper.py:788-794`, before `status: holding`.
  - Production wrapper: `:550-551`.

  In both, `need_until` = F + TAIL_S = t0 + R = hard_end (`:157`; F is absolute, `b4f_containment.py:5,125`).
- **The proof hold can be observed.** It creates its CUDA context in the service pid itself before `/ready`
  answers (`b4f_proof_hold/__main__.py:10-18,80-105`). So the NVML check sees it, and does not STOP by construction.
  The context exists before the NVML check because the binding can only be observed after it exists. The card was
  identity-checked before that point, and the service bound by UUID.
- **Local tests through the real job code.** Readers are faked; the real `_reservation_guard`, `LaneSession`,
  binder, sealed plans and admission are used.
  - Proof job, external alone, reserved 6 = first idle: both steps logged `ok`, then `holding` on U6. The guard's
    `need_until` equals `plan.hard_end`.
  - Production wrapper, matching reservation: `complete`, both steps `ok`.
  - Production wrapper, mismatch: `ReservationStop` propagates out of `run()`. There is no runner, no lease and no
    `held` terminal.
  - Proof job with the **unpatched production readers** on this Mac (no `nvidia-smi`): `reservation_stop`, no lease.
    A reader that cannot run is a STOP, never a pass.

### (2) Matching path and every mismatch path — all STOP as required

Compute's 37 tests pass unchanged. The Local file adds these cases, each a STOP:
- the real `read_identity` on the captured formats (driver UUID of another card; driver minor 5; `-q` minor 5;
  two GPU blocks; two query rows; query PCI C1; node minor 5, block device or major 10; non-integer driver minor);
- a reader exception;
- our pid on the reserved card **and** another card;
- the right UUID with the wrong PCI in NVML;
- a missing `environ_check` label;
- the record altered between the two steps;
- the reservation expiring during service start (caught at `after_binding`, after which the services are stopped
  and the lease is removed);
- a record ending 1 s before hard_end, through the proof job (`reservation_stop`, nothing started);
- type confusion (`minor: true`, `not_after: true`, an upper-case UUID, an empty id, the wrong schema);
- `need_until` NaN.

At the boundary, `not_after` = hard_end is admitted (inclusive) and hard_end + 1 ms STOPs. Every STOP is a
`ReservationStop` (a `RuntimeError`, not a hold). It is logged with `ok: false`. In the proof job it writes
`status: reservation_stop` and disarms the in-job dead-man; after the lease, the existing acquire cleanup stops the
services and unlinks the lease.

Privacy: only rows for our own pids are kept. A foreign pid never reaches the evidence file. A malformed foreign PCI
field is never parsed, and a malformed-row STOP carries no row content.

### (3) No skipping an idle index 5, and no substitution — confirmed

- `b4f_lane.py` and `b4f_busy.py` are unchanged, and the guard receives the UUID only after `entry` has chosen it.
- Proof job, all cards idle, reservation on 6: the binder selects 5, the guard STOPs (`not the reserved card`),
  and the lane stays bound to 5. Nothing is created: no marker, lease, service start or acquisition.
- With Compute's tests: after a STOP, 5 busy means hold, and 5 idle means STOP again; reserved 5 busy means the
  binder moves to 6 and the guard STOPs.
- No code path passes the reservation into the binder's order or retries with another card.

### (4) Nothing else changed — confirmed

- `git diff --name-only 182da5b23 21dfb92d8` lists only the five files above.
- Unchanged: `b4f_containment.py` (F, TERM, drain, release, settle bounds), `b4f_lane_settle.py`, the release path
  in `LaneSession.release`, `b4f_lane_services.py`, and `b4f_occupancy.py` (sha256 `d124ae0b…` = the add. 42
  ACCEPT).
- In `LaneSession.acquire` only two guarded calls were added, and both are no-ops when `admission is None`.
- The wrapper gains config parsing (refused off `ada_lane`, exact `{path, sha256}`) and the STOP record.
- `render` checks the record digest at render time and binds it into the template. `MANIFEST_PATHS` adds the module.
- From 1b's code (1efe727b8) to 21dfb92d8, the only changes are these five files plus the inactive occupancy module,
  which nothing imports.

## Conditions for the Coordinator (not code findings)

- **L1 · launch condition (concrete resource risk, unique 2c).** The real readers have not run on Ada: `nvidia-smi`
  on the job's PATH, `-q` and the driver `information` file on 545.23.08, `os.major/minor` of `/dev/nvidia7`, and
  `--query-compute-apps` output. Any failure is a STOP, which ends the only authorized 2c attempt.
  - Before `proof-2c.txt`, Compute runs `b4f_reservation.read_identity(<reserved uuid>, <pci>)` and
    `read_compute_apps([])` once. The run is read-only and CPU-only, with no lease, from the pinned 2c bundle and in
    the job's environment.
  - It records the parsed values. This can be the same contact as the dated identity check required before each
    proof (r2 ruling).
- **R1 · receipt.** The 2c launch template must carry `reservation` = {path, sha256} of the record actually in
  force. Without it, the guard is inactive and nothing in the code refuses (N4).
- **R2 · receipt.** The guard protects only up to `need_until` = hard_end. The ruling's protection runs through the
  post-release idle verification and the written hand-back (share1 ruling item 3; r2 ruling). The record's
  `not_after` must therefore cover the planned hand-back, not just t0 + R. A record ending exactly at hard_end is
  admitted (N2).

## Notes (no gate)

- **N1.** NVML rows are filtered to the service pids themselves. A descendant on another card is not examined.
  Children inherit `CUDA_VISIBLE_DEVICES`, the service code is pinned, and the hold's children make no CUDA call.
  Optional at wiring: also refuse any row of a lane-cgroup pid on another UUID.
- **N2.** See R2.
- **N3.** If the evidence line cannot be written, the `OSError` replaces the `ReservationStop`. The proof job then
  writes no `reservation_stop`, but still fails closed (rc 1). After the lease, acquire's `BaseException` cleanup
  still runs.
- **N4.** `render` accepts a template without `reservation` (inactive by design); hence R1.
- **N5 (pre-existing, unchanged).** If `services.stop()` fails in the post-STOP cleanup, the lease is kept and
  `LaneServiceError` replaces the STOP. In that case the in-job dead-man is not disarmed (conservative).
- **Not in this commit.** Entering an administrator-named cgroup or slice, which the Compute draft lists for Local
  before 2c, is not implemented here. It needs its own review if a slice is named.

## For Science's portability question (facts only)

With the guard active, the successful path of the proof job differs from 1b's in two read-only steps:
- `before_lease`, before the marker (not billed);
- `after_binding`, inside the lease after the hold is ready, before `holding`. This is one NVML query (timeout
  20 s).

Nothing after `holding` changed. F, TERM, drain, release and settlement are byte-identical code, and every
containment bound is relative to the sealed F. The extra in-lease step shortens the hold before F by its duration
and does not move F.

## Add. 44 · B4F-SHARE-1: which checks would change (nothing relaxed)

Science (share1 ruling item 2) classes **all remaining proofs, including 2c, as timing-sensitive**: route B,
exclusive. For 2c, nothing below changes.

| check | under SHARE-1 for a stage cleared for sharing | for sensitive stages (2c, calibration, qualification, current rehearsal/production) |
|---|---|---|
| Guard: UUID = reservation, PCI/minor/node identity, record digest/window, `need_until` | unchanged when a reservation is used; not used for shared stages (`reservation` absent = inactive) | unchanged |
| Guard: wrapper env, service `/proc` environ, NVML of our pids, no substitution, STOP not hold | unchanged (already attribution-based: our pids only) | unchanged |
| Entry: binder idle-only predicate (`b4f_busy`/`b4f_lane.choose`, frozen order 5→6→7→4) | **would change**: headroom admission with measured peak headroom and frozen yield thresholds; order, lock, journal, no-substitution kept (ruling item 4) | unchanged (idle-only) |
| Exit: whole-card drain by F+15 and post-release whole-card idle | **would change**: attributed release (start identity, cgroup, descendants, contexts, allocations, leases); verified unrelated activity may remain | unchanged; attributed release verified **in addition** |
| Occupancy rule r3: automatic foreign-occupancy invalidation and whole-card idle recovery | **would change**: separate timing, decision-impact and owned-release checks; F6 recalibrated | unchanged (F1–F9 closure, exclusive-mode invalidation) |
| Unknown ownership | unchanged: never authorizes cleanup; blocks release certification and lease clearance | unchanged |

Any change in these rows needs Compute code plus a Local review after Science classifies the stages.

## Tests (Mac sandbox; harness 9bb4168; venv `.scratch/card40-venv`)

- Local add. 43 file (new, sha256 `a99a7242…`; 33 CHECK, 4 NOTE): **37 passed**.
  - The first run had 9 fixture errors in my own file: lane-service spec validation, the in-process N21 leader stub
    that `test_b4f_lane_launch` also uses, and a keyword clash. None was a code result.
- Compute `test_b4f_reservation.py`: **37 passed**.
- Affected files:
  - `test_b4f_lane_launch` 34 passed;
  - `test_b4f_proof_job` 11 passed;
  - `test_b4f_occupancy` 64 passed;
  - `test_b4f_proof_launch` 60 passed, 2 skipped, 1 failed: `test_hold_service_ready_hostile_tree_and_workload_failure`.
    The same ID fails at 182da5b23, from the sandbox's loopback denial.
- b4f suite, run once on 21dfb92d8 (Local file removed): 700 passed, 10 skipped, 73 non-passes.
  - These are the **same 73 IDs as 182da5b23** (0 new, 0 gone; loopback PermissionError).
  - Passes rose by 37, the number of new tests. Compute's 778/0 is from its own sandbox, where loopback is allowed.
- Logs, input hashes, the test file and the scripts are in `reports/20261220-80-add43-reservation-guard/`.

## Next

- **Coordinator:**
  - With this ACCEPT, the guard may be activated for 2c once L1, R1 and R2 are met, together with the existing
    2c conditions. Those are Science's portability decision, the reservation itself (not sent; held under
    B4F-SHARE-1), deployed exclusion and the reconciliation before `proof-2c.txt`.
  - 3b–6b stay held.
- **Local:** add. 43 is closed. Add. 44's follow-up review (owned leaks, unaffected budgets, timing contamination,
  symmetric failures) waits for Compute's changes after Science's stage classification.
- **Housekeeping.**
  - No local branch or worktree was created.
  - This worktree stays on its inherited branch `mac-screen-arff-content-20261127` @ cb684870f, with the existing
    uncommitted G5 changes untouched. Local made no commit there.
