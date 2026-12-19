# Paper C · independent reproduction of the decomposition (-67) and reliability grid (-69) · frozen specification v1

Written by the Coordinator 01:34 CET 19 Dec 2026 from §4I (research main 66f9a4c13) and the released oracle_v3 Q2 definitions; not from Compute's scripts. Version v1; any change makes a v2 with its own digest.

## 1. Inputs (released only)

The released oracle_v3 synthetic Q2 materials on research main `66f9a4c13ce53e0a57d1a4552a00bd1eab09eb91`: `docs/r1/proposals/paperc_icml_outline_20261213/PREDICTION.md`; the released law, test profiles, cue weights, labels/formula, `lock/fits.jsonl` (128 fits), `lock.json`, `predictions.jsonl` (272,000 lines) and the released `cue_rule.decide`; their paths and SHA-256 are bound in the stage record (list from compute -67 addendum 1 `pins_hashes_add1.txt`, which Local re-hashes itself before use). No other file. In particular **Local opens none of** compute's `check_67*.py`, `design_69*.py`, `results_67*.json`, `results_69*.json`, `add1_tables.md`, `add3_tables.md` or the -67/-69 report tables before its outputs are committed.

## 2. Population and weights

37 test profiles (worlds) t, equal weight 1/37 (12 single, 24 opposing, 1 null); four budgets (1,1), (2,2), (2,3), (2,4); 17 margins m = j/192, j = −8…8; cue triple x with its released probability P_t(x) (125 triples per profile at the current law). The budget and margin weights are those of the released evaluation; Local states them from the released files before computing, and any ambiguity is a STOP to report, not a choice.

## 3. Rules (all discard on zero)

- immediate: keep iff m > 0;
- full: keep iff q_t = m + C_t > 0 (C_t the world's continuation value under the released law);
- **observable: keep iff E[q_t | x] > 0, where the expectation averages over all 37 worlds with weights ∝ (1/37)·P_t(x) (cue likelihoods), at the same budget and margin; no hidden t, profile or group enters;**
- fitted: keep iff m + Ĉ(x) > 0 with the released frozen coefficients, per seed (32) and budget; no retraining.

For a rule a, G_a = E[(1[a keeps] − 1[m > 0]) · q_t] over the weights of §2.

## 4. Quantities to output (schema `paperc_repro_v1`, exact rationals as "p/q" strings)

Per level L ∈ {none ρ=0, weak ρ=3/8, current ρ=3/4, strong ρ=1, disclosure} with per-sign probability p_k = (1 + ρ t_k)/2 (disclosure: the oracle/observable rule is given the profile; the fitted rule keeps the strong-level cues): for each rule (full, observable, fitted) and each group (all, single, opposing, null): G, B (beneficial switches), H (harmful-switch losses), M (missed gains on agreements with a suboptimal immediate rule); counts and probability mass of each switch category incl. neutral switches and cancellations (C_t = 0 cells) and ties; ratios G_obs/G_full, G_fit/G_full, G_fit/G_obs on "all" only (string "undefined" if the denominator ≤ 0); the fitted rule per seed (32 values) and its mean; checks: cells per level (314,500), total mass 1, group masses 12/37, 24/37, 1/37, 128 fit digests verified, 272,000 recommendations matching `predictions.jsonl`, identities G = B − H and G_full − G = H + M (residual as rational), H3 toy (average of world-wise maxima 7/60; maximum after pooling 0).

Derived interval for the fitted mean: mean ± t_{0.975,31}·sd/√32 over the 32 per-seed values, sd with divisor 31, t quantile to 15 significant digits; reported to 12 significant digits.

## 5. Comparison rule (frozen)

Local commits its outputs and their SHA-256 **before** any comparison. The Coordinator then compares field by field with the reference file bound in the stage record: **exact equality** for every rational and per-seed value and every count; derived intervals equal after rounding to 9 significant digits. Any substantive mismatch fails the reproduction pending reconciliation; every discrepancy, missing cell and failed attempt is kept and published. No selective exclusion, no outcome-driven retry.

## 6. Resources and STOPs

Mac CPU only (no B GPU or host, no remote job); hard cap 15 CPU-minutes for the run (measured prior use 52 s + 147 s); one attempt, one retry only if the process dies for an infrastructure reason before writing outputs; no CPU-admission rule applies (no shared host). STOP on any input hash mismatch, ambiguity of §2, cap reached, or any need to open a file outside §1. Evidence: code, command, environment, outputs, logs, comparison report, kept in `reports/` on `coord/local` and published to research main after the single result verdict.
