# Does a larger worker budget change the advantage of a learned search policy?

**Design proposal v1.1 · 13 December 2026 · writer/20261213-07 · unsigned**

Kev can skip edits that look unpromising and use extra runs to verify a close call. Does that
policy gain more than a fitted task threshold when both are offered 40 runs instead of five?
With five runs Kev cannot verify. With 40 it may run out of proposer calls first. The comparison
therefore includes switching verification on and keeps the call limit at 80.

With a 20-run cap Kev (A5) averaged 0.695 units of audited gain against 0.702 for the threshold (LADDER).
They used 26.15 and 20.23 calls respectively. A5 gained 0.231 over A2 on 126 paired starts
(Holm-adjusted p = 0.129). None of the five D.3b contrasts passed correction. No released data
support a 0.30 increase in Kev's advantage. The announced-cap interaction remains **unmeasured**.

**Recommendation.** Keep the progress table. First price a separate 56-start development pilot.
Use its feasibility and spread to decide whether to propose a fresh stage of at most 560 starts.
At that ceiling our central simulation detects 94% of 0.30 effects but only 65% of 0.20 effects.
Even a result near zero could rule out a large increase. No permission to collect, read protected
data or change the signed D.3 design follows from this proposal.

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

Subtracting the seven equally weighted task means across stages gives these descriptive differences.

| Charged runs w inside W = 20 | 5 | 10 | 15 | 20 |
|---|---:|---:|---:|---:|
| A5 minus LADDER | +0.067 | −0.016 | −0.054 | +0.012 |

The gap did not widen from 5 to 20. These are unpaired summaries with changing support.
A policy told it has five runs can behave differently from its first proposal onward.

## Which campaigns would answer the question?

Use seven fixed tasks in this order — digits, breast-w, climate, credit approval, ionosphere,
sonar and tabular. A root is one task, fresh start configuration and instance seed sampled under
the D.3 start generator. Draw independent roots within each task. Freeze a randomized roster.

1. **External pilot P.** Assign eight development roots per task to all four combinations of
   full Kev (F) and static LADDER (S) with W = 5 and 40. Check costs, determinism, feasibility
   and spread. Report the pilot effect separately as descriptive. Never pool these roots,
   select a contrast by their mean or carry their search state into stage 1.
2. **Stage 1.** After a new decision, repeat those four cells on k fresh roots per task, sized
   below. Assign the first 24 roots in each task's randomized order to F and S at 10 and 20 as
   well. Estimate the four-cap shape on these same 168 roots. The remaining roots inform the
   primary only. No historical 20-run cell substitutes for a new campaign.
3. **Optional secondary control.** Only on the 168 roots, add matched substitution (M) at 5 and
   40 if the development bank passes the support check below. Omit both M cells otherwise.
   Freeze this choice before the roster is signed. F versus S requires no donor or M outcome.

Announce W at reset. Hold constant the Gemma 4 31B-it proposer (thinking off), prompt template,
decoding, summary memory, edit space, time rules, GPU model within root and 80-call cap. Reset
the initial state independently for every cell. Kev and the [G2 margins](../reports/d3_g2_20261127/D3_G2_CONSTANTS_FIT_20261127.md)
were fitted on W = 20 histories. At 40 both operate outside that calibration regime. Freeze them.

| Policy | Decision |
|---|---|
| S | Execute each valid proposal once, including duplicates. Keep the first valid result, then keep iff the observed increment exceeds the frozen task margin. Never verify. |
| F | Use A5's calibrated Kev distribution, rule filter, value screen, posterior threshold and knowledge-gradient verification at D.3b settings, including a price of 0.1 task noise units per run. |
| M | Apply F's pipeline with a seeded draw of a whole calibrated distribution from a disjoint frozen development bank before action. Keep the same rule, price, temperature and verification access. |

**Pairing.** Randomize cell order and assignment of proposer streams to caps independently within
root. Save permutations and seed digests before launch. Restore common random numbers across arms
within each root and cap as in rev 7 §4.1. Use the root instance seed for training and splitting
throughout. Key proposer draws by the root and assigned cap stream, budget index, repetition and
revision, without an arm key. Key fresh verification pairs by root, cap, budget index and pair index,
shared across eligible arms. Give all cells the same ten fresh paired audit seeds per root. Keep
audit seeds invisible to search. Check disjoint namespaces across roots, stages, earlier work,
donors, smoke, development, B/C test registries and seed purposes except declared pairing.
Share no mutable state, prompts from previous cells, caches or answers. Verify seed replay and
identical first responses to identical requests on the actual device class before relying on pairing.

**Donor support.** Local -05's proposed bank has W = 20 histories only. It cannot cover absolute
remaining budgets above 20. Before checking support, match on task, proposer, edit class and
fraction of W remaining just before action in (0, ¼], (¼, ½], (½, ¾], (¾, 1]. Require at least
two distinct eligible donor roots in every reachable stratum at both caps. Exclude self-matches,
test and contemporaneous donors. Freeze bank and transform hashes, draw a donor root uniformly
then an eligible vector uniformly, and log ID and hash before action. Report balance, absolute
credit mismatch, context shift and donor concentration. If support is unknown or fails, price F
and S alone. A later breach of a signed assignment triggers a STOP under the batch rules.
F minus M describes sensitivity to substitution, including any lost context. It cannot isolate
edit identity if matching is poor. Defer any history-only replacement to a new design.

## What consumes the budget?

Charge every returned proposal or revision to the 80-call counter, including invalid proposals and
skips. Charge W for worker attempts, including failed training and both sides of each verification
pair. Preserve the first valid forced keep. Under rev 7 §5.2 two pairs cost four runs. Require a
four-charge fixture against the proposed harness because the D.3b note also says “two runs”.
At W = 5 a first keep and a second candidate leave at most three credits. Mask verification before
action, apply the ordinary posterior keep rule and log unfunded requests. Test three versus four
credits, first keep, failure, duplicate skips, exact exhaustion and call 80. Never truncate or borrow.

At W = 40 a policy averaging fewer than one run per two calls cannot fill W. Among 126 released A5
campaigns at W = 20, ten used at least 40 calls and three hit 80. S has no screening path to
saturation and filled every historical cap. Still count invalid calls and revisions for S. For each
task, policy and cap show how many filled W, reached 80, reached both, or ran out of calls short of W.
Report unused credits, stop reasons, cumulative runs at calls 20/40/60/80, calls per run (undefined
at zero), distinct configurations, skips, invalid calls and requested, affordable and executed verifies.
Carry only terminal spending counts beyond termination. Keep every call-limited outcome.
Any binding call cap confines interpretation to this joint regime. A proportional-call test needs
separate approval.

For a later pacing check, force F and M to run each admissible nonduplicate once under identical
filtering, disable verification and vary only the distribution in the posterior keep rule.
A gap that disappears is consistent with screening or verification driving the difference. A gap
that persists can reflect the keep rule and later history changes. Use Local -05's keep-only replay
for common histories. Do not select starts by realized spending. Neither paced arm is priced here.

## One primary estimate and two readings of its interval

For every assigned primary campaign use the actual last incumbent, even after early termination.
Compute oriented final-minus-start gain on the paired audits in raw units by task and divide by
the fixed task noise scale for Y (rev 7 §7.1). For each stage 1 root i form

    D_i = (Y_F,40 − Y_S,40) − (Y_F,5 − Y_S,5).

Average the seven task means equally. With sample variance s²_d of D in task d, set v_d = s²_d/k,
SE = sqrt(sum v_d)/7 and df = (sum v_d)² / sum[v_d²/(k−1)]. Use one two-sided Welch test at 5%
and its 95% interval [L, U]. At zero total variance give only the estimate. Resample whole roots
within task 10,000 times for a descriptive percentile interval. Show task effects, levels, leave-one-task-out
sensitivity, the paired shape on the subsample and supported F−M estimates without additional tests.

- **Direction.** L > 0 supports an increase in Kev's advantage when the cap rises and verification
  becomes feasible. U < 0 contradicts that prediction. Otherwise the direction is unresolved.
  An improvement in the difference can coexist with a worse level at both caps.
- **Size.** Predeclare 0.30 as the proposed smallest increase worth targeting. If U < 0.30,
  report that the interval rules out amplification of 0.30 or more in this regime. This can hold
  even if L > 0. Otherwise that size remains possible. An interval covering zero with half-width
  ≥0.30 is too wide for a precise directional reading. Report both checks from the same interval.
  Neither licenses equivalence, a pure worker effect, an edit-information claim or task transfer.

An alternative primary replaces 5 with 10 in both stages. Verification is feasible at both
endpoints, though it may never fire. Put 5 and 20 in the shape sample and match M to 10 and 40.
Choose **one** contrast before the pilot. Never switch on observed results.

## How large could the study be?

The released [D.3a LADDER−A2 contrast](../reports/d3a_analysis_20261201/d3_analysis_20261201.json)
gives within-task SDs 0.8472, 0.0715, 1.9940, 0.3635, 0.4436, 0.7731 and 2.9761.
Their root sum of squares is 3.806, **1.253 times** the A5−A2 value of 3.037.
LADDER−A2 better represents the change of policy family. Neither measures F−S at either new cap.

Let s_d be that LADDER−A2 SD. Model interaction SD as
s_d sqrt(c + r − 2ρ sqrt(cr)), with c the variance multiplier at 40, r the low-cap multiplier
and ρ the correlation between paired differences across caps. The [released A5 rows](../reports/d3b_final_20261210/r1_d3_outcome_v2.json)
give ratios of summed within-task checkpoint variance to terminal variance of 0.479 at 5 and
0.760 at 10. Use those marginal ratios as sensitivity proxies for r. Growth at 40 is unknown.

| Scenario | Aggregate SD | Power at 420 roots, .20 / .30 | Power at 560, .20 / .30 | Median 95% half-width at 560 |
|---|---:|---:|---:|---:|
| L1, c = 1, ρ = 0 | 4.6279 | 0.6406 / 0.9360 | 0.7671 / 0.9814 | 0.1456 |
| L2, c = 1.5, ρ = 0 | 5.3534 | 0.5222 / 0.8557 | 0.6464 / 0.9359 | 0.1683 |
| L3, c = 2, ρ = −.25 | 6.5565 | 0.3760 / 0.6962 | 0.4807 / 0.8125 | 0.2062 |
| L4, L2 with 25% larger SDs if pairing weakens | 6.6918 | 0.3644 / 0.6738 | 0.4607 / 0.7979 | 0.2105 |
| U, independent A5-like marginals for both arms, c = 1.5 | 6.1825 | 0.4155 / 0.7455 | 0.5238 / 0.8583 | 0.1942 |
| T, L2 with 10 replacing 5 | 5.7208 | 0.4708 / 0.8070 | 0.5876 / 0.9061 | 0.1800 |

Each row uses 50,000 Gaussian simulations per size with independent roots and complete audits.
Null rejection ranged from .0479 to .0524. Monte Carlo SE is at most .00224. These are fixed-size
sensitivities. The ceiling does not guarantee 80% detection. At 0.20 even L1 falls short.
The 420-root example is for comparison with the review, outside the proposed batch grid.

**External sizing rule.** From eight pilot D values per task take A = sqrt(sum of seven
within-task sample variances). Use the unrounded anchors.
Size on an approximate upper 80% limit A × sqrt(ν / χ²₀.₂(ν)), with ν fixed by the
anchor variance shares, 7(sum s_d²)² / sum s_d⁴ ≈ 15.43. This scales A by 1.203.
It assumes a common rescaling of the anchor shape. Check the task spreads and tail sensitivity
before approval. Heavy tails or a very different variance profile can invalidate that approximation.

Take the smallest k in 24, 32, …, 80 whose two-sided noncentral t planning power at 0.30 reaches
80% using k−1 degrees of freedom and noncentrality 7 sqrt(k) × 0.30 / upper limit.
This conservative df is for sizing only. With A equal to the L2 anchor the limit is about 6.44,
requiring k = 80. If the limit exceeds 6.6225 (use the exact computed cutoff), variance vanishes,
or assumptions fail review, defer and redesign. **If the required sample exceeds 560 roots, defer.**
This rule already covers spreads above 1.5 times the anchor. Even A just above 5.507
(about 1.03 times L2) exceeds the size ceiling under the central assumptions.
In simulated L2 pilots the limit covers the true spread in 80.4% of cases. About 38% require
deferral on size alone and 62.0% fit before operational checks. In L4 only 18.1% fit. These frequencies describe uncertainty before
any pilot has run. No interim resizing, borrowing or replacement in stage 1.

### Reproduce the planning simulation

Run the following with Python 3.11.5, NumPy 1.24.3 and SciPy 1.11.1 from the research root.
Use the released summaries and published D.3b outcome table only. The scenario rows give
scenario, roots, aggregate SD, median half-width, null rejection and power at .20 and .30.

~~~python
import json
from pathlib import Path
import numpy as np
from scipy.stats import chi2, nct, t

base = Path("docs/r1/reports")
a = json.loads((base / "d3a_analysis_20261201/d3_analysis_20261201.json").read_text())
b = base / "d3b_final_20261210"
summary = json.loads((b / "analysis.json").read_text())
data = json.loads((b / "r1_d3_outcome_v2.json").read_text())
nodes = a["nodes"]
assert nodes == summary["nodes"] and len(nodes) == 7

def spread(record, stage, label):
    c, = [c for c in record["families"][stage]["contrasts"] if c["contrast"] == label]
    return np.array([c["per_node"][d]["sd"] for d in nodes])

s = spread(a, "D.3a", "LADDER - A2")
old = spread(summary, "D.3b", "A5 - A2")
norm = np.linalg.norm
print("anchors", s.round(4), norm(s), norm(old), norm(s)/norm(old))
for w in ("5", "10", "15", "20"):
    def level(stage, arm):
        cells = summary["secondary"][stage]["budget_curve"][arm]
        return np.mean([cells[d][w]["mean"] for d in nodes])
    print("checkpoint", w, level("D.3b", "A5") - level("D.3a", "LADDER"))

rows = [x for x in data["rows"] if x["arm"] == "A5"]
def marginal(w):
    result = []
    for d in nodes:
        values = [(x["y_raw_w"][w] if w else x["y_raw"]) / data["sigma_node"][d]
                  for x in rows if x["node"] == d]
        assert len(values) == 18 and np.isfinite(values).all()
        result.append(np.var(values, ddof=1))
    return np.array(result)

v5, v10, vt = map(marginal, ("5", "10", None))
r, q = v5.sum()/vt.sum(), v10.sum()/vt.sum()
print("ratios", r, q)
def interaction(c, rho=0, low=r):
    return s*np.sqrt(c + low - 2*rho*np.sqrt(c*low))

models = dict(L1=interaction(1), L2=interaction(1.5), L3=interaction(2, -.25),
              L4=1.25*interaction(1.5), U=np.sqrt(3*vt + 2*v5), T=interaction(1.5, low=q))
rng = np.random.default_rng(2026121307)
R = 50000
for name, sd in models.items():
    for k in (60, 80):
        err = (rng.normal(size=(R, 7))*sd).mean(axis=1)/np.sqrt(k)
        v = rng.chisquare(k-1, size=(R, 7))*sd**2/((k-1)*k)
        df = v.sum(axis=1)**2*(k-1)/(v*v).sum(axis=1)
        assert np.all((df >= k-1) & (df <= 7*(k-1)+1e-8))
        h = t.ppf(.975, df)*np.sqrt(v.sum(axis=1))/7
        rates = [np.mean(np.abs(err+d) > h) for d in (0, .2, .3)]
        print(name, 7*k, *("%.4f" % x for x in (norm(sd), np.median(h), *rates)))

# Pilot rule. Find the largest aggregate SD compatible with 80% planned power.
from scipy.optimize import brentq
def limit(k, effect=.30):
    crit = t.ppf(.975, k-1)
    def gap(z):
        return nct.sf(crit, k-1, z) + nct.cdf(-crit, k-1, z) - .80
    return 7*np.sqrt(k)*effect/brentq(gap, 0, 10)

grid = np.arange(24, 81, 8)
limits = np.array([limit(k) for k in grid])
print("n", grid*7, "limits", limits.round(4))
nu = 7*(s@s)**2/(s**4).sum()
print("pilot df and multiplier", nu, np.sqrt(nu/chi2.ppf(.20, nu)))
for name, sd in models.items():
    est = np.sqrt((rng.chisquare(7, size=(R, 7))*sd**2/7).sum(axis=1))
    upper = est*np.sqrt(nu/chi2.ppf(.20, nu))
    anchor = norm(models["T" if name == "T" else "L2"])
    feasible = (est <= 1.5*anchor) & (upper <= limits[-1])
    print(name, "coverage, fit", np.mean(upper >= norm(sd)), np.mean(feasible))
~~~

## Resource envelope

The full four-cap design for n roots and a arms would require 4na campaigns, ≤75na search
runs and ≤320na calls. At n = 560 and a = 3 that is 6,720 campaigns. Under staging the primary
uses 4n campaigns, ≤90n runs and ≤320n calls. The subsample adds work inside existing roots.
Each campaign allows 20 additional audit fits for ten paired seeds, including both endpoints
without reuse. Reserve these separately. The proposer column assumes 10 GPU-seconds per call.

| Stage or addition | Roots | Campaigns | Runs ≤ | Calls ≤ | Audit fits ≤ | Proposer GPU-h | Proposed all-in ceiling (GPU-h) |
|---|---:|---:|---:|---:|---:|---:|---:|
| P only | 56 | 224 | 5,040 | 17,920 | 4,480 | 49.8 | 65 |
| Stage 1 primary at cap | 560 | 2,240 | 50,400 | 179,200 | 44,800 | 497.8 | — |
| Add F and S at 10 and 20 | 168 | 672 | 10,080 | 53,760 | 13,440 | 149.3 | — |
| Add M at 5 and 40 if supported | 168 | 336 | 7,560 | 26,880 | 6,720 | 74.7 | — |
| Stage 1 without M | 560 | 2,912 | 60,480 | 232,960 | 58,240 | 647.1 | 722 (costing only) |
| Stage 1 with M | 560 | 3,248 | 68,040 | 259,840 | 64,960 | 721.8 | 722 (costing only) |

**Admission constraint.** Propose hard all-in ceilings of **65 GPU-h for P** and, for later costing
only, 722 GPU-h for stage 1. The table alone does **not** show feasibility. At one extra GPU-second
per forecast, up to 8,960 pilot and 143,360 stage 1 requests (including original vectors for M)
would add 2.49 and 39.82 GPU-h. The original 50 GPU-h estimate covered only the proposer.
The [review](https://github.com/dowlingwong/Agent_paper_B/blob/77d052a4efd9b0f512e5e47b2c95d7dd0c371e38/docs/r1/reviews/BUDGET_SCALING_DESIGN_REVIEW_20261213.md)
estimates 15–20 GPU-h at the observed pace. Pricing all 17,920 calls at the observed maximum
of 11.56 seconds gives 57.54 GPU-h. With forecasts that leaves about 5 GPU-h for warmup,
isolation and other charges. The observed maximum cannot guarantee a future bound.
Require measured worst-case reservations covering proposer, sidecar, warmup, isolation checks
and all other device charges within the ceiling before admission. Otherwise defer and reprice.
No automatic increase. Reserve no retries or new training. Track tokens, donor construction,
lookup, occupancy and overlap separately. Charge failed worker attempts within W.

At two CPU-seconds per fit the pilot costs up to 2.8 search and 2.49 audit CPU-h, stage 1 with M
37.8 and 36.09. At 10 MiB per campaign and 1 MiB per audit fit allow 6.56 and 95.16 GiB,
plus logs, models, scratch and backups. All prices are illustrative. Compute must refresh
[capacity](../../../canon/COMPUTE.md), rate bounds and signed resource limits. A candidate is
Ada for proposer and sidecar, T0 CPU workers and deepthought audits (≤16 workers, ≥10 CPUs free).
Confirm leases, device class and cross-host checks. Reserve outstanding writes plus candidate
peak plus 5 GiB per volume. Report each approved notification crossing once.

## What stops the study?

These are proposed controls for new work. They leave the signed D.3 rules unchanged.

- **Feasibility.** Count F roots that use 80 calls with fewer than 40 runs at W = 40.
  Filling both limits together does not count. Show denominators and flags by task after its first
  eight roots (flag ≥2/8). For P, freeze and route for redesign if ≥12/56 across tasks (≥20%).
  Review the whole pilot before proceeding, including spread, cost, four-charge behavior and
  device replay. For stage 1, check the first batch of each task as one balanced wave before
  any second batch, then each additional balanced wave. At ≥20% cumulatively across tasks
  STOP and route, never resize. Task flags alone prompt reporting. Collect no further roots
  under a stopped stage. Report incomplete stages descriptively without a primary verdict.
- **Failures.** At each batch close, STOP if pooled failed worker attempts exceed 18.53% of
  charged worker attempts so far in that stage, including verification on both sides (rev 7 §10
  precedent). Record zero denominators separately. Retain all scientific failures. Immediately
  STOP on the first invalid, failed, missing or nonfinite required audit seed, missing assigned
  cell, undeclared runtime error, assignment breach or invalid measurement. Show missingness by
  arm. Never drop a damaged pair to recover a test. No structural empty roots are expected.
  Retain valid zero-edit starts at zero gain, ties, negative outcomes and all early stops.
- **Integrity.** Freeze admission on refusal, unresolved intent, receipt or cost mismatch,
  pin drift, cross-talk, duplicate work, spill or forecast breach of any hard cap. Preserve
  the scene. Reconcile read-only and alert the coordinator. No automatic retry or resume.

### Handoff

Follow [batch §§1–5](../runbooks/BATCH_EXECUTION.md). One indivisible task/start includes all
assigned campaigns and audits. P has seven batches of eight. Stage 1 has 7k/8 such batches
(up to 70), split by task and stage. Lock wave order, cell permutations and paired seeds.
Use up to two independently proven lanes, otherwise cleared serial only. Require A/A restoration,
sibling sentinel, service isolation, lease reconciliation, unique persisted intents and job IDs,
worst-case reservations, 60-second monitoring and independently verified receipts. Permit refill
and ordinary same-stage handoff only under explicit signed permission after checks. No automated
analysis, release, STOP handling beyond freezing and reporting, or cross-stage transition.

Local supplies the manifest, validated seed and order maps, charge fixtures and optional support
receipt. Compute supplies a ledger keyed by stage/task/start/arm/W/attempt with start and seed hashes,
order, actions, costs, devices, failure classes, pace and terminal codes, plus separate audit hashes.
Reconcile every assigned, complete, empty, failed, blocked and retried root, child, charge and
reservation in hash-linked batch receipts. Separately authorized analysis reports task estimates,
intervals, support, costs and exceptions. Writer uses reviewed releases only. Coordinator routes
the [v1.0 review](https://github.com/dowlingwong/Agent_paper_B/blob/a7433f126eb2afd965fac87d4ffc77b58a36c040/docs/r1/reviews/BUDGET_SCALING_DESIGN_REVIEW_20261213.md)
recheck, confirms pairing and STOP rules, then seeks the author's design choices. Any launch
needs separate stage approval, reviewed Tier E documents, verified pins and signed checks.

## AUTHOR decision sheet

**Proposed reply (NOT yet given by the author)**

“Adopt the seven recommendations below for design v1.1 and pilot costing only. Reserve no
resources. Authorize no collection, protected read, retry, release or change to D.3.”

The last column gives the exact proposed PLAN text for each choice. All seven rows are unsigned.

| Decision | Recommendation, alternative and cost | Draft row text |
|---|---|---|
| 1. Scope | Choose staging to test feasibility before bulk spend. Checkpoints alone cost zero new campaigns and leave the question open. The full design costs 6,720. | **R1-B-BUDGET-STAGES** — Keep D.3 checkpoints descriptive. Plan a 224-campaign external pilot, then separately consider up to 560 fresh roots including a 168-root shape sample, at most 3,248 stage 1 campaigns. Design only. |
| 2. Caps | Choose 5 vs 40 for the wider deployment contrast. At 10 vs 40 both can fund verification. That alternative adds 560 pilot runs and 4,760 stage 1 runs at full size with M, at unchanged call ceilings. | **R1-B-BUDGET-CAPS** — Plan one primary change in audited Kev minus LADDER gain from 5 to 40 announced runs at 80 calls, including the switch from unavailable to feasible verification. Use 10 and 20 for shape only. |
| 3. Effect and bound | Target 0.30 to keep the study within consideration. No observed interaction supports this size. At 0.20 even 560 roots fall short in every scenario. The interval reading costs no extra runs. | **R1-B-BUDGET-SIZE** — Plan for 80% detection at 0.30 task noise units. Use one two-sided 95% interval for direction and report amplification of 0.30 or more excluded only when its upper limit is below 0.30. |
| 4. Donors | Include M only with support, otherwise omit it. Adds at most 336 campaigns and 7,560 runs. Requiring it would risk blocking the primary. | **R1-B-BUDGET-M** — Keep F versus S independent of M. Include secondary M only at 5 and 40 on the shape sample after predeclared fractional-budget matching and development support checks pass. |
| 5. Pilot use | Prefer external to pooled sizing. Spend 56 roots outside inference to avoid interim adaptation. These are the same 224 campaigns as item 1. | **R1-B-BUDGET-PILOT** — Use eight development roots per task for feasibility and spread only. Never pool. Size fresh work by the v1.1 upper-limit rule. Defer and redesign if the required size exceeds 560 roots. This includes spreads above 1.5 times the anchor. |
| 6. Saturation | Use 20% instead of 50% because screening can consume calls before runs. No extra campaigns. A trigger defers scaling and requires redesign. | **R1-B-BUDGET-PACE** — Report F call saturation by task. At 80 calls short of 40 runs on at least 20% of pilot roots or a cumulative stage 1 wave check, STOP and route for redesign without resizing. |
| 7. Spend | Choose the pilot ceiling only over committing up to 722 GPU-h later. Allow about 60 GPU-h for calls and forecasts at the high rate plus 5 for overhead. Defer if all charges cannot fit. | **R1-B-BUDGET-COST** — Set a 65 GPU-hour all-in planning ceiling for the pilot only. Require verified cost bounds and separate signed approval before collection. No stage 1 allocation or launch authority. |
