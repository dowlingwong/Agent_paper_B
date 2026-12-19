# compute/20261219-75 addendum 23 — port probe fixed (`SO_REUSEADDR`); full-sequence CPU rehearsal of the unmodified r4 `replay75.py` PASSes; fault-injection rehearsal FAILs correctly; r4 job-file hashes published

- **Task ID / base.** `compute/20261219-75` addendum 23 (tier 2 engineering; CPU only for this report,
  no GPU use and no submission yet). Fetched `origin/coord/coordinator`
  `ea1f814168cd1941aa0039dd2500f7c2088efa93` (addendum 23; card `20261219-75`),
  `origin/main` `d0316a5dd1cbead975cd552d2329b797bb1bf91a`, base `origin/coord/compute`
  `81261f7ad6cac4a4fd25d8d0e740651f4e49689d`. **Pause/holder checked first:** local `PAUSED`
  absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `COORDINATOR` names the same
  holder; tmux pane `%40` live (`claude`); queue RUNNING. **-63 first and untouched:** watcher
  iteration 69 at `2026-12-19T03:56:12Z`: 194 complete attempts / 195 attempt dirs, 64 pair checks
  pass, 0 nonpass, 0 retried arms, 0 stopped terminals, `pair_hours_used=11.639105404151811` of
  243.313125, services alive 2, `return_code=null`, continuation rc absent; Mac relay latest
  `2026-12-19T03:58:56Z SHARED_VERIFIED files=89 attempt=1` campaign `openml_breast_w__s11100065`.
  No §4A/§4F/D.3c file, pair, root, service, charge, lease or protected read touched.

## Result (five lines)

- **Probe fix (A):** set `SO_REUSEADDR` on the pre-bind probe socket in `replay75.py`
  (`launch()`): `sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)` before
  `sock.bind(("127.0.0.1", port))`. A listening socket is still refused; ports (18097/18098),
  phases and fixture are unchanged. Diff is exactly +3 comment lines +1 call relative to r3.
- **Full-sequence CPU rehearsal (normal): PASS**, exit 0, no STOP. Ran the unmodified new
  `replay75.py` byte-for-byte (sha256 `d0aa7e6c…`) through the real `replay75.sh` wrapper on
  deepthought CPU, with only the two model servers replaced by CPU HTTP stubs plus the listed
  CPU environment shims: isolated proposer 8/8 → isolated sidecar 8/8 → `co_ab`
  (proposer→sidecar) with concurrent pair → `co_ba` (sidecar→proposer) → proposer matching →
  sidecar tolerance matching → 2 arm orders × 4 arms decision/ledger comparison (16/16 checks
  true) → timing/`c` calculation. Every phase stopped and restarted the same fixed ports;
  all service stops exit 0 with `forced_kill: false`.
- **Fault-injection CPU rehearsal (separate run): FAIL correctly**, exit 2, `STOP` = `FAIL rc=2`.
  One injected HTTP-500 sidecar reply at isolated-sidecar step 0 produced exactly one production
  A1 fallback (`NonContextOverflowError`, status/body/exception chain recorded, no retry: 6/6 no
  retry; 50 HTTP exchanges total, 0 request failures), counted in `fallback_summary`
  (1/24 = 4.1667 %, isolated 1/8 = 12.5 %, `stop: true`), and the run failed on the forecast
  tolerance/fallback checks as required.
- **Exact stubs and real items** are listed below; the rehearsal reached every phase and the
  matching/decision/ledger/`c` computation on CPU (normal result has all addendum 18–19 result
  fields: `requests`, `prop_matching`, `sidecar_matching`, `decision_checks`, `replay_ledgers`,
  `fallback_summary`, `timing`, `placements`, `modes`, `http_exchanges`, `services` with stops,
  `after`).
- **New job files published; no submission yet.** r4 `replay75.py` = `d0aa7e6c…`,
  `replay75.jdl` = `9e0d1138…`; `sidecar_qual.py` (`fb5d7367…`), `replay_fixture.json`
  (`0048b884…`) and `replay75.sh` (`8a9a7707…`) are unchanged. Next: journal `intent`
  `pbc-20261219-75-a100-qual-r4`, verify live slot/dry-run, submit once.

## Full-sequence rehearsal — setup, what was stubbed, what ran real

**Host / staging.** deepthought CPU only (no GPU compute, no foreign process touched; fake
`nvidia-smi` was used so the host Titan-X cards were never queried). Rehearsal root
`/work/dwong/pbc-75-rehearsal-r4-20261219T0450Z/run-normal` and `run-fault` (retained).
Inputs read/copied from `/tmp/pbc-75-check-WePzKD/bundle-v3/support.tar` (bundle v3
`39369bf0…`, 3,871 members), real Gemma GGUF at
`/ceph/dwong/paperc_a03_20261202/models/google_gemma-4-31B-it-Q4_K_M.gguf` and real Qwen
13-file base at `/work/dwong/paperb/work/trackp-p4-cluster-20261125/T4_stage_kev-4b/models/qwen3.5-4b-base`
(hardlinked shards; read-only bind Gemma; the real files were hashed by the job code:
all 14 model hashes verified, all 7 bundle artefact hashes verified, fixture `0048b884…`
verified; `replay75.sh` checksums verified in rehearsal). Each run used a fresh directory; the
fault run used its own fresh directory and injected exactly one reply.

**What ran byte-for-byte real (job code and data checks).** New r4 `replay75.py` sha256
`d0aa7e6ce067cce1fba8c0cfef7200cdd1f1d7d3dcc73e23e39f7478f5961f79`; real `replay75.sh` sha256
`8a9a77073da481795b12288d8c2355435da758677ec569554949e10d36a6462b`; real fixture
`0048b8843eb88589407cbd6b066b289943eac87c0215ab0c7646e280a99e2cc4`; real `support.tar` bundle
v3 and 7 artefact hashes; real fixture parsing, `get_assignment` job-ad/lease checks, hash
checks, phase sequence, fixed-port probe/stop/restart, health polling, HTTP client/request
recording, fallback handling, proposer matching, sidecar tolerance matching, `ledger_replay`
for orders `K,P,L,X` and `X,L,P,K`, decision/ledger comparison, timing and `c` formulas,
`result.json` writing, exit/STOP behavior. Only `sidecar_qual.py` in the rehearsal root is the
CPU stub (real submission `sidecar_qual.py` sha256 `fb5d73675cc1dabe60bc95335e6b832392558e0d75110f237d2ec0dd20d6aa39`
is unchanged); its rehearsal `checks.sha256` therefore differs from the submission
`checks.sha256` only in that stub hash.

**What was stubbed (exact list).**

1. **Proposer model server** (`/opt/r1/llama/bin/llama-server`, replaced by CPU HTTP stub
   `stubs/stub_llama_server.py`, sha256
   `3033b43073e61bc49abb5447f40eb5ae585c044c7b08eb552847867815f664d8`). It answers
   `--version` with the pinned commit string and serves `GET /health` + `POST /v1/chat/completions`
   on `--host 127.0.0.1 --port 18097`, deterministic content/token counts, same protocol.
   **Bind reuse:** the stub uses Python `ThreadingHTTPServer` with `allow_reuse_address = True`
   (`SO_REUSEADDR`). The pinned llama.cpp multiarch server (`620d2225c`) uses its normal
   reuse-enabled listen socket (`SO_REUSEADDR`); no model inference or `libggml-cuda` kernel ran.
2. **Sidecar model server** (rehearsal root `sidecar_qual.py` replaced by CPU HTTP stub
   `stubs/stub_sidecar.py`, sha256
   `d16cd0142e91f9f4c916e90c276d39bc0958e4dc53a09bc7ce8754469aea44e1`). It serves `GET /health`
   and `POST /forecast` on `127.0.0.1:18098`, deterministic 12-bin probabilities, pinned digest
   and version, and writes stub placement JSON (`"stub": true`). **Bind reuse:** it uses
   `ThreadingHTTPServer` with `allow_reuse_address = True` (`SO_REUSEADDR`) — the same
   `http.server.ThreadingHTTPServer` used by the pinned sidecar (`r1/c3/serve.py:255`,
   `ThreadingHTTPServer((host, port), ...)`; stdlib `HTTPServer.allow_reuse_address = True`;
   pinned `r1/c3/serve.py` sha256 `70062c60…` at `origin/main` `d0316a5dd`). No torch/Qwen
   model or placement profiler ran.
3. **CPU environment shims** (not model servers):
   - fake `nvidia-smi` (`stubs/nvidia-smi`, sha256 `aa9f6deb…`) reporting only a fake
     `NVIDIA A100-PCIE-40GB` lease UUID `GPU-11111111-2222-3333-4444-555555555555`,
     40,960 MiB total / 4 used / 40,460 free; host GPUs never touched.
   - `libcuda.so.1` stub (`stubs/libcuda_stub.c` sha256 `2f0ef467…`; compiled
     `stubs/libcuda.so.1` sha256 `fee69c36…`) returning one CUDA device with that fake UUID, so
     `verify_cuda` runs its real identity check against the fake lease.
   - fake HTCondor `_CONDOR_JOB_AD` / `_CONDOR_MACHINE_AD` (`stubs/job.ad.template`,
     `stubs/machine.ad`; `requestgpus=1`, pinned container image digest,
     `jobstartdate=now`, `numjobstarts=0`, `AssignedGPUs` = fake UUID) and
     `CUDA_VISIBLE_DEVICES`/`PBC_ASSIGNED` = fake UUID.
   - mount-namespace `/opt` shadow containing the pinned commit file
     `/opt/r1/LLAMA_CPP_COMMIT` = `620d2225cc436ab0b001e3200e590e3b286ef9ab`, the stub
     `llama-server`, a placeholder `libggml-cuda.so`, and a `python3` symlink for the wrapper
     (`stubs/run_one.sh`, `stubs/run_fault.sh`, `stubs/env_fault.sh`).

**Normal rehearsal result (`normal/receipt/result.json`, sha256
`4ddba37338da4d552650074522b0512779b1ae00ccf380c720dc745a03d7936d`).** `status: PASS`,
exit 0, no STOP. Services: isolated proposer (8/8 requests), isolated sidecar (8/8),
`co_ab` (8 proposer + 8 sidecar + concurrent pair `ok: true`), `co_ba` (8 + 8); all fixed-port
probes passed and all service stops `exit: 0, forced_kill: false`. Proposer matching 16/16
(`content_sha256`, `prompt_tokens`, `completion_tokens`) true; sidecar matching rows 8+8
(max abs ≤ 1e-5, L1 ≤ 1e-4, argmax/digest/version true); `decision_checks` 16/16 true over both
orders and all arms; fallback summary 0/24; `placements` marked `stub: true`. Timing values are
stub timings (`c_service=0.009007958438258877` GPU-h/campaign, startup-only
`0.00908049054617521`) and are **not** qualification measurements or used for N; r4 measures real
`c`.

**Fault rehearsal result (`fault/receipt/result.json`, sha256
`14fb0184597e3d8b91996c0aad53cd48cd71a7b522a0e979ae681f71e10566a5`).** `status: FAIL`, exit 2,
`receipt/STOP` = `FAIL rc=2`. One injected HTTP 500 sidecar response at isolated sidecar step 0
(`STUB_INJECTED_NON200_FAULT`, classified `NonContextOverflowError`, status/body/exception chain
recorded, `retry: false`; 50 exchanges = no retry, 0 request failures). `fallback_summary`:
`all_sidecar_fallback_events=1`, total 1/24 = `0.041666666666666664`, isolated 1/8 = 0.125 >
threshold 0.01, `stop: true`; the FAIL path stopped at the sidecar tolerance/fallback checks as
specified. All phases still stopped cleanly (exit 0, no forced kill).

**CPU paths never exercised as real here (named).** Actual GPU identity/`nvidia-smi` GPU
counter, actual sidecar Qwen/torch forward, sidecar `torch.profiler` placement check, and actual
llama.cpp Gemma inference are stubbed in the rehearsal (GPU identity + isolated services already
ran for real in r3: isolated proposer 8/8, isolated sidecar 8/8, placement `cuda:0`; co-resident
GPU startup/memory has not yet run and is what r4 will exercise). The rehearsal previously
never ran the co-resident phases, fixed-port stop/restart, matching, ledger comparison or
fallback-FAIL path end-to-end; all now ran on CPU.

## r4 job files (published; rehearsal checks differ only in stub sidecar hash)

`reports/20261219-75-addendum-23-rehearsal/r4_job_files/`:

| File | SHA-256 |
|---|---|
| `replay75.py` (r4; probe fix + key/addendum labels) | `d0aa7e6ce067cce1fba8c0cfef7200cdd1f1d7d3dcc73e23e39f7478f5961f79` |
| `sidecar_qual.py` (unchanged from r3) | `fb5d73675cc1dabe60bc95335e6b832392558e0d75110f237d2ec0dd20d6aa39` |
| `replay_fixture.json` (unchanged) | `0048b8843eb88589407cbd6b066b289943eac87c0215ab0c7646e280a99e2cc4` |
| `replay75.sh` (unchanged) | `8a9a77073da481795b12288d8c2355435da758677ec569554949e10d36a6462b` |
| `replay75.jdl` (key/log/ProbeName r4) | `9e0d11388f32650c8d6d8dcc8cf50d7a1dc54fb9bc5e80b5daae80607223aab4` |
| `checks.sha256` (submission) | `9998f58c8bffb3924dd256f39fc3520b182ce122e31ac206e637c30c22bba500` |
| `files.sha256` (submission) | `c7afe9e2a3efe99c0f9bf9733c728ceeb241e5235687ccc71b6e7d5b6ec46e91` |

Evidence directory `reports/20261219-75-addendum-23-rehearsal/` has 55 files and `SHA256SUMS`
sha256 `4057f9e013f0e111dbfca8073f1e4165f7639e6261036df747ed18699300daa2`
(`sha256sum -c` verify before delivery; includes `rehearsal_summary.json`, `normal/`, `fault/`,
`r4_job_files/`, `stubs/`).

## Budget, active items, next

- §4F engineering budget unchanged by this CPU rehearsal: 2,411 s = 0.6697222 GPU-h spent of
  2.0; **remaining 1.3302778 GPU-h (4,789 s)**. r4 reserves ≤2,400 s = 0.6667 GPU-h, leaving
  ≥2,389 s.
- Own HTCondor queue empty (checked 03:58Z; job 760395.0 terminal); TASL-2 still unreachable at
  03:58Z (100.120.160.70:22 timeout); TASL-7 untouched. Old attempts/STOPs/fixtures preserved.
- **Next:** publish this on `coord/compute` (done in this commit), then journal `intent`
  `pbc-20261219-75-a100-qual-r4`, verify live slot/dry-run, submit once with `max_retries=0`
  (same image, bundle v3, models, fixture `0048b884…`, slot rules), report the job ID, then
  collect PASS/FAIL. A FAIL is not retried.
- **Other ready/blocked:** Local -79 addendum 1 re-check is `ACCEPT WITH MINORS` (local
  `cc5b3ca4…`), so Coordinator can resubmit the -76 revision 3 packet to Science; -76 waits on
  that, no D.3c launch; -77 waits for Local -78 delivery/Science ACCEPT/PLAN; -68 parked; -63
  continues first.
- **Slot / branches / inherited name.** Report slot
  `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`
  reused clean/detached at `81261f7ad6cac4a4fd25d8d0e740651f4e49689d` after
  `worktree_budget.py --check-reuse`; zero new worktrees and zero new local branches created;
  pushed `HEAD:refs/heads/coord/compute` without force. Inherited worker-home local name
  `compute-20261209-round155` = `b787b04b9bc52df53fcedafec55c928a1e639bcf` unchanged (pre-existing
  staged/WIP preserved; dependencies: live `-63` and that state; Coordinator collection after
  acceptance). New remote task branch names: none (report only).
