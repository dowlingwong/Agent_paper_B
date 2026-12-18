# Paper B §4A · confirmation F, X, L · stage record v1

Case 20261218-b-4a-confirmation-v1. Design v1.0 (case 20261216-b-4a-matched-design-v1, ACCEPT 16 Dec), branch F − X with M and T omitted and X reduced (pilot stage v10), planning N accepted on 18 Dec (case 20261217-b-4a-variance-pilot-v10-result, PLAN row R1-B-4A-VARIANCE-PILOT-RESULT). Nothing is reserved or launched.

## 1. Operation and what one ACCEPT covers (R1-BC-STAGE-SCOPE)

| Step | Content | Done by |
|---|---|---|
| Run | 329 new starts, 47 per task, seven T0 tasks, arms F, X and L on every start: 987 campaigns; the first start (3 campaigns) as production check (section 6), then the rest | Compute |
| Publish before audit | digests of all forecast ledgers | Coordinator |
| Audit | ten paired seeds per start at the start configuration and at the three final configurations: one audit, 10 × (329 + 987) = 13,160 fits, no repeat | Compute |
| Publish before analysis | the audit seal (digests only) | Coordinator |
| Read and analyse | once, the frozen `a4_confirmation_analysis.py` with its bound receipt; the Coordinator reads only the receipt-bound result and the three released exports (accounting, switch, exposure) | Compute runs, Coordinator reads |
| Publish | stage record, pins, receipts, all digests, seal, analysis result and exports, costs, every failure, whatever the result | Coordinator, then one Science verdict on the released result |

Under the author's rule of 16 Dec this covers running, scoring, reading the prescribed result, analysis, report and publication of permitted products. No other read: campaign ledgers, audit records and caches stay sealed; no selection or relabelling after any outcome.

## 2. Design, unchanged

Primary: equal-task mean F − X of Y (mean oriented final-minus-start audit difference over ten paired seeds, divided by the fixed task σ_node), two-sided 95 % Welch–Satterthwaite t interval, at 0.05; decision language at the ±0.20 margin. After a positive primary, F − L as a one-test Holm family at 0.05; otherwise descriptive. Sensitivities: paired within-task whole-start bootstrap, leave-one-start-out, leave-one-task-out, influential loss; task-specific variances reported (the pilot showed tabular_mlp with about 64 % of the summed variance; this triggers no resizing, exclusion or reweighting). Missingness by task, arm and cause; worst/best bounds only with prospective finite metric bounds. Every pilot start is excluded. Prediction: positive F − X.

L is the locked fitted G2 LADDER of the design (constants `4f5f686b…`, c per task, every valid proposal once, no verification, no forecast). In the pilot it did not run. Deployment derives its template from the released stage-a environment (`d3_templates.L`: the pilot `d3` block with `stage = "a"` and the released stage-a arm set incl. `LADDER`); no new scientific parameter.

## 3. Roster and exposure, frozen

Roster `build_confirmation_roster(329)`: file `eefe6f51a33da35db2569b8f354c5c4f5008c6b0046670aa534d052c078a6c49`, canonical `604e0ba9e085750991c538d853f657070c1fc728f6f9cacccca43048d1327c59`; starts 11,100,001–11,100,329, audit seeds 11,200,561–11,203,850, balanced six orders of F, X, L, 47 per task. Built twice independently (Local, Compute), byte-equal. Scan: 110 published registries and 41 further blocks (pilot, LeadingOnes, A5, gate, C1, T1): 0 hits.

Training-exposure map `exposure_map.json` `99fcc87cc42a68977db5bb7874b5b7c2c555fcdb7e10517370242bdecbff6dcb` (Local -58, no sealed file opened): all seven tasks are in the training data of F, X and L; F's edit keys are known per task (primary keys-only map `0d6f3fd6…`); X's and L's edit-level exposure is unknown from their manifests; whether a given future confirmation edit had a training row is classified at analysis by the frozen keys-only map. Interpretation stays deployment value on familiar tasks.

## 4. Code and deployment

Code: main `18d745b3a59b97f127e8bbd3045a2fde255e9e91` (pilot code plus Local -56 readiness and the pin builder; matched full suite 0 new failures against 123 base ids). Deployed files: the pilot's, plus Local's patch `8fccf39aecd0de11c1a19469c4b3bb6f59c838efcdcda3c4aafd5ea93ff79e60` (N and arms from roster and pins, no 2,240-fit cap, durable roots from pins): `a4_job.py` `de3cc563…`, `a4_start_check.py` `978fab44…`, `launch_wrapper.py` `0b671b52…`, `start_first_pair.sh` `285ecb60…`; all others keep the pilot digests (`lease_runner.py` `ba59d6d2…`, `allocation_scope.py` `f235e87c…`, `run_audit.sh` `4dd54683…`). The pair check of the batch already compares every pair of the arms present (F, X, L). F, X, G2, harness, proposer, donor-count and fold pins unchanged from the pilot.

Roots: `/var/tmp/pbc-20261218-59-a4c` on deepthought2 (local disk), verified copy `/work/dwong/pbc-20261218-59-a4c/campaign-copy` on deepthought. Both built and dry-run (start check and batch `--dry-run`, 987 manifests) by Compute -59; the pilot roots are untouched. Pins are rebuilt with `a4_pin_builder` from the roster and the limits of section 5 before any start.

## 5. Limits (pilot rule, scaled by 987/112)

| | First attempts | Retry column (10 %) | Hard total | Central (pilot actual × 987/112) |
|---|---:|---:|---:|---:|
| Pair-hours | 221.19375 | 22.119375 | **243.313125** | 89.1 |
| Charged runs | 19,740 | 1,974 | **21,714** | 19,370 |
| Manager requests | 78,960 | 7,896 | **86,856** | 28,746 |
| Audit fits | 13,160 (first start 40) | none | **13,160** | 13,160 |
| Audit CPU-hours | 33.68 | none | **33.68** | 2.90 |

`bounded_pair_hours_per_campaign` 0.224107; max two attempts; a retry only for lost service or transport; no stacking with CPU-admission retries. Storage: 1.91 GB and 391,370 entries free required per root, available on both. Hardware: the two L40S of deepthought2 (card 0 proposer, card 1 sidecar), CPUs 80–87, one campaign at a time; the audit on deepthought2. L uses the proposer and manager like F and X but no sidecar or verification; its cost was not measured, so the F/X rates are the basis. Central time about 3.7 days of the pair; the hard total is a ceiling. The ceiling is a budget decision of the author; their answer is recorded before any start.

## 6. Checks, stops and order

First start `digits_mlp__s11100001`, arms in roster order: an outcome-blind technical check (three COMPLETE, the three pair checks pass, fallback count, copy verified both hosts, no metric in any public file); the continuation only after the Coordinator accepts it. It is the first production run of L.

Kept from the pilot, all binding: lease check counting our own services (amendment 1); every scope lives under an anchor session; durable copy per pair, and at the end the relay's `--finalize` (final list and FINAL.json on both roots) before the audit (lesson of amendment 2); forecast digests published before the audit; one audit per root, `audit/*/out` marks the start, no repeat; any fault stops the audit unless the worker reports a training failure; no start after a host restart without a new decision; more than 1 % fallback forecasts stops; any digest that differs stops; history or start files differing between arms before their first differing action stop; a missing audit seed or a run limit stops; scientific failures kept, never retried; missing primary evidence withholds the verdict. Closed reads stay closed (gate, C1, A5 forecast file, digits Q2 freeze); D.3c stays P2.

Analysis step: `cmd_summary` is pilot-only and is not used. After the seal is published the Coordinator releases one run of `a4_confirmation_analysis.py --receipt` on the root; it refuses without PLAN row `R1-B-4A-CONFIRMATION`. The analysis does not take the seal commit itself; the Coordinator checks the seal's publication before releasing it (as in the pilot).

## 7. Request

ACCEPT of this stage as one operation (sections 1–6), with the limits of section 5 subject to the author's budget answer. If you see a reachable blocker, name all of them at once with trigger, consequence and smallest remedy; ordinary engineering advice together with ACCEPT.
