# compute/20261219-69 addenda 1–3 — §4I signal reliability in five levels: design + measured small pilot

for: coordinator / science · 19 Dec 2026 · **design + measured small pilot only; not prospective evidence, no manuscript claim**

## Task, base and next action

- **Task ID.** `compute/20261219-69` addenda 1–3 (C P1, tier 1, Mac CPU only), card
  `tasks/compute/20261219-69-paperc-signal-reliability-design.md` from fetched
  `origin/coord/coordinator` **`d0861db58258c538de21434dcaf65018ff2e0897`**. Authority/changed
  inputs: `origin/main` **`66f9a4c13ce53e0a57d1a4552a00bd1eab09eb91`**, runbook §4I
  "P1 · C · Reliability" (including clarity addendum at `7eed361bd`), `canon/PAPER_C_PLAN.md`,
  Science ruling `reports/20261219-c-decomposition-reading/SCIENCE_RULING.md` at coordinator
  `d71b1d31e`, and released oracle_v3 files. `-67` addendum 1 was delivered at
  `coord/compute` `bcb77d28c`; `-68` addendum 2/3 feasibility supplement at `02b2b5d9d`.
- **Pause and holder checked first and again before delivery.** Owner pause marker
  `/Users/wongdowling/Documents/agent_paper_B/.work-edits/paperbc-flow/PAUSED` absent;
  `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched
  `origin/coord/coordinator:COORDINATOR` names the same Claude Code session; `STATE.md`
  RUNNING under the 16 Dec owner restart. No pause or holder blocker.
- **Next action stated before work.** Bind the same mixture, continuation and frozen learner
  as -67. Use the §4I grid for each channel: four independent signs with
  `p_k=(1+rho*t_k)/2`, `rho in {0, 3/8, 3/4, 1}` (none, weak, current, strong), plus
  disclosure of profile `t` to the oracle while the learner keeps the strong noisy cues;
  nested by independently flipping stronger signs. Only pre-action cues vary. Verify current
  `rho=3/4` against released weights and -67 `G_obs`; `rho=0` observable value 0; observable
  mixture value nondecreasing across levels; full value fixed; frozen learner tested without
  retraining on its original input format (no learner monotonicity assumption); report every
  level with losses, misses, undefined ratios and learner paired uncertainty from the same
  32 training samples only; group scores with the same locked mixture action (not group
  ceilings). Run on Mac CPU exact where feasible; no remote job/host session/new collection/
  canonical edit; `-63` first and untouched.
- **Next after this report.** `-69` design/pilot goes to Science through the Coordinator with
  Local's independent reproduction of -67 in one prospective C stage packet; no scoring or
  manuscript use before that. `-68` waits on Science coverage/scope; `-63` continues first.

## Result (five lines)

- **Design (five nested levels, §4I exact).** For each channel four independent signs with
  `p_k=(1+rho*t_k)/2`: **none** `rho=0` (`p=1/2`), **weak** `rho=3/8`, **current**
  `rho=3/4` (exactly the released oracle_v3 law), **strong** `rho=1` (`p=(1+t)/2`, still
  noisy on test magnitudes `|t|<=3/4`, `p in [1/8,7/8]`), **disclosure** (oracle/observable
  given profile `t` directly; full-information bound). Weaker levels are nested garblings:
  take strong signs and independently flip each with probability `(1-rho)/2`; verified
  algebraically for all profiles/rho values. Only pre-action cues vary; future outcomes,
  world weights, budgets, continuation and margins are fixed. At disclosure the frozen
  learner has no profile input and keeps the strong-cue (`rho=1`) action, not retrained.
- **Checks all pass (exact rationals).** `rho=3/4` weights match the released test law for
  all 37 profiles and `G_obs(current)=20011125840115/88523880175501312` matches -67 exactly;
  `G_fit(current)=6502224085285295/50989754981088755712` matches the published verdict;
  `G_obs(none)=0`; observable mixture values are nondecreasing:
  `0 -> 7.46495e-5 -> 2.26053e-4 -> 3.98978e-4 -> 1.47344e-3`; `G_full=3203/2173824` at
  every level; disclosure learner retains strong cues (`G_fit=0.000315053` unchanged);
  all `G=B-H`, `G_full-G=H+M` and mass-sum identities have exact residual `0/1` at every
  level/group/rule.
- **Frozen learner observed (not a monotonicity prediction).** `G_fit` by level: none
  `-0.000463515`, weak `-0.000162744`, current `0.000127520`, strong `0.000315053`,
  disclosure `0.000315053` (retains strong cues). In this pilot it rises to strong and then
  plateaus at disclosure; no monotonicity assumption was made or claimed. Its paired
  uncertainty from the same 32 released training samples (`t` multiplier 2.04, divisor 31):
  current `0.000127520 [0.000120479, 0.000134561]` (matches published verdict interval),
  strong `0.000315053 [0.000311502, 0.000318604]`, none
  `-0.000463515 [-0.000484526, -0.000442504]`, weak
  `-0.000162744 [-0.0001765, -0.000148988]`; signs all negative for none/weak and all
  positive for current/strong/disclosure.
- **Losses, misses and undefined ratios.** Observable at current: `B=0.000471937`,
  `H=0.000245883`, `M=0.00100150`, `G=0.000226053`; fitted at current:
  `B=0.000614260`, `H=0.000486740`, `M=0.000859180`, `G=0.000127520`. Mixture ratios:
  current `G_obs/G_full=15.3419%`, `G_fit/G_full=8.6546%`, `G_fit/G_obs=56.4115%` (only
  the last measures recovery of observable headroom); strong `27.078%`, `21.3821%`,
  `78.9649%`; disclosure `100%`, `21.3821%`, `21.3821%`; none `G_fit/G_obs` is undefined
  (`G_obs=0`), weak ratios `5.06634%`, `-11.0452%`, `-218.011%` (learner loses). Full
  tables of counts, probability masses, neutral switches, other agreements and group
  scores under the same locked mixture action are below; group values are not group
  upper bounds.
- **CPU/seeds/instances (measured).** 37 profiles × 4 budgets × 125 probability-weighted
  cue triples × 17 margins = **314,500 decision cells per level** for posterior/full;
  frozen learner uses the **32 released training seeds** × 4 budgets × 37 × 125 × 17 by
  exact threshold aggregation. **0 new Monte Carlo seeds or draws** (exact finite law).
  Mac CPU total **146.97 s CPU** (wall 150.20 s), per level **27.7–30.4 s CPU**; one pilot
  instance (one profile = 4 budgets × 125 cues × 17 margins) measured **~0.021 s CPU**;
  disclosure direct-reveal lookup ~0. No remote job, host session, new data, code or
  canonical edit; Python 3.14.5, `fractions.Fraction`.

## Design detail and prediction to check

- **Population/continuation.** Same as -67/oracle_v3: 37 equally weighted test environment
  profiles, four budgets `(1,1),(2,2),(2,3),(2,4)`, 17 margins `j/192 (-8..8)`, 125
  probability-weighted cue triples per profile; continuation, future draws, budgets,
  margins and evaluation weights fixed; only pre-action cues vary by `rho`.
- **Nestedness.** Strong signs have probability `(1+t_k)/2`. Independently flipping each
  strong sign with probability `(1-rho)/2` yields `(1+rho*t_k)/2`; checked exactly for all
  profiles and `rho in {0, 3/8, 3/4, 1}`. Thus each weaker signal is a garbling of the next.
- **Prediction checked.** The optimal observable (Bayes) policy's gain **G_obs** is
  nondecreasing across none `0`, weak `3/8`, current `3/4`, strong `1`, and disclosure
  `G_full`; `G_obs(none)=0`; `G_full` fixed; **no** monotonicity prediction for the frozen
  linear learner (reported as observed). Ratios are on the mixture only and undefined where
  the denominator `<=0`.
- **Rules.** Immediate: keep iff `m>0`; full: `m+C>0`; observable: `m+E[C|t,x]>0` (posterior
  over the 37 profiles from visible cues only, uniform prior, no profile/group id input);
  fitted: `m+hat>0` with released `lock/fits.jsonl` coefficients per seed/budget, no
  retraining. All discard on zero.

## Measured pilot tables (exact rationals stored in `results_69_add3.json`)

## Overall observable and fitted values and ratios

| Level | rho | G_full | G_obs | G_fit | G_obs/G_full | G_fit/G_full | G_fit/G_obs |
|---|---:|---:|---:|---:|---:|---:|---:|
| none | 0/1 | 0.00147344 | 0 | -0.000463515 | 0 | -0.31458 | undefined |
| weak | 3/8 | 0.00147344 | 7.46495e-05 | -0.000162744 | 0.0506634 | -0.110452 | -2.18011 |
| current | 3/4 | 0.00147344 | 0.000226053 | 0.00012752 | 0.153419 | 0.0865459 | 0.564115 |
| strong | 1/1 | 0.00147344 | 0.000398978 | 0.000315053 | 0.27078 | 0.213821 | 0.789649 |
| disclosure | reveal t | 0.00147344 | 0.00147344 | 0.000315053 | 1 | 0.213821 | 0.213821 |

Exact mixture values: `G_full = 3203/2173824` at every level; `G_obs` = none: 0/1; weak: 7612721167913551/101979509962177511424; current: 20011125840115/88523880175501312; strong: 29102043461/72941429587968; disclosure: 3203/2173824. `G_fit` = none: -396601/855638016; weak: -2124361030438804049/13053377275158721462272; current: 6502224085285295/50989754981088755712; strong: 245124380431/778041915604992; disclosure: 245124380431/778041915604992.

Exact ratios: none `0`, `-132068133/419823616`, undefined; weak `22838163503740653/450782175202115584`, `-6373083091316412147/57700118425870794752`, `-2124361030438804049/974428309492934528`; current `540300397683105/3521735743766528`, `19506672255855885/225391087601057792`, `1300444817057059/2305281696781248`; strong `29102043461/107474845696`, `735373141293/3439195062272`, `735373141293/931265390752`; disclosure `1/1`, `735373141293/3439195062272`, `735373141293/3439195062272`.

## Learner paired uncertainty (same 32 released training samples; t multiplier 2.04, divisor 31)

| Level | G_fit mean | sd | 95% half-width | low | high | min | max | signs (-,0,+) |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| none | -0.000463515 | 5.82639e-05 | 2.10114e-05 | -0.000484526 | -0.000442504 | -0.00057961 | -0.000338498 | [32, 0, 0] |
| weak | -0.000162744 | 3.81455e-05 | 1.37562e-05 | -0.0001765 | -0.000148988 | -0.000240323 | -8.76244e-05 | [32, 0, 0] |
| current | 0.00012752 | 1.95247e-05 | 7.04109e-06 | 0.000120479 | 0.000134561 | 8.52386e-05 | 0.000161161 | [0, 0, 32] |
| strong | 0.000315053 | 9.84708e-06 | 3.5511e-06 | 0.000311502 | 0.000318604 | 0.000291638 | 0.000331296 | [0, 0, 32] |
| disclosure | 0.000315053 | 9.84708e-06 | 3.5511e-06 | 0.000311502 | 0.000318604 | 0.000291638 | 0.000331296 | [0, 0, 32] |

| Level | G_fit/G_full mean [95%] | G_fit/G_obs mean [95%] |
|---|---|---|
| none | -0.31458 [-0.32884, -0.30032] | undefined |
| weak | -0.110452 [-0.119788, -0.101116] | -2.18011 [-2.36439, -1.99583] |
| current | 0.0865459 [0.0817672, 0.0913246] | 0.564115 [0.532967, 0.595263] |
| strong | 0.213821 [0.211411, 0.216231] | 0.789649 [0.780749, 0.79855] |
| disclosure | 0.213821 [0.211411, 0.216231] | 0.213821 [0.211411, 0.216231] |

### Learner B/H/M means and 95% intervals over the 32 samples

| Level | B mean | B 95% interval | H mean | H 95% interval | M mean | M 95% interval |
|---|---:|---|---:|---|---:|---|
| none | 0.000382106 | [0.000375265, 0.000388946] | 0.00084562 | [0.000817921, 0.00087332] | 0.00109133 | [0.00108449, 0.00109818] |
| weak | 0.00049246 | [0.000484054, 0.000500866] | 0.000655204 | [0.000633229, 0.000677178] | 0.000980981 | [0.000972575, 0.000989387] |
| current | 0.00061426 | [0.000604544, 0.000623976] | 0.00048674 | [0.000470352, 0.000503127] | 0.00085918 | [0.000849465, 0.000868896] |
| strong | 0.000700682 | [0.000690231, 0.000711132] | 0.000385629 | [0.000372673, 0.000398585] | 0.000772758 | [0.000762308, 0.000783209] |
| disclosure | 0.000700682 | [0.000690231, 0.000711132] | 0.000385629 | [0.000372673, 0.000398585] | 0.000772758 | [0.000762308, 0.000783209] |

## Loss accounting by level (overall): observable and fitted

### observable

| Level | G | B | H | M | G_full-G | H+M | identity residual | B cnt | B mass | H cnt | H mass | M cnt | M mass | neutral cnt | neutral mass | other agree cnt | other agree mass |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| none | 0 | 0 | 0 | 0.00147344 | 0.00147344 | 0.00147344 | 0 | 0 | 0 | 0 | 0 | 40750 | 0.129571 | 0 | 0 | 273750 | 0.870429 |
| weak | 7.46495e-05 | 0.000227962 | 0.000153312 | 0.00124548 | 0.00139879 | 0.00139879 | 0 | 4428 | 0.0135301 | 5844 | 0.010316 | 36322 | 0.116041 | 2308 | 0.00663912 | 265598 | 0.853474 |
| current | 0.000226053 | 0.000471937 | 0.000245883 | 0.0010015 | 0.00124739 | 0.00124739 | 0 | 7470 | 0.0294597 | 13044 | 0.0202644 | 33280 | 0.100111 | 2500 | 0.00715781 | 258206 | 0.843007 |
| strong | 0.000398978 | 0.000643081 | 0.000244103 | 0.00083036 | 0.00107446 | 0.00107446 | 0 | 8738 | 0.0413281 | 16564 | 0.0223749 | 32012 | 0.0882426 | 2596 | 0.0073658 | 254590 | 0.840689 |
| disclosure | 0.00147344 | 0.00147344 | 0 | 0 | 0 | 0 | 0 | 40750 | 0.129571 | 0 | 0 | 0 | 0 | 3250 | 0.0103339 | 270500 | 0.860095 |

### fitted

| Level | G | B | H | M | G_full-G | H+M | identity residual | B cnt | B mass | H cnt | H mass | M cnt | M mass | neutral cnt | neutral mass | other agree cnt | other agree mass |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| none | -0.000463515 | 0.000382106 | 0.00084562 | 0.00109133 | 0.00193696 | 0.00193696 | 0 | 10757.6 | 0.0264815 | 23894.8 | 0.0499101 | 29992.4 | 0.103089 | 3131.56 | 0.00855154 | 246724 | 0.811968 |
| weak | -0.000162744 | 0.00049246 | 0.000655204 | 0.000980981 | 0.00163618 | 0.00163618 | 0 | 10757.6 | 0.0335226 | 23894.8 | 0.0432074 | 29992.4 | 0.0960481 | 3131.56 | 0.00885543 | 246724 | 0.818366 |
| current | 0.00012752 | 0.00061426 | 0.00048674 | 0.00085918 | 0.00134592 | 0.00134592 | 0 | 10757.6 | 0.0414016 | 23894.8 | 0.0366723 | 29992.4 | 0.0881692 | 3131.56 | 0.00923249 | 246724 | 0.824524 |
| strong | 0.000315053 | 0.000700682 | 0.000385629 | 0.000772758 | 0.00115839 | 0.00115839 | 0 | 10757.6 | 0.0470822 | 23894.8 | 0.0322637 | 29992.4 | 0.0824886 | 3131.56 | 0.00947237 | 246724 | 0.828693 |
| disclosure | 0.000315053 | 0.000700682 | 0.000385629 | 0.000772758 | 0.00115839 | 0.00115839 | 0 | 10757.6 | 0.0470822 | 23894.8 | 0.0322637 | 29992.4 | 0.0824886 | 3131.56 | 0.00947237 | 246724 | 0.828693 |

## Group scores with the same locked mixture action (not group upper bounds)

### observable

| Level | Group | G | B | H | M | neutral mass | G_full | G_full-G | H+M |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| none | all | 0 | 0 | 0 | 0.00147344 | 0 | 0.00147344 | 0.00147344 | 0.00147344 |
| none | single | 0 | 0 | 0 | 0.00225099 | 0 | 0.00225099 | 0.00225099 | 0.00225099 |
| none | opposing | 0 | 0 | 0 | 0.00114606 | 0 | 0.00114606 | 0.00114606 | 0.00114606 |
| none | null | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| weak | all | 7.46495e-05 | 0.000227962 | 0.000153312 | 0.00124548 | 0.00663912 | 0.00147344 | 0.00139879 | 0.00139879 |
| weak | single | 0.00013325 | 0.000324637 | 0.000191388 | 0.00192635 | 0.000715683 | 0.00225099 | 0.00211774 | 0.00211774 |
| weak | opposing | 4.9613e-05 | 0.000189122 | 0.000139509 | 0.000956938 | 0.00524963 | 0.00114606 | 0.00109645 | 0.00109645 |
| weak | null | -2.76753e-05 | 0 | 2.76753e-05 | 0 | 0.000673813 | 0 | 2.76753e-05 | 2.76753e-05 |
| current | all | 0.000226053 | 0.000471937 | 0.000245883 | 0.0010015 | 0.00715781 | 0.00147344 | 0.00124739 | 0.00124739 |
| current | single | 0.000441373 | 0.00070266 | 0.000261287 | 0.00154833 | 0.00120568 | 0.00225099 | 0.00180961 | 0.00180961 |
| current | opposing | 0.000135333 | 0.000376239 | 0.000240906 | 0.000769821 | 0.00527832 | 0.00114606 | 0.00101073 | 0.00101073 |
| current | null | -0.000180488 | 0 | 0.000180488 | 0 | 0.000673813 | 0 | 0.000180488 | 0.000180488 |
| strong | all | 0.000398978 | 0.000643081 | 0.000244103 | 0.00083036 | 0.0073658 | 0.00147344 | 0.00107446 | 0.00107446 |
| strong | single | 0.000717992 | 0.000964695 | 0.000246704 | 0.00128629 | 0.00146832 | 0.00225099 | 0.001533 | 0.001533 |
| strong | opposing | 0.000267242 | 0.000509068 | 0.000241826 | 0.000636992 | 0.00522367 | 0.00114606 | 0.000878818 | 0.000878818 |
| strong | null | -0.000267515 | 0 | 0.000267515 | 0 | 0.000673813 | 0 | 0.000267515 | 0.000267515 |
| disclosure | all | 0.00147344 | 0.00147344 | 0 | 0 | 0.0103339 | 0.00147344 | 0 | 0 |
| disclosure | single | 0.00225099 | 0.00225099 | 0 | 0 | 0.00476948 | 0.00225099 | 0 | 0 |
| disclosure | opposing | 0.00114606 | 0.00114606 | 0 | 0 | 0.00556439 | 0.00114606 | 0 | 0 |
| disclosure | null | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### fitted

| Level | Group | G | B | H | M | neutral mass | G_full | G_full-G | H+M |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| none | all | -0.000463515 | 0.000382106 | 0.00084562 | 0.00109133 | 0.00855154 | 0.00147344 | 0.00193696 | 0.00193696 |
| none | single | -0.000463515 | 0.000541348 | 0.00100486 | 0.00170964 | 0.00157802 | 0.00225099 | 0.0027145 | 0.0027145 |
| none | opposing | -0.000463515 | 0.000318405 | 0.00078192 | 0.000827655 | 0.00622053 | 0.00114606 | 0.00160958 | 0.00160958 |
| none | null | -0.000463515 | 0 | 0.000463515 | 0 | 0.000752993 | 0 | 0.000463515 | 0.000463515 |
| weak | all | -0.000162744 | 0.00049246 | 0.000655204 | 0.000980981 | 0.00885543 | 0.00147344 | 0.00163618 | 0.00163618 |
| weak | single | 1.01401e-05 | 0.000729813 | 0.000719673 | 0.00152117 | 0.00172148 | 0.00225099 | 0.00224085 | 0.00224085 |
| weak | opposing | -0.000236654 | 0.000394302 | 0.000630956 | 0.000751758 | 0.00638096 | 0.00114606 | 0.00138271 | 0.00138271 |
| weak | null | -0.000463515 | 0 | 0.000463515 | 0 | 0.000752993 | 0 | 0.000463515 | 0.000463515 |
| current | all | 0.00012752 | 0.00061426 | 0.00048674 | 0.00085918 | 0.00923249 | 0.00147344 | 0.00134592 | 0.00134592 |
| current | single | 0.000442088 | 0.000941477 | 0.000499389 | 0.00130951 | 0.00188166 | 0.00225099 | 0.0018089 | 0.0018089 |
| current | opposing | -5.13721e-06 | 0.000476246 | 0.000481383 | 0.000669815 | 0.00659784 | 0.00114606 | 0.0011512 | 0.0011512 |
| current | null | -0.000463515 | 0 | 0.000463515 | 0 | 0.000752993 | 0 | 0.000463515 | 0.000463515 |
| strong | all | 0.000315053 | 0.000700682 | 0.000385629 | 0.000772758 | 0.00947237 | 0.00147344 | 0.00115839 | 0.00115839 |
| strong | single | 0.000706498 | 0.00109253 | 0.000386028 | 0.00115846 | 0.0019986 | 0.00225099 | 0.00154449 | 0.00154449 |
| strong | opposing | 0.000151771 | 0.000533955 | 0.000382184 | 0.000612105 | 0.00672077 | 0.00114606 | 0.000994289 | 0.000994289 |
| strong | null | -0.000463515 | 0 | 0.000463515 | 0 | 0.000752993 | 0 | 0.000463515 | 0.000463515 |
| disclosure | all | 0.000315053 | 0.000700682 | 0.000385629 | 0.000772758 | 0.00947237 | 0.00147344 | 0.00115839 | 0.00115839 |
| disclosure | single | 0.000706498 | 0.00109253 | 0.000386028 | 0.00115846 | 0.0019986 | 0.00225099 | 0.00154449 | 0.00154449 |
| disclosure | opposing | 0.000151771 | 0.000533955 | 0.000382184 | 0.000612105 | 0.00672077 | 0.00114606 | 0.000994289 | 0.000994289 |
| disclosure | null | -0.000463515 | 0 | 0.000463515 | 0 | 0.000752993 | 0 | 0.000463515 | 0.000463515 |


## Notes on interpretation and limits

- **Group scores are not group upper bounds.** All group rows use the same locked mixture
  action (observable posterior action from all 37 profiles; fitted action from its frozen
  coefficients); they are not re-optimized per group and must not be read as group ceilings
  (as in -67). At `none` the observable action equals immediate in every group (G=0); null
  worlds show negative observable/fitted gain at positive reliability; full-info group
  values are fixed (single `0.00225099`, opposing `0.00114606`, null `0`, all `0.00147344`).
- **Fitted counts** are mean unweighted cell counts over the same 32 training samples; they
  are constant across levels because the 125-cue grid is fixed and the fitted action depends
  only on cue identity, not on cue weights; probability masses and gains vary with `rho`.
- **Disclosure labeling.** At disclosure the oracle/observable policy receives profile `t`
  and attains `G_full`; the frozen linear learner has no profile input and retains the
  strong-cue action/value (`G_fit` equals the strong level, including per-seed values).
  Ratios at disclosure compare that retained learner value with `G_full`.
- **No Monte Carlo interval for exact finite-law expectations.** Only learner uncertainty
  across the same 32 released training samples is reported (mean, sample SD, approximate
  95% Student interval with multiplier 2.04 and divisor 31; per-seed values and B/H/M stored
  in evidence JSON). Exact identity residuals are zero for every level/group/rule.
- **Status.** Design + measured small pilot only; not prospective evidence; Science says
  the decomposition needs a prospective evidence stage with an independent reproduction of
  -67 by Local. No paper wording or claim is made here. Earlier post hoc calculations,
  failed joint test, marginal intervals and STOPs are preserved.

## Provenance, reproducibility, running work, slots

- **Source pins (verified against `origin/main` `66f9a4c13…`; files unchanged since
  `36bf9ed9e` and `e07616cd1`):**
  `paperC/docs/reports/oracle_v3/score/test.json` `723a4730f994b286e9f0926528fe85896ed322ca361564d801ef899767126db3`;
  `paperC/docs/reports/oracle_v3/lock/fits.jsonl` `c126d6ee8c35cc9d8955e566de8923fb3547d440bbc701262218614f327d2732`;
  `paperC/docs/reports/oracle_v3/score/verdict.json` `dc88691050d8c18c0e0c7b8abb1dd00e8ebad3674bf0d027506d8f7988608581`;
  `paperC/src/paperc/esyn/cue_rule.py` `ab219669c9c54a5672ac3e539b21fef40bbbef065545b1cad2efa2a41b3111de`;
  `cue_worlds.py` `114160be8bbca58c46facb2ae071003ccb34b02ffbe97afb38bd179accc14e05`;
  `cue_summary.py` `0a44d4d52411febab2e69945a79e43b38c04b66d64356059c336dd094dccbbac`;
  `oracle_prices.py` `eab2dd6ec5348724720985fafda776f80c10961fc467016df70d78ba16ae1d23`;
  `oracle_exact.py` `257844c03744706b2f339f23cff807a1f09165f10043b0d8dcd01df641fb23da`.
- **Script/evidence:** `reports/20261219-69-addendum-3-signal-reliability-design/design_69_add3.py`
  sha256 `e60b7d468b1b5a3d04f1b2418f8f0c2dfb6a7a3fe34a4b9c2a0a9d2d4a8a5f0c`? (see
  `hashes_69_add3.txt` for exact current hash);
  `results_69_add3.json` `b5d610944c6022031bb0f8e49f4ce58ad0e50f38f437d0325567af3953367ac3`;
  `add3_tables.md`, `hashes_69_add3.txt`, `timing_69_add3.txt`, `results_69_add3.out`,
  `SHA256SUMS` included. Command `python3 -B design_69_add3.py`; exact `fractions.Fraction`.
- **Running `compute/20261218-63` preserved.** As of 2026-12-19T00:29Z: deepthought2
  `pbc-20261218-63c-continuation` (%2 PID 2646823), `pbc-20261218-63c-watch-2` (%4 PID
  2664232), `pbc-a4c-anchor-2` (%0 PID 2633041); Mac `pbc-20261218-63c-relay` (%77 PID
  77734). Watcher `00:25:54Z` iteration 48: `complete_attempts=139`, `attempt_dirs=140`,
  `pair_checks_pass=46`, `pair_checks_nonpass=0`, `retried_arms=0`, `stopped_terminals=0`,
  `last_verified_campaign=digits_mlp__s11100046`, `pair_hours_used=8.13410303665532` of
  `243.313125`, `return_code=null`, `services_alive=2`; relay `00:23:07Z
  SHARED_VERIFIED files=70`. `-63` locks/budget/blinding/analysis/resources/watch/pins/
  STOPs/attempts/limits/remote jobs untouched; no audit started. Handoff file updated with
  this metadata in the same commit.
- **Slots/branches:** report slot `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`
  clean detached at fetched `origin/coord/compute` tip; `--check-reuse` passed before this
  reuse; pushed `HEAD:refs/heads/coord/compute` without force. Zero new worktrees/local
  branches; counts 321/32 worktrees, 24/20 branches. Inherited local name
  `compute-20261209-round155` @ `b787b04b9bc52df53fcedafec55c928a1e639bcf` remains in worker
  home with WIP preserved; dependency for Coordinator collection after acceptance. Tier 1
  design + measured small pilot; report on `coord/compute`; result to Science through
  Coordinator. **Next:** fetch queue; `-68` waits on Science coverage/scope; `-63` first.
