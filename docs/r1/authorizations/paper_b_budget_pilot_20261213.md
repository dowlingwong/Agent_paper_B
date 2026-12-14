# Paper B external budget pilot P · unsigned launch declaration

**Draft for review · revision 3 with P1 and the pre-assignment rule · writer/20261214-01 · 14 December 2026**

Does Kev gain more over a fitted task threshold when both searches can spend
40 training runs instead of five? We have no measurement of that change.
The pilot would tell us whether both policies can use those budgets under
80 proposer calls and how many fresh starts a comparison would need.
It cannot establish an effect.

[PLAN §10](../PLAN.md#10-open-decisions) R1-B-BUDGET-PILOT-COSTING covers costing
only. This draft grants no access, reservation, submission, audit or analysis.
It leaves every D.3 authorization intact. Follow R1-STAGE-APPROVAL,
R1-BC-BATCH-POLICY and [BATCH_EXECUTION §§1–5](../runbooks/BATCH_EXECUTION.md).
The coordinator may sign only after fresh independent acceptance of both
the design and the exact launch commit. Publication of the signed version,
its own PLAN row and a separate execution card must precede dispatch.
Under PLAN §10 13 Dec (f) and (g), the author retains decisions on claims
and scope, STOPs concerning evidence validity, deletion and credentials.
R1-COORDINATOR-PROTECTED-AUTHORITY requires fresh independent review
and a separate coordinator row for protected reads or releases and for
changes to signed files, preregistrations or frozen analyses. All safeguards
in (g) apply. This pilot requests none of those actions.
Check for superseding published rows before signing.
The signature block below names the proposed signer. It is unsigned.

~~~text
approved: false
signed_by: coordinator (R1-COORDINATOR-EXPERIMENT-AUTHORITY)
signed_utc: null
phase: paper_b_t0_budget_pilot
purpose: external_development_sizing_only
run_id: <pin>
planning_base: e2dc93b4557dfd7091fa43ca967e8bf265786214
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
batch_scheduler_commit: f30321feb6ffbac051fcbcdb283ca7e5999dd533
scheduler_tier_e_delta_acceptance_sha256: f421e9df0d5b58e3f0f9d9566ed8efad987318354ad52f56061a7b545b3d71af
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
max_expected_gpu_hours: 32
max_infrastructure_retries_per_root: 1
max_infrastructure_retries_per_stage: 4
analysis: false
release: false
next_stage: false
~~~

Every `<pin>` blocks signature and launch. Bind immutable files by path and
digest in a review bundle. The review covers the exact payload excluding
signature fields and the review's own reference. Record the signed bytes'
digest in PLAN. Verify current authority, launch checks, every digest and
all live limits again at dispatch. Resolve any conflict before signing.

### Who supplies the launch inputs

Local means local/20261213-15 and the accepted batch validator. Compute
means compute/20261213-13. The coordinator must assign any uncovered
integration work before signing. Pin the check program and its fixture
results before review. Verify the actual signature separately at dispatch
to avoid hashing a file inside itself.

| Field | Owner | Required artifact |
|---|---|---|
| `run_id` | Coordinator | Unique stage and attempt namespace |
| `paper_commit` | Local | Reviewed research launch tree |
| `harness_commit` | Local | Exact worker and verification harness |
| `runner_and_command_manifest_sha256` | Local | Entry points and Compute-checked commands |
| `audit_code_and_environment_sha256` | Local | Auditor and Compute-verified CPU environment |
| `paper_b_seed_registry_sha256` | Compute | Current registry including the pilot block |
| `paper_c_registry_snapshot_sha256` | Compute | Both registries and subsequent reservations |
| `roster_order_seed_map_sha256` | Local | Frozen private map checked against the original exclusions |
| `namespace_and_replay_receipt_sha256` | Compute | Collision report and device replay against Local's map |
| `stage_manifest_sha256` | Coordinator | Ordered roster, permissions, limits and batch boundaries |
| `validator_and_tests_sha256` | Local | Manifest, seed and signature checks with negative tests |
| `ledger_adapter_monitor_checker_sha256` | Local | Integrated ledger and checker with Compute's adapter and monitor |
| `batch_scheduler_commit` | Local | Bound above. Verify the launch tree uses this scheduler unchanged |
| `scheduler_tier_e_delta_acceptance_sha256` | Coordinator | Bound to Tier E §10. Verify separately from the launch review |
| `deployment_and_service_manifest_sha256` | Compute | Ada device, model, runtime and service identities |
| `isolation_and_charge_receipts_sha256` | Compute | A/A, cancellation, overlap, four charges and host reconciliation |
| `capacity_limits_and_reservation_model_sha256` | Compute | Measured rates, quantiles, idle costs and cutoff tests |
| `signed_launch_checks_sha256` | Compute | Pinned preflight including Local's signature validator |
| `tier_e_review_path` | Coordinator | Fresh independent launch review |
| `tier_e_review_sha256` | Coordinator | Digest of that acceptance |
| `cleared_lanes` | Compute | Two lanes with distinct card reservations and P1 checks in the deployment manifest |

Local must confirm the literal coordinator string passes on a signed
fixture. Reject this draft, absent UTC, wrong signer, stale row, changed
payload and every unresolved binding. If incompatible, review a new code
path. Never modify a signed file. The coordinator reports the decision
in the daily summary. The author can stop or reverse the stage.

## One start gives four independent resets

Use the [v1.1 design](https://github.com/dowlingwong/Agent_paper_B/blob/24dea8d209cf81d662d3fdaac9dc77304d8d93f6/docs/r1/proposals/PAPER_B_BUDGET_SCALING_20261213.md)
with the [revision 7](D3_PREDECLARATION_DRAFT_20261129_R7.md) T0 generator for starting configurations,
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

**Frozen seed allocation.** For this pilot only, the
[coordinator's ruling](https://github.com/dowlingwong/Agent_paper_B/blob/daa7dbb68b3cc622983e975148930262bbe25162/tasks/local/20261214-01-pilot-seed-block.md#L15-L26)
replaces v1.1's instance-seed sampling rule with a fresh reserved block 6901–6956.
Before shuffling, set `seed = 6901 + 8t + i`,
where `t` is the task index (0–6) in `d3_analysis.NODES` order above and
`i` is the start index (0–7) within that task. Execution order stays random.

The [generator bounds](https://github.com/dowlingwong/Agent_paper_B/blob/a1dc0241a382499c71c863b155ea3075fbaa31dc/docs/r1/reports/budget_pilot_seed_block_20261214/PROPOSAL.md#L14-L26)
are `[100000000, 200000000)` for audits and `[300000010, 400000801)` for
verification. These ranges describe the generator, not registry entries.
Only the exact draws may be registered. Neither the checks below nor this
draft authorizes registration or launch.

### How to assign proposer seeds before the freeze

Preserve the first candidate and its STOP. Of its 26,880 proposer seeds,
33 overlapped prior reservations. The
[coordinator's ruling](https://github.com/dowlingwong/Agent_paper_B/blob/19b2a185f94becc588ac393a54ca8aaeb1c5818e/tasks/local/20261214-01-pilot-seed-block.md#L35-L42)
allows one deterministic rule with the same private master seed. Keep all
starts, permutations, cap assignments and non-proposer draws unchanged.
Use the [runner's order](https://github.com/dowlingwong/Agent_paper_B/blob/4bc8c502d1d7d961335cf8276e3c3abf98d64982/r1/c3/budget_pilot.py#L128-L184)
and the [original exclusion snapshot](https://github.com/dowlingwong/Agent_paper_B/blob/fb521887e3c446090045b078fcf99b76641a182e/docs/r1/reports/budget_pilot_exact_20261214/ASSIGNMENT.md).

1. Set aside the master and all 56 instance seeds in the private calculation.
   Use separate PCG64 streams derived by purpose and root or task with
   `SeedSequence`. Visit tasks in table order and starts in the original
   uniform shuffle within each task. For each start preserve the independent
   uniform permutation of the four cells and the fair random assignment
   of two stream slots to the caps.
2. Set aside the start's ten audit seeds. Process W = 5 then W = 40,
   regardless of cell execution order. For each cap try stream numbers
   (nonces) from 0 through 255 in order. The runner hashes the schema,
   master, start key, assigned slot and nonce to identify a stream.
   Take the **first** stream whose 240 D26 values (80 call positions ×
   revision indices 0, 1 and 2) are all distinct and avoid both the pinned
   exclusions and every value already set aside. Set aside the whole stream,
   then the cap's 160 verification values. STOP if no stream qualifies or
   any non-proposer draw collides. No other search or new master is allowed.
3. Keep the master seed, generator version, stream keys, permutations,
   start hashes, exact IDs and full numeric map in the reviewed private
   manifest. Record the master hash, rule, nonce for each of the 112
   start–cap pairs and map hash privately. Publish only the map hash
   from this record. Require independent review of every choice and the
   complete collision check before freezing.

### Checks on the frozen assignment

The [independent review](https://github.com/dowlingwong/Agent_paper_B/blob/52f5b01b95f1b8767072660ca57372a89a8c2154/docs/r1/reviews/BUDGET_PILOT_NONCE_REVIEW_20261214.md)
accepted the assignment for freezing and read-only cross-check only.
Local froze map SHA-256
`45f42ce453f314f4996c256f5f0e2f8a3a79e4009ef1e669899cdcf453feafde`.

[Local's exact check](https://github.com/dowlingwong/Agent_paper_B/blob/fb521887e3c446090045b078fcf99b76641a182e/docs/r1/reports/budget_pilot_exact_20261214/ASSIGNMENT.md#L19-L22)
and [Compute's independent read-only check of the frozen bytes](https://github.com/dowlingwong/Agent_paper_B/blob/62847c2def4f2c969bcb153a5a006cbcf6ca79c4/reports/20261214-13-frozen-map-crosscheck.md)
both passed. All 45,417 integers, including the master, were distinct.
None fell in the 83 reserved intervals in the original snapshot. Compute
also confirmed that each of the 112 start–cap pairs used the first
eligible stream.

Verify the assignment against its original snapshot. That snapshot did
not cover all prior D26 streams, later Paper C reservations or pending
work. Check those separately at launch against this same map. Never
rebuild it with updated exclusions. After the freeze, no further nonce
selection, redraw, replacement or reordering is allowed.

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
- At launch check this same frozen map against the current pinned Paper B
  registry, both current Paper C registries (`paperC/seeds/registry_v1.json`
  and `registry_e2_extension_v1.json`) and all later reservations. Exclude
  previous instance IDs and seed namespaces, smoke, D.3a/b/c, other
  development, donor, test and pending work. Include revision 7 §§4.1–4.2,
  all actual prior D26 streams, 6201–6218, 6301–6302, 6311–6319, 6321–6329,
  6501–6679, 6701–6880 and the verify block 20010–20801 in the checks.
  Require zero unintended collisions across purposes, stages, tasks and
  roots. Check registry metadata only. STOP on any collision, missing
  coverage, ambiguous pairing or map mismatch. Preserve the frozen map.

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

| Planned maxima for the assigned cells before any losses | One batch | All P |
|---|---:|---:|
| Charged search attempts, including verification | 720 | 5,040 |
| Returned manager calls | 2,560 | 17,920 |
| A5 forecast requests | 1,280 | 8,960 |
| Terminal audit fits, two endpoints × ten seeds per cell | 640 | 4,480 |

For each arm separately allow 112 campaigns, 2,520 runs, 8,960 calls and
2,240 audit fits within the cell limits. Lost attempts and re-attempts
count against the same 65 GPU-hours and per-arm run and call limits.
No sidecar for S. A second request
for the same forecast is outside scope. Allow **65 GPU-hours all-in** across
P, including proposer, sidecar, startup, deployment, isolation, failed work,
idle allocation and shutdown. Sum billed device time across devices. Record
overlap separately and count each allocated device-second once. Include
the attributable non-evidence setup and trial charges once in P's ledger.
Compute -13 has its own limit of 4 GPU-hours for engineering. That limit
does not add to 65. Record CPU work outside the GPU ceiling. At two
CPU-seconds per fit the 4,480 planned audit fits would take about 2.49
CPU-hours. No pilot cost or feasibility result has been measured here.

1. **Before launch** require an expected all-in total of at most **32
   GPU-hours** from separately authorized non-evidence trials. Publish
   trial counts, tasks, load, per-call and per-run service and holding
   times, overlap, startup, idle, recovery allowance and shutdown. Sum
   actual costs to date and expected remaining device time for the whole
   roster. Do not double count worker wait or concurrent sidecar service.
   A historical maximum cannot estimate this mean. If the estimate is
   missing or too high, defer.
2. **Before each admission**, including a re-attempt, atomically require
   `spent + in_flight + candidate_p99 <= 65` in GPU-hours. Charge spent
   through the same timestamp on every lane. Reserve only the unpaid
   balance for active attempts and shared commitments. For each new root
   reserve all four cells and associated overhead at the measured p99
   rate for its task and layout. Bind the trial distribution, quantile
   convention, sample size and mapping to root costs. Include any GPU
   hold during CPU work, teardown and metering margin. Release balances
   only against reconciled charges. Do not book every future root up front.
3. **Enforce the ceiling independently.** A p99 is an estimate. Fence
   each lane to its funded device time, reserving worst-case metering
   delay and safe shutdown before granting device use. Top up before a
   reservation expires only under the same atomic test. Prove with two
   active lanes that the guard can halt owned work within the allocation
   even between polls. If that cannot be enforced, do not launch. Freeze
   on stale or missing charges, failed budget admission or a forecast
   overrun.
   **Immediately STOP at 65 GPU-hours**, preserve the scene and report
   the pilot incomplete and unusable for sizing. Never infer a scientific
   outcome from an interrupted run.

Reserve worst-case commitments for all other signed resources, including
audits and allowed retries. Track CPU time, memory, tokens, occupancy,
currency and disk separately. Each volume needs outstanding reserved
writes plus candidate peak plus 5 GiB free. Report each notification
crossing once, immediately.

### Scheduler acceptance and Ada admission (P1)

The pilot runs **only through the batch scheduler** using the production
CLI. A dedicated driver is ineligible. The scheduler pin is the main merge
of `b0953f47d`. [Tier E §§8.5–10](https://github.com/dowlingwong/Agent_paper_B/blob/a4eaa543e73eb8e51bf3aae27ce181ed63d95a33/docs/r1/reviews/BATCH_ADAPTER_TIER_E_REVIEW_20261213.md#10-c1c4-re-check-13-dec)
accepted the scheduler for pilot use subject to P1. The acceptance field
hashes the original bytes from `## 10. C1–C4 re-check 13 Dec` through EOF,
including the final newline. The full review SHA-256 is
`7ee071fbd07be3ef63bc9efb844b749323b406970c70d3ec94e1fca7b7cfad79`.
Retain the five §8.5 checks in the review bundle. Verify I1–I3 closure
(cap and storage refusals, matching units and session-wide metering),
verified closure without a stall at default caps with nonzero charges,
the live Ada tmux receipt and the independent delta verdict. The launch still needs its own
review of the integrated runner, limits and receipts.

**P1(a) applies at this pin.** Compute must reserve two empty RTX 6000 Ada
cards, one per lane. Record UUIDs, leases and occupancy over repeated
observations. At each admission require the production `assert_free`
check to pass with no foreign compute app. Never override `gpu_probe`.
The C1 engineering probe tested accounting on an occupied card using a
visibility check. It cannot establish eligibility for this pilot. If two
cards cannot be reserved, defer. P1(b) would require new scheduler and
review pins. Compute would first have to implement and test R1-CARD-SHARE,
specify a free-memory floor, record foreign process counts and memory,
demonstrate isolation and obtain independent Tier E acceptance.

- Leave `BATCH_GPU_HOURS` unset for the monitor and every wrapper, including
  on restart. Freeze on an override or missing sample. A reported charge
  below the sampled host lower bound beyond tolerance freezes dispatch.
  This check is one-sided. There is no independent scheduler charge source.
  The scheduler takes Local's driver-reported resources without checking
  them against process counters. Keep the independent 65 GPU-hour fence
  above. All three accounting gaps must close before an evidence stage.
- Bind every manifest cap in its own units, including CPU and device hours,
  GPU-hours, tokens, USD and per-arm and per-worker unit counts. Before
  signature require explicit positive limits in seconds for
  `stop.liveness_timeout_seconds` and `accounting.max_charge_age_seconds`
  in the pinned manifest. Exceeding either freezes dispatch for engineering
  review. Elapsed time never determines an outcome. At the 60-second poll
  cadence, freeze on the fifth consecutive transient refusal for a root
  across restarts. A sibling holding the card does not advance this count.
  A hard cap or disk shortfall freezes dispatch immediately.
- Carry worker findings 1–4 as accepted pilot limitations. An environment
  override can prevent reconciliation on restart, so reconcile outstanding
  work read-only. A pending retry can appear to hold a card, sibling waits
  log an event each tick, and a very short positive sample can round to
  zero. Check ownership and raw charges before clearing discrepancies.

A missing receipt or an unmetered child must freeze dispatch.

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
Use only RTX 6000 Ada 48 GB for both proposer and Kev. Place them
together on one card per lane, two separate cards for two lanes. Verify
D26 determinism there. TASL 4090 hosts may supply CPU workers only with
identical pinned environments and verified determinism. Exclude TASL-2
CPUs 8–11. Run audits on deepthought CPU with at most 16 audit workers
and at least 10 of 40 cores free. Verify audit compatibility and leases.
Use separately authorized non-evidence trials for A/A restore, identical
first responses, sibling sentinel, cancellation isolation, lost replies,
orphan detection and cost reconciliation. Test serial and overlapping service
contexts with independent tokens, request IDs, ports, paths, caches and
leases. Verify device visibility before service start and occupancy after it.
No shared mutable state. Clear both lanes under P1 before launch. Admit
at most one root per lane.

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

### Sole infrastructure exception under BATCH_EXECUTION §4

Only a documented host preemption or device loss that interrupts search
before audit, classified independently of any outcome, may trigger one
automatic **whole-root** re-attempt per affected root, at most four across
P. Require verified terminal jobs, reconciled charges and artifacts, no
audit read, no competing STOP, and fresh admission within every cap.
Preserve the lost attempt and charge it in full. Replay all four cells
and audits in a new directory with a fresh attempt ID and identical
command, assignment, order, seeds and pins. No partial reuse. Record
physical work separately from the 56 assigned roots. Each retry reserves
up to four campaigns, 90 runs, 320 calls, 160 forecasts and 80 audit fits
within the unchanged resource limits. Only complete valid units enter
sizing. Keep every scientific failure in its attempt record.

Freeze refill while classifying a loss. Resolve earlier first-attempt
statuses in manifest order across batches before any retry. Two consecutive
distinct roots with infrastructure loss stop P before retrying the second,
even if the first recovered. Stop immediately on a second loss on the same root or on a loss
that would need a fifth retry across P. An operator error, refusal,
uncertain submission, charged scientific failure, bad score, tie or audit
problem never qualifies. Any other STOP takes precedence.

### Mandatory stops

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
   measurement defect, protected access, refusal, infrastructure loss
   outside the sole exception above,
   pin drift, leakage, cross-talk, spill, duplicate work, ambiguous job,
   unresolved intent, receipt or cost mismatch, storage shortfall or
   actual or forecast cap breach. Freeze affected lanes, preserve the
   scene, reconcile read-only and alert the coordinator with IDs, state,
   reason, costs and reservations. Drain or cancel only under explicit
   authority. No retry after STOP, replacement, resume or dropped pair.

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

**R1-B-BUDGET-PILOT-P** (coordinator, under R1-COORDINATOR-EXPERIMENT-AUTHORITY)
would authorize only the pinned external development
pilot P through the reviewed batch scheduler with I1–I3 closed and P1(a) met,
including terminal audits and verified collection under this note.
Limit to 56 roots, 224 campaigns, seven batches, two cleared lanes on
separate reserved empty Ada cards and 65 GPU-hours all-in. Permit only
the specified refill and same-stage handoff and the §4 infrastructure
exception above (one whole-root re-attempt per root, four total).
Require expected cost ≤32 GPU-hours,
dynamic p99 admission and immediate STOP at 65. No test access,
analysis, release, stage 1 or D.3 change. Bind the signed note digest,
review, code, manifest, launch checks and limits before execution.
