# compute/20261219-75 addenda 18/19 — §4F A100 qualification and c: pre-specification before any measurement

- **Task ID / base.** `compute/20261219-75` addenda 18–19 (tier 2 engineering qualification).
  Fetched `origin/coord/coordinator` `e7961fe1a`; `origin/main` `d4f06c705067cbaa4ac9065ef2af6444ad79fc75`;
  base `origin/coord/compute` `1911ca870c44419b01b322a00a95fdc62bcb9366`. **Pause/holder checked
  first:** local `PAUSED` absent; holder `76a2b79d-65d0-4c04-a0d3-d6927049c233` pane `%40` live;
  queue RUNNING. **-63 first and untouched**; no §4A file/pair/root/service/charge touched; no
  D.3c work; no submission or GPU lease made by this pre-specification.
- **Authority and budget.** R1-BC-PARALLEL-DEC19 and Science §4F design-v2 ruling
  (`reports/20261219-sci-packets/B4F_DESIGN_V2_SCIENCE_RULING.md`, request `b47c030f…`), runbook
  *B §4F deployment* (`docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md @ d4f06c705:87-133`),
  card addenda 18–19, and Codex release receipt `coord/infra` `701f82778`
  (`reports/20261219-21-a100-terminal.md`). §4F engineering spent **1,107 s = 0.3075 GPU-h** of
  2 GPU-h (attempts a 524 s + b 214 s + c 369 s); remaining **1.6925 GPU-h = 6,093 s**. No attempt
  was made for this qualification yet. Cap includes staging and startup; stop admitting if the
  next unit plus recovery cannot fit.
- **Fixed configuration (no mixing).** TOpAS `c03-001-175`, NVIDIA `A100-PCIE-40GB`, HTCondor
  image `ghcr.io/dowlingwong/r1-htc-gpu@sha256:49dd9900e0bbb004fe1f45573583cf0cffeb9fe3d98f0ef6d3aa16fb4fe75949`,
  multiarch llama.cpp `620d2225c`, bundle v3 `39369bf03a4c28254bb5204f7194bdfbdddb73d2a0a9e20b317647b6ef20f159`,
  Gemma GGUF `2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75` and A5
  composite `a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e` unchanged. No H200
  or other build is mixed in.

## Representative cleared timing workloads

- **Fixture file:** `reports/20261219-75-a100-qualification/replay_fixture.json` (this packet);
  exact bytes hashed in `SHA256SUMS`. It contains **8 cleared T0 manager prompts** selected by the
  fixed rule `sorted(length, trial_id)` indices `0,7,14,21,28,35,42,49` from the published cleared
  `sweep2/s2_c3_inputs/prompts.jsonl` @ `d4f06c705` (sha256
  `70872a7702a36dc13b5612abd7a8580414f01c43bb8e19179942ca70a2ed510a`; 50 prompts, lengths
  2,301–3,765 chars; selected trial ids include `openml_ionosphere__s103-trial-002/008/010/012`,
  `digits_mlp__s104-trial-003`, `tabular_mlp__s102-trial-004`,
  `openml_breast_w__s105-trial-006/014`). No label, metric outcome or §4A/§4F campaign outcome is
  read; the prompts are cleared published engineering inputs. Each prompt is sent **uncached**
  (`cache_prompt=false`) to Gemma with the real proposer settings (alias `gemma4_31b`, context
  32,768, thinking off, `temperature=0.2`, `max_tokens=4096`, seed derived by the cleared
  `sha256(f"{instance_seed}:{step}")[:8]` law recorded in the fixture), using the T0
  `manager_proposal/v1` path (not the short 22-token v2-diff probe). Actual `prompt_tokens`,
  `completion_tokens`, latency and response digest are recorded.
- **Sidecar requests:** for each of the same 8 cleared prompts, the sidecar `/forecast` receives a
  cleared serialized `DecisionPrompt` style row with `prompt.state` = the cleared prompt text,
  `prompt.proposal` = `Edit: ALPHA 1e-4 -> 1e-3`, node and `features` placeholders; this exercises
  the real Qwen-4B LoRA/head forward with representative state length (~2.3–3.8 k chars) and the
  pinned A5 deployment. It is an engineering timing/placement replay, not a stage campaign row.
  First inference (warm-up) is recorded separately; tolerances below use calls 2–8 steady-state and
  both are reported.
- **Representative campaign accounting (released cleared records, unchanged):** one T0 campaign
  uses **20 manager calls** and **20 worker runs**; cleared D3 smoke `A0` summary
  `docs/r1/reports/d3_smoke_20261127/captures/run-d/chunks/A0/campaigns/digits_mlp__s6301/summary.json`
  records `llm_calls=20`, `worker_runs=20`, `worker_seconds=32.27698792645242`, `wall_seconds=132.69153078005183`
  (prompt/completion tokens 23,806/2,724). For K/P sidecar arms, use **6 sidecar forecasts per
  campaign**, rounded up from cleared D3c smoke `47 A5 forecasts / 8 campaigns = 5.875`
  (`D3C_SMOKE_ENGINEERING_SUMMARY_20261215.md` sha `5cd0148c…`; L/X use 0 sidecar forecasts).
  **Arm weights** (one campaign of each arm per balanced start): `K=0.25, P=0.25, L=0.25, X=0.25`.
  Expected sidecar forecasts per campaign = `0.25×6 + 0.25×6 = 3.0`; manager calls = 20 for every
  arm. CPU worker seconds (card held on the single-card job) = 32.27698792645242 per campaign from
  the cleared record.
- **Arm replay steps and fixture values:** each step in `replay_fixture.json` binds the cleared
  prompt, node, released `sigma_node`, released `a1_vector` (A1 constants) and released LADDER
  `c`/`eta` from `docs/r1/reports/arms_t1_20261206/a1_a2_constants.json` (sha `6cb2199b…`) and
  `docs/r1/reports/d3_g2_20261127/d3_constants.json` (sha `4f5f686b…`), plus fixed synthetic
  cleared `delta_hat_over_sigma` values `[0, 0.5, -0.5, 1.0, -1.0, 0.25, -0.25, 0.75]` (engineering
  fixture, no task outcome). **K** and **P** use the real sidecar forecast probabilities converted
  through the released `Forecast.moments(sigma_node, tau_floor_z=0.15)` and released Bayesian
  execute/keep rules (`r1.c3.rules.execute`/`keep`, price `g=0.1*sigma_node`; same rule for both,
  differing only in frozen model identity for the stage); **L** executes every proposal and keeps
  iff `delta_hat > eta` (released G2 `eta` per node); **X** uses the released A1 constant vector as
  the fixed cleared History-only forecast fixture through the same released moments/rule layer.
  Every arm/step records canonical decision `skip/keep/discard`, execute/keep booleans, forecast
  digest/version/probabilities (K/P), `delta_hat`, `sigma_node`, proposal id and a hash-chained
  ledger record; **both orders** `K,P,L,X` and `X,L,P,K` are replayed; **isolated** (proposer-only
  for L/X and service-separated proposer-only + sidecar-only for K/P) and **co-resident** (both
  services on one card, both service start orders `proposer→sidecar` and `sidecar→proposer`) are
  compared. One concurrent proposer+sidecar request pair is also sent in co-resident mode to test
  request contention/memory; its results are recorded separately from the matched sequential
  replay. The replay is an engineering deployment/placement/consistency check, not a scientific
  campaign or `§4F` policy result.

## Chargeable overheads and c

- **Chargeable overheads:** actual job staging/input-transfer seconds and measured service startup
  seconds (proposer health, sidecar health) are recorded. For the per-campaign `c` use a
  conservative per-campaign charge `(staging_s + proposer_startup_s + sidecar_startup_s) / 4`
  (one four-arm start = 4 campaigns; stage roots amortize further, so this is conservative). The
  CPU worker seconds (32.27698792645242 s) and measured service steady-state wall times are counted
  sequentially (no overlap credit). All job wall time actually held is charged to the 1.6925 GPU-h
  remaining balance anyway.
- **c formula (pre-fixed):**
  `t_m = mean measured manager wall seconds over steady-state calls 2–8;`
  `t_s = mean measured sidecar wall seconds over steady-state calls 2–8;`
  `c_service_h = (20 × t_m + 3.0 × t_s + 32.27698792645242) / 3600;`
  `c_overhead_h = (staging_s + proposer_startup_s + sidecar_startup_s) / (4 × 3600);`
  `c = c_service_h + c_overhead_h` (qualified summed GPU-hours per campaign on this one A100 card).
  Report `c` and both components, prompt/completion token counts and actual job charge.
- **N:** report `N = 7 × min(52, floor(260 / (30.8 × c)))` using the pre-fixed `r1.c3.b4f_roster.compute_n`
  formula; redesign if fewer than 2 starts/task. N is not frozen or used for any exposure by this
  engineering job.

## Fixed tolerances and pass rules

1. **Assigned GPU / guards / containment:** exactly one assigned CUDA device matching the job ad and
   lease; fail closed before any service/GPU use otherwise (addendum 9 guards); all model/input
   sha256 verified; one attempt; single output directory created first and only that directory
   listed in `transfer_output_files`; `Popen.poll()` process health; bounded total hold; terminate
   and confirm GPU returns to baseline; no fallback and no paid external calls.
2. **Sidecar placement:** record for every sidecar module/parameter its actual device and count
   (`torch.nn.Module` parameters/buffers), `torch.cuda.is_available`, `torch.cuda.memory_*` before/
   after, warning/error text, and a `torch.profiler` pass over one forecast (CPU vs CUDA event/
   kernel counts and operator names; Triton/FLA CPU-fallback warnings captured). Do not tune or
   swap builds; report CPU/reference-kernel placement as observed and measure timing as it is.
3. **Proposer matching:** for each of the 8 prompts, isolated proposer response must have the same
   `prompt_tokens`, `completion_tokens` and exact UTF-8 SHA-256 of `choices[0].message.content` as
   the co-resident response (same seed, temperature 0.2, uncached). Any mismatch is **FAIL**
   recorded with the differing digest/counts (no retry).
4. **Forecast tolerances:** each valid sidecar response has 12 finite probabilities summing to 1
   within 1e-6, exact pinned digest/version, no fallback. For each prompt, isolated vs co-resident
   max `|p_iso - p_co| ≤ 1e-5` and `sum |p_iso - p_co| ≤ 1e-4`; argmax bin must be identical.
   Any violation is **FAIL**.
5. **Discrete decisions and ledger:** for every arm K/P/L/X and both arm orders, the sequence of
   `(action, execute, keep)` and the final hash-chained ledger SHA-256 must be **bit-identical**
   between isolated and co-resident models; any difference is **FAIL**.
6. **Isolation/termination/accounting:** both services start with correct health/digest/version,
   remain alive through the replay, stop cleanly on SIGTERM without forced kill, no orphan
   process, GPU memory returns to baseline (≤ baseline+256 MiB), peak/min free memory and CPU/RSS
   recorded, no foreign process touched. Actual held/job wall time and charge recorded.
7. **Outcome:** PASS only if 1–6 hold and no fallback/error; else FAIL with exact failure class and
   preserved logs/receipt; one attempt per unit, no automatic retry; every FAIL recorded.
8. **Submission discipline:** journal `intent` with stable remote key before submission and
   `submitted` with HTCondor job ID immediately after; verify live raw ad/dry-run match and free
   resource before submitting; record job ID/slot/image/input hashes/argv in the report.

**Status:** pre-specification only; **no job submitted yet for addendum 18**. Next action:
implement the replay job on the fixed configuration, run local/dry-run checks, journal intent and
submit one bounded attempt inside the 1.6925 GPU-h balance.
