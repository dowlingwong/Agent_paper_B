# Cleared extract for the Paper C theory and exact-control design case (Coordinator, 16 Dec 2026)

Verbatim source: main bb4ab18d339ca3e55c9e17a4b44694d5683dc5f6, docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md §4E (bit-string and ToySGD parts) and §4G. Then constraints. The extract adds no approval.

#### Paper C · Matched horizons

Match $n,A,h$, the initial bit-string law and information across the two tasks. Change only the score
function. Compute $V_0(i)=i$, $Q_h^*(i,r)=\sum_j P(j\mid i,r)V_{h-1}(j)$ and
$V_h(i)=\max_{r\in A} Q_h^*(i,r)$. Compare the maximizers at $h=1$ and at the actual horizon.
A strict reversal requires disjoint maximizer sets. The regret of choosing $r$ is $V_h(i)-Q_h^*(i,r)$.
Keep the value of one action followed by optimal play separate from the return of a deployed policy.

- Reproduce the full-radius $n=10,i=4,h=2$ OneMax check. Greedy chooses 10, planning chooses 8,
  with terminal values $32/5$ and $488/75$ and a gap of $8/75$. Check the matched LeadingOnes control.
  For $n=20,A=\{1,\ldots,20\},h=10$ expect strict conflicts at scores 8–11 only on OneMax.
- Retain the low-opportunity control $n=50,A=\{1,2,4,8,16\}$ at $h=2,3,5,10,20,40$. Neither task
  has a strict conflict there. Keep zero-opportunity cells and all ties in the denominators.
- On both tasks evaluate a development-tuned static radius, exact and learned one-step choices,
  a frozen lookahead policy and the dynamic-programming ceiling. Report the full map by score and
  budget, natural visitation, frequency-weighted regret, and terminal gains from paired starts.
  Report forced-state checks separately. A rare reversal can have little deployment value.

#### Paper C · Modified ToySGD

Use the verified scalar quadratic $f(x)=x^2/2$, $x_0=1$, $v_0=0$ and the true initial gradient.
Update $v_{t+1}=\beta v_t+\alpha_t x_t$, $x_{t+1}=x_t-v_{t+1}$. Fix momentum within an instance.
Use a finite learning-rate set, raw terminal loss and exhaustive action sequences. Check the first
update by hand. The archived study explains the default polynomial, zero-gradient reset and log-action
conventions. Document all changes from the upstream environment.

For two steps and $\alpha\in\{0.25,0.75\}$, verify all four sequences against
$x_2=(1-\alpha_1)(1-\alpha_2)-\beta\alpha_1$. The immediate choice is 0.75. The optimal first rate is
0.75 below $\beta=3/8$, either rate at equality, and 0.25 above it for $\beta\in[0,1]$.
At $\beta=0.6$ starting at 0.75 gives best terminal loss 0.034453125. Starting at 0.25 gives 0.000703125.
Check both sides and the tie. For held-out curvatures, rate grids, momentum and horizons, recompute
the reference using the specified derivative. Freeze switch predictions before comparing to it.
Report reversal error, terminal regret and the best tuned static schedule. A change in initial scale
alone gives little evidence of transfer. The numerical boundary belongs to the two-step fixture.


### G. Learning when to look ahead

**1 · Define the decision.** Use [C's sufficiency test](../../../canon/PAPER_C_PLAN.md#when-one-step-control-suffices).
In exact controls verify that the expected sum of optimal action gaps along the one-step policy's
visits equals its terminal shortfall. Check ties and zero-gap states. Report both the frequency of
positive gaps and their share of total regret by stage. Keep the exact best action separate from
the feasible alternative below. A large worst-action loss can coexist with zero avoidable regret.
Compare with [Lazy-MDPs](https://www.ifaamas.org/Proceedings/aamas2022/pdfs/p669.pdf) in related
work. Its default policy and intervention penalty motivate a simple baseline. Here the question
is whether the gain from extending the decision horizon transfers to unseen starts.

**Development check for the continuation.** Reuse §4E with OneMax, 20 bits, all radii 1–20,
ten moves, a uniformly random bit string and the smallest radius on ties. Treat 20 as absorbing.
From the [solver](../references/dacbench_oracles.py) take greedy $b$ from the one-move table and
optimal $a_h^*$ from the table with $h$ moves left. Let $P_a V$ denote one transition under $a$
followed by value $V$. Starting with $B_0(i)=V_0(i)=i$, iterate $B_h=P_b B_{h-1}$ and
$V_h=P_{a_h^*}V_{h-1}$. Average over $i$ with weights $\binom{20}{i}/2^{20}$.

| Quantity | Reproduction target in fitness units |
|---|---:|
| Greedy throughout, $E[B_{10}]$ | 15.23894151 |
| Optimal first action then greedy, $E[P_{a_{10}^*}B_9]$ | 15.25976138 |
| Optimal throughout, $E[V_{10}]$ | 15.27729701 |

Divide both contrasts below by $E[V_{10}-B_{10}]$. The first gap $E[V_{10}-P_b V_9]$
accounts for **96.73%** of total regret. The actual gain $E[P_{a_{10}^*}B_9-B_{10}]$ from a
single intervention recovers **54.28%**. At score eight the two differences are +0.00072130
and −0.00063249. Check both signs and the matched LeadingOnes zero gap. Leave fractions
undefined for zero denominators. These are inspected arithmetic fixtures without inference cost.
Reserve new cases for evaluation.

**2 · Build supervision for Q2.** Freeze a budget-aware one-step policy $b$, a feasible lookahead
policy $\ell$, a common continuation $\pi$, decision-time features and root sampling probabilities.
Use one action type per test. For SGD-DL use the learning rates and restore checks of §4E. For
autoresearch distinguish E1 execution from E2 retention. Preserve the late digits STOP.
On training roots fit or cross-fit recommendations without the scored root. Lock both choices before
measuring outcomes. Restore both actions under matched future randomness, remaining caps and
continuation. With higher-is-better outcome $Y$ (negative loss for SGD-DL), use

$$Z_t=Y_t(\ell(x_t),\pi)-Y_t(b(x_t),\pi).$$

Average paired repeats within a decision. Keep agreements at zero before invocation costs, negative
effects signed, and missing measurements explicit. Apply the specified scientific failure score
where defined, including SGD-DL divergence. Infrastructure and restore failures follow the stage
STOP rules. Include randomly sampled low-score cases and record inclusion probabilities for
weighting. A single observed trajectory cannot supply this
label. Exclude future edits, branch outcomes, later checkpoints and evaluation data from features.

**3 · Predict before spending.** Start with a simple rule and a tabular regressor. Once development
coverage and precision support learning, train Kev by supervised regression on signed paired gains.
Use the same pre-invocation history, immediate forecast, uncertainty, stage and remaining budgets.
Exclude the lookahead recommendation itself if obtaining it costs a call. Compare a matched
immediate-only predictor. Select the threshold on development roots and freeze it for L1–L3.
With a fixed price invoke lookahead when predicted gain exceeds incremental cost in the same units.
With hard limits use an online threshold and remaining allowance, charging both prediction and
planning. Account for budget consumed by an invocation in the deployed transition. Avoid counting
the same cost twice. Offline top-k rankings cannot use future steps to trigger an online action.

**4 · Q2 prediction test.** On independent forks record root, step, split, remaining allowance,
policy hashes, pre-call score and intervention flag before outcomes. Then append both actions,
paired outcomes, charged cost and missingness. Report the mean signed gain of triggered decisions
over all eligible opportunities by held-out level, including zeros for abstentions and the sample
weights. Keep failed forks distinct from abstentions. Show missed gains, harmful switches, gain
versus invocation rate and root-level intervals. Use exact regret capture on oracle tasks only.
For noisy branches report independent signed payoffs by predicted score band. Never use the largest
observed branch return as ground truth. Report inadequate coverage or precision as a limitation.

**5 · Q1 online timing.** Use trajectories with multiple eligible steps and an allowance smaller
than the number of potential calls. The single-checkpoint forks above test a local intervention
only. Before each decision log remaining budget and the reason for invoking or declining lookahead.
Do not grant one trigger access to future opportunities to match realized calls retrospectively.
Deploy the frozen trigger from fresh paired starts against one-step only, random and simple
stage or uncertainty triggers at matched allowance, and always-lookahead where feasible under the
same caps. At a one-call allowance include the first eligible decision as a fixed trigger. Keep the
same lookahead routine for all triggers. Report audited gain, intervention count, computation and
failures, including state shifts.
Select the simple trigger on development data and lock it before testing. Compare Kev with that
trigger to measure learned timing and with one-step control to measure total policy benefit.
Keep the existing Q1 primary contrast. Report both differences even if they disagree. For example,
beating one-step control alone leaves open whether a fixed first call would work as well.
Any claim of retaining full lookahead performance requires a prespecified equivalence or
noninferiority margin. Keep Q3 conditional on the
existing RL go/no-go and compare with planning, imitation and contextual-bandit training under
matched information, data and cost. Preserve B/C seed exclusions throughout.


## Constraints (Coordinator)

- Paper B has absolute priority. Paper C may use spare CPU only. Large SGD-DL runs, M4 collection, Kev training, trajectory RL and expensive continuation collection are deferred.
- Implemented and accepted kernels (exact, standard library, CPU): r1/c3/dacbench.py at 68942868f60342c8cf7c5485c64031e7eedd6260 — LeadingOnes/OneMax kernels, finite-horizon DP, complete maximizer sets, ToySGD enumeration.
- Legacy case 20261216-dacbench-c-cpu-stage-v1 had a request and no finding. It stays retained; a later formal C stage needs a new id and stays separate from B.
- Fixtures already inspected (n=10/i=4/h=2, n=20/h=10, n=50 low-opportunity grid, beta=3/8) cannot serve as held-out evidence.
