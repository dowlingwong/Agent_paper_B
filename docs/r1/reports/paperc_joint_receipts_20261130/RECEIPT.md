# Paper C (a)/(b) joint-signature compute receipts — 30 Nov 2026

**Task:** `compute/20261130-07` (live receipts for the joint signature packet; label-free; no Paper C job).
**Card base:** `449f0f8116d0adb4cf7f35b96e49b3ac8958a276` (Local's handoff, drafts merged).
**Branch point:** `b89777dfb7425c47938cdc3a75d5ec78ef0d8cd6` (`origin/main` when this branch was cut;
the later `local-20261130-12` merge adds the D.3b A5 wrapper, not a Paper C artifact; the two drafts and the
(b) spec are byte-identical to the card base).
**Deliverable branch:** `compute-20261130-07-paperc-receipts`.

**Result.** The deepthought CPU windows for (a) and (b) are available and are not needed by Paper B now.
The (b) proposer is bound live on a spare Ada RTX 6000 Ada: card 2 `GPU-f439cca8…`, port 18095, the exact
D.3a GGUF/binary/argv, `cache_prompt=false` and an explicit-seed determinism check end-to-end. The D26
`manager_seed()` path is bound by the published harness code and a formula check, not by a real proposer
call. The deepthought loopback forward was demonstrated only as a compute-worker-owned two-hop (Mac `-L` +
`-R`); a **deepthought-origin** forward is blocked by SSH authentication and needs a credential decision.
**No Paper C measurement or campaign was launched.** The only remote job was the temporary label-free
binding server; it was stopped and no server is left running. The one open dependency is **forward
origin** (a launch condition, not a signature condition); the (b) output parent `/work/dwong` is also
tight (4.48 GiB free) and needs a signature-time check.

## 1. Paper B priority check

Reconciled at 2026-11-30T02:54–03:00Z from the signed `PAPER_B_PLAN.md`, the compute journal, `STATE.md`,
the live hosts and the scheduler. Paper B has no CPU demand on deepthought in this window.

| Paper B item | Live state | Conflicts with (a)/(b)? |
|---|---|---|
| D.3a a02 | Ada card 7, driver `2016823`, server `2017115`, chunk 15 `A0__openml_climate__r0` running; 14/49 chunks complete | No; card 7 only, Ada CPU workers are on Ada |
| G.5 main run | TASL-2 `campaigns-wave2` for `mlgym_cifar10`, pid `2774229`; 5/8 instance histories at 03:00Z; TASL-7 proposer up | No; TASL pair, not deepthought |
| P.4 phase 1 | idle; no Ada arm process; no deepthought job | No |
| D.3 HTCondor preflight | `760180` Idle (owner `dwong`, status 1); not edited or resubmitted | No; it uses no CPU while Idle |
| Arms / D.3b | A3 environment receipt only; D.3b blocked on the A5 wrapper and arms freeze | No |
| deepthought Paper B CPU | **no** D.3 audit, campaign or arms process. A long-lived fake-llama pytest leftover (pid `3951598`, 7 days old, 0.0 % CPU) is not a Paper B job and was left untouched | No |

The `condor_q -allusers` line contains one foreign running job (`friemer 760040`) and our Idle `760180`;
neither uses the CPU reserve. Capture: `captures/deepthought_snapshot.txt`,
`captures/paperb_occupancy.txt`, `captures/deepthought_snapshot.txt` (`condor_q`).

## 2. Measurement (a) — deepthought CPU window

**Observation:** `2026-11-30T02:54:24Z` host snapshot; `02:59:31Z` filesystem/CPU window.
**Admission: available.** 40 logical CPUs `0–39` (2 × 10 cores, 2 sockets, Xeon E5-2630 v4), load
`1.33 / 0.79 / 0.53`, `vmstat` user/system/idle `5/2/92`, `0/0/99`, `0/0/100` at 1 s intervals, 503 GiB
RAM total / 457 GiB available. `sched_getaffinity` width **40** (minimum `16+10 = 26`). After the 16
workers and the observed ~1.3 runnable tasks, about **22.7 logical CPUs** remain idle (≥ 10 required).

The signed runner enforces this itself: `paperC/src/paperc/incumbent_audits.py` (sha256
`b45b9159697a0b2b8cf18dbe94c175c9d755b074e161260236bf96651eb0a1f4`) requires `1 ≤ workers ≤ 16`,
hostname `deepthought`, affinity width `≥ workers + 10`, and `runtime["free_cpu_floor"] == 10`.

| Item | Value |
|---|---|
| `runtime_sha256` | **`fdf2fbf33f68af9ddb8eda3af01bf62154168e2c7cf42f6a1ba4de3a4f0e624f`** (sha256 of the exact committed `RUNTIME.json`, 1,900 bytes) |
| Workers | **16** (draft `workers: 16`; runtime `free_cpu_floor: 10`) |
| Worker interpreter | `/ceph/dwong/r1_prepare_20261025/venv/bin/python3`; realpath `…/cpython-3.13.15-linux-x86_64-gnu/bin/python3.13`; prefix `…/venv` |
| Worker versions | NumPy 2.4.4, SciPy 1.17.1, scikit-learn 1.8.0, pandas 3.0.3 (metadata read) |
| Worker `package_list_sha256` | `a089bbf1fc7522a596631f4dd9535a18866336ff18edbbae14932106d94f16d3` (published runtime; matches the B.2 basis) |
| Runtime read | `captures/artifact_checks.txt`; runtime hash re-derived from committed bytes |

**Proposed fresh paths** (attempt id example `20261130T0300Z`; all absent at 02:59Z):

| Purpose | Path | Parent | Available |
|---|---|---|---|
| scratch | `/tmp/paperc_measure_a_20261130T0300Z` | `/tmp` on `/` | **76,798,520 KiB = 78,641,684,480 B = 73.24 GiB**; 153,654,292 inodes |
| output | `/ceph/dwong/paperc_measure_a/20261130T0300Z/out` | `/ceph/dwong` on `/ceph` | **355,679,866,880 KiB = 364,216,183,685,120 B = 331.25 TiB**; inode limit not reported (`-`) |
| seal | `/ceph/srv/dwong/paperb/paperc_measure_a/20261130T0300Z` | `/ceph/srv/dwong/paperb` on `/ceph` | same `/ceph` figures |

The draft's 16 GiB scratch floor is met on `/tmp` with margin (73.24 GiB free). The 4,960 seed
executions are the population; the earlier 4,660-run B.2 receipt took 22 m 44 s with 16 workers, giving
about 24 minutes and a conservative 6.5 worker-slot-hour reservation. The output parent is placed on
`/ceph`, not on the 98 %-full `/work/dwong`.

The exact `df -Pk` / `df -Pi` commands and output are in `captures/cpu_windows.txt`.

## 3. Measurement (b) — deepthought CPU window and worker binding

**Admission: available** for the same window as (a); the runner is one root at a time.

| Item | Value |
|---|---|
| Host / account | deepthought, `dwong`; **16-worker admission cap from the draft**; `free_cpu_floor: 10` is an **operator check**, not runner-enforced for (b) |
| One-root concurrency | spec `worker_route.concurrent_roots: 1`; `paperc.guarded_first_accept` CLI takes one `--node` and one `--seed` and its `run()` builds one `LocalWorker`; no pool or parallel-roots path. The runner does not lock, so two concurrent CLI processes could run two roots; the launch procedure adds a `flock` (see §4.2) |
| Spec `expected_worker` vs published runtime | **equal** (byte-for-byte object equality; `captures/artifact_checks.txt`) |
| Worker fingerprint | same venv/interpreter/versions as (a); `package_list_sha256 a089bbf1…`; `guarded_first_accept.py` sha256 `28d40a769b8bcb7def9997d2789eb0918f18af9b3e8afcda78b877e64f6dd658` |
| Roots | 12 (`digits_mlp` 62,000–62,005; `tabular_mlp` 62,006–62,011), 1 separate start evaluation, 20 charged runs, 80 proposer calls per root |
| Estimate | **2,520 fresh seed evaluations** (21 configurations × 10 seeds × 12 roots; the spec's limits). The (b) draft's line 56 says 2,772, which is inconsistent with its own 2,520 cap and the spec (`21 × 11 × 12` would be needed); Local should correct the draft. The earlier Sweep 1 receipt gives ~4 worker-slot hours as an upper-population estimate, excluding proposer latency |

**Proposed paths** (spec `paths`, attempt id example `20261130T0300Z`; all absent at 02:59Z):

| Purpose | Path | Parent | Available |
|---|---|---|---|
| scratch | `/tmp/paperc_measure_b_20261130T0300Z/<node>__s<seed>` | `/tmp` on `/` | 73.24 GiB; 153,654,292 inodes |
| output | `/work/dwong/paperc_measure_b/20261130T0300Z/out/<node>__s<seed>` | `/work/dwong` | **4,698,112 KiB = 4,810,866,688 B = 4.48 GiB**; 9,394,735 inodes; **98 % used** |
| seal | `/ceph/srv/dwong/paperb/paperc_measure_b/20261130T0300Z` | `/ceph/srv/dwong/paperb` | 331.25 TiB; no inode limit reported |

**Disk finding (needs a signature-time check, not a STOP).** `/work/dwong` has only **4.48 GiB** free.
The (b) outputs are text ledgers, specs, start records, snapshots and audit rows for 12 roots; the
**2,520** evaluations do not write model checkpoints (the nodes are small MLPs), so the expected volume is
well below 1 GiB. If the staging estimate or a trial shows the output will exceed ~3 GiB, the spec's
`paths.out` must move to `/ceph/dwong/paperc_measure_b/<attempt-id>/out` (a spec amendment, not a
compute-side choice), or the coordinator must confirm the estimate. Nothing was deleted or cleaned.

## 4. Measurement (b) — proposer binding on Ada

**Card:** spare RTX 6000 Ada card 2, `ucrtasl`, account `zli538`. D.3a stayed on card 7
(`GPU-3719bd35…`, 21,697 MiB, 98 %) and was not touched. At the 02:58Z snapshot card 2 was empty
(5 MiB, no compute app) and cards 4/5/6 were also empty. By 03:14Z cards 4/5 were occupied by other
processes on the shared account (11,602 MiB each, pids `546188`/`546194`/`546677`/`546681`/`546685`/
`546696`, not ours); cards 2 and 6 remained free. The binding below is card 2 only.

| Field | Bound value |
|---|---|
| GPU | card 2, `GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154`, NVIDIA RTX 6000 Ada Generation, 49,140 MiB |
| Lease | `/data1/zli538/r1_locks/gpu2.lock`; held by `flock` pid `471113`; `flock -n` test returned **LEASE-HELD** while the server ran and **LEASE-FREE** after stop |
| Port | `127.0.0.1:18095` (no listener before the test; listener `llama-server` pid `471116` during the test) |
| GGUF | `/data1/zli538/paperb_d3a_20261129/models/google_gemma-4-31B-it-Q4_K_M.gguf`, 19,598,489,952 B, sha256 `2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75` |
| Server binary | `/data1/zli538/paperb_d3a_20261129/opt/llama.cpp/build/bin/llama-server`, 17,864 B, sha256 `1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609`; `0.7.0-dev` build `11669`, commit `620d2225c`; live `system_fingerprint` `b11669-620d2225c` |
| Loaded libraries | `server_sha256` is the **launcher**, not the shared implementation. The `ldd`-resolved manifest (22 loaded-library files, sorted `path sha256` lines) is sha256 `d3f0232b356d8bfa0dafaff69e3c8e808f7d6c0ab8ec7f5b2312702961b06930`; the critical files are `libllama-server-impl.so` `e9baaf96…`, `libllama.so.0` `0d2722e7…`, `libggml.so.0` `db41ac76…`, `libggml-cuda.so.0` `eea7ba4e…` (capture `ada_server_final_log_libs.txt`) |
| Exact argv | `…/llama-server -m …/google_gemma-4-31B-it-Q4_K_M.gguf --host 127.0.0.1 --port 18095 -ngl 999 -c 32768 -np 1 --jinja --chat-template-kwargs {"enable_thinking":false} --cache-type-k q8_0 --cache-type-v q8_0 --no-webui` |
| Start script / log | `start_server.sh` sha256 `e39b994d532413765473970551951a96706c524c071bc5758cd65deb22456e4d`; pre-stop log (through task 19, 02:59:04Z) `5fb74322d9a997a9b739f1142d11c90ae730782bf22601a280f762e5b0599195`; **final log after graceful stop** `a32f35739119e423f1a02961e678c5a4ba7090a8efb7ca33655747d64b10b170` (03:14:04Z) |
| Peak memory / readiness | 21,681 MiB on card 2; `/v1/models` ready within the first 5 s poll (started 02:58:06Z, answered 02:58:15Z) |
| Model id behaviour | `/v1/models` reports the GGUF path; requests with `gemma4_31b` **and** `llamacpp/gemma4_31b` both returned 200 (the harness provider strips the `llamacpp/` prefix) |

**Live endpoint test (from deepthought through the forward):**

| Check | Result |
|---|---|
| `/v1/models` from deepthought `127.0.0.1:18095` | 200, one model, `n_ctx 32768`, `n_params 30,697,345,596` |
| `POST /v1/chat/completions`, model `gemma4_31b`, toy prompt | 200; content `OK`; prompt 18 / completion 2 tokens |
| `cache_prompt:false` | `timings.cache_n = 0`, `prompt_tokens_details.cached_tokens = 0` |
| Thinking off | no `reasoning_content`; the server argv sets `enable_thinking:false`; the spec/runner require `thinking is False` |
| Explicit-seed determinism (relabelled; **not** a D26 value) | two identical calls with the audit `seed: 10901000` both returned `D26`; `prompt_n` and content equal; `cache_n = 0` |
| D26 `manager_seed()` path | harness `manager_seed()` at `langgraph_manager.py` sha256 `a71b7a52…`; formula check `manager_seed("pc-guarded-first-digits_mlp__s62000",0,0,0) = 3705560136` (capture `d26_manager_seed_check.txt`). A real proposer call was not made, so the live test is not a D26 end-to-end proof |
| Prefixed model | `llamacpp/gemma4_31b` also 200 |

The harness pin `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2` is the one the (b) draft names:

| Code | sha256 | What it establishes |
|---|---|---|
| `src/autoresearch/llm/providers.py` | `46aa8eeef34ffee82c37338d62ab1224b42b18d5d5cf3930ab4881a2e81bb3ad` | `llamacpp_cache_prompt()` default **False**; explicit `cache_prompt` in the provider config |
| `src/autoresearch/llm/langchain_client.py` | `307352c9a0efff16d23b03f8aad54e410381fff2d1e1dc442517e2c96855b618` | `extra_body["cache_prompt"] = bool(config.cache_prompt)` on every request (incl. retries and side queries) |
| `src/autoresearch/manager/langgraph_manager.py` | `a71b7a52f7e47ebedc58f96bc7b5497d9e77be851f801a9d2564776aa8718297` | `manager_seed()` = SHA-256 of `campaign_id|budget_index|repetition|revision_attempt`, first 4 bytes big-endian; called before every proposer call |
| `tests/stage2/test_r1_cache_prompt.py` | `231c3a8c11b4b34df137260c68f699e19ee4d21b2bc3fecbfabf5cc66bce41aa` | regression test for the explicit `cache_prompt` |

The live test is a toy label-free completion, not a Paper C campaign; no Paper B or Paper C data was
read or written. The exact server command and live capture are in
`captures/ada_server_binding_live.txt`; the endpoint transcript is in
`captures/deepthought_endpoint_test.txt`.

### 4.1 The deepthought loopback forward — tested route and open dependency

The required route is: deepthought `127.0.0.1:18095` → the Ada loopback server at `127.0.0.1:18095`.

- **Direct deepthought-origin route: BLOCKED.** From deepthought, `ssh zli538@ucrtasl hostname` and
  `ssh dowling@ucrtasl hostname` both return `Permission denied (publickey,gssapi-keyex,gssapi-with-mic)`
  (capture `captures/deepthought_to_ada_auth.txt`). No key was added, no credential was read, and no
  existing key file was modified. This is a credential decision, not an engineering workaround.
- **Compute-worker two-hop route: TESTED.** From the Mac worker:
  `ssh -f -N -L 18095:127.0.0.1:18095 ada_server` and
  `ssh -f -N -R 18095:127.0.0.1:18095 deepthought`. Both listeners bind loopback only; deepthought
  `127.0.0.1:18095` reached the Ada server and passed `/v1/models` and the completion tests above.
  The owning client processes were Mac pids `603` (`-L`) and `960` (`-R`); both were stopped and both
  ends verified closed after the test. This route depends on the compute worker's Mac session staying
  up; it is private and compute-managed, but not deepthought-origin.

**Decision needed before launch (Level 2 if a credential is added):** either (i) authorise a restricted
SSH key/account for a deepthought-origin forward (preferred for a launch that survives the Mac worker),
or (ii) accept the tested compute-worker two-hop route for this development run. The card's
`transport` field ("Compute-managed SSH local forward to a dedicated loopback llama-server endpoint")
is **functionally met for the tested window** by (ii); origin/ownership remains a launch condition
(the route dies with the Mac worker), not a condition of the joint signature. (i) makes the route
self-contained on deepthought.

### 4.2 Revalidation checks (before first use and after any reconnect)

0. **One-root run lock and CPU admission:** `flock -n /tmp/paperc_measure_b_<attempt-id>.roots.lock -c
   '<runner>'` for the whole run. `guarded_first_accept.py` does not lock or check `worker_route`, so this
   operator check is what prevents two concurrent roots. Also check `len(sched_getaffinity(0)) ≥ 26` and
   that 16 workers still leave at least 10 of 40 logical CPUs free (`vmstat`/load).
1. **Owner:** `whoami` = `zli538`; `ps -o user= -p <server-pid>` = `zli538`.
2. **Lease:** `flock -n /data1/zli538/r1_locks/gpu2.lock -c true` must fail while held; after a drop,
   re-acquire and do not run on a stale lease.
3. **Device:** `nvidia-smi -i 2 --query-gpu=uuid --format=csv,noheader` equals
   `GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154`; `nvidia-smi --query-compute-apps=gpu_uuid,pid` shows the
   expected server pid (card 2 may be shared, R1-CARD-SHARE).
4. **Listener:** Ada `ss -ltnp` shows `127.0.0.1:18095` owned by the server; `curl /v1/models` returns 200.
5. **Forward and environment:** deepthought `ss -ltnp` shows `127.0.0.1:18095`; `curl /v1/models` returns
   200; one toy completion with `cache_prompt:false` and an explicit seed shows `cache_n = 0`. Export
   `LLAMACPP_BASE_URL=http://127.0.0.1:18095/v1`; `guarded_first_accept.py` refuses a different value.
6. **After reconnect:** repeat 0–5. Never reuse a pre-reconnect endpoint or lease; a failed check is an
   infrastructure failure, not a result.

## 5. Stop and clean-state verification

| Item | State after stop (2026-11-30T02:59:23Z) |
|---|---|
| Server pids `471105/471113/471116` | all gone |
| Ada port 18095 | closed |
| Ada card 2 | 5 MiB used; no compute app |
| Lease `/data1/zli538/r1_locks/gpu2.lock` | **LEASE-FREE** |
| tmux `paperc-b-proposer-binding-20261130-a` | absent |
| Mac forwards pids `603/960` | killed; Mac 18095 closed; `pgrep -fl 'ssh -f -N'` empty |
| deepthought listener 18095 | closed (`captures/mac_tunnel_stop.txt`) |
| Server log | final log sha256 `a32f3573…` after the graceful stop (03:14:04Z) |

Capture: `captures/ada_stop_verification.txt`. The D.3a card 7 server/driver were not touched.

## 6. What is needed next

1. **Forward origin decision** (§4.1): authorise a deepthought-origin key route, or accept the tested
   compute-worker two-hop for the (b) launch.
2. **`/work/dwong` space check** (§3): confirm a written text-only output bound (<1 GiB) **or**, preferably,
   amend the (b) spec's `paths.out` to `/ceph/dwong/paperc_measure_b/<attempt-id>/out/<node>__s<seed>`
   before signature. 4.48 GiB free is not a safe default for a 2,520-evaluation run.
3. **Fill the (b) spec live fields:** `gpu_uuid = GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154`,
   `lease_path = /data1/zli538/r1_locks/gpu2.lock`, `remote_port = 18095`, and the final `attempt_id`
   /per-root paths. The (a) paths above are proposed, not bound.
4. **Launch-time operator checks for (b):** `flock -n /tmp/paperc_measure_b_<attempt-id>.roots.lock` for
   the whole run (the runner does not enforce one-root concurrency), an affinity/free-CPU check, and
   `LLAMACPP_BASE_URL=http://127.0.0.1:18095/v1`. The 16-worker cap and `free_cpu_floor: 10` are operator
   admission, not runner-enforced for (b).
5. Local fills the final spec digest and the two review pins; the joint Tier E review at the common
   executable commit remains pending. Both notes stay `approved: false`; no launch row exists.
6. No Paper C measurement or campaign has been submitted; the only remote job was the temporary binding
   server, stopped. The G.5/D.3a standing work continues independently.

## 7. Evidence index

All files are in `captures/`; `SHA256SUMS` seals them.

| File | Content |
|---|---|
| `deepthought_snapshot.txt` | host, 40 CPUs, affinity 0–39, memory, load, `vmstat`, process/condor snapshot, `df` |
| `cpu_windows.txt` | exact `df -Pk`/`df -Pi` for `/tmp`, `/work/dwong`, `/ceph/dwong`, `/ceph/srv/dwong/paperb`; proposed paths absent |
| `paperb_occupancy.txt` | D.3a card 7, G.5 wave2, `760180` Idle, no deepthought Paper B CPU |
| `artifact_checks.txt` | hashes of (a)/(b) drafts, (b) spec, runtime, runners; `runtime.expected_worker == spec.expected_worker`; spec roots |
| `ada_server_binding_live.txt` | card 2 UUID/memory, pids, lease-held test, exact argv, GGUF/binary/start/log hashes |
| `deepthought_endpoint_test.txt` | `/v1/models`, completion, seed repeat, `cache_n = 0` through the forward |
| `deepthought_to_ada_auth.txt` | direct deepthought→Ada `Permission denied` evidence |
| `ada_stop_verification.txt` | pids gone, port closed, card 2 empty, lease free, tmux gone |
| `d3a_stats.txt` | standing D.3a a02 snapshot: 14/49 chunks, 252/882 campaigns, 4,968/17,640 runs, 8.0023 GPU-h, 439 charged failures (8.84 % vs 18.53 % STOP) |
| `ada_server_final_log_libs.txt` | final log hash `a32f3573…`; `ldd` and the 23-file loaded-library hashes (manifest `d3f0232b…`); cards 2/4/5/6 state at 03:14Z |
| `worker_fingerprint.txt` | live interpreter/realpath/prefix and four package versions; published `package_list_sha256` |
| `d26_manager_seed_check.txt` | `manager_seed()` formula and examples; explicit-seed vs D26 distinction |
| `endpoint_requests.txt` | exact curl request bodies, response hashes and the prefixed-model head |
| `endpoint_response_hashes.txt` | sha256 of `/tmp/pc_b_call1.json`, `pc_b_a.json`, `pc_b_b.json` |
| `deepthought_to_ada_auth.txt` | exact default and explicit SSH options for both users; host-key vs auth failure |
| `mac_tunnel_stop.txt` | Mac `lsof`/`pgrep` and deepthought `ss` after the tunnel stop |
| `dispatch_excerpts.txt` | `STATE.md` lines and journal entries for the Paper B reconciliation |

## 8. Tests, decided alone, journal

- **Tests:** no repository code changed, so no `r1/tests` suite was run. Checks performed: sha256 of the
  published drafts/spec/runtime/runners; `runtime.expected_worker == spec.expected_worker`; live GGUF,
  launcher and loaded-library hashes; `/v1/models`; two 200 completions with `cache_n = 0`; two equal
  explicit-seed (10,901,000) completions; the D26 `manager_seed()` formula check; lease-held/free tests;
  stop-state verification. The only model forward was the toy `OK`/`D26` prompt; no real data.
- **Decided alone:** card 2 among the empty Ada cards; port 18095; the temporary server start for the
  binding test; the compute-worker two-hop forward as the available transport; the proposed `/ceph` output
  parent for (a) because `/work/dwong` is 98 % full; attempt-id examples. No signed condition, evidence
  request, cap, lease, input or spec bytes were changed.
- **Journal:** `compute/20261130-07` intents and submissions:
  `paperc-b-forward-deepthought-20261130-a` (transport test, replaced),
  `paperc-b-forward-deepthought-20261130-b` (endpoint forward),
  `paperc-b-proposer-binding-20261130-a` (Ada server). No HTCondor job and no Paper C campaign.
