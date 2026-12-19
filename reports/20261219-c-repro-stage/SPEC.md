# Paper C · independent reproduction of the decomposition (-67) and reliability grid (-69) · frozen specification v2

Written by the Coordinator 01:34 CET 19 Dec 2026 from §4I (research main 66f9a4c13) and the released oracle_v3 Q2 definitions; not from Compute's scripts. Version v2 (supersedes v1 cb5d85fd…; changes listed in §7); any change makes a v3 with its own digest.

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

## 7. Changes in v2 (01:48 CET 19 Dec, answering Local -73 part 1 questions and Compute -69 addendum 4)

1. **Weights (§2) fixed:** profiles 1/37; the four budgets 1/4 each; the 17 margins 1/17 each; cue triple weight P_t(x) = ∏_k C(4, r_k) p_k^r_k (1 − p_k)^(4 − r_k) with p_k = (1 + ρ t_k)/2, as in `PREDICTION.md` and the released README.
2. **Disclosure (§4):** the Bayes observable rule's information set includes the profile, so at disclosure it equals the full rule (G_obs = G_full); the fitted learner has no profile input and keeps the strong-level (ρ = 1) cues. ("Disclosure gives only the oracle the profile": the oracle is the Bayes rule, not the learner.)
3. **Fields compared (§4, §5):** for every level, rule and group: G, B, H, M; counts and masses of agreements, switches, beneficial, harmful and neutral switches, missed gains, immediate ties (m = 0), terminal ties (q_t = 0) and cancellation cells (C_t = 0, with their switches); identities; ratios on "all"; the fitted rule **per seed (32) for every group** (G, B, H, M and integer counts) and the 32-seed means; derived interval for the fitted mean of G on every group; input checks; H3 check values (7/60 and 0) only.
4. **Reference completeness:** the reference file must hold every field of item 3. Fields missing from the existing Compute results are computed by Compute with its own code **before** Local's run and frozen with a new digest (reference v2).
5. **Key map:** Local's output schema (keys, no values) and Compute's reference schema are mapped field by field in `KEY_MAP.json`, written by the Coordinator and frozen in the stage record; an unmapped field fails the comparison.
