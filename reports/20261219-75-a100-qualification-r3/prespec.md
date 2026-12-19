# compute/20261219-75 addendum 22 r3 — §4F A100 qualification and c: revised pre-specification before measurement

- **Task ID / base.** `compute/20261219-75` addendum 22 (tier 2 engineering qualification; r3).
  Fetched `origin/coord/coordinator` `794f42947aeea3d2d773736b5b4e34266cd282e0`;
  `origin/main` `d0316a5dd1cbead975cd552d2329b797bb1bf91a`; base `origin/coord/compute`
  `5c97b5636a21897cedf8ac5cfa4532001833a8fe`. **Pause/holder checked first:** local `PAUSED`
  absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `COORDINATOR` names the
  same holder; tmux pane `%40` live (`claude`); queue RUNNING. **-63 first and untouched**
  (Mac continuation relay live; last `SHARED_VERIFIED` 03:31:59Z files=87, campaign
  `openml_breast_w__s11100063`); no §4A/§4F/D.3c file, pair, root, service, lease or charge
  touched. No GPU charge for this pre-specification; §4F engineering balance unchanged at
  **1.4475 GPU-h (5,211 s)** of the 2.0 GPU-h cap after attempts a=524 s, b=214 s, c=369 s,
  qualification r1=447 s, qualification r2=435 s (1,989 s = 0.5525 GPU-h).

- **Authority.** Addendum 22 of the card (joint root-cause closed; revised pre-specification
  accepted as proposed in the accepted root-cause report `5c97b5636`; ONE qualification attempt
  authorized), R1-BC-PARALLEL-DEC19, Science §4F design-v2 ruling and runbook §4F deployment
  (A100 fallback fallback configuration from addenda 3–6, 9, 13, 18–22). Same image, bundle,
  models and slot rules as attempt r2: TOpAS `c03-001-175`, NVIDIA `A100-PCIE-40GB`, image
  `ghcr.io/dowlingwong/r1-htc-gpu@sha256:49dd9900e0bbb004fe1f45573583cf0cffeb9fe3d98f0ef6d3aa16fb4fe75949`,
  multiarch llama.cpp `620d2225c`, bundle v3
  `39369bf03a4c28254bb5204f7194bdfbdddb73d2a0a9e20b317647b6ef20f159`, Gemma GGUF
  `2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75`, A5 composite
  `a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e`. No H200 or other
  build is mixed in; no fallback.

## Changes fixed by addendum 22 (revised pre-specification)

1. **Fixture — production-builder states, pre-declared seeded random sample.**
   `reports/20261219-75-a100-qualification-r3/replay_fixture.json` (schema
   `pbc_4f_a100_qualification_fixture/v2`, sha256
   `0048b8843eb88589407cbd6b066b289943eac87c0215ab0c7646e280a99e2cc4`).
   - Source roster: cleared `sweep2/s2_c3_inputs/prompts.jsonl` @ `d4f06c705` (sha256
     `70872a7702a36dc13b5612abd7a8580414f01c43bb8e19179942ca70a2ed510a`, 50 rows) and its
     five cleared Stage-A ledgers and cleared start files; released `d3_constants.json`
     (sha256 `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93`) and
     `a1_a2_constants.json` (sha256 `6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c`).
   - Selection: pre-declared seed `20261219`, stratified 2 per node; rows ordered by
     `(node, trial_id, ledger_sha256)`, one `random.Random(20261219)` sampled sequentially over
     sorted nodes. Selected rows (fixed): `digits_mlp__s114-trial-002`,
     `digits_mlp__s104-trial-007`, `openml_breast_w__s105-trial-011`,
     `openml_breast_w__s105-trial-013`, `openml_ionosphere__s103-trial-010`,
     `openml_ionosphere__s103-trial-013`, `tabular_mlp__s102-trial-007`,
     `tabular_mlp__s102-trial-010`. Not selected by length or outcome.
   - Production sidecar inputs: every step's `sidecar_state` and `sidecar_proposal` are built
     by the production `serialize_view` path (`r1/c3/d3_sidecar.py:225-231`,
     `r1/c3/train/serialize.py:180-221`) from its cleared ledger prefix, `NodeContext` and
     structured edit — never the T0 manager prompt. Token counts with the pinned sidecar
     tokenizer (`len(user_tokens(qwen, state)) + 1`) are 188/308/395/443/368/450/306/380
     (max 450 ≤ 1,024; all `history_dropped=0`).
   - Manager prompts remain each row's cleared T0 manager prompt for the proposer timing calls
     (uncached, `manager_proposal/v1`, `temperature=0.2`, thinking off, `max_tokens=4096`,
     seed law `int(sha256(f"{instance_seed}:{trial_step}").hexdigest()[:8], 16)`); the sidecar
     call uses the separate production `sidecar_state`/`sidecar_proposal`.
   - Other fixture values pre-declared: released per-node A1 vector and LADDER `c`/`eta`,
     released `sigma_node`, fixed synthetic cleared `delta_hat_over_sigma` grid
     `[0, 0.5, -0.5, 1.0, -1.0, 0.25, -0.25, 0.75]` (engineering fixture, no task outcome).

2. **Non-200 replies — production behaviour, never retry.** On any HTTP status other than 200
   the client follows production `D3SidecarPrior.forecast` (`r1/c3/d3_sidecar.py:154-169`): the
   A1 fallback prior answers, `prior_unavailable` is logged and counted, and the client records
   status, response body (≤4 KB), raw bytes and exception chain. The request is never retried.
   Qualification **FAILs** if the sidecar fallback share exceeds the production rule (1 % of
   forecasts) or on any **non-ContextOverflow** error; a ContextOverflow reply is counted as a
   fallback (expected 0 on these states). With 8 fixture forecasts, one fallback is 12.5 % > 1 %
   and therefore FAILs. Proposer non-200 replies are recorded with status/body/exception chain
   and FAIL the qualification (no fallback exists for the proposer path). Invalid 200 replies
   or digest mismatch FAIL.

3. **Timing `c` when a fallback occurs.** Never drop, trim, retry or replace a fallback
   request. Every proposer and sidecar call's actual elapsed time is measured, including
   fallback answers, and all held card-seconds including staging and startup are charged.
   `c` is computed on the complete representative workload with the pre-declared weights and
   overheads below; fallback count, share and timings are reported alongside `c`. If the
   fallback share exceeds 1 %, the qualification FAILs and no `c` claim is made; otherwise
   `c` includes the fallback cost as measured.

4. **CPU preflight and client/serving stub before any GPU submission.** The fail-closed CPU
   preflight rebuilds every fixture state/proposal with the production builder, tokenizes
   every state with the pinned sidecar tokenizer using `user_tokens(...) + 1`, and fails if
   any state exceeds 1,024, any input digest differs, any required fixture field is missing,
   or any fixture value differs from the production rebuild. The CPU client/serving stub runs
   the same fixture through the threaded serving path (8 sequential + 1 concurrent pair),
   verifies placement/profiling is in the main thread and closed before serving, and runs
   non-200 stub cases (non-ContextOverflow and ContextOverflow) proving HTTP status/body/
   exception-chain recording, production A1 fallback and no retry (server call count 6/6).
   Both are recorded below before submission; if either fails, stop.

## Representative cleared timing workloads and pre-declared accounting

- **Manager workload:** 8 uncached cleared T0 manager prompts (the selected rows above), sent
  with the real proposer settings (`gemma4_31b`, context 32,768, thinking off, temperature 0.2,
  max_tokens 4096, cleared seed law); actual `prompt_tokens`, `completion_tokens`, latency and
  response digest recorded.
- **Sidecar workload:** for each of the same 8 rows, `POST /forecast` with
  `{"row": {"node", "features": {"synthetic": "cleared_timing_fixture"}, "prompt": {"state":
  sidecar_state, "proposal": sidecar_proposal}}}` — production `serialize_view` state/proposal,
  exercising the real Qwen-4B LoRA/head forward on pinned A5 deployment.
- **Representative T0 campaign (released cleared records, unchanged):** 20 manager calls,
  20 worker runs, 32.27698792645242 s cleared CPU worker time (D3 smoke A0 summary
  `docs/r1/reports/d3_smoke_20261127/captures/run-d/chunks/A0/campaigns/digits_mlp__s6301/summary.json`),
  6 sidecar forecasts per K/P campaign (rounded up from cleared D3c smoke 47 A5 forecasts /
  8 campaigns = 5.875; L/X 0 sidecar forecasts); arm weights K/P/L/X = 0.25 each; expected
  sidecar forecasts per campaign = 0.25×6 + 0.25×6 = 3.0; manager calls = 20 every arm.
- **Arm replay:** K/P use real sidecar probabilities through released
  `Forecast.moments(sigma_node, tau_floor_z=0.15)` and released Bayesian execute/keep rules
  (`g=0.1*sigma_node`); L executes every proposal and keeps iff `delta_hat > eta` (released G2
  eta); X uses released A1 constant vector as cleared History-only forecast through the same
  moments/rule layer. Each arm/step records canonical decision `skip/keep/discard`,
  execute/keep booleans, forecast digest/version/probabilities (K/P), `delta_hat`, `sigma_node`,
  proposal id and hash-chained ledger record. Both orders `K,P,L,X` and `X,L,P,K` are replayed;
  isolated (proposer-only for L/X; service-separated proposer-only + sidecar-only for K/P) and
  co-resident (both services one card, start orders `proposer→sidecar` and `sidecar→proposer`)
  are compared. One concurrent proposer+sidecar request pair is sent in co-resident mode.

## Chargeable overheads and c (pre-fixed)

- **Chargeable overheads:** actual job staging/input-transfer seconds and measured service
  startup seconds (isolated proposer health, isolated sidecar health) are recorded. Per-campaign
  overhead charge = `(staging_s + proposer_startup_s + sidecar_startup_s) / 4` (one four-arm
  start = 4 campaigns; conservative). `staging_s` is the HTCondor input-transfer interval from
  the job log events (040 Started transferring → Finished transferring); startup seconds are
  those measured in the job receipt. CPU worker seconds and steady-state service wall times
  are counted sequentially (no overlap credit). All wall time actually held is charged to the
  remaining budget.
- **c formula (pre-fixed):**
  `t_m = mean measured manager wall seconds over steady-state calls 2–8;`
  `t_s = mean measured sidecar wall seconds over steady-state calls 2–8;`
  `c_service_h = (20 × t_m + 3.0 × t_s + 32.27698792645242) / 3600;`
  `c_overhead_h = (staging_s + proposer_startup_s + sidecar_startup_s) / (4 × 3600);`
  `c = c_service_h + c_overhead_h` (qualified summed GPU-hours per campaign on this one A100
  card). First-call warm-up recorded separately; report `c` and both components, prompt/
  completion token counts, fallback count/share/timings and actual job charge.
- **N:** report `N = 7 × min(52, floor(260 / (30.8 × c)))`; redesign/report feasible precision
  if fewer than 2 starts per task. N is not frozen or used for any exposure by this job.

## Fixed tolerances and pass rules (revised for addendum 22)

1. **Assigned GPU / guards / containment:** exactly one assigned CUDA device matching the job
   ad and lease; fail closed before any service/GPU use; all model/input sha256 verified; one
   attempt; single output directory created first and only that directory listed in
   `transfer_output_files`; `Popen.poll()` process health; bounded total hold; terminate and
   confirm GPU returns to baseline; no paid external calls.
2. **Sidecar placement:** record for every sidecar module/parameter its actual device and
   count, `torch.cuda.is_available`, `torch.cuda.memory_*` before/after, warning/error text,
   and one `torch.profiler` pass over one forecast in the main thread before serving (CPU vs
   CUDA event/kernel counts and operator names; Triton/FLA CPU-fallback warnings captured).
   No tuning or build switch; report CPU/reference-kernel placement and timing as observed.
3. **Proposer matching:** for each of the 8 prompts, isolated proposer response must have the
   same `prompt_tokens`, `completion_tokens` and exact UTF-8 SHA-256 of
   `choices[0].message.content` as co-resident (same seed, temperature 0.2, uncached). Any
   mismatch or non-200 is **FAIL** (no retry).
4. **Forecast tolerances / fallback:** each valid sidecar 200 response has 12 finite
   probabilities summing to 1 within 1e-6, exact pinned digest/version. For each prompt,
   isolated vs co-resident max `|p_iso - p_co| ≤ 1e-5`, `sum |p_iso - p_co| ≤ 1e-4`, same argmax
   bin. Any fallback causes **FAIL** because share > 1 % on this 8-forecast workload; any
   non-ContextOverflow error is **FAIL**; no request is retried. Any violation is **FAIL**.
5. **Discrete decisions and ledger:** for every arm K/P/L/X and both arm orders, the sequence
   of `(action, execute, keep)` and final hash-chained ledger SHA-256 must be **bit-identical**
   between isolated and co-resident models; any difference is **FAIL**.
6. **Isolation/termination/accounting:** both services start with correct health/digest/version,
   remain alive through replay, stop cleanly on SIGTERM without forced kill, no orphan process,
   GPU memory returns to baseline (≤ baseline+256 MiB), peak/min free memory and CPU/RSS
   recorded, no foreign process touched. Actual held/job wall time and charge recorded.
7. **Outcome:** PASS only if 1–6 hold with zero fallbacks and no error; else FAIL with exact
   failure class and preserved logs/receipt; one attempt per unit, no automatic retry; every
   FAIL recorded.
8. **Submission discipline:** journal `intent` with stable remote key
   `pbc-20261219-75-a100-qual-r3` before submission and `submitted` with HTCondor job ID
   immediately after; verify live raw ad/dry-run match and free resource before submitting;
   record job ID/slot/image/input hashes/argv in the report. New directory; same image, bundle,
   models and slot rules; `max_retries=0`; periodic hold on restart/attempt/budget; reserve
   ≤ 2,400 s = 0.6667 GPU-h, which fits within 5,211 s remaining (leaving ≥ 2,811 s).

## Recorded CPU checks before submission

- **Fixture build + preflight (deepthought, CPU only, no GPU):** `preflight.json` sha256
  `21e508736bfad9beb4f81591a223d6b36c9de8c2b902fac9dbfa22815b42e5e4` — status **PASS**,
  fixture sha256 `0048b884…`, all 8 production states rebuilt and exactly matching frozen
  fixture, all tokenizer file hashes match (5 HF-cache + 2 tokenizer_extra files), input
  digests match (prompts `70872a77…`, d3_constants `4f5f686b…`, five ledgers, start_files),
  `max tokens = 450 ≤ 1,024`, `all_le_1024 = true`, `history_dropped = 0` all 8.
  Tools: `build_fixture_r3.py` sha256 `fa6f3229…`, `preflight75_r3.py` sha256 `30bb998b…`.
- **CPU client/serving stub (`test_cpu_stub.py`, Mac CPU only):** `cpu_stub_test.out` sha256
  `977bca214d627db0f3ddfe057be2b15130dbac16795eed6bd6cde39797da4974` — status **PASS**;
  8 sequential + 2 concurrent requests all 200; placement profiling in main thread and closed
  before serving; requests use production `sidecar_state` (not manager prompt); non-200
  non-ContextOverflow stub recorded with HTTP 500 status, body, exception chain and production
  A1 fallback with no retry (6 calls for 6 requests); ContextOverflow classified as
  `ContextOverflow`; 1/8 fallback > 1 % STOP made explicit; body truncation 4,096 verified.
- **Job code hashes frozen (sha256):** `replay75.py` `41682f96c1e4d90a6d205237889f796568c8d5901208bea3a56d87df9c79a84c`,
  `sidecar_qual.py` `fb5d73675cc1dabe60bc95335e6b832392558e0d75110f237d2ec0dd20d6aa39`,
  `replay75.sh` `8a9a77073da481795b12288d8c2355435da758677ec569554949e10d36a6462b`,
  `replay75.jdl` `b3a315e9fbd2af297a754d814efce898ad2fc4d8ea8feec2ed16ed158ca2353e`,
  `replay_fixture.json` `0048b8843eb88589407cbd6b066b289943eac87c0215ab0c7646e280a99e2cc4`.

**Status:** revised pre-specification and frozen fixture published; CPU preflight and stub
PASS. Next: journal `intent` (`pbc-20261219-75-a100-qual-r3`), verify live slot/dry-run, submit
one bounded attempt within 5,211 s / 1.4475 GPU-h, report job ID immediately, then collect and
report PASS/FAIL with evidence. A FAIL is recorded and not retried. No job submitted yet for
addendum 22.
