# compute/20261219-68 addendum 4 — amended record for Science (projection, mixture, analysis; no scoring)

for: coordinator / science · 19 Dec 2026 · **record prepared on the Mac only; no real outcome, label,
increment or prediction value opened, no scoring/tuning, no host work**

## Task, base and next action

- **Task ID.** `compute/20261219-68` addendum 4 (P1, Paper B phase-wise prior/Kev/History-only
  diagnostic; tier 1 preparation/coverage, no scoring), card
  `tasks/compute/20261219-68-paperc-prior-reliability-by-phase.md` from fetched
  `origin/coord/coordinator` **`3a8cc9a5a61fe2e7b321455e8ebd7e625c9055dd`** (addendum 4 read;
  Science ruling `reports/20261219-sci-packets/B68_SCIENCE_RULING.md`, case
  `20261219-b-phase-prior-coverage`, request digest `9eba75ea…`). Authority/changed inputs:
  `origin/main` **`66f9a4c13ce53e0a57d1a4552a00bd1eab09eb91`**, runbook §4F/§4H/§4I (P1 B Prior),
  `canon/PAPER_B_PLAN.md`, `canon/SCIENTIFIC_AUTHORITY.md`. Compute base
  `origin/coord/compute` **`10d9b4a3f0e2641b83940f73ce5fedf4100b6c08`** (`-69` addendum 4
  delivered there; fetched again at delivery).
- **Pause and holder checked first and again before delivery.** Owner pause marker
  `/Users/wongdowling/Documents/agent_paper_B/.work-edits/paperbc-flow/PAUSED` absent;
  `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched
  `origin/coord/coordinator:COORDINATOR` names the same Claude Code session; `STATE.md` RUNNING
  under the 16 Dec owner restart. No pause or holder blocker.
- **Next action stated before work.** Prepare the single amended record Science asks for, on
  the Mac only, without opening outcome/label/increment/prediction content: (1) hash-pinned
  L1-only projection spec with unique task/root/descendant/fold/edit keys, eligibility,
  lineage, source inventory (including all 27 Kev prediction locations and host-only blockers),
  budget/phase conversion and join/missingness checks; (2) mixture spec with aligned 12-bin
  mixture before the frozen selector at 0.1 σ_node, pure forecasts and Kev retained, constant
  `w` tuned on disjoint source-root families vs `w=1-u`, lineage/training-only prior/past-only
  history and frozen Kev selection; (3) analysis spec/code on synthetic rows only, outputs
  schema, Mac CPU cap, retries and STOPs. No scoring, tuning, release, new access or host work;
  `-63` first and untouched.
- **Next after this report.** Coordinator submits `reports/20261219-68-amended-record/` to
  Science. No scoring or tuning runs until Science scope ruling and a PLAN row name the exact
  operation, released host-only files (or authorized Mac-local access) and budget; `-63`
  continues first.

## Result (five lines)

- **Amended record delivered; no data opened or scored.** `reports/20261219-68-amended-record/`
  contains `PROJECTION_SPEC.md`, `MIXTURE_SPEC.md`, `ANALYSIS_SPEC.md`, machine-readable
  `sources_manifest.json` (103 entries: 19 Git-readable, 1 Mac-local cleared folds copy, 70
  host-only, 13 Mac-local M1 files explicitly excluded from substitution) and
  `kev_fit_inventory.json` (all 27 fits), plus tested analysis code, tests and outputs schema.
  No real L1 row/outcome/label/increment/prediction content was opened; no host query, host
  CPU, remote job or scoring was performed for -68.
- **Projection spec (L1-only, Mac-local, hash-pinned).** Defines keys `task_key=task` (8 tasks),
  `root_key=root_id` (72 starts, 24 held-out/fold), `fold_key=fold`, `descendant_key=proposal_id`
  (5,055 unique rows), `edit_key=sha256(["paperb_l1_edit/v1",task,canonical_edit_text])` (plus
  exact-match key for the 940/535 repeat splits; pinned main parser `a4_exposure_map.py`
  `2c414f8f…`), eligibility (2,141 soft rows; 2,914 duplicate/unlabelled retained as
  unsupported; no M1 substitution or imputation), and lineage (folds/manifests/L1 audit
  manifest `8e7af9b1…`, 72 roots, 2,003 linked root-level descendant groups). Pre-action
  charged runs/phase: `k = round(20*(1 - budget_frac_left))`, `u=k/20`, cap W=20 (trial backstop
  40), remaining budget `budget_frac_left`, remaining runs `20-k`, prior keeps
  `keeps_so_far`, incumbent quality `recorded_gain_z`; verification requires integer k within
  `1e-9`, `k ≤ budget_index-1`, monotone per campaign ordered by `budget_index`, increments 0/1
  (verify 2r; >2 STOP unless reconciled), never using proposal/trial index as runs spent.
- **Host-only blockers listed (no host work authorised).** Mac-local projection cannot be
  built from released/Git files alone: (a) fold role rows including `heldout.jsonl`
  (5,055 rows) exist only on deepthought `/work/dwong/paperb/kev_fold_inputs_v1/attempt-04/fold-{0,1,2}/`
  and TASL-7 selector-third input copy; (b) `increments.jsonl` (`ab772e7b…`, 5,055 rows,
  2,141 with_increment) exists only at `/work/dwong/paperb/kev_fold_increments_v1/attempt-01/`
  and the TASL-7 input copy (only manifest `50c2376c…` committed); (c) **26 of 27** Kev
  `heldout_predictions.jsonl` and fit reports are only on **TASL-7**
  `/home/dowling/r1_tracks/pbc-20261216-12-kev-fold-fit/runs/<run>/` and the verified
  **deepthought** copy `/work/dwong/kev-fold-fits-20261217/runs/<run>/` (27/27 copied and
  SHA-256 verified 04:12:48Z, `COPY_SUMMARY` `d5acf358…`); only `fold0 lr=1e-5 seed=0` is
  committed (`3a8160d4c`, `c79a84aa…`); all 27 exact paths/prediction/report hashes are in
  `kev_fit_inventory.json`; (d) row-level descendant linked-group membership is not in the
  published fold rows (root-level groups available; ledger replay/extra mapping would be
  needed); (e) the L1 bundle has exactly 72 roots, so a disjoint tuning family requires the
  proposed fold split (below) or fresh separately authorised roots.
- **Mixture and analysis rules pinned (for Science).** `p=w p_prior+(1-w)p_history` on aligned
  12 bins before the frozen selector at 0.1 σ_node per charged run; pure forecasts (w=1,0) and
  Kev retained; Kev selection frozen from `attempt-03` (`3d50bb07…`: Kev-Decision `lr=0.0001`
  primary, Kev-Pred `lr=3e-05` secondary, seeds 0–2 replicates, no re-selection). Proposed
  disjoint source-root families: **tuning = fold-0 held-out roots** (24 roots, 8 tasks×3,
  733 rows), **scoring = fold-1 + fold-2 held-out roots** (48 roots, 8 tasks×6, 1,408 rows);
  all 72/5,055/2,141 still projected and join-checked; pure forecasts also reported on full
  72; if all 72 must be scored as mixtures, fresh roots are a blocker. Tuning objective =
  minimum task-equal mean RPS, equal rows/root and roots/task, tasks equally; grid
  `w∈{0,0.05,…,1}` (21 points), tie tolerance `1e-12`, ties → smaller `w`; compare against
  `w=1-u`. Analysis: `u = charged runs spent/20`; exact thirds and 25%/75% cuts with boundary
  to later bin (`3k<20/<40` and `4k<20/<60`); paired RPS, positive/no-effect reliability
  calibration (10 bands), directional execute/keep changes, `B=Σ_keep[d_z]_+`,
  `H=Σ_keep[-d_z]_+`, `M=Σ_discard[d_z]_+`, `C=0.1*charged`, `U=B−H−C` (raw units too),
  agreements/failures/unsupported retained, endpoint denominators and phase coverage,
  overlapping-root sensitivity, paired root resampling within task with descendants together
  (2000 draws, seed 20261219, equal task weights); Mac CPU hard cap 10 CPU-minutes, 1 attempt
  + 1 infrastructure retry before output only, explicit STOP list; no CPU-admission rule.
- **Code, tests and schema (synthetic rows only).** `phase_prior_analysis.py` sha256
  `3be247c11e371d279be611e7cb059aac87e1c7b895240a22a88a65ede7048d2a`;
  `projection_checks.py` sha256 `7509dcc5d23ddcaed74ef590cc710b46a0e12bacc007073c0a1395cd06736cb8`;
  `test_synthetic_68.py` sha256 `57291761bc16f7be3df6218ce013234f703912dc91404d8b2d9104f1f8db0806`;
  `outputs_schema.json` sha256 `a46ab2deb4be89a4649e6d7e6ed02ba2c6bbcc4c592cbc0a2b11b421d61764eb`.
  **Synthetic tests: 70 checks, 0 failed, 0.15 s CPU** (`synthetic_test_result.json`
  `b956e76b…`; synthetic rows only, no real values read). Tests cover exact phase boundaries,
  invalid conversions STOP, mixture normalization, RPS identities, frozen action layer
  (noop/duplicate skip), aggregation, deterministic paired bootstrap, calibration, B/H/M/C/U
  identity, directional counts, constant-w selection/tie, full output, key/edit-key
  determinism, full 5,055-row synthetic join counts, short-file STOP, phase-conversion
  monotonicity and missingness reporting.

## Evidence files (in `reports/20261219-68-amended-record/`)

| File | SHA-256 |
|---|---|
| `PROJECTION_SPEC.md` | `248a448aa796b25998ac45e6e0ec74551b5bc770de7534e8d03261938f0c81c9` |
| `MIXTURE_SPEC.md` | `55db5ba986b54b0c5d368f4a36366efe81dc34964d12a1fc369ffaa3988b2810` |
| `ANALYSIS_SPEC.md` | `a61bbdb0e37abb7041681edce3e6a077c6fef6d2092b90d41c57fc11c0b244ef` |
| `sources_manifest.json` | `9b67a2028e2ca59d8d5a71af2f3d3fbd55dd4eb9827153f98e35854b23e39d82` |
| `kev_fit_inventory.json` | `d5813b138d0aa696ff3c0b665c39fc010e8e20c97ea5026356c61afb681b5c7d` |
| `phase_prior_analysis.py` | `3be247c11e371d279be611e7cb059aac87e1c7b895240a22a88a65ede7048d2a` |
| `projection_checks.py` | `7509dcc5d23ddcaed74ef590cc710b46a0e12bacc007073c0a1395cd06736cb8` |
| `test_synthetic_68.py` | `57291761bc16f7be3df6218ce013234f703912dc91404d8b2d9104f1f8db0806` |
| `synthetic_test_result.json` | `b956e76b942a5c5b831a302fee589b126d948d482f12fe1242f7bb09e51c7933` |
| `outputs_schema.json` | `a46ab2deb4be89a4649e6d7e6ed02ba2c6bbcc4c592cbc0a2b11b421d61764eb` |
| `build_inventory.py` | `ef3f7df5c14df272b66138730113e7ec6e9f9f8847c87dfc50cb59efe4ecd98d` |

Key source-pin hashes bound in `sources_manifest.json`: `folds.json` `88c52535…`; L1 audit
manifest `8e7af9b1…`; fold manifests `594d2590…`/`f2474515…`/`ed2ce856…`;
`fold_inputs_manifest.json` `244b37ed…`; baselines `bf6d366c…`/`fa0ef912…`/`11ff5f76…`;
`heldout.jsonl` `8293b0fe…`/`8b86a0da…`/`7c2e3f3f…`; `increments.jsonl` `ab772e7b…` +
manifest `50c2376c…`; `attempt-03` `3d50bb07…`; committed Kev fit `c79a84aa…`/`5c26da45…`;
code pins `selector_ranking.py 2654d81d…`, `kev_fold_inputs.py 832c2bda…`,
`kev_fold_materialize.py dbae0cfd…`, `kev_fold_selector.py 129758e0…`, `arms.py 4af42c43…`,
`rules.py 308926c9…`, `labels.py 8f2d5569…`, `metrics.py 3c361096…`, `features.py 61309a3b…`,
`a4_exposure_map.py 2c414f8f…`, `W2_STOP_RULE` `127b716b…`, `W2_BUDGET_FIELDS` `45caa730…`.

## Running `compute/20261218-63` preserved (P0, first)

- Live as of 2026-12-19T00:45Z: deepthought2 tmux `pbc-20261218-63c-continuation` (%2 PID
  2646823), `pbc-20261218-63c-watch-2` (%4 PID 2664232), `pbc-a4c-anchor-2` (%0 PID 2633041);
  Mac `pbc-20261218-63c-relay` (%77 PID 77734); continuation rc absent. Watcher
  `2026-12-19T00:45:56Z` iteration 50: `complete_attempts=144`, `attempt_dirs=145`,
  `pair_checks_pass=48`, `pair_checks_nonpass=0`, `retried_arms=0`, `stopped_terminals=0`,
  `last_verified_campaign=openml_breast_w__s11100048`, `pair_hours_used=8.467861628863547`
  of `243.313125`, `return_code=null`, `services_alive=2`; relay `00:43:39Z SHARED_VERIFIED
  files=72 list_sha256=e0a12f6e…`. Handoff file remains
  `reports/20261218-63-a4-confirmation-handoff.md` (no 100-campaign/12 h update due yet).
- `-63` locks, budget, blinding, analysis, resources, watch, pins, STOPs, attempts, limits and
  remote jobs untouched; no audit started; no file of the running confirmation read or written;
  no B GPU/host CPU used (this task was Mac CPU only). No new remote job or DSH submission;
  no journal intent/submitted needed for -68.

## Slots, branches and inherited temporary name

- **Report slot reused:** `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`,
  clean detached at fetched `origin/coord/compute` tip
  `10d9b4a3f0e2641b83940f73ce5fedf4100b6c08`; `python3 -B
  /Users/wongdowling/Documents/agent_paper_B/tools/worktree_budget.py --check-reuse` passed
  immediately before this reuse; report pushed from detached HEAD to
  `HEAD:refs/heads/coord/compute` without force.
- **Zero new worktrees, zero new local branches.** Shared counts unchanged: worktrees
  **321/32** (inherited excess; additions frozen; reserve from 24), local branches **24/20**
  (inherited over-limit; Compute created none). No prune/delete/detach of another worker.
- **Inherited temporary local name (not released):** worker home
  `/Users/wongdowling/Documents/agent_paper_B-workers/compute` remains on inherited local
  branch `compute-20261209-round155` at full SHA
  `b787b04b9bc52df53fcedafec55c928a1e639bcf`, pre-existing staged/WIP changes preserved
  untouched. Remaining dependencies for Coordinator collection after acceptance: pre-existing
  worker-home staged/WIP state and live `-63`; this task delivered no code branch.
- **Tier/review/tests.** Tier 1 preparation/coverage record (no scoring); no Science review
  verdict yet (this record is submitted for Science scope review), no author signature, no
  technical code change (repository code unchanged, no full suite implicated; synthetic
  analysis tests 70/0 documented above). `-63` remains first; next action is Science scope
  ruling on this record, then Coordinator PLAN/stage and authorised host-file release or
  access; no scoring before that.
