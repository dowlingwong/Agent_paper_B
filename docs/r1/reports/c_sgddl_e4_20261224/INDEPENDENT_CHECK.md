# Independent check of revision 3, and what changed since

An independent reader checked revision 3 against the five items of the first ruling. Its verdicts and its recomputation follow in full. Its eleven repairs were put into the request word for word and are listed by title only.

Revision 5 answers the three items of the second ruling. **These last changes have not had an independent check.** The trusted session wrote them and computed their numbers with a program: the highest admissible rate 0.7031 CPU-s per unit, the start gate 0.6891, the total 3.6415 CPU-h, and the smallest slack n·U(k, n) − 1 − k over all k ≤ n − 2, which is 0.8834 for n = 128 and 0.8835 for n = 192. The figures of the check on the CPU gates (0.733, 0.734, 3.4915) refer to the earlier accounting and are superseded.

## 1. Verdict on the five ruling items

1. **CLOSED** — §3 (reconciliation table), §2 (seed rule and collision rule), §4 (bindings table; Order of events step 1: *"Then the **design and prediction digest** is published, before the lease and before any validation computation, engineering included... It does not replace the later records: the fitted freeze (step 6), the H2 prediction lock (step 8) and the H1 decisions (step 10)."*), §9 (Before launch item 3). Minor internal defects in §2 (engineering seeds in collision order and total count) and §10 (roster timing listed as `before D1`) are repaired below.
2. **CLOSED** — §3 (Failed development branches; Kev trigger: *"A complete D3 root enters the regression at c only if its no-call path finished epoch c without failure"*, *"V_9 = 0 if epoch 9 was not reached, and V_6 = V_9 = 0 if epoch 6 was not reached"*, *"Losses of D3 arms are capped one by one, **before** any subtraction"*, *"An immediate target observed before a later divergence is kept"*), §4 step 8 (*"The lock file has exactly 192 entries, one per slot: READY..., EMPTY..., or MISSING..."*), §8 (Divergence: *"A prefix failure is closed at once... The root then counts as **completed and empty**."*; Missing roots: 18/36 minimums and *"Stratum without observation"*). Minor internal contradictions on all-empty strata and `"reached"` wording are repaired below.
3. **CLOSED** — §8 (Reservation and claim: *"The runner writes it **before** the first branch epoch in D1, D2 and H2, and **before** epoch 4 in D3 and H1... From that moment the root is exposed, even if a kill comes before the first training step or the first output."*; Proof of no exposure; Continuation rules 3–4), §9 (`kill_before_exposure_record`, `kill_during_exposure_record`, `kill_after_exposure_before_first_step`, `kill_after_first_step_before_first_output`, `kill_at_prefix_failure`, `kill_in_second_attempt`, fingerprint/reconciliation test, `h1_decision_invariance`). An ordering gap between the H1 epoch-3 decision and exposure record, plus §8 STOP/continuation-gate defects, are repaired below.
4. **CLOSED** — §5 (Reading rule: *"**Only the line reached by the sensitivity interval may be stated as a conclusion.**"*; Sensitivity calculation for differential failures; Raw and failure-assigned endpoints are reported apart), §8 (Reported in every case).
5. **CLOSED** — §7 (Balances before the first charge; Accounting rule: *"The PLAN entry records both balances and this rule before the first charge. Without that entry nothing starts, tests included."*; Cumulative enforcement through scoring; *"**Units are counted as run, not as planned.**"*; CPU admission; Other limits: *"PLAN is frozen first. E4 admission is then refused if D.3c has **either** an ACCEPT **or** a PLAN row under the pilot's rule."*), §9 (D.3c, scoring-after-release, and started-epoch tests). Minor internal defects on the `3.492` table entry, engineering rate denominator, and CPU restoration gate omission are repaired below.

---

## 2. Recomputations (counts, budgets, units, and §5 sensitivity)

### Root, seed, and path counts (§2)
- **Roots:** D1 (144) + D2 (144) + D3 (96) + H2 (192) + H1 (128) = **704** study roots (336 ending at epoch 10; 368 ending at epoch 12), plus **2** engineering roots (IDs 900–901). All ID and reserve blocks match their stated sizes and are disjoint.
- **D2 path values:** 48 roots at c=6 (1 step) + 48 roots at c=9 (2 steps) = **144**.
- **Seed values:** 336 × 11 + 368 × 13 = 3,696 + 4,784 = **8,480** study init/order values + **144** path values = **8,624** study values; plus 2 × 13 = **26** engineering values = **8,650** total (**defect 1b**: text says *"8,624 in all"* after stating engineering adds 26). Expected 32-bit matches against 8,021,776 records: 8,650 × 8,021,776 / 2^32 = **16.15** (~16).

### Cost, units, and CPU/GPU gates (§7)
- **Pilot rate:** 0.241779555 / (64 × 20) = **0.00018889028 GPU-h/unit** = **0.680005 s/unit** (matches 0.000188890 and 0.680 s).
- **Units per root:** epoch-10 fork (24, 20, 16; mean **20**); epoch-12 fork (30, 24, 18; mean **24**); 4 arms (12+9+6+3 = **30**); engineering per root (60+15+30+15 = **120**, 2 roots = **240**).
- **Totals:** Dev = 2,880 + 3,456 + 2,880 = **9,216**; Held-out = 3,840 + 3,840 = **7,680**; Study = **16,896**; With engineering = **17,136**.
- **Cost table:**
  - GPU-h: 17,136 × 0.00018889028 + 0.2500 = **3.48682 → 3.4868** (cap 5.5). Exact.
  - CPU-h: 16,896 × 0.00018889028 + 0.3000 = **3.49149 → 3.4915** (cap 4.0). Exact.
- **CPU H2 gate & rate table:**
  - Exact threshold: (3.60 × 3600) / (9,216 + 1.10 × 7,680) = 12,960 / 17,664 = **0.733696 CPU-s/unit** → `0.733` passes (`1.7235 ≥ 1.7201`), `0.734` fails (`1.7210 < 1.7225`). Headroom above 0.700 start gate: 0.733696 / 0.700 − 1 = **+4.8%**.
  - `0.680` row: Remaining = 3.60 − 2.56×0.680 = **1.8592 → 1.859**; Required = 2.34667×0.680 = **1.5957 → 1.596**; Full run = 0.30 + 4.69333×0.680 = **3.49147 → 3.491** (even at 0.680005 s/unit: `3.49149 → 3.491`; **defect 6**: table prints `3.492`).
  - `0.700` row: `1.808`, `1.643`, `3.585`. Exact.
  - `0.733` row: `1.724`, `1.720`, `3.740`. Exact.
  - `0.745` row: `1.693`, `1.748`, fails. Exact.
- **GPU clock & storage:**
  - Watchdog 18,030 s = **5.00833 GPU-h**, leaving **0.49167 → 0.4917** under 5.5.
  - Held-out GPU at pilot rate: 1.10 × 7,680 × 0.680005 = **5,744.7 → 5,745 s**.
  - Max GPU rate before staging: (18,000 − 900) / (240 + 9,216 + 8,448) = 17,100 / 17,904 = **0.95509 → 0.955 s/unit** (**1.40×** pilot).
  - Runbook comparison: 192 × 52 × 0.00018889028 = **1.886 → 1.89 GPU-h**.
  - Storage scaling: (480 + 3×224) / 64 × 181.75 MB = 18 × 181.75 = **3,271.5 MB ≈ 3.3 GB**.

### §5 primary analysis, precision, and sensitivity calculation
- **Minimum effects:** Q2 = 1.003248674 − 0.974701974 = **0.028546700**; Q1 = 0.028546700 / 3 = **0.009515567**; 2×Q2 dilution = **0.05709 → 0.0571**.
- **Precision (t approximation, 97.5% two-sided):**
  - Q2 (n=192, df=191, t_{0.9875}=2.2591, t_{0.80}=0.8435): half-width = **0.1630 σ**; max σ for hw ≤ min effect = **0.1751 → 0.175**; max σ for 80% lower bound > 0 = **0.1275 → 0.127**; line-2 chance at true 0 = 2(0.80)−1 = **60%**.
  - Q1 (n=128, df=127, t_{0.9875}=2.2683, t_{0.80}=0.8445): half-width = **0.2005 σ**; max σ for hw ≤ min effect = **0.04746 → 0.047**; max σ for 80% lower bound > 0 = **0.03458 → 0.035**.
  - Pilot switch share 37/64 = **57.8%**, 95% Wilson = **[45.6%, 69.1%]**. Pilot 0/64 one-sided 95% upper bound = 1 − 0.05^(1/64) = **4.57% → 4.6%**.
- **Sensitivity calculation** (`ln(1/0.00625) = ln(160) = 5.075173815`):
  - **Q2 (n=192):** U(0, 192) = 1 − exp(−5.075173815/192) = **0.02608690 → 0.026087**; 20·U = **0.521738 → 0.5217**; at +0.040: **[−0.4817, 0.5617]**; L° for line 1 = 0.0285467 + 0.5217380 = **0.550285 → 0.5503**. All exact.
  - **Q1 (n=128):** U(0, 128) = 1 − exp(−5.075173815/128) = **0.03887403 → 0.038874**; 20·U = **0.777481 → 0.7775**; at +0.020: **[−0.7575, 0.7975]**; L° for line 1 = 0.0095156 + 0.7774806 = **0.786996 → 0.7870**. All exact.
  - **Science case:** 0.998 × (+0.020) + 0.002 × (−19) = 0.01996 − 0.03800 = **−0.01804**. Exact.
  - **D3 eligibility test (§9):** ln(10) = 2.302585; G_3 = 2.302585 − 0.9 = **1.402585**; G_6 = 2.302585 − 1.0 = **1.302585**; V_9 = **0**. Exact.

## 3. Repairs, all applied

- Defect 1 — §2 Collision rule omits `e4_eng`, and seed total omits the 26 engineering values
- Defect 2 — §10 roster timing contradicts §2 and §4 step 1
- Defect 3 — §3 D3 eligibility wording (`reached` vs `finished without failure`)
- Defect 4 — §7 rate table rounds `3.49147` / `3.49149` to `3.492` instead of `3.491`
- Defect 5 — §7 engineering unit counting conflicts with engineering rate denominator
- Defect 6 — §7 CPU admission omits the pre-lease CPU restoration gate
- Defect 7 — §8 H1/D3 exposure order relative to the epoch-3 decision is unspecified
- Defect 8 — §8 Continuation rules 1 and 6 contradict §7 gates and fail before the freeze or first completed epoch
- Defect 9 — §8 Held-out confirmatory rule contradicts §8 Stratum without observation
- Defect 10 — §8 STOP rule literally triggers on prefix and ungoverned held-out epochs
- Defect 11 — §9 test row contradicts §4 on H1 recommendations

## 4. What only a measurement, bound-artifact inspection, or code test can show

- Whether `torch.manual_seed` narrows 63-bit seeds to 32 bits (§9 seed test).
- Actual roster seed values, skipped IDs, reserve-block sufficiency, and both-width disjointness against the pilot, registries, and LeadingOnes ledger `530546d9…`.
- Whether unquoted parts of `DACBENCH_DEFINITIONS_20261215.md` (`312625b3…`) define L1/L2 differently, whether `scientific_epoch` already logs validation accuracy, and the exact numerical pins in `TRAIN_MD5`.
- Whether `restore_e4` matches uninterrupted traces (disk and memory, all three actions, sibling state untouched) at all six `(checkpoint, last_epoch)` pairs on CPU (§9) and at checkpoints 3, 5, 6, 7, 9 on the RTX 4090 (§7 engineering run).
- Whether TASL-7's bound environment provides a working public-key encryption tool and whether the E4 implementation, wrapper, and verifier pass all §9 unit/kill/invariance/blindness/D.3c/limit tests and the matched full suite with zero new `FAILED`/`ERROR` IDs.
- Measured CPU-h of the pre-lease suites, synthetic run, and CPU restoration gate, plus the exact E1 CPU-h already charged against the E1–E6 row.
- Actual CPU-s and GPU-s per epoch unit, actual engineering units, staging/fit/publication duration (≤ 900 s), peak host RAM (≤ 8 GiB), peak GPU memory (≤ 2 GiB), and disk usage (≤ 12 GiB free) on TASL-7.
- Live D.3c admission state (ACCEPT/PLAN status and evidence freshness) and GPU UUID binding at admission.
- Empirical paired-difference SDs (σ), policy agreement rates, divergence counts, and effect sizes in D1–D3 and H2/H1.
