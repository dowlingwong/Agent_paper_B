# Independent review — deepthought access record (compute/20261130-17)

**Tip reviewed:** `2ffa1701ab5013cf23f40f6dc8fe082262bf863f` (branch
`compute-20261130-17-deepthought-access`).
**Base:** `origin/main` `09c327977fd91a5d67409a6c206bc9aad95fbbcf`; `git merge-base` is the base and
the tip changes only the report directory (14 files, 873 insertions, no code).

## Checks run

- `git status`, `git log --oneline -3`, `git diff --stat origin/main..HEAD`, `git diff --name-status
  origin/main..HEAD`, `git rev-parse HEAD HEAD^ origin/main`.
- Read `RECORD.md`, `COMMANDS.md`, every file under `captures/`, and `SHA256SUMS.txt`. Recomputed
  `shasum -a 256 captures/*` and compared with `SHA256SUMS.txt`: all 13 capture hashes plus RECORD and
  COMMANDS match.
- Recomputed the free-core field for every `load1` sample with zero and with 16 of our workers.
- Read the task card on `origin/coord/coordinator`; the G6 `Y audit` row and §13 items 18/25 of
  `docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md`; the G6 unit report
  `docs/r1/reports/d3_g1_20261127/D3_G6_AUDIT_20261127.md`; the "queue the G6 launcher" item in
  `reports/20261127-14-g1-adapter-and-g6.md` (on `origin/coord/compute`); and
  `docs/r1/reports/d3a_p8_host_20261128/D3A_P8_HOST_20261128.md` with its review
  `docs/r1/reviews/D3A_P8_HOST_REVIEW_20261128.md`.
- Read `r1/c3/d3/audit.py`, `r1/c3/d3/hpo_runner.py`, `r1/scripts/d3_smoke_engineering.py` and
  `r1/c3/d3/launch*.py` on `origin/main`; ran `git ls-tree`/`git grep` for audit launchers across
  `origin/main`, recent `local-*`/`compute-*` branches, and all refs.

## Findings

### F1 — MAJOR: `free_for_others` is computed with a 16-worker offset when no audit workers are running

`RECORD.md` line 77 reports `29.32` at 15:21 and `33.89–34.77` at 15:32–15:33. The same record says
"Our D.3 audit processes: none", and `captures/snapshot.txt` (15:31:10Z) and `captures/processes.txt`
show no 16 audit workers. `captures/condcheck.sh:49` nevertheless hard-codes
`40.0 - max(0.0, v - 16.0)`, and `captures/cotenancy.log` has no `cpus` or `our_workers` field.

The accepted B.2 convention's `16` is the number of **our** workers already in `load1`; the P8 review
(`D3A_P8_HOST_REVIEW_20261128`, F1) applies `40 - load1` to its pre-launch sample with 0 workers.
With 0 workers here the correct values are:

| Sample | `load1` | Record | Correct (0 workers) |
|---|---:|---:|---:|
| 15:21 | 26.68 | 29.32 | **13.32** |
| 15:31 snapshot | 25.51 | (not used) | **14.49** |
| 15:32:47–15:33:12 | 21.23–22.11 | 33.89–34.77 | **17.89–18.77** |

All corrected values remain ≥10, so the **PASS conclusion survives**; the reported headroom is
overstated by exactly 16 cores and `cotenancy.log` is not the accepted evidence. Fix
`condcheck.sh` to use the actual worker count (0 here), record `cpus` and `our_workers`, regenerate
`cotenancy.log`, and update the RECORD/COMMANDS table and `SHA256SUMS.txt`.

### F2 — MINOR: the 15:21 load/memory figures have no committed capture

`RECORD.md` lines 76 and 81 report `26.68 25.50 26.00; 11/6882` and `MemAvailable 452,035,724 kB`.
No committed capture contains either value; the only snapshot (`captures/snapshot.txt`, 15:31:10Z)
says `25.51 25.74 25.92; 4/6846` and `MemAvailable 449,783,492`. `watch.log` shows a `run.sh` at
15:21:04 that was killed (`rc=143`), which is the likely source, but the record does not disclose it
or commit its output. Add that capture (or use the 15:31 values) and distinguish measured from
inherited numbers. The same provenance gap applies to the 15:32 D-state times (the process capture is
15:31:10/11, not 15:32), "cleared by 15:34Z" (no later capture), and the stale-session ages/command
names (the capture has only pid/state/comm).

### F3 — MINOR: the four R1-SWEEP2-B2-GO conditions are not all re-captured

The only environment capture (`captures/env.txt`) is a 90 s timeout with `env_rc=124` and **no
version output**; `captures/import_probe.txt` gives import times but not Python/package versions.
`captures/harness.txt` gives the HEAD but not `git status --porcelain` / clean status, and there is
no new capture for the authority files or the worker-runtime probe. The record's versions and
"clean harness" rest on the earlier accepted P8 record, not on this round's evidence. A quick
`python -c` version capture and a `git status` capture, or an explicit "inherited from P8" statement,
would make the four-condition PASS auditable.

### F4 — MINOR: SSH/SFTP claims are stronger than the single trace

`captures/ssh_exec_verbose.txt` does support the three decisive facts: publickey authentication,
`exec request accepted on channel 0`, and `channel 0: read failed ... Broken pipe`, followed by
`Killed by signal 15.` It does **not** contain timestamps, so "within ~2 s" and "hangs until killed"
are not measured by the capture. The variant list (`-4`, `-6`, `Compression=no`,
`GSSAPIAuthentication=no`, `PreferredAuthentications=publickey`, `RequestTTY=force`, `-n`) and the
"sftp works" claim have no separate captures. The operational conclusion ("no local cause found") is
supported; "host-side session resets" is an inference, since no server log is available. Add the
variant/SFTP captures or soften those sentences.

### F5 — MINOR: detached-runner disclosure omits the two `run.sh` starts and the hook's residual risk

`captures/watch.log` shows `run_start` at 15:21:04 (`run_pid=2463063`, `run_finish ... rc=143`) and a
second `run_start` at 15:31:09 (`run_pid=2468661`, no finish in the committed log). The RECORD does not
mention either; §6 says "did not start any evidence run". The 15:31 run is the condition check (the
snapshot/cotenancy captures follow it); the 15:21 killed run is unexplained and should be disclosed.
`watch.pid 2462496` is supported by `watch.log` and `processes.txt`, and the `setsid`/stdio design does
make the runner independent of the exec session. But `~/.ssh/rc` is a persistent per-user hook whose
removal is promised, not scheduled or captured, and the permissions of `~/.ssh/rc` and
`/work/dwong/d3a_audit_20261130/` (which receives the executable `ssh_rc_cmd.sh`/`run.sh`) are not
captured. Add the permissions, a removal check, and the run history. "One-shot command channel" is
also reusable per command, not one-shot overall.

### F6 — MINOR: the launcher-absence conclusion is supported, but the inventory check is incomplete and misreported

The substantive claim is supported: no production G6 audit launcher exists on `main` or on any ref I
checked. `r1/c3/d3/audit.py` says "This unit does not parallelise"; `audit_chunk` is sequential;
`hpo_runner.audit_cpu_campaign` is sequential; `launch*.py` are G1 campaign launchers; the only
parallel audit caller is `r1/scripts/d3_smoke_engineering.py` (`ProcessPoolExecutor`, default 4 jobs),
which is ENGINEERING_ONLY and refuses anything but smoke seeds 6301/6302. However, `COMMANDS.md` says
the exact `git grep` returns only `audit.py` and `hpo_runner.py`; the command actually also returns
`r1/scripts/d3_smoke_engineering.py` and the G6/integration tests. The record should name the smoke
driver and explain why it is not the production launcher; a filename-only `audit_chunk.py`/
`audit_launcher.py` check is too narrow.

### F7 — MINOR: §13 item 25 is cited for the wrong requirement

`RECORD.md` says "§13 item 25 requires each missing implementation to be a reviewed tier-E unit."
In R7, item 25 is `last_improving_run` ("audit every kept incumbent"); the tier-E requirement is
§13 item 18 and the paragraph after §12 ("Every unit G1–G8 ... are tier E"). The G6-launcher
requirement is real, but the citation is wrong. Similarly, "No such task card exists in
`tasks/compute/`" is true only for a G6 audit-launcher card: `20261126-02-d3-launcher.md` is a G1
launcher card, and `20261127-23-d3-runner-audit-table.md` is the G6 per-keep audit/integration card.
Say "no G6 audit-launcher card".

## Verdict

`FINAL VERDICT: NOT ACCEPTED @ 2ffa1701ab5013cf23f40f6dc8fe082262bf863f`

**Re-check note.** F1 is the blocking finding. Correcting it is a data/evidence fix, not a new
experiment: with 0 audit workers the values are 13.32 (15:21 load 26.68), 14.49 (15:31 snapshot load
25.51), and 17.89–18.77 (15:32–15:33 samples); the ≥10 PASS is unchanged. A re-review should accept
once `condcheck.sh`, `cotenancy.log`, the RECORD/COMMANDS table and `SHA256SUMS.txt` are regenerated
with the actual `our_workers`, and the F2/F3 provenance gaps are either captured or explicitly
declared inherited from P8. F4–F7 do not change the conclusion and can be handled as disclosed
minors.
