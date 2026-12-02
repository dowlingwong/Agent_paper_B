# Paper C E2 a03 same-host preflight on deepthought2 — PASS

**Task.** `compute/20261202-08` (synthetic same-host preflight for R1-PAPERC-E2-A03-DEEPTHOUGHT2; supersedes
`compute/20261202-07`). No pilot root, manager call, CPU execution, charge or roster claim was created.

**Base.** `origin/main` `3db387b78f97bfdfc3db8aa3dd1802dabb3a1646` (R1-PAPERC-E2-A03-DEEPTHOUGHT2). The reviewed
route code used here is `paperC/src/paperc/e2_route.py` sha256
`b76038bfff832472d8a8cd300d112499a7f9f8b67b642d76432768e25b62ac3d` and
`paperC/scripts/e2_route_watch.py` sha256
`3b401ba40d8da9500765b5baf50f1a44b694be76a331ea7aada1a3811b4a9b57`, both from that commit.

**Result.** **PASS**: one exclusively leased L40S on deepthought2 served the same Gemma 4 31B Q4 GGUF with the
same inference settings on `127.0.0.1:18095`; a real local completion returned `OK` with no thinking content;
the reviewed watcher admitted the window (`route_state: ready`, `paper_b_clear: true`) and revoked it as a
`resource` stop within about 5 s when the bound server stopped. Both components ran under `taskset -c 0-62`,
with 1-minute load 22.42 against the 64 ceiling. The card was not empty; it held one foreign process
(12,836 MiB) and our server used 21,560 MiB, which is the R1-CARD-SHARE case. If the a03 note requires an
empty L40S, this binding must be repeated when one is free.

## 1. Placement and lease

| Item | Value |
|---|---|
| Host / account | `deepthought2` / `dwong`, 128 logical CPUs, 1,006 GiB RAM |
| GPU | card 1, `GPU-6db8ffb7-36c1-59b6-8106-43d8851b2279`, NVIDIA L40S 46,068 MiB, driver 570.211.01 |
| Foreign occupancy | one process, pid `847292`, 12,836 MiB (untouched) |
| Our server | 21,560 MiB peak, 0 % utilisation at the runtime capture |
| Lease | `/ceph/dwong/paperc_a03_20261202/r1_locks/gpu1.lock`, held by `flock` pids 2686085/2686088 for the server lifetime; `flock -n` said `HELD` while it ran and `FREE` after the stop |
| Affinity | `0-62` (63 CPUs) for the watcher and for the server; `taskset -pc` capture in `captures/runtime_capture.txt` |
| Load | `20.44` at the environment capture, `22.42` at the runtime capture (ceiling 64) |
| Paper B | no Paper B job on deepthought2 during the preflight; G.5 was running on TASL-2 |

## 2. GGUF and server staging

The GGUF was downloaded directly on deepthought2 from the pinned bartowski revision, so no Mac relay was used:
`bartowski/google_gemma-4-31B-it-GGUF@619aca7589c72be65dd968de8602ad23d68b5c14`, file
`google_gemma-4-31B-it-Q4_K_M.gguf`, 19,598,489,952 B, sha256
`2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75`. The download job
`e2-a03-gguf-20261202` finished at `20:37:37Z` and the receipt is `captures/gguf.sha256`; the sha256 was
recomputed before the move from `.part`.

The llama-server binary is the **same bytes** as the a02 Ada binary: sha256
`1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609`, version
`0.7.0-dev (build 11669, commit 620d2225c)`, built with GNU 11.4.0. The whole `build/bin` tree was copied from
Ada, together with Ada's `libstdc++.so.6.0.30` and `libgcc_s.so.1` because deepthought2's system libstdc++ lacks
`GLIBCXX_3.4.30`. The CUDA libraries are deepthought2's CUDA 12.8 files. The resulting library manifest is
different from the Ada a02 manifest and must not be confused with it:

| Item | Value |
|---|---|
| Ada a02 library manifest | `d3f0232b356d8bfa0dafaff69e3c8e808f7d6c0ab8ec7f5b2312702961b06930` |
| **deepthought2 a03 manifest** | **`88cf04cd8ef12bbcb23736d7e53b2b55353a12d0d3cde658e1748a0bb0bfbff4`** (23 files) |
| Manifest method | `ldd`-resolved absolute paths, `sha256sum` per file, lines sorted by path, sha256 of the text (`captures/libs_manifest.txt`, `captures/libs_sha256.txt`) |
| Server path | `/ceph/dwong/paperc_a03_20261202/opt/llama.cpp/build/bin/llama-server` |
| GGUF path | `/ceph/dwong/paperc_a03_20261202/models/google_gemma-4-31B-it-Q4_K_M.gguf` |

## 3. Inference settings and local reply

The server argv was exactly:

```text
llama-server -m .../google_gemma-4-31B-it-Q4_K_M.gguf --host 127.0.0.1 --port 18095 \
  -ngl 999 -c 32768 -np 1 --jinja --chat-template-kwargs {"enable_thinking":false} \
  --cache-type-k q8_0 --cache-type-v q8_0 --alias gemma4_31b --no-webui
```

`--alias gemma4_31b` is a name only; it makes `/v1/models` return the `gemma4_31b` identity the watcher pins.
It changes no inference setting. The settings match the a02 spec: bind `127.0.0.1`, context 32768, `-ngl 999`,
`-np 1`, jinja, thinking off, K/V `q8_0`, `cache_prompt=false`, temperature 0.2, one model.

A synthetic request with seed `10901000`, `cache_prompt=false`, `max_tokens=16` returned HTTP 200 and
`content = "OK"`, `finish_reason = "stop"`, `reasoning_content = null`, `cache_n = 0`, `prompt_n = 21`,
`predicted_n = 2`. The response JSON is `captures/model_reply.json` (sha256
`7f6ad8fab30dda765753f4a013dee0b0bcd0c4d746791c9add7bbfd7902d155e`). No pilot prompt, root or label was
read.

## 4. Watcher admission and revocation

The reviewed watcher ran under the admitted 63-CPU affinity. The ready receipt is
`captures/admission_ready.json` (sha256 `e8088b2a456e3a701d1f65d0f92b48c42ae3be3816c01bd1af425944d9e3f67f`):
`route_state: ready`, generation 0, `paper_b_clear: true`, watcher pid `2686839`, boot id
`35895e6e-a3e6-4cb7-bebd-b40151f32704`, server pid `2686088`, start ticks `537398767`, GPU
`GPU-6db8ffb7-36c1-59b6-8106-43d8851b2279`, lease, GGUF/server hashes and the full settings. The watcher's own
affinity was `0-62` (63 CPUs).

Revocation was injected by `SIGSTOP` on the bound server at `20:43:31Z`. Within 5 s the watcher published
`captures/admission_revoked.json` (sha256
`21832f908d172b31b321667ae7d2f288ef4829b734dee8d8f19876d7af39f414`): `route_state: revoked`,
generation 1, `paper_b_clear: false`, `revocation_kind: resource`, `route_reason: "bound proposer is not
running"`, `checked_utc: 20:43:35Z`. The watcher exited; the server was continued and then stopped.

The environment capture hit a transient `Cannot allocate memory` on
`/proc/sys/kernel/random/boot_id`; the watcher read the same file successfully a few seconds later and the
ready receipt carries its value. This is a transient host read, not a missing binding.

## 5. Clean stop

After stopping only our own processes: no `llama-server`, watcher or preflight tmux session remained; port
`18095` was closed; the lease was `FREE`; card 1 returned to the foreign process only (12,845 MiB); no foreign
process was signalled or touched. See `captures/stop_capture.txt`.

## 6. Evidence

All files are under `captures/`; `captures/SHA256SUMS` is the list. The main digests are:

| Evidence | sha256 |
|---|---|
| `preflight_result.json` | `372fee373c3eb1d799f2aa29a4ea74d6a7ebc1e41a6c23f28bf7a60ba21ac224` |
| `identity.json` | `77df503ff399aeb99341e6a44c0ee00587965be6625d0ae62bcd53ea40264d90` |
| `admission_ready.json` | `e8088b2a456e3a701d1f65d0f92b48c42ae3be3816c01bd1af425944d9e3f67f` |
| `admission_revoked.json` | `21832f908d172b31b321667ae7d2f288ef4829b734dee8d8f19876d7af39f414` |
| `model_reply.json` | `7f6ad8fab30dda765753f4a013dee0b0bcd0c4d746791c9add7bbfd7902d155e` |
| `libs_manifest.txt` | `88cf04cd8ef12bbcb23736d7e53b2b55353a12d0d3cde658e1748a0bb0bfbff4` (this is the manifest hash) |
| `server.log` | `3659fe5b835762b97c3bd6b8b73ab5099d96b51d5dc614565a499d0bab9b8f6f` |
| `env_capture.txt` | `92f96324e106d0a3517b31457599bbe2b4dba4289b7d622c9752acdbae75cd65` |
| `runtime_capture.txt` | `c4630eca1eab5ddab8ffcfeeb3b548a728bbd21ae60c86a21bdc91e372abf1bf` |
| `stop_capture.txt` | `86ecf273cfaa5cd790de26e08db7f43a9c5ac0a247ccea5774bd710792e862c3` |

## 7. What the a03 binding must take from this

- GGUF: `2959c1b0…` at `/ceph/dwong/paperc_a03_20261202/models/google_gemma-4-31B-it-Q4_K_M.gguf` (byte-identical
  to a02; the path is new).
- Server: `1d01aca7…` at `/ceph/dwong/paperc_a03_20261202/opt/llama.cpp/build/bin/llama-server`; **new**
  library manifest `88cf04cd…`; the Ada `d3f0232b…` manifest does not apply on deepthought2.
- GPU: L40S card 1, `GPU-6db8ffb7-…`; lease `/ceph/dwong/paperc_a03_20261202/r1_locks/gpu1.lock`.
- Model id: `gemma4_31b` (`--alias`); base URL `http://127.0.0.1:18095/v1`; route = same-host loopback.
- CPU: 63 CPUs `0-62`, load ceiling 64. The card was shared with one foreign process under R1-CARD-SHARE; an
  empty-card requirement would need a new binding.

## 8. Tests, review and what this does not establish

No repository code changed on this branch; the preflight ran the reviewed merged route code at `3db387b7`.
`r1/tests` does not apply to a record-only preflight. The task's independent review is the gate for this
record; its verdict and any minors are on the review branch and in the Compute report.

It does not establish a launch authorization, a pilot result, the full 60-root resource window, or an empty
L40S. It creates no E2 root, manager call, CPU execution, charge or roster claim. The a03 note and its
independent review of code, spec and exact bytes remain local's and the author's steps before dispatch.

## Decided alone

- Staged the GGUF from the pinned public HF revision directly on deepthought2 (faster than a Mac relay) and
  verified the full sha256 before the move.
- Copied the exact Ada server binary plus Ada's `libstdc++`/`libgcc` rather than rebuilding, and recorded the
  new deepthought2 library manifest.
- Added `--alias gemma4_31b` so the watcher's pinned model identity matches the a02 model name; no inference
  setting changed.
- Took card 1, the L40S with the larger free-memory margin, and shared it with the foreign process under
  R1-CARD-SHARE; did not touch that process.
- Tested revocation by `SIGSTOP` on our bound server; continued it, then stopped only our own processes and
  verified the lease, port and card were clean.
