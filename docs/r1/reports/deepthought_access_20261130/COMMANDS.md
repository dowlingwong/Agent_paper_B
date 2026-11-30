# Commands and captures — compute/20261130-17

All probes are read-only; no evidence run, no label or evaluation value, no other user's process.
This revision answers the first review's findings F1–F7; the changed items are marked.

## SSH exec failure

```sh
ssh -vvv -o ControlMaster=no -o ControlPath=none -o ConnectTimeout=10 -o BatchMode=yes \
  deepthought '/bin/echo ACCESS_PROBE'
```

Captured in `captures/ssh_exec_verbose.txt`. The decisive lines:

```
debug1: Authenticated to deepthought.etp.kit.edu (...) using "publickey".
debug2: exec request accepted on channel 0
debug2: channel 0: read failed rfd 6 maxlen 32768: Broken pipe
```

The trace has no timestamps. A separate timed run (`captures/ssh_variants.txt`, 16:00:18–16:01:30Z)
runs the variants `-4`, `-6`, `-o Compression=no`,
`-o GSSAPIAuthentication=no -o PreferredAuthentications=publickey`, `-tt` and `-n`. Every variant was
killed by a 12 s `timeout` with `rc=124`; none returned. `sftp` to the same host works
(`captures/sftp_check.txt`, `ls` and `get` both `rc=0`).

## Detached runner

- `captures/ssh_rc` is installed as `/home/dwong/.ssh/rc` (0644). It starts
  `/work/dwong/d3a_audit_20261130/watch.sh` if needed and consumes `ssh_rc_cmd.sh` once per installed
  command file. It is repeatable per command, not one-shot overall.
- `captures/watch.sh` is the detached runner; pid 2462496; full history in `captures/watch.log`
  (15:21 `rc=143`, 15:31 `rc=0`, 15:44 `rc=0`, 16:00 `rc=0`).
- The trigger is `GO` under `/work/dwong/d3a_audit_20261130/`; the runner consumes `run.sh` and
  records `run.pid`, `run.exit` and `run.<stamp>.out`.
- `captures/perms.txt` records the permissions of `~/.ssh/rc`, the base directory and `watch.sh`.

## Condition check (review F1/F2/F3)

`captures/condcheck.sh` is the corrected check. It takes `CPUS`/`OUR_WORKERS` from the environment and
records both in every sample:

```sh
OUR_WORKERS=0 bash condcheck.sh
```

The accepted free-core convention is `free_for_others = cpus − max(0, load1 − our_workers)`. The
first record hard-coded 16 workers while none were running; this revision uses `our_workers=0`.

The 16:00:13–16:04:40Z run wrote `snapshot.txt`, `processes.txt`, `env.txt`, `harness.txt`,
`authority.txt`, `cotenancy.log`, `perms.txt` and `run.log`. Captured values:

```
snapshot 16:00:13Z: loadavg 19.87 20.91 22.25 4/6838; MemAvailable 448600044 kB
cotenancy 16:04:14–16:04:39Z: cpus 40, our_workers 0, load1 25.60–26.04,
                             free_for_others 13.96–14.40, ok true
harness: HEAD 9bb416805175149eb87b71f28d77530572aa4bce, status clean,
         configs tree 7f8de4ed…, src/autoresearch tree e574c7d3…,
         uv.lock sha256 dd42d018…
env: Python 3.13.15; package import exceeded 180 s (env_rc=124), so the
     package versions are inherited from P8 (sklearn 1.8.0, numpy 2.4.4,
     pandas 3.0.3, scipy 1.17.1)
authority.txt: authority files and the worker-runtime probe explicitly inherited from P8
```

The 15:21, 15:31 and 15:44 runs are disclosed in `captures/watch.log`; only the 16:00 captures are
used in the record's condition table.

## Audit launcher check (review F6/F7)

```sh
git ls-tree -r --name-only origin/main | grep -E '^r1/(c3/d3/)?(audit_chunk|audit_launcher)'
# no output
git grep -n 'audit_chunk\|audit_campaign' origin/main -- 'r1/**/*.py'
# r1/c3/d3/audit.py (core only)
# r1/c3/d3/hpo_runner.py (sequential HPO caller)
# r1/scripts/d3_smoke_engineering.py (ENGINEERING_ONLY parallel smoke driver; refuses
#   anything but smoke seeds 6301/6302; not the production launcher)
# plus the G6/integration tests
git ls-tree -r --name-only origin/coord/coordinator | grep '^tasks/compute/'
# no G6 production audit-launcher card; 20261126-02 is a G1 launcher and
# 20261127-23 is the G6 per-keep audit/integration card
```

Frozen revision 7 §12: `G6 Y audit` — `missing`. The tier-E requirement for a missing implementation
is §13 item 18 and the paragraph after §12 ("Every unit G1–G8 ... are tier E"); §13 item 25 is
`last_improving_run`. Compute report `20261127-14` §"Needs from the coordinator" item 2 asks for the
G6 launcher to be queued.
