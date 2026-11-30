# Development proposal for a governed proposer coordination comparison

Task `local/20261130-08` · published base `7bfa1c902d9a6054e45117faa1e98e24a88551ed` ·
`approved: false`. [Next-phase runbook §8](../runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#later-coordination-comparison).
This pilot would ask whether changing proposer organization improves independently
audited terminal gain under common resource limits. It needs its own stage
decision and approved development nodes, seeds and launch conditions.

## Three arms on each root

| Arm | Proposal and information path |
|---|---|
| Serial | One proposer uses all sequential proposal slots against its own incumbent and ledger. It receives worker and verification feedback at declared boundaries. |
| Independent parallel | Four copies of the same proposer maintain separate branches, incumbents and ledgers. No cross-branch observation before terminal selection. They share the campaign's resource pools through fixed quotas rather than receiving four per-campaign budgets. |
| Specialist team | Four proposer lanes use fixed roles (exploration, local refinement, reliability and synthesis). A single append-only ledger carries admissible updates at common boundaries, and all lanes use its matched snapshot for the next decisions. The team can propose a synthesis in one charged slot. Role instructions, sharing schedule and merge decision are frozen before launch. |

Pair the same clean default, data fingerprint, initial validation measurement,
root seed, validation metric and audit seeds across arms. Propose 12 fresh
development roots on each of `digits_mlp` and `tabular_mlp` (24 roots paired
for each contrast, 72 campaigns), conditional on a checked reservation. Use the same model digest,
runtime, deterministic tie rules, improvement threshold and permitted edits.
Freeze the prompt, memory and context rendering for each arm before the run.
Use the same lead-time and hardware provisioning limits for the two parallel
arms. Randomize the order of the three arms within each root, balanced over
GPU and time blocks. Serve all three arms of each root on the same proposer
GPU model under R1-HOST-FREE (2)(c). Within each audit pair, start and final
use the same hardware class under R1-HOST-FREE (2)(a).
Use distinct attempt directories and retain assignments on infrastructure retries.

All proposals, verifications and terminal selection use the same validation
measurement contract. The final selector is a deterministic common routine:
choose the best eligible candidate by the same logged incumbent score rule,
break ties by canonical state hash and fall back to the bound start if none
is feasible. For independent branches, selection sees the four terminal
incumbents. For the other arms it sees the terminal incumbent and any
terminal candidates produced under the same predeclared eligibility.
A synthesis that changes code is a proposal and must be executed and scored
inside the budget. Reporting or sealing adds no optimization calls.

## Shared resource limits and trace

| Resource | Proposed limit and accounting per campaign |
|---|---|
| LLM calls | 80 total request slots. The two parallel arms use four equal lanes with 20 slots each. Role planning, reconciliation and LLM aggregation occupy actual slots and reduce the proposal allowance. The serial arm receives all 80. |
| Tokens | Meter from the same server tokenizer. Give each slot an input allowance of 12,288 tokens and an output allowance of 512 tokens, including role messages, context replay and any aggregation. Total caps are 983,040 input and 40,960 generated tokens in each arm. Unused slots and their token allowances expire. Record actual input, output, and total across all calls, with cache treatment fixed. |
| Workers | 20 charged evaluations, including failed and verification executions. A completed worker job spends a run even if the proposal loses. Prechecks can consume calls without runs. Fixed shared quotas allow the parallel arms up to five charges per lane, with no selective redistribution. The serial arm uses the same total budget. |
| Verification | Up to one verification per campaign, using two paired candidate/incumbent seeds (four runs total within the 20). For each paired root pre-assign one verification slot in the 80-call schedule. In the parallel arms pre-assign its lane by a balanced root rotation and reserve four of that lane's five worker charges. Use the same eligibility trigger and response delivery in every arm. If the slot yields no eligible candidate, release the four reserved charges to ordinary proposals in the same campaign and lane. The independent lanes see only their own verification results. |
| Fixed costs | Charge the common start measurement and terminal audits separately, identically across arms. Count actual GPU and CPU time, worker concurrency, scheduling and ledger aggregation. Wait, stage and seal time are separate from model and worker execution. |

The matched design concerns ex ante calls, tokens, runs and verification
opportunities. Publish realized charges and the fraction of each cap used.
If resources are underused, the contrast is between policies at the specified
caps. Record unspent capacity, reason for stopping and handoff failures.
Charge proposal-induced worker failures. Seal infrastructure-lost attempts and
retry the same assignment in a fresh directory on the same hardware class.
Report their actual compute costs. Exclude lost-attempt outcomes and reissued
calls from the campaign's effective budget under R1-CARD-SHARE and R1-NO-TIMEOUT.
Avoid padding or adjusting budgets after outcomes. A claim at equal actual
spend needs a separately fixed realized-budget comparison.

The append-only event trace must link submission, start, candidate generation,
worker finish, verification ready and controller read to the root, proposal,
configuration hash, consumer version, producer version and job ID. For team
updates, record the visible ledger prefix, who read it, aggregation tokens,
raw status and publication order. Every accepted candidate is reproducible.
Raw outcomes and selected state are sealed before an independent audit reads
the assigned final hashes.

## Outcomes and what each comparison estimates

Primary descriptive outcome is the mean paired difference in terminal
improvement versus the original start, evaluated on ten independent fresh joint
train/split seeds per root. Compute score direction and scale within node and
give raw units and declared standardized units. Give paired uncertainty using
a root-cluster bootstrap within node and report all recruited and complete
pairs. Audit the shared starting hash and each arm's bound final hash
and keep audits outside all proposer and selector views. Predeclare exclusions,
invalid evaluations and incomplete attempts before launch.

Report proposal overlap as the fraction of exact active-code candidate hashes
shared between lanes or between arms of a matched root, with each denominator.
Report valid, duplicate and no-op candidates, distinct evaluations, verification
requests and uses, idle time, and wall time from common admission to sealed
terminal selection including aggregation. Each lane records compute occupancy
and coordination overhead. Wall time is descriptive, including when cards
are shared, and depends on the hardware lease and scheduler concurrency.

- **Independent parallel versus serial** estimates replacing a single feedback
  chain with an equally budgeted parallel portfolio plus terminal selection.
  It includes branch diversity, shorter within-branch histories and scheduling.
- **Specialist team versus independent parallel** estimates the joint effect
  of role prompts, shared information, coordination and their opportunity
  costs at matched resource caps. A later factorial design with generic
  versus specialist roles crossed with private versus shared ledgers, and
  fixed aggregation, would identify the separate effects and their interaction.
- **Specialist team versus serial** estimates the combined organization
  change. The pilot is descriptive on two development nodes.

## Cost and readiness

At the proposed size, reserve at most 5,760 request slots, 70,778,880 input
and 2,949,120 output tokens, 1,440 charged worker evaluations and up to
960 terminal audit runs (one shared start plus three terminal states, each
at ten seeds per root). Charge 24 common search baselines separately. Report
deduplicated audit work and actual usage. Time cost requires a matched,
separately approved label-free dry run under each orchestration path.
Project GPU lease hours from measured execution, sharing and idle overhead,
and CPU-hours from observed worker and fresh-audit execution. The author
sets the cost report threshold and confirms the exact model and placement
after that projection. Paper B's signed jobs retain priority.

For stage approval, attach the exact eligible nodes and seed ledger, model and
runtime, role and shared-ledger policy, budget and audit methods, full accounting
fixtures, review and STOP rules. Implementation, scheduling and evidence
collection await their own approved task. Current commitments and data release
boundaries do not change.
