# Compute round close 15 Dec 03:17 UTC — launch-08 RUNNING, 3/8 campaigns complete, 4th in progress; G8-2 PID check clean

**Task.** `compute/20261213-10` (D.3c engineering smoke, attempt 8, launch-08), coordinator card
`tasks/compute/20261213-10-d3c-launch.md` on `origin/coord/coordinator` `44bf8c865` ("15 Dec ~03:20 — D.3c
launch-08 GO"; Gate B final ACCEPT `4991fea4`; published addendum I on `origin/main` `4b34b38c5`;
PLAN §10 15 Dec (b) `R1-D3C-LAUNCH-08`; G8-2 round monitoring). No new card was ready; this round resumed
the active launch-08 task and delivered the required G8-2 check plus a sealed monitoring snapshot.

**Task ID, base SHA and next action stated before the work.** `compute/20261213-10`; base `origin/main`
`4b34b38c5e3403462ad969cc10eeb641ac64d4d1`, `origin/coord/coordinator`
`44bf8c8654d6646bc79d5133c8ea872e22e95034`, `origin/coord/compute`
`96397ef5a44452e3882982cb04b257761a7a231b`, planning revision
`codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`. Next action: check wrapper and
driver PIDs (G8-2), check for a terminal marker or STOP, and post `/release` only if both wrapper and driver
are dead while the TASL-7 proposer is still held. Assigned worktree and its staged changes were preserved
untouched; this report uses a separate clean worktree
`$PAPERB_COMPUTE_STATE/wt-report-launch08-monitor-20261215T0317Z` on branch
`compute-report-20261215-10-round-close-c` (base `origin/coord/compute` `96397ef5a`).

## Result (five lines)

- **launch-08 is RUNNING and healthy at the 03:16:48Z snapshot; no STOP, no exit file, no release call.**
  On TASL-2: tmux `-L d3c-l08` pane `d3c-smoke-launch-08-20261215a` (`%5`, pane pid `3405730`) alive;
  outer shell `3405730`; wrapper `bash run-launch-08.sh` pid `3405732` ALIVE; driver
  `python3 -m r1.c3.d3c_smoke` pid `3405751` ALIVE; A5 sidecar pid `3406024` ALIVE. Both scopes
  `d3c-smoke-launch08-driver-20261215a.scope` and `d3c-smoke-worker-launch08-20261215a.scope` active.
  `STOP.json`, `launch-08.exit` and the wrapper `shell_rc` are ABSENT.
- **G8-2 check clean: no `/release` was posted.** Wrapper `3405732` and driver `3405751` are both alive, so
  the G8-2 condition (both dead while the proposer is still held) did not occur. The TASL-7 proposer +
  watchdog job `d3c-proposer-watchdog-20261215a` is ALIVE: tmux pane `%0` pid `3606460`, llama-server
  `3606961`, health adapter `3607056`, release watchdog `3607513`; `gpu0.lock` present; token file mode
  `0600` (contents never read or printed); health at 03:17:07Z via TASL-2:
  `{"status": "ok", "pid": 3606961, "gpu_uuid": "GPU-ab72fb4a-f3de-6e37-f03b-4b92654babb1",
  "lease_path": "/home/dowling/r1_locks/gpu0.lock"}`; watchdog health `status ok`, pid `3607513`.
  Attestation `4c36d3f5…` remains valid to `2026-12-16T01:58:39Z`; nothing was restarted.
- **Campaign progress: 3/8 complete, 4th in progress, one mid-run foreign-share recorded (not a STOP).**
  `A0/mlgym_fmnist/s79001` complete (20/20 worker runs, 19 proposals/calls, 21 steps, 20 executed,
  `ended_on=worker_runs`, `infra_attempts=1`); `A0/mlgym_fmnist/s79002` complete (same counts);
  `A2/mlgym_fmnist/s79001` complete (20/20 worker runs, 39 proposals/calls, 41 steps, 20 executed,
  `infra_attempts=1`); `A2/mlgym_fmnist/s79002` in progress at 19 steps / 17 executed runs (last run
  `s018`), ledger updated `03:16:30Z`, no STOP. In `A2/s79002` run `s007` has `card_to_itself=false`
  (a mid-run foreign-share sample recorded and the run continued under R1-D3C-FOREIGN-SHARE); no other run
  has `card_to_itself=false`. No `STOP.json` exists anywhere under the launch-08 root.
- **Resources and bound bytes unchanged at snapshot.** TASL-2 RTX 4090: 24,564 MiB total / 10,502 used /
  13,546 free / 76% util; compute apps `3406024` 9,338 MiB (sidecar) and `3427569` 756 MiB (active worker).
  TASL-7 RTX 4090: 24,564 MiB total / 21,592 used / 2,481 free; app `3606961` 21,538 MiB. Driver log sha256
  `dfae15dfa897057287f60bd80cd1cf7c748f0647b1c7b283f8cc209dd254994f` (unchanged from launch-08 go);
  sidecar log sha256 `04d6ba0bb68d112b7b8d1c1de59119b7c6e3d8e848f6b5f6150bbff22d61ede4`.
- **Journal and evidence.** Existing intents (no new submission, no new intent this round):
  `d3c-smoke-launch-08-20261215a` (`submitted`, TASL-2 tmux `-L d3c-l08` pane `%5`, wrapper `3405732`,
  driver `3405751`), `d3c-proposer-watchdog-20261215a` (`submitted`, TASL-7 pane `%0` pid `3606460`),
  `d3c-launch08-prep-20261215b`/`c` (`submitted`, preserved). Monitoring evidence in
  `reports/20261215-10-round-close-c/evidence/` (`tasl2-snapshot.txt` `c56801e8…`,
  `tasl2-campaigns.json` `2af2770c…`, `tasl2-health.txt` `c2c9d2be…`, `tasl7-snapshot.txt` `83aa191c…`,
  `journal-active.json` `2f3cfe46…`) with `SHA256SUMS` seal
  `4f2a32bcf8180a18d4f0002a79b9c8fa1eb637cbbfa867f96a8566f09215e869` (`shasum -a 256 -c` passes 5/5).

## Tests and review

No repository code or pins changed this round. `shasum -a 256 -c SHA256SUMS` passes 5/5 in the evidence
directory. Gate B final ACCEPT `4991fea4`, PLAN §10 15 Dec (b) `R1-D3C-LAUNCH-08` and Gate A PASS on the
published addendum I bytes are already recorded in `reports/20261215-10-launch08-go.md`; no independent
review is pending for this monitoring report.

## Branch, jobs and journal

| Item | Value |
|---|---|
| Report branch | `compute-report-20261215-10-round-close-c` (base `origin/coord/compute` `96397ef5a`; push fast-forward) |
| Journal keys | `d3c-smoke-launch-08-20261215a` (TASL-2), `d3c-proposer-watchdog-20261215a` (TASL-7) — both already `submitted`; no new remote submission |
| Evidence directory | `reports/20261215-10-round-close-c/evidence/` (`SHA256SUMS` seal `4f2a32bc…`) |
| Attempt root | `/home/dowling/r1_tracks/d3c_smoke_20261213a/attempts/d3c-smoke-20261213b/launch-08` |
| Driver log | `/home/dowling/r1_tracks/d3c_smoke_20261213a/attempts/d3c-smoke-20261213b/launch-08.driver.log` |

## Running elsewhere, idle and blocked

- **Running (ours):** TASL-2 launch-08 driver (pid `3405751`, wrapper `3405732`, sidecar `3406024`) in
  `d3c-smoke-launch-08-20261215a`; TASL-7 proposer `d3c-proposer-watchdog-20261215a` (pids `3606961` /
  `3607056` / `3607513`, `gpu0.lock` held). No other Paper B job on Ada/deepthought/ETP.
- **Idle:** nothing else runnable this round.
- **Blocked — `compute/20261213-13`:** Ada half still waits on the unsigned pilot declaration pins and the
  accepted seed block/Local runner; no Ada service started. The read-only pieces (frozen-map cross-check,
  registry metadata, seed re-check) are delivered.
- **Delivered/closed:** `compute/20261213-14` remote storage inventory, `-18` batch GPU conditions,
  `-19` ablation addendum, `-20` scratch reclamation are reported; no remaining cleared item is queued.
- **Stale/superseded:** `compute/20261126-00`, `compute/20261126-04` (kit c1), G.1b wait.

## Next round checks

1. **G8-2 first:** on TASL-2 check wrapper `3405732` and driver `3405751` (and tmux `-L d3c-l08` pane `%5`
   pid `3405730`). If both wrapper and driver are dead while the TASL-7 proposer is still held (llama-server
   `3606961` / `gpu0.lock`), POST `/release` at `http://100.106.74.50:8097/release` with the 0600 token file
   and record it; do not print the token. If the wrapper exited normally, verify its release trap ran and
   read the release record.
2. Check for terminal markers under the attempt root: `STOP.json`, `launch-08.exit`,
   `launch-binding/launch08/launch08-go-20261215a.shell_rc`, and the sidecar release response. On terminal,
   report per-campaign worker successes/durations by arm, GPU-h per card (cumulative), charges, tokens,
   call/run ratios, peak memory, `card_to_itself` / foreign-share samples (`A2/s79002 s007` already
   recorded), monitor retries, release record and any STOP; seal the root (`root-SHA256SUMS`) and copy
   evidence to a Compute branch.
3. While running: keep the TASL-7 proposer/watchdog alive (do not restart) and the TASL-2 scopes active;
   record any new `card_to_itself=false` runs without treating a foreign share mid-run as a STOP, while a
   foreign process at admission or a foreign process with timeout/OOM remains a STOP.
