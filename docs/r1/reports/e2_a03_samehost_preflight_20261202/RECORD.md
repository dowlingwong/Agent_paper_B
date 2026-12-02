# Paper C E2 a03 same-host preflight on deepthought2 — PASS (attempt 6, empty card 0)

**Task.** `compute/20261202-08` (synthetic same-host preflight for `R1-PAPERC-E2-A03-DEEPTHOUGHT2`; supersedes
`compute/20261202-07`). No pilot root, manager call, CPU execution, charge or roster claim was created.

**Base.** `origin/main` `3db387b78f97bfdfc3db8aa3dd1802dabb3a1646` (R1-PAPERC-E2-A03-DEEPTHOUGHT2). The reviewed
route code is `paperC/src/paperc/e2_route.py` sha256
`b76038bfff832472d8a8cd300d112499a7f9f8b67b642d76432768e25b62ac3d` and
`paperC/scripts/e2_route_watch.py` sha256
`3b401ba40d8da9500765b5baf50f1a44b694be76a331ea7aada1a3811b4a9b57`, both read from that commit.

**Result.** **PASS** on attempt `20261202T2136Z-a03-preflight6`: the **empty** L40S card 0
(`GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa`, 0 MiB used, 46,068 MiB total) was taken first and held under our
exclusive flock lease `gpu0.lock`. It served the same Gemma 4 31B Q4 GGUF with the same inference settings on
`127.0.0.1:18095`; a real completion taken **after admission** returned `OK` with no reasoning content; the
reviewed watcher admitted the window (`route_state: ready`, `paper_b_clear: true`) and revoked it as a
`resource` stop **5.761 s** after a machine-timed `SIGSTOP` on the bound server. Both components ran under
`taskset -c 0-62` (63 CPUs), 1-minute load `19.69` against the ceiling 64. A foreign process on the **other**
card (card 1, pid `847292`, 12,836 MiB) was never touched; card 0 itself had no foreign compute process.

Attempt 2 (`7598d8b5e`) is preserved as superseded. Its independent re-check returned **NOT ACCEPTED**
(R1–R6) because it took shared card 1 while card 0 was empty, and it misstated the card-total arithmetic;
§1 states each fix and attempt 6 replaces it as the authoritative run.

## 1. Review history and what was changed

The original review of attempt 1 is `docs/r1/reviews/REVIEW_COMPUTE_20261202_08_E2_A03_PREFLIGHT.md`
(`NOT ACCEPTED`, F1–F6). The re-check of attempt 2 is
`docs/r1/reviews/REVIEW_COMPUTE_20261202_08_E2_A03_PREFLIGHT_RECHECK.md` (`NOT ACCEPTED`, R1–R6). Both are on the
review branch; neither changed this record.

| Finding | Fix in this record |
|---|---|
| **F1** (major, attempt 1) `captures/SHA256SUMS` listed two logs absent from the tree; `sha256sum -c` failed. | Both logs are now committed under `captures/`; `(cd captures && sha256sum -c SHA256SUMS)` is **17/17 OK**. Attempt 2's manifest verifies 22/22. Attempt 6 has its own complete `attempt-6/SHA256SUMS` (24 files) and `attempt-6/RESULT.json.captures` (23 files). `captures/CAPTURE_MANIFEST_NOTE.md` records the corrected counts. |
| **F2** (major, attempt 1) the reply came from a pre-`--alias` server. | Attempt 2 and attempt 6 take the completion **after** `route_state: ready`, from the same pid that issued the ready receipt; `request.json`, `reply_meta.txt`, `model_reply.json` and the server log that records the request are committed. |
| **F3** (minor, attempt 1) "exclusively leased" unqualified against a shared card. | §3 states both senses. Attempt 6 removes the ambiguity outright: card 0 was physically empty and under an exclusive lease. |
| **F4** (minor, attempt 1) 21,560 MiB had no capture. | Attempt 2 captured it; attempt 6 captures it again (`attempt-6/captures/gpu_apps_at_ready.txt`, our pid line, 21,560 MiB) with the card total 21,569 MiB in `gpu_at_ready.txt`. Card 0 had no foreign process, so no subtraction is needed. |
| **F5** (minor, attempt 1) the revocation interval was not machine-measured. | `attempt-6/receipts/revocation_timing.json` records the `SIGSTOP` UTC and monotonic time, the receipt's checked time, the observed time, and **5.761450275 s** elapsed. |
| **F6** (minor, attempt 1) request settings and load were partly unevidenced. | `attempt-6/captures/request.json` carries model, seed `10901000`, `max_tokens 16`, `temperature 0.2`, `cache_prompt false`; `reply_meta.txt` carries the HTTP status and request/response UTC; `load_at_ready.txt` is the `19.69` sample. |
| **R1** (MAJOR, attempt 2) card 0 was empty but the record said "no empty L40S" and took card 1. | **Fixed by a new run on card 0.** `attempt-6/captures/gpu_apps_before.txt`, `gpu_at_ready.txt` and `stop_capture.txt` show card 0 at 0 MiB used before and after, and only our server during the admitted window; card 1's foreign pid `847292` (12,836 MiB) is untouched. The `gpu0.lock` lease was held by our server. §2 and §3 state this. |
| **R2** (minor, attempt 2) cited card total 34,418 MiB vs the attempt-2 capture's 34,410 MiB. | Attempt 2's numbers are no longer used for the result. Attempt 6 cites its own capture: card 0 `21,569 MiB` of 46,068, and the app line `21,560 MiB` (two snapshots; the 9 MiB difference is explained by the 1 s sampling gap). |
| **R3** (minor, attempt 2) `RESULT.json.gpu.card_used_mib` was `0` against a 34,410 MiB capture. | `attempt-6/RESULT.json.gpu.card_used_mib` is **21569**, with `our_app_memory_mib` **21560**, both traceable to the attempt-6 captures. |
| **R4** (minor, attempt 2) the manifest note overstated what the capture map contains. | `captures/CAPTURE_MANIFEST_NOTE.md` now states the exact counts: attempt-2 manifest 22 / map 21; attempt-6 manifest 24 (everything except itself, including `RESULT.json`) / map 23 (everything except `RESULT.json` and `SHA256SUMS`). |
| **R5** (minor, attempt 2) the F1 verification command failed from the record directory. | The command is written as `(cd captures && sha256sum -c SHA256SUMS)`; attempt 6's is `(cd attempt-6 && sha256sum -c SHA256SUMS)`. |
| **R6** (minor, attempt 2) watcher affinity cited a server-only capture. | `attempt-6/logs/preflight6.log` records `pid 2734218's current affinity list: 0-62` for the watcher; `procs_at_ready.txt` records the watcher process line. §2 cites both. |

Attempt 5 (`20261202T2145Z` label, `preflight5/` on deepthought2) is a preserved engineering failure: it exited
`rc=1` before the watcher started because `preflight5/receipts/` did not exist, so it wrote no admission. The driver
was fixed to create `$P/receipts`; attempt 6 is the complete run.

## 2. Placement and lease

| Item | Value |
|---|---|
| Host / account | `deepthought2` / `dwong`, 128 logical CPUs, 1,006 GiB RAM |
| GPU | **card 0**, `GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa`, NVIDIA L40S 46,068 MiB, driver 570.211.01 |
| Card state | **empty:** 0 MiB used before start, 21,569 MiB at ready (ours only), 0 MiB after stop |
| Foreign occupancy | none on card 0; card 1 held pid `847292`, 12,836 MiB, untouched (`captures/gpu_apps_before.txt`, `gpu_apps_at_ready.txt`, `stop_capture.txt`) |
| Our server | 21,560 MiB (`captures/gpu_apps_at_ready.txt`); card total 21,569 MiB (`captures/gpu_at_ready.txt`), the 9 MiB difference is the 1 s sampling gap |
| Lease | `/ceph/dwong/paperc_a03_20261202/r1_locks/gpu0.lock`; held by the server process for its lifetime, `FREE` after (`captures/stop_capture.txt`) |
| Affinity | `0-62` (63 CPUs) for the server and the watcher (`captures/server_affinity.txt`; `logs/preflight6.log` watcher line) |
| Load | 1-minute `19.69` at ready against the ceiling 64 (`captures/load_at_ready.txt`) |
| Paper B | no Paper B process on deepthought2 (`captures/procs_at_ready.txt`); G.5 was running on TASL-2 at the same time, verified by the Compute status probe and reported separately, not from these deepthought2 captures |

Card selection was decided alone and is the fix for R1: R1-CARD-SHARE (1) says an empty card is taken first, and
card 0 was empty at the precondition check. Card 1's foreign process was not signalled, stopped or inspected
beyond its pid/GPU/memory.

## 3. What "exclusively leased" means here

The task card and `R1-PAPERC-E2-A03-DEEPTHOUGHT2` say "one **exclusively leased** L40S on deepthought2". Attempt 6
satisfies both readings at once:

- **The lease was exclusive.** Our `flock` on `gpu0.lock` was held for the whole server lifetime: the lock is
  taken in the server subshell (`run_preflight6.sh:48-56`), the watcher could publish `ready` only after its
  pre-ready `lease_held` check passed, and the lock is `FREE` after (`captures/stop_capture.txt`). The `HELD`
  interval itself is inferred from that code path and the `ready` publication, not directly captured.
- **The physical card was empty.** Card 0 had 0 MiB used and no compute process before the start and after the
  stop; during the admitted window it held only our server (21,569 MiB card total, 21,560 MiB our process). The
  only foreign process on the host was on card 1 (`847292`, 12,836 MiB) and was not touched.

If the a03 note nevertheless requires a different hardware condition, that is the note's decision; this record
does not need a repeat on an empty card because it was run on one.

## 4. GGUF and server staging

The GGUF was downloaded on deepthought2 from the pinned bartowski revision:
`bartowski/google_gemma-4-31B-it-GGUF@619aca7589c72be65dd968de8602ad23d68b5c14`, file
`google_gemma-4-31B-it-Q4_K_M.gguf`, **19,598,489,952 B**, sha256
`2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75`. It is the same file attempt 1 used; the
attempt-1 receipt is `captures/gguf.sha256`, and the reviewer re-read the full 19.6 GB digest at 20:58:53Z.

The llama-server binary is the **same bytes as the a02 Ada binary**: 17,864 B, sha256
`1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609`, version
`0.7.0-dev (build 11669, commit 620d2225c)`, built with GNU 11.4.0. Ada's `libstdc++.so.6.0.30` and
`libgcc_s.so.1` travel with it because deepthought2's system libstdc++ lacks `GLIBCXX_3.4.30`; the CUDA libraries
are deepthought2's CUDA 12.8 files. The **deepthought2 library manifest** is `88cf04cd…` (23 files); the Ada a02
manifest `d3f0232b…` does not apply here.

| Item | Value |
|---|---|
| GGUF path | `/ceph/dwong/paperc_a03_20261202/models/google_gemma-4-31B-it-Q4_K_M.gguf` |
| Server path | `/ceph/dwong/paperc_a03_20261202/opt/llama.cpp/build/bin/llama-server` |
| Deepthought2 library manifest | `88cf04cd8ef12bbcb23736d7e53b2b55353a12d0d3cde658e1748a0bb0bfbff4` |
| Manifest method | `ldd`-resolved absolute paths, `sha256sum` per file, lines sorted by path, sha256 of the text |

## 5. Inference settings and the admitted completion

The server argv was exactly:

```text
llama-server -m .../google_gemma-4-31B-it-Q4_K_M.gguf --host 127.0.0.1 --port 18095 \
  -ngl 999 -c 32768 -np 1 --jinja --chat-template-kwargs {"enable_thinking":false} \
  --cache-type-k q8_0 --cache-type-v q8_0 --alias gemma4_31b --no-webui
```

`--alias gemma4_31b` is a name only; it makes `/v1/models` return the `gemma4_31b` identity the watcher pins and
changes no inference setting. The settings match the a02 spec: bind `127.0.0.1`, context 32768, `-ngl 999`,
`-np 1`, jinja, thinking off, K/V `q8_0`, `cache_prompt=false`, temperature 0.2, one model. The build prints a
deprecation warning for `--chat-template-kwargs {"enable_thinking":false}` ("Use `--reasoning on` /
`--reasoning off`"); the run still returned no reasoning content. This is a compatibility note for the a03 note,
not a change made here: the argv is deliberately byte-identical to a02.

The admitted server (pid `2733997`, start ticks `537717907`) served the completion at `21:35:37Z`, **after**
`route_state: ready` (driver `READY` log time `21:35:36Z`; receipt `checked_utc` `21:35:35Z`). Request
`captures/request.json`: model `gemma4_31b`, seed `10901000`,
`max_tokens 16`, `temperature 0.2`, `cache_prompt false`. Response `captures/model_reply.json`: HTTP 200,
`content = "OK"`, `finish_reason = stop`, `model = gemma4_31b`, `cache_n = 0`, `prompt_n = 21`,
`predicted_n = 2`, no `reasoning_content` field. The server log records the same task and timings.

## 6. Watcher admission and machine-timed revocation

The reviewed watcher ran under the admitted 63-CPU affinity. `captures/admission_ready.json`:
`route_state: ready`, generation 0, `paper_b_clear: true`, watcher pid `2734218`, boot id
`35895e6e-a3e6-4cb7-bebd-b40151f32704`, server pid `2733997`, start ticks `537717907`, GPU, lease, GGUF/server
hashes and the full settings.

Revocation was injected by `SIGSTOP` on the bound server at `21:35:39.562221009Z`
(monotonic `5377187908830492`). The watcher published `captures/admission_revoked.json` with
`route_state: revoked`, generation 1, `paper_b_clear: false`, `revocation_kind: resource`,
`route_reason: "bound proposer is not running"`, `checked_utc: 21:35:45Z`; the observed elapsed time is
**5.761450275 s** (`receipts/revocation_timing.json`). The server was continued and then stopped.

## 7. Clean stop

After stopping only our own processes: no `llama-server` or watcher process remained; port `18095` was closed;
the `gpu0.lock` lease was `FREE`; card 0 returned to 0 MiB; card 1 remained at the foreign process only
(12,845 MiB total, 12,836 MiB foreign); no foreign process was signalled or touched
(`captures/stop_capture.txt`). The launcher wrapper tmux session `e2-a03-preflight6-20261202` remained alive on
its `sleep 7200` after the clean stop and was closed at `22:06:04Z`; it held no GPU, port or lease.

## 8. Evidence

All attempt-6 files are under `attempt-6/`; `attempt-6/SHA256SUMS` lists every file except itself (24 entries)
and `sha256sum -c` passes 24/24. `attempt-6/RESULT.json.captures` lists the 23 evidence files except `RESULT.json`
and `SHA256SUMS`. The main digests are:

| Evidence | sha256 |
|---|---|
| `attempt-6/RESULT.json` | `7111bea3412cd299917b3dc3f24eb001f8823fd81cb978d26ab7e8b58260e7f3` |
| `attempt-6/SHA256SUMS` | `9725c76a1745ff9f48de6b9afc6b7ec34a62f39a81ba4ae74adbfce9dd6284ab` |
| `attempt-6/captures/model_reply.json` | `b3f4a88cb0e4928bc3f3d6281f30b326f8ba1f958e4d24735d348c0110aa37cd` |
| `attempt-6/captures/admission_ready.json` | `fc0f734227d080a3c77750ac57c527e47393928ef5d7666ba556c89ef8990c9d` |
| `attempt-6/captures/admission_revoked.json` | `e3cc72b9fd476c3818d62090459b8a53b846ffa4a8c41d2483401fa11bee3753` |
| `attempt-6/captures/request.json` | `a47ea8921768ecbeb52b1a74a6d62e504eb5afc0234169ec5d65982087ce7609` |
| `attempt-6/captures/reply_meta.txt` | `4c0f196678ba65eea65e5078aa0fe749d10e24528c8002acb1a6e5090d2358e4` |
| `attempt-6/captures/gpu_at_ready.txt` | `72dd9cb1a7d2fd511cbbe05358727c954d407b04c687592b8540c0077a8d492b` |
| `attempt-6/captures/gpu_apps_at_ready.txt` | `4283a7cfe3bdec4bfa5e346e9bb29d2c61bcb5cf7263abb71e966ff36a5c923c` |
| `attempt-6/captures/load_at_ready.txt` | `16966d8f945086efab73b0400a6e9ee09b201cb69f99f51a4a09f2547f8cdcc3` |
| `attempt-6/captures/stop_capture.txt` | `072442c677138322d3488e52e2f53582d90a9d0abfbbd367f5686446d690dd9b` |
| `attempt-6/logs/preflight6.log` | `521cbea46b47bf2bfc013daef14e79a6de607b32c66a75575527222cff601b5d` |
| `attempt-6/logs/server.log` | `d3bac6c73fe7199a5865f6aa96b7f5aad3a3902421fa06347347a7100ac1b1eb` |
| `attempt-6/receipts/identity.json` | `ae4364c23b17b350fc99a7ad4cb77834ddc8e73bb06361dde4f5b0e13560fb19` |
| `attempt-6/receipts/revocation_timing.json` | `7453e3bb7dcf171c11fe36db6cda5a27ca92b9ad74c9185ce49df58ac74b7eba` |
| `attempt-6/run_preflight6.sh` | `ad856e2f622ed8537b83773192c85a74a6c7635736c37b4b7672894e7b039470` |
| `attempt-6/launch.sh` | `b50e2dd9b78d695b94d4b0d6b3b4d89852d9eb3dc07010cccd1669e53e37de28` |

`attempt-6/logs/watcher.log` is empty (sha256 `e3b0c442…7852b855`): the watcher publishes receipts and prints
nothing on a healthy run.

## 9. Superseded attempts (preserved)

| Attempt | Tip / remote tree | State |
|---|---|---|
| 1 | `912f24c02` / `/ceph/dwong/paperc_a03_20261202/{receipts,logs}` (the local `captures/` tree is committed here) | PASS claimed; review F1–F6 (manifest, pre-alias reply, wording, uncaptured memory, untimed revocation, unevidenced request). Preserved. |
| 2 | `7598d8b5e` / `preflight4/` | PASS claimed; re-check R1–R6 (empty card 0 not taken, 34,418 vs 34,410, `card_used_mib: 0`, manifest note, command form, watcher-affinity cite). Preserved and superseded by attempt 6. Its 34,418/`card_used_mib: 0` values are not used anywhere in this record. |
| 3 | `preflight2/` (`20261202T2110Z-a03-preflight2`) | engineering retry: driver start-time-index bug — no accepted result. Preserved on deepthought2. |
| 4 | `preflight3/` (`20261202T2120Z-a03-preflight3`) | engineering retry: the route was proved but the driver exited 1 on a log-path bug after the revocation — no accepted result. Preserved on deepthought2. |
| 5 | `preflight5/` (`20261202T2145Z-a03-preflight5`) | engineering failure `rc=1` before watcher start: missing `receipts/` directory. Log preserved; driver fixed. |

The executed `run_preflight6.sh` retains the string "attempt 2" in its header from its base. Its bytes are
hash-bound evidence and are left unchanged; the attempt id in `logs/preflight6.log`, `RESULT.json` and the
receipts (`20261202T2136Z-a03-preflight6`) is authoritative.

## 10. Tests, review and what this does not establish

No repository code changed on this branch; the preflight ran the reviewed merged route code at `3db387b7`.
`r1/tests` does not apply to a record-only preflight. The relevant executable checks are the two clean manifests
(17/17 attempt-1 captures and 24/24 attempt-6) and the code-hash matches. The independent review is the gate for
this record: attempt 1 was `NOT ACCEPTED` (F1–F6), attempt 2 was `NOT ACCEPTED` (R1–R6), and this attempt-6
record is submitted for a fresh re-check.

It does not establish a launch authorization, a pilot result, the full 60-root resource window, or that the a03
note's remaining conditions (the exact note bytes, signature and caps) are satisfied. It creates no E2 root,
manager call, CPU execution, charge or roster claim. The a03 note and its independent review of code, spec and
exact bytes remain local's and the author's steps before dispatch. The build's thinking-off flag is deprecated but
worked; the a03 note should choose its flag deliberately.

## 11. Decided alone

- Re-ran this card's synthetic preflight as a new attempt after the independent re-check's R1 required an empty
  card; attempt 1 and attempt 2 are preserved and were not edited.
- Took **card 0**, the empty L40S, under R1-CARD-SHARE (1), instead of sharing busy card 1; this is the card the
  earlier attempts should have taken.
- Retried after attempt 5's driver bug in a new attempt directory (`preflight6/`) rather than reusing the failed
  attempt's directory; the failed attempt is preserved.
- Tested revocation by `SIGSTOP` on our bound server; continued it, then stopped only our own processes and
  verified the lease, port and card were clean.

## 12. Reproduce

```bash
cd attempt-6
sha256sum -c SHA256SUMS
```

On deepthought2 the run is reproducible from `run_preflight6.sh`; it refuses to start if a server/watcher is
already present, if port 18095 is serving, or if the lease is held. The remote evidence tree is
`/ceph/dwong/paperc_a03_20261202/preflight6/` (captures, logs, receipts). Attempt 1's remote tree is
`/ceph/dwong/paperc_a03_20261202/{receipts,logs}`; attempts 2–5 are under `preflight{2,3,4,5}/`.
