# compute/20261219-75 addendum 20 — qualification 760391.0 FAIL diagnosis, instrumentation fix, CPU-stub PASS; review requested before the one corrected attempt

- **Task ID / base.** `compute/20261219-75` addendum 20 (tier 2 engineering qualification).
  Fetched `origin/coord/coordinator` `b7b538d587b9237c641b2037dbcac61bad7d6c08`; `origin/main`
  `4c4c03ac37209b804304a6bdb7faae1c9d03d3bb`; base `origin/coord/compute`
  `36c7f7f0185849494227ae007af4ee6a1ae8b154`. **Pause/holder checked first:** local `PAUSED`
  absent; holder `76a2b79d-65d0-4c04-a0d3-d6927049c233` pane `%40` live; queue RUNNING.
  **`-63` untouched and healthy** (read-only check 02:29Z: watcher iteration 60 at 02:26:04Z,
  `complete_attempts=171`, `attempt_dirs=172`, `pair_checks_pass=57`, `pair_checks_nonpass=0`,
  `retried_arms=0`, `stopped_terminals=0`, `pair_hours_used=10.136815003885163` of
  243.313125, `services_alive=2`, `return_code=null`; tmux continuation/watch/anchor and Mac
  relay alive; no audit, no outcome read). No D.3c/§4A/§4F file, pair, root, service or charge
  touched. **No new submission is made by this review post.**

## Result (five lines)

- **Diagnosis from the 760391.0 receipt:** the old `sidecar_qual.py` entered and exited
  `torch.profiler` inside the first HTTP request handler (`first["done"]` closure,
  `sidecar_qual.py:62–87`), while model load/server setup ran in the main thread; the Kineto
  message `ERROR: External init callback must run in same thread as registerClient
  (786294336 != 1466140480)` matches that placement. The receipt records no thread IDs, and
  **a causal link to the request-6 failure is not established**: profiler Python errors are
  empty (`placement.errors=[]`), profiler events were produced (130 CUDA / 188 total), requests
  1–5 succeeded (8.274 s then 0.321/0.344/0.362/0.350 s), the sidecar stayed alive, and the
  6th request's inner HTTP error was discarded by the old client (`valid_sidecar` raised a
  generic message; `serve.py` returns HTTP 500 `{"error": repr(exc)[:300]}` without logging a
  server traceback). We cannot prove or disprove link from the receipt; the fixed client now
  preserves the exact status/body/exception chain for the corrected attempt.
- **Fix (diff on `coord/compute`, `reports/20261219-75-qualification-fix/`):**
  (1) `replay75.py` now records every request's HTTP status, response body truncated to 4 KB
  (`body_truncated`, `raw_bytes`), and full exception chain; request failures are appended to
  `result.json` `request_failures` with validation and response chains, then still raise FAIL
  with **no retry**; `JOB_KEY` is the new stable name `pbc-20261219-75-a100-qual-r2`.
  (2) `sidecar_qual.py` removes all in-server profiling: one main-thread placement check runs
  **before `start()`** (parameter/buffer devices, per-leaf-module-type device counts, one direct
  cleared-fixture forward pass inside `torch.profiler`, profiler closed before server start),
  recording actual `cuda`/CPU event counts and operator names; during serving it records only
  `torch.cuda.memory_*` and thread identity, while `replay75.py`'s monitor keeps
  `nvidia-smi` samples. Same fixed configuration, bundle, fixture, tolerances and pre-spec.
- **CPU stub test PASS:** `python3 -B test_cpu_stub.py` (real `r1/c3/serve.py` from
  `origin/main` `4c4c03ac3`, sha `70062c60…`, tiny stub model, real `ThreadingHTTPServer`,
  8 sequential + 1 concurrent pair; then a 500-on-6th failure case). Result: all 10 requests
  HTTP 200 with non-empty bodies ≤4 KB and empty exception chains; 10 exchange records; one
  profiler call, main thread, closed before start; serving profiler not used; request threads
  differ from main; failure case records status 500 + body marker + exception chain at call 6
  with no retry; 4 KB body truncation checked. Log: `reports/20261219-75-qualification-fix/cpu_stub_test.out`.
- **Hashes:** `replay75.py` `15abc1c988662959b7a019e5fa18c83d7089a6b3a6897cff857b6a0e2596a479`;
  `sidecar_qual.py` `14bda6b47ab2e75ddcc500c667828a10211dd3b51e7d9cadca0e323b38934557`;
  `replay75.jdl` `d07e4c642628c6550702782a0891a92a71d97474e69a1cd6984f0bf928fde723`;
  fixture unchanged `4c6a0eb4…`; `replay75.sh` unchanged `8a9a7707…`; `fix.diff`
  `a681c125280c3cabe214dd4f5845dab66eee00558b46171d47e805e006c498c7`; evidence `SHA256SUMS`
  `61093fb6fcbea94f570cf633468b0bd8f27e3b4d55b239a5ace6891cc901109d`.
- **Budget / next action.** §4F engineering book: 760391.0 charge 447 s; total 1,554 s =
  0.4316667 GPU-h of 2.0; **remaining 1.5683333 GPU-h = 5,646 s**. The corrected bounded job
  reserves ≤2,400 s (0.6667 GPU-h), fitting with ≥3,246 s left. Per addendum 20 this diff is
  posted for **quick review**; if no review arrives within 20 minutes of this push, prepare a
  fresh remote directory (new key `pbc-20261219-75-a100-qual-r2`, same bundle v3
  `39369bf0…` and model files), verify the live raw ad/free slot again, journal `intent`, submit
  **one** corrected attempt, and record `submitted` with the job ID. If it fails for the same
  reason class, stop for the joint root-cause check; no retry.

## Other ready/blocked items (unchanged)

- `-63` first and untouched (see above); no report due beyond the live handoff file.
- `-76` addendum 9 revision 2 delivered at `c6acc638b`; Local `-79` review pending; TASL-2
  still unreachable (SSH alias unresolved; TCP `100.120.160.70:22` failed at 02:29Z); no GPU
  work submitted; old STOP and attempts a/b/c preserved.
- `-77` pilot bounds delivered; pilot waits for Local `-78` logic, Science ACCEPT and PLAN;
  engineering qualification already PASS by Codex (0.017873252 GPU-h charged; no repeat).
- `-69` reference v3 delivered; `-68` parked; all closed reads/STOPs preserved.

## Slots / branches / inherited name

No new worktree (321/32 inherited; additions frozen), no local branch created (24/20 inherited
over-limit). Report slot
`/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`
reused detached at `36c7f7f01` after `tools/worktree_budget.py --check-reuse` passed; pushed
without force. Inherited worker-home local name `compute-20261209-round155` =
`b787b04b9bc52df53fcedafec55c928a1e639bcf` unchanged (pre-existing staged/WIP state preserved;
dependencies: live `-63` and that state). No protected read; no idle report.
