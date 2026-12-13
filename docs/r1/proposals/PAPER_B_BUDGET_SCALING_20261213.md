# Does a larger worker budget change the advantage of a learned search policy?

**Design proposal v1.0 · 13 December 2026 · writer/20261213-05 · unsigned**

On the seven T0 tasks, Kev (A5) averaged 0.695 units of audited gain and the fitted task threshold
(LADDER) averaged 0.702 at a limit of 20 runs. They used 26.15 and 20.23 proposer calls respectively.
A5 gained 0.231 over A2 on 126 paired starts, with Holm-adjusted p = 0.129. None of the five
D.3b contrasts passed correction. The two marginal means give no paired interval for A5 versus
LADDER. A controller that screens more proposals could gain from extra runs or run out of calls first.

**Recommendation.** Keep the progress table. Design a new comparison of the two policies at 5 and 40
announced runs, with 10 and 20 showing the shape. Price 560 fresh starts before deciding whether to
proceed. Defer collection until the matched control, verification semantics, precision and resources
pass review. The observed interaction is **pending**. This proposal grants no access or execution.

## What the existing records measure

At research `main` `9e44891ca0d98675095dc4ad465e47160c8616fe` use
[PLAN §10](../PLAN.md#10-open-decisions) R1-ALIGN-OUTCOME, R1-D3-OUTCOMES2 and R1-D3-PREDECL-R7,
[signed rev 7](../authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md) sections 7.1, 7.5 and 8,
[the D.3b note](../reports/d3b_final_20261210/signed_d3b_note.md) and
[released aggregates](../reports/d3b_final_20261210/analysis.json). The
[author table](../reports/d3b_final_20261210/AUTHOR_TABLE.md) and
[task means](../../../canon/PAPER_B_PLAN.md#selection-bias-and-budget-accounting) supply the context above.
The [runbook §4B](../runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md) matches planning commit `d24a0159`.

For each stage, arm, task and charged count w, copy `secondary[stage].budget_curve[arm][task][str(w)]`
into `progress.csv` with mean, n reached, `missing_w` and assigned count 18. Retain all 252 cells.
Use the retained incumbent immediately after charge w, including verification and repeat charges.
Its value is mean oriented final-at-w minus start on the same ten fresh seeds, divided by the fixed
task noise scale. A valid unchanged start has value zero. If the run ended before w the value is absent.
Show a dash at n = 0. Never carry the last value forward. Check nested counts, n + missing = 18 and
agreement with the terminal value at 20 for campaigns reaching 20. An absent funded snapshot is an
integrity issue. Only check individual equality through an authorized validation receipt.

| Arm | Reached 5 | 10 | 15 | 20 |
|---|---:|---:|---:|---:|
| A0, A0R, A1, EGATE, LADDER (each) | 126 | 126 | 126 | 126 |
| FIXR3 | 126 | 126 | 126 | 0 |
| A2 | 126 | 126 | 125 | 121 |
| A3 | 126 | 126 | 125 | 123 |
| A5 | 126 | 126 | 125 | 123 |

For example, on tabular the 20-run checkpoint averages 0.870 for A2 (14/18) and 1.890 for A5
(17/18). The terminal contrast on **all** starts is +1.163. Four of A2's five call-limit stops were
on this task, where A2 trailed A0 by 0.652 (coordinator addendum to Local -05). Different survivors
make subtraction of checkpoint means a poor proxy for a paired effect. FIXR3 can end without enough
credit for a full next step. Keep its terminal result. Report runs-to-match by task as the first grid
point reaching A0's mean at 20, flag any contributing mean below 18 and give none if absent or never
reached. Compare search and audit changes only with matched start, incumbent, orientation, scale and
support. Leave unavailable pairs blank. Local -05 owns the post hoc paired A5 versus LADDER intervals.
No reanalysis of sealed tables or change to either Holm family. All these campaigns anticipated 20 runs.

## A fresh experiment with announced caps

One root is a new task, start configuration and instance seed. Sample 80 independent starts under the
D.3 start generator on each of digits, breast-w, climate, credit approval, ionosphere, sonar and tabular.
Lock the ordered roster and disjoint B/C, prior experiment, donor, model development, smoke, worker,
verification and audit namespaces before use. For each root cross every arm with W in {5, 10, 20, 40}.
Announce W at reset. Independently permute cell order and assignment of distinct pre-generated
search random streams by keyed draws per root. Save both permutations. Use common starting state,
data split and ten fresh paired audit seeds across cells. Give each cell independent proposer, worker
and verification streams, fresh mutable state and no inherited answers. Audit seeds never reach search.
Keep the same device class within root, frozen Gemma 4 31B-it with thinking off, prompt and decoding,
summary memory, edits, time rules and 80-call cap. Only the budget input changes across W for an arm.

| Policy | What it sees and does |
|---|---|
| Static S | Frozen per-task LADDER margin from [G2](../reports/d3_g2_20261127/D3_G2_CONSTANTS_FIT_20261127.md). Run each valid proposal once, including duplicates. After the first valid result keep iff observed increment exceeds that margin. No verification. |
| Full F | Freeze A5's Kev vector, temperature, rule filter, value screen, posterior threshold and knowledge-gradient verification at the D.3b settings, including price 0.1 task noise units per run. |
| Matched M | Same as F with the whole calibrated distribution replaced before action by a seeded draw from the disjoint frozen development bank of Local -05. Hold proposer, rule, price, temperature and verification access identical. |

Pin Local -05's bank hash, eligibility and transform before any assignment. Require pre-outcome
matching on task, proposer, edit class and available budget context, with donor ID and vector hash
logged before use. Check support at both extremes, balance, donor concentration and context shift.
Forbid new or test donors and self-matches. If a legal state lacks support, stop this design for
revision. A history-only alternative requires a separate choice. The primary comparison captures
whole policies. F minus M additionally measures sensitivity to substitution, including any lost context.

**Charging and feasibility.** Charge every proposal and revision, including invalid calls and skips.
Charge each worker attempt, even a failed training, and both sides of each verification pair. Preserve
the first valid forced keep. Follow rev 7 §5.2, where r = 2 pairs cost four runs. Require an explicit
four-charge fixture against the proposed harness because the D.3b note also uses the words “two runs”.
At W = 5, one first keep and one subsequent candidate leave at most three credits. Verification after
a comparison is therefore infeasible. Mask it before action, apply the ordinary posterior keep rule
to the observed increment, and record the unfunded request separately. Test 3 versus 4 remaining,
first keep, failures, duplicate skips, exact exhaustion and call 80. Never truncate a verify or borrow.
At W = 40 a pace below one charge per two calls cannot fill W by call 80. At each cap record the
fraction reaching W, calls reaching 80, both limits together, unused runs, invalid calls, reason for
termination and requested, affordable and executed verifies. Keep call-limited outcomes. Any binding
call cap limits interpretation to this joint regime. If at least half the roots in either primary arm
fail to fill 40 due to calls, flag severe saturation and defer any claim about worker scaling alone.
A proportional-call experiment needs a new design.

**Pacing check.** Show cumulative runs at calls 20, 40, 60 and 80, calls per charged run (undefined
at zero), distinct configurations, skips and cap stops by task, arm and W. Carry terminal resource
counts only. Never match or drop starts by realized spending. As a separately priced option add
F-paced and M-paced. Both execute every admissible nonduplicate once, skip only by the same rule,
never verify and use the same posterior keep test with aligned or substituted vectors. This fixes
the spending rule ex ante while permitting later proposal histories to differ. Check the actual pace
and report remaining gaps. A vanishing F−M gap under this constraint is consistent with screening
or verification driving the difference. A surviving gap supports a keep-channel effect subject to
donor balance. Neither contrast isolates edit content if matching fails. For exact common histories
use Local -05's keep-only replay. No selection on resulting cap stops.

## Estimator and decision

For each cell take the actual last incumbent, including early stops, and compute rev 7 §7.1 raw gain
and normalized Y on the paired audits. Report raw units by task. Freeze just one two-sided test at 5%.
For root i form

    D_i = (Y_F,40 − Y_S,40) − (Y_F,5 − Y_S,5).

Average the seven task means equally. With k roots per task and sample variance s²_d of D in task d,
set v_d = s²_d/k, SE = sqrt(sum v_d)/7 and df = (sum v_d)² / sum[v_d²/(k−1)].
Use the Welch t interval at 95%. If total variance vanishes, report the point and withhold the test.
Resample whole starts within task 10,000 times for a descriptive percentile sensitivity interval.
Show all marginal means, task contrasts and leave-one-task-out sensitivity. Display the adjacent changes
5→10→20→40 and F−M without further decisions. A positive interval means the learned policy's relative
gain increases. A negative interval contradicts that prediction. Overlap with zero leaves direction open.
Even a positive interaction can coexist with a worse level at both caps. No extrapolation to new tasks.

No structural empty roots are expected. Report every assigned root, including zero valid edits (start
retained), charged failures, cap exhaustion and negative outcomes. An invalid audit or missing cell
blocks the paired analysis and goes to the coordinator. No deletion, imputation, replacement, interim
sample-size adjustment or reuse of historical W = 20 as a cell.

## Sizing the interaction

Use 0.30 task noise units as a proposed planning effect and 80% detection as a design target.
No paired variance for this interaction has been measured. As a sensitivity anchor use only the
seven published within-task SDs of A5−A2 at W = 20, rounded to four places. Assume the F−S difference
at each extreme has that SD times a multiplier and within-start correlation rho between extremes.
The analytic SD of the interaction is then that value times sqrt(2(1−rho)). This proxy can fail
under saturation, changing noise or a different comparator. Require a disjoint, authorized development
variance check or explicit author acceptance of scenario risk before sizing a real stage.

| SD multiplier | rho | Roots | Median 95% half-width | Null rejection | Power 0.20 | 0.30 | 0.40 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | .50 | 126 | .2041 | .0488 | .4849 | .8240 | .9695 |
| 1 | 0 | 126 | .2888 | .0494 | .2714 | .5208 | .7686 |
| 1 | 0 | 280 | .1915 | .0480 | .5332 | .8664 | .9843 |
| 1.25 | 0 | 448 | .1887 | .0522 | .5490 | .8736 | .9850 |
| 1.25 | −.25 | 448 | .2109 | .0498 | .4626 | .7965 | .9588 |
| 1.25 | −.25 | 560 | .1887 | .0491 | .5452 | .8730 | .9858 |

Pick the first tested size whose estimated power less twice its Monte Carlo SE exceeds .80 in
all four scenarios at .30. That gives **560**. Even there the stress case detects only about
55% of .20 effects. If smaller effects matter, defer and resize. Power assumes complete audits,
independent Gaussian root differences within task and fixed task composition. The 20,000 simulations
per cell bound Monte Carlo SE by .00354. They cannot establish actual precision or affordability.

### Reproduce on the Mac

Run this self-contained Python script with Python 3.11.5, NumPy 1.24.3 and SciPy 1.11.1.
It prints multiplier, rho, total roots, median half-width and four rejection rates. It needs no files.

~~~python
import numpy as np
from scipy.stats import t

# Seven fixed tasks in analysis.json order. Proxy SDs only.
s = np.array([.8579, .0213, 1.6551, .3520, .5772, .7700, 2.1670])
rng = np.random.default_rng(2026121305)
R = 20000
for scale, rho in [(1, .5), (1, 0), (1.25, 0), (1.25, -.25)]:
    # Gaussian paired contrasts at 5 and 40. Sample sufficient statistics
    # directly for their difference, independently across tasks.
    sd = scale * s * np.sqrt(2 * (1 - rho))
    for k in [18, 24, 32, 40, 48, 64, 80, 96, 128]:
        error = (rng.normal(size=(R, 7)) * sd).mean(axis=1) / np.sqrt(k)
        v = rng.chisquare(k-1, size=(R, 7)) * sd**2 / ((k-1)*k)
        df = v.sum(axis=1)**2 * (k-1) / (v**2).sum(axis=1)
        h = t.ppf(.975, df) * np.sqrt(v.sum(axis=1)) / 7
        assert np.all((df >= k-1) & (df <= 7*(k-1)+1e-8))
        rates = [np.mean(np.abs(error+d) > h) for d in (0, .2, .3, .4)]
        print(scale, rho, 7*k, *(round(x, 4) for x in [np.median(h), *rates]))
~~~

## Resource sheet and operations

For n total starts and a arms reserve 4na independent campaigns, at most 75na charged search runs
and 320na calls. Ten paired seeds per terminal comparison cost at most 80na additional endpoint fits,
or 10n(1+4a) with verified within-root reuse of the common start. Identity checks and cache receipts
precede any savings. Use the higher bound for admission. These are terminal audits only.

| Choice at 560 starts | Campaigns | Search runs | Calls | Audit fits before reuse | Forecast requests at most |
|---|---:|---:|---:|---:|---:|
| S, F, M | 6,720 | 126,000 | 537,600 | 134,400 | 358,400 |
| Add both paced arms | 11,200 | 210,000 | 896,000 | 224,000 | 716,800 |

Cost the original-vector sidecar even for substituted arms, at most once per proposal. Keep inference
and donor lookup separate from proposer and training. For **illustration only**, 10 device-seconds
per call and one additional device-second per forecast give 1,493.3 and 99.6 device-hours for three
arms at the maxima. At two CPU-seconds per fit, search and audits cost 70 and 74.7 CPU-hours.
At 10 MiB per campaign plus 1 MiB per audit fit allow 196.875 GiB before scratch, logs, immutable
models and backups. These are sensitivity prices, never measured throughput or hard caps.
Log failed worker charges inside W. Track actual failed infrastructure, warmup, isolation checks,
donor construction, storage peaks, tokens, sidecar seconds and device overlap separately.
No retry allowance. No new model training. Compute must replace illustrative prices with measured
rates, hard reservations, signed per-proposal limits, failure thresholds and reporting levels.
Notify once at each approved reporting crossing. Never import D.3a's 140-hour figure as permission.

Under [batch §§1–5](../runbooks/BATCH_EXECUTION.md) keep each root intact with all caps, arms
and audits. Use 10 batches of eight per task, 70 total, up to two independently proven lanes,
otherwise cleared serial only. Candidate layout is Ada proposer and sidecar, T0 CPU workers,
deepthought audits (≤16 workers, ≥10 CPUs free), subject to refreshed [capacity](../../../canon/COMPUTE.md),
cross-host checks, leases and isolation. Reserve peak plus outstanding writes plus 5 GiB per volume.
No observed vacancy is assumed. Require paired A/A, sibling sentinel, immutable inputs, independent
services, unique job keys, journal reconciliation and accounting before admission. Freeze on refusal,
pin drift, ambiguous job, cross-talk, broken assignment, unexpected missing child or resource breach.
Keep the scene, reconcile read-only and report. No automatic retry. Allow ordinary refill and
same-stage handoff only under explicit signed permission and reconciled receipts, with 60-second
monitoring. Never automate analysis, release or movement to a new stage.

Local supplies validated manifest, order and seed digests, funding fixtures, donor and pace checks.
Compute supplies job/attempt and resource receipts, one record per task/start/arm/W with order,
state and stream hashes, actions, remaining credits, call and token counts, hardware, timing, costs,
failures and terminal code. Bind ten seed pairs and audit hashes separately. Reconcile all assigned,
complete, failed, empty, blocked and retried counts by batch. A separately authorized analysis
produces task means, paired estimates, intervals, support, costs and the complete exception table.
Writer uses only reviewed releases. Coordinator routes fresh design review, later Tier E declaration
and launch review, and all author choices.

## AUTHOR decision sheet

- **Recommend A.** Retain checkpoint reporting and price the three-arm design. No collection now.
  This keeps the interaction open while Local checks donor support. The pace table remains descriptive.
- **B.** Also price the paced pair for a stronger keep-channel check. Adds 4,480 campaigns, 84,000
  search runs, 358,400 calls and 89,600 audit fits at most. It still cannot guarantee identical histories.
- **C.** Keep only the original table. Zero new campaigns. The announced-cap question stays unanswered.

Proposed reply for A — “Approve budget design A for feasibility review only.”

Proposed PLAN row, unsigned — **R1-B-BUDGET-DESIGN-A**. Retain the signed D.3 checkpoint rule.
Review a prospective seven-task, 560-start design at W = 5, 10, 20, 40 and 80 calls with LADDER,
aligned Kev and matched substitution. The sole proposed primary is the change in aligned minus LADDER
audited gain from 5 to 40. Require control support, charge checks, precision and cost review before a
separate signed stage. No access, collection, retry, analysis of protected records or change to D.3.
