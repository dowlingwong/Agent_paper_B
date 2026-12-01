# Paper C digits E2 relevance pilot — resource STOP and seal record

**Task.** `compute/20261201-09` (launch and monitor the signed Paper C digits E2 relevance pilot within Paper B
priority).
**Signed authority.** `docs/r1/authorizations/paperc_digits_e2_pilot_20261201.md`, sha256
`59c255315c1982fe821aecc4fde12a247a6dfbfd63f2410dc76ecebeb144580c`; spec
`docs/r1/proposals/PAPERC_DIGITS_E2_PILOT_SPEC_DRAFT_20261201.json`, sha256
`4d484fc61835fb308b8e6fe5b184a8eeacb1c135cd5297922bb1dd3911c2deb4`; code pin
`d7d1d02165f5bab594b11b72539b616cc69a3678`; review `5ea28b1e019e644ec7388aba46241ba10c9dffbd27665eb761a13f8127475db7`.
**Result: RESOURCE STOP — runner status `WindowClosed`, disposition `relevance unevaluated`; 20 of 60 roots
complete, root `s54020` partial, 0 roots failed; the attempt is sealed and no new attempt was made.**
The stop is the note's lost-forward/resource case, not an evidence-validity STOP. No test or evaluation
partition was read and no relevance estimate was computed.

## Attempt and authority

| Field | Value |
|---|---|
| Attempt id | `20261201T1430Z-a01` |
| Attempt output | `/ceph/dwong/paperc_digits_e2/20261201T1430Z-a01` |
| Scratch (preserved) | `/tmp/paperc_digits_e2_20261201T1430Z-a01` |
| Seal tree | `/ceph/srv/dwong/paperb/paperc_digits_e2/20261201T1430Z-a01` |
| Worker | deepthought2, user `dwong`; one campaign worker; admitted affinity `[0..62]` (63 CPUs) |
| Proposer | Ada `ucrtasl`, user `zli538`, card 2 `GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154`; `llama-server` pid `3885947`, start ticks `526177566`; lease `/data1/zli538/r1_locks/gpu2.lock` |
| Route | R1 Mac two-hop: Mac `-L 18095` to Ada loopback and `-R` to deepthought2 loopback |
| Admission receipt | attempt-side compact `admission.json` sha256 `88c9349b3ff6516564a1a115e52034d7f245c3f67f37f252c2827f3a2719b642`; dispatch-side pretty-printed copy sha256 `45b83b34…` (same fields); `checked_utc 2026-12-01T19:16:32Z`; watcher pid `1773104`, boot id `35895e6e-a3e6-4cb7-bebd-b40151f32704`, start ticks `528225878` |
| Manifest | `manifest_sha256 c65bb4d992c0f16a33cf68c9c8786291552611d0478d24e82bc9d8da0fc09265` |
| Authorization record | sha256 `e617300f0be588e9630c395734dfa2d0a475229687c61a235f258d02e03dfc7e` |
| Spec copy in attempt | sha256 `4d484fc61835fb308b8e6fe5b184a8eeacb1c135cd5297922bb1dd3911c2deb4` |

## Timeline (UTC)

| Time | Event |
|---|---|
| `2026-12-01T19:15:27Z` | Earlier wrapper (`e2-pilot-20261201-a`) failed `authorize()` at `19:15:29Z`: its paper checkout origin was the stale local clone `577fadab` without the signed note. It claimed no attempt id, output, charge or seal. It was followed by the successful invocation `e2-pilot-20261201-a2` in the same dispatch directory (admission `compute_job_id` `e2-pilot-20261201-a`) after the origin was repointed to GitHub at main `88ff2ec0`; it is not an E2 attempt. |
| `2026-12-01T19:16:32Z` | Admission receipt signed; watcher pid `1773104` live |
| `2026-12-01T19:16:52Z` | Wrapper `run_e2_20261201.sh` started; runner `1777447` |
| `2026-12-01T19:17:25Z` | First campaign event (`s54000`) |
| `2026-12-01T20:17:30Z` | Last event of the last completed root (`s54019`) |
| `2026-12-01T20:18:09Z` | First event of `s54020` |
| `2026-12-01T20:19:33Z` | Watcher wrote `close.json`: `admitted: false`, `reason: forward_unavailable`; `status.json`: `forward_ok: false`, `server_model: null`, `load_1m: 8.2`, `paper_b_procs: []` |
| `2026-12-01T20:20:13Z` | `s54020` trial 13 manager call returned; runner's next snapshot-boundary check found watcher `/proc/1773104/stat` absent and raised `WindowClosed("Compute resource watcher disappeared")` |
| `2026-12-01T20:20:14Z` | Wrapper ended `rc=1`; `run_done.json` written; `STOP.json` written |
| `2026-12-01T20:20Z` | Seal tree completed; `SEAL_RECEIPT.json` written last |

## Cause

The watcher is the resource gate named by the signed note. At `20:19:33Z` its own forward check returned
`forward_ok: false` (`server_model: null`), so it revoked admission and exited with
`reason: forward_unavailable`. The runner checks the watcher identity at each proposal/trial/audit boundary;
at the next boundary it could not read `/proc/1773104/stat` and raised `WindowClosed`. The runner then preserved
the attempt, wrote `STOP.json` with `disposition: relevance unevaluated`, and sealed it.

At the post-stop inspection (`20:26Z`) the Mac listener (`ssh` pid `72478` on `127.0.0.1:18095`) and the Ada
server (`3885947`, `/health` `{"status":"ok"}`) were alive. The watcher's recorded failure is therefore a
transient/undetected loss of the forwarded path, not a server crash. The signed note's rule is explicit: loss
of the server or forward ends and seals the attempt, and **any new attempt requires the coordinator to account
for spent calls and executions before seeking a new launch decision**. This record does not override that rule.

## Root coverage

| Item | Value |
|---|---|
| Planned roots | 60 (`s54000`–`s54059`) |
| Complete roots with `result.json` | 20 (`s54000`–`s54019`) |
| Partial root | 1 (`s54020`: 12 trial records, trial 13 in flight) |
| Not started | 39 (`s54021`–`s54059`) |
| `STOP.json` | `/ceph/srv/dwong/paperb/paperc_digits_e2/20261201T1430Z-a01/STOP.json`, sha256 `333753203bc5814c13e7d88545e0d66450206c00099021f5a493d4d801599a64` |
| `STOP.json` class / disposition | `WindowClosed` / `relevance unevaluated` |
| Failures | 0 roots failed; no root-level failure is recorded. Individual trial rows may carry `failure_category: degraded_metric` (339 rows); that is a trial classification, not a root or model/proposal failure. |

## Charges actually consumed

From each complete root's `result.json` `charges` field, and from the partial root's ledger/events/audit
records:

| Charge | 20 complete roots | `s54020` partial | Total |
|---|---:|---:|---:|
| Manager calls | 400 | 13 | **413** |
| Candidate runs | 400 | 12 | **412** |
| Start runs | 20 | 1 | **21** |
| Audit runs | 910 | 1 | **911** |
| CPU executions | 1,330 | 14 | **1,344** |
| Roots | 20 | 1 partial | 20 of 60 |

These totals are far below the signed ceilings (4,800 manager calls, 13,860 CPU executions). They are reported
so the coordinator can account for them before any new launch decision. The partial trial 13 call is counted
even though its candidate run did not start.

## Seal verification

| Item | Value |
|---|---|
| Seal entries | 262 |
| Verified / mismatches | **262 / 0** |
| Sealed bytes | 6,340,889 |
| `SEAL_RECEIPT.json` sha256 | `f235a102dcb50d1602151c9bf2dbf8a296c477448452d318d480aaf096ab7c02` |
| `STOP.json` sha256 | `333753203bc5814c13e7d88545e0d66450206c00099021f5a493d4d801599a64` (matches the seal entry) |
| Method | Re-hashed every path in `SEAL_RECEIPT.json.sha256` against the sealed tree; zero mismatches |

The sealed tree contains only the attempt files plus `SEAL_RECEIPT.json`; the output and scratch trees were
preserved in place. No file was moved, deleted or rewritten.

## Captures in this branch

All files under `captures/` were copied read-only from the hosts and are hashed in `SHA256SUMS`:

| Capture | What it records |
|---|---|
| `STOP.json` | Runner's stop class, disposition, completed/started root coverage |
| `SEAL_RECEIPT.json` | Full 262-path hash map and seal |
| `admission.json` | Watcher pid/start ticks/boot id, affinity, server identity, lease, route |
| `authorization.json` | Runner's signed-note binding |
| `spec.json` | Signed spec bytes as used by the runner |
| `watcher_close.json`, `watcher_status.json` | `forward_unavailable`, `forward_ok: false`, `server_model: null` |
| `run_done.json`, `run_wrapper.log` | Wrapper start/end and `rc=1` |
| `run_stderr_tail.txt` | `FileNotFoundError: /proc/1773104/stat` → `WindowClosed` traceback |
| `release_ada_status.txt` | Pre-release server health, card-2 memory, lease holders, Mac listener; post-release state |

## Resource release after seal

The attempt was already sealed when the E2 proposer and its route were released; neither is part of the
sealed evidence tree.

| Time (UTC) | Action and check |
|---|---|
| `2026-12-01T20:29:47Z` | Ada tmux `e2-pilot-proposer-20261201-b` stopped; pids `3885944`, `3885945`, `3885947` gone; `gpu2.lock` has no holder; card 2 at 12,203 MiB (foreign co-tenants only); `127.0.0.1:18095` refuses connections |
| `2026-12-01T20:29:55Z` | Mac tmux `e2-pilot-forward-20261201` stopped; no listener on `127.0.0.1:18095`; the other tmux sessions were left untouched |

## What was not done

- No relaunch, no new attempt id, no resume into the stopped attempt, and no duplicate E2 run.
- No test or evaluation partition was read; no label value was read; no relevance estimate was computed.
- No signed file, spec, registry, note or code was edited.
- No other user's process or file on Ada was touched. The card-2 co-tenants are not named here beyond the
  total memory recorded in the round report.
- The Ada server and Mac forward are our own E2 resources. They were released after the seal was verified;
  the release status capture is included. The sealed attempt tree is unaffected.

## Next

The coordinator accounts for the 413 manager calls and 1,344 CPU executions and decides whether a new
attempt is warranted. **No new attempt is authorized by this record.** If a new attempt is authorized it needs
a fresh attempt id and the note's launch/accounting conditions; it must not reuse `20261201T1430Z-a01`.
