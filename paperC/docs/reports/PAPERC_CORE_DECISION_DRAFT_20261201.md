# Paper C core decision — development readout in progress

Task `local/20261201-01`. Base `12e35a7406abdb66b64b51531bf89d40f6751339`.
Measurement (a) is available and checked below. The joint recommendation and core
decision await the sealed measurements for (b) and independent Tier E review.

## Measurement (a) — fresh audits of Sweep 1 incumbents

The published copy of the `20261130T1200Z-a02` sealed summary has SHA-256
`3fe8cb4f96c2e4541856de2a75fff8fd93dd1d009cfc963a1d285b7aa780585d`.
The original seal verified 506/506 files. All 496 planned configuration
audits completed with ten valid paired validation seeds each. The 4,960
executions cover 144 terminal-versus-start and 452 retained-edge comparisons,
with seed blocks and configurations reused across memory modes within a root
as declared. [Signed retry note](../../../docs/r1/authorizations/paperc_measure_a_20261130.md) ·
[Sealed summary copy](../../../docs/r1/reports/paperc_measure_a_a02_20261130/captures/seal_summary.json) ·
[Independent audit review](../../../docs/r1/reports/paperc_measure_a_a02_20261130/REVIEW.md)

Each edge increment and terminal gain is the mean of ten matched validation
differences. The table reports medians of those means. First keep, terminal gain
and recorded-minus-fresh are in raw validation units. The post-first kept
increment and frozen C1 regret are each divided by the node's `sigma_d`.
The recorded-minus-fresh column is the winner's-curse diagnostic. The stakes
floor uses the fresh post-first median ≥ 0.5 or C1 regret ≥ 0.1 in those
normalized units. [Pinned summary calculation](https://github.com/dowlingwong/Agent_paper_B/blob/c388646f6f5099690dfd634121c6a5acaf0e6a19/paperC/src/paperc/incumbent_audits.py#L155) ·
[Signed readout procedure](../PAPERC_MEASURE_A_RUNBOOK_20261127.md)

| Node | Memory | Terminal coverage | First keeps audited | Post-first keeps audited | Nonpositive post-first | First-keep median | Terminal median | Recorded minus fresh median | Kept increment / σ_d | C1 regret / σ_d | Floor |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `digits_mlp` | `append_only_summary` | 18/18 | 18/18 | 108/108 | 0/108 | −0.265877 | +0.013788 | +0.001253 | +3.580167 | 0.137205 | Both |
| `digits_mlp` | `none` | 18/18 | 18/18 | 27/27 | 5/27 | +0.008496 | +0.014485 | +0.003622 | +0.589658 | 0.137205 | Both |
| `tabular_mlp` | `append_only_summary` | 18/18 | 18/18 | 104/104 | 2/104 | −0.127776 | −0.001098 | −0.001030 | +3.157485 | 0.017475 | Increment |
| `tabular_mlp` | `none` | 18/18 | 18/18 | 12/12 | 6/12 | +0.001370 | +0.000724 | +0.001776 | −0.155488 | 0.017475 | Below both |
| `openml_credit_approval` | `append_only_summary` | 18/18 | 18/18 | 31/31 | 18/31 | 0 | 0 | +0.001533 | −0.017651 | 0.031854 | Below both |
| `openml_credit_approval` | `none` | 18/18 | 18/18 | 1/1 | 0/1 | 0 | 0 | +0.002250 | +0.051236 | 0.031854 | Below both |
| `openml_ionosphere` | `append_only_summary` | 18/18 | 18/18 | 23/23 | 18/23 | 0 | −0.004334 | +0.011919 | −0.098634 | 0.036739 | Below both |
| `openml_ionosphere` | `none` | 18/18 | 18/18 | 2/2 | 2/2 | 0 | 0 | +0.016795 | −0.158908 | 0.036739 | Below both |

The sizeable subsequent increments on append-only digits and tabular follow
large negative median unconditional first keeps. Those edges measure the
stakes of the decisions along the observed trajectories. Guarded trajectories
in (b) test whether the same stakes are present when the first keep is
conditional. The archived and guarded runs differ in proposer, roots and
start setup, so their readouts cannot identify a causal effect of the guard.
OpenML is descriptive under the signed scope. The audit coverage includes
zero invalid seed runs. Discarded proposals are outside the retained-edge
audit.

## Measurement (b) — guarded first acceptance

The accepted execution receipt establishes 12/12 successful roots on
`20261130T1235Z-a02`. The 14-entry manifest includes the completed root
62000 re-attempt, 11 other completed roots, and the preserved failed tar and
STOP receipt. The completed 62000 tar has SHA-256
`533f2811c642c5cb68f72fb46fdaad82f7c9dc7498140ebc69c7627090063138`.
The seal manifest has SHA-256
`a1d1bcfdda1c28b7fe6b99fefe597223af27b2815bb42544047e6590b08011b0`.
The per-root result and audit coverage records are pending transfer from the
seal. They provide trial-one acceptance over six roots per node, median
paired terminal gain, median fresh retained increment across all keeps,
frozen C1 regret and audit coverage. The failed forward attempt is excluded.
[Signed reissue](../../../docs/r1/authorizations/paperc_measure_b_20261127.md) ·
[Accepted roster record](../../../docs/r1/reports/paperc_b_measure_20261201/RECORD.md) ·
[Sealed roster manifest](../../../docs/r1/reports/paperc_b_measure_20261201/SEALROOT_SHA256SUMS.txt)

## Options for the core decision

- **Two-node E2 core.** Carry digits and tabular if the guarded readout and
  subsequent relevance checks support both. An E2 policy comparison can test
  action-dependent continuation against a budget-aware one-step reference.
  Give both controllers the same immediate forecast, legal actions,
  observations, and worker-run and proposer-call caps. Audit matched terminal
  gain on a separate fresh-seed block.
- **One-node E2 core.** Keep tabular or digits descriptive when its guarded
  edge increments miss the floor or its E2 relevance check is inadequate.
  Digits already clears the frozen regret threshold. If its guarded increment
  is below 0.5 σ_d, ask the author to settle regret-only eligibility explicitly,
  as R1-PAPERC-MEASURE-FIRST reserves that choice for R1-PAPERC-CORE.
- **Descriptive development only.** Use this option if the evidence supports
  neither eligible node or the proposed support, cost and precision cannot
  sustain a confirmatory comparison. Use the existing E-SYN controls to
  probe the mechanisms. Keep OpenML and E-INT descriptive.

The author decision needs the qualified node and action roster, the
predeclared scope for re-measurement, incumbent re-audit and final selection,
the continuation and restore checks, OPE support, the per-node practical
margin and power, budget, and a disjoint test block. E1 needs a per-proposal
forecast, a declared price with `0.3 ≤ price/V* ≤ 3` and its own relevance
check. The RL go/no-go remains separate. These decisions follow the completed
guarded readout and precede any confirmatory launch.
[Paper C plan](../../../canon/PAPER_C_PLAN.md) ·
[PLAN §10](../../../docs/r1/PLAN.md#10-open-decisions)
