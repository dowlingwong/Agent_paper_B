# §4F cost-qualification plan v2 — two priced options (compute/20261219-75 add. 36; CPU-only, no GPU/launch)

**Task:** `compute/20261219-75` addendum 36; base `origin/coord/compute` `e1631c710ccc59eaabd1b404a98db8f72951beae`; `origin/coord/coordinator` `2555e2d8424e765d070b06be9a0e7fc9aca7f800`; `origin/main` `179fbbbdc74118f7d790c5df146dc472debce4d9`. Science ruling `reports/20261219-sci-packets/B4F_COST_QUALIFICATION_R2_SCIENCE_RULING.md`. Pause/holder checked first: `PAUSED` absent; `ENABLED` = holder `76a2b79d-65d0-4c04-a0d3-d6927049c233`; `COORDINATOR` matches; queue RUNNING; tmux 40 attached. Companion JSON: `reports/20261219-75-addendum-36-cost-qualification-plan.json`. **No launch, lease, GPU, campaign, refit, model call, audit fit, protected/sealed/§4A read, retry or release.**

## 1. Two options, starts and arm positions

- **Option A (4-task Latin square).** `digits_mlp__s6212`, `tabular_mlp__s6211`, `openml_climate__s6210`, `openml_credit_approval__s6214` (16 campaigns). Orders: digits `K,P,L,X`; tabular `P,L,X,K`; climate `L,X,K,P`; credit `X,K,P,L`. Every arm occupies every position exactly once (`True`).
- **Option B (all 7 tasks).** The four above plus `openml_sonar__s6204`, `openml_ionosphere__s6206`, `openml_breast_w__s6201` (28 campaigns). Orders repeat the cyclic rotations digits `K,P,L,X`; tabular `P,L,X,K`; climate `L,X,K,P`; credit `X,K,P,L`; sonar `K,P,L,X`; ionosphere `P,L,X,K`; breast `L,X,K,P`. Every arm × position appears at least once (`True`; per-arm position counts in JSON).
- **Disjointness (verified against `reports/20261219-4f-stage-record/roster.json`).** Reserved start block `[11300001,11300364]`; reserved audit block `[11400001,11403640]`.
  - A seeds `[6212,6211,6210,6214]`; audit blocks `6811–6820, 6801–6810, 6791–6800, 6831–6840`; intersections with reserved and pairwise intersections all empty; selected campaign IDs absent from roster (`True`).
  - B seeds `[6212,6211,6210,6214,6204,6206,6201]`; audit blocks `6811–6820, 6801–6810, 6791–6800, 6831–6840, 6731–6740, 6751–6760, 6701–6710`; all pairwise disjoint and disjoint from reserved (`True`).

## 2. Coverage verification and explicit allowances (Option A omitted sonar/ionosphere/breast_w; both options)

**Selected-start measured maxima** (released development records, all 11 released rows at each start; no protected read):
- digits s6212: worker **174.370** s (20 runs), prompt 28,506, completion 2,960, proposer GPU 274.31 s, calls 23, ctrl 5.098 s.
- tabular s6211: worker 66.686 s (20), prompt 56,919, comp 4,718, prop 362.30 s, calls 35, ctrl 4.957 s.
- climate s6210: worker 51.630 s (20), prompt 59,227, comp 5,746, prop 245.42 s, calls 39, ctrl 2.027 s.
- credit s6214: worker 64.907 s (20), prompt 26,705, comp 2,938, prop 205.38 s, calls 22, ctrl 2.191 s.
- Option B additions: sonar s6204 worker 53.236 s, prop 268.69 s; ionosphere s6206 worker 50.255 s, prop 220.99 s; breast_w s6201 worker 45.546 s, prop 250.70 s (all 20 runs).

**Option A omitted coverage, component by component (not historical per-task maxima alone):**
- **OpenML training/verification.** All OpenML tasks share the same legal space (LR `max_iter≤3000`, RF/GB `n_estimators≤500`, `max_depth≤30`). Omitted historical max worker: sonar 53.236, ionosphere 51.272, breast 47.325 s; sonar has the largest cells (12,480) vs selected credit 10,350 / climate 10,800. Explicit conservative allowance: credit selected max 64.907 s × (12,480/10,350) × 1.25 = **97.831 s**, below selected digits 174.370 s. Rows/cells/MLP steps: digits 115,008 cells and tabular 2,000 rows / 45,000 max steps bound the omitted data; unexercised runs allowance is 0 because selected starts reach 20/20 runs.
- **Audit-fit CPU.** Equal counts do not bound CPU; omitted sonar 12,480 cells > selected climate 10,800 / credit 10,350. Explicit per-fit allowance = the enforced uniform **9.213626 s/fit ceiling** (any over-ceiling fit STOPs), so every task/start fit is bounded by the same ceiling; qualification measures actual per-fit CPU at each selected start.
- **Inference.** Selected tabular s6211 reaches only 56,919 prompt tokens / 362.30 s proposer GPU, not the historical maxima (tabular other start 209,463 prompt, 848.659 s proposer; omitted ionosphere 140,979 prompt). Explicit allowance: manager LLM component uses global historical token totals and `max(80×r4 call max, token-rate bound, 1.25×historical proposer GPU max)` = **1060.824 s/campaign** (formula below). Sidecar forecasts: 80/campaign on K/P only (L/X zero by contract) with explicit 1,024-token state scaling and 25% margin plus a full 44.174 s sidecar/refit load per K/P arm; covers omitted tasks and zero-observation L/X cases.
- **I/O and staging.** Selected climate task-specific staging **72,755 B** (cache 62,133 + node 10,622) exceeds omitted sonar 63,758, ionosphere 60,517, breast 20,853 B; shared staging 29,162,928,357 B is identical for every task. No further I/O allowance needed.

**Option B** selects a high-demand cleared start for every task, so no omitted-task allowance is needed; the same global inference/sidecar/audit-ceiling allowances apply.

## 3. Component maxima, c and illustrative N

Nonoverlapping arm components (seconds per campaign; maxima; r4 receipt `reports/20261219-75-addendum-23-r4-pass/receipt/result.json`):
| Component | Bound (s) | Basis / allowance |
|---|---:|---|
| Worker training+verification | 174.370 | selected digits 174.370 s, 20 runs; A omitted allowance 97.831 s subsumed |
| Manager LLM serving (all 4 arms) | 1060.824 | max(r4 80×4.681477=374.518, token-rate 652.142, 1.25×hist 848.659=1060.824) |
| Sidecar forecast+load, K/P arm | 112.391 | 80×[0.299790×(1024/450)×1.25=0.853] + 44.174 load; L/X = 0 |
| Controller/ledger/copy/hash (all arms) | 14.671 | 1.25×max historical 11.736766 s |
| Shared overhead once per 4-arm start | 390.403 | staging 274.0 + startup prop 11.086519 + startup sidecar 44.171974 + cold residual 17.787096 + r4 script residual 43.357235 (occupied waiting/copy/teardown; counted once) |

Token-rate bound: 80×0.301912 + 209,463×1.358400 ms + 11,870×28.934645 ms = **652.142 s**. Per-arm maxima: K=P = worker + manager + sidecar(112.391) + controller; L=X = worker + manager + controller. `c = (Σ four arm maxima + shared overhead) / 4 / 3600` = **0.389906 GPU-h/campaign**; per 4-campaign start `4c = 1.559624 GPU-h` (`5614.6 s`). Shared overhead is included once; partial-job worst-case is carried once by the per-job reservation in §4, not in c. Both options have the same conservative c because the global maxima are in the selected set; they differ in coverage proof and qualification jobs.

**Illustrative frozen rule (not frozen):** `m = min(52, floor(260/(30.8×c))) = 21`; `N = 7m = 147` starts (588 campaigns). Projected campaign cost = 229.26 GPU-h; with 10% cushion 252.19 ≤ 260 GPU-h. Real qualification must measure c before any freeze; sensitivity without token/historical allowances is in the JSON (r4-only c=0.199265, m=42, N=294; token-rate-only c=0.273673, m=30, N=210).

## 4. Serial admission ledger, reservation and cap need

**Concrete blocker:** the stated per-job reservation is **1.016667 GPU-h (3,660 s)**, but the conservative per-start projection is **1.559624 GPU-h (5614.6 s)**, exceeding it by 1954.6 s. A four-campaign job would hit the 3,660 s hard bound/STOP before completing. Completing a job requires raising the job charge bound to at least **5615 s = 1.559722 GPU-h** (or changing job packing). The ledger below gives both the stated-Q rows and the completion-feasible bound.

**Stated Q = 1.016667 GPU-h rows (settled before; outstanding Q; required headroom):**
- Option A (4 jobs): job 1: 0.0000 + 1.0167 = 1.0167; job 2: 1.5596 + 1.0167 = 2.5763; job 3: 3.1192 + 1.0167 = 4.1359; job 4: 4.6789 + 1.0167 = 5.6955. Last-admission headroom 5.695538 < total settled 6.238495 — not completion-feasible.
- Option B (7 jobs): job 1: 0.0000 + 1.0167 = 1.0167; job 2: 1.5596 + 1.0167 = 2.5763; job 3: 3.1192 + 1.0167 = 4.1359; job 4: 4.6789 + 1.0167 = 5.6955; job 5: 6.2385 + 1.0167 = 7.2552; job 6: 7.7981 + 1.0167 = 8.8148; job 7: 9.3577 + 1.0167 = 10.3744. Last-admission headroom 10.374410 < total settled 10.917367 — not completion-feasible.

**Completion-feasible bound (Q = 1.559722 GPU-h, 5,615 s):** Option A total settled 6.238495, last-admission headroom 6.238594; **total cap needed from now = 6.238594 GPU-h** (0.84 spent + 6.238594 = 7.078594 total; **increase over 2.0 = 5.079 GPU-h, new cap 7.079 GPU-h**). Option B total settled 10.917367, last-admission headroom 10.917465; **total cap needed from now = 10.917465 GPU-h** (0.84 spent + 10.917465 = 11.757465 total; **increase over 2.0 = 9.758 GPU-h, new cap 11.758 GPU-h**). Under the stated 1.016667 Q only, last-admission headroom is 5.695538 (A) / 10.374410 (B), but those do not cover total settled and cannot complete jobs. No borrowing from the 260 GPU-h campaign or 2 GPU-h refit caps.

## 5. Audit-CPU check (ceiling and cumulative)

Exact enforced per-fit ceiling **9.213626 s** (guards at `8be50642e`); 50 fits/start = 460.681 s unit. Production 18,200 fits at the ceiling = **46.58 CPU-h**; qualification at ceiling = 200 fits / **0.511868 CPU-h** (A) or 350 fits / **0.895769 CPU-h** (B); admission+recovery reserve (2 units) = 0.255934 CPU-h. Subtotal before any per-unit overhead: **47.347802 CPU-h** (A; margin 0.652198 CPU-h = 2,347.9 s = 6.38 s/unit over 368 units) and **47.731703 CPU-h** (B; margin 0.268297 CPU-h = 965.9 s = 2.60 s/unit over 371 units). **Margin is too thin at the ceiling**, especially Option B: any audit-unit overhead above ~2.6 s exceeds 48 CPU-h under the ceiling; Option A allows only ~6.4 s/unit. At the central 1.580525 s/fit, production is only ~7.99 CPU-h and qualification 0.088/0.154 CPU-h, so actual central use is far below cap, but the ceiling guarantee is not met for B and is thin for A; do not freeze without measuring the overhead or increasing the cap.

## 6. Next

Coordinator takes these two prices and the 3,660 s bound conflict to the author/Science; Science rules on coverage and the budget/cap choice. No GPU, launch, lease, job, branch or worktree was created; `-63` untouched and first; all pins, STOPs, attempts, limits and prior job IDs preserved.
