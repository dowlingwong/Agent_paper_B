# Deepthought access and the D.3a audit conditions — compute/20261130-17

**Task.** `compute/20261130-17` — before D.3a chunk 49: find any cause on our side for the
intermittent SSH-exec stalls on deepthought, make the terminal-audit launch independent of a live
exec session, and re-check the four R1-SWEEP2-B2-GO conditions and the ≥10-free-core rule against the
current co-tenant load.
**Base.** `origin/main` `09c327977fd91a5d67409a6c206bc9aad95fbbcf` (published 30 Nov 2026 14:55 CET).
**Card.** `origin/coord/coordinator` `tasks/compute/20261130-17-deepthought-access.md` (issued after
15:20 CET).
**Snapshot range.** `2026-11-30T16:00:13Z`–`16:04:40Z` (condition check); the SSH trace was taken at
15:24–15:34Z and re-probed at 16:00–16:01Z.
**Review round.** First review `FINAL VERDICT: NOT ACCEPTED @ 2ffa1701` (F1 blocking, F2–F7 minors).
This revision regenerates the free-core evidence with the actual worker count, replaces uncaptured
numbers with committed captures, and answers F2–F7.
**Result: no STOP. No cause on our side was found. A detached runner independent of SSH exec is in
place. The host conditions pass at this snapshot (13.96–14.40 free cores, all ≥ 10). The terminal
audit is nevertheless blocked: no reviewed 16-worker G6 production launcher exists on `main` or on
any recent branch.**

## 1. SSH exec stalls are host-side session resets

`ssh -vvv -o ControlMaster=no -o ControlPath=none deepthought '/bin/echo ACCESS_PROBE'` reaches
`Authenticated ... using "publickey"`, then `exec request accepted on channel 0`, then
`channel 0: read failed ... Broken pipe`; the command never returns. The complete trace is
`captures/ssh_exec_verbose.txt` (20,582 bytes). Because that trace carries no timestamps, the
duration claim is measured separately in `captures/ssh_variants.txt`: every variant was killed by a
12 s `timeout` (`rc=124`) at 16:00:18–16:01:30Z. The variants are `-4`, `-6`, `Compression=no`,
`GSSAPIAuthentication=no -o PreferredAuthentications=publickey`, `-tt` and `-n`. `sftp` to the same
host, address and address family works; `captures/sftp_check.txt` records an `ls` and a `get` at
16:01:34Z with `rc=0`.

What was checked for a local cause:

| Check | Result |
|---|---|
| Multiplexing | `ControlMaster=no`, `ControlPath=none` in every probe; no control socket is used |
| Local client/env | `/usr/bin/ssh`; no `BASH_ENV`; `bash -c` starts in 0.05 s |
| Server sshd config | stock OpenSSH 8.0 config: `UsePAM yes`, `MaxSessions 10` default, no `Match`, no `ForceCommand`, `Subsystem sftp internal-sftp` |
| PAM | stock `password-auth`/`postlogin`; `pam_systemd` optional; no custom exec module |
| SELinux | `SELINUX=disabled`; `/etc/security/namespace.conf` empty |
| User limits | `pids.current` 103 of 3,298,004; memory usage 8.2 GB with no limit; `MemAvailable` 448.6 GB |
| Stale sessions | old `sshd: dwong@notty` 1160482 + `codex` 1160483 (since 29 Nov 04:36), `codex` 1100480 (34 d), `feed_loop.sh` 2565918, fake llama server 3951598; all sleeping, none in D state at the check; not touched |

The failure is in the host's sshd/session path, not in our client configuration. The repository's
earlier report (`reports/20261130-19`) and the coordinator's own `uptime` calls saw the same
condition. No server-side log is readable by `dwong` (`/var/log/secure` is 0600 root), so the exact
sshd error is an inference from the client trace, not a server-log fact.

A transient host I/O stall was observed alongside it: at 15:32Z two of our `conda` processes and one
audit-venv `python3` were in uninterruptible sleep (`D`), and a bounded 90 s environment import timed
out (`env_rc=124`); the same imports had completed in 3.04 s (numpy), 6.74 s (pandas), 29.14 s
(sklearn) and 1.05 s (scipy) when warm (`captures/import_probe.txt`). The `D` processes cleared by
15:34Z. At 16:00Z the package import again exceeded the 180 s bound (`captures/env.txt`,
`env_rc=124`), so the package versions in §3 are inherited from P8 rather than re-measured here.

## 2. Detached launch independent of a live exec session

`~/.ssh/rc` is executed by sshd for **exec** sessions on this host (not for SFTP subsystems). A
bootstrap in that file starts a detached command runner:

- `captures/watch.sh` runs detached as `dwong` on deepthought, pid **2462496** (`watch.pid`),
  `captures/watch.log`. It waits for `/work/dwong/d3a_audit_20261130/GO`, runs
  `/work/dwong/d3a_audit_20261130/run.sh` in a new session, and records `run.pid`, `run.exit` and
  the output.
- `captures/ssh_rc` is the `~/.ssh/rc` bootstrap. It also provides a repeatable command channel over
  a failing exec attempt (`ssh_rc_cmd.sh` → `cmd.<stamp>.sh`). It is not one-shot overall: each
  installed command file is consumed once.
- The runner survived the exec reset that started it: it is `S` (sleeping), has no controlling
  terminal, and its `run.pid`/`watch.log` are readable over SFTP.

`captures/watch.log` records the full run history, including the two starts omitted by the first
record:

| Start (UTC) | Script | Exit | Purpose |
|---|---|---|---|
| 15:21:04 | `run.sh` | **143** (killed at 15:22:48) | first condition check; killed rather than allowed to hang on a cold import |
| 15:31:09 | `run.sh` | 0 | condition check (the 15:31 snapshot) |
| 15:44:04 | `run.sh` | 0 | corrected free-core check (`condcheck3`) |
| 16:00:13 | `run.sh` | 0 | this record's condition check (`condcheck4`) |

No evidence run, campaign, audit or label read was started by any of these; all four are read-only
engineering condition checks. `captures/perms.txt` records the permissions: `~/.ssh/rc` is `0644`
(641 bytes), the base directory is `0755`, and `watch.sh` is `0644`.

The mechanism is temporary and its removal is scheduled, not open-ended: `~/.ssh/rc` is removed
immediately after the audit `GO` is consumed and `run.pid` is recorded; the audit launch record
captures the removal check (`test ! -e /home/dwong/.ssh/rc`). The next round must check `watch.pid`,
`watch.log` and `run.exit` before assuming either state.

## 3. R1-SWEEP2-B2-GO conditions and the ≥10-free-core rule

The four conditions are the P8 basis: the e1 environment (Python 3.13.15 and the four audited package
versions), a clean harness at `9bb41680`, the authority files on `main`, and the worker-runtime probe
(`docs/r1/reports/d3a_p8_host_20261128/D3A_P8_HOST_20261128.md`, ACCEPTED). This round re-captures the
host load, the clean harness and the interpreter; the package versions, authority files and
worker-runtime probe are explicitly **inherited from P8** (`captures/authority.txt`).

| Item | Value (16:00–16:04Z) |
|---|---|
| Host | deepthought, 40 logical CPUs |
| Load (16:00:13Z) | `19.87 20.91 22.25`; `4/6838` |
| Cores left to other users | **13.96–14.40** over six samples 16:04:14–16:04:39Z (`captures/cotenancy.log`): `cpus=40`, `our_workers=0`, `free_for_others = 40 − max(0, load1 − 0)` |
| ≥10-free-core rule | **PASS** at every sample |
| Co-tenants | 5 sessions (`sweber` ×4, `friemer` ×1); no foreign compute job attributed to us |
| Our D.3 audit processes | none |
| Memory / disk | `MemAvailable` 448,600,044 kB; `/work` 859 G free; `/ceph` 332 T free; `/home` 100 G free |
| Audit environment | `/ceph/dwong/r1_prepare_20261025/venv/bin/python`, Python 3.13.15 (measured) |
| Harness | `/work/dwong/d3-audit-harness-20261128`, clean, HEAD `9bb416805175149eb87b71f28d77530572aa4bce`; `configs` tree `7f8de4ed…`, `src/autoresearch` tree `e574c7d3…`; `uv.lock` sha256 `dd42d018…` (`captures/harness.txt`) |
| Environment check | interpreter version PASS; warm-import probe inherited from P8 (numpy 3.04 s, pandas 6.74 s, sklearn 29.14 s, scipy 1.05 s). A cold package import exceeded the 180 s bound at 16:03Z (`env_rc=124`) |

**Correction from the first review (F1).** The first record computed
`40 − max(0, load1 − 16)` with 16 hard-coded in `condcheck.sh` while no audit workers were running.
The accepted B.2 convention's 16 is the number of **our** workers already in `load1`; with 0 workers
the correct value is `40 − load1`. The first record's 29.32/33.89–34.77 were therefore 16 cores too
high. The corrected script takes `our_workers` from the environment, records `cpus` and
`our_workers` in every sample, and the fresh samples are 13.96–14.40. The PASS conclusion does not
change.

**Correction from the first review (F2).** The first record's 15:21 load/memory figures had no
committed capture; the killed 15:21 run is now disclosed in §2 and the table above uses only the
16:00–16:04 captures. The 15:31 and 15:44 checks are also disclosed through `captures/watch.log`.

The load is high but leaves more than the floor. The conditions must be re-read at the chunk-49 seal;
if they fail then, the audit waits (no time limit) and the worker count is not lowered.

## 4. The terminal audit is blocked on a missing reviewed launcher

D.3a production had **38/49** chunks finalized at 15:39:28Z, with chunk 38
(`A1__openml_sonar__r0`) running since 15:39:28Z. The remaining chunks are `openml_sonar` and
`tabular_mlp`; the driver's central projection for chunk 49 was ~22:00Z at the previous read. The
terminal audit is one stage after chunk 49 and audits all 49 chunks (no per-chunk audit exists).

The G6 **core** is on `main` (`r1/c3/d3/audit.py`: `audit_campaign`, `audit_chunk`,
`harness_runner`, seed/cache/STOP rules). The production **launcher** is not. Frozen revision 7 §12
lists `G6 Y audit` as **missing**. The tier-E requirement for missing implementations is §13 item 18
and the paragraph after §12 ("Every unit G1–G8 ... are tier E"), **not** §13 item 25 (which is
`last_improving_run`, "audit every kept incumbent"). The G6 unit report says the parallel launcher,
host checks and cache merge are a later unit, and compute report `20261127-14` asked the coordinator
to queue it ("Queue the G6 launcher (one CPU job per stage/arm/repetition on deepthought, 16 workers,
≥10 free CPUs, environment and cache record)").

No G6 audit-launcher task card exists in `tasks/compute/`. (There are G1-launcher and G6
audit/integration cards: `20261126-02-d3-launcher.md` and `20261127-23-d3-runner-audit-table.md`; the
missing card is specifically the G6 production audit launcher.) The inventory also finds the
engineering smoke driver `r1/scripts/d3_smoke_engineering.py`, which uses a
`ProcessPoolExecutor` but is ENGINEERING_ONLY and refuses anything but smoke seeds 6301/6302; it is
not the production launcher. `audit_chunk` and `hpo_runner.audit_cpu_campaign` are sequential.

Consequence: at chunk 49 the host window and the detached runner will be ready, but the audit cannot
legally start. The signed 16-worker / ~49-minute projection needs a parallel launcher with a
serialised shared cache and merged `Y_*` rows. Writing that launcher is a tier-E unit and must be
carded, implemented, tested and independently reviewed before the audit. This is the dependency the
coordinator must clear; the audit itself is not started by this record.

## 5. G.5 standing work

`mlgym_fmnist` `audits-wave2` on TASL-2 was at **950 / 1,040** rows at ~16:01Z (no STOP; the
chunk's own `chunk.json` declares 1,040 = 104 × K). No action was taken before `NODE_EXIT=0`.

## 6. Decided alone

Used `~/.ssh/rc` as a bootstrap because SFTP works and exec does not; kept the mechanism
idempotent and disclosed; did not touch stale sessions or other users' processes; did not lower the
audit worker count; did not start any evidence run (only read-only engineering condition checks);
did not implement the missing tier-E launcher without a card.

## 7. What happens next

1. **Coordinator:** card the G6 production launcher (tier E, 16 workers, shared cache, merged rows,
   environment and `cotenancy.log` record) and route it before chunk 49. The audit waits for it.
2. **At chunk 49:** re-read load, co-tenants, `cotenancy.log` and the environment; if they pass and
   the reviewed launcher is on `main`, stage the 882 campaign `snapshots/` (≈28 KB each; only the
   snapshots and `keeps/`, not the full run trees) from Ada and launch the audit through the detached
   runner. If either is missing, the audit waits and is reported.
3. **Cleanup:** remove `~/.ssh/rc` immediately after the audit `GO` is consumed; record the removal
   check. The next round checks `watch.pid` (`2462496`), `watch.log` and `run.exit`.
