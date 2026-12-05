# Paper C digits E2 paired-fork feasibility decision

**Draft for author decision.** Task `local/20261205-03`, published base
`aa777ba26a4083ca10ac9088342958546ef0817d`. R1-PAPERC-E2-STAGE-A reserves
the release of this component for the author. A separate signed launch note
is required before collection under R1-STAGE-APPROVAL.
[Governing PLAN rows](../../docs/r1/PLAN.md#10-open-decisions)

The a03 relevance pilot passed on `digits_mlp` with 889/1,200 eligible
decisions within 0.5 σ_node (74.08%, 95% campaign-cluster interval
[71.18%, 76.79%]), and cleared the stakes and coverage checks. The separately
signed A/A attempt `20261204T0000Z-aa01` passed 12/12, using 350 of 1,920
manager calls and 362 of 492 CPU executions. Eleven restores dispatched a
suffix. Point `54070:20` had zero remaining candidate budget and contributes
restore-only coverage. All references ended at `candidate_run_cap`, with no
proposal revisions or manager-call-cap coverage. The remaining empirical
question is whether paired keep and discard continuations can be collected,
audited and accounted for at a cost that supports a later design.
[Core readout](reports/PAPERC_CORE_DECISION_DRAFT_20261201.md#e2-aa-restore--completed-development-fidelity-check) ·
[Reviewed stage design, §§2–5](PAPERC_DIGITS_E2_STAGE_DRAFT_20261201.md#2-conditional-paired-fork-feasibility)

## A. Release bounded digits-only feasibility preparation (recommended)

Prepare the reviewed paired-fork component for a separate signature. Use one
proposed fixed cohort of 24 fresh `digits_mlp` development reference roots
with the declared guarded start, SPT-1 E2 and pre-decision snapshots. A fresh
cohort supplies snapshots for both actions on one declared roster. Preserve
the a03 relevance and A/A restore records as their respective development
checks. Freeze the complete eligible roster before observing any fork
outcome. Select up to 24 distinct eligible roots uniformly without
replacement and one eligible point uniformly per selected root. Publish each
selection probability `min(24,M)/(M*m_i)`, where `M` is the eligible root
count and `m_i` is that root's eligible point count. Report any shortfall,
including an empty roster, without substituting roots. Include eligible
final-budget decisions in the roster and report zero-suffix pairs explicitly.

Restore both legal actions at each point with the same debited prefix, action
mask and runtime. Use two predeclared replicates of the fixed N0/default
continuation, sharing proposer and worker stream keys inside each matched
replicate and logging any cursor divergence. Allow history to affect the
proposer after the fork. Apply K = 10 common fresh validation seeds to the
terminal and immediate comparisons. Report paired audited terminal difference
`q = Y_keep - Y_discard`, audited candidate-minus-incumbent immediate
increment, and their difference `d`, alongside coverage, cost, selection
weights and between-root and within-fork variation.

| Proposed maximum, before any dispatch | Manager calls | CPU executions |
|---|---:|---:|
| 24 snapshot reference roots, including one measured start per root | 1,920 | 504 |
| 24 forks × two actions × two matched replicates, with terminal and immediate audits | 7,680 | 3,840 |
| **Total** | **9,600** | **4,344** |

The reference bound uses 80 calls and 20 candidate executions plus one start
per root. The fork bound carries the stage design's 1,920 continuation
executions and 1,920 audit executions. That permits 20 continuation
executions per branch/replicate and 10 validation executions per config
for two terminal configs and the immediate candidate/incumbent pair per
matched replicate. These are proposed hard ceilings, including any charged
retries within the ceiling. At the stage design's planning rates this is up
to 18.7 serial proposer-hours and 36.2 CPU-core-hours before overhead. The
exact launch proposal needs a current cost and resource receipt.

Bind the runner, runtime, snapshot and audit contracts, exact seed manifest
and collision checks against all registered blocks, including the a03 and
A/A development uses, Paper B D.3 and prospective Q1 test seeds. Use
generated fixtures to check revision accounting, manager-call-cap termination,
both legal restore actions, join and propensity replay, and the sealing
and STOP paths. Before launch, freeze the stage design's thresholds of zero
unrecovered missing pairs and zero between-branch truncation imbalance per
occupied stratum after allowed retries. Preserve attempts and suspend the
affected pooled contrasts on a protocol STOP, unrecoverable audit, unmatched
peer or imbalance beyond the threshold. Compute confirms a Paper B-safe
window after the T1 priority work. Independent review precedes the exact
launch signature.

The output is a development feasibility and precision receipt. A later Q1
proposal still needs its own naturally logged action support (30 training
observations per legal action per applicable stratum and FQE ESS ≥ 200 per
candidate), stable paired accounting, affordable precision and disjoint
seeds. Record the forced fork actions separately from those support counts.
The stage concerns digits E2 keep/discard only. Tabular and OpenML stay
descriptive. E1, verification, other intervention arms and the RL go/no-go
remain separate decisions.

**Exact reply:** `Paper C E2 分叉选 A：准备 digits 配对分叉可行性，24 个新参考根、至多 24 个分叉，硬上限 9,600 次调用 / 4,344 次 CPU；Paper B 优先，启动说明另签`

## B. Defer paired forks

Retain the a03 relevance and A/A fidelity results as development records.
Use zero additional manager calls and CPU executions. Defer the real-node
paired-fork receipt and any dependent Q1 design while Paper B advances.

**Exact reply:** `Paper C E2 分叉选 B：暂缓配对分叉，保留 a03 与 A/A 开发结果`
