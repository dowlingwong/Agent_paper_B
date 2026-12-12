# ICML positioning · 12 December 2026

[Paper B](../../../canon/PAPER_B_PLAN.md) · [Paper C](../../../canon/PAPER_C_PLAN.md) · [Contrasts and figures](../runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md)

## Paper B

The four closest references below already have entries in the standalone manuscript bibliography.
Use the keys once per relevant argument. A comparison should explain why a particular control
or measurement is needed. No priority claim follows from this short reading list.

| Source and existing key | What to borrow | Where our evidence must go further |
|---|---|---|
| [Adriaensen et al., Automated Dynamic Algorithm Configuration, JAIR 2022](https://doi.org/10.1613/JAIR.1.13922) · `adriaensen2022dac` | Specify observable state, decision time, legal actions, reward and resource budget. Compare to a tuned static rule. | DAC supplies the framing. Identify how much extra information about an edit changes decisions and terminal gain when the proposer is held fixed. |
| [Zheng et al., Can We Predict Before Executing Machine Learning Agents?, ACL 2026](https://aclanthology.org/2026.acl-long.182/) · `zheng2026foreagent` | Separate the forecast from expensive verification and account for what was spent to obtain it. | Solution preference and an incremental payoff against a moving incumbent are different targets. Compare forecasts with a task prior and a matched ablation. Measure where saved evaluations go. |
| [Hu & Tang, The Winner’s Curse in LLM Self-Improvement Loops, 2026](https://arxiv.org/abs/2610.09239) · `hu2026winnerscurse` | Treat repeated selection on the same noisy feedback as a source of bias. Pair recorded and fresh measurements of the same selected incumbent. | Independent seeds probe training variability on a task. They do not address reuse of validation items or generalization to other tasks. Include denominator and selection history. |
| [Jalaian & Dasari, Your Research Loop Is Measuring Noise, 2026](https://arxiv.org/abs/2612.15967) · `jalaian2026noise` | Show the noise scale, false acceptance, repeated checks and power. Include a cheap margin rule and charge repeated verification. | Error control and expected gain answer different questions. Account for missed improvements and opportunity cost under a fixed price, then measure reinvestment under hard caps. |

**Name the comparator carefully.** [Blum & Hardt, The Ladder, ICML 2015](https://proceedings.mlr.press/v37/blum15.html)
(`blum2015ladder`) controls disclosure for an adaptive leaderboard. The project's LADDER uses
a fitted signed margin for retaining an edit in a search. It can accept a negative observed increment.
Use “LADDER, a task-tuned margin rule” in tables. Do not transfer a leaderboard guarantee to it.
For compute attribution see [Harness-Delta Attribution](https://arxiv.org/abs/2610.22466).
Keep the proposer, policy, verification access and accounting changes separate where identifiable.

## Paper C

Compare [Laidlaw et al., Bridging RL Theory and Practice with the Effective Horizon](https://arxiv.org/abs/2304.09853)
and [The Effective Horizon Explains Deep RL Performance in Stochastic Environments](https://arxiv.org/abs/2312.08369).
Distinguish episode length from the depth needed to choose a good action. Use short and long controls
at the same budget, include a strong budget-aware one-step reference and report estimator noise.
A paired fork under a named continuation measures the value of one decision. It does not estimate
a global effective horizon. Discuss those works in C before interpreting the Q1 whole-policy test.
Keep these citations in C unless B makes a claim about planning depth.

## Scope of novelty

In B, Bayes updating, error under repeated selection, predictive screening and dynamic configuration
are prior ideas. The contribution sought is a tested account of when information specific to a proposal
changes the value of accepting, screening and ultimately deploying a search policy. The mathematical
bound applies only to acceptance at fixed execution. In C the contribution sought is a prediction of
beneficial departures from the immediate policy that survives real paired continuations and a
separate test of whole policies. State explicitly which of those tests have actually been completed.
