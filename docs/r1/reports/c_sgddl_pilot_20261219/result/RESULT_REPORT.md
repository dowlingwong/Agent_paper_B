# C SGD-DL development pilot · Coordinator independent recomputation and result report · 08:01 CET 19 Dec 2026

**Stage:** PLAN R1-C-SGDDL-PILOT (Science ACCEPT `20261219-c-sgddl-pilot-stage-r6`).
**Run:** `pbc-20261219-77-pilot-01` on TASL-7 (Compute `coord/compute` d809d1c33). One invocation; wrapper COMPLETE; verifier `classification_ok`, with 64/64 roots complete and eligible, 0 empty, 0 interrupted and 0 unstarted. No retry, resume or replacement.

## 1 · Independent recomputation: all 52 fields match exactly

- **Inputs.** A verified copy of the raw traces (Compute -77 addendum 14, `coord/compute` 168073251). The Coordinator checked the copy independently: **1,667 of 1,667 files match** the published `trace_manifest.json` (`45779960…`), with **0 mismatches**. The 64 `checkpoint.pt` binaries were excluded; the verifier had already checked their digests.
- **Script.** `recompute.py` (this directory) reads only the raw epoch trace files (`prefix-k.json`, `action-a/epoch-e.json`) and the verifier classification. It does **not** import `sgd_dl_pilot`. It re-derives:
  - the v1.1 scores: failure at epoch ≤ 6 scores 20 at epoch 6, and any failure scores 20 at the terminal epoch;
  - z, as the prefix epoch-5 validation loss, standardised by the population SD;
  - the nine-column design and its rank;
  - divergences, support, best rates and switches.
- **Result.**
  - Every frozen field was compared with the in-process `summary.json`: 38 in Class A, 9 in Class B, 5 constants. **52 of 52 match exactly** (`all_exact: true`); no key is uncovered and none is extra.
  - Per-root epoch-time sums from the traces equal `per_root_timings`.
- **Lease reconciliation.**
  - Root elapsed time totals 862.104288 s, against 870.406399711 s held on the lease (whole-lease charge **0.241779555 GPU-h**). The residual of **8.302 s** is deployment verification, CIFAR staging (0.64 s), wrapper start and close, and lock release.
  - C §4E has used 0.2597 of 2.25 GPU-h.

## 2 · Outcomes: Class A, feasibility (every outcome reported)

- **Eligibility.** 64 of 64 roots are eligible (32 per prefix). There are 0 empty roots and 0 failed roots.
- **Divergences.** **0 branch failures and 0 divergences under any v1.1 trigger.** The prefix × rate × epoch divergence table is empty.
- **Support.** 64 per action for each of the three rates (0.001, 0.01, 0.05), with 32 per prefix.
- **Design.** 192 rows, nine columns, **rank 9 (full)**. Each prefix has ≥ 18 eligible roots, so `model_fit_eligible = true`. This is a **feasibility indicator only; no model was fitted.**
- **z.** Mean 1.333278924736, population SD 0.288842345628.

## 3 · Class B: empirical development diagnostics

*Label: empirical development diagnostics. No fitting and no held-out evaluation. These are **not prospective recommendations**, and no state-benefit claim is made.*

**Mean validation loss by action rate**, over the 64 roots. No branch failed, so the scored and raw values are identical.

| Rate | Epoch 6 | Terminal (epoch 10) |
|---|---:|---:|
| 0.001 | 1.266398218206 | 1.003248674069 |
| 0.01 | 1.186678905205 | 0.974701974025 |
| 0.05 | 1.349593320788 | 1.065335948981 |

**Best rate per root, by prefix:**
- epoch 6: {"0.001": {"0.001": 0, "0.01": 28, "0.05": 4}, "0.01": {"0.001": 27, "0.01": 5, "0.05": 0}};
- terminal: {"0.001": {"0.001": 0, "0.01": 31, "0.05": 1}, "0.01": {"0.001": 0, "0.01": 1, "0.05": 31}}.

**Switches between epoch 6 and the terminal epoch:** 37 of 64, by direction {"0.001->0.01": 1, "0.001->0.05": 26, "0.01->0.05": 6, "0.05->0.01": 4}. The empirical recommendation varies within each prefix: {"0.001": true, "0.01": true}.

## 4 · Limits

- **Scope.** Development feasibility only, under exactly the frozen fields. There was no fitting, no held-out evaluation and no access to the official test set.
- **Wording.** The diagnostics in §3 must not be read as a policy or as a benefit of state.
- **Next.** The single Science result verdict comes before any Writer interpretation.
