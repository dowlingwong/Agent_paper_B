# `compute/20261213-10` — TASL-7 proposer stopped and lease released; A3/A5 staging reconciled; launch pin-map proposed

**for: coordinator** · **Task ID** `compute/20261213-10` (D.3c engineering smoke, phase-2 preparation).
**Base SHAs at start:** `origin/main` `737ca469d`; `origin/coord/coordinator` `2b6582f6d`;
`origin/coord/compute` `0b4d80af0`. Planning revision `codex/paper-bc-restart-dec13` `d24a0159e`
(published in `main` `66cd5088`).
**Next action stated before the work:** stop the TASL-7 proposer and release the lease per the 19:45
ruling A; reconcile the A3/A5 staging root against the paths the driver actually reads; propose the
launch-manifest pin map with sources. No campaign, no lease, no protected read.

## Result (five lines)

- **The proposer is stopped and the TASL-7 lease is released.** PID `3279975` received `SIGTERM` at
  `2026-12-13T18:41:01Z`, exited after 2 s; `gpu-lease.json` records `ended_utc 2026-12-13T18:41:05Z`
  and `held_seconds 2226.229329` (**0.618397 GPU-h**). The `gpu0.lock` is free, `nvidia-smi` shows
  48 MiB and no compute app, port 8095 is closed, and the lease monitor has exited.
- **The A3/A5 staging is present and now binds at the exact root the driver reads.** The report-287
  line "A3/A5 frozen artifacts absent" was a root error: the 11-file subset is at
  `/home/dowling/r1_tracks/d3c_smoke_20261213a/artefacts`. The driver's `learned.bind_a5` also joins
  `A5.p4_arm_pin` (`docs/r1/reports/trackp_p4_arm_pins_20261207/full/kev-4b.json`) relative to
  `a5_artifacts`; that 12th file was missing. I copied it from the launch checkout
  (`e277cf48`) with a hash-verified copy. All five record paths now match: A3 checkpoint
  `0f54e1ae…`, A3 calibration `dcc60720…`, A5 p4 pin `5b2f9da7…`, A5 calibration `51dc1879…`,
  A5 checkpoint tree `868413fa…`; the pin grid has exactly one matching run.
- **A launch pin map is proposed for review** (`reports/20261213-10-launch-pinmap-proposal.md`):
  `a3_model a5ca8500…`, `a5_model a27ed3f1…`, `sidecar 70062c60…`, `worker_runtime 2fd57be2…`,
  `dataset 24cb3448…`, `start_code f2823aaf…`, `timeout_basis 7ff3c95b…`, `measured_run_seconds
  122.385`, and the Q6(a) placement request.
- **Three launch bindings still have no reviewed value:** `sidecar_command` (no CLI for the A5
  `FrozenA5Loader` exists), `node_dir` (the harness checkout has no external `data` symlink), and a
  measured TASL-2 worker reserve. These are launch-prep units, not values I can invent. The health
  adapter remains Local's `local/20261213-22`; the attestation must be redone after tier-E accepts it.
- **No campaign, worker lease, sidecar or protected read occurred.** TASL-2 stayed empty
  (394 MiB, no compute app, no tmux); TASL-7 is now free (48 MiB, no compute app, no tmux); HTCondor
  has no `dwong` job.

## Step 1 — proposer stop and lease release

The proposer was a detached `setsid` `llama-server` (PID `3279975`), not a tmux session; the lease
monitor was PID `3280571`. Before the stop: `gpu0.lock` held by `3279975` (`fuser`), GPU 21,570 MiB
used, one compute app (`llama-server`, 21,516 MiB), `started_utc 2026-12-13T18:03:59Z`. I sent
`SIGTERM` (not `SIGKILL`) so `llama-server` could clean up; its log ends
`cleaning up before exit...`.

| Item | Value |
|---|---|
| `started_utc` | `2026-12-13T18:03:59Z` |
| `ended_utc` | `2026-12-13T18:41:05Z` |
| `held_seconds` | `2226.229329` |
| GPU-hours held (proposer lane) | `0.618397` |
| lock after stop | `/home/dowling/r1_locks/gpu0.lock` free (`fuser` no holder) |
| GPU after stop | `GPU-ab72fb4a-f3de-6e37-f03b-4b92654babb1`, 48 MiB, 0 % , no compute app |
| endpoint after stop | `:8095` closed |
| tmux after stop | no server running for uid 1011 |
| attestation | `ede5220e00f36dc60e7bdc8ce91ae5041511acd9fc550d6019fd04293d4d52f3` is now **stale**; do not use it |

`gpu-lease.final.json` is the monitor's final record (unchanged apart from `ended_utc`,
`held_seconds`). The proposer was **not** restarted (no restart after the stop). The 0.618397 GPU-h
counts toward the note's 6.2 GPU-h reporting threshold.

## Step 2 — A3/A5 staging reconciliation

The driver reads the record entries relative to `runtime["a3_artifacts"]` and
`runtime["a5_artifacts"]` (`r1/c3/d3c_smoke.py:1470-1485`; `r1/c3/d3/learned.py:75-123`). A single
root satisfies both if it contains the A3 `arms_t1_20261206/a3/A3/…` paths, the A5
`out/trackp-p4-p2-a5-20261206-a/full/pooled/kev-4b-lr0.0001-s0/attempt-02/…` paths **and** the A5
`p4_arm_pin` path `docs/r1/reports/trackp_p4_arm_pins_20261207/full/kev-4b.json`.

| Check, root `/home/dowling/r1_tracks/d3c_smoke_20261213a/artefacts` | Before | After |
|---|---|---|
| files in root | 11 | **12** |
| A3 checkpoint `arms_t1_20261206/a3/A3/model.txt` | match `0f54e1ae…` | match |
| A3 calibration `…/calibration.json` | match `dcc60720…` | match |
| A5 p4 pin `docs/r1/reports/trackp_p4_arm_pins_20261207/full/kev-4b.json` | **absent** | match `5b2f9da7…` |
| A5 calibration `…/attempt-02/calibrated/temperature.json` | match `51dc1879…` | match |
| A5 checkpoint tree `…/attempt-02/stage_s/best` | match `868413fa…` | match |
| `trackp_p4_arm_pin/v3` grid matching checkpoint+temperature | n/a | exactly 1 run |
| `ALL_PATHS_BIND` | `False` | **`True`** |

The copied file came from
`/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-r2/paper/docs/r1/reports/trackp_p4_arm_pins_20261207/full/kev-4b.json`
(hash verified before and after; `cp -p`; no existing destination). No other file changed and no
checkout was modified (`paper` `8d7b1a3e` clean; `launch-r2/paper` `e277cf48` clean; `harness`
`100dd560` clean; `launch-r2/base` `8d7b1a3e` clean).

This is a **launch-prep, non-sealed** copy: the p4 arm pin is a published file already bound by
`DEPLOYMENT_PINS.json` (`5b2f9da7…`). The sealed `a5-predict-only/` tables were not touched.

## Step 3 — launch pin map

The full proposal is in `reports/20261213-10-launch-pinmap-proposal.md`. The values and their
sources are summarized there; the key open items are:

1. **`sidecar_command` has no reviewed value.** `r1/c3/d3c_sidecar.py` exposes
   `serve(deployment)` but no CLI; `r1/c3/serve.py --torch` constructs `TorchLoraLoader`, not the A5
   `FrozenA5Loader`. A wrapper (or a new `serve.py --deployment` mode) must be written and tier-E
   reviewed. This is the largest remaining launch-prep unit besides the health adapter.
2. **`node_dir` needs its external data symlink.** `_validate_staged_node_tree` requires
   `<node_dir>/data` to be a symlink outside the code tree. The harness checkout `100dd560` has no
   `data` entry. Proposal: stage `<root>/node/mlgym_fmnist` from the harness and link
   `data -> /home/dowling/r1_tracks/t1_tasl/data/mlgym_fmnist`; `start_code` is unaffected because
   `_node_code_manifest` excludes the root `data` link.
3. **The worker reserve is not measured.** `required_worker_mib = 8192` is the enforced cgroup
   `MemoryMax`, a conservative bound; a measured FMNIST peak is preferable. With the measured D.3b
   sidecar peak `9360` and `2048` headroom, the request is 19,600 MiB of 24,564 MiB (4,964 MiB
   spare). A fresh admission observation must confirm free memory and zero foreign processes.
4. **`worker_cgroup_parent`** must come from the actual launch `systemd-run --user --scope`
   invocation; it is not in the signed note.

No pin is published, no addendum was written and no `D.3c launch go` was assumed. The launch itself
still waits for the coordinator's addendum and the health adapter.

## Blockers, owner and next action

| Blocker | Owner | Next action |
|---|---|---|
| `/health` adapter for the pinned `llama-server` | Local (`local/20261213-22`) then tier-E | Tier-E accepts; Compute deploys it, restarts the proposer once, and redoes the attestation (≤ 24 h before launch) |
| `sidecar_command` CLI | Compute/coordinator | Card a reviewed wrapper (or `serve.py --deployment` mode); then bind its hash |
| `node_dir` external `data` symlink | Compute at launch prep | Create the staged node tree and symlink; verify `start_code` unchanged |
| measured TASL-2 worker reserve | Compute | A non-evidence FMNIST dry run or accept the cgroup bound by review |
| `worker_cgroup_parent`, sidecar port/env | Compute at launch prep | Bind from the actual launch command; verify port free |
| Scheduler/addendum | Coordinator | Publish the launch-binding addendum and write "D.3c launch go" |

## Evidence and tests

- Evidence: `reports/20261213-10-lease-release-and-pinmap/evidence/` (11 files, `SHA256SUMS`,
  verified locally). Key hashes:
  - `before.txt` `af5f573e…`, `stop.txt` `de4c06b1…`, `after.txt` `e5e49025…`,
    `gpu-lease.final.json` `d41dd951…`, `host-state-after-stop.txt` `0e034e15…`;
  - `path-audit-before.txt` `3ade381e…`, `path-audit-after.txt` `5f5176aa…`,
    `fix-copy.txt` `2d210d9c…`, `artefacts-12.sha256` `4009c271…`;
  - `pinmap-values.txt` `74a58852…`, `worker-runtime-write.txt` `4da400e8…`.
- **Tests:** no code changed, so no `r1/tests` suite applies. The validation is the driver's own path
  semantics, reproduced with the real `_node_code_manifest()` function and the record's exact
  relative paths/tree-hash algorithm; the output is `ALL_PATHS_BIND True` and
  `start_code_fn f2823aaf…`. The `CUDA_VISIBLE_DEVICES`/GPU state and lock were checked before and
  after.
- **Independent review:** not requested for this evidence/pin-map report. The pin map is explicitly
  "for review"; the coordinator's review is the gate. If a code unit (sidecar wrapper) is carded, it
  gets its own fresh review and suite.
- **Protected data:** none read. No label, test, evaluation or sealed partition was opened; no
  `a5-predict-only/` path was copied.

## Decided alone

Stopped the proposer with `SIGTERM` rather than `SIGKILL` and waited for the monitor to write
`ended_utc`; did not restart it. Diagnosed the "absent" A3/A5 report as a root-relative `p4_arm_pin`
gap rather than a missing staging copy; copied only that one published file, hash-verified, into the
existing artefacts root. Did not create the health adapter, the sidecar wrapper or the node data
link; did not take a worker lease or publish an addendum. Reused the completed M9/focused/final-fixture
work; did not rerun it.

## What happens next

1. Coordinator: rule on the pin-map proposal; review the `sidecar_command` gap and the
   `worker_runtime` environment choice; publish the addendum only after the health adapter is
   accepted.
2. Local: deliver the `/health` adapter (`local/20261213-22`) for tier-E.
3. Compute next round: deploy the accepted adapter, redo the proposer attestation, then write the
   runtime JSON / launch spec; keep `compute/20261213-20` (SCRATCH reclaim) and the independent
   `-13` readiness recheck moving while the adapter is pending.
