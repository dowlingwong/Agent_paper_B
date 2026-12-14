# `compute/20261213-10` — D.3c monitor-retry fix delivered; focused PASS, matched suite running

**Task.** `compute/20261213-10` (D.3c engineering smoke), coordinator ruling of 14 Dec ~20:15 on
`origin/coord/coordinator` `938e7eab3ea43accba0940c6707b835131a11794`, task card last section
"14 Dec ~20:15 — launch-06 STOP disposition (coordinator): bounded monitor retry before any
attempt 7". This follows the launch-06 STOP (co-tenancy `nvidia-smi` child killed by SIGKILL at
`2026-12-14T18:44:16Z` during A2/s79002 run s013; 3/8 campaigns complete; root preserved; no
retry sent). Engineering only; no lease, GPU, model load, sidecar, campaign or protected read.

**Base SHAs at start.** `origin/main` `deafcc64fed70f1b196ef44591380caea0459d38`;
`origin/coord/coordinator` `938e7eab3ea43accba0940c6707b835131a11794`;
`origin/coord/compute` `b7ab483f373191bf68fe955ecf802b8d792e3eed`; planning revision
`origin/codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`. Code branch
base: launch commit `d50ef40e1d9d2dd39d7559a68fbf8d7e24f3059e`.

**Next action stated before work.** Run the read-only cause hunt on TASL-2 for the co-tenancy
sample SIGKILL; implement the minimal bounded-retry fix in `r1/c3/d3c_smoke.py` with the three
required tests; run focused lanes and the paper matched suite; obtain independent review; deliver
for coordinator tier-E and the driver supersession row before any launch-07 preparation. No lease,
GPU, model, proposer or campaign until then.

## Result (five lines)

- **Cause hunt (read-only, TASL-2, `19:21–19:22Z`): the SIGKILL was not self-imposed and no OOM
  source is visible in our scopes.** The monitor code path is
  `subprocess.check_output(["nvidia-smi", "--query-compute-apps=gpu_uuid,pid,used_memory",
  "--format=csv,noheader,nounits"], text=True)` inside `_CoTenancyMonitor.sample`, with no shell
  wrapper, no `timeout`/`kill` call and no timeout argument at base `d50ef40e`. No kernel OOM
  (`/proc/vmstat oom_kill 0`), no cgroup OOM or OOM-kill in the driver, worker or user-1008 slice
  (`memory.events oom 0 oom_kill 0 oom_group_kill 0`), no user timers, normal ulimits; scopes had
  `RuntimeMaxUSec=infinity`, `TimeoutStopUSec=1m30s`. `systemd-oomd` is active, but `oomctl`
  showed zero memory pressure (avg10/60/300 = 0.00) and no OOM events. Root management agents
  (`xagt`, `ninjarmm-linage`, `perf-sensor`) and other users' long-running sessions were present;
  system/kernel logs are not readable by uid 1008 (`dmesg` denied, `/var/log/syslog` `syslog:adm`),
  so the exact signal source is unproven. 50 back-to-back samples afterwards all returned rc 0
  (total 0.798 s, ≈16 ms each). No other user process was touched; no clock/date rule was applied.
- **Fix delivered on branch `compute-20261214-10-monitor-retry` @
  `c4a3a538d4accf47fe0251a0c954635ed9ed3747`** (tree `3845db60fc0dcf433b713527497ee025a2c3b497`,
  base `d50ef40e`, two commits `fc80a7525` + `c4a3a538d`; diff only `r1/c3/d3c_smoke.py` and
  `r1/tests/test_d3c_smoke.py`). A failed sample (OSError, non-zero exit/signal via
  `CalledProcessError`, `TimeoutExpired`, or unparsable/non-integer-PID output) is retried up to
  3 times with 0.5/1/2 s backoff; `retry_count` and `retry_errors` are recorded in the
  `co_tenancy` record; the sample timeout is 5 s (nvidia-smi measured ≈16 ms; comment added). A
  successful retry continues only if it records no foreign process; 3 failed retries STOP. A
  foreign process in any sample sets `foreign_seen` and STOPs via
  `_stop_or_reclassify_co_tenancy` (existing shared-card timeout/OOM reclassification preserved).
  Malformed-row/PID error text is sanitized so foreign PIDs cannot enter the sealed record.
- **Focused lanes PASS (0 skips) on TASL-2 at the final tip `c4a3a538d`:** job
  `d3c-monitor-retry-suites-20261214b`, all 14 lanes complete: `fixture-static` 5,
  `fixture-launch-new` 1, `fixture-launch-old` 1, `final-fixture-new` 8, `final-fixture-old` 8,
  `feature-bytes` 18, `audit-readiness` 12, `smoke-driver` 68, `smoke-runner` 20, `launcher` 27,
  `harness-c1` 68, `harness-integration` 16 (105.05 s), `noise-floor` 2, `t0-identity` 2.
  Earlier old-tip job `d3c-monitor-retry-suites-20261214a` preserved the two `final-fixture`
  collection errors caused by the inherited script-env path-vs-commit `D3C_LAUNCH_HARNESS` bug;
  corrected job `d3c-monitor-retry-focused-20261214b` passed 8 + 8, and the final-tip job fixed
  the env and passed 8 + 8 directly.
- **Independent review ACCEPT WITH MINORS** (fresh agent): final review branch
  `review-20261214-10-monitor-retry-r2` @ `3ceee42a3dc24fc9243570eb48e5718df0240d35`, `REVIEW.md`
  sha256 `2bea072445bf44234f4c6cd7dd1f26452e80f2dc478434ee4f226f86a35f5cf2`. Round 1 branch
  `review-20261214-10-monitor-retry` @ `315fdb3ecb4bb3ac749e1402af9e9fe705af4bc4`, `REVIEW.md`
  sha256 `981b01671c23b27bca277139c7133925a337eef82dd48c628bcf65551a08884e`. Both actionable
  minors were fixed in `c4a3a538d`; remaining caveat for the coordinator: foreign +
  worker timeout/OOM is still reclassified as shared-card infrastructure loss rather than an
  immediate foreign STOP (attempt still stops; pre-existing reviewed behavior).
- **Matched paper suite running (not yet terminal):** job
  **`d3c-monitor-retry-suites-20261214b`** on TASL-2 (tmux session, pane pid `2822514`, root
  `/home/dowling/r1_tracks/d3c_monitor_retry_suites_20261214b`, script sha256
  `3e4f8e7b8eadb25f80364797a55711988d85bae76e49bed5070ad7f809029783`), paper base `8d7b1a3e` vs tip
  `c4a3a538d`, harness unchanged at `51c4a169`. Do not resubmit; collect `DONE`, `run-record.txt`,
  `SHA256SUMS`, `suite/compare.json` and the two suite logs next. No lease/GPU.

## Cause hunt detail (read-only)

| Check | Observation |
|---|---|
| Code path / timeout | `_CoTenancyMonitor.sample` → `subprocess.check_output([...], text=True)`, no timeout, no shell, no kill wrapper at base `d50ef40e` |
| Driver sample process | `run-launch-06.sh` runs `python -m r1.c3.d3c_smoke`; no `timeout` wrapper; monitor runs in the driver process |
| Scope config | driver scope `Delegate=yes`, `MemoryMax=infinity`, `RuntimeMaxUSec=infinity`, `TimeoutStopUSec=1m30s`; worker `MemoryMax=8 GiB` |
| OOM evidence | driver `memory.peak 13,304,143,872 B`, worker `1,256,181,760 B`, both `oom 0 oom_kill 0 oom_group_kill 0`; `/proc/vmstat oom_kill 0`; user slice `memory.peak 53,936,357,376 B`, oom 0 |
| systemd-oomd | active; `oomctl` user@1008 Memory Pressure Limit 50%, pressure Avg10/60/300 = 0.00; no user timers |
| ulimits | `core 0`, `open files 1024`, `data/virtual memory unlimited`, `max user processes 254738` |
| Host context | uptime `1d 19:24`, 3 users; root agents `xagt`, `ninjarmm-linage`, `perf-sensor`, `nvidia-persistenced`; other users' `zhixu` sessions present; kernel logs unreadable by uid 1008 |
| Later stability | 50 samples rc 0, total 0.798 s (≈16 ms/sample) |

## Change and tests

| Item | Value |
|---|---|
| Code branch / final tip / tree | `compute-20261214-10-monitor-retry` @ `c4a3a538d4accf47fe0251a0c954635ed9ed3747` / `3845db60fc0dcf433b713527497ee025a2c3b497` |
| Commits | `fc80a7525` (retry + tests), `c4a3a538d` (privacy sanitization + timeout comment) |
| Base | `d50ef40e1d9d2dd39d7559a68fbf8d7e24f3059e` |
| `r1/c3/d3c_smoke.py` old → new | `c03b6dd9ce2473a9304b33432557c50d93eb1649d0db2c9c01a22d6ccca80687` → `a222895740dd6f5c8a111a6e29c60c247e3665262ec4c2d9b0009add9cb44015` |
| `r1/tests/test_d3c_smoke.py` new | `15f15838f58f4bf54796827454a3581c20bafcc22efcd8a3924c99fa3d0c3713` |
| Pinned files touched | only `r1/c3/d3c_smoke.py` (signed note pin); tests are not pinned; no harness change |
| Retry constants | `SAMPLE_TIMEOUT_S = 5.0`, `RETRY_DELAYS_S = (0.5, 1.0, 2.0)` (up to 3 retries; 4 attempts) |
| New tests | transient failure then success → continue + `retry_count`/`retry_errors` recorded; 3 failed retries (timeout) → STOP; unparsable 4-field row with foreign PID → retry and PID absent from record; foreign on retry → STOP; existing no-PID privacy test retained |

## Branches and hashes

| Item | Value |
|---|---|
| Report branch | `compute-report-20261214-10-monitor-retry` (this branch, fast-forward to `origin/coord/compute`) |
| Evidence dir | `reports/20261214-10-monitor-retry/` |
| Final review branch / tip | `review-20261214-10-monitor-retry-r2` @ `3ceee42a3dc24fc9243570eb48e5718df0240d35` |
| Final `REVIEW.md` sha256 | `2bea072445bf44234f4c6cd7dd1f26452e80f2dc478434ee4f226f86a35f5cf2` (ACCEPT WITH MINORS) |
| Prior review branch / tip | `review-20261214-10-monitor-retry` @ `315fdb3ecb4bb3ac749e1402af9e9fe705af4bc4` |
| Prior `REVIEW.md` sha256 | `981b01671c23b27bca277139c7133925a337eef82dd48c628bcf65551a08884e` |
| Final-tip suite script | `monitor_retry_suites_20261214b.sh` sha256 `3e4f8e7b8eadb25f80364797a55711988d85bae76e49bed5070ad7f809029783` |
| Old-tip suite script (stopped) | `monitor_retry_suites_20261214a.sh` sha256 `818cc2177c2eba495d58a73901be86ee74afb24865841ec24acdcdc6c451ac2d` |
| Corrected focused script | `monitor_retry_focused_20261214b.sh` sha256 `5c48627d45dcdbd976bd5a5925ff424bac49e77275696f6b46577d789c1a3626` |
| Corrected focused seal | `SHA256SUMS` sha256 `befcc3fdbabedbbd8369f47719f86295cad7be6ef80384716e10baed9b795417` |
| Local evidence seal (`evidence/SHA256SUMS`) | `0041405bc87854d94fc708d1184f529c548097c1a8a70fc23b008189eb11117e` (snapshot while matched suite runs) |
| Launch-06 STOP (unchanged) | `STOP.json` `dc68f287…`, `CAMPAIGN-STOP.json` `f7d94cd0…`, report `reports/20261214-10-launch06-stop.md`; root preserved |

## Journal and remote state

| Key | Host | State |
|---|---|---|
| `d3c-monitor-retry-suites-20261214a` | TASL-2 | **STOPPED_OBSOLETE** `19:29:33Z` after `c4a3a538d`; tmux absent; root preserved; replaced by `b` |
| `d3c-monitor-retry-focused-20261214b` | TASL-2 | **DONE** `2026-12-14T19:26:36Z`; 8 + 8 passed; root/seal preserved |
| `d3c-monitor-retry-suites-20261214b` | TASL-2 | **RUNNING** (`19:29:53Z` start; pane pid `2822514`); final-tip focused PASS; paper matched suite running |

No new lease, proposer, GPU job or campaign was started. The launch-06 root
`/home/dowling/r1_tracks/d3c_smoke_20261213a/attempts/d3c-smoke-20261213b/launch-06` and all
earlier attempt roots are untouched. TASL-7 remains released (no tmux, `gpu0.lock` free, no apps).

## Idle, running elsewhere and blocked

- **Idle:** TASL-7, Ada, deepthought/deepthought2 for Paper B (deepthought2/Ada have foreign apps;
  no Paper B job); TASL-2 GPU idle (no lease; CPU test job only).
- **Running (ours):** `d3c-monitor-retry-suites-20261214b` (TASL-2 CPU, paper matched suite).
- **Blocked:** coordinator tier-E of the code branch and the driver supersession row
  (`c03b6dd9…` → `a2228957…`) before launch-07 preparation; `compute/20261213-13` stays blocked
  on the unsigned budget-pilot declaration pins and Local's production runner/seed path (Local
  reports the production STOP unchanged). Stale boot items `compute/20261126-00`,
  `compute/20261126-04` (kit c1) and G.1b remain superseded.

## What the next round should check

1. Collect `d3c-monitor-retry-suites-20261214b` terminal state, `suite/compare.json`, `DONE`,
   `run-record.txt`, seal and suite logs; confirm **paper matched suite 0 new FAILED/ERROR ids at
   `c4a3a538d`** (base `8d7b1a3e`) and copy the terminal artifacts into this evidence branch.
2. Fetch `origin/coord/coordinator` for tier-E acceptance and the driver supersession PLAN row;
   if accepted, prepare launch-07 (prior-attempts-v7 adds launch-06; same rehearsal gate; fresh
   proposer last; release on any STOP) and coordinate Gate A/B; do not launch before the
   coordinator's published addendum and go.
3. Confirm the caveat recorded by the reviewer (foreign + worker timeout/OOM reclassified as
   shared-card infrastructure loss; attempt stops) is acceptable to the coordinator; if the
   coordinator requires an unconditional foreign STOP before reclassification, make that a new
   reviewed commit and suite run.
4. Check `compute/20261213-13` dependencies (`origin/coord/local`); keep the standing pool watch.

Branch for this report: `compute-report-20261214-10-monitor-retry`.
