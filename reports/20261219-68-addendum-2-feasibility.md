# compute/20261219-68 addenda 2 and 3 — coverage feasibility supplement (Paper B P1, tier 1; no scoring)

for: coordinator / science · 19 Dec 2026 · **coverage STOP retained; feasibility rows only; no phase computation**

## Task, base and next action

- **Task ID.** `compute/20261219-68` addenda 2 and 3, card
  `tasks/compute/20261219-68-paperc-prior-reliability-by-phase.md` from fetched
  `origin/coord/coordinator` **`d0861db58258c538de21434dcaf65018ff2e0897`** (addendum 2
  `01:18` and addendum 3 `01:22` read). Research main fetched at
  **`66f9a4c13ce53e0a57d1a4552a00bd1eab09eb91`** (clarified §4I read; prior coverage report
  `bf65f5a33` accepted before these addenda). Pause/holder checked again: owner pause
  marker absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched
  `origin/coord/coordinator:COORDINATOR` names the same session; `STATE.md` RUNNING.
- **Next action stated before work.** Keep the fixed phase rule (§4I: early/middle/late by
  pre-action fraction of the original run cap spent, boundary to later bin) and fixed price
  (0.1 σ_node per charged run) as stated; add to the Step 0 coverage table, without scoring:
  (a) coverage of a 25%/75% cut-point sensitivity; (b) feasibility of a development comparison
  of a fixed mixture and a linearly decaying task-prior weight relative to History-only; and
  state explicitly whether released records give **runs spent before each decision**, not
  only proposal index. No B GPU/CPU, no host session, no remote job, no new collection, no
  scoring; `-63` untouched.
- **Result.** **All three new checks remain blocked by the same missing per-row records.**
  Released/committed records do **not** give runs spent before each decision, so neither the
  fixed thirds nor the 25%/75% sensitivity is covered. Committed L1 fold prior and
  History-only **prediction vectors** exist for all 2,141 soft rows (12-bin, sum 1), so
  algebraic mixtures can be formed, but the development comparison/scoring/tuning is not
  feasible from released records because heldout outcomes/increments and the pre-action
  spent fraction are not released/covered. No scoring run. Coverage STOP stands for Science.

## Addendum 2/3 coverage rows (append to the Step 0 table)

| Needed element | Released/committed record (commit, path) | Covered? | Feasibility / gap |
|---|---|---|---|
| **Phase variable: runs spent before each decision** | Committed M1 rows (`coord/compute f5dd92c71` `reports/20261216-10-m1/cpu/d3ultra/d3ultra_rows.jsonl` etc.) and fold baselines (`232ed4234` `reports/20261216-12-fold-bundle/remote/folds/baselines_fold{0,1,2}.json`) contain `proposal_id`, `instance`/`node`/`fold`, and forecast vectors only. Schema code: `kev_fold_materialize.ROWS_FIELDS` includes `features`; `kev_fold_inputs.HISTORY_FEATURES` includes `budget_frac_left`, `budget_index`; W2 docs: `budget_frac_left = 1 − worker_runs_used/W`, W=20 worker runs per campaign (sweep stop rule); trial index can overstate runs used after precheck/skip rows (`docs/r1/reports/W2_STOP_RULE_20261114.md`, `W2_BUDGET_FIELDS_20261109.md`). | **NO** from released/committed records | **Only the proposal sequence number (`proposal_id` suffix `:tNNN`) is in released rows; it is not runs spent** (skipped proposals spend no run; addendum 3 and §4I clarity). The feature fields `budget_frac_left`/`budget_index` live in the `heldout.jsonl` row schema and raw dev inputs, which are **not committed/released** (role file hashes `8293b0fe…`, `8b86a0da…`, `7c2e3f3f…`; `dev.inputs.jsonl` local cleared copy sha `6e9f4355…` is not committed and not read here). Original cap W=20 is published; the per-decision runs-spent denominator is not in released rows. |
| **(a) Sensitivity cuts at 1/4 and 3/4 of pre-decision budget spent** | Same phase field/row schema as above | **NO** | Requires the same pre-action runs-spent fraction `u` (cuts at 0.25, 0.75; boundary to later bin); released rows have only proposal index, so the sensitivity is not covered. It can be checked only after the same L1/M1 pre-action spent fraction rows are released and covered. No scoring performed. |
| **(b) Fixed mixture vs linearly decaying task-prior weight relative to History-only** | Committed fold baseline vectors: `coord/compute 232ed4234` paths `reports/20261216-12-fold-bundle/remote/folds/baselines_fold{0,1,2}.json`: `training_prior` 733/693/715 rows and `history_only` 733/693/715 rows = 2,141 unique soft rows; each vector is 12-bin and sums to 1; same keys. §4I clarity: `p = w p_prior + (1-w) p_history`, constant `w` chosen on separate source roots, decaying `w = 1-u`, retain pure forecasts, track prior keep counts/incumbent quality, same frozen `selector_ranking.py` rule at price 0.1 and same actions. | **Partially: prediction vectors committed; development comparison/scoring/tuning NOT covered** | Committed vectors suffice to form exact fixed-mixture and decaying-weight **probability vectors** for coverage/feasibility only. Scoring/RPS/calibration/utility and tuning constant `w` on separate source roots require heldout outcomes/increments rows (not committed; increment rows sha `ab772e7b…`, heldout hashes above) and `u` (not in committed rows); M1 records must not fill missing L1 records (§4I clarity). No scoring until Science scope and tuning support are established. |
| **What approval would be needed** | Science scope review of the minimum development-only join; release/stage L1 heldout rows (`heldout.jsonl` role files) + `increments.jsonl` + pre-action features (`budget_frac_left`, `budget_index`, cap W=20) with hashes; authorize tuning constant `w` on separate source roots; keep pure forecasts; same price/rule/actions; no M1 substitution. | — | With those released/covered, `-68` can compute thirds and 25/75 sensitivity and the fixed-mixture/decaying-weight comparison as descriptive tier 1, Mac CPU only; otherwise coverage STOP remains. |

## Code/spec provenance checked

| Path at `origin/main` `66f9a4c13…` | SHA-256 |
|---|---|
| `r1/c3/selector_ranking.py` | `2654d81d96db9b43f52baa757e29be0f120b94a4c2eec513f8d18b4933735ceb` |
| `r1/c3/kev_fold_inputs.py` | `832c2bda5ded83a471b612e0817c3bcd7d7cc4413bfbe71a7e1bcbc674bfc587` |
| `r1/c3/kev_fold_materialize.py` | `dbae0cfddbd7cabad5e39ba81d367814d1c96e71b419b3e43ee7c2d455a84a95` |
| `docs/r1/reports/W2_STOP_RULE_20261114.md` | `127b716b2b736f2c4ac3746a1f02392de1ca35676a165d1c85e7a1de351778d9` |
| `docs/r1/reports/W2_BUDGET_FIELDS_20261109.md` | `45caa730f0f3e506cb22a09e51a2daaeebd32fb78ddf715c7e013ba3dc9e8e9d` |

- Price remains fixed at 0.1 σ_node per charged run (`selector_ranking.py` `PRICE_UNITS=0.1`,
  `m1_table.py` sha `d3a56669…`); phase remains fixed at pre-action fraction of original cap
  spent, thirds with boundary to later bin (§4I B·Prior clarity addendum).
- **No scoring, no fitting, no new read of uncommitted data, no remote job/host session, no
  canonical edit.** Only committed report/vector files and code/spec hashes were inspected;
  vector shape (12 bins, sum 1) and same-key coverage were checked without scoring.

## Running work preserved (`-63`), slots and next

- Live as of 2026-12-19T00:27Z: deepthought2 `pbc-20261218-63c-continuation` (%2 PID
  2646823), `pbc-20261218-63c-watch-2` (%4 PID 2664232), `pbc-a4c-anchor-2` (%0 PID 2633041);
  Mac `pbc-20261218-63c-relay` (%77 PID 77734). Watcher `00:15:54Z` iteration 47:
  `complete_attempts=136`, `attempt_dirs=137`, `pair_checks_pass=45`, `pair_checks_nonpass=0`,
  `retried_arms=0`, `stopped_terminals=0`, `last_verified_campaign=digits_mlp__s11100045`,
  `pair_hours_used=7.967237281468179` of `243.313125`, `return_code=null`, `services_alive=2`;
  relay `00:23:07Z SHARED_VERIFIED files=70`. `-63` untouched; no audit started.
- Report slot `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`
  reused clean detached at fetched `origin/coord/compute` tip after `--check-reuse` passed;
  pushed `HEAD:refs/heads/coord/compute` without force. Zero new worktrees/local branches;
  counts 321/32 and 24/20. Inherited local name `compute-20261209-round155` @
  `b787b04b9bc52df53fcedafec55c928a1e639bcf` remains in worker home with WIP preserved;
  dependency for Coordinator collection after acceptance. Tier 1; no science/technical
  signature; report on `coord/compute`.
- **Next:** `-69` addenda 1–3 (design + measured small pilot on §4I grid, Mac CPU only) while
  `-68` waits on Science coverage/scope; `-63` always first.
