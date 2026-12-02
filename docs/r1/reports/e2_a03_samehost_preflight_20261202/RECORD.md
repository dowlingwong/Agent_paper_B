# Paper C E2 a03 same-host preflight on deepthought2 — PASS (attempt 2)

**Task.** `compute/20261202-08` (synthetic same-host preflight for `R1-PAPERC-E2-A03-DEEPTHOUGHT2`; supersedes
`compute/20261202-07`). No pilot root, manager call, CPU execution, charge or roster claim was created.

**Base.** `origin/main` `3db387b78f97bfdfc3db8aa3dd1802dabb3a1646` (R1-PAPERC-E2-A03-DEEPTHOUGHT2). The reviewed
route code is `paperC/src/paperc/e2_route.py` sha256
`b76038bfff832472d8a8cd300d112499a7f9f8b67b642d76432768e25b62ac3d` and
`paperC/scripts/e2_route_watch.py` sha256
`3b401ba40d8da9500765b5baf50f1a44b694be76a331ea7aada1a3811b4a9b57`, both read from that commit.

**Result.** **PASS** on attempt `20261202T2125Z-a03-preflight4`: one L40S on deepthought2, held under our exclusive
flock lease, served the same Gemma 4 31B Q4 GGUF with the same inference settings on `127.0.0.1:18095`; a real
completion taken **after admission** returned `OK` with no reasoning content; the reviewed watcher admitted the
window (`route_state: ready`, `paper_b_clear: true`) and revoked it as a `resource` stop **5.558 s** after a
machine-timed `SIGSTOP` on the bound server. Both components ran under `taskset -c 0-62` (63 CPUs), 1-minute load
`20.26` against the ceiling 64. The card was **not empty**: one foreign process (pid `847292`, 12,836 MiB) was
present and untouched; our server used 21,560 MiB beside it under R1-CARD-SHARE.

Attempt 1 (`912f24c02`) is preserved below as superseded. An independent review of it returned **NOT ACCEPTED**
(F1–F6); §1 states each fix. Attempts 2 and 3 were engineering retries of this card's own synthetic check, not new
evidence paths: attempt 2 exposed a start-time-index bug in the new driver, attempt 3 proved the route but its
driver exited 1 on a log-path bug after the revocation. Attempt 4 is the complete run recorded here.

## 1. The independent review of attempt 1 and what was changed

The review is `docs/r1/reviews/REVIEW_COMPUTE_20261202_08_E2_A03_PREFLIGHT.md` (`NOT ACCEPTED`, F1–F6).

| Finding | Fix in this record |
|---|---|
| **F1** (major) `captures/SHA256SUMS` listed `gguf.log` and `server.log`, which were absent from the tree, so `sha256sum -c` failed; `preflight_result.json` repeated the gap. | Both logs are now committed under `captures/`; `sha256sum -c captures/SHA256SUMS` is 17/17 OK. Attempt 2 has its own complete `attempt-2/SHA256SUMS` (22 files) and `attempt-2/RESULT.json.captures` (21 files; it cannot hash itself or the manifest). `captures/CAPTURE_MANIFEST_NOTE.md` records the history. |
| **F2** (major) the §3 reply came from a pre-`--alias` server (pid `2683563`), not the admitted server (pid `2686088`). | The attempt-2 completion is taken **after** `route_state: ready`, from the same pid `2711145` that issued the ready receipt; `request.json`, `reply_meta.txt` (HTTP 200, UTC), `model_reply.json` and the server log that records the request are committed. |
| **F3** (minor) "exclusively leased" was unqualified against the shared card. | §3 states the two senses and the condition for the note: our flock lease was exclusive; the physical card was shared under R1-CARD-SHARE. If the a03 note reads the row as a physically empty card, repeat on an empty card. |
| **F4** (minor) 21,560 MiB was in no capture. | `captures/gpu_apps_at_ready.txt` now shows pid `2711145`, L40S, **21,560 MiB**; the card total is 34,418 MiB used of 46,068 and the foreign process 12,836 MiB (`captures/gpu_at_ready.txt`). |
| **F5** (minor) the "within about 5 s" interval was not machine-measured. | `receipts/revocation_timing.json` records the `SIGSTOP` UTC and monotonic time, the observed revoked time, and **5.558 s** elapsed; the receipt's own `checked_utc` is `21:08:49Z`. |
| **F6** (minor) request settings and the start load were partly unevidenced. | `captures/request.json` carries `model`, `seed 10901000`, `max_tokens 16`, `temperature 0.2`, `cache_prompt false`; `captures/reply_meta.txt` carries the HTTP status and request/response UTC; `captures/load_at_ready.txt` is the load sample `20.26`. The attempt-1 `load_1m_at_start 50.65` is not used. |

## 2. Placement and lease

| Item | Value |
|---|---|
| Host / account | `deepthought2` / `dwong`, 128 logical CPUs, 1,006 GiB RAM |
| GPU | card 1, `GPU-6db8ffb7-36c1-59b6-8106-43d8851b2279`, NVIDIA L40S 46,068 MiB, driver 570.211.01 |
| Foreign occupancy | one process, pid `847292`, 12,836 MiB, untouched (`captures/gpu_apps_before.txt`, `gpu_apps_at_ready.txt`) |
| Our server | 21,560 MiB (`captures/gpu_apps_at_ready.txt`); card total used 34,418 MiB of 46,068 (`captures/gpu_at_ready.txt`) |
| Lease | `/ceph/dwong/paperc_a03_20261202/r1_locks/gpu1.lock`; held by the server process for its lifetime, `FREE` after (`captures/stop_capture.txt`) |
| Affinity | `0-62` (63 CPUs) for the server and the watcher (`captures/server_affinity.txt`, receipt) |
| Load | 1-minute `20.26` at ready against the ceiling 64 (`captures/load_at_ready.txt`) |
| Paper B | no Paper B process on deepthought2; G.5 ran on TASL-2 throughout (`captures/procs_at_ready.txt`) |

## 3. What "exclusively leased" means here

The task card and `R1-PAPERC-E2-A03-DEEPTHOUGHT2` say "one **exclusively leased** L40S on deepthought2". Two
different conditions are in play and this record states both:

- **The lease was exclusive.** Our `flock` on `gpu1.lock` was held for the whole server lifetime (`HELD` while it
  ran, `FREE` after); no other agent's job held or took it.
- **The physical card was not empty.** One foreign process (pid `847292`, 12,836 MiB) was present. Our 21,560 MiB
  ran beside it under R1-CARD-SHARE, which permits a shared card when the memory fits; the foreign process was not
  signalled, stopped or inspected beyond its pid/GPU/memory.

If the a03 note reads "exclusively leased" as a physically empty card, this preflight does not satisfy that
reading and the binding must be repeated when an L40S is empty. The route itself is proven on the shared card.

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

The admitted server (pid `2711145`, start ticks `537556307`) served the completion at `21:08:41Z`, **after**
`route_state: ready` at `21:08:39Z`. Request `captures/request.json`: model `gemma4_31b`, seed `10901000`,
`max_tokens 16`, `temperature 0.2`, `cache_prompt false`. Response `captures/model_reply.json`: HTTP 200,
`content = "OK"`, `finish_reason = stop`, `model = gemma4_31b`, `cache_n = 0`, `prompt_n = 21`,
`predicted_n = 2`, no `reasoning_content` field. The server log records the same task and timings.

## 6. Watcher admission and machine-timed revocation

The reviewed watcher ran under the admitted 63-CPU affinity. `captures/admission_ready.json`:
`route_state: ready`, generation 0, `paper_b_clear: true`, watcher pid `2711371`, boot id
`35895e6e-a3e6-4cb7-bebd-b40151f32704`, server pid `2711145`, start ticks `537556307`, GPU, lease, GGUF/server
hashes and the full settings.

Revocation was injected by `SIGSTOP` on the bound server at `21:08:43.805285338Z`
(monotonic `5375572153606592`). The watcher published `captures/admission_revoked.json` with
`route_state: revoked`, generation 1, `paper_b_clear: false`, `revocation_kind: resource`,
`route_reason: "bound proposer is not running"`, `checked_utc: 21:08:49Z`; the observed elapsed time is
**5.558364008 s** (`receipts/revocation_timing.json`). The server was continued and then stopped.

## 7. Clean stop

After stopping only our own processes: no `llama-server`, watcher or preflight tmux session remained; port
`18095` was closed; the lease was `FREE`; card 1 returned to the foreign process only (12,845 MiB); no foreign
process was signalled or touched (`captures/stop_capture.txt`).

## 8. Evidence

All attempt-2 files are under `attempt-2/`; `attempt-2/SHA256SUMS` lists every file except itself (22 entries)
and `sha256sum -c` passes. The main digests are:

| Evidence | sha256 |
|---|---|
| `attempt-2/RESULT.json` | `741641fcb5bc3ce9da25d11990df9c30a6e56674a71616ba26de7ec97a482f90` |
| `attempt-2/SHA256SUMS` | `f5c347838ad372160fbbdad8de402bef7c4f8e4aed349f008ab744070470175e` |
| `attempt-2/captures/model_reply.json` | `82d5c9f123379b094a1ce55e30b7b46cdffb608ce246d2faee8540b7c720a440` |
| `attempt-2/captures/admission_ready.json` | `a60e843c2449e5f73a3f225087c39e59c5c47e180ca91ddf3e11b5ff2e03656f` |
| `attempt-2/captures/admission_revoked.json` | `7c61db96a72a4e3c4e47838b2cf56e04d63e6501565b9e7872e838fa84c0d0df` |
| `attempt-2/captures/request.json` | `a47ea8921768ecbeb52b1a74a6d62e504eb5afc0234169ec5d65982087ce7609` |
| `attempt-2/captures/reply_meta.txt` | `a34eb249accb989a8cc8487b19164fb6a5f7b5f01c9fd84afdb1947001d319a4` |
| `attempt-2/captures/gpu_apps_at_ready.txt` | `5061b5a795a9968089026167eaa44d3890e87f8846567c6b5075c12f02268098` |
| `attempt-2/captures/stop_capture.txt` | `b7e70c21e14c78d55aa25ec6ae6d037ff00f978761eab9b833c1ff9c2e3f3152` |
| `attempt-2/logs/server.log` | `0b4630128be1e55d830a15a507f492a9e5da773284d280a050450b4094015e79` |
| `attempt-2/logs/preflight4.log` | `5eefcf4e976bf67c82ba1e589b5cc7922d26396996bd0bccb6e9136f1c2b38b4` |
| `attempt-2/receipts/identity.json` | `bb69729db4bd6b94562f0f2fe04e89bc1304e7a935c34eb33ae731bcd66d7338` |
| `attempt-2/receipts/revocation_timing.json` | `22934233d4112f76e17b6f0ad140666564a33d1d39d839f7ff85ed93c788807b` |
| `attempt-2/run_preflight4.sh` | `dc221bdbb777e4ab5d2ac436f89ef8d8903d0401354417651ab3e41c3f5541a1` |

`attempt-2/logs/watcher.log` is empty (sha256 `e3b0c442…7985b855`): the watcher publishes receipts and prints
nothing on a healthy run.

## 9. Attempt 1 (preserved, superseded)

Attempt 1 is tip `912f24c02102af943d0a389220cd97e1e85fe293`; its files are `captures/` and its narrative is this
section rather than a separate file. It proved the route but the independent review did not accept the record:
its manifest listed two uncommitted logs (F1), its completion came from a pre-`--alias` instance (F2), its 21,560
MiB figure had no capture (F4) and its revocation interval was not machine-timed (F5). The two missing logs are now
committed and the attempt-1 manifest verifies; `captures/CAPTURE_MANIFEST_NOTE.md` records that
`captures/preflight_result.json` still carries the original partial `captures` map, which is not authoritative.
Attempt 1's receipts and hashes remain as recorded; nothing in them was edited.

## 10. Tests, review and what this does not establish

No repository code changed on this branch; the preflight ran the reviewed merged route code at `3db387b7`.
`r1/tests` does not apply to a record-only preflight. The task's independent review is the gate for this record;
attempt 1's verdict was `NOT ACCEPTED`, and the re-check of this attempt is on the review branch and in the Compute
report.

It does not establish a launch authorization, a pilot result, the full 60-root resource window, or a physically
empty L40S. It creates no E2 root, manager call, CPU execution, charge or roster claim. The a03 note and its
independent review of code, spec and exact bytes remain local's and the author's steps before dispatch. The build's
thinking-off flag is deprecated but worked; the a03 note should choose its flag deliberately.

## 11. Decided alone

- Re-ran this card's synthetic preflight as a new attempt after the review's F2 required an admitted-server
  completion; attempt 1 is preserved and was not edited.
- Staged nothing new: reused the already-verified GGUF and server bytes, and took card 1 again (the L40S with the
  larger free-memory margin), sharing it with the foreign process under R1-CARD-SHARE.
- Tested revocation by `SIGSTOP` on our bound server; continued it, then stopped only our own processes and
  verified the lease, port and card were clean.
- Chose a driver that records the injection and receipt monotonic times so F5 is machine-measured.

## 12. Reproduce

```bash
cd attempt-2
sha256sum -c SHA256SUMS
```

On deepthought2 the run is reproducible from `run_preflight4.sh`; it refuses to start if a server/watcher is
already present, if port 18095 is serving, or if the lease is held. The remote evidence tree is
`/ceph/dwong/paperc_a03_20261202/preflight4/` (captures, logs, receipts). Attempt 1's remote tree is
`/ceph/dwong/paperc_a03_20261202/{receipts,logs}`.
