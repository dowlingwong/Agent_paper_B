# Science ruling · Paper C theory and exact controls, design draft v1 (16 Dec 2026)

Case 20261216-c-theory-exact-design-v1, kind design, digest 3e4cdc013e45c32edfe290ec7264ba49307f22bd9fb02d90ecc46be186e4c585, gpt-6.3-astra xhigh. Decision **ACCEPT** — design only; no validation computation, stage or launch.
Copied verbatim by the Coordinator. Its "pause remains in force" reflects pre-restart documents; scheduling resumed on 16 Dec. Paper B priority stands.

## Rationale

The supplied scope is coherent for a new Paper C theory and exact-control draft. The reduction and occupancy identity address distinct sufficiency questions. The proposed tests distinguish optimal-action regret, attainable intervention gain and online timing benefit, with explicit failure criteria and exposure safeguards. A separate pinned stage is required before validation.

## Limits

Design only. The supplied material does not verify untouched validation status, kernel qualification, publication order or CPU timing. The new triggers and resource ceilings are proposals. No execution, evidence acceptance, release, protected access, GPU use, SGD-DL, continuation collection, Kev or RL training is authorized. The owner pause and Paper B priority remain in force. Paper B's LeadingOnes stage and all closed reads remain separate.

## Design (handoff, verbatim)

Paper C · Theory and exact controls · design draft v1

1. Structural reduction

Consider a finite search with sufficient predecision history X_t, finite legal actions and integrable rewards. Maximize expected additive net increments r_t = Δ_t − p_t·c_t, with fixed exogenous prices. Include any action-dependent terminal payoff in the increments exactly once. Assume no shared resource constraint couples choices and, conditional on X_t, the current action cannot alter future opportunities, their rewards, feasibility, stopping time or observations useful for future decisions. This includes information revealed by the current reward. Exogenous contexts may be correlated across time.

Let m_t(x,a) = E[r_t | x, do(a)]. Backward induction gives Q_t*(x,a) = m_t(x,a) + K_t(x), since the optimal continuation has the same conditional expectation for every action. Thus every immediate maximizer is optimal, including arbitrary mixtures over ties. The conditions are sufficient, not necessary. An estimated immediate maximizer additionally requires correct ranking.

For binary choices with immediate difference m and common-continuation terminal difference q = m + C, choose action 1 iff m > 0. The loss against the better single intervention is |q| times the indicator that the two strict-positive tests disagree. |C| < |m| guarantees agreement. At q = 0 either action is harmless. At m = 0 the deployment tie rule matters.

A hard shared cap requires an opportunity cost. In an exogenous proposal model use finite-budget DP on both remaining worker and manager allowances. Compare current gain with the expected continuation value lost by spending the required credits. Include this budget-aware reference wherever spending varies by action.

2. Policy sufficiency

For the same initial law, information, feasible policies, transition law, budgets and terminal objective, let X include sufficient history and remaining horizon. Define d_t(x,a) = V_t*(x) − Q_t*(x,a), with Q_t* = E[r_t + V_{t+1}*(X_{t+1}) | x,a]. Use the identical terminal boundary F for both policies. Then

J* − Jᵇ = E_b Σ_t d_t(X_t,A_t).

Substitute the Bellman equation, take expectations under b and telescope. The surviving terms are initial optimal value minus realized rewards and terminal value. All gaps are nonnegative. Hence b is optimal iff it puts probability one on optimal actions at its own visits, and is ε-optimal iff the expected sum is at most ε. This remains true with feedback. Unvisited errors are immaterial. Pad termination with zero rewards and gaps. For terminal-only controls use zero intermediate reward and F equal to fitness or negative loss.

Keep complete immediate and planning maximizing sets G and L_h. Strict reversal means G∩L_h is empty. Partial overlap can still hurt a particular greedy tie rule. Record every tied action's gap. A large worst-action gap alone says nothing about b.

3. Enumeratable counterexamples

Each example uses deterministic choices except where a fair draw is specified. Maximize expected payoff.

• Nonadditive objective. First choose certain 2 or a fair lottery paying 0 or 3. The second payoff is always 2. Immediate means favor 2. Expected maximum over both payoffs favors the lottery, 5/2 versus 2.
• Endogenous price. Taking 1 now raises the fee on tomorrow's certain 2 from 0 to 2. Skipping gives total 2 versus 1.
• Shared cap. One credit buys either today's 1 or tomorrow's 2. Greedy earns 1. Saving earns 2.
• Proposal feedback. Taking 1 closes tomorrow's offer of 2. Skipping preserves it. Unlimited credits do not repair the reversal.
• Edit interaction. Install for 1 or skip for 0. Tomorrow's identical available edit adds 0 after installation and 2 otherwise. The totals are 1 and 2.
• Useful information. Pay 1 to reveal a fair bit, or pay nothing. A correct subsequent guess earns 4. Revelation gives 3 versus 2 without it. Reveal after the guess as a negative control.
• Insufficient state. A fair bit is already visible before guessing for 1. Pooling both histories assigns each guess value 1/2 and a spurious zero gap to always guessing zero. The informed optimum earns 1.
• Tie boundary. Two actions pay 0 now. Only the second permits 1 later. The maximizing sets overlap, yet choosing the first loses 1.
• Continuation and occupancy. A pays 1 and ends. B pays 0 and permits either stopping for 0 or paying 1 to receive 3 next. Greedy chooses A. Optimal play chooses B for total 2. The first optimal gap is 1, but switching once to B then reverting to greedy loses 1. Charging the downstream gap on B's path to greedy would also break the identity.
• Boundary mismatch. At one step with terminal outcomes 1 and 0, replacing the scoring boundary by constant zero reports zero gap even when b loses 1. Likewise, unequal starting populations can create a payoff difference without any action effect.

4. Candidate validation grid and predictions

Use the supplied v1.1 candidate instances only after an exposure audit establishes that their reference maps and outcomes remain untouched. Reserve all inspected fixtures for development. Freeze a C-only prediction commit and publish its full SHA and prediction-file SHA-256 values before any validation map, visitation calculation or full-horizon solve. Bind grid keys, weights, formulas, triggers, ties, solver and scoring code. Record publication and first-computation ordering. An exposed or unverifiable grid requires a fresh prospective design.

Bit strings. Cross n ∈ {14,22}, full radii or {1,2,5,9}, and H ∈ {4,7,12} for each objective. Match initial fair strings, mutation law, legal actions and observations. Flip a uniform subset without replacement, retain nonworse scores, spend one mutation per choice and absorb at n. Hide bits, masks, rejected candidates and oracle labels. Initialize outside H. Use smallest-radius deployment ties.

For every i<n and h=1…H compute V₀(i)=i, Q_h*=P_aV_{h−1}*, V_h*=max_a Q_h*. Use the supplied hypergeometric OneMax kernel and LeadingOnes success probability C(n−i−1,r−1)/C(n,r) with the fair conditional suffix jump law. Propagate the natural initial laws exactly, geometric with terminal mass for LeadingOnes and binomial for OneMax. Report forced rows separately.

LeadingOnes is a consistency check. If T averages successful jumps, every action mixes V and TV according to its success probability. TV₀≥V₀ and induction gives V_{h−1}≤V_h≤TV_{h−1}≤TV_h. Consequently G⊆L_h and every exact greedy choice has zero regret. Any violation blocks qualification.

For OneMax freeze aggregate predictions without generating validation state labels. Predict at least one full-radius strict conflict and a strictly smaller restricted conflict fraction. Divide each configuration's count by nH, retaining ties and zero cells, then average the six configurations per family equally. Both inequalities must hold. Separately predict positive equal-weight mean terminal gain across all twelve configurations for rolling two-step planning over exact greedy. Zero or negative fails that prediction.

Modified ToySGD. Cross c ∈ {3/4,5/4}, A ∈ {(1/5,4/5),(1/6,1/2,5/6)}, β ∈ {1/7,2/7,4/7,6/7}, H ∈ {3,5}. Use f=cx²/2, x₀=1, v₀=0, true gradient cx, raw rates, v′=βv+αcx and x′=x−v′. Minimize raw terminal loss. These replace the upstream polynomial, zero-gradient reset, logarithmic action encoding and reward. Keep momentum fixed within an instance. A zero position with nonzero momentum need not be absorbing.

Freeze greedy and two-step first-action sets using x₁=1−cα₁ and x₂=(1−cα₁)(1−cα₂)−βcα₁. Predict reversal when those sets are disjoint. After freeze enumerate every complete sequence and independently check prefix recursion. Require strictly fewer reversal errors across the 32 equal-weight cells than always predicting no reversal. Report misses, false alarms, ties, first-action regret and deployed loss. Break deployment ties by lower rate. The 3/8 boundary is confined to its development fixture. For continuous-boundary claims separately freeze the two-step lower envelopes and qualify exact polynomial root isolation for the full horizon, preserving isolated ties and endpoint changes. Discrete cells alone cannot establish those boundaries.

5. Critical decisions and timing

Use b = exact greedy, ℓ = rolling min(2,h)-step planner and π = b. Hold immediate forecasts fixed. Compare with full DP or sequence optimum and development-tuned static controls. Tune bit radius among {1,2} per objective on the supplied development grids. Tune constant ToySGD rate per action set at c=1,H=2,β∈{1/10,3/8,3/5}. Use equal development weights and lower-action ties.

Under b propagate B_h=P_bB_{h−1}. Report D=E[V_H*−B_H], positive-gap frequency, occupancy and regret by stage, the largest 10% of visited decision mass by gap with proportional cutoff ties, and the probability of ever meeting a strict conflict. Require exact agreement between D and summed occupancy-weighted gaps for every policy. Preserve absorption separately.

Compare first-gap share E[V_H*−P_bV_{H−1}*]/D with single-intervention recovery E[(P_{a_H*}−P_b)B_{H−1}]/D. Report the corresponding feasible ℓ recovery and each later stage. Keep signed numerators and leave zero-denominator ratios undefined. Predict that pooled full-radius OneMax first-gap share exceeds oracle-first recovery, using ratios of equally weighted sums. Report this separately from conflict and deployment predictions.

Q2. The local target is Gᵇ=(P_ℓ−P_b)B_{h−1}. Before invoking ℓ, flag active decisions with h≥2 using the following proposed cheap rules. LeadingOnes never flags. OneMax flags |2i−n|≤n/5. ToySGD flags β|v′_b|>|x′_b| using the immediate predicted update. Freeze these rules without validation tuning. Neither ℓ's recommendation nor future visits enter the trigger.

Weight configurations equally and potential decision times uniformly over the first H−1 steps under b. Absorbed slots contribute zero. Report E[flag·Gᵇ], agreements, harmful switches, missed positive gains and flag coverage. Compare with an offline feature-blind benchmark using the same flag probability within configuration and time for bit strings, and within (c,A,H,time) across momenta for ToySGD. Require positive signed gain and strict improvement over that benchmark separately on OneMax and ToySGD, with both flagged and unflagged active support. Otherwise withhold the localization claim. This benchmark never selects online calls.

Q1 exact analogue. Allow one invocation, consumed even on agreement. Call at the first flagged decision, then revert to b. Compare from identical natural starts with b alone, first eligible, fixed middle, uniformly preselected eligible clock time and an immediate-margin trigger calling when the best two immediate values differ by at most 5% of one fitness unit or initial ToySGD loss. Expire unused calls. All triggers use identical ℓ. Report rolling ℓ separately with its greater allowance. Require strictly greater mean terminal utility than b and every one-call baseline for a timing advantage in each task. Report calls, computation, state shifts and failures. No retrospective opportunity matching.

6. Work order and bounds

After explicit restart, reconcile the retained C CPU request and the reported kernel pin 68942868f60342c8cf7c5485c64031e7eedd6260. Tier 1 covers development-only counterexamples, timing calibration and known arithmetic checks. Reproduce the n=10 gap 8/75, n=20 conflicts 8–11, n=50 zero-conflict controls, the inspected 96.73% versus 54.28% distinction and score-eight sign change, plus ToySGD's four sequences, 3/8 tie and both sides. Tier 2 covers affected kernel, sampler, adapter and exact-arithmetic tests, including independent small-string enumeration. Preserve required independent proof checks.

A new C-only tier 3 stage must bind the pre-exposure assessment, prediction publication, exact solver, comparison family, resources, STOPs and collection terms. The proposed discrete grid has 3,312 nonterminal score-budget rows across configurations, 37,904 bit-string action rows before reuse and 2,480 complete ToySGD sequences. Propose one spare CPU core, 10 CPU-minutes for development calibration and 30 CPU-minutes for discrete scoring and checks, subject to measured feasibility and existing allowances. These are planning ceilings. Cost continuous root isolation and any learned-greedy refits separately before inclusion.

Use rational arithmetic and exact comparisons throughout the discrete census. No sampling intervals or population extrapolation. Report every prespecified endpoint separately, without selecting favorable cells or claiming a joint result from partial passes. Retain all finite adverse losses. Arithmetic failure, missing cells, inconsistent kernels, leakage, digest drift, uncertain attempts or exhausted limits stop affected scoring. Preserve failures and receipts without replacement or automatic retries.
