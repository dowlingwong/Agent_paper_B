# Paper C development proposal for the value of verification

Draft for `local/20261129-06`. Scope is the two design steps in the Paper B next-phase
runbook §8, with a finite synthetic world and an exact comparison. Stage execution
awaits the author's decision under R1-STAGE-APPROVAL.

## World, information and actions

Both controllers start at score 0 with three worker-run credits and three manager-call
credits. Each of three fixed opportunities charges one call on arrival. Unused credits
have zero terminal value. Changes to the incumbent are additive and the proposal order
is exogenous. The two controllers share a posterior, observation code, action set, caps
and tie-breaking. The true state Θ is drawn uniformly from {−1, +1}. Until a verification
signal is delivered, observed records have the same likelihood under both states.

| Opportunity | Action, cost and observation |
|---|---|
| 0 · current edit | Both start with a required one-run assessment of C. It reveals a gain of 1/4 deterministically. Keep or discard C, with the same keep payoff before and after verification. While C is current, request verification or pass. A request immediately charges c worker-run credits and returns a binary signal S with Pr(S = Θ) = q. |
| 1 · safe follow-up | Execute D for one worker run and observe its deterministic gain of 1/8, then keep or discard. Skip costs zero worker runs. |
| 2 · target follow-up | Execute E for one worker run and observe a constant screening score in both states. Keep or discard using the current posterior over its true increment Θ. Skip costs zero worker runs. |

The timing of V is fixed before either controller acts. For immediate delivery, S arrives
after charging V, before opportunity 1. For one-opportunity delay it arrives after the
decision at opportunity 1, before opportunity 2. In the late control it arrives after
the last keep decision. A delayed request is charged at request time. A controller never
sees S early. The usual ties favour no request over request, skip over execute and discard
over keep. For a tie among future-dependent actions, apply the same action order at each
decision. A remaining-budget check applies before every worker action.

The forecast is exactly E[Δ | observed history] for each candidate. It is 1/4 for C,
1/8 for D and 0 for E before signal delivery. After observing S, the E forecast is
S(2q−1). The finite oracle evaluates terminal gain as the sum of true increments of
the kept edits, using the private Θ for E. Controller code sees only observed history
and the distribution used by the forecast. It cannot read Θ or an unobserved potential
outcome. Use 32 paired synthetic seed IDs. `VSYN-00` through `VSYN-15` use Θ=−1 and
`VSYN-16` through `VSYN-31` use Θ=+1. U is the numeric suffix modulo 16. Derive S as Θ if U < 16q, else −Θ. Hide seed IDs,
Θ and U from policy inputs. Weight the 32 pairs uniformly and use a separate development
namespace for any later sampled study.

## Controllers and exact pre-checks

The budget-aware one-step controller takes the posterior mean at keep/discard and
uses an exact finite-budget price for an additional run under the exogenous reference
process. At a given decision the reference uses the posterior and delivered observations
as of that decision. Its verification value is the expected change to the optimal
keep payoff of the current edit and its cost is the DP opportunity cost of the credits
spent. It can use an already-delivered verification at future decisions. Its acquisition
calculation gives the signal no future effect. The sequential controller has the same
immediate forecast and current-edit verification value. Its DP also branches on signal
delivery and updates the posterior when pricing future decisions. At an observation
branch, average continuation values under the current posterior. At an action branch,
maximize immediate plus continuation, with shared ties. Terminal continuation is zero.
This finite recursion over opportunity, remaining budgets, belief and pending
verification is exact. The terminal scoring pass independently enumerates private states.

**NF/NI fixed-price check.** Set q=1/2, immediate delivery and c=1. Use fixed run price
g ∈ {1/16,1/8}, objective terminal gain minus g times all charged runs, and a nonbinding
four-credit cap for both policies. Keep C. V costs g and changes no decision. D executes
at 1/16 and ties at 1/8, so both skip D at 1/8. E has zero immediate value and is skipped.
The two policies agree on every seed, including the tie. This control checks the
fixed-price reduction with an exogenous proposal stream and an uninformative
observation process. The three-credit experiments below test the hard-budget case.

**Informative case.** Use q=3/4, immediate delivery and c=1 with the three-credit cap and
terminal gain as the objective. The one-step controller keeps C, skips V, takes D and
skips E on the zero posterior-mean tie. Its terminal value is 3/8. The sequential
controller keeps C and requests V. It has one run left. On S=+1 it skips D and takes E;
on S=−1 it takes D. Its value is 1/4 + (1/2)(1/2) + (1/2)(1/8) = 9/16, a paired mean
difference of 3/16. The request changes no current keep. For immediate delivery at c=1,
its two continuation alternatives are 1/8 without verification and
[ max(1/8, 2q−1) + 1/8 ] / 2 with verification. This predicts the first strict benefit
above q=9/16. At equality both skip the request.

| One factor varied | Values and expected check |
|---|---|
| Cost c | 1 and 2, at q=3/4 with immediate delivery. Cost 2 exhausts the remaining budget, so both controllers pass and obtain 3/8. |
| Delay | Before D, before E, after E, at q=3/4 and c=1. The sequential terminal values are 9/16, 1/2 and 3/8. Before E, it reserves the last run even though it cannot condition the D decision on S. The late signal cannot change a decision, so neither policy requests it. |
| Signal accuracy q | 1/2, 9/16, 5/8, 3/4 and 1, at c=1 with immediate delivery. Predicted paired differences are 0, 0, 1/16, 3/16 and 7/16. |

Collect one paired trace per seed and setting with action, available signal status,
spent worker runs and calls, the time of any request and delivery, unused or pending
verification, and kept-edit IDs. The terminal oracle separately returns the gain for
each policy. The primary summary is the exact paired mean terminal gain difference
and the finite seed distribution. Also show the changed decisions at C, D and E
and the regimes of agreement. Exhaustive enumeration computes the population value
of this specified world, with no sampling interval. The calculation carries no claim
about performance outside this world.

## Stage decision

Request approval for CPU-only development implementation and enumeration of the
two fixed-price controls and eight unique informative settings across 32 paired
seeds. This gives 320 pairs and caps work within 640 short synthetic policy
trajectories, each with at most three calls to the synthetic manager. The controllers
run on the desk without a model, dataset or remote allocation. The coordinator may
publish the reviewed synthetic implementation, traces without private state before
terminal scoring, and descriptive comparison after the checks above pass. Any
real-node extension requires a separate decision.

Recommended author response for the coordinator to record in PLAN §10:
“批准 Paper C E-SYN 核验价值开发方案，按评审版仅运行合成世界和配对枚举。”
