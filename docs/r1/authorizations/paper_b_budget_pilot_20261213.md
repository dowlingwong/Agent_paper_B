# Paper B external budget pilot P · unsigned launch declaration

**Draft for review · writer/20261213-17 · 13 December 2026**

Does Kev gain more over a fitted task threshold when both searches can spend
40 training runs instead of five? We have no measurement of that change.
The pilot would tell us whether both policies can use those budgets under
80 proposer calls and how many fresh starts a comparison would need.
It cannot establish an effect.

[PLAN §10](../PLAN.md#10-open-decisions) R1-B-BUDGET-PILOT-COSTING covers costing
only. This draft grants no access, reservation, submission, audit or analysis.
It leaves every D.3 authorization intact. Follow R1-STAGE-APPROVAL,
R1-BC-BATCH-POLICY and [BATCH_EXECUTION §§1–5](../runbooks/BATCH_EXECUTION.md).
Only a fully bound, freshly reviewed, author-signed version published by the
coordinator with its own PLAN entry and execution card can enable P.

~~~text
approved: false
signed_by: null
signed_at: null
phase: paper_b_t0_budget_pilot
purpose: external_development_sizing_only
run_id: <pin>
planning_base: 9ba9d52deac8ae33849ecb316875fbcff9be4f1e
design_commit: 24dea8d209cf81d662d3fdaac9dc77304d8d93f6
design_sha256: 9fa61d84e1c976c38e37336c1b8cba644e5cfc4397424bb747c70a5b5b9381d5
batch_protocol_sha256: 220db673bc1748b7f510f34226c7b3ec9cdb30dec1a5f07dedb56380702ef593
rev7_sha256: 259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af
d3b_reference_sha256: 3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4
arms_frozen_record_sha256: 4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178
constants_file_sha256: 4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93
a5_adapter_head_calibration_sha256s: 6783cfd2d77b6d54ff75b12878799ae1d9c7afbffd9452306e3fa0304057b8e8 df9271c83c0966e87a28e150c7604a0ab41e7a62e16d12eabdc570661690645f 51dc1879d0458af75c8c0e8e9aa58d4c1e31a33342fc9e68c2f2b5bbeb57f551
proposer_gguf_sha256: 2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75
d3a_sizing_anchor_sha256: e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3
paper_commit: <pin>
harness_commit: <pin>
runner_and_command_manifest_sha256: <pin>
audit_code_and_environment_sha256: <pin>
paper_b_seed_registry_sha256: <pin>
paper_c_registry_snapshot_sha256: <pin>
roster_order_seed_map_sha256: <pin>
namespace_and_replay_receipt_sha256: <pin>
stage_manifest_sha256: <pin>
validator_and_tests_sha256: <pin>
ledger_adapter_monitor_checker_sha256: <pin>
deployment_and_service_manifest_sha256: <pin>
isolation_and_charge_receipts_sha256: <pin>
capacity_limits_and_reservation_model_sha256: <pin>
signed_launch_checks_sha256: <pin>
tier_e_review_path: <pin>
tier_e_review_sha256: <pin>
roots: 56
campaigns: 224
roots_per_batch: 8
max_concurrent_roots: 2
cleared_lanes: <pin>
max_total_gpu_hours: 65
retries: 0
analysis: false
release: false
next_stage: false
~~~

Every `<pin>` blocks signature and launch. Bind immutable files by path and
digest in a review bundle. The review covers the exact payload excluding
signature fields and the review's own reference. Record the signed bytes'
digest in PLAN. Verify current authority, launch checks, every digest and
all live limits again at dispatch. Resolve any conflict before signing.

## One start gives four independent resets

Use the [v1.1 design](https://github.com/dowlingwong/Agent_paper_B/blob/24dea8d209cf81d662d3fdaac9dc77304d8d93f6/docs/r1/proposals/PAPER_B_BUDGET_SCALING_20261213.md)
with the [revision 7](D3_PREDECLARATION_DRAFT_20261129_R7.md) T0 generator,
[fixed task margins](../reports/d3_g2_20261127/d3_constants.json) and
[frozen A5](d3b_20261208.md). Keep the original paths byte-identical.
The new runner must implement the pilot's caps, seeds, assignment, charging,
audit and stop rules separately. No D.3 roster, job or retry permission carries over.

Take eight independent fresh development roots per task in the following
batch order. Each root fixes one task, initial configuration and instance seed.
Keep one repetition (0) of each of F5, S5, F40, S40, with all four terminal
audits in that unit. Assign no donors, forks, intermediate caps or extra arms.

| Batch | Task | Roots | Campaigns |
|---:|---|---:|---:|
| 1 | digits_mlp | 8 | 32 |
| 2 | openml_breast_w | 8 | 32 |
| 3 | openml_climate | 8 | 32 |
| 4 | openml_credit_approval | 8 | 32 |
| 5 | openml_ionosphere | 8 | 32 |
| 6 | openml_sonar | 8 | 32 |
| 7 | tabular_mlp | 8 | 32 |

Before any launch, Local must freeze the generator version, master seed,
independent stream keys, permutations, exact generated IDs, start hashes and
full numeric seed map in the reviewed manifest. Proposed implementation
uses versioned PCG64 streams derived by purpose and root from a recorded
SeedSequence. Shuffle each task's roots uniformly. Independently for each
root, uniformly permute the four cells and flip a fair coin to assign two
different proposer streams to 5 and 40. Freeze these draws once. Never
reorder or redraw on the basis of an outcome, failure or time to completion.

- Use the root instance seed for training and splitting throughout ordinary trials.
  Restore the same start before every cell. Pass the actual W at reset and in
  the first prompt. A checkpoint in a longer search cannot stand in for W = 5.
- Within cap share D26 proposer seeds across F and S. Bind the stream ID to
  the root and assigned cap stream independently of the training identity.
  Key each draw by that ID, budget index, repetition 0 and revision attempt.
  Keep arm and attempt out of the random key and in the output path. Test
  equality for identical requests on the actual device class.
- Allocate fresh verification seeds by root, cap, budget index and pair index
  0 or 1. Share a seed across candidate and incumbent in each pair under
  `vary`. Keep that map independent of proposer, training and audit seeds.
- Allocate ten distinct fresh audit seeds per root, shared by all four cells
  and both endpoints. Keep them and all audit outputs invisible to search.
  Use separate read permissions, stores and processes for the auditor.
- Check every draw against a pinned Paper B registry, the separate current
  Paper C registries (including `paperC/seeds/registry_v1.json` and
  `registry_e2_extension_v1.json`), and all later reservations. Exclude
  previous instance IDs and seed namespaces, smoke, D.3a/b/c, other
  development, donor, test and pending work. Include revision 7 §§4.1–4.2,
  all actual D26 streams, 6201–6218, 6301–6302, 6311–6319, 6321–6329,
  6501–6679, 6701–6880 and the verify block 20010–20801 in the checks.
  Require zero unintended collisions across purposes, stages, tasks and
  roots. Check registry metadata only. Refuse an incomplete registry or
  ambiguous pairing. No seed has been assigned by this draft.

## What each search can spend

Use `gemma4_31b` (Gemma 4 31B-it Q4_K_M), thinking off, temperature 0.2,
`manager_proposal/v1`, `append_only_summary`, cache_prompt false and the
revision 7 §2 server and decoding settings. Hold prompt template, edit space,
time rules and GPU model fixed within root. Use the same frozen calibration
for both caps. Both policies were fitted on 20-run histories.

**F** uses D.3b A5 Kev-4B, its rule filter, calibrated forecast, value screen,
posterior keep threshold and knowledge-gradient verification at a price of
0.1 task noise units per run. **S** uses the fitted static LADDER rule.
Execute every valid proposal once, including duplicates. After the first
valid keep, retain a candidate only if its observed increment strictly exceeds
the frozen task margin. S never screens or verifies. Neither policy learns here.

Charge every returned proposal and revision, including invalid proposals and
skips, to 80 calls per campaign. A failed precheck costs no run. Charge each
worker attempt, including scientific failures and both sides of verification,
against W. Keep the first valid result unconditionally. Two verification pairs
cost **four additional runs** under revision 7 §5.2. Check affordability before
acting. With five credits, the first keep and a second trial leave at most
three. Mask verification and use the ordinary posterior decision. Log a
requested but unfunded check. Never truncate a pair or borrow credits.

Finish the last funded action. Record `worker_runs` at W, including when
both limits bind, and `llm_call_cap` after call 80 below W. Keep both flags.
Use the actual last incumbent, including on early stops. Audit starting and
terminal configurations on all ten paired seeds using revision 7 §§7.1–7.2
orientation, task scale and environment checks. Reserve both fits per seed
in every cell without assuming savings. Retain unchanged starts at zero
gain with valid audit evidence. Keep ties, losses and scientific failures.
No structural empty root is expected. Missing required data never become zero.

## Admission and accounting

| Maximum | One batch | All P |
|---|---:|---:|
| Charged search attempts, including verification | 720 | 5,040 |
| Returned manager calls | 2,560 | 17,920 |
| A5 forecast requests | 1,280 | 8,960 |
| Terminal audit fits, two endpoints × ten seeds per cell | 640 | 4,480 |

For each arm separately allow 112 campaigns, 2,520 runs, 8,960 calls and
2,240 audit fits within the cell limits. No sidecar for S. A second request
for the same forecast is outside scope. Allow **65 GPU-hours all-in** across
P, including proposer, sidecar, startup, deployment, isolation, failed work,
idle allocation and shutdown. Sum billed device time across devices. Record
overlap separately and count each allocated device-second once. At 11.56
seconds per call and one second per forecast these components alone cost
57.54 and 2.49 GPU-hours. Historical timing cannot guarantee admission.

Before starting, require a measured and enforceable upper bound for the
whole roster and overhead within 65 hours. Before each dispatch check
actual charges plus outstanding worst-case reservations plus the candidate
and remaining commitments against each signed ceiling. If any bound is
missing, stale or infeasible, defer and reprice. No increase or automatic
time-based exclusion. Track CPU time, memory, tokens, occupancy, currency
and disk separately. At two CPU-seconds per fit the search and audits cost
up to 2.80 and 2.49 CPU-hours in this illustration. Allow for logs, models,
scratch and backups beyond the estimated 6.56 GiB of records. Each volume
must have remaining reserved writes plus candidate peak plus 5 GiB free.
Report each applicable notification crossing once.

**Local** supplies the separate announced-cap runner and audit adapter,
versioned manifest and seed validator, budget ledger, independent receipt
checker and synthetic tests. Test reset and prompt W, four-cell permutations,
pairing and namespace rejection, guard at three versus four remaining runs,
first keep, verification on both sides, invalid calls, revisions, duplicates,
failures, exact exhaustion including call 80, zero edits, endpoint audits,
lost acknowledgement, restart, duplicate intent, collision and STOP propagation.
Bind worker review, matched full suite and the unchanged D.3 pins.

**Compute** supplies the exact commands, host and environment digests,
lease and device checks, cost bounds by resource, deployment receipts,
monitor and fenced dispatch adapter. Refresh [capacity](../../../canon/COMPUTE.md).
Candidate placement uses Ada for proposer and sidecar, T0 CPU workers and
deepthought for audits with at most 16 audit workers and at least 10 of 40
cores free. Check CPU sharing, cross-host determinism and audit compatibility.
Use separately authorized non-evidence trials for A/A restore, identical
first responses, sibling sentinel, cancellation isolation, lost replies,
orphan detection and cost reconciliation. Test serial and overlapping service
contexts with independent tokens, request IDs, ports, paths, caches and
leases. Verify device visibility before service start and occupancy after it.
No shared mutable state. Use at most two proven lanes, one root per lane.
Use one lane only with independent serial clearance. Otherwise do not start.

## Collection and stops proposed for signature

Coordinator verifies the restored checkout, holder, signed checks, manifest,
fresh Tier E acceptance and publication. Compute reconciles all jobs and IDs,
leases, journals, artifacts, billing and unfinished intents under one durable
stage lock before submitting anything. Key each root by manifest digest,
task and root ID. Record cell, action, repetition, seed and physical attempt
below it. Sync a unique intent, idempotency key, output path and reservations
before submission. Persist job and owner IDs on return. A lost reply leaves
an unknown job. Recover by key only.

If signed, permit ordinary refill in roster order within one batch and handoff
to the next P batch only after all checks pass. An independent host process
polls all active jobs every 60 seconds and at completion, before refill.
Verify every child, charge and audit against the manifest and preserve raw
receipts. Commit one reconciliation per attempt before releasing its own
resources. Require complete, independently checked, hash-linked closure
and zero outstanding discrepancies before advancing. No scheduler access
to endpoints, scores or analysis. No automatic release or cross-stage handoff.

1. For F40 count roots reaching 80 calls with fewer than 40 runs. Report
   at least 2/8 within a task as a flag. Filling both budgets together
   does not count. **STOP for redesign at 12/56 or more** (at least 20%
   of assigned pilot roots). Freeze as soon as the threshold is inevitable.
   Preserve denominators even if the remaining roots never start.
2. At every batch close STOP when cumulative failed worker attempts divided
   by cumulative charged attempts **exceeds 18.53%**. Include both sides
   of verification. Report zero denominators separately. Apply the 600 s
   T0 per-run rule and revision 7 §10 scientific failure classifications,
   including the two documented proposal-induced errors. Preserve the
   thinking, parsing and fallback safeguards of §10. Wall time alone
   cannot decide a scientific outcome.
3. Immediately STOP on an invalid, failed, missing or nonfinite required
   audit, missing assigned cell, undeclared runtime error, assignment or
   measurement defect, protected access, refusal, infrastructure failure,
   pin drift, leakage, cross-talk, spill, duplicate work, ambiguous job,
   unresolved intent, receipt or cost mismatch, storage shortfall or
   actual or forecast cap breach. Freeze affected lanes, preserve the
   scene, reconcile read-only and alert the coordinator with IDs, state,
   reason, costs and reservations. Drain or cancel only under explicit
   authority. No retries, replacement, resume or repair by dropping a pair.

Report each batch through coord/compute with stage, manifest and previous
receipt hashes, checker version, expected, complete, empty, failed, blocked
and retried IDs, ordered child hashes, termination reasons, outstanding jobs,
ownership, reservations, actual charges, isolation and next state. Separate
root, campaign, repetition, branch, audit and deployment counts. Report
wall time, verified roots per hour, utilization, verification delay and
interventions. Show missingness by arm. For each task, policy and cap
give W reached, 80 reached, both, short, unused credits, distinct edits,
skips, invalid calls, revisions, verification requests, affordability and
execution, calls per run (undefined at zero) and cumulative runs at calls
20/40/60/80. Carry only terminal spending counts forward. Escalate exceptions
immediately. Final closure awaits coordinator review.

## How a separately approved sizing analysis would use P

Use only a complete, validated pilot after separate analysis authority.
For each cell take the oriented mean paired terminal-minus-start gain in
raw units divided by the fixed task noise scale. Form one value per root

    D = (Y_F40 − Y_S40) − (Y_F5 − Y_S5).

Use eight D values per task. Let A be the square root of the sum of the
seven within-task sample variances. Use the unrounded LADDER minus A2
task SDs s from the [D.3a release](../reports/d3a_analysis_20261201/d3_analysis_20261201.json).
Set ν = 7 (Σ s²)² / Σ s⁴ and U = A sqrt(ν / χ²₀.₂(ν)).
This approximate upper 80% limit assumes a common rescaling of the
anchor variance profile. Review tails, task spreads, pairing and devices.

Choose the first k in 24, 32, 40, 48, 56, 64, 72, 80 with at least 80%
power using a two-sided 5% noncentral t calculation with k−1 degrees of
freedom and noncentrality 7 sqrt(k) × 0.30 / U. Use both tails and full
precision. **Defer and redesign if 7k would exceed 560**, no grid point
qualifies, variance vanishes, assumptions fail review or the pilot stops.
Report only operations, feasibility and sizing. Never pool pilot roots with
fresh work, infer an effect or a bound, tune policies, choose a contrast by
its mean, reuse state or resize an active stage. Any future comparison
requires a new decision, review, resources, manifest and signature.

## Proposed PLAN entry · unsigned

**R1-B-BUDGET-PILOT-P** would authorize only the pinned external development
pilot P, including terminal audits and verified collection under this note.
Limit to 56 roots, 224 campaigns, seven batches, at most two cleared lanes
and 65 GPU-hours all-in. Permit only the specified refill and same-stage
handoff. Reserve no retry. Stop on the listed exceptions. No test access,
analysis, release, stage 1 or D.3 change. Bind the signed note digest,
review, code, manifest, launch checks and limits before execution.
