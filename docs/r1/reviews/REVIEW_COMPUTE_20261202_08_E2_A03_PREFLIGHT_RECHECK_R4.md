# Independent re-check R4 — Paper C E2 a03 same-host preflight (`compute/20261202-08`, attempt 6)

Reviewer identity: `a03-reviewer-r4`, a fresh independent reviewer. I did **not** write the record, the
preflight, its captures, receipts, scripts or code under review. I worked read-only: the only file I
created is this review; I did not modify the record, the repository history, any tracked file, or
anything on `deepthought2`. I did not commit, rebase, push or switch branches. The remote activity was
read-only (`sha256sum`, `stat`, `nvidia-smi`, `ps`, `ss`, `tmux ls`, `find`, `flock -n` as a presence
probe); no remote file was written.

- **Reviewed deliverable tip:** `7754bee76fb20c3f28a2d003a6085ed37871995a`
  (`compute-20261202-08-e2-a03-samehost-preflight`).
- **Base:** `origin/main` `3db387b78f97bfdfc3db8aa3dd1802dabb3a1646`
  (`R1-PAPERC-E2-A03-DEEPTHOUGHT2`); `git merge-base origin/main 7754bee76` is that commit.
- **Review worktree:** `.worktrees/a03-review-r4`, branch
  `compute-20261202-08-e2-a03-samehost-preflight-review-r4` at
  `50fe9fdef151f88a894f24ee5a58f37a09daeb65` = deliverable tip `7754bee76` + the two prior review
  documents. `git diff --name-status 7754bee76 50fe9fdef` is exactly those two reviews; every record
  file is byte-identical to the reviewed tip.
- **Task card:** `origin/coord/coordinator:tasks/compute/20261202-08-e2-a03-samehost-preflight.md`.
- **Signed PLAN row:** `R1-PAPERC-E2-A03-DEEPTHOUGHT2` in `origin/main:docs/r1/PLAN.md` §10 (line 1851).
- **Record:** `docs/r1/reports/e2_a03_samehost_preflight_20261202/` — `RECORD.md`, `attempt-6/`,
  superseded `attempt-2/`, and attempt-1 `captures/`.

## Verdict

**ACCEPTED.** No MAJOR finding. The attempt-6 PASS, its card-0 placement, its empty-card premise and
its exclusive-lease claim are supported by the committed evidence and by my independent remote
re-checks. Attempt 6 closes the prior MAJOR R1 and the R2–R6 minors, and it does not repeat the
attempt-2 errors. I found new MINOR documentation/evidence-form defects (N1–N9); they do not invalidate
the PASS, the placement or the lease, but they should be corrected before this record is cited as the
authoritative attempt. One of them (N3) is a sentence whose literal wording is contradicted by the
record's own capture; I do not accept that sentence as written, although the substantive card-0 claim
is correct and is stated correctly elsewhere in the record.

## Per-finding closure of R1–R6 (attempt-2 re-check)

| Prior finding | Status in attempt 6 | Basis |
|---|---|---|
| **R1 (MAJOR)** — card 0 was empty, but attempt 2 said no empty L40S existed and took card 1 | **CLOSED** | New run on card 0 `GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa`; `attempt-6/RESULT.json.gpu.index` `0`, `gpu.uuid` card 0; `attempt-6/captures/gpu_apps_before.txt` has no card-0 app; `attempt-6/logs/preflight6.log:4` card 0 `0 MiB`; `attempt-6/captures/gpu_at_ready.txt:1` card 0 `21569 MiB` (ours only); `attempt-6/captures/gpu_apps_at_ready.txt:1` our pid `2733997` on card 0 `21560 MiB`; `attempt-6/captures/stop_capture.txt` card 0 `0 MiB`. `run_preflight6.sh:11,51` pins the card-0 UUID via `CUDA_VISIBLE_DEVICES`. Card 1's foreign pid `847292` (`12,836 MiB`) is on card 1 in all three captures. |
| **R2 (MINOR)** — attempt-2 card total cited `34,418` against a `34,410` capture | **CLOSED** | Attempt 6 uses its own numbers: `RECORD.md:41` card 0 `21,569` of `46,068` and app line `21,560`; `attempt-6/RESULT.json.gpu.memory_total_mib` `46068`, `card_used_mib` `21569`, `our_app_memory_mib` `21560`; `gpu_at_ready.txt:1` `21569/46068`; `gpu_apps_at_ready.txt:1` `21560`. The `34,418`/`34,410` values appear only in the explicit non-use/history sentence at `RECORD.md:182`. |
| **R3 (MINOR)** — `RESULT.json.gpu.card_used_mib` was `0` | **CLOSED** | `attempt-6/RESULT.json.gpu.card_used_mib` is `21569`, traceable to `gpu_at_ready.txt:1`. |
| **R4 (MINOR)** — `CAPTURE_MANIFEST_NOTE.md` overstated the manifest/capture-map coverage | **CLOSED** | `captures/CAPTURE_MANIFEST_NOTE.md` now states attempt-2 manifest 22 / map 21 and attempt-6 manifest 24 / map 23. I verified attempt-2 `SHA256SUMS` = 22 entries, `RESULT.json.captures` = 21; attempt-6 `SHA256SUMS` = 24, `RESULT.json.captures` = 23. |
| **R5 (MINOR)** — the F1 verification command failed from the record directory | **CLOSED** | `RECORD.md:34` writes `(cd captures && sha256sum -c SHA256SUMS)`; `RECORD.md:44` writes `(cd attempt-6 && sha256sum -c SHA256SUMS)`. I ran all three forms from the record directory: 17/17, 22/22, 24/24 OK. |
| **R6 (MINOR)** — watcher affinity cited a server-only capture | **CLOSED** | `RECORD.md:45` cites `attempt-6/logs/preflight6.log` for `pid 2734218's current affinity list: 0-62` (`preflight6.log:19`) and `procs_at_ready.txt` for the watcher process line. Both are present. |

**Attempt-2 errors not repeated.** There is no "no empty L40S" premise, no `34,418`, no
`card_used_mib: 0`, no overstated manifest note, no wrong-directory command form, and no server-only
watcher-affinity citation. The record's remaining weak points are new/minor (below), not the attempt-2
defects.

## New findings in attempt 6

### N1 (MINOR) — the §7 clean-stop sentence is false: the preflight tmux session still exists

**Files/lines:** `RECORD.md:143` ("no `llama-server`, watcher or preflight tmux session remained");
`attempt-6/launch.sh:6` (`exec sleep 7200`); `attempt-6/run_preflight6.sh:213-220` (the stop capture
checks only `llama-server`/`e2_route_watch.py`, not tmux or `launch.sh`).

**Evidence:** at `2026-12-02T22:02:37Z` `tmux ls` on `deepthought2` still listed
`e2-a03-preflight6-20261202: 1 windows (created Wed Dec 2 22:35:30 2026)`; its pane is pid `2733976`
`cmd=sleep`, `start=/ceph/dwong/paperc_a03_20261202/preflight6/launch.sh`, i.e. the `exec sleep 7200`
from `launch.sh:6` after `run_preflight6.sh` exited. The stop capture at `RECORD.md:143`/`stop_capture.txt`
does not test this and cannot support "no preflight tmux session remained".

**Why MINOR:** the actual components are gone: `stop_capture.txt` and my `2026-12-02T22:02:37Z` read show
no `llama-server`, no watcher, port `18095` closed, `gpu0.lock` FREE, card 0 `0 MiB`, and card 1 only the
foreign `847292`. The leftover is the wrapper's `sleep`, not a GPU/lease component; the PASS and the
placement/lease claims are unaffected. **Correction:** kill the tmux session / drop the `exec sleep 7200`
or reword §7 to say the wrapper's sleep session remained.

### N2 (MINOR) — the lease-held interval is inferred, not directly captured; §2 cites `stop_capture.txt` for it

**Files/lines:** `RECORD.md:60` ("held by the server process for its lifetime, `FREE` after
(`captures/stop_capture.txt`)"); `RECORD.md:74-75` ("`HELD` while it ran, `FREE` after");
`attempt-6/RESULT.json.gpu.lease_held_while_server_ran` (`true`).

**Evidence:** `captures/stop_capture.txt` contains only `=== lease === FREE`; there is no `HELD`
capture. `receipts/admission.json` and `captures/admission_ready.json` carry `lease_path`
`/ceph/dwong/paperc_a03_20261202/r1_locks/gpu0.lock` but no `lease_held` field. The positive HELD
interval is **inferred** from: (a) `run_preflight6.sh:48-56`, where the server subshell does
`exec 9>"$L"; flock -n 9` and then `exec`s the server, so the server inherits fd 9 and the lock for its
lifetime; (b) `run_preflight6.sh:43`, which proves the lock was free before the start; (c) the reviewed
watcher's `_attest` at `paperC/src/paperc/e2_route.py:380-381`, which raises
`"proposer GPU lease is not held"` unless `lease_held(identity["lease_path"])` is true, and the
`admission_ready.json` receipt therefore proves the lock was held at `21:35:35Z`; (d) the revocation
reason is `"bound proposer is not running"`, not a lease loss, so the lease was held through the last
healthy poll. That is a sound inference, but it is not a direct during-run `HELD` capture.

**Why MINOR:** the claim is true on the script/receipt logic; the citation to `stop_capture.txt` is
incomplete. **Correction:** add a during-run `flock -n`/`lsof`/`HELD` capture, or state explicitly that
HELD is inferred from the launch script and the watcher's pre-ready check.

### N3 (MINOR) — §3 says card 0 had `0 MiB used` during the admitted window; the capture says `21,569 MiB` (ours)

**Files/lines:** `RECORD.md:76-77` ("Card 0 had 0 MiB used and no compute process before the start,
during the admitted window, and after the stop"). This is contradicted by
`attempt-6/captures/gpu_at_ready.txt:1` (`0, GPU-201a1f72-…, 21569 MiB, 46068 MiB`) and
`attempt-6/captures/gpu_apps_at_ready.txt:1` (`2733997, GPU-201a1f72-…, 21560 MiB`). The record's own
`RECORD.md:57` states the correct sequence (0 before, 21,569 at ready, 0 after), and `RECORD.md:19`
states the correct claim ("card 0 itself had no foreign compute process").

**Why MINOR:** the intended claim is "no **foreign** compute process during"; that is true. The
literal "0 MiB used during" is wrong because our own server used the card. This is a wording/arithmetic
error in §3, not a failure of the placement or lease. I do not accept the sentence as written.
**Correction:** say "no foreign compute process on card 0 before, during or after; our server was the
only card-0 user during the admitted window (21,560 MiB app / 21,569 MiB card total)."

### N4 (MINOR) — ready-time inconsistency: `21:35:36Z` in §5 vs `21:35:35Z` in the ready receipt and `RESULT.json`

**Files/lines:** `RECORD.md:122` ("after `route_state: ready` at `21:35:36Z`");
`attempt-6/captures/admission_ready.json` `checked_utc` is `2026-12-02T21:35:35Z`;
`attempt-6/RESULT.json.watcher.ready_utc` is `2026-12-02T21:35:35Z`;
`attempt-6/logs/preflight6.log:20` is `READY 2026-12-02T21:35:36Z` (the driver's detection/copy time,
not the receipt's `checked_utc`).

**Why MINOR:** the completion at `21:35:37.314735265Z` is after both clocks; the substantive
"after admission" claim is true. The record should distinguish the receipt's checked time from the
driver's READY log time. **Correction:** state both, or use the receipt's `21:35:35Z` for the
`route_state: ready` time.

### N5 (MINOR) — §1 gives attempt 5 the attempt-6 label `20261202T2136Z`

**Files/lines:** `RECORD.md:47` ("Attempt 5 (`20261202T2136Z` label, `preflight5/` on deepthought2)").
The remote `preflight5/logs/preflight5.log:1` says
`PREFLIGHT5_START 2026-12-02T21:34:56Z attempt=20261202T2145Z-a03-preflight5`; the
`20261202T2136Z` label is attempt 6's (`attempt-6/RESULT.json.attempt` =
`20261202T2136Z-a03-preflight6`). The rest of the attempt-5 claim is verified: `PREFLIGHT5_EXIT rc=1
2026-12-02T21:35:02Z`, traceback `FileNotFoundError … preflight5/receipts/identity.json`, and no
`WATCHER_PID` line. **Why MINOR:** a historical label error; it does not affect attempt 6.
**Correction:** use `20261202T2145Z-a03-preflight5` (or the actual label) and reserve `2136Z` for
attempt 6.

### N6 (MINOR) — the empty `watcher.log` hash abbreviation is wrong

**Files/lines:** `RECORD.md:174` writes `e3b0c442…7985b855`. The actual empty-file SHA-256 is
`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`
(`attempt-6/SHA256SUMS:20`; `attempt-6/RESULT.json.captures["logs/watcher.log"]`). The correct
abbreviation is `e3b0c442…7852b855`; `7985b855` is not in the hash. **Why MINOR:** a transcription
slip in an abbreviation; the full hash in the manifest and `RESULT.json` is correct. **Correction:**
replace the suffix.

### N7 (MINOR) — `run_preflight6.sh:2` still says "attempt 2"

**File/line:** `attempt-6/run_preflight6.sh:2`: `# compute/20261202-08 attempt 2 — clean E2 a03
same-host preflight on deepthought2.` The driver is attempt 6 (it writes `preflight6`, uses
`ATTEMPT=20261202T2136Z-a03-preflight6`). **Why MINOR:** stale header/comment; the executed script is
the attempt-6 driver and its manifest entry is correct. **Correction:** change "attempt 2" to
"attempt 6".

### N8 (MINOR) — §9 maps both `preflight2/` and `preflight3/` to attempt 3 and skips attempt 4

**File/line:** `RECORD.md:183` (`| 3 | preflight2/, preflight3/ | engineering retries ... |`). The
task/history describes attempts 3 and 4 as the two engineering retries; remote `preflight2/logs/`
ends `PREFLIGHT2_EXIT rc=5 2026-12-02T21:05:50Z` and `preflight3/logs/` ends with the
preflight3 script's own stale `PREFLIGHT2_EXIT rc=1 2026-12-02T21:07:07Z` after the missing
`preflight3/captures/revocation_timing.json` path. **Why MINOR:** a historical numbering/clarity
error; it does not affect attempt 6. **Correction:** list 3 → `preflight2/`, 4 → `preflight3/`, or
state explicitly that the directory numbering is not the attempt numbering.

### N9 (MINOR) — §9's attempt-1 remote tree includes a `captures/` directory that is not on deepthought2

**File/line:** `RECORD.md:181` (`/ceph/dwong/paperc_a03_20261202/{captures,receipts,logs}`);
`RECORD.md:220` correctly says attempt 1's remote tree is `.../{receipts,logs}`. My `find` at
`2026-12-02T22:02Z` on `/ceph/dwong/paperc_a03_20261202` showed `receipts`, `logs`, `models`, `opt`,
`paper`, `preflight2`–`preflight6`, `r1_locks`, and the three staging scripts, but **no** `captures`
directory. **Why MINOR:** a historical citation error; it does not affect attempt 6. **Correction:**
use `{receipts,logs}` in `RECORD.md:181`.

## Independent evidence

### Local manifests and counts (read-only, reviewed tip)

| Check | Result |
|---|---|
| `attempt-6/SHA256SUMS` | 24 entries; `sha256sum -c` **24/24 OK**, exit 0 |
| `attempt-2/SHA256SUMS` | 22 entries; **22/22 OK**, exit 0 |
| `captures/SHA256SUMS` | 17 entries; **17/17 OK**, exit 0 |
| `attempt-6/RESULT.json.captures` | 23 entries; all 23 hashes match; only `RESULT.json` and `SHA256SUMS` are outside the map |
| `attempt-6/` local tree | 25 files = 23 evidence files + `RESULT.json` + `SHA256SUMS` |
| `git diff --name-status origin/main 7754bee76` | 68 added files, all under `docs/r1/reports/e2_a03_samehost_preflight_20261202/`; no code/test/spec change |
| `git diff --name-status 7754bee76 50fe9fdef` | only the two prior review documents; record tree unchanged |
| Code at `7754bee76` | `paperC/src/paperc/e2_route.py` `b76038bfff832472d8a8cd300d112499a7f9f8b67b642d76432768e25b62ac3d`; `paperC/scripts/e2_route_watch.py` `3b401ba40d8da9500765b5baf50f1a44b694be76a331ea7aada1a3811b4a9b57`; both match the record and `RESULT.json.code` |

### Remote checks (read-only, `ssh -o BatchMode=yes deepthought2`, user `dwong`)

All remote checks ran between `2026-12-02T21:58:05Z` and `2026-12-02T22:03:06Z`; the key samples are:

| Check | UTC | Result |
|---|---|---|
| Host | `21:58:05Z` | `deepthought2`, `dwong`, 128 logical CPUs, 1,006 GiB RAM, boot id `35895e6e-a3e6-4cb7-bebd-b40151f32704` (matches the receipt) |
| GPU / foreign | `21:58:05Z`, `22:02:37Z` | card 0 `GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa`, 0 MiB / 46,068, L40S, driver 570.211.01; card 1 `GPU-6db8ffb7-36c1-59b6-8106-43d8851b2279`, 12,845 MiB / 46,068; compute app `847292, GPU-6db8ffb7-…, 12836 MiB` only |
| Components / port / lease | `21:58:05Z`, `22:02:37Z` | no `llama-server`; no `e2_route_watch.py`; port `18095` `CLOSED`; `gpu0.lock` `FREE`; `gpu1.lock` `FREE` |
| Preflight6 tmux | `22:02:37Z` | `e2-a03-preflight6-20261202` exists; pane pid `2733976` `sleep 7200`, `start=.../preflight6/launch.sh` (N1) |
| GGUF | `21:58:37Z`–`21:58:48Z` | size `19,598,489,952` B; sha256 `2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75`; inode `1099719651596`; mtime_ns `1796243846588547918` (matches `admission_ready.gguf_identity`) |
| Server binary | `21:58:37Z`–`21:58:48Z` | size `17,864` B; sha256 `1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609`; `version: 0.7.0-dev (build 11669, commit 620d2225c)`, GNU 11.4.0; inode `1099719650867`; mtime_ns `1795916797000000000` (matches `identity.server_identity`) |
| Libraries | `21:58:37Z`–`21:58:48Z` | `/ceph/.../receipts/libs_manifest.txt` 23 lines, sha256 `88cf04cd8ef12bbcb23736d7e53b2b55353a12d0d3cde658e1748a0bb0bfbff4`; `libs_sha256.txt` first token `88cf04cd…`; `libs_paths.txt` `bdbb80d8…`; `libs_sha256.txt` file hash `d3e641f7…` |
| Remote `preflight6/` tree | `21:58Z`–`21:59Z` | 23 files; all 23 hashes match the local `attempt-6/SHA256SUMS` entries; the local tree adds `RESULT.json` and `SHA256SUMS`; remote `receipts/admission.json` `e3cc72b9…` = local `admission_revoked.json` |
| Reviewed code on host | `22:03:06Z` | `e2_route.py` `b76038…ac3d`; `e2_route_watch.py` `3b401b…9b57`; remote `git -C /ceph/.../paper rev-parse HEAD` = `3db387b78f97bfdfc3db8aa3dd1802dabb3a1646`; clean |
| a03 pilot roots | `22:02Z`–`22:03Z` | `/ceph/dwong/paperc_digits_e2/` only `20261201T1430Z-a01`, `20261201T1430Z-a02`, 0-byte `roster.lock`; `/ceph/srv/dwong/paperb/paperc_digits_e2/` only a01/a02; `/tmp/paperc_digits_e2_*` only a01/a02; `/ceph/dwong/paperc_a03_20261202/` contains only the preflight/staging tree (`preflight2`–`preflight6`, `models`, `opt`, `paper`, `r1_locks`, `receipts`, `logs`, three staging scripts); no a03 pilot root and no a03 roster |
| attempt-5 log | `22:02Z` | `PREFLIGHT5_START 21:34:56Z attempt=20261202T2145Z-a03-preflight5`; server started/ready; `FileNotFoundError … preflight5/receipts/identity.json`; `PREFLIGHT5_EXIT rc=1 21:35:02Z`; no watcher (the failure claim is true; the label in `RECORD.md:47` is wrong, N5) |
| attempt-2/3 logs | `22:02Z` | `preflight2` `rc=5 21:05:50Z`; `preflight3` `rc=1 21:07:07Z` after a missing `captures/revocation_timing.json`; engineering retries, no accepted result |

### GPU before / ready / stop

| Source | Card 0 | Card 1 |
|---|---|---|
| `attempt-6/logs/preflight6.log:4-5` (`21:35:30Z`) | `0 MiB, 46068 MiB` | `12845 MiB, 46068 MiB` |
| `attempt-6/captures/gpu_apps_before.txt` | no app | `847292, GPU-6db8ffb7-…, 12836 MiB` |
| `attempt-6/captures/gpu_at_ready.txt:1-2` (`21:35:36Z`) | `21569 MiB, 46068 MiB` | `12845 MiB, 46068 MiB` |
| `attempt-6/captures/gpu_apps_at_ready.txt` | `2733997, GPU-201a1f72-…, 21560 MiB` | `847292, GPU-6db8ffb7-…, 12836 MiB` |
| `attempt-6/captures/stop_capture.txt` (`21:35:47Z`) | `0 MiB` | `12845 MiB`; app `847292 … 12836 MiB` |
| My remote read `22:02:37Z` | `0 MiB` | `12845 MiB`; app `847292 … 12836 MiB` |

Card 0 was empty before and after; during the admitted window it held **our** server only
(21,560 MiB app / 21,569 MiB card total). Card 1's foreign pid `847292` is unchanged at 12,836 MiB in
every sample; no evidence it was signalled or touched. This is the correct reading of "empty"; the
literal "0 MiB used during" sentence at `RECORD.md:76-77` is N3.

### Real reply after admission

| Check | Value |
|---|---|
| Admission ready | `admission_ready.json` `checked_utc` `2026-12-02T21:35:35Z`, `checked_monotonic_ns` `5377184155664316`, `route_state` `ready`, `route_generation` `0`, `paper_b_clear` `true` |
| Request | `reply_meta.txt` `request_utc` `2026-12-02T21:35:37.314735265Z`, `request_monotonic_ns` `5377185659643605`; 1.503979289 s after the ready monotonic clock |
| Request after admission? | Yes: the request monotonic is greater than the ready receipt's; the server pid/start ticks are the admitted ones |
| Admitted server | `server_pid` `2733997`, `server_process_started` `537717907` in `identity.json`, `admission_ready.json`, `admission_revoked.json`; same pid in `server_ps.txt`, `gpu_apps_at_ready.txt`, `procs_at_ready.txt`, `server_affinity.txt` |
| Response | HTTP `200` (`reply_meta.txt`, and the driver's `[ "$CODE" = "200" ]`); `model_reply.json` `model` `gemma4_31b`, `choices[0].message.content` `OK`, `finish_reason` `stop`, `created` `1796247337` = `2026-12-02T21:35:37Z`, `usage.completion_tokens` 2, `prompt_tokens` 21, `timings.cache_n` 0, `prompt_n` 21, `predicted_n` 2, no `reasoning_content` field |
| Server log | one server session (`server.log` one `listening`, one task 0), prompt eval `124.51 ms / 21 tokens`, eval `33.74 ms / 2 tokens`, matching `model_reply.timings` `124.506` / `33.741`; cleanup after the stop |

The server log has no absolute timestamp or printed pid; the pid/start-ticks binding rests on the
single-session log plus the committed `ps`/`gpu_apps`/`identity` chain and the exact timing match, not
on a timestamp inside `server.log`. That is adequate for this preflight; the prior attempt-1 F2 error
(reply from a pre-`--alias` server) is not repeated: the reply is after the ready receipt, from the
admitted pid/start ticks, with `model` `gemma4_31b`, and the log has one session.

### Watcher admission and revocation

| Check | Value |
|---|---|
| Ready | `admission_ready.json` `route_state` `ready`, `route_generation` `0`, `paper_b_clear` `true`, `watcher_pid` `2734218`, `watcher_boot_id` `35895e6e-…`, `server_pid` `2733997`, `server_process_started` `537717907` |
| SIGSTOP | `receipts/revocation_timing.json` `injection_utc` `2026-12-02T21:35:39.562221009Z`, `injection_monotonic_ns` `5377187908830492`; `preflight6.log:34` records the same |
| Revoked | `admission_revoked.json` `route_state` `revoked`, `route_generation` `1`, `paper_b_clear` `false`, `revocation_kind` `resource`, `route_reason` `bound proposer is not running`, `checked_utc` `2026-12-02T21:35:45Z` |
| Elapsed | `observed_monotonic_ns` `5377193670280767` − `injection_monotonic_ns` `5377187908830492` = `5,761,450,275 ns` = `5.761450275 s`, matching `elapsed_s`; `observed_utc` `2026-12-02T21:35:45.326417417Z`. The receipt's own `checked_monotonic_ns` `5377193554377056` is `5.645546564 s` after injection; `5.761450275 s` is the driver's observation of the published receipt (the receipt labels it `observed`). |

### CPU affinity and load

| Check | Value |
|---|---|
| Server affinity | `captures/server_affinity.txt`: `pid 2733997's current affinity list: 0-62` (63 CPUs) |
| Watcher affinity | `logs/preflight6.log:19`: `pid 2734218's current affinity list: 0-62`; `captures/procs_at_ready.txt` has the watcher command line; `run_preflight6.sh:123` starts it under `taskset -c 0-62` |
| Both running | `procs_at_ready.txt` shows server `2733997` and watcher `2734218` at `21:35:36Z`; the watcher's `_attest` also enforces `len(os.sched_getaffinity(0)) == 63` (`e2_route.py:398`) and would not publish `ready` otherwise |
| Load | `captures/load_at_ready.txt` `21:35:36Z` `load average: 19.69, 23.79, 23.58`; 1-minute `19.69` against the ceiling `64` |

**One sample or more?** The committed load evidence is **one** 1-minute sample at `ready`, taken while
both components run; there is no time series. The watcher's 3-second `_attest` also checks
`os.getloadavg()[0] > 64` and would revoke, and the actual revocation reason is the SIGSTOP, not load —
so the load was below 64 at each healthy poll, but the record does not commit those samples. This
matches the a02 binding's single-sample practice and the card's "load ... while both components run";
it is not a sustained-window proof.

## What the record establishes

- The attempt-6 run on the **empty** card 0 (`GPU-201a1f72-…`) from `21:35:30Z` to `21:35:47Z`; card 0
  was 0 MiB / no app before, our server only during (21,560 MiB app; 21,569 MiB card total), 0 MiB
  after; the foreign pid `847292` (12,836 MiB) is on card 1 and untouched.
- The `gpu0.lock` exclusive flock was held by the admitted server for its lifetime (inferred from
  `run_preflight6.sh:48-56` and the watcher's pre-ready `lease_held` check; no direct `HELD` capture)
  and is `FREE` after; `stop_capture.txt` confirms FREE.
- The GGUF (19,598,489,952 B, `2959c1b0…`), server binary (17,864 B, `1d01aca7…`,
  `0.7.0-dev (build 11669, commit 620d2225c)`, GNU 11.4.0) and deepthought2 23-file library manifest
  (`88cf04cd…`) match the committed pins and my remote reads.
- A real completion after admission from the admitted pid/start ticks: HTTP 200, `OK`, `gemma4_31b`,
  `cache_n 0`, `prompt_n 21`, `predicted_n 2`, no reasoning content; the single server session's
  timings match.
- Watcher admission `ready` generation 0 with `paper_b_clear: true`, then `revoked` generation 1,
  `resource`, reason `bound proposer is not running`, `5.761450275 s` after the machine-timed SIGSTOP.
- Server and watcher under `taskset -c 0-62`; one 1-minute load sample `19.69` < 64 while both run.
- No a03 pilot root, manager call, E2 CPU execution, charge or roster claim on deepthought2 or in the
  record diff; the a03 root is preflight/staging only, and the repo diff is record-only.

## What the record does not establish

- No a03 launch authorization, pilot/E2 root, manager call, E2 CPU execution, charge or roster claim;
  no 60-root resource window; the exact a03 note bytes, signature and caps are later steps.
- The lease-held interval is inferred, not directly captured (N2); the record commits `FREE`, not
  `HELD`.
- The load is one sample at `ready`, not a time series; the watcher's periodic ceiling check is
  corroboration, not a committed series.
- The seed setting is an explicit-seed endpoint check (seed `10901000` in `request.json`; the response
  does not echo it), not a determinism proof; only one completion is committed. This is the same
  limitation the a02 binding record itself states ("explicit-seed endpoint check, not a D26
  end-to-end proof"), and the card does not require a second identical completion.
- The "G.5 ran on TASL-2 throughout" clause at `RECORD.md:63` is external to deepthought2;
  `captures/procs_at_ready.txt` only lists our two processes, and `paper_b_clear: true` only establishes
  no Paper B process on deepthought2. The record should cite the TASL-2 evidence or drop the clause.
- The attempt-5/3/4 history is remote-only; the failure claim is verified (attempt 5), but the
  attempt-3/4 directory→attempt mapping is unclear (N8), and the attempt-1 remote-tree citation has an
  extra `captures/` (N9).
- The clean stop of the server/watcher/port/lease/card is supported, but a wrapper tmux session with
  `sleep 7200` remains (N1); the §7 "no ... preflight tmux session remained" sentence is not true.
- The library manifest bytes are not committed in `attempt-6/`; only the digest `88cf04cd…` is pinned.
  I verified the 23-line manifest remotely, but the record alone would not let a reader list the
  files. This is a completeness limitation, not a defect in the checked claims.
- `server.log` has no absolute timestamp or printed pid; the binding is the
  single-session log plus the pid/start-tick chain, not a timestamp in the log.

## Bottom line

The attempt-6 evidence is sound on the points the card and row require: an available, empty card 0
under an exclusive flock; the pinned GGUF, server build and libraries; the same inference settings; a
real local reply after admission; watcher admission and resource revocation; the 63-CPU affinity and a
sub-ceiling load sample while both components run; and no pilot root, manager call, CPU execution,
charge or roster claim. R1–R6 are closed and the attempt-2 errors are not repeated. The new defects are
MINOR documentation/evidence-form issues; the two that touch the attempt-6 result's factual claims
(N1, N3) should be corrected, and N3's "0 MiB during" sentence is not accepted as written, but neither
changes the PASS, the placement or the lease. The historical/citation minors (N5–N9) are worth fixing
too. The record is accepted for the preflight gate, subject to those minor corrections.

FINAL VERDICT: ACCEPTED

## R4 final-tip addendum (ffe565d7c)

Re-checked final tip: `ffe565d7cda753421a849d4c8c6b6ea49e85bec0` (parent
`4907a1d04b276bfe410490b5dbe30f5189bc652f`; branch
`compute-20261202-08-e2-a03-samehost-preflight`). The review worktree is at
`e7c38fe1e71abb1487a22f173546930aec5ec29c`, a merge of `ffe565d7c` into the review branch; the record
tree at HEAD is byte-identical to `ffe565d7c` (`git diff ffe565d7c HEAD --
docs/r1/reports/e2_a03_samehost_preflight_20261202/` is empty). This addendum supersedes the intermediate
`4907a1d04` as the re-checked tip.

**Diff scope.** `git diff --shortstat 7754bee76..ffe565d7c` is **1 file changed, 26 insertions(+),
17 deletions(-)** — only `docs/r1/reports/e2_a03_samehost_preflight_20261202/RECORD.md`
(`git diff --name-status` lists only that file). No file under `attempt-6/`, `attempt-2/` or `captures/`
changed; `attempt-6/SHA256SUMS` still verifies **24/24**, `attempt-2/SHA256SUMS` **22/22**, and
`attempt-6/RESULT.json` is still `7111bea3…` (`attempt-6/SHA256SUMS` `9725c76a…`). The hand-off's
`29/20` is the sum of the intermediate `25/16` and the `4/4` refinement; the net diff recomputes the
overlapping §3/Paper B lines to `26/17`. The scope is documentation-only either way.

**Closure check.**
- **N1 — closed.** `RECORD.md:149-150` now says the launcher wrapper tmux session
  `e2-a03-preflight6-20261202` remained on `sleep 7200` after the clean stop and was closed at
  `22:06:04Z`, holding no GPU, port or lease. `tmux ls` at `2026-12-02T22:07:10Z` no longer lists it
  (only the unrelated `jepa_a10_guard_d2`, `mem_sample_G1_jobA`, `mem_sample_G1_jobB` sessions). The
  closure time is the record's/operator's statement; the session's absence is independently confirmed.
- **N2 — closed.** `RECORD.md:74-77` now says the watcher could publish `ready` only after its pre-ready
  `lease_held` check passed, and that the HELD interval is inferred from that code path and the `ready`
  publication, not directly captured; `FREE` after is in `stop_capture.txt`. This is the required
  direct-vs-inferred distinction. (The §2 lease row still points at `stop_capture.txt` for the `FREE`
  state; §3 is the explicit qualification, so this is not a remaining finding.)
- **N3 — closed.** `RECORD.md:40` and `RECORD.md:78-80` now say 0 MiB before and after and only our
  server during (21,569 MiB card total, 21,560 MiB our process); the literal "0 MiB during" is gone.
- **N4 — closed.** `RECORD.md:125` now gives the driver `READY` log time `21:35:36Z` and the receipt
  `checked_utc` `21:35:35Z` separately.
- **N5 — closed.** `RECORD.md:47` now uses `20261202T2145Z` for attempt 5; the remote
  `preflight5/logs/preflight5.log:1` says `attempt=20261202T2145Z-a03-preflight5`.
- **N6 — closed.** `RECORD.md:178` now uses `e3b0c442…7852b855`; matches `attempt-6/SHA256SUMS:20`
  and `RESULT.json.captures["logs/watcher.log"]`.
- **N7 — acceptable resolution.** `RECORD.md:191-193` documents that `run_preflight6.sh` retains
  "attempt 2" in its header, that its bytes are hash-bound evidence and are left unchanged, and that
  the attempt id in `logs/preflight6.log`, `RESULT.json` and the receipts is authoritative. The script's
  hash `ad856e2f…` is unchanged in `SHA256SUMS`/`RESULT.json`; the header is a comment and is not
  load-bearing. Confirmed acceptable.
- **N8 — closed.** `RECORD.md:187-189` now maps 3 → `preflight2/`
  (`20261202T2110Z-a03-preflight2`), 4 → `preflight3/` (`20261202T2120Z-a03-preflight3`), 5 →
  `preflight5/` (`20261202T2145Z-a03-preflight5`). The remote start lines and
  `run_preflight2.sh:10`/`run_preflight3.sh:10` match those attempt ids.
- **N9 — closed.** `RECORD.md:185` now gives attempt 1's remote tree as `{receipts,logs}` and notes
  that the local `captures/` tree is committed; the remote root has no `captures/`.

**Paper B refinement.** `RECORD.md:63` now cites `procs_at_ready.txt` only for "no Paper B process on
deepthought2" and attributes the concurrent G.5 on TASL-2 to the separate Compute status probe,
explicitly "not from these deepthought2 captures". This resolves the citation overreach noted in the
original review; no capture is asked to do work it cannot do.

**Remaining findings.** None. The record's PASS, card-0 placement, empty-card premise and exclusive
lease are unchanged in substance; all edits are documentation/citation. No attempt-6 or attempt-2
evidence byte changed. The only non-record note is the hand-off's `29/20` shortstat, which is the sum of
the two commit diffs rather than the net `26/17`.

FINAL VERDICT: ACCEPTED
