# Commands and captures — compute/20261130-17

All probes are read-only; no evidence run, no label or evaluation value, no other user's process.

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

Variants tried: `-4`, `-6`, `-o Compression=no`, `-o GSSAPIAuthentication=no`,
`-o PreferredAuthentications=publickey`, `-tt`, `-n`, stdin `/dev/null`. All hang after the exec
request. `sftp` to the same host and address family works.

## Detached runner

- `captures/ssh_rc` is installed as `/home/dwong/.ssh/rc` (0644). It starts
  `/work/dwong/d3a_audit_20261130/watch.sh` once and gives a one-shot command channel.
- `captures/watch.sh` is the detached runner; pid 2462496; log `captures/watch.log`.
- The trigger is any failing `ssh deepthought ...` exec attempt (the rc runs before the reset).
- `GO` + `run.sh` under `/work/dwong/d3a_audit_20261130/` run the command; `run.pid`, `run.exit`,
  and `run.<stamp>.out` record it.

## Condition check

The safe check (`captures/condcheck.sh`) writes `snapshot.txt`, `processes.txt` (from
`/proc/<pid>/status` + `comm`, never `ps` or `cmdline`), `env.txt`, `harness.txt` and
`cotenancy.log`. The accepted free-core convention is `40 − max(0, load1 − 16)`.

Captured values at 15:21–15:33Z:

```
loadavg 26.68 25.50 26.00 11/6882
MemAvailable 452035724 kB
free_for_others 29.32 (15:21Z), 33.89–34.77 (15:32:47–15:33:12Z)
5 co-tenant sessions: sweber x4, friemer x1
harness HEAD 9bb416805175149eb87b71f28d77530572aa4bce
```

## Audit launcher check

```sh
git ls-tree -r --name-only origin/main | grep -E '^r1/(c3/d3/)?(audit_chunk|audit_launcher)'
# no output
git grep -n 'audit_chunk\|audit_campaign' origin/main -- 'r1/**/*.py'
# r1/c3/d3/audit.py (core only), r1/c3/d3/hpo_runner.py (HPO caller)
```

Frozen revision 7 §12: `G6 Y audit` — `missing`; §13 item 25: each missing implementation is a
reviewed tier-E unit. Compute report `20261127-14` §"Needs from the coordinator" item 2 asks for the
G6 launcher to be queued.
