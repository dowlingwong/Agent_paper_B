# `compute/20261213-10` — round close: launch-05 running elsewhere; next checkpoint 6.2 GPU-h

**Task.** `compute/20261213-10` (D.3c engineering smoke, attempt 5). Base `origin/main`
`13d12cfcdd9f6821b33e51e923a5f603bbebda8c`, `origin/coord/coordinator`
`3d7c78d2f0178a0c144c2c31a6e935944189d3de`.

**Running elsewhere (do not resubmit).** `d3c-smoke-launch-05-20261214a` — TASL-2, tmux `d3c-l05`
pane `2125973` inside `d3c-smoke-launch05-driver-20261214a.scope`; `run-launch-05.sh` pid `2146205`,
driver pid `2146224`; attempt root
`/home/dowling/r1_tracks/d3c_smoke_20261213a/attempts/d3c-smoke-20261213b/launch-05`; driver log
`…/launch-05.driver.log`. Journal key `d3c-smoke-launch-05-20261214a` is `submitted`. One invocation;
**no retry, no second launch**.

**Progress at this close.** Sidecar loaded; campaign `A0/mlgym_fmnist/s79001` is consuming charged
worker runs (`run_record.json` count is in the watcher line). This is past the launch-04c preexec STOP.
Proposer on TASL-7 pid `3443900` untouched.

**GPU-hour checkpoint (6.2).** A read-only watcher estimates cumulative held GPU-h as
`4.78 (baseline through launch-04c) + (now − 2026-12-14T09:08:11Z proposer) + (now − 09:48:15Z worker)`.
It appends one line per minute to
`…/attempts/d3c-smoke-20261213b/gpu_h_watch.log` and writes
`…/attempts/d3c-smoke-20261213b/GPU_H_6_2_CROSSED` once. Readings: `09:51:08Z` = `5.5439`, `09:56:08Z`
= `5.7106` (proposer `0.7992`, worker `0.1314`, 17 worker run records), so the crossing is expected near
**10:11Z**. At `09:58Z` the driver was alive (08:04 elapsed), 18 run records, no `CAMPAIGN-STOP.json`. **The next round must read the
marker/log and publish the required short "6.2 GPU-h reached" report at once**, then keep polling to
terminal.

**Idle.** TASL-2 GPU has only this run; deepthought/ETP and Ada have no Paper B job; TASL-7 has only the
bound proposer. No other compute card is runnable without conflicting with this signed run.

**Blocked.** Nothing in this task. Final per-campaign report waits on the driver's terminal state.

Branch: `compute-report-20261214-10-launch05`.
