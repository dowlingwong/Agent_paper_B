# Paper C digits E2 pilot — label-free binding receipt (compute/20261201-07)

**Result: PASS.** The complete candidate route is bound live and the reviewed runner's
`--preflight` returned `rc 0`. No pilot job ran, no attempt root was claimed, and the temporary
proposer server, Mac two-hop forward and resource watcher were stopped and verified closed.

**Task.** `compute/20261201-07` (Paper C E2 relevance pilot: binding receipt before signature; no job).
**Base.** `origin/main` `dfd61335cc023e81760f9f21725a5116b57c84af`; queue
`origin/coord/coordinator` `b2efe2a75` (STATE 17:05 CET); `origin/coord/compute` `5f7a92d1`.
**Deliverable branch.** `compute-20261201-07-e2-pilot-binding`.

## 1. What was bound

| Item | Value |
|---|---|
| Paper code commit | `d7d1d02165f5bab594b11b72539b616cc69a3678` (clean, detached) |
| Harness commit | `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2` (clean, no injected runtime files) |
| Reviewed spec | `docs/r1/proposals/PAPERC_DIGITS_E2_PILOT_SPEC_DRAFT_20261201.json`, sha256 `4d484fc61835fb308b8e6fe5b184a8eeacb1c135cd5297922bb1dd3911c2deb4` |
| Manifest | sha256 `c65bb4d992c0f16a33cf68c9c8786291552611d0478d24e82bc9d8da0fc09265` |
| Draft note | `docs/r1/authorizations/PAPERC_DIGITS_E2_PILOT_AUTHORIZATION_DRAFT_20261201.md` |
| Code checkout | `/ceph/dwong/paperc_digits_e2_preflight_20261201/paper` |
| Harness checkout | `/ceph/dwong/paperc_digits_e2_preflight_20261201/harness` |

The reviewed spec is a published artifact separate from the code commit: at `d7d1d021` the
tracked copy of the spec is the earlier `8068ab1f…`, while `4d484fc6…` is the reviewed spec on
`main` (`d574a6eb6`). The launch contract stages `--spec` from the published spec, not from the
checkout, and all seven `spec["artifacts"]` hashes match at `d7d1d021` (checked with the published
spec). The preflight therefore used the published spec bytes and passed. No note change is required
for the code pin; the operator must stage the published spec (already the written procedure).

## 2. Worker leg — deepthought2

| Item | Value |
|---|---|
| Host / account | `deepthought2`, `dwong` |
| Interpreter | `/ceph/dwong/r1_prepare_20261025/venv/bin/python3`, Python 3.13.15, realpath `…/cpython-3.13.15-linux-x86_64-gnu/bin/python3.13` |
| Versions | numpy 2.4.4, pandas 3.0.3, scikit-learn 1.8.0, scipy 1.17.1 |
| `package_list_sha256` | `a089bbf1fc7522a596631f4dd9535a18866336ff18edbbae14932106d94f16d3` (matches the spec) |
| CPU admission | affinity 63 logical CPUs `0–62` (`taskset`), 10 reserved inside the set, load 7.5–8.8 at the binding (ceiling 64) |
| Memory / disk | 940 GiB available; `/ceph` 331 TiB free; `/tmp` 432 GB free. Binding-time figures; a later read-only re-check is `captures/free_df_recheck_20261201.txt` (review F4). |
| Paper B occupancy | no `g5_tasl.py`, `audit_g5`, `d3_analysis` or Paper B process on deepthought2; G.5 was running on TASL-2 |

## 3. Proposer leg — Ada card 2

| Item | Value |
|---|---|
| Host / account | `ucrtasl`, `zli538` |
| GPU | card 2, `GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154`, RTX 6000 Ada 49,140 MiB |
| Lease | `/data1/zli538/r1_locks/gpu2.lock`, held by `flock` pid `1744930`; `flock -n` returned LEASE-HELD while the server ran |
| Server | pid `1744934`, start ticks `525041780`; argv exactly the spec-bound launcher argv |
| Binary | `…/paperb_d3a_20261129/opt/llama.cpp/build/bin/llama-server`, sha256 `1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609` |
| GGUF | `…/models/google_gemma-4-31B-it-Q4_K_M.gguf`, 19,598,489,952 B, sha256 `2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75` |
| Loaded libraries | 22 `ldd`-resolved files; manifest sorted by hash = `d3f0232b356d8bfa0dafaff69e3c8e808f7d6c0ab8ec7f5b2312702961b06930` (matches the spec) |
| Settings | `127.0.0.1:18095`, `-ngl 999 -c 32768 -np 1 --jinja`, `enable_thinking:false`, K/V `q8_0`, `cache_prompt:false`, `--no-webui` |
| Card sharing | at binding the card also held two foreign `zihaozhao` processes: `grounding-dino` pid `1746509` (3,014 MiB) and `sam3` pid `1746513` (5,682 MiB). Our server used 21,668 MiB; card total 31,036/49,140 MiB. No foreign process was touched. |
| Route | R1 Mac two-hop: Mac `-L 18095` to Ada + Mac `-R 18095` to deepthought2, both loopback only |

Live endpoint from deepthought2: `/v1/models` returned the GGUF model with `n_ctx 32768`;
two identical toy completions with request seed `10901000` and `cache_prompt:false` both returned
`OK`, `cache_n = 0`, `cached_tokens = 0`, and no `reasoning_content`. The response does not echo the
seed, so this is an explicit-seed endpoint check, not a D26 end-to-end proof (the preflight does not
call the proposer).

## 4. Admission receipt and watcher

`admission.json` (sha256 `8962ecf990743dd0a575d62a16309b18111f8cbfa8ee3a3859597c7ec821bdd9`)
is outside all attempt trees and carries every field the draft names: `attempt_id`
`20261201T1430Z-a01`, `paper_b_clear: true`, sorted 63-CPU affinity, proposer host/account/port,
route, GPU UUID, lease, GGUF/server/library hashes, server settings, `base_url`, live `server_pid`,
`server_process_started`, `compute_job_id`, `checked_utc`, and the watcher pid/start ticks/boot id.

The pinned runner writes the receipt with an exclusive-create `open("xb")` of canonical bytes
(`paperC/src/paperc/e2_pilot_run.py:50,390`), not a temp+rename; it is therefore not atomic in the
strict sense. The file is complete and hash-bound. This is recorded as a limitation of the reviewed
runner to close before the dispatch receipt (review F5).

Watcher: `deepthought2` pid `972384`, start ticks `527098383`, boot id
`35895e6e-a3e6-4cb7-bebd-b40151f32704`; it polled the loopback endpoint, load ceiling and Paper B
processes every 3 s and wrote atomic status. The self-test with a dead endpoint (`18096`) wrote
`reason: forward_unavailable`; its exit code was not separately captured (review F3). The live
watcher admitted the window with `forward_ok: true`, load 7.5–8.8 and no Paper B process.

## 5. Seed/registry overlap check

`paperc.e2_pilot.check_registry` passed on the published registry plus
`registry_e2_extension_v1.json`; the rebuilt manifest is `c65bb4d…`. Reserved and checked:
roots `[54000, 54060)`, audits `[10500000, 10560000)`, bootstrap key `61111`; disjoint from the
base registry, the Paper B reservations, measurement (a)/(b), the E-SYN labels and the declared
D.3 ranges. Full interval list is in `captures/preflight_capture_20261201.txt`.

## 6. No job started

The three attempt destinations were absent at preflight and remain absent:

- `/ceph/dwong/paperc_digits_e2/20261201T1430Z-a01`
- `/tmp/paperc_digits_e2_20261201T1430Z-a01`
- `/ceph/srv/dwong/paperb/paperc_digits_e2/20261201T1430Z-a01`

The preflight does not claim an attempt, create output, invoke the proposer or run a digits worker.
Only the temporary binding server and the watcher ran.

## 7. Stop state — verified clean

- Ada: no tmux session, no `llama-server`, port `18095` closed, `gpu2.lock` LEASE-FREE; card 2
  returned to the foreign processes only (at the stop capture: 3,014 + 7,024 MiB, not ours; the
  binding-time figures were 3,014 + 5,682 MiB, and the foreign `sam3` process grew after the binding).
- deepthought2: no listener on `18095`, watcher pid `972384` gone.
- Mac: no listener on `18095`; both SSH forward processes gone; the stale server-side `-R` session
  (`session-78069`) was terminated after the client died.
- Final server log: sha256 `41e581e298d0b057d8db2a3ed1a19c995092a42ffae2e12fce167408f4eec92c`;
  committed as `captures/server_e2_binding_20261201.log` (3,198 B).
- Full capture: `captures/stop_verification.txt` (sha256 `405cb8cd…`).

## 8. Tests and review

- Reviewed runner `--preflight`: success-path record, stdout
  `captures/preflight_stdout.json` (sha256 `48d5c97c…`), empty stderr. The wrapper exit code was not
  separately captured; `rc 0` is inferred from the success-shaped record and the runner's `main()`
  return path. Capture it explicitly at dispatch (review F3).
- Watcher revocation self-test: `captures/selftest_close.json` (`reason: forward_unavailable`); `rc 3`
  is likewise inferred from that record and the code, not a separately captured exit code (review F3).
- Endpoint: `/v1/models` 200, two completions 200, `cache_n 0`, no thinking content.
- Hashes: captured in `captures/SHA256SUMS`.
- No repository code changed; no `r1/tests` run is required for this receipt. Independent review
  round 1 (NOT ACCEPTED, F1–F6) and round 2 are on `compute-20261201-07-e2-pilot-binding-review`
  and `…-review-r2`.

## 9. Paper B priority and what happens next

At the binding, Paper B had no process on deepthought2 and no process on Ada card 2; G.5 was on
TASL-2/7 and D.3a had finished. P.4 phase 2, D.3b and the arms wait on G.5; none was displaced.
Card 2 was shared only with foreign users' processes (R1-CARD-SHARE), and no foreign process was
signalled or touched.

Next: the coordinator/local signs the note and publishes `R1-PAPERC-E2-PILOT-LAUNCH`; Compute then
repeats the live receipt at dispatch (fresh server, watcher, pids and `checked_utc`), with Paper B
priority. **This receipt is a pre-signature binding and must not be reused as the dispatch receipt.**
G.5 node 7 remained the active Paper B job during this preflight.

## Decided alone

Staged a clean paper/harness checkout under `/ceph/dwong/paperc_digits_e2_preflight_20261201`; used
Ada card 2 while it held only foreign users' processes; used the published spec separately from the
code checkout; chose `20261201T1430Z-a01` (the draft's attempt id) for the read-only preflight;
stopped the server immediately after the preflight. No launch, no evidence read, no file deleted.
