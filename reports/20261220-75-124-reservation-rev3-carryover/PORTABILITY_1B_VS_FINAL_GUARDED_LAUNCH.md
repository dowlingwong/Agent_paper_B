# 1b carry-over: 1b's pinned receipt vs the final guarded launch · compute -75 add. 124 item 3

For Science (ruling `B4F_ADA_RESERVATION_DRAFT_R2_SCIENCE_RULING.md`, 1b carry-over). CPU only: no GPU, no Ada
contact, no submission. It replaces the add. 122 comparison (`PORTABILITY_1B_INDEX5_VS_6.md`, kept unchanged),
which compared the cards but not the final launch.

**Result: carry-over cannot be shown today.** Four of the seven dimensions match, or differ only by design and
within bounds: code after admission, the guard's insertions, service bindings and hardware. The other three cannot
be shown before the final launch exists and runs:
- the **reservation cgroup**, which the administrator has not named yet;
- the **continuous monitor**, which was absent in 1b and is not approved or wired;
- **any GPU-side run on index 5** under the device policy.

Under add. 124 item 3, a fresh in-job proof on index 5 therefore needs owner authority and at least **29.254 GPU-s**
more than the **90.746 GPU-s** headroom (R = 120 s). Historical 1b (PASS) and 2b (FAIL/STOP) are unchanged.

## 1 · The two sides

| | 1b (pinned receipt) | Final guarded launch (2c onward, index 5) |
|---|---|---|
| Receipt / template | `proof-1b.txt` (`48ad9362…`), template `754cabd2…` | not rendered yet; R1: the template carries `reservation` = {path, sha256} of the record in force |
| Code | `1efe727b8`, bundle `4f163556f3cd6c9b` | task tip `32654d7d2` (= the guard tip `21dfb92d8` plus one test file); new bundle id, because the manifest changes |
| Runner | `systemd-run --user --scope -p Delegate=yes --unit=<key>` (`proof01b.sh`, add. 114 evidence) | the same, **unless** the administrator names the authorized workload's cgroup or slice (rev 3 §3.1); that is a launcher change for Local |
| Card | index 6, `GPU-3b36edea…`, C1:00.0, 195:5 (a run-time choice; index 5 was busy) | index 5, `GPU-5357dc5f…`, A1:00.0, 195:7, the reserved card; the guard STOPs on any other selection |
| Exclusion | none (shared host; the card was idle at entry) | administrator cgroup v2 device policy on 195:7 (rev 3 §3.2), not deployed yet |
| Monitoring during the job | none outside the proof's own pinned busy probes (F − 5 s and the drain) | rev 3 §4.4: the continuous occupancy monitor over the whole proof (`b4f_occupancy.py`, INACTIVE) |

## 2 · Code (shown)

`manifest_blobs.txt` lists the git blob id of every proof-manifest file at `1efe727b8` and at `32654d7d2`:
- **byte-identical:**
  - `b4f_containment.py`, `b4f_lane.py`, `b4f_busy.py`, `b4f_busy_probe.sh`, `b4f_lane_services.py`;
  - `b4f_lane_settle.py`, `b4f_lane_services_stop.py`, `b4f_containment_watchdog.py`, `b4f_injob_sentinel.py`;
  - both `b4f_proof_hold` files, plus `b4f_guards.py` and `b4f_runner.py`;
- **changed:** `b4f_lane_launch.py`, `b4f_job_wrapper.py`, `b4f_proof_launch.py`;
- **new:** `b4f_reservation.py`, which is in the manifest.

The new `b4f_occupancy.py` is not imported by any launch-path file (`occupancy_importers.txt` lists only itself)
and is not in the manifest.

The changed hunks (`launch_path_1b_to_final.diff`) do only these things:
1. `LaneSession.acquire(…, admission=None)` calls `admission.before_lease(u)` under the lane lock after the binder
   selects `u` and before the marker and the lease. It calls `admission.after_binding(u, services)` after
   `acquire_card` (bind `CUDA_VISIBLE_DEVICES`, start the services) and before `acquisition` is journaled.
2. The wrapper and the proof job parse the optional `reservation` = {path, sha256}. The proof job writes
   `status = reservation_stop`, disarms the dead-man and re-raises on a `ReservationStop`.
3. `render` takes an optional reservation, checks its digest and copies it into the launch config. The manifest
   gains `b4f_reservation.py`.

Nothing changes from `holding` onward. Termination at F, the cgroup kill, the tree confirmation, the drain, the
release, the settlement, the receipt builder (`inert_record` lists the **containment run dir**, while the guard
writes `reservation_admission.jsonl` in the **lane** run root) and the production refusal all use identical bytes.
With no reservation the path is 1b's. The 386 affected tests passed unchanged at add. 122, and the full b4f suite
passed at `32654d7d2` (801 passed, 5 host-only skips; add. 123).

## 3 · Timing (shown for ordering and billing; the real reader durations come from L1)

1b timeline (from `plan.json`, `proof_job.json`, `hold.json`, `settled.in_job.json`; t0 = 1797767756.149):

| Event | 1b | Final launch |
|---|---|---|
| armed | t0 + 1.401 | same step |
| **guard `before_lease`** | (none) | inserted here, under the lane lock: record load, two `nvidia-smi` calls (20 s timeout each), the driver `information` read and `stat /dev/nvidia7`. An identity reading longer than 30 s is a STOP |
| marker (billing start) | t0 + 1.882 | shifted later by the guard's first read (g1) |
| hold process started | t0 + 6.874 | + g1 |
| CUDA context (init 0.703 s) | t0 + 9.598 | + g1 |
| hold `/ready` | t0 + 9.696 | + g1 |
| **guard `after_binding`** | (none) | inserted here: record reload, environment checks and one `nvidia-smi --query-compute-apps` (20 s timeout). The hold's context exists before `/ready` (`__main__.py` L155–167), so the NVML check sees it on the success path |
| acquisition journaled, `holding` | t0 + 9.732 | + g1 + g2 |
| pre-F busy probe | F − 5 = t0 + 94 | same |
| F (lead 4 s + T 95 s) | t0 + 99 | same |
| TERM / cgroup kill / tree gone | F + 0.068 / 3.146 / 3.522 (limit F + 5) | identical code |
| drain / release / settled | F + 4.090 / 4.154 / 4.155 (limits F + 15, F + 18, F + 21) | identical code |

- **Ordering holds.** In 1b, `holding` began 84.27 s before the pre-F probe. The guard's success path adds at most
  about 50 s (g1 < 30 s by the stale-identity STOP, g2 < 20 s by the command timeout). So `holding` still precedes
  F − 5 by at least 34 s. Every guard step lies before F. Nothing at or after F waits on it.
- **Billing does not grow.** Billing runs from the marker to the confirmed release. F is fixed by the plan, and
  g1 moves the marker later. So the billed card-seconds are at most 1b's 101.265 for the same lead.
- **Not shown.** The real durations of g1 and g2 on Ada. L1 (add. 125) runs the same readers there once, read-only,
  before `proof-2c.txt`, and its output gives them. The pinned `PATH` (`/usr/local/bin:/usr/bin:/bin`) must find
  `nvidia-smi`, and L1 checks that too.

## 4 · Service bindings (shown; one difference, by design)

| Binding | 1b | Final |
|---|---|---|
| hold spec | argv `python -B -m b4f_proof_hold --port 18097 --record …`, exe `8a652c48…`, site-packages `53354e84…`, hold-package tree `fa6b7770…`, ready 240 s, stop 15 s | same runtimes and the same hold-package bytes (§2). The bundle path in `cwd`/`PYTHONPATH` changes with the bundle id. `render` re-hashes every pin and refuses on any difference |
| card binding | `CUDA_VISIBLE_DEVICES` = `GPU-3b36edea…`, `environ_check = exactly_bound_uuid` | = `GPU-5357dc5f…` (the reserved UUID), same check. The guard also requires each service pid's NVML context on the reserved UUID and PCI |
| card in the launch config | none (card-free) | none; the card comes from the binder and is checked against the reservation record |

## 5 · Hardware (shown in add. 122; identity only differs)

Index 5 and index 6 match in model, PCI device/subsystem, VBIOS, driver 545.23.08, compute mode, persistence, ECC/MIG,
memory, PCIe generation and width, NUMA node, topology, clocks and power limit (`PORTABILITY_1B_INDEX5_VS_6.md` §2).
Per-card health (Xid history, thermals) was not read. With ECC disabled there are no ECC counters.

## 6 · Reservation cgroup (cannot be shown)

- **In 1b**, the job ran in `user@1008.service/app.slice/<key>.scope`, created with `Delegate=yes`. Inside it:
  - the job sub-cgroup was `b4f-job-<plan>`, and the in-job path had its own cgroup `b4f-p1-<plan>`;
  - `cgroup.kill` ran at F + 3.146, and the job cgroup was confirmed empty (three scans).
- **Under rev 3 §3.1**, only an **identified authorized workload** may open 195:7. Our own login sessions and
  unrelated jobs are excluded, so the authorized cgroup cannot be our whole user slice. The administrator will
  name it. If it is not where `systemd-run --user --scope` puts us, the runner must enter it.
- **What that changes.** The parent of the lane cgroup, its delegation and the writability of `cgroup.kill` and
  `cgroup.procs` are exactly what the in-job path's termination proved in 1b. Until the mechanism is known, we
  cannot say they are unchanged.
- **The device policy itself.** A cgroup v2 device program is consulted when a device node is opened, so it should
  not affect a context that is already open. That is an expectation, not evidence. 1b ran without any policy.

## 7 · Monitoring (cannot be shown)

- **In 1b**, nothing but the proof's own pinned busy probes touched the card between `/ready` and settlement.
- **Rev 3 §4.4** runs the continuous occupancy monitor over the whole proof. It makes periodic
  `nvidia-smi --query-compute-apps` calls and `/proc` reads. Its cadence and memory tolerance are not approved. The
  module is INACTIVE and not wired (Science items 2–3; Local r2 items). It creates no CUDA context, so it cannot
  change the counts of processes and contexts. Its NVML calls do run alongside the drain probe, whose margin in 1b
  was 10.9 s. That has never been run.
- **A constraint for rev 3.** NVML opens a card's device node to query it, so under the §3.1 policy our own
  read-only checks and the monitor are refused on 195:7 if they run in a login session. Those checks are the §4
  items 1, 4 and 5. They must run inside the authorized workload, in a cgroup separate from the job's lane cgroup,
  because monitoring never assists containment and must not be killed with the job. Rev 3 §3.1 now says so.

## 8 · Verdict items: which ones the open dimensions touch

| 1b item (20/20 true) | Code after admission | Card identity | Reservation cgroup | Device policy / monitor |
|---|---|---|---|---|
| term_at_F, tree_gone_by_F+5, cgroup_killed_empty, nothing_alive_after, re_sessioned_orphan, workload_failure_survived, hold_tree_alive_before_F | identical | — | **open** | — |
| release_by_F+18, lease_released, settled_ok, settled_within_R, billed, other_path_inert, production_refused | identical | — | **open** (the settle tools run in the same tree) | — |
| cuda_context_held, hold_on_billed_card | identical | identity only | **open** | **open** |
| card_busy_before_F, context_cleared, drain_by_F+15, card_idle_after | identical | identity only | **open** | **open** (monitor concurrent with the probes) |

## 9 · Consequence and options (for Science and the owner)

- **Carry-over is not shown.** Every item in §8 depends on at least one open dimension. A matched CPU fixture
  cannot close them, because each needs the administrator's mechanism and the real card.
- **Fresh in-job proof on index 5** (add. 124 item 3): this needs owner authority and at least 29.254 GPU-s beyond
  the headroom (planned 63,108 + 120 = 63,228 against 63,198.746 left). It only answers the question if it runs
  inside the final guarded launch:
  - in the authorized cgroup;
  - with the guard active (R1, R2);
  - with the monitor in its approved form;
  - therefore in W1, after the policy is verified and the launcher change is accepted, and before 2c.

  It would use W1's slack hour. The W1 table (R sum 1,900 s → 2,020 s) is then re-issued for the administrator's
  confirmation.
- **Reserving index 6 instead** cures only §5 (r2 ruling). §6 and §7 stay open in the same way.
- Compute takes no step on any of this. No GPU, submission, contact or spending.

## Files

- `manifest_blobs.txt`: blob ids at both commits and the diff stat.
- `launch_path_1b_to_final.diff`: the three changed launch-path files.
- `occupancy_importers.txt`: launch-path files that import `b4f_occupancy`.
- `blobs.sh`: the script that wrote those three files.
- 1b sources: `coord/compute:reports/20261220-75-114-proof01b-read/` (`evidence.tgz` `dba50480…`).
