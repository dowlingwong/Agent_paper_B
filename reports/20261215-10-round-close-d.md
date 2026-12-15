# Compute round close 15 Dec 04:02 UTC — launch-08 RUNNING, 7/8 campaigns complete, 8th (A5/s79002) in progress; G8-2 PID check clean

**Task.** `compute/20261213-10` (D.3c engineering smoke, attempt 8, launch-08), coordinator card
`tasks/compute/20261213-10-d3c-launch.md` on `origin/coord/coordinator` `db25e248b` ("15 Dec ~04:38 — launch-08
3/8 complete, running"). Gate B final ACCEPT `4991fea4`; published addendum I on `origin/main` `4b34b38c5`;
PLAN §10 15 Dec (b) `R1-D3C-LAUNCH-08`; G8-2 round monitoring. No new card was ready; this round resumed
the active launch-08 task, checked the recorded job IDs and the live state on TASL-2/TASL-7, and delivered
the required G8-2 check plus sealed monitoring evidence.

**Task ID, base SHA and next action stated before the work.** `compute/20261213-10`; base `origin/main`
`4b34b38c5e3403462ad969cc10eeb641ac64d4d1`, `origin/coord/coordinator`
`db25e248b08e21a5266273d33c32fd5dbe0e1fe9`, `origin/coord/compute`
`98263e2c69f6d03be5c5147e5262753a7c0ecd4a`, planning revision
`codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`. Next action: check wrapper and
driver PIDs (G8-2), check for a terminal marker or STOP, and post `/release` only if both wrapper and driver
are dead while the TASL-7 proposer is still held. Assigned worktree and its staged changes were preserved
untouched; this report uses a separate clean worktree
`$PAPERB_COMPUTE_STATE/wt-report-launch08-round-d-20261215T0400Z` on branch
`compute-report-20261215-10-round-close-d` (base `origin/coord/compute` `98263e2c6`).

## Result (five lines)

- **launch-08 is RUNNING at the 04:02:12Z check; no STOP, no exit file, no release call.** On TASL-2:
  tmux `-L d3c-l08` pane `d3c-smoke-launch-08-20261215a` (`%5`, pane pid `3405730`) alive; outer shell
  `3405730`; wrapper `bash run-launch-08.sh` pid `3405732` ALIVE; driver
  `python3 -m r1.c3.d3c_smoke` pid `3405751` ALIVE; A5 sidecar pid `3406024` ALIVE. Both scopes
  `d3c-smoke-launch08-driver-20261215a.scope` and `d3c-smoke-worker-launch08-20261215a.scope` active.
  `STOP.json`, `smoke-summary.json`, `launch-08.exit`, the wrapper shell-rc file and the wrapper
  `launch-08.release-response.json` are all ABSENT; no `STOP.json` exists anywhere under the launch-08 root.
- **G8-2 check clean: no `/release` was posted.** Wrapper `3405732` and driver `3405751` are both alive, so
  the G8-2 condition (both dead while the proposer is still held) did not occur. The TASL-7 proposer +
  watchdog job `d3c-proposer-watchdog-20261215a` is ALIVE: tmux pane `%0` pid `3606460`, llama-server
  `3606961`, health adapter `3607056`, release watchdog `3607513`; `gpu0.lock` held by those PIDs;
  proposer health at 04:01:48Z via TASL-2: `{"status": "ok", "pid": 3606961, "gpu_uuid":
  "GPU-ab72fb4a-f3de-6e37-f03b-4b92654babb1", "lease_path": "/home/dowling/r1_locks/gpu0.lock"}`;
  watchdog health `status ok`, pid `3607513`. The TASL-2 release-token host copy exists mode `0600`
  (65 bytes; contents never read or printed). Attestation `4c36d3f5…` remains valid to
  `2026-12-16T01:58:39Z`; nothing was restarted.
- **Campaign progress: 7/8 complete, 8th in progress; no STOP.** Completed: `A0/mlgym_fmnist/s79001`
  (20/20 worker runs, 19 calls), `A0/s79002` (20/20, 19), `A2/s79001` (20/20, 39 calls),
  `A2/s79002` (20/20, 21 calls), `A3/s79001` (20/20, 40 calls), `A3/s79002` (20/20, 20 calls),
  `A5/s79001` (20/20, 44 calls); all seven `ended_on=worker_runs`, `infra_attempts=1`. The 8th campaign
  `A5/mlgym_fmnist/s79002` was in progress at 04:02:12Z with 19 executed worker runs (incl. baseline),
  last run `s049`, 58 ledger lines, ledger updated 04:02Z; no summary yet. Four runs across three
  completed campaigns carry `card_to_itself=false` under `R1-D3C-FOREIGN-SHARE` (recorded mid-run foreign
  share, campaign continued): `A2/s79002 s007`, `A3/s79002 s013`, `A5/s79001 s000_baseline` and
  `A5/s79001 s021`; admission records in `run.json` show zero foreign processes at admission. No
  timeout/OOM STOP is recorded.
- **Resources and bound bytes unchanged at snapshot.** TASL-2 RTX 4090: 24,564 MiB total / 9,741 used /
  14,308 free / 0% at 04:01:36Z; compute app `3406024` 9,338 MiB (sidecar; no worker process between
  runs at the instant of the snapshot). TASL-7 RTX 4090: 24,564 MiB total / 21,592 used / 2,481 free /
  99% at 04:01:05Z; app `3606961` 21,538 MiB. Driver log sha256
  `dfae15dfa897057287f60bd80cd1cf7c748f0647b1c7b283f8cc209dd254994f` (unchanged from launch-08 go);
  sidecar log sha256 `04d6ba0bb68d112b7b8d1c1de59119b7c6e3d8e848f6b5f6150bbff22d61ede4`.
- **Journal and evidence.** Existing intents only (no new submission, no new intent this round):
  `d3c-smoke-launch-08-20261215a` (`submitted`, TASL-2 tmux `-L d3c-l08` pane `%5`, wrapper `3405732`,
  driver `3405751`), `d3c-proposer-watchdog-20261215a` (`submitted`, TASL-7 pane `%0` pid `3606460`),
  `d3c-launch08-prep-20261215b`/`c` (`submitted`, preserved). Monitoring evidence in
  `reports/20261215-10-round-close-d/evidence/` (`tasl2-snapshot.txt` `6b3393dd…`,
  `tasl2-campaigns.json` `569b6120…`, `tasl2-health.txt` `56d5e3d6…`, `tasl7-snapshot.txt` `7be20d39…`,
  `journal-active.json` `7eaeb15b…`, `tasl2-token-mode.txt` `c0e92c37…`) with `SHA256SUMS` seal
  `e60f0b4a8f5b50ee1861acb6873b8d5b590bfad7ef9e059ce00b6d7f6553d89f` (`shasum -a 256 -c` passes 6/6).

## Tests and review

No repository code or pins changed this round. `shasum -a 256 -c SHA256SUMS` passes 6/6 in the evidence
directory. Gate B final ACCEPT `4991fea4`, PLAN §10 15 Dec (b) `R1-D3C-LAUNCH-08` and Gate A PASS on the
published addendum I bytes are already recorded in `reports/20261215-10-launch08-go.md`; no independent
review is pending for this monitoring report.

## Branch, jobs and journal

| Item | Value |
|---|---|
| Report branch | `compute-report-20261215-10-round-close-d` (base `origin/coord/compute` `98263e2c6`; push fast-forward) |
| Journal keys | `d3c-smoke-launch-08-20261215a` (TASL-2), `d3c-proposer-watchdog-20261215a` (TASL-7) — both already `submitted`; no new remote submission |
| Evidence directory | `reports/20261215-10-round-close-d/evidence/` (`SHA256SUMS` seal `e60f0b4a…`) |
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
   read `launch-08.release-response.json` / `launch-08.release.log`.
2. Check for terminal markers under the attempt root: `smoke-summary.json` or `STOP.json`,
   `launch-08.exit`, the wrapper shell-rc file, and the release response. On terminal, report per-campaign
   worker successes/durations by arm, GPU-h per card (cumulative), charges, tokens, call/run ratios, peak
   memory, `card_to_itself` / foreign-share samples (four already recorded: `A2/s79002 s007`,
   `A3/s79002 s013`, `A5/s79001 s000_baseline` and `s021`), monitor retries, release record and any STOP;
   seal the root (`root-SHA256SUMS`) and copy evidence to a Compute branch.
3. While running: keep the TASL-7 proposer/watchdog alive (do not restart) and the TASL-2 scopes active;
   record any new `card_to_itself=false` runs without treating a foreign share mid-run as a STOP, while a
   foreign process at admission or a foreign process with timeout/OOM remains a STOP.
