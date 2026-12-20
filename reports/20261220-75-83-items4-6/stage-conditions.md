# §4F 8h r3 final · stage conditions (Science ruling item 4) · evidence

- Card: compute/20261219-75, add. 83 item 4. CPU only. No host contact, no §4A access, no study outcome read.
- Research tip examined: `03b67c8d3f6f3d955801214b9f6b9ed399c04c13` (code identical to `808ae025d`; it adds the fixture tests). The final rebinding (add. 83 item 1) restates every digest at the final tip.
- Status words: **bound** (defined in code or a pinned record, with evidence here); **pre-entry** (defined; its receipt can only exist before K or before qualification, item 5 checklist); **open** (needs a Science decision or design, stated as a proposal).
- Evidence files in this directory: `scan44.py`, `scan44.json`, `equiv.py`, `equiv.json`; tests in `r1/tests/test_b4f_stage_fixtures.py` (new, 12 tests).

## 1 · Exact refit recipe

| element | value | where |
|---|---|---|
| arms and selection | K = Kev-Decision lr 1e−4 (one-step utility at price 0.1); P = Kev-Pred lr 3e−5 (mean RPS). Locked, never reselected; same base and recipe for both | `b4f_roster.py` 76–79, `validate_locked_refits` 596–650 |
| inputs | source-only L1 development splits only (`_REFIT_SPLITS`); K and P must share `inputs_sha256`; lineage disjoint from every evaluation and exclusion set | `b4f_contracts.bind_source_only_refit_inputs` 241–308 |
| split | one hash order per task: first root calibration, second validation (early stop), remaining seven SFT; 8 / 8 / 56, 72 roots | `split.json` `9231cdc1…`, reproduced by `split.py` (8h r3 §6) |
| schedule | five epochs, effective batch 16 (two microbatches of 8, mean-loss weights by size, last partial batch kept), warmup 5 % of planned updates, checks at step 0 and every quarter epoch | `b4f_refit.schedule` 74–81, `microbatches` 129–136; tests `test_freeze`, `test_partial_batch` |
| optimiser and recipe | RPS+CE, AdamW zero decay, head lr 0.001 / token 0.0001 from grid recipe `86fd9e9f…`, norm clip 1, cosine | 8h r2 README (recovered recipe); `test_fit_settings` |
| checkpoint | earliest minimum validation RPS including step 0; patience 2; ties keep the earlier step (strict `<`) | `select_checkpoint` 103–119 |
| calibration | one temperature, golden-section on log T in [0.05, 20], 80 updates, both points re-evaluated every update, then the midpoint; ties go to the lower bracket and the lower T (§3) | `fit_temperature` 35–71 |
| determinism | seed 0 for random, numpy, torch before model construction; float32; deterministic algorithms; no cudnn benchmark; no TF32 | `initialize_fit` 139–152 |
| gate | 2 GPU-h own ledger, one attempt each, consumption record before, terminal receipt with `weights_sha256` after; loaded-weight gate before order 0 (receipt = arm pin = routing = published digest, K ≠ P) | `b4f_guards.B4FRefitGuard` 992–1200, `B4FLoadedWeightGate` 1619–1756; executor refuses K/P without a terminal receipt |

**Pre-entry (before K):** rendered split and label manifests, ordered features and bins, optimiser group receipts, the GPU fit wrapper and its equivalence to this CPU reference, environment lock, both rendered refit manifests and the independent CPU implementation (ruling item 5).

## 2 · Comparator definitions and boundary fixtures

- **Primary:** K − P, equal-task mean of per-task mean paired differences, each divided once by the frozen task sigma; two-sided 95 % Satterthwaite interval. **References (descriptive):** K−L, K−X, P−L, P−X, L−X (`b4f_analysis.py` 41–45). Margin 0.20, alpha 0.05 (`b4f_roster.py` 73–74).
- **Boundary semantics** (`_position` 149–170), on the quantised endpoints: contains zero iff `low ≤ 0 ≤ high`; above zero iff `low > 0`; below zero iff `high < 0`; above +0.20 iff `low > 0.20`; below iff `high < 0.20`; otherwise spans.
- **New fixtures** (`test_b4f_stage_fixtures.py`, all pass):
  - a lower bound exactly 0 contains zero and is not above it; an upper bound exactly 0 contains zero and is not below it;
  - a lower bound exactly 0.20 spans the margin (not above); an upper bound exactly 0.20 spans it (not below);
  - one quantum (1e−12) above 0.20 is above;
  - quantisation is 12 decimals and applies before the comparison (`_q(0.2 + 4e−13) == 0.2`); a non-finite value raises;
  - a non-estimable inference has no position;
  - **ties:** all-equal K and P in one task → that task degenerate (variance 0) → contrast `DEGENERATE`, no interval, no position, `zero_difference_pairs` = 3; some equal pairs are counted and leave the estimate unchanged; a missing endpoint → `MISSING_ENDPOINT`, no planned interpretation.

## 3 · Temperature recurrence and tie handling

- Recurrence and ties as in §1, row "calibration". New fixtures: a flat objective (uniform logits, every comparison ties) returns exactly 0.05; the recurrence evaluates 2 + 2 × 80 + 1 = 163 points, all inside [0.05, 20].
- Deployment: K/P priors are served as fitted; the executor records `temperature_applied: False, bin0: as_served` (`b4f_executor.py` 731), so calibration is applied once, by the server (`server_probs`).
- The proposer's sampling temperature is the D.3 manifest value passed through unchanged (`b4f_proposals.py` 555–558); it is not a refit quantity.

## 4 · Reduced calibration workload and coverage (open: proposal)

- Inherited (8h r2): four rows isolated / AB / BA at T 3,059 (reservation 3,084) and controls at 523 (548): **3 × 3,084 + 548 = 9,800 s**, separate non-study funding. The grid crosses eight input ceilings with **five output ceilings** (x clamped to 32,768 − y) and state ceilings 256/512/1,024. **The five output values are not recorded in any inherited record.**
- **Proposal (Science decides):** keep the four rows, the 9,800 s ceiling and every r2 rule; for manager calls set the five output ceilings to **128, 256, 512, 768, 1,024**. Under (b) every manager call has y ≤ 1,024, enforced at serialisation and at ingress (8h r3 §2), and x ≤ 32,768 − y, so the top cell dominates every reachable output. The 128 cell also covers conformance. Refits and the controller keep 4,096 where the frozen design says so; their cells are unchanged.
- **Coverage argument:** the r6 manager cost model is linear with positive coefficients (0.301912 n + 0.0013584 X + 0.028934645 Y), so within the fitted model the measured corners bound the interior. The r2 requirement stands: independent measured dominance for untested intersections, shorter stops, opposite weight and order, resets and negative controls, and no extrapolation from sparse cells. Missing coverage fails closed and reprices before admission.

## 5 · Independent containment at every priced span (open: design conflict found)

| span (×1.25 rows) | 364, 364, 526 | 30,604 | 120 | 4 × 30,604 | one arm, manager alone |
|---|---|---|---|---|---|
| seconds | ≤ 526 | 30,604 | 120 | 30,604 each | ≤ 5,844.16 (`ARM_BUDGET_NS`) |

- **In code today:** `B4FBudgetGuard` unit deadline U_max = 3,600 card-s (`b4f_guards.py` 36–66). The job wrapper refuses `allowed_job_duration_s` > 3,599 s for **every placement, `ada_lane` included** (`tools/b4f_job_wrapper.py` 230–240). The second, independent path is an HTCondor scheduler limit (`SCHEDULER_JOB_LIMIT_S` 3,599 s).
- **Conflict:** the rows at 30,604 s, and even one worst-case arm (5,844 s), exceed both bounds. On Ada there is no HTCondor, so the second path does not exist there. The result is fail-closed: such a job is refused at binding or stopped at one hour, so the priced envelope is unreachable as built. **No priced span above 3,599 s has an independent containment design in code.**
- **Proposal (for Science and the Coordinator; Compute implements once decided):**
  - per span: a pre-armed absolute deadline F = t0 + 4 + T (8h r2 liability terms: dispatch jitter ≤ 1, grace 3, escalation 2, driver drain 10, confirmation 3, skew and billing ≤ 2);
  - path 1: the in-job dead-man with the per-span T from the PLAN row instead of the fixed U_max;
  - path 2 on Ada: an independent watchdog outside the job's process tree, either a transient user scope with a runtime maximum or a separate pidfd watchdog started before the job. Each path must be proven alone at every span (r2 text).
  - The wrapper's 3,599 s rule becomes per-placement: unchanged for HTCondor, the PLAN-row span for `ada_lane`.
- 526 s, 364 s and 120 s spans fit the current bounds; the conflict is for the 30,604 s rows.

## 6 · Exposure eligibility

- **The 44-seed / 88-match scan resolved against the exact registry multiset** (`scan44.json`, `scan44.py` at the tip):
  - registry inventory recomputed at the tip by `b4f_contracts.registry_inventory()`: **110 entries, digest `930c4164699c6b705ad900f810e65fc54543b2ad86afcc7f7b0eaf0d1a414a1b`**, equal to the bound constants;
  - seeds: 4 qualification starts **6210, 6211, 6212, 6214** and 40 audits **6791–6820, 6831–6840**;
  - **88 matches, multiset identical to the preserved 8h r2 `exposure.json`** (`178542b6…`): each seed hits exactly `D3 declared instance` or `D3 declared audit`, and `Paper C registry/extension: claim:esyn_rng_root:recorded`; no §4A block hit; the re-run collision check fails exactly as preserved.
  - **Lineage:** the starts are D.3 instance seeds; each audit seed is a D.3 audit seed of one of them (6210 → 6791–6800, 6211 → 6801–6810, 6212 → 6811–6820, 6214 → 6831–6840).
  - **Paper C:** the range is the index range [0, 9,999] of `esyn_rng_root`. Paper C's registry states these indices enter only `SeedSequence([60001, world, i])`, so the streams are disjoint by construction. This is a numeric match, not shared randomness.
  - **D.3:** real reuse. These are the D.3 instances and audits, whose outcomes D.3 reported (§7).
- **Production blocks:** starts 11,300,001–11,300,364 (364) and audits 11,400,001–11,403,640 (3,640) **PASS** against all 110 registries and the §4A pilot and confirmation blocks, and do not meet the qualification seeds. The primary estimand uses only these new starts.
- **Open for Science:** whether qualification and rehearsal may replay the four D.3 instances (replay eligibility). These are engineering gates, not the estimand, but their D.3 outcomes are known. If not, new qualification seeds are drawn from a fresh block and scanned the same way.
- **Pre-entry live checks** (item 5): exact live multiset equality, §4A and production exclusions, empty private B allowlist, no C state, no relay writes. Rules and checks: `b4f_contracts.py` 171–238 (`validate_excluded_sources`, `check_actual_exposure_disjointness`; families `4a_pilot`, `4a_confirmation`, `d3`, `d3c`, `prior_development`) and 504–596 (shared-baseline identity, baseline keys kept out of consumers); `b4f_consumers.py` (consumer isolation). No live clearance is inferred from this CPU scan.

## 7 · Prior-exposure chronology

- Prediction r4 committed 22:02:47 CET 19 Dec (`034b15561`), before 8g (`e29c55f45`, 22:04:23) (8h r2 verification list).
- D.3 records on the qualification seeds predate both. Compute reports name s6210 from 30 Nov (`reports/20261130-07-d3a-monitor-g5-audits.md`, a trial-level error classification only). Per-seed outcome tables (success, keeps, worker runs) for s6210–s6214 appear from 9 Dec (`reports/20261209-129-…` to `20261209-154-…`, D.3b chunks). They concern the qualification and rehearsal seeds only (§6).
- No outcome of K or P (refits that do not exist yet) and no outcome on the production blocks exists.
- Revision 5 is rebound to the final code and published by the Coordinator before qualification (ruling).
- **Open:** Science notes "prior scientific exposure remains unverified" for the estimand family. Compute has no record of a K−P or Kev-Decision vs Kev-Pred terminal-gain outcome on the seven T0 tasks. An independent check of the inherited PLAN read rows (`R1-GATE-PRIMARY-READ-COMPLETE`, `R1-ABLATION-INVENTORY-SCOPE`) is for the Coordinator.

## 8 · Final-code endpoint equivalence to the quoted executor and runner

`equiv.json` (`equiv.py`): every block r5 quotes verbatim (11 blocks, from executor `41d68e8b…`, runner `c6cfbd6c…`, analysis `526d2aec…`, adapter `ca398881…`, accounting `a4c2cbcf…`), checked against the tip.

| quoted block | at the tip |
|---|---|
| analysis 226–380 and 419–435; adapter 476–479; accounting 235–252 | **file byte-identical**, block verbatim |
| executor 220–223, 506–561; runner 1106–1136 | block verbatim (moved) |
| executor 111–140 (`_B4FLimitedWorker`) | adds an invocation meter (add. 68). The charge and `_checked_worker_result` are unchanged. Endpoint-neutral |
| executor 787–899 (arm terminal) | adds two STOP classes that turn COMPLETE into STOP: `worker_accounting` (meters disagree) and `proposal_accounting` (missing usage or unreconciled sends, add. 83 item 3). They **suppress** an endpoint (no replacement), never change its value. Adds `proposal_calls` and harness fields. The terminal write is unchanged (now lines 1480–1481) |
| executor 1131–1299 (audit) | adds `harness` records to the audit output. Endpoint-neutral |
| runner 1038–1081 | journals `lane.campaign_start` before each arm (runner 1085). Endpoint-neutral |

- **Orientation:** audit gain = final − start metric per audit seed, of the task's registered metric (`val_score` / `val_auc`, higher is better); no sign flip; ten gains per start or `AuditStop` (executor 1864–1871).
- **Seven frozen scales:** `sigma_node` for the seven primary tasks from LADDER constants `4f5f686b…` (roster 721–770), positive and finite (analysis 302), each mean divided once (analysis 360). Unchanged (analysis byte-identical).
- **Quantisation** 12 decimals; **degeneracy:** n < 2, missing or non-positive variance → DEGENERATE; only `worker_runs` or `llm_call_cap` endings are eligible. All in the byte-identical analysis file.
- **To state in r5 (rebind):** the two new STOP classes, which r5 §2's "failures are preserved, no replacement" already covers in substance.

## Not resolved here

§4 (output ceilings), §5 (containment design), §6 (replay eligibility of the four D.3 instances) and §7 (estimand-family exposure) need decisions before the final candidate can claim them. Everything marked pre-entry stays in the item 5 checklist.
