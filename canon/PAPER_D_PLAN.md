# Paper D · When does trajectory learning improve automated research?

Opened 22 December 2026 by author direction, R1-D-INFRA-DEC22 in [PLAN §10](../docs/r1/PLAN.md#10-open-decisions). [Execution and task cards](../docs/r1/runbooks/PAPER_D_GRPO.md). Independent study with the existing team. B retains priority over every shared dependency. C stays in author review. No B or C evidence changes status here.

## Question and hypotheses

Does training on delayed returns improve a research agent's independently audited terminal result over the strongest affordable one-step and imitation alternatives? Under what conditions does concentrating updates at decisions identified **before** acting reduce the cost of achieving that gain?

1. In a short-horizon control with immediate rewards aligned to terminal quality, test whether the one-step policy is sufficient within a prespecified equivalence margin. A nonsignificant difference cannot establish equivalence.
2. In matched delayed-effect tasks, test whether a terminal-return policy improves whole-episode utility over a contextual bandit and imitation at the same interaction budget. Include a horizon-by-method contrast.
3. Conditional on useful, prospectively detectable opportunities, compare selective branching with uniform and random branching at matched cost. Test a frozen selector on unseen roots first. Hindsight disagreement cannot select a training or evaluation fork.

The [early M3 proposal](../paperC/docs/proposals/PAPER_C_SEQUENTIAL_POLICY_PLAN_20261104.md) motivates common-root sampling. D starts with a group-relative terminal-return update without a critic. A later critic/GAE variant would be a separate arm. Paper C's exact controls motivate task selection. Its pilot does not establish a learned selector or an RL gain.

## Intervention and estimand

At an eligible state restore the same verified prefix and draw K independent suffixes from one pinned behavior policy. Hold exogenous inputs fixed within a paired comparison and use distinct, logged action RNG streams. Keep state, action and terminal auditor separate. Evaluate only the agent's emitted decision tokens. Exclude prompts, observations, evaluator output and padding. Constrain the action vocabulary identically at sampling and scoring. Reject stale or incomplete groups.

Use a development-only terminal score R oriented higher-is-better. For each complete group compute A_i = (R_i − mean R) / population_sd(R). A flat group contributes zero and remains in the denominator of reporting. With ratio r = exp(log π_current − log π_behavior), maximize the per-token minimum of r A and clip(r, 1−ε, 1+ε) A, less β times KL(current || frozen reference) over legal actions. Average within suffix, then group, then root. Freeze old log probabilities and advantages for the update. Never backpropagate through the auditor. Re-sample after publishing a new policy. The bandit arm credits only the current action using the immediate audited change. Log delayed credit and branching cost separately.

Primary proposed estimand is the mean paired difference in independently audited final utility from complete policies on fresh roots, averaged within task. Report each task in its own units, plus paired uncertainty clustered by independent root and training seed. Forks, tokens and repeated measurements are not independent samples. Measure actual end-to-end GPU seconds, CPU seconds, tokens, environment transitions, oracle calls, failures and wall time per policy. Count rejected groups and teacher data collection. Report performance at fixed interaction budget and separately at fixed compute.

## Staged evidence

| Stage | Design | Decision |
|---|---|---|
| D0 | Synthetic deterministic fixtures, identity checks, failure tests and cost estimate | Engineering only |
| D1 | Kev-0.8B, one frozen root and one update followed by a fresh rollout | Demonstrate a working pipeline only |
| D2 | Development screen across known short and delayed controls | Estimate informative-group frequency, leakage, cost and attainable precision before expansion |
| D3 | Frozen SFT, DAgger, contextual bandit and full GRPO, plus a matched planning baseline if feasible | Require separate scientific and resource release |
| D4 | Selective GRPO, matched random selection and uniform GRPO | Open only after prospective selector validation |

Before D2 collect fresh development roots disjoint from tuning and evaluation. Split by task, root lineage and seed before branching. Before D3 freeze the strongest comparator selection on development only, action space, starting weights, teacher access, horizons, noninferiority and superiority margins, multiplicity, power, timeout/failure treatment and symmetric retry policy. Keep held-out results sealed until independent release. A flat reward distribution, weak selector, negative transfer or excessive sampling cost is reportable. No automatic move to Kev-4B, new collection or leaderboard evaluation.

## Ownership

Coordinator owns admission, receipts and shared capacity. Implementation owns the learner and replay fixtures. Local owns independent controls. Compute owns checkpoint provenance, environment state, accounting and cleanup. Science independently checks the estimand, leakage, matched budgets and stage evidence. Writer may draft methods from verified artifacts after technical acceptance. No additional roles beyond the six approved residents. Track D separately from B's progress clock, queues, budgets and artifact directories.

## Team amendment · 22 December 2026

The existing Coordinator now owns six resident roles across B, C and D. Implementation is dedicated to Paper D. It owns the differentiable learner, the Kev adapter, behavior and reference snapshots, action masks, common-root sampling, optimization, weight publication, durable restart, tests and reproducibility. Local independently computes CPU controls and checks masks, credit assignment, numerical gradients and negative cases. Compute retains B priority, performs D preflight and alone controls remote jobs. Science independently rules on D0 and D1. Writer uses verified results only.

Keep the original D0-00 claim. Apply this role change prospectively to the same dependency graph. Queue only under pressure or B recovery. D has zero allocated GPU seconds. No downloads, protected reads, larger models or scientific rollout. Native Claude child agents stay disabled until a shared four-call admission and non-recursion control is demonstrated. Parallel work uses distinct, metered resident assignments.
