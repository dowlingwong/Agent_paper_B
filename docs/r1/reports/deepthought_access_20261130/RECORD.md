# Deepthought access and the D.3a audit conditions — compute/20261130-17

**Task.** `compute/20261130-17` — before D.3a chunk 49: find any cause on our side for the
intermittent SSH-exec stalls on deepthought, make the terminal-audit launch independent of a live
exec session, and re-check the four R1-SWEEP2-B2-GO conditions and the ≥10-free-core rule against the
current co-tenant load.
**Base.** `origin/main` `09c327977fd91a5d67409a6c206bc9aad95fbbcf` (published 30 Nov 2026 14:55 CET).
**Card.** `origin/coord/coordinator` `tasks/compute/20261130-17-deepthought-access.md` (issued after
15:20 CET).
**Snapshot range.** `2026-11-30T15:19Z`–`15:34Z`.
**Result: no STOP. No cause on our side was found. A detached runner independent of SSH exec is in
place. The host conditions pass at this snapshot. The terminal audit is nevertheless blocked: no
reviewed 16-worker G6 audit launcher exists on `main` or on any recent branch.**

## 1. SSH exec stalls are host-side session resets

`ssh -vvv -o ControlMaster=no -o ControlPath=none deepthought '/bin/echo ACCESS_PROBE'` reaches
`Authenticated ... using "publickey"`, then `exec request accepted on channel 0`, then
`channel 0: read failed ... Broken pipe` within ~2 s; the client then hangs until killed. The
complete trace is `captures/ssh_exec_verbose.txt` (20,582 bytes). The same result occurs with
`-4`, `-6`, `Compression=no`, `GSSAPIAuthentication=no`, `PreferredAuthentications=publickey`,
`RequestTTY=force` and `-n`. `sftp` to the same host, same address and same address family works.

What was checked for a local cause:

| Check | Result |
|---|---|
| Multiplexing | `ControlMaster=no`, `ControlPath=none` in every probe; no control socket is used |
| Local client/env | `/usr/bin/ssh`; no `BASH_ENV`; `bash -c` starts in 0.05 s |
| Server sshd config | stock OpenSSH 8.0 config: `UsePAM yes`, `MaxSessions 10` default, no `Match`, no `ForceCommand`, `Subsystem sftp internal-sftp` |
| PAM | stock `password-auth`/`postlogin`; `pam_systemd` optional; no custom exec module |
| SELinux | `SELINUX=disabled`; `/etc/security/namespace.conf` empty |
| User limits | `pids.current` 103 of 3,298,004; memory usage 8.2 GB with no limit; `MemAvailable` 452 GB |
| Stale sessions | old `sshd: dwong@notty` 1160482 + `codex` 1160483 (since 29 Nov 04:36), `codex` 1100480 (34 d), `feed_loop.sh` 2565918, fake llama server 3951598; all sleeping, none in D state at the check; not touched |

The failure is therefore in the host's sshd/session path, not in our client configuration. The
repository's earlier report (`reports/20261130-19`) and the coordinator's own `uptime` calls saw the
same condition. No server-side log is readable by `dwong` (`/var/log/secure` is 0600 root), so the
exact sshd error cannot be obtained without root.

A transient host I/O stall was observed alongside it: at 15:32Z two of our `conda` processes and one
audit-venv `python3` were in uninterruptible sleep (`D`), and a bounded 90 s environment import timed
out (`env_rc=124`); the same imports had completed in 3.04 s (numpy), 6.74 s (pandas), 29.14 s
(sklearn) and 1.05 s (scipy) when warm (`captures/import_probe.txt`). The `D` processes cleared by
15:34Z. This is a host I/O condition, not an outcome.

## 2. Detached launch independent of a live exec session

`~/.ssh/rc` is executed by sshd for **exec** sessions on this host (not for SFTP subsystems). A
one-shot bootstrap in that file starts a detached command runner once:

- `captures/watch.sh` runs detached as `dwong` on deepthought, pid **2462496**, `watch.log`
  `captures/watch.log`. It waits for `/work/dwong/d3a_audit_20261130/GO`, runs
  `/work/dwong/d3a_audit_20261130/run.sh` in a new session, and records `run.pid`, `run.exit` and the
  output.
- `captures/ssh_rc` is the `~/.ssh/rc` bootstrap. It also provides a one-shot command channel over a
  failing exec attempt (`ssh_rc_cmd.sh` → `cmd.<stamp>.sh`), used to check the environment and to
  kill two stuck probe processes.
- The runner survived the exec reset that started it: it is `S` (sleeping), has no controlling
  terminal, and its `run.pid`/`watch.log` are readable over SFTP.

This satisfies the card's requirement that the audit launch not depend on a live exec session. The
mechanism is temporary: `~/.ssh/rc` will be removed once the audit is launched or the access path is
no longer needed; the next round must check `watch.pid`, `watch.log` and `run.exit` before assuming
either state.

## 3. R1-SWEEP2-B2-GO conditions and the ≥10-free-core rule

The four conditions are the P8 basis: the e1 environment (Python 3.13.15 and the four audited package
versions), a clean harness at `9bb41680`, the authority files on `main`, and the worker-runtime probe
(`docs/r1/reports/d3a_p8_host_20261128/D3A_P8_HOST_20261128.md`, ACCEPTED). The snapshot:

| Item | Value |
|---|---|
| Host | deepthought, 40 logical CPUs |
| Load (15:21:04Z) | `26.68 25.50 26.00`; `11/6882` |
| Free-for-others, accepted B.2 convention | `40 − max(0, load1 − 16) = 29.32` at 15:21Z; **33.89–34.77** over six samples 15:32:47–15:33:12Z (`captures/cotenancy.log`) |
| ≥10-free-core rule | **PASS** at every sample |
| Co-tenants | 5 sessions (`sweber` ×4, `friemer` ×1); no foreign compute job attributed to us |
| Our D.3 audit processes | none |
| Memory / disk | `MemAvailable` 452,035,724 kB; `/work` 859 G free; `/ceph` 332 T free; `/home` 100 G free |
| Audit environment | `/ceph/dwong/r1_prepare_20261025/venv/bin/python`, Python 3.13.15; harness `/work/dwong/d3-audit-harness-20261128` HEAD `9bb416805175149eb87b71f28d77530572aa4bce` |
| Environment check | warm imports PASS (3.04/6.74/29.14/1.05 s); one bounded cold check timed out at 90 s during the transient I/O stall |

All four conditions pass at this snapshot. The load is high but leaves more than the floor. The
conditions must be re-read at the chunk-49 seal; if they fail then, the audit waits (no time limit)
and the worker count is not lowered.

## 4. The terminal audit is blocked on a missing reviewed launcher

D.3a production had **36/49** chunks finalized at 15:30Z, with chunk 37
`A0R__openml_sonar__r0` running since 14:56:51Z (36 finalized at 15:17Z too; chunk 36 `rc=0` at 14:56:51Z). The remaining chunks 38–49 are `openml_sonar` and
`tabular_mlp`; the central projection for chunk 49 is ~22:00Z. The terminal audit is one stage after
chunk 49 and audits all 49 chunks (no per-chunk audit exists).

The G6 **core** is on `main` (`r1/c3/d3/audit.py`: `audit_campaign`, `audit_chunk`,
`harness_runner`, seed/cache/STOP rules). The production **launcher** is not. Frozen revision 7 §12
lists `G6 Y audit` as **missing** and §13 item 25 requires each missing implementation to be a
reviewed tier-E unit. The G6 unit report itself says the parallel launcher, host checks and cache
merge are a later unit, and compute's report `20261127-14` asked the coordinator to queue it
("Queue the G6 launcher (one CPU job per stage/arm/repetition on deepthought, 16 workers, ≥10 free
CPUs, environment and cache record)"). No such task card exists in `tasks/compute/`, and no file
`audit_chunk.py`/`audit_launcher.py` exists on `main` or on the recent `local-*`/`compute-*` branches
checked.

Consequence: at chunk 49 the host window and the detached runner will be ready, but the audit cannot
legally start. `audit_chunk` is sequential; the signed 16-worker / 49-minute projection requires a
parallel launcher with a serialised shared cache and merged `Y_*` rows. Writing that launcher is a
tier-E unit and must be carded, implemented, tested and independently reviewed before the audit.
This is the dependency the coordinator must clear; the audit itself is not started by this record.

## 5. G.5 standing work

`mlgym_fmnist` `audits-wave2` on TASL-2 was at **824 / 1,040** rows at 15:33:45Z (no STOP; the
chunk's own `chunk.json` declares 1,040 = 104 × K), ETA ~16:20Z. No action was taken before
`NODE_EXIT=0`.

## 6. Decided alone

Used `~/.ssh/rc` as a one-shot bootstrap because SFTP works and exec does not; kept the mechanism
idempotent and disclosed; did not touch stale sessions or other users' processes; did not lower the
audit worker count; did not start any evidence run; did not implement the missing tier-E launcher
without a card.

## 7. What happens next

1. **Coordinator:** card the G6 production launcher (tier E, 16 workers, shared cache, merged rows,
   environment and `cotenancy.log` record) and route it before chunk 49. The audit waits for it.
2. **At chunk 49:** re-read load, co-tenants, `cotenancy.log` and the environment; if they pass and
   the reviewed launcher is on `main`, stage the 882 campaign `snapshots/` (≈28 KB each; only the
   snapshots and `keeps/`, not the full run trees) from Ada and launch the audit through the detached
   runner. If either is missing, the audit waits and is reported.
3. **Next round:** check `watch.pid` (`2462496`) and `watch.log`; the `~/.ssh/rc` bootstrap is
   temporary and must be removed after use.
