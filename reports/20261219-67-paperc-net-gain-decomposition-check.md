# compute/20261219-67 — Paper C net-gain decomposition exact check (tier 1)

for: coordinator · 19 Dec 2026 · development-only observation on the card

## Task, base and next action

- **Task ID.** `compute/20261219-67` (C P0, tier 1, Mac CPU only), card
  `tasks/compute/20261219-67-paperc-net-gain-decomposition-check.md` from fetched
  `origin/coord/coordinator` **`a25bd5e661007fdf743d74b213615de3d376a5ca`** (addendum 1 added in
  `06d3e0c769be7d7f2484bbed18c58a8f55ecb910`; both read). Authority and changed inputs:
  `origin/main` **`36bf9ed9e7091449a436b42dcdff83ed3a423636`**, notably
  `canon/PAPER_C_PLAN.md`, `canon/SCIENTIFIC_AUTHORITY.md`,
  `docs/r1/proposals/paperc_icml_outline_20261213/PREDICTION.md` (oracle_v3 synthetic Q2),
  `ORACLE.md`, and released oracle_v3 score/lock data.
- **Pause and holder checked first and again before delivery.** Owner pause marker
  `/Users/wongdowling/Documents/agent_paper_B/.work-edits/paperbc-flow/PAUSED` absent;
  `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched
  `origin/coord/coordinator:COORDINATOR` names the same Claude Code session; `STATE.md` RUNNING
  under the 16 Dec owner restart. No pause or holder blocker.
- **Next action stated before work.** Under R1-BC-THREE-TIERS, check the oracle_v3 synthetic
  Q2 decomposition on Mac CPU: state the identity and assumptions, verify hand-built instances,
  then use released oracle_v3 data only. `-63` stays first; a watcher wake, STOP or end takes
  precedence. No remote job, host session, B GPU/CPU, new data collection, canonical edit or
  read reopening.
- **Next action after this report.** `-68` (Paper B prior reliability by phase, coverage check
  first), then `-69` (Paper C signal reliability design), both Mac CPU only; continue watching
  `-63` and act on any wake.

## Result (five lines)

- **Identity verified with zero residual in every instance.** On the published oracle_v3
  synthetic Q2 mixture over 37 environments: full-information value `G_full =
  3203/2173824 = 0.00147344035`, observable-information value `G_obs =
  20011125840115/88523880175501312 = 0.00022605342`, realised linear policy value `G_real =
  6502224085285295/50989754981088755712 = 0.000127520207` (net gains over the immediate rule).
  Information gap `Δ_info = G_full - G_obs = 0.00124738693`; policy gap `Δ_policy = G_obs -
  G_real = 9.85332132e-05`; identity residual `G_real - (G_full - Δ_info - Δ_policy) = 0`
  exactly (float 0.0). Group mixture identity `37*G_all = 12*G_single + 24*G_opposing + G_null`
  also residual 0 exactly.
- **Independent reproduction of released `G_real`.** Computed `G_real` matches the published
  `verdict.json` group means to exact rational equality (difference 0 for all, single, opposing,
  null), using only released test profiles, cue weights, labels/formula, and `lock/fits.jsonl`
  coefficients.
- **Hand-built instances H1–H4.** Exact fractions: H1 (two environments, noisy cue)
  `G_full=7/60`, `G_obs=1/30`, `G_real=-2/15`, gaps `1/12` and `1/6`, residual `0`; H2
  (fully revealing cue) all three `7/60`, both gaps 0, residual 0; H3 (cue independent of
  environment) `7/60, 0, 0`, gaps `7/60, 0`, residual 0; H4 (realised = posterior)
  `7/60, 1/30, 1/30`, gaps `1/12, 0`, residual 0.
- **Failures/limits observed.** (i) Environment-id leak into the observable policy (F1) still
  gives algebraic residual 0 but collapses reported `Δ_info` from `1/12` to 0; the observable
  constraint, not the algebra, fails. (ii) Mismatched cue weights (uniform over 125 cues instead
  of `P_t(x)`) in one gap (F3) gives mismatched residual `-1/15`; all three values must share
  the same population weights. (iii) In oracle_v3, conditioning a posterior policy optimized on
  all 37 environments on the single-channel group gives a tiny negative `Δ_policy`
  `-360845527/504675837149184 = -7.15005e-07` (G_obs `0.000441373` < G_real `0.000442088`);
  the gap ordering is a mixture-level statement, and re-optimizing per group would leak group
  identity. No algebraic identity failure occurred.
- **Code path and isolation.** Posterior decisions are built only from the released likelihoods
  and uniform 37-profile prior; the decision table is indexed only by public cue, budget and
  margin, with no profile or group axis. Released `cue_rule.decide` takes only
  `beta,m,w,n,x_I,x_L,x_X`; passing an extra `profile` kwarg raises `TypeError` (recorded true).
  No canonical, runbook, PLAN, outline/LaTeX or code files were changed. No new worktree, local
  branch, remote job or host session; runtime 9.44 s Mac CPU (Python 3.14.5).

## Definitions and identity

Published `canon/PAPER_C_PLAN.md` and `paperC/docs/` at fetched main `36bf9ed9e` give the
oracle_v3 synthetic Q2 target (`PREDICTION.md`, `ORACLE.md`) but do not literally use the three
labels in the card; the identity below is stated from that published model and the addendum's
target, without editing canonical text.

For test environment `e` in the 37 profiles (uniform prior), budget `b` in `(1,1),(2,2),(2,3),(2,4)`,
margin `m` in `j/192, j=-8..8`, continuation difference `C_{e,b}` from the released exact channel
formula, and public cue `x` with released likelihood `P_e(x)`:

- Immediate rule `a_m = 1[m>0]`; net gain of action `a` is `(a-a_m)(m+C_{e,b})`.
- **Full-information value**: `G_full = E_{e,b,m}[(a_full-a_m)(m+C_{e,b})]`,
  `a_full = 1[m+C_{e,b}>0]` (knows environment).
- **Observable-information value**: `G_obs = E_{e,x,b,m}[(a_obs(x,b,m)-a_m)(m+C_{e,b})]`,
  `a_obs = 1[m + E_{e|x}[C_{e,b}] > 0]`, posterior formed from `x` only with uniform 37-profile
  prior (`P(e|x) = P_e(x) / sum_e' P_e'(x)`). No profile/group id enters.
- **Realised policy value**: `G_real = E_{e,x,b,m,seed}[(a_real(x,b,m;β_seed,b)-a_m)(m+C_{e,b})]`,
  `a_real = 1[m + x·β_{seed,b} > 0]`, β from released `lock/fits.jsonl` (32 seeds × 4 budgets).
- **Two gaps and identity**:
  `Δ_info = G_full - G_obs`, `Δ_policy = G_obs - G_real`,
  `G_real = G_full - Δ_info - Δ_policy`. Assumptions: common population/weights and baseline for
  all three values, strict keep on ties, posterior uses only observable features, frozen linear
  coefficients as released, exact rational arithmetic (`fractions.Fraction`).

## Oracle_v3 exact results (uniform 37-environment mixture, 4 budgets, 17 margins, 125 cues)

| Quantity | Exact | Decimal |
|---|---:|---:|
| `G_full` | `3203/2173824` | 0.00147344035 |
| `G_obs` | `20011125840115/88523880175501312` | 0.00022605342 |
| `G_real` | `6502224085285295/50989754981088755712` | 0.000127520207 |
| `Δ_info = G_full - G_obs` | `2981435346083423/2390144764738535424` | 0.00124738693 |
| `Δ_policy = G_obs - G_real` | `5024184398620945/50989754981088755712` | 9.85332132e-05 |
| identity residual | `0` | 0.0 |
| group mixture residual | `0` | 0.0 |
| published `G_real` difference (all groups) | `0` | 0.0 |

Group breakdown (same posterior policy; no group id in its inputs):

| Group | Profiles | `G_full` | `G_obs` | `G_real` | `Δ_info` | `Δ_policy` |
|---|---:|---:|---:|---:|---:|---:|
| all | 37 | 0.00147344035 | 0.00022605342 | 0.000127520207 | 0.00124738693 | 9.85332132e-05 |
| single | 12 | 0.00225098720 | 0.000441372970 | 0.000442087975 | 0.00180961423 | -7.15004564e-07 |
| opposing | 24 | 0.00114606028 | 0.000135332851 | -5.13721334e-06 | 0.00101072742 | 0.000140470064 |
| null | 1 | 0 | -0.000180487539 | -0.000463514936 | 0.000180487539 | 0.000283027396 |

Budget breakdown (all 37 profiles; residual 0 in every row):

| Budget `(w,n)` | `G_full` | `G_obs` | `G_real` | `Δ_info` | `Δ_policy` |
|---|---:|---:|---:|---:|---:|
| (1,1) | 0.00178855326 | 0.000268955173 | 0.000151227374 | 0.00151959809 | 0.000117727799 |
| (2,2) | 0.00178855326 | 0.000268955173 | 0.000139227270 | 0.00151959809 | 0.000129727903 |
| (2,3) | 0.00131105370 | 0.000203468789 | 0.000120637560 | 0.00110758491 | 8.28312290e-05 |
| (2,4) | 0.00100560119 | 0.000162834544 | 9.89886229e-05 | 0.000842766645 | 6.38459210e-05 |

## Hand-built instances and failure cases

| Instance | `G_full` | `G_obs` | `G_real` | `Δ_info` | `Δ_policy` | residual |
|---|---:|---:|---:|---:|---:|---:|
| H1 two env., noisy cue | 7/60 | 1/30 | -2/15 | 1/12 | 1/6 | 0 |
| H2 cue reveals env. | 7/60 | 7/60 | 7/60 | 0 | 0 | 0 |
| H3 cue independent of env. | 7/60 | 0 | 0 | 7/60 | 0 | 0 |
| H4 realised = posterior | 7/60 | 1/30 | 1/30 | 1/12 | 0 | 0 |
| F1 env-id leak | 7/60 | 7/60 | -2/15 | 0 (true 1/12) | 1/4 | 0 |
| F2 misspecified prior | 7/60 | 1/60 | -2/15 | 1/10 | 3/20 | 0 |
| F3 uniform cue weights in one gap | 7/60 | 1/30 (wrong-weight -1/30) | -2/15 | 1/12 | 1/10 (wrong) | 0 (correct), -1/15 (mismatched) |

Why failures happen: F1 violates the observable-only input guarantee, zeroing the measured
information gap while the true gap is 1/12; F2 uses the wrong prior (identity still holds, but
the posterior is not the mixture Bayes rule); F3 weights cues uniformly instead of `P_e(x)`,
so mixing populations leaves residual `-1/15`. Oracle_v3 single-group `Δ_policy` is negative
for the reason above; overall mixture `Δ_policy` is positive and exact.

## Code path guarantee (no group/environment cheating)

`check_67.py` constructs `posterior[x][e] = P_e(x)/sum_e' P_e'(x)` from the released likelihoods
and uniform 37-profile prior, then builds `decisions[x][budget][margin]`; decisions are read only
by public `(x,budget,margin)`. The script asserts the decision table has dimensions 125×4×17,
values in `{0,1}`, and no profile/group axis. Released `cue_rule.py` `decide` has parameters
`(beta,m,w,n,x_I,x_L,x_X)` only and rejects an extra `profile` kwarg; released `cue_study.py`
`recommendation` passes only `beta,b,r` (cue) to it. Evidence:
`reports/20261219-67-paperc-net-gain-decomposition-check/results_67.json`
(`code_path_checks`).

## Reproducibility and hashes

- Script `reports/20261219-67-paperc-net-gain-decomposition-check/check_67.py`
  sha256 `6ab75e7c84c64ffa245c8f5a074c052b3522f32e805a98e0a7d437892644a3d4`;
  results json sha256 `fdf4996baaed3ab0ba4233264dd9f3845c846fbb6bf3555233f587840fb2712a`;
  evidence `SHA256SUMS` included. Command: `python3 -B check_67.py` in the scratch directory
  (Mac CPU only, 9.44 s). Released inputs copied only under
  `.compute-supervisor/work-rbc-67/`; origin/main blobs sha256:
  `PREDICTION.md` `9a2441fe…` (pin in `cue_study.py` matches), `ORACLE.md` `75438c8b…`,
  `cue_rule.py` `ab219669…`, `cue_worlds.py` `114160be…`, `cue_summary.py` `0a44d4d5…`,
  `oracle_prices.py` `eab2dd6e…`, `verdict.json` `dc886910…`, `fits.jsonl` `c126d6ee…`,
  `test.json` `723a4730…`. Full list in `origin_file_hashes_67.txt`.

## Running work preserved (`compute/20261218-63`)

- Live as of 2026-12-19T00:11Z: deepthought2 tmux `pbc-20261218-63c-continuation`
  (pane %2 PID 2646823), `pbc-20261218-63c-watch-2` (%4 PID 2664232), `pbc-a4c-anchor-2`
  (%0 PID 2633041); Mac tmux `pbc-20261218-63c-relay` (%77 PID 77734). No STOP; continuation
  rc absent.
- Latest watcher line `2026-12-19T00:05:53Z` iteration 46: `complete_attempts=133`,
  `attempt_dirs=134`, `pair_checks_pass=44`, `pair_checks_nonpass=0`, `retried_arms=0`,
  `stopped_terminals=0`, `last_verified_campaign=digits_mlp__s11100044`,
  `pair_hours_used=7.80036466340224` of `243.313125`, `services_alive=2`, `return_code=null`.
- Handoff file `reports/20261218-63-a4-confirmation-handoff.md` updated in this commit.
  `-63` locks, budget, blinding, analysis, resources, watch, pins, STOPs, attempts, limits and
  remote jobs are untouched. No audit started.

## Slots, branches and inherited temporary name

- **Report slot reused:** `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`,
  clean detached at fetched `origin/coord/compute` tip
  `2ad99f33597727dcfaeb425ccc74229d4ddba2a7`; `tools/worktree_budget.py --check-reuse` passed
  before reuse. Reports pushed from detached HEAD to `HEAD:refs/heads/coord/compute` without force.
- **Zero new worktrees, zero new local branches.** Shared counts unchanged: worktrees **321/32**
  (inherited excess, additions frozen, reserve from 24); local branches **24/20** (inherited
  over-limit; Compute created none). No prune, delete, branch creation or detach of another worker.
- **Inherited temporary local name (not released):** worker home
  `/Users/wongdowling/Documents/agent_paper_B-workers/compute` remains on inherited local branch
  `compute-20261209-round155` at full SHA `b787b04b9bc52df53fcedafec55c928a1e639bcf`
  (pre-existing staged/WIP changes preserved untouched). Remaining dependencies for Coordinator
  collection after acceptance: pre-existing worker-home staged/WIP state and the live `-63`
  continuation/audit dependencies; this task delivered no code branch. Review verdict: tier 1
  development finding, no scientific review or technical acceptance required; report on
  `coord/compute`.
