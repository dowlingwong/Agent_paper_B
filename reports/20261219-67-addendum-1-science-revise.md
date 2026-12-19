# compute/20261219-67 addendum 1 — Science REVISE: tie rule, provenance, loss accounting, H3 (tier 1, post hoc development)

for: coordinator / science · 19 Dec 2026 · revision of the post hoc development calculation; no manuscript use until a prospective evidence stage

## Task, base and next action

- **Task ID.** `compute/20261219-67` addendum 1 (Science REVISE, case
  `20261219-c-decomposition-67-reading`), card
  `tasks/compute/20261219-67-paperc-net-gain-decomposition-check.md` from fetched
  `origin/coord/coordinator` **`d0861db58258c538de21434dcaf65018ff2e0897`** (read again at
  delivery; compute order changed only by the addendum). Ruling
  `reports/20261219-c-decomposition-reading/SCIENCE_RULING.md` at coordinator commit
  **`d71b1d31ec8fd5e7d2858c108eabd168c9bad463`**; request/runbook excerpt at coordinator
  **`351efcf8fe2b09027c4ffa5cbb426648109c57df`**. Research main fetched at
  **`66f9a4c13ce53e0a57d1a4552a00bd1eab09eb91`** (oracle_v3 code/data bytes identical to
  the previous `36bf9ed9e` and `e07616cd1` pins; verified by Git diff and SHA-256 below).
  Clarified §4I definition of M used exactly:
  `M = E[1{a=b}([q_t]_+ - b q_t)]`.
- **Pause and holder checked first and again before delivery.** Owner pause marker
  `/Users/wongdowling/Documents/agent_paper_B/.work-edits/paperbc-flow/PAUSED` absent;
  `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched
  `origin/coord/coordinator:COORDINATOR` names the same Claude Code session; `STATE.md`
  RUNNING under the 16 Dec owner restart. No pause or holder blocker.
- **Next action stated before work.** On Mac CPU only: fix tie wording/rule (discard on zero
  for all four rules) and recompute; reconcile every source pin; verify all 272,000 frozen
  recommendations against the released fits; report weighted coverage; compute exact loss
  accounting B/H/M, cancellations, neutral switches overall and by group; verify
  `G = B - H` and `G_full - G = H + M`; make H3 explicit; report ratios on the mixture.
  No B GPU/CPU, no host session, no remote job, no new collection, no canonical edit.
- **Next after this report.** `-68` addendum 2/3 feasibility rows (coverage only), then
  `-69` addenda 1–3 design + measured small pilot on the §4I grid; `-63` always first.

## Result (five lines)

- **Tie rule corrected and recomputed; no value changes.** All four rules discard on zero:
  immediate keep iff `m>0`, full iff `q_t=m+C_t>0`, observable iff `m+E[C|t,x]>0`, fitted iff
  `m+hat>0`. The -67 report's phrase "strict keep on ties" was wrong prose; -67's code already
  discarded on zero. Recomputed values are unchanged (`values_changed_vs_67 = []`):
  `G_full=3203/2173824`, `G_obs=20011125840115/88523880175501312`,
  `G_fit=6502224085285295/50989754981088755712`; residual `0/1`.
- **Provenance complete.** At main `66f9a4c13ce53e0a57d1a4552a00bd1eab09eb91`: 13 source
  files hashed (below); all 128 fit digests verified; **all 272,000 frozen recommendation
  lines** verified against the released fits with **0 mismatches**; `lock.json` matches
  `sha256(predictions.jsonl) = 24b73344…` and count 272,000; test weights equal the released
  law for all 37 profiles (sum 1 each); weighted coverage = 37 profiles × 4 budgets × 17
  margins × 125 probability-weighted cues = 314,500 cells; **total probability mass = 1**
  (group masses 1, 12/37, 24/37, 1/37); no missing/extra cell.
- **Loss accounting verifies exactly.** For every rule (full, observable, fitted) and every
  group (all, single, opposing, null), `G = B - H` and `G_full - G = H + M` residuals are
  exactly `0/1`; category probability masses sum exactly to the group mass. Overall:
  observable `B=0.000471937`, `H=0.000245883`, `M=0.00100150`, `G=0.000226053`;
  fitted `B=0.000614260`, `H=0.000486740`, `M=0.000859180`, `G=0.000127520`.
  Counts, probability mass, neutral switches, other agreements, cancellations (`C=0` worlds)
  and tie counts are in the tables below and in `results_67_add1.json`.
- **Ratios (mixture only, per clarified §4I).** `G_obs/G_full = 540300397683105/3521735743766528 =
  15.3419%`; `G_fit/G_full = 19506672255855885/225391087601057792 = 8.6546%`;
  `G_fit/G_obs = 1300444817057059/2305281696781248 = 56.4115%` (only this last is recovery of
  observable headroom). No group ratio is asserted on the mixture-locked action; the null
  denominator is zero and group values are not group ceilings (single locked-action
  `G_obs < G_fit` remains as reported; see §4I).
- **H3 explicit.** World-wise maxima averaged: e0 full average `1/10`, e1 full average `2/15`,
  average `(1/10+2/15)/2 = 7/60`. Maximizing after pooling gives `0`: pooled mean
  `C=(-1/2+3/10)/2=-1/10`; observable keeps iff `m-1/10>0`, same as immediate on all three
  margins (`-1/5,0,1/5`). Both shown in evidence. This remains a post hoc development
  calculation; manuscript use waits for a prospective C evidence stage with independent
  reproduction alongside -69.

## 1. Tie handling and what changed

Immediate, full, observable and fitted all use **discard on zero**. Tie counts (probability
mass and raw cell counts; raw cells count 37×4×125 cue cells times margins before weighting):

- Immediate ties `m=0`: mass `1/17 = 0.0588235` overall, raw count `18,500`; by group:
  single `12/629`, opposing `24/629`, null `1/629`.
- Terminal ties `q=m+C=0` (same across rules because `q` does not depend on rule):
  mass `23/629 = 0.036566` overall, raw count `11,500`; single `7/629`, opposing `15/629`,
  null `1/629`.
- Values changed relative to -67: **none**. -67's equations and code already used strict
  positivity; the report's "strict keep on ties" wording contradicted them. This corrected
  wording and explicit tie verification replace that sentence.

## 2. Provenance and released-record verification

All files below were fetched from `origin/main` commit
`66f9a4c13ce53e0a57d1a4552a00bd1eab09eb91`; oracle_v3 code/data and PREDICTION/ORACLE bytes
are identical to `36bf9ed9e` and `e07616cd1` (Git diff empty for these paths).

| Path | SHA-256 |
|---|---|
| `docs/r1/proposals/paperc_icml_outline_20261213/ORACLE.md` | `75438c8b28f9088a0717b77ca9cad190a9f99498d960d6027c966b84a4ffd7f6` |
| `docs/r1/proposals/paperc_icml_outline_20261213/PREDICTION.md` | `9a2441feab8bf0f0ea7fc1a875e05f247389961a71d50e7ff102f62046fec6a3` |
| `paperC/docs/oracle_v3_manifest.json` | `763d70fb5e27a0aa8dc4c1b1c191368ed4a1a25f09c0a7824a5cf8be891ab00b` |
| `paperC/docs/reports/oracle_v3/lock/fits.jsonl` | `c126d6ee8c35cc9d8955e566de8923fb3547d440bbc701262218614f327d2732` |
| `paperC/docs/reports/oracle_v3/lock/lock.json` | `1536b030000faa0df4363aa9d7765cbb001b7d92d285bb65870d6f13f662d8c2` |
| `paperC/docs/reports/oracle_v3/lock/predictions.jsonl` | `24b73344d68c97b08d9dd9f7bd76b91382318943b4b59f98552f35c474468169` |
| `paperC/docs/reports/oracle_v3/score/test.json` | `723a4730f994b286e9f0926528fe85896ed322ca361564d801ef899767126db3` |
| `paperC/docs/reports/oracle_v3/score/verdict.json` | `dc88691050d8c18c0e0c7b8abb1dd00e8ebad3674bf0d027506d8f7988608581` |
| `paperC/src/paperc/esyn/cue_rule.py` | `ab219669c9c54a5672ac3e539b21fef40bbbef065545b1cad2efa2a41b3111de` |
| `paperC/src/paperc/esyn/cue_summary.py` | `0a44d4d52411febab2e69945a79e43b38c04b66d64356059c336dd094dccbbac` |
| `paperC/src/paperc/esyn/cue_worlds.py` | `114160be8bbca58c46facb2ae071003ccb34b02ffbe97afb38bd179accc14e05` |
| `paperC/src/paperc/esyn/oracle_exact.py` | `257844c03744706b2f339f23cff807a1f09165f10043b0d8dcd01df641fb23da` |
| `paperC/src/paperc/esyn/oracle_prices.py` | `eab2dd6ec5348724720985fafda776f80c10961fc467016df70d78ba16ae1d23` |

**Prediction verification.** 128 fits (`32 seeds × 4 budgets`) each verified against its
`sha256(encode(beta))` digest; 272,000 frozen recommendation lines verified one by one against
`cue_rule.decide` with the fitted coefficients: expected 272,000, verified 272,000,
mismatches 0. `lock.json = {"count":272000,"sha256":"24b73344d68c97b08d9dd9f7bd76b91382318943b4b59f98552f35c474468169"}`
matches the file. Released `score/verdict.json` group means equal `G_fit` exactly (difference 0
for all four groups).

**Weighted coverage.** 37 profiles × 4 budgets × 17 margins × 125 cue triples = 314,500 raw
cells; each profile's cue weights match the released distribution and sum to 1; total
probability mass over all cells (with profile mass 1/37, budget 1/4, margin 1/17) is exactly
`1/1`. Group probability masses are `all=1`, `single=12/37`, `opposing=24/37`, `null=1/37`.
Every cell appears exactly once; no missing or extra profile/budget/margin/cue.

## 3. Values and ratios (discard on zero)

| Quantity | Exact | Decimal |
|---|---:|---:|
| `G_full` | `3203/2173824` | 0.00147344035 |
| `G_obs` | `20011125840115/88523880175501312` | 0.00022605342 |
| `G_fit` | `6502224085285295/50989754981088755712` | 0.000127520207 |
| `G_full - G_obs` (information gap) | `2981435346083423/2390144764738535424` | 0.00124738693 |
| `G_obs - G_fit` (policy gap) | `5024184398620945/50989754981088755712` | 9.85332132e-05 |
| residual `G_fit - (G_full - gap_info - gap_policy)` | `0/1` | 0 |
| `G_obs/G_full` | `540300397683105/3521735743766528` | 0.153418779 (15.3419%) |
| `G_fit/G_full` | `19506672255855885/225391087601057792` | 0.0865458899 (8.6546%) |
| `G_fit/G_obs` | `1300444817057059/2305281696781248` | 0.564115361 (56.4115%) |

Group values (same locked mixture actions; **not** group ceilings; ratios not asserted on
subgroups per clarified §4I; null has zero full denominator and negative observable value):

| Group | `G_full` | `G_obs` | `G_fit` | `G_full-G_obs` | `G_obs-G_fit` |
|---|---:|---:|---:|---:|---:|
| all | 0.00147344035 | 0.00022605342 | 0.000127520207 | 0.00124738693 | 9.85332132e-05 |
| single | 0.00225098720 | 0.000441372970 | 0.000442087975 | 0.00180961423 | -7.15004564e-07 |
| opposing | 0.00114606028 | 0.000135332851 | -5.13721334e-06 | 0.00101072742 | 0.000140470064 |
| null | 0 | -0.000180487539 | -0.000463514936 | 0.000180487539 | 0.000283027396 |

## Loss accounting (per-decision averages and weighted mass)

### full

| Group | G | B | H | M | G_full | G_full-G | H+M | G=B-H residual | G_full-G=H+M residual |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 0.00147344 | 0.00147344 | 0 | 0 | 0.00147344 | 0 | 0 | 0 | 0 |
| single | 0.00225099 | 0.00225099 | 0 | 0 | 0.00225099 | 0 | 0 | 0 | 0 |
| opposing | 0.00114606 | 0.00114606 | 0 | 0 | 0.00114606 | 0 | 0 | 0 | 0 |
| null | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| Group | B cnt | B mass | H cnt | H mass | M cnt | M mass | neutral cnt | neutral mass | other agree cnt | other agree mass |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 40750 | 0.129571 | 0 | 0 | 0 | 0 | 3250 | 0.0103339 | 270500 | 0.860095 |
| single | 17750 | 0.0564388 | 0 | 0 | 0 | 0 | 1500 | 0.00476948 | 82750 | 0.263116 |
| opposing | 23000 | 0.073132 | 0 | 0 | 0 | 0 | 1750 | 0.00556439 | 179250 | 0.569952 |
| null | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8500 | 0.027027 |

### observable

| Group | G | B | H | M | G_full | G_full-G | H+M | G=B-H residual | G_full-G=H+M residual |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 0.000226053 | 0.000471937 | 0.000245883 | 0.0010015 | 0.00147344 | 0.00124739 | 0.00124739 | 0 | 0 |
| single | 0.000441373 | 0.00070266 | 0.000261287 | 0.00154833 | 0.00225099 | 0.00180961 | 0.00180961 | 0 | 0 |
| opposing | 0.000135333 | 0.000376239 | 0.000240906 | 0.000769821 | 0.00114606 | 0.00101073 | 0.00101073 | 0 | 0 |
| null | -0.000180488 | 0 | 0.000180488 | 0 | 0 | 0.000180488 | 0.000180488 | 0 | 0 |

| Group | B cnt | B mass | H cnt | H mass | M cnt | M mass | neutral cnt | neutral mass | other agree cnt | other agree mass |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 7470 | 0.0294597 | 13044 | 0.0202644 | 33280 | 0.100111 | 2500 | 0.00715781 | 258206 | 0.843007 |
| single | 3018 | 0.0126171 | 4002 | 0.00550078 | 14732 | 0.0438217 | 444 | 0.00120568 | 79804 | 0.261179 |
| opposing | 4452 | 0.0168426 | 8652 | 0.0139792 | 18548 | 0.0562894 | 1824 | 0.00527832 | 170524 | 0.556259 |
| null | 0 | 0 | 390 | 0.000784433 | 0 | 0 | 232 | 0.000673813 | 7878 | 0.0255688 |

### fitted

| Group | G | B | H | M | G_full | G_full-G | H+M | G=B-H residual | G_full-G=H+M residual |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 0.00012752 | 0.00061426 | 0.00048674 | 0.00085918 | 0.00147344 | 0.00134592 | 0.00134592 | 0 | 0 |
| single | 0.000442088 | 0.000941477 | 0.000499389 | 0.00130951 | 0.00225099 | 0.0018089 | 0.0018089 | 0 | 0 |
| opposing | -5.13721e-06 | 0.000476246 | 0.000481383 | 0.000669815 | 0.00114606 | 0.0011512 | 0.0011512 | 0 | 0 |
| null | -0.000463515 | 0 | 0.000463515 | 0 | 0 | 0.000463515 | 0.000463515 | 0 | 0 |

| Group | B cnt | B mass | H cnt | H mass | M cnt | M mass | neutral cnt | neutral mass | other agree cnt | other agree mass |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 10757.6 | 0.0414016 | 23894.8 | 0.0366723 | 29992.4 | 0.0881692 | 3131.56 | 0.00923249 | 246724 | 0.824524 |
| single | 4369.19 | 0.0180504 | 7237.5 | 0.0100291 | 13380.8 | 0.0383884 | 647.562 | 0.00188166 | 76364.9 | 0.255975 |
| opposing | 6388.38 | 0.0233512 | 15884.1 | 0.0251004 | 16611.6 | 0.0497808 | 2236 | 0.00659784 | 162880 | 0.543818 |
| null | 0 | 0 | 773.188 | 0.00154277 | 0 | 0 | 248 | 0.000752993 | 7478.81 | 0.0247313 |

## Cancellation (C=0) worlds

- full: switch_mass=0, B_mass=0, H_mass=0, neutral_mass=0, M_mass=0, G=0, H=0
- observable: switch_mass=0.014553, B_mass=0, H_mass=0.007885, neutral_mass=0.00666799, M_mass=0, G=-4.81453e-05, H=4.81453e-05
- fitted: switch_mass=0.0229404, B_mass=0, H_mass=0.0152541, neutral_mass=0.00768626, M_mass=0, G=-0.000122218, H=0.000122218

## Ties

- full: all: immediate_mass=0.0588235 raw_count=18500, terminal_mass=0.036566 raw_count=11500; single: immediate_mass=0.0190779 raw_count=6000, terminal_mass=0.0111288 raw_count=3500; opposing: immediate_mass=0.0381558 raw_count=12000, terminal_mass=0.0238474 raw_count=7500; null: immediate_mass=0.00158983 raw_count=500, terminal_mass=0.00158983 raw_count=500
- observable: all: immediate_mass=0.0588235 raw_count=18500, terminal_mass=0.036566 raw_count=11500; single: immediate_mass=0.0190779 raw_count=6000, terminal_mass=0.0111288 raw_count=3500; opposing: immediate_mass=0.0381558 raw_count=12000, terminal_mass=0.0238474 raw_count=7500; null: immediate_mass=0.00158983 raw_count=500, terminal_mass=0.00158983 raw_count=500
- fitted: all: immediate_mass=0.0588235 raw_count=18500, terminal_mass=0.036566 raw_count=11500; single: immediate_mass=0.0190779 raw_count=6000, terminal_mass=0.0111288 raw_count=3500; opposing: immediate_mass=0.0381558 raw_count=12000, terminal_mass=0.0238474 raw_count=7500; null: immediate_mass=0.00158983 raw_count=500, terminal_mass=0.00158983 raw_count=500

## Ratios (mixture only per clarified §4I)

- G_obs/G_full = 540300397683105/3521735743766528 (15.3419%)
- G_fit/G_full = 19506672255855885/225391087601057792 (8.6546%)
- G_fit/G_obs = 1300444817057059/2305281696781248 (56.4115%)

## 4. Interpretive notes and limits

- **B, H, M definitions.** For binary decision `b=1[m>0]` and rule action `a`, `z=(a-b)q_t`:
  `B=E[z_+]` (beneficial switches), `H=E[(-z)_+]` (harmful-switch losses), and
  `M=E[1{a=b}([q_t]_+ - b q_t)]` (missed gains on agreements with a suboptimal immediate
  rule). `neutral` is a switch with `z=0` (including terminal tie `q=0`); `other agreement`
  is an agreement where the immediate rule is already optimal. `G=B-H` and
  `G_full-G=H+M` hold with exact residual `0/1` for all rules/groups; weighted category
  masses sum to group mass.
- **Cancellations (`C=0` worlds).** 40 of 148 profile-budget cells have zero continuation
  effect and zero full-info switch: 4 null, 32 opposing (exact cancellation/priced-out), 4
  single (priced-out channel); observable switches cost `H_mass=0.007885`, neutral
  `0.00666799`; fitted switches cost `H_mass=0.0152541`, neutral `0.00768626`; no beneficial
  switches or misses occur there. Full-info has no switches.
- **Fitted counts.** Fitted counts are means over the same 32 released training samples
  (fractional where averaged); probability masses are averaged over those 32 samples.
  No new seeds, no refitting, no Monte Carlo interval; exact finite-law expectations.
- **Group caveat preserved.** On single-channel profiles the locked mixture observable
  action gives `G_obs=0.000441373 < G_fit=0.000442088` (policy gap `-7.15005e-07`); this is
  not a group upper bound. The released failed joint test, all group intervals and null harm
  are preserved; no wording changes to the manuscript; Writer -25 waits for prospective
  evidence.
- **H3 detail.** e0 per-margin full gains `0,0,3/10` (avg `1/10`); e1 `1/10,3/10,0` (avg
  `2/15`); average of world-wise maxima `7/60`. Pooled `C=-1/10`, observable keep iff
  `m-1/10>0`; at margins `-1/5,0,1/5` it agrees with immediate and gives `0`. Both values
  are recorded in `results_67_add1.json:h3_detail`.

## 5. Reproducibility, running work, slots and inherited name

- **Script/evidence:** `reports/20261219-67-addendum-1-science-revise/check_67_add1.py`
  sha256 `c51e022558fbb5c04c52c41a531239dd03fd3525f8a30ef246a789cd1d26b7ba`;
  `results_67_add1.json` sha256 `0a71752018c4ac5ea7cde153396aeafa5069835dfcdcea0931381b20496d8b85`;
  `add1_tables.md`, `hashes_67_add1.txt`, `pins_hashes_add1.txt`, `SHA256SUMS` included.
  Command `python3 -B check_67_add1.py`; runtime 52.09 s CPU on Mac, Python 3.14.5, exact
  `fractions.Fraction`; no remote job, host session, new data collection or code change.
- **Running `compute/20261218-63` preserved.** As of 2026-12-19T00:23Z: deepthought2 tmux
  `pbc-20261218-63c-continuation` (%2 PID 2646823), `pbc-20261218-63c-watch-2` (%4 PID
  2664232), `pbc-a4c-anchor-2` (%0 PID 2633041); Mac `pbc-20261218-63c-relay` (%77 PID 77734).
  Watcher line `00:15:54Z` iteration 47: `complete_attempts=136`, `attempt_dirs=137`,
  `pair_checks_pass=45`, `pair_checks_nonpass=0`, `retried_arms=0`, `stopped_terminals=0`,
  `last_verified_campaign=digits_mlp__s11100045`, `pair_hours_used=7.967237281468179` of
  `243.313125`, `return_code=null`, `services_alive=2`; relay latest `00:23:07Z
  SHARED_VERIFIED files=70`. Nothing of -63 was touched; no audit started.
- **Slots/branches:** report slot `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`
  reused clean detached at fetched `origin/coord/compute` tip after `--check-reuse` passed;
  pushed `HEAD:refs/heads/coord/compute` without force. Zero new worktrees, zero new local
  branches; counts unchanged 321/32 worktrees, 24/20 local branches. Inherited local name
  `compute-20261209-round155` @ `b787b04b9bc52df53fcedafec55c928a1e639bcf` remains in worker
  home with WIP preserved; dependency for Coordinator collection after acceptance. Tier 1
  post hoc development calculation; no science review/technical acceptance/signature; report
  on `coord/compute`.
