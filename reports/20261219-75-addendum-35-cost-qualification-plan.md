# §4F cost-qualification plan (compute/20261219-75 addendum 35; CPU-only planning, no GPU/launch)

**Task:** `compute/20261219-75` addendum 35; base `origin/coord/compute` `d80b0df848b43b0ef170d1b6b7665da6b4525250`; `origin/coord/coordinator` `c90ceab7145b231092e19021d33b86c1ee2c9409`; `origin/main` `179fbbbdc74118f7d790c5df146dc472debce4d9`. Pause/holder checked first: `PAUSED` absent; `COORDINATOR` holder `76a2b79d-65d0-4c04-a0d3-d6927049c233`; queue RUNNING; tmux 40 attached. **No launch, lease, GPU, campaign, refit, model call, audit fit or protected/sealed/§4A outcome read.** Only cleared task metadata (harness pin `9bb416805175149eb87b71f28d77530572aa4bce`), cleared cache bytes, and released development timing records (`d3a_g7_20261201/r1_d3_outcome_v2.json`, `d3b_final_20261210/r1_d3_outcome_v2.json`, `hpo_ref_final_20261211/outcome_table.json`) were used. Companion JSON: `reports/20261219-75-addendum-35-cost-qualification-plan.json`.

## 1. Workload inventory (all seven T0 tasks)

Rows/features/cells from `r1/c3/features.py`; training metadata from cleared harness nodes (`digits_mlp`/`tabular_mlp` MLP constants; five OpenML tasks share the same bounded schema: `model_type` LR/RF/GB, `max_iter` 100–3000, `n_estimators` 20–500, `max_depth` 2–30). MLP split 60/20/20; OpenML split 70/15/15. Per campaign: W=20 charged worker runs (incl. verification; `verify_runs=2`, `vary` split), manager LLM cap 80, K/P sidecar forecast cap 80 (L/X 0), and 50 audit fits per start (10 start + 4 arms × 10 shared seeds).

| Task | rows×features (cells) | train rows; baseline epochs/steps (max legal) | worker max / mean s per campaign | inference: max calls / prompt tok / completion tok / proposer GPU s | task-specific staging/cache bytes | rank (worker max; proposer max; task bytes) |
|---|---:|---|---:|---|---:|---|
| digits_mlp | 1,797×64 = 115,008 | 1,078; MAX_ITER 40→300, 680→40,500 steps (batch 8) | **174.370** / 35.255 | **80** / 195,502 / **11,870** / 577.957 | 3,776 (no cache; sklearn bundled) | 1; 2; 7 |
| tabular_mlp | 2,000×20 = 40,000 | 1,200; MAX_ITER 40→300, 760→45,000 steps (batch 8) | 71.896 / 26.765 | **80** / **209,463** / 11,401 / **848.659** | 4,086 (no cache; generated) | 2; 1; 6 |
| openml_credit_approval | 690×15 = 10,350 | 483; LR max_iter 1000 (≤3000), or ≤500 trees/stages | 64.907 / 23.187 | 56 / 109,986 / 7,150 / 562.090 | 29,816 | 3; 3; 4 |
| openml_sonar | 208×60 = 12,480 | 146; LR 100 (≤3000) or ≤500 trees/stages | 53.236 / 23.235 | 42 / 70,517 / 5,738 / 422.599 | 63,758 | 4; 6; 2 |
| openml_climate | 540×20 = 10,800 | 378; LR 1000 (≤3000) or ≤500 trees/stages | 51.630 / 22.241 | 80 / 194,354 / 10,970 / 545.839 | **72,755** | 5; 4; 1 |
| openml_ionosphere | 351×34 = 11,934 | 246; LR 1000 (≤3000) or ≤500 trees/stages | 51.272 / 22.839 | 67 / 140,979 / 8,595 / 497.877 | 60,517 | 6; 5; 3 |
| openml_breast_w | 699×9 = 6,291 | 489; LR 100 (≤3000) or ≤500 trees/stages | 47.325 / 22.177 | 47 / 83,449 / 7,295 / 309.165 | 20,853 | 7; 7; 5 |

Shared staging is identical for every task: r4 job `760398.0` received **29,162,928,357 B** (14 model files + bundle v3 + code/inputs). Task-specific bytes above = OpenML cache + node files; climate is the maximum. Worker/LLM/token/proposer maxima are over all 198 released development campaigns per node (D3a 126 + D3b 36 + HPO 36); means and block-level columns are in the JSON. All tasks tie at the enforced caps: 20 worker runs/campaign, 50 audit fits/start, 80 manager calls, 80 forecasts for K/P.

## 2. Covering set and selected cleared development starts

**Smallest covering set: `{digits_mlp, tabular_mlp, openml_climate}` (3 tasks).** No set of size 1 or 2 covers every component:

- **Training + verification time:** max measured worker time is uniquely `digits_mlp` (174.370 s/campaign, D3a LADDER `digits_mlp__s6212`), above all others (next 71.896/64.907); its 115,008 cells also bound every task's data cells and its measured per-run max (8.719 s) is below the 9.21 s audit-fit ceiling. `tabular_mlp` covers the metadata row/step maxima (2,000 rows; 45,000 MLP steps).
- **Inference:** `tabular_mlp` uniquely bounds max prompt tokens (209,463), proposer GPU time (848.659 s) and ties the 80-call cap; `digits_mlp` bounds max completion tokens (11,870). All tasks share the same enforced 80 manager/80 forecast caps.
- **Audit fits:** count is task-independent (50/start; 150 for the covering set). Per-fit CPU is measured for every selected start against the enforced 9.213626 s/fit ceiling and 48 CPU-h cap (separate check in §4).
- **I/O and staging bytes:** `openml_climate` uniquely bounds task-specific staging bytes (72,755 B: 62,133 B cache + 10,622 B node files); shared 29.16 GB staging is task-independent. MLP tasks have no cache bytes.

No 2-task set can cover all: without `digits_mlp` no task bounds 174.370 s worker time; without `tabular_mlp` no task bounds 209,463 prompt tokens/848.659 s proposer time; without `openml_climate` no task bounds 72,755 task staging bytes. Tie-breaking by fixed task ID/start ID is therefore moot (unique minimum).

**One high-demand cleared development start per selected task** (all from released development records, outside the 364 reserved starts/audits):

| Task | selected start | source / measured worker s | audit seeds |
|---|---|---|---:|
| digits_mlp | `digits_mlp__s6212` (start seed 6212) | D3a LADDER `D.3a__LADDER__digits_mlp__s6212__r0`; **174.370** (highest) | 6811–6820 |
| tabular_mlp | `tabular_mlp__s6211` (start seed 6211) | HPO SMAC3 `HPO-REF__SMAC3__tabular_mlp__s6211__r0`; 66.686 (highest distinct-seed; next to 71.896 s6212 whose audit block collides with digits s6212) | 6801–6810 |
| openml_climate | `openml_climate__s6210` (start seed 6210) | HPO SMAC3 `HPO-REF__SMAC3__openml_climate__s6210__r0`; **51.630** (highest) | 6791–6800 |

**Disjointness check against the frozen roster** (`reports/20261219-4f-stage-record/roster.json`): reserved start block `[11300001, 11300364]` (364 starts), reserved audit block `[11400001, 11403640]` (3,640 seeds). Selected seeds 6212/6211/6210 are outside the start block; selected audit blocks 6811–6820/6801–6810/6791–6800 are outside `[11400001,11403640]` and pairwise disjoint among the three selected starts. No selected campaign ID occurs in the reserved roster. Exact set-intersection result is in the JSON (`all_empty`).

## 3. Qualification cost and fit (conservative)

Per-campaign execution bound (r4 measured maxima / enforced caps): `80 × 4.681476883008145 s (manager max) + 80 × 0.2997903280047467 s (sidecar forecast max) + task worker max`:
- global worst `c_bound = 0.1591309426018011` GPU-h/campaign (digits worker 174.370016 s);
- task-specific: digits `0.1591309426`, tabular `0.1306659266`, climate `0.1250364150` GPU-h/campaign.

Shared per-start overhead measured in r4: staging 274.0 s + proposer startup 11.086519 s + sidecar startup 44.171974 s = **329.258493 s = 0.0914606925 GPU-h/start** (counted once per four-arm start; no simultaneous-card overlap; serial one job at a time). Cold/partial-job overhead: measured r4 cold-job residual beyond staging+script `613 − 274 − 321.2129 = 17.7871 s/start` (0.01482 GPU-h for three starts) + one cold/partial-job reserve equal to one measured r4 cold job `613 s = 0.170278 GPU-h` = **0.185101 GPU-h**. Worst-case admission reservation under the existing `U_max = 1.0 GPU-h` per-start rule: **1.0 GPU-h** for serial admission (3.0 GPU-h if all three starts are admitted concurrently; serial is planned).

| Item | GPU-h |
|---|---:|
| 12 campaigns, task-specific worker bounds (4×(c_digits+c_tabular+c_climate)) | 1.659333 |
| 3 start shared overheads (3×0.0914606925) | 0.274382 |
| Cold residual + one cold/partial-job reserve | 0.185101 |
| Serial worst-case U_max reservation (Q=1.0) | 1.000000 |
| **Required engineering balance (serial)** | **3.118816** |
| Same with global worst c_bound applied to all 12 campaigns (2.183953 + 0.185101 + 1.000000) | 3.369054 |

**Result: does not fit the remaining engineering allowance of 1.16 GPU-h** (spent 0.84 of 2.0). Even projected execution + shared overhead alone is 1.933715 GPU-h (task-specific) or 2.183953 GPU-h (global worst), before cold/partial overhead and reservation. **Smallest additional engineering GPU-h needed: 1.959 GPU-h** (`3.118816 − 1.16`, cap 2.0 → 3.959 GPU-h) for serial qualification under the existing 1.0 GPU-h U_max reservation; **2.209 GPU-h** (cap → 4.209 GPU-h) if the global worst worker bound is applied to every campaign; **3.959/4.209 GPU-h additional** if all three starts are admitted concurrently (3.0 GPU-h reservation). Do not borrow from the campaign (260 GPU-h) or refit (2 GPU-h) caps; the Coordinator may take this as a budget request to the author. With the current 1.16 GPU-h only a one-start qualification (digits, projected 0.728 GPU-h + overhead/reserve ≈1.09 GPU-h) would fit, and that is **not** a covering set.

## 4. Pins and measurement design

- **A100 configuration:** `b4f-a100-c03-001-175-r4`, host `c03-001-175.gridka.de`, `NVIDIA A100-PCIE-40GB` (40,960 MiB; r4 UUID `GPU-adfd71c5-135a-106c-5c3a-61eb8e713132`), image `ghcr.io/dowlingwong/r1-htc-gpu@sha256:49dd9900e0bbb004fe1f45573583cf0cffeb9fe3d98f0ef6d3aa16fb4fe75949`, llama.cpp `620d2225cc436ab0b001e3200e590e3b286ef9ab` (`llama-server` `5ceec2eb…`, `libggml-cuda.so*` `56bdbdc3…`), 14 model files (Gemma `2959c1b0…`, Qwen 13-file hashes in `deployment_index.json`), bundle v3 `39369bf0…`.
- **Executor/model/refit path:** code commit **`8be50642ebe94ae085bb98fb7caf1bd823c5c89d`**, `r1.c3.b4f_executor:arm_executor`/`audit_executor`, `r1/c3/b4f_executor.py` `77a15566…`; K/P use the locked source-only refits via `b4f_contracts.policy_routing_table` and the production refit guard/weight gate (weights digests checked before order 0; refit fitting is not charged to this engineering campaign projection and keeps its separate 2 GPU-h one-attempt-per-K/P cap). No new model or substitute path.
- **Packing/concurrency/orders:** one job per start, four campaigns per job, serial (`concurrency = 1` A100 job, one card), no retries; HTCondor template unchanged (`allowed_job_duration_s=3599`, charge bound 3,660 s, `periodic_hold`, submit `-spool`, `ON_EXIT_OR_EVICT`, hash-verified spool retrieval). Pinned arm orders: digits `["K","P","X","L"]`, tabular `["P","L","X","K"]`, climate `["X","L","K","P"]`.
- **Nonoverlapping measurement (definition of c):** for each arm `a ∈ {K,P,L,X}` and start `s`, measure card seconds in disjoint components: (1) task training+verification worker runs (≤20; unexercised allowance `(20−observed)×max per-run`), (2) manager LLM serving calls (≤80; unexercised allowance `(80−observed)×max per-call`), (3) Kev sidecar forecasts + refit load (K/P ≤80, L/X 0; unexercised allowance), (4) controller/ledger/copy/hash processing, (5) occupied waiting while the job holds the card (assign once to shared overhead, never double-counted). Aggregate with **maxima only**: `M[a,j] = max_s T[a,s,j]`, `C_a = Σ_j M[a,j]`, shared overhead `S = max_s S_s` (staging, cold container/service startup/teardown, output copy/persistence/retrieval, partial-job reserve); `c = (Σ_a C_a + S)/4`. Report raw per-start/per-arm tables, observed sums, order-effect maxima and unexercised allowances; no fitted quantile. A failed or truncated qualification cannot establish c.
- **Audit-CPU check (separate):** 150 fits (3 starts × 50) on the cleared CPU audit lane, measure each `fit_cpu_seconds`; require every fit ≤ **9.213626 s** and total including copies/overhead ≤ **48 CPU-h**. Ceiling for 150 fits = 1,382.04 s (0.3839 CPU-h); central 150×1.580525 = 237.08 s (0.0659 CPU-h); reserve unit+recovery = 2×460.681 s = 921.36 s (0.2559 CPU-h); all well inside 48 CPU-h. Released HPO tabular audit completion scale: 3,354.449 s over 36 campaigns (mean 93.179 s/campaign, max 317.718 s; not a per-fit substitute).
- **Freeze rule:** after qualification PASS and stage ACCEPT + PLAN, freeze `c` and `m = min(52, floor(260/(30.8 c)))`; `m=52` retains 364 starts; `2 ≤ m < 52` uses exactly `7m` starts equally allocated with balanced arm order under the original deterministic seed ranges; `m < 2` stops for redesign. Rebind and verify roster, exposure, cost, prediction and analysis digests; never resize after exposure. Report all outcomes, failures and actual costs.

## 5. Reconciliation of R3 207.52 GPU-h vs r4 90.37 buffered GPU-h

Both are exact formulas over different workload/cap assumptions at N=364 (1,456 campaigns):

- **R3 worst-case envelope:** per start = `4×(80×4.681476883 + 20×1.613849396 + 80×0.299790328) + 274 + 11.086519 + 44.171974 = 2,052.371952 s = 0.5701033200 GPU-h`; ×364 = **207.5176085 GPU-h**. It uses the **enforced caps** (80 manager calls and 80 forecasts per campaign), r4 **maxima** (manager 4.681477 s, forecast 0.299790 s) and r4 fixture worker `32.276987926 s` (20 runs); shared overhead 329.258493 s/start.
- **r4 implied:** `c = c_service + c_overhead = (20×4.3844794344 + 3.0×0.2860990363 + 32.2769879265)/3600 + (274+11.086519+44.171974)/(4×3600) = 0.0335624649 + 0.0228651731 = 0.0564276380 GPU-h/campaign`; ×1,456 = **82.158641 GPU-h**; with 10% cushion = **90.374505 GPU-h**. It uses the **observed replay workload** (20 manager calls, 3.0 sidecar calls; steady means, not maxima) and the fixture worker, not real task training/audits/staging of the real executor.
- **Reconciliation:** difference = 207.5176085 − 82.158641 = **125.358968 GPU-h** unbuffered (207.5176085 − 90.374505 = **117.143103 GPU-h** against the buffered figure). Main terms per campaign: manager calls 80×max vs 20×mean (+286.8 s), forecasts 80×max vs 3×mean (+23.1 s), same worker/overhead; plus the 10% cushion only on the r4 side (8.216 GPU-h). The r4 c is a service-timing calibration, not a bound on the real executor; the real-path covering qualification in §3 is required before freezing c.

## 6. Next

Coordinator checks these allowances and submits the plan to Science. With 1.16 GPU-h remaining the 3-task covering qualification does not fit; smallest additional engineering allowance is **1.959 GPU-h (cap 2.0 → 3.959 GPU-h)** for serial qualification under the existing U_max reservation (2.209 GPU-h with the global worst worker bound). No GPU, launch, lease, job, branch or worktree was created; `-63` untouched and first; all pins/STOPs/attempts/limits preserved.
