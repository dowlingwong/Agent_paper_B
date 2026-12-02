# Independent review — E2 route label-free failure-injection preflight `a54df696d`

Reviewer identity: a fresh independent reviewer (`e2-preflight-reviewer`) who did **not** write the
record under review, the fix, or the preflight driver. I reviewed the record branch read-only and did
not modify it. Worktree: `.worktrees/e2-preflight-review-a54`, branch
`compute-20261202-05-e2-preflight-a54-review` (same tree as the record tip).

- **Record branch under review:** `compute-20261202-05-e2-preflight-a54`
  @ `82580baf9f4cee2f46d3cb1605f56eda40f497de`
  (`compute/20261202-05: bind the E2 preflight record to merged main f3dc7fe1`).
- **Record files:** `docs/r1/reports/e2_route_recovery_20261202/E2_ROUTE_PREFLIGHT_A54_20261202.md`
  and `E2_ROUTE_PREFLIGHT_A54_20261202.json`. Context: `E2_ROUTE_RECOVERY_FIX_20261202.md`.
- **Code under test:** `compute-20261202-05-e2-recovery-fix` @
  `a54df696d27338700318e869823ee171fc8cdfc8`; `paperC/src/paperc/e2_route.py` blob
  `97f0a441ef760e25cdde9269dbe13a416722b99b`
  (`b76038bfff832472d8a8cd300d112499a7f9f8b67b642d76432768e25b62ac3d`).
- **Published main:** `origin/main` @ `f3dc7fe1139f82d3e66f9416bc37a212ee666fe5`;
  `a54df696d` is an ancestor and `git diff --quiet a54df696d f3dc7fe1 -- paperC/` is empty.
  (The local `main` ref in this clone is stale at `b17e5aa8d`; `origin/main` is `f3dc7fe1`.)

## Verdict

**ACCEPTED WITH MINORS.**

The record's core **PASS** claim is supported by the raw receipts, state files, transcript and host
metadata: brief loss recovered on the same route and identity with the remote `-R` pid unchanged;
persistent loss revoked admission as a `resource` stop at the 20 s bound and the supervisor exited 3.
The **no-charge / no-call / no-job** claim is also supported: no a02 attempt root, scratch, seal,
dispatch admission, roster claim or E2 process exists, and only the inert Ada fixture is present.

The findings below are record-accuracy/completeness minors. The most important is **F1**: the record's
"15.5 s full outage-to-ready" is measured from the *end* of the 5 s kill loop, not from the raw
`injection_started`, and the note does not state the ~10 s effective watcher clear window. The PASS is
not contradicted (the supervisor's own deadline was met and it published `ready`), but the timing
statement and margin must be corrected before the reissue note is signed.

## Exact evidence and recomputed hashes

All recomputed by me on 2026-12-02 from the local preflight directory and the read-only remote hosts.

| Evidence | Recomputing command | sha256 |
|---|---|---|
| `.e2-preflight-20261202-a54/result.json` (raw) | `shasum -a 256 result.json` | `14ee4c2fcc94398346877dafa4c081051e7e56932bbf642dcf98e8470ed21d00` |
| committed `E2_ROUTE_PREFLIGHT_A54_20261202.json` | `shasum -a 256 …json` | `14ee4c2fcc94398346877dafa4c081051e7e56932bbf642dcf98e8470ed21d00` |
| remote `receipts/admission_a54_brief.json` | `ssh deepthought2 sha256sum …` | `868402d8d8e432279c8224e7c7437cb8b20c3e141330f1d1f5c8a1bba2eb0203` |
| remote `receipts/admission_a54_persist.json` | same | `139bec0506149e19c360a90112cdbde642d1c09e703d57a7cee74f99fd45d862` |
| remote `supervisor_a54_brief.json` | same | `53802b1bdb8a0179d21a3d7068db91d8c867510c7ba1d06d1bfa7bffb3c64b05` |
| remote `supervisor_a54_persist.json` | same | `bb56262419d9bffdf8d9b076dc73f78db0a979587252a9dc27001cdbe7a97cfa` |
| local `supervisor_brief.log` | `shasum -a 256` | `fee5af6fe41f1a2d6fa3a801ac5522eb55aabf4afae49ae1f129033cab42b921` |
| local `supervisor_persist.log` | `shasum -a 256` | `6b524e8309a64a5262e5a0d99906672cefb9fd7a4b3088a06a155b55eea4e69d` |
| identity `brief` / `persist` | `shasum -a 256`, remote `sha256sum` | `56d9964c7207da890b72496c83d798acb9d8f8312d11f68196fe466aed3132c2` / `92c47433b34e90c361e3b1db384c4905816393c2a11d5f523b4e21166f15803c` |
| `paperC/src/paperc/e2_route.py` on Mac and deepthought2 | `shasum`, `ssh … sha256sum` | `b76038bfff832472d8a8cd300d112499a7f9f8b67b642d76432768e25b62ac3d` |
| `paperC/scripts/e2_route_supervisor.py` | git blob + `shasum` | `a029fed7ee406cebafe23949e6513f94a5dd768b911712c5eeb75a42aaaaf0f1` |
| `paperC/scripts/e2_route_watch.py` (remote) | `ssh … sha256sum` | `3b401ba40d8da9500765b5baf50f1a44b694be76a331ea7aada1a3811b4a9b57` |

Git identity checks:

```text
git cat-file -p 97f0a441ef760e25cdde9269dbe13a416722b99b | shasum -a 256
  -> b76038bfff832472d8a8cd300d112499a7f9f8b67b642d76432768e25b62ac3d
git rev-parse a54df696d f3dc7fe1
  -> a54df696d27338700318e869823ee171fc8cdfc8 / f3dc7fe1139f82d3e66f9416bc37a212ee666fe5
git merge-base --is-ancestor a54df696d f3dc7fe1   -> true
git diff --quiet a54df696d f3dc7fe1 -- paperC/    -> rc 0 (empty)
git diff --name-status a54df696d f3dc7fe1 -- paperC/ -> empty
```

All four relevant `paperC/` blobs are identical between `a54df696d` and `f3dc7fe1`:
`e2_route.py` `97f0a441…`, `e2_route_supervisor.py` `6c9fbef7…`, `e2_route_watch.py`
`9b61dab5…`, `test_e2_route.py` `f622b486…`. The only non-`paperC/` change between the two commits is
the R4 review document, so the preflight does cover the merged code byte for byte.

## What I independently checked

### Raw brief sequence

From `transcript.log`, `result.json`, `supervisor_brief.json` and the remote receipt:

- `07:57:07.957Z` ready, generation 1, hops local `13107` / remote `13108`.
- raw `injection_started = 1796198227.9583` = `07:57:07.958Z`; the `inject` log line is
  `07:57:12.992Z`, the end of the 5 s kill loop.
- rows at `07:57:17.624` (`hold`, generation 2, `route recovery in progress`), `07:57:21.356`
  (`hold`), `07:57:24.903` (supervisor `ready`, hops local `13831` / remote `13108`), and
  `07:57:28.447` (receipt `ready`, generation 2).
- `final_sup` checked `07:57:22.089Z`, state `ready`, `identity_ok: true`, hops `{local: 13831,
  remote: 13108}`; `final_receipt` checked `07:57:27Z`, `route_state: ready`, generation 2.
- `recovered: true`, `remote_pid_unchanged: true`, `generation_advanced: true`, `passed: true`.
- The remote `-R` pid `13108` is unchanged; only the local `-L` leg was replaced (`13107` → `13831`).

### Raw persistent sequence

- `07:57:58.082Z` ready, generation 1, hops local `14221` / remote `14222`;
  raw `injection_started = 1796198278.0826` = `07:57:58.082Z`.
- the 26 s kill loop ends with the `inject` log at `07:58:24.278Z`.
- receipt `supervisor_a54_persist.json` checked `07:58:25.025Z`, state `revoked`,
  `revocation_kind: resource`, reason `route did not recover within 20 s`, hops
  `{local: 14586, remote: 14222}`; `supervisor_exit: 3`.
- `admission_a54_persist.json` checked `07:58:19Z`, `route_state: revoked`,
  `revocation_kind: resource`, `route_reason: route recovery exceeded 20 s`, generation 2.
- driver row at `07:58:26.959Z` observed the watcher revocation; row at `07:58:30.673Z` observed the
  supervisor revocation. The remote pid `14222` was not replaced.

### Attempt 1

`attempt1/transcript.log` stops at `07:55:11.918Z`; the brief start logged
`FAILED_TO_ADMIT` at `07:55:06.740Z`. `attempt1/admission_a54_brief.json` is `revoked` with
`revocation_kind: resource` and the recorded 15 s Ada identity-probe timeout. There is no `ready` or
`inject` line in the preserved attempt-1 trace. The record's brief-attempt-1 statement is supported;
see F5 for the aborted persist start.

### Remote host / no-charge checks

- `tmux list-sessions` on deepthought2: only unrelated `jepa_a10_guard_d2`,
  `mem_sample_G1_jobA`, `mem_sample_G1_jobB`; **no** `e2-a54-watch-*` or `e2-a54-sup-*`.
  `pgrep -af 'paperc_digits_e2|e2_pilot_run|e2_route'` matched only the shell command itself.
- `tmux list-sessions` on `ada_server` (`ucrtasl`): only `e2-preflight-endpoint-20261202`
  (the inert fixture session). `pid 1611186` is
  `python3 /data1/zli538/e2_preflight_20261202/endpoint.py`; no `e2-a54-lease` session remains.
- Ada GPU apps are unrelated ray/openpi processes of other jobs; no E2/preflight GPU process.
- The a02 paths are **absent**:
  `/ceph/dwong/paperc_digits_e2/20261201T1430Z-a02`,
  `/tmp/paperc_digits_e2_20261201T1430Z-a02`,
  `/ceph/srv/dwong/paperb/paperc_digits_e2/20261201T1430Z-a02`,
  `/ceph/dwong/paperc_digits_e2_dispatch_20261201T1430Z-a02`.
  `/ceph/dwong/paperc_digits_e2/` contains only the a01 root and `roster.lock` (mtime
  `2026-12-01 20:16:54 +0100`, before the preflight). The a02 identity files have no
  `roster_lock_path`. There is no a02 dispatch `admission.json`.
  This is the metadata basis for "no attempt root / roster claim / manager call / CPU execution /
  charge / label / audit row"; no sealed output or measurement output was opened.
- The Ada `lease.lock` exists (inert); its tmux holder was released. The endpoint fixture is the only
  preflight process left.

## Findings

### F1 (minor, record accuracy) — the "15.5 s full outage-to-ready" is not the injection-start interval

The record's brief table says `07:57:12.99 injected` and `07:57:28.45 watcher ready`, then concludes
"the full outage-to-ready interval was 15.5 s, inside the 20 s window". `07:57:12.992` is the
`inject` log line at the **end** of the 5 s kill loop. The raw `injection_started` is
`07:57:07.958Z`, so the injection-start-to-watcher-ready interval is **20.489 s**, not 15.5 s
(`1796198248.447 − 1796198227.958`). The kill loop logs only its end and the kill count; the first
successful `pkill` time is not recorded, so the exact outage start cannot be reconstructed from the
committed evidence. The supervisor's own 20 s deadline is absolute from its first
detected failure, and it was met: its state file was `ready` at `07:57:22.089Z` (observed at
`07:57:24.903Z`), 14.1–16.9 s after injection start. So the recovery PASS is supported, but the
record should state the true intervals and the basis, not present the kill-loop-end interval as the
full outage. This also matters because the watcher's effective clear window is ~10 s (two consecutive
successes among at most three recovery polls), not 20 s; the record does not state it, although R2 M3
required the ~10 s effective window to be recorded. The margin in this run was narrow (the watcher
cleared at generation 2; the first observed hold was already `07:57:17.6`), so "15.5 s inside 20 s"
overstates the available margin.

### F2 (minor, record accuracy) — the supervisor reason is not the same string as the watcher reason

The record says the supervisor revoked with "the same reason" / `route recovery exceeded 20 s`. The
raw `supervisor_a54_persist.json` reason is `route did not recover within 20 s`; the watcher receipt
reason is `route recovery exceeded 20 s`. Both are `resource`, and the substantive stop is correct,
but the record's "same reason" and the acceptance-table wording should distinguish the two fields.

### F3 (minor, evidence completeness) — the committed remote brief receipt ends in `hold` generation 3

The remote `receipts/admission_a54_brief.json` (hash `868402…`, which the record cites) is not the
`ready` generation-2 snapshot used by `result.json`. It was overwritten after the case: it now shows
`route_state: hold`, generation 3, `route_reason: forwarded probe failed`, checked
`07:57:34Z`, because the watcher outlived the supervisor by a few seconds during cleanup. The
`result.json` `brief.final_receipt` preserves the `ready` generation-2 snapshot (checked
`07:57:27Z`), and the record's "no revocation" is still true, but the record should say that the
committed remote receipt is the cleanup hold, not the PASS snapshot.

### F4 (minor, R4 M1 data request not met) — no first post-restart `restart_target()` timestamp

R4 M1 asked the next label-free preflight to record "the real time of the first post-restart
`restart_target()` relative to `local_restart_grace_until` so M1 is settled with data, not estimates."
The record records the outcome (the `-R` pid stayed `13108` and only the local leg was replaced), which
supports the grace, but it does not record the supervisor's first post-restart `restart_target()`
timestamp or the `local_restart_grace_until` value. The supervisor log contains only
`connect_to … failed.` lines; there is no spawn-order/trace. If M1 is to be closed with the specific
data R4 requested, the record needs that timestamp (or an explicit statement that no second
`restart_target()` occurred before `ready` and why).

### F5 (minor, attempt 1 completeness) — the aborted attempt-1 persist start is undocumented

`attempt1/transcript.log` and `attempt1/` preserve only the brief failure. `driver.log` shows that
after `brief FAILED_TO_ADMIT` at `07:55:06.740Z` the driver started a persist watcher and supervisor
(`07:55:11.912Z` / `07:55:11.918Z`), then the retry began at `07:56:37.550Z`. The attempt-1 persist
trace/result was removed by the retry's cleanup. The record's blanket "no injection was performed"
is supported for the preserved brief failure and by the absence of any a02 attempt root/dispatch, but
the attempt-1 persist start and its disposition are not mentioned. This is a documentation gap, not a
charge/call.

## Explicit answers

- **Is the record's PASS claim supported?** Yes for the substantive claim: brief loss recovered on the
  same route and identity with remote `-R` pid `13108` unchanged and generation 2; persistent loss
  revoked with `revocation_kind: resource` and supervisor exit 3. The record's specific "15.5 s full
  outage-to-ready" interval is **not** supported as worded (F1), and the first-restart-decision data
  requested by R4 M1 is not recorded (F4). Those are record corrections, not evidence that the
  preflight failed.
- **Is the no-charge / no-call claim supported?** Yes. No a02 attempt root, scratch, seal, dispatch
  admission, roster claim or E2 process exists; the only preflight process on Ada is the inert
  endpoint fixture, and the preflight receipts/states contain no job, manager-call, CPU-execution or
  charge record.
  No sealed/label/audit data was opened.

## Commands actually run (representative)

```text
git status --short --branch; git log --oneline -3
git rev-parse HEAD compute-20261202-05-e2-preflight-a54
git cat-file -p 97f0a441ef760e25cdde9269dbe13a416722b99b | shasum -a 256
git rev-parse a54df696d f3dc7fe1; git merge-base --is-ancestor a54df696d f3dc7fe1
git diff --quiet a54df696d f3dc7fe1 -- paperC/; git diff --name-status a54df696d f3dc7fe1 -- paperC/
git rev-parse a54df696d:<file> f3dc7fe1:<file>   (for the four paperC files)
shasum -a 256 .e2-preflight-20261202-a54/result.json
shasum -a 256 docs/r1/reports/e2_route_recovery_20261202/E2_ROUTE_PREFLIGHT_A54_20261202.json
shasum -a 256 .e2-preflight-20261202-a54/supervisor_{brief,persist}.log
shasum -a 256 .e2-preflight-20261202-a54/identity_{brief,persist}.json
ssh deepthought2 'sha256sum /ceph/dwong/e2_preflight_20261202/receipts/admission_a54_{brief,persist}.json \
  /ceph/dwong/e2_preflight_20261202/supervisor_a54_{brief,persist}.json \
  /ceph/dwong/e2_preflight_20261202/identity_a54_{brief,persist}.json'
ssh deepthought2 'cd /ceph/dwong/e2_preflight_20261202/paper_a54df696d && sha256sum \
  paperC/src/paperc/e2_route.py paperC/scripts/e2_route_supervisor.py paperC/scripts/e2_route_watch.py'
ssh deepthought2 'tmux list-sessions; pgrep -af "paperc_digits_e2|e2_pilot_run|e2_route"'
ssh deepthought2 'for p in <a02 output/scratch/seal/dispatch paths>; do test -e "$p" && … || echo ABSENT; done'
ssh ada_server 'tmux list-sessions; ps -p 1611186 -o pid,ppid,stat,etime,args; nvidia-smi …'
ssh ada_server 'ls -la /data1/zli538/e2_preflight_20261202/; ls -la …/lease.lock'
ssh deepthought2 'ls -la /ceph/dwong/paperc_digits_e2/; stat -c … roster.lock; ls -la …/receipts/'
python3 - <<'PY'  # UTC conversion and interval arithmetic from the raw numeric timestamps
...
PY
```

## Data handling / constraints

Metadata and source only. I did not read any sealed output, label value, audit value, or
test/evaluation partition, and did not open any Paper C measurement output. I did not submit or
modify any job, scheduler request, remote session, lease, or another user's process; I only ran
read-only `ls`/`stat`/`ps`/`pgrep`/`tmux list-sessions`/`sha256sum`/`cat` of metadata receipts and
git inspection. The record branch `compute-20261202-05-e2-preflight-a54` was not modified. The only
file added by this review is this review on
`compute-20261202-05-e2-preflight-a54-review`.

## Corrections verification (F1–F5)

**Corrected record tip verified:** `7f92f5524f48d3f9d5b5ed1c4a7195824ec6850b`
(`compute/20261202-05: apply the E2 preflight record review minors F1-F5`). The commit changes only
`E2_ROUTE_PREFLIGHT_A54_20261202.md`; the committed JSON at the corrected tip still hashes to
`14ee4c2fcc94398346877dafa4c081051e7e56932bbf642dcf98e8470ed21d00`, and the re-read remote receipts/
states are unchanged: admission brief `868402…0203`, persist `139bec…d862`, supervisor brief
`53802b1b…4b05`, persist `bb562624…7cfa`; identities `56d996…32c2` / `92c474…803c`.

**Evidence verdict:** unchanged. The record's PASS and no-charge/no-call claims remain supported by the
same raw evidence. The corrections are accurate; no correction is wrong and no new finding arises.

- **F1 — Corrected.** The record now states `injection_started` `07:57:07.958Z`, the kill-loop end at
  `07:57:12.99`, the 20.49 s injection-start-to-watcher-ready interval (`07:57:28.447Z`), the supervisor
  state `ready` at `07:57:22.089Z` (14.1 s), the ~10 s effective watcher clear window and the narrow
  margin. This matches `result.json`, `transcript.log` and the supervision rows.
- **F2 — Corrected.** The record now gives the supervisor reason as `route did not recover within 20 s`
  and the watcher reason as `route recovery exceeded 20 s`, both `resource`; the acceptance table is
  consistent. Matches the raw supervisor/admission JSON.
- **F3 — Corrected.** A new evidence paragraph identifies the committed remote
  `admission_a54_brief.json` as the cleanup `hold` generation 3 at `07:57:34Z` and the PASS snapshot as
  `result.json`'s `brief.final_receipt` (`ready` generation 2, checked `07:57:27Z`). Matches both files.
- **F4 — Corrected as an acknowledged limitation.** The record now states that the first post-restart
  `restart_target()` timestamp and `local_restart_grace_until` are not in the committed evidence, and
  settles R4 M1 on the outcome (remote `-R` pid unchanged, local leg only). The timestamp itself is
  still not supplied; the correction is accurate about the evidence.
- **F5 — Corrected (documented).** The record now records the attempt-1 persist watcher/supervisor
  start at `07:55:11.912Z` / `07:55:11.918Z` and the retry-cleanup removal of that trace. “Never
  reached injection” remains an inference from the absent `ready`/`inject` line (the trace was
  removed), not a directly preserved log line; it does not affect the no-charge/no-call evidence.

The original review's **ACCEPTED WITH MINORS** disposition was for the pre-correction record; with
F1–F5 addressed, the corrected record is consistent with the raw evidence and the minors are resolved.
