# Compute report 20261130-20 — deepthought access, detached audit runner, D.3a conditions; terminal audit blocked on the missing G6 launcher

**Task:** `compute/20261130-17` (before D.3a chunk 49).
**Base:** `origin/main` `09c327977fd91a5d67409a6c206bc9aad95fbbcf`.
**Task branch:** `compute-20261130-17-deepthought-access` @ **`2ffa1701ab5013cf23f40f6dc8fe082262bf863f`**
(record `docs/r1/reports/deepthought_access_20261130/`, captures + `SHA256SUMS.txt`).
**Review:** pending at the time of this first report; the review file will be added on the task branch.
**Result: no STOP. No cause on our side was found. A detached runner independent of SSH exec is in
place. The R1-SWEEP2-B2-GO / ≥10-free-core conditions pass at the 15:21–15:33Z snapshot. The D.3a
terminal audit is nevertheless blocked: no reviewed 16-worker G6 production launcher exists on
`main` or on the recent branches.**

## 1. SSH exec stalls are host-side

`ssh -vvv -o ControlMaster=no -o ControlPath=none deepthought '/bin/echo …'` authenticates, gets
`exec request accepted on channel 0`, then `read failed … Broken pipe` within ~2 s and hangs until
killed (`captures/ssh_exec_verbose.txt`). The same result with `-4/-6`, `Compression=no`,
`GSSAPIAuthentication=no`, `-tt`, `-n` and stdin `/dev/null`; `sftp` to the same host works. No
client-side cause was found: no ControlMaster socket, `BASH_ENV` unset, stock sshd config/PAM,
SELinux disabled, user `pids.current` 103/3,298,004, 8.2 GB used with no limit, `MemAvailable` 452 GB.
Old `sshd`/`codex`/`feed_loop` processes are sleeping and were not touched. A transient host I/O stall
also put two `conda` processes and one audit-venv `python3` in `D` state at 15:32Z; they cleared by
15:34Z. `/var/log/secure` is root-only, so the exact sshd error is not readable by `dwong`.

## 2. Detached launch path (independent of a live exec session)

`~/.ssh/rc` runs for exec sessions on this host (not SFTP). A one-shot bootstrap starts
`/work/dwong/d3a_audit_20261130/watch.sh` detached; it is alive as pid **2462496**, waits for a `GO`
file, runs `run.sh`, and records `watch.log`, `run.pid`, `run.exit`. A one-shot command channel over a
failing exec attempt was used to capture the environment and to stop two stuck probes. This is
temporary; `~/.ssh/rc` will be removed after the audit. The next round must check `watch.pid` and
`watch.log`.

## 3. Conditions at the snapshot

| Item | Value |
|---|---|
| Load 15:21:04Z | `26.68 25.50 26.00`; `11/6882` |
| Free-for-others (B.2 convention) | **29.32** at 15:21Z; **33.89–34.77** over six samples 15:32:47–15:33:12Z (`cotenancy.log`) |
| ≥10-free-core rule | **PASS** at every sample |
| Co-tenants | 5 sessions (`sweber` ×4, `friemer` ×1); no our D.3 audit process |
| Memory / disk | `MemAvailable` 452,035,724 kB; `/work` 859 G free; `/ceph` 332 T free |
| Audit env / harness | Python 3.13.15 at `/ceph/dwong/r1_prepare_20261025/venv`; harness HEAD `9bb416805175149eb87b71f28d77530572aa4bce` |
| Env import | warm: numpy 3.04 s, pandas 6.74 s, sklearn 29.14 s, scipy 1.05 s; one bounded cold check timed out at 90 s during the I/O stall |

These are current-snapshot values, not a reservation. They must be re-read at the chunk-49 seal; if
they fail, the audit waits (no time limit) and the worker count is not lowered.

## 4. Blocker: the G6 production launcher is missing

The G6 core is on `main` (`r1/c3/d3/audit.py`: `audit_campaign`, `audit_chunk`, `harness_runner`,
seeds/cache/STOP rules). The production launcher is not. Frozen rev 7 §12 lists `G6 Y audit` as
**missing**, and §13 item 25 requires each missing implementation to be a reviewed tier-E unit. The
G6 unit report says the parallel launcher is a later unit; compute report `20261127-14` asked for it
to be queued ("one CPU job per stage/arm/repetition on deepthought, 16 workers, ≥10 free CPUs,
environment and cache record"). No such task card exists and no `audit_chunk.py`/`audit_launcher.py`
is on `main` or the recent `local-*`/`compute-*` branches checked.

Consequence: at chunk 49 the host window and detached runner will be ready, but the audit cannot
start under the signed plan. `audit_chunk` is sequential; the signed 16-worker / ~49-minute
projection needs a parallel launcher with a serialised shared cache and merged `Y_*` rows. The
launcher must also stage the 882 campaign `snapshots/` (≈28 KB each; only snapshots and `keeps/`, not
the full Ada run trees), load `sigma_node` from the pinned constants, write `cotenancy.log`, and seal
the audit root. This is the dependency the coordinator must clear.

## 5. Standing work and IDs

- **G.5 `mlgym_fmnist` `audits-wave2`:** **846 / 1,040** rows at 15:38:55Z, no STOP; tmux
  `g5-a2-mlgym-fmnist-audits2-20261130`, pane 3112052, `g5_tasl.py` 3112066, `audit_g5` 3112427;
  attempt `…/mlgym_fmnist/audits-wave2/chunk-0/attempt-1`; ETA ~16:25Z. The three earlier attempts
  have `SHA256SUMS`; `audits-wave2` does not seal until `NODE_EXIT=0`. Next on exit: `wave-checks
  --wave 2`, `seal-attempt` on the four attempts, `seal-node`, then `mlgym_breakout_minatar`
  `campaigns-wave1` through the reviewed wrapper.
- **TASL-7 proposer:** `g5_tasl.py serve` 3096384, `llama-server` 3096456, GPU 21,587 MiB, 0 %.
- **D.3a a02:** **36/49** chunks finalized, chunk 37 `A0R__openml_sonar__r0` running since
  14:56:51Z; driver 2016823, `llama-server` 2017115; central chunk-49 projection ~22:00Z.
- **Submissions this round:** none. No HTCondor or tmux job was submitted; no intent/submitted record
  was needed. The only detached process is the access runner 2462496.

## 6. What happens next

1. **Coordinator:** card the G6 production launcher (tier E, 16 workers, shared cache, merged rows,
   environment + `cotenancy.log` record) and route it before chunk 49. The audit waits for it.
2. **Compute next round:** finish the G.5 `mlgym_fmnist` seal and launch `mlgym_breakout_minatar`;
   re-read the D.3a chunk count and deepthought conditions; at chunk 49, stage the snapshots and
   launch the audit through the detached runner only if the reviewed launcher is on `main`.
3. **Access:** check `watch.pid` 2462496 / `watch.log`; remove `~/.ssh/rc` after the audit launch.
