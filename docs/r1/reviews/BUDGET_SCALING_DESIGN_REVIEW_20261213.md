# Review: budget-scaling design v1.0 (writer/20261213-05)

**Independent design review · 13 December 2026 · reviewer: Claude (fresh; did not write the design)**

| Item | Pin |
|---|---|
| Design under review | `writer-20261213-05-design-budget-scaling` @ `73617474fbb810b1a7310a5397fbf671eed4e137`, `docs/r1/proposals/PAPER_B_BUDGET_SCALING_20261213.md` (SHA-256 `fc0fc1b1…5df5`, matches the report) |
| Delivery report | `origin/coord/writer` `6d7b9cb31`, `reports/20261213-05-design-budget-scaling.md` |
| Cards | `origin/coord/coordinator` `tasks/local/20261213-06-budget-scaling-design.md`, `tasks/writer/20261213-05-design-budget-scaling.md` |
| Governing spec | `origin/main` `9e44891c`: runbook `AUTOML_AS_DAC_NEXT_PHASE_20261126.md` §2 and §4B, `canon/PAPER_B_PLAN.md`, `BATCH_EXECUTION.md` §1, `canon/agents/design/SOUL.md`, signed D.3 rev 7 §§4, 5, 7.5 |
| Data read | Released aggregates only: `d3b_final_20261210/analysis.json` (SHA-256 `91d50b8c…8989`, matches the report), `d3b_final_20261210/r1_d3_outcome_v2.json` (released D.3b rows, `81be8b5a…3ea5`), `d3a_analysis_20261201/d3_analysis_20261201.json` (`e4218377…62b3`). No sealed, test, gate, evaluation-label or credential file was opened. No server or remote run. |

## Verdict: CHANGES REQUIRED (bounded; a text-level v1.1, no new data)

The existing-data specification is correct and the primary estimand follows §4B. The simulation
reproduces byte for byte. Four problems need a revision before this goes to the author with a price.
(M1) The variance anchor does not match the contrast or the randomization. The 560 figure survives, but for
different reasons than stated. (M2) The matched arm M probably has no donor support at W = 40, and the
design makes the primary hostage to that secondary arm. (M3) 6,720 campaigns is not proportionate to
a planning effect that no released data support. A staged design gives the same primary power for
about half the cost after a cheap pilot. (M4) The saturation flag at 50 % is too lax, and saturation is
one-sided because S cannot saturate.

## 1. Existing checkpoint curves Y(w) versus a budget intervention

**Pass.** The proposal says plainly that a checkpoint in a 20-run campaign describes progress under that
cap and does not measure the effect of announcing a smaller cap (§4B). It forbids carry-forward, keeps
`n`, `missing_w` and the assigned 18, and limits paired comparisons to matched start, incumbent,
orientation, scale and support. The rule matches rev 7 §7.5(a): "A campaign that ended before w has
**no** Y(w) (`missing_w`, never imputed)", and `y_raw_w` is null iff `worker_runs < w` (§8). The
runs-to-match rule matches §7.5(c).

Independent recount from the released `analysis.json` (`secondary[stage].budget_curve`):

| Arm | Reached 5 / 10 / 15 / 20 | `n + missing_w` | Proposal |
|---|---|---|---|
| A0, A0R, A1, EGATE, LADDER | 126 / 126 / 126 / 126 | 126 at every w | matches |
| FIXR3 | 126 / 126 / 126 / **0** | 126 | matches (mean 18.0 worker runs, so 20 is never reached) |
| A2 | 126 / 126 / 125 / 121 | 126 | matches (`usage.D.3a.A2.ended_on.llm_call_cap = 5`; 20-run misses are tabular 4, climate 1) |
| A3 | 126 / 126 / 125 / 123 | 126 | matches |
| A5 | 126 / 126 / 125 / 123 | 126 | matches |

The total is 9 arms × 7 tasks × 4 w = **252 cells**, as stated. Tabular at w = 20: A2 0.870 (n = 14) and A5 1.890
(n = 17), both as stated. The A5−A2 terminal tabular contrast is +1.163 and A2−A0 is −0.652, as stated. Headline
numbers check out: A5 0.695, LADDER 0.702 (terminal and w = 20 task-mean), 26.15 and 20.23 calls, and A5−A2
0.231 with Holm p = 0.129. On the released D.3b rows, all 246 campaigns that reached 20 have `y_raw_w["20"] == y_raw`
exactly, with zero null-rule violations across 252 × 4 checkpoints. (The D.3a rows are not released on
main, so the proposal is right to route individual equality through a validation receipt.)

*Minor (m1).* The proposal could add a one-line descriptive number that belongs in this section and bears on
M3. On equal-weighted task means of the released checkpoints, A5−LADDER is **+0.067 at w = 5, −0.016 at 10,
−0.054 at 15 and +0.012 at 20**. Within 20-run campaigns the gap does not widen with budget. This is
unpaired across stages, has different survivors and is not an intervention, so label it descriptive.
It is the only released signal about the planning effect.

## 2. Is the primary interaction well defined?

| Element | Assessment |
|---|---|
| Arms | S = frozen G2 LADDER margin (matches the D.3a LADDER behaviour: duplicates executed, ≈1 call per run). F = frozen A5. M = A5 with a donor-substituted distribution from Local -05. Matches §4B's "task threshold, full forecaster and the matched control from A". |
| Contrast | D_i = (Y_F,40 − Y_S,40) − (Y_F,5 − Y_S,5) is exactly the §4B example. One two-sided 5 % test, equal task weights, Welch–Satterthwaite df: formula correct. |
| Paired unit | Root = task × start × instance seed, carrying all 12 cells (3 arms × 4 W) and their audits, with ten common audit seeds. Correct. |
| Randomization | Cell order and stream assignment are permuted per root with saved keyed draws. Acceptable, but see M1 on common random numbers. |
| Proposer cap | 80 calls held fixed across W, as §4B requires. |
| W = 5 verification | Correct. Rev 7 accounting charges `2 r` per verify (line 246), so r = 2 costs 4. After the forced first keep and one candidate, at most 3 credits remain, so KG verification is **structurally infeasible at W = 5**. Masking before action and logging the unfunded request is the right handling. The required four-charge fixture is a good catch. |
| W = 40 saturation | Diagnostics are well chosen: fraction reaching W, calls at 80, both limits, unused runs, requested, affordable and executed verifies. The threshold is wrong; see M4. |
| Resource formulas | 4na campaigns, 75na runs (5+10+20+40) and 320na calls (4 × 80) are exact. All table entries recompute: 6,720 / 126,000 / 537,600 / 134,400 / 358,400, and 11,200 / 210,000 / 896,000 / 224,000 / 716,800 with paced arms. The illustrative prices also recompute: 1,493.3 and 99.6 device-hours, 70 and 74.7 CPU-hours, 196.875 GiB. |

*Major (M5, estimand wording).* F at W = 5 is A5 with verification masked. F at W ≥ 10 has verification.
The primary interaction therefore mixes "more budget" with "the verification channel switches on". This is
inherent to §4B's {5, 40}, but the frozen primary must say so in its claim sentence. The author should be
offered **10 vs 40** as an alternative primary in which verification is feasible at both caps (power
below). Similarly, Kev and the G2 LADDER margins were fitted on W = 20 histories, so F and S at W = 40
run out of the calibration range on the budget input. That is part of the deployed-policy estimand, but
it must be stated.

*Minor (m2).* The sentence "Charge every proposal and revision, including invalid calls and skips" does not name
the counter it charges. Charges go to the 80-call counter, not to W, by rev 7 accounting. Say so explicitly
next to the worker-run charging sentence.

## 3. Simulation re-run and variance assumptions

**Reproduction.** The embedded script was extracted from the proposal (SHA-256 `fe5943fa…24c3`, matches) and
run with `python -I` (Python 3.11.5, NumPy 1.24.3, SciPy 1.11.1, the stated versions) in
`~/.paperb-coordinator/rev-budget-20261213`. Stdout SHA-256 is `e74ae052…ed0ff`, identical to the report. All six table
rows match. At 560 roots the stress case gives **0.8730 at 0.30 and 0.5452 at 0.20**. The 0.80 − 2·MCSE
selection rule picks 560, because 448 gives 0.7965 in the stress case. The Monte Carlo machinery is correct:
the sufficient-statistics draw, the Welch df bounds asserted and null rejection at 0.046–0.054.

**The assumptions are where the problems are.**

*M1 (major): anchor contrast and pairing regime are mismatched.*

1. **Wrong comparator in the anchor.** The SDs are those of A5−A2, two forecaster-family arms with the same rule
   layer. The primary contrast is A5-type versus the static LADDER. The released D.3a `LADDER − A2`
   per-task SDs are `.8472, .0715, 1.9940, .3635, .4436, .7731, 2.9761`, with √Σs² = **3.806**. The anchor's
   A5−A2 gives **3.037**. The ratio is **1.253**. The proposal's "1.25 multiplier" therefore does not stress
   anything: it equals the comparator correction, and the "stress" rows are close to a central case.
2. **Common random numbers.** In D.3 every arm shares the instance seed as train and split seed, and the same
   D26 proposer seed stream ("arms are paired until their first different decision", rev 7 §4.1). The
   released correlations show how strong this pairing is. Per task, corr(A5, A3) at terminal is 0.42–0.97,
   and the D.3a A0R−A0 digits SD is 0.03. The proposal instead gives **every cell independent proposer,
   worker and verification streams**. The anchor was measured under CRN, but the design removes CRN.
   That inflates the F−S variance at each W by an unknown factor. The released data cannot separate the
   start effect from CRN.
3. **Equal SDs at both caps.** The released A5 within-task variance at checkpoint 5 is 0.48× terminal (0.76×
   at 10). Variance at W = 40 is unmeasured, and it grew 2.1× from 5 to 20.

The reviewer simulation (appendix) uses the same estimator and Monte Carlo design. It re-anchors on LADDER−A2,
uses s₅² = 0.48 s₂₀², and varies W = 40 growth c and correlation ρ:

| Scenario (per-task SD of D) | √Σsd² | 420 roots: 0.20 / 0.30 | 560 roots: 0.20 / 0.30 / half-width | 840 roots: 0.30 |
|---|---:|---|---|---:|
| Proposal stress (1.25·A5−A2, ρ = −.25, equal SDs) | 6.00 | .429 / .768 | .554 / .878 / .189 | .968 |
| L1 LADDER−A2, c = 1, ρ = 0 | 4.63 | .637 / .935 | .764 / .980 / .146 | .999 |
| L2 LADDER−A2, c = 1.5, ρ = 0 | 5.35 | .518 / .853 | .640 / .936 / .169 | .990 |
| L3 LADDER−A2, c = 2, ρ = −.25 | 6.56 | .374 / .694 | .472 / .812 / .206 | .940 |
| L4 1.25·LADDER−A2 (CRN lost), c = 1.5, ρ = 0 | 6.69 | .369 / .675 | .463 / .798 / .210 | .929 |
| U independent campaigns, empirical A5 marginals, c = 1.5 (upper bound: start effects not removed) | 6.18 | .408 / .742 | .530 / .861 / .194 | .960 |
| T1 10-vs-40 primary, LADDER−A2, c = 1.5, ρ = 0 | 5.72 | .471 / .808 | .582 / .903 / .180 | .982 |

A nonparametric check resamples the released empirical A5 shapes at k = 80 per task. It gives null rejection
**0.053** and power **0.880** at 0.30. Heavy tails in tabular and climate cost little, but the test is slightly
liberal (0.054 at 840; MCSE ≈ 0.003).

**Conclusion on (3).** Power of 0.80–0.98 at 0.30 with 560 roots holds across defensible released-data
anchors. Below 0.30 the design is weak: at 0.20 every scenario gives 0.46–0.76. The 560 number is
acceptable, but the stated rationale needs these changes:

- (a) Re-anchor on LADDER−A2.
- (b) Either adopt CRN within root × W across arms, which matches the anchor regime and is recommended
  below, or treat L4 and U as the base case.
- (c) Model unequal SDs at 5 and 40.
- (d) Say that **0.30 has no empirical support**. The only released signal (m1) is a descriptive A5−LADDER gap
  that shrinks from 0.067 to 0.012 between checkpoints 5 and 20. "Price before deciding" is right, but the
  author should see that the most likely outcome is an interval around zero with a half-width of about
  0.15–0.21.

**Recommended fix for M1: common random numbers within root × W.** Key the proposer seed on (root, W,
budget index, revision) and the worker train and split seeds on the root, shared by F, S and M at the same
W. This is the D.3 rev 7 §4.1 law. Seed allocation is still randomized at the root level, as §4B requires.
CRN is estimand-neutral, matches the regime that produced every released SD, and on these anchors is
worth roughly the gap between L1/L2 and L4, about 25–35 % fewer roots for the same power. Prompts differ by
W, so sharing streams across W buys little. Keep different W independent, or share streams across W for
simplicity. Independence across cells remains required for mutable state, caches and answers (no carry-over).
Determinism on the proposer device class must be checked in the pilot. D.3 relied on deterministic H200
behaviour. The D.3b rows are RTX 6000 Ada.

## 4. Proportionality and a staged alternative

The full proposal is 6,720 campaigns, ≤126,000 runs, ≤537,600 calls and ≤134,400 audit fits. That is about
**5.9× all of D.3a + D.3b** (9 arms × 126 = 1,134 campaigns), at the illustrative 10 s per call ≤1,493
device-hours of proposer time (expected maybe a third of that at the D.3 pace of about 1.0–1.3 calls per run). It
is for a §4B question that the card lists as P2, with a planning effect that no released data support.
Arms and intermediate budgets do not buy primary power, because Var(D) depends only on roots. **Not
proportionate as a first commitment.**

**Recommended staged design (reviewer's Option A′):**

| Stage | Roots | Cells per root | Campaigns | Runs ≤ | Calls ≤ | Audit fits ≤ | Device-h ≤ at 10 s/call |
|---|---:|---|---:|---:|---:|---:|---:|
| P (external pilot, development namespace, never pooled) | 56 (one batch of 8 per task) | F, S × W ∈ {5, 40} | 224 | 5,040 | 17,920 | 4,480 | 49.8 |
| 1 (primary) | 560 (or the pilot-sized n) | F, S × {5, 40} | 2,240 | 50,400 | 179,200 | 44,800 | 497.8 |
| 1s (shape + M subsample, first 24 roots per task) | 168 | F, S × {10, 20}, plus M × {5, 40} if support passes | 672 + 336 | 17,640 | 80,640 | 20,160 | 224.0 |
| **Stage 1 + 1s total** | 560 | | **3,248 (48 % of 6,720)** | **68,040 (54 %)** | **259,840 (48 %)** | **64,960 (48 %)** | **721.8** |

Primary power is unchanged from §3. At 560 roots it is 0.80–0.98 for 0.30 depending on the anchor. At 420
roots (1,680 campaigns, ≤37,800 runs, ≤134,400 calls) it is 0.68–0.94. A two-budget **10 vs 40** primary
costs ≤100 runs per root (56,000 at 560) with the same campaigns and calls. It gives 0.90 at 0.30 on L2
and 0.81 at 420.

**What the pilot is for.** It is used for variance and feasibility only. Its effect estimate is reported
descriptively and never pooled. With 8 roots per task the Welch df for the total variance is about 15. The
10–90 % range of the estimated-to-true SD ratio is 0.76–1.22, so the required n is known within a factor
of about 0.6–1.5. That is enough for a go/no-go. Size Stage 1 on the pilot's upper 80 % variance bound, with
an author-set ceiling. The pilot also exercises the four-charge fixture, W = 5 masking, CRN determinism,
the W = 40 pace and A/A isolation on real campaigns. This is the "real production-path run before launch"
that past chunks needed.

**Results that make the experiment uninformative.** Pre-declare these and check them at the pilot:

1. F at W = 40 is call-capped before filling W on ≥20 % of pilot roots (see M4). Then the 40-cell contrast is a
   call-pacing comparison, and a proportional-call design is needed instead.
2. The pilot total SD exceeds about 1.5× the L2 anchor, so that 80 % power at 0.30 needs more than about 1,100 roots.
   Stop and report as unaffordable.
3. In Stage 1, a 95 % interval that contains zero and has a half-width at or above the planning effect. Pre-declare a
   **bounding readout**: if the upper limit is below 0.30 (or an author-chosen smallest effect of interest),
   report "no budget amplification of that size". That keeps a null informative. The proposal's "overlap
   with zero leaves direction open" is correct but incomplete.
4. Differential missing audits or an invalid paired cell. The proposal already blocks on these.

Already in hand: by released pacing at W = 20, 10 of 126 A5 campaigns used ≥40 calls (9 of them above 2
calls per run). Six D.3b campaigns hit 80 calls, one of them A3 climate at only 10 runs. Pace usually gets
worse later in a campaign as duplicates accumulate, so W = 40 saturation of F at 10–25 % is plausible
before any data. S runs at about 1 call per run and cannot saturate.

## 5. Batch units, stop rules and the donor dependency

**Batches.** Keeping each root intact (all arms, caps and audits), using 8 roots per task per batch (10 × 7 = 70
batches), allowing up to two proven lanes otherwise serial, with no borrowing, replacement or automatic retry,
and refusing to automate analysis or stage transitions all conform to `BATCH_EXECUTION.md` §1. The listed
freeze triggers conform to §§2–3. A 12-campaign root of up to 40 runs is heavy for one indivisible unit.
Under A′ a root is 4 campaigns, plus 4–6 in the subsample, which is easier to keep intact.

*Missing (m3).* There are no **stage-specific** stop rules. Add a pre-declared worker-failure STOP fraction
(rev 7 used 18.53 % for D.3), a W = 40 saturation monitor after the first batch per task (STOP-and-route only,
never resize), and an audit-failure threshold. These may stop the stage but never change n. That keeps
"no interim sample-size adjustment" intact.

*M2 (major): dependence on Local -05.* Local `20261213-05` has not delivered (coordinator STATE: Local is on X3/P0).
Its donor bank is drawn from Sweep 1/2 and D.3 development histories, which all ran at **W = 20**. The design
requires matching on "available budget context" with support at both extremes. At W = 40, states with more
than 20 remaining credits, or budget indices that W = 20 never reached, have **no donors by construction**. At
W = 5, states are a narrow subset. The design then says "stop this design for revision". That makes the
F−S primary, which needs no donor, hostage to a secondary arm. Required changes:

- (a) Decouple. F−S is primary and runs whatever happens with M. M enters only if Local -05's support check passes.
- (b) Pre-declare the budget-context coarsening, for example fraction of W remaining in bins, **before** the
  support check, or restrict M to W ∈ {5, 20}.
- (c) The paced pair (Option B) also depends on donors for M-paced. Keep it out of the first priced stage.

## 6. Level 2 choices for the author

| # | Decision | Options | Recommendation |
|---|---|---|---|
| L2-1 | Scope and staging | (A) price the 3-arm, 4-cap, 560-root design (proposal); (A′) external 56-root pilot, then a 2-arm {5, 40} primary at a pilot-sized n ≤ 560, with the shape and M subsample; (C) checkpoint table only | **A′**: same primary power, about 48 % of the campaigns, and a go/no-go before the bulk spend |
| L2-2 | Primary caps | {5, 40} (§4B example; verification masked at 5) or {10, 40} (verification feasible at both; somewhat smaller expected spread) | Author's call. If 5 is kept, the claim must say "including the switch-on of verification" |
| L2-3 | Planning effect and readout | 0.30 (560 roots) or 0.20 (more than 1,100 roots at stress), and whether to add a bounding readout | 0.30 **plus** a pre-declared bounding readout at the author's smallest effect of interest |
| L2-4 | M's role | M in the primary stage, or secondary and contingent on donor support, with a predeclared budget-context coarsening | Secondary and contingent; never blocks F−S |
| L2-5 | Pilot use | External (never pooled) or internal variance-only re-estimation | External: simpler, and keeps "no interim adjustment" literal |
| L2-6 | Saturation rule | 50 % (proposal) or 20 % of F roots failing to fill 40 by calls | **20 %**, checked in the pilot; report per task |
| L2-7 | Resource envelope | Device-hours ceiling for the pilot (≤50 h at 10 s/call) and Stage 1 (≤500–720 h) | Approve the pilot ceiling only; Stage 1 after measured rates |

Common random numbers within root × W (M1) and the stage stop rules (m3) are Level 1 design fixes. They do
not change the estimand, but the Coordinator should confirm them with the v1.1 revision. The proposed reply
in the proposal is labelled "Proposed reply for A". Relabel it "Proposed reply (NOT yet given)", per the
coordinator convention.

## Required for v1.1

1. **M1.** Re-anchor the power analysis on LADDER−A2. Adopt CRN within root × W, or make the no-CRN scenarios
   the base case. Model unequal SDs at 5 and 40. State that 0.30 is not supported by released data, and add
   the descriptive checkpoint gap (m1).
2. **M2.** Decouple M from the primary. Pre-declare the budget-context coarsening for donor matching, or
   restrict M's caps.
3. **M3.** Add the staged option A′ (pilot, then a 2-arm {5, 40} primary), the pre-declared uninformative-result
   rules and the bounding readout. Recommend A′, or explain why not.
4. **M4.** Lower the saturation threshold, report it per task, and note that saturation is one-sided (S
   cannot saturate).
5. **M5, m2, m3.** Claim wording for verification at W = 5 and the W = 40 calibration range, name the counter that
   call charges go to, and add stage stop rules.

## Appendix: reviewer simulation (released aggregates only)

Run from a scratch directory containing `d3b_rows.json`, produced with
`git show origin/main:docs/r1/reports/d3b_final_20261210/r1_d3_outcome_v2.json > d3b_rows.json`
(SHA-256 `81be8b5a…3ea5`). Command: `python -I review_sim.py <dir>`.
Script SHA-256 is `481ea8e8…decea1b2` and stdout SHA-256 is `65aa2037…a37edaab`.
The pilot-precision script is `82a27d9f…f3274e9266a` with stdout `60475691…bc2fa929ab28`.
Run under Python 3.11.5, NumPy 1.24.3 and SciPy 1.11.1. Runtime is under one minute.

~~~python
"""Reviewer sensitivity simulation for PAPER_B_BUDGET_SCALING_20261213 (review only).
Inputs: released aggregates only (D.3a analysis per-node SDs, D.3b analysis/rows).
Same estimator as the proposal: equal task weights, Welch-Satterthwaite df, two-sided 5%."""
import json, sys
import numpy as np
from scipy.stats import t

root = sys.argv[1]
rows = json.load(open(f"{root}/d3b_rows.json"))
sig = rows["sigma_node"]
nodes = ["digits_mlp","openml_breast_w","openml_climate","openml_credit_approval",
         "openml_ionosphere","openml_sonar","tabular_mlp"]
# Released per-task SDs (W = 20, common-random-number pairing in D.3)
sA5A2 = np.array([.8579,.0213,1.6551,.3520,.5772,.7700,2.1670])   # D.3b A5-A2 (proposal anchor)
sLA2  = np.array([.8472,.0715,1.9940,.3635,.4436,.7731,2.9761])   # D.3a LADDER-A2
# A5 marginal within-task variance at checkpoints 5, 10 and terminal (released D.3b rows)
def marg(w):
    out=[]
    for n in nodes:
        v=[(r["y_raw_w"][w] if w!="T" else r["y_raw"])/sig[n] for r in rows["rows"] if r["arm"]=="A5" and r["node"]==n]
        out.append(np.var(v,ddof=1))
    return np.array(out)
v5, v10, vT = marg("5"), marg("10"), marg("T")
print("A5 marginal var ratio sum(v5)/sum(vT)=%.3f sum(v10)/sum(vT)=%.3f"%(v5.sum()/vT.sum(), v10.sum()/vT.sum()))
r5, r10 = v5.sum()/vT.sum(), v10.sum()/vT.sum()

def sdD(s20, c, rho, rlow):
    # Var(D) = c s20^2 + rlow s20^2 - 2 rho sqrt(c rlow) s20^2
    return s20*np.sqrt(c + rlow - 2*rho*np.sqrt(c*rlow))

scen = {
 "P-stress (proposal: 1.25*sA5A2, rho=-.25, equal SDs)": 1.25*sA5A2*np.sqrt(2*1.25),
 "L1  LADDER-A2 anchor, c=1,  rho=0, low cap W=5":   sdD(sLA2,1.0,0.0,r5),
 "L2  LADDER-A2 anchor, c=1.5,rho=0, W=5":           sdD(sLA2,1.5,0.0,r5),
 "L3  LADDER-A2 anchor, c=2,  rho=-.25, W=5":        sdD(sLA2,2.0,-.25,r5),
 "L4  1.25*LADDER-A2 (no CRN), c=1.5, rho=0, W=5":   sdD(1.25*sLA2,1.5,0.0,r5),
 "U   independent campaigns, empirical A5 marginals, c=1.5, W=5": np.sqrt(2*1.5*vT+2*v5),
 "T1  10-vs-40, LADDER-A2 anchor, c=1.5, rho=0":     sdD(sLA2,1.5,0.0,r10),
}
rng = np.random.default_rng(20261213)
R = 20000
print("%-62s %6s %7s %7s %6s %6s %6s"%("scenario","roots","half","null",".20",".30",".40"))
for name, sd in scen.items():
    print("# %s  sqrt(sum sd^2)=%.3f"%(name, np.sqrt((sd**2).sum())))
    for k in [40, 60, 80, 100, 120, 160]:
        error = (rng.normal(size=(R,7))*sd).mean(axis=1)/np.sqrt(k)
        v = rng.chisquare(k-1,size=(R,7))*sd**2/((k-1)*k)
        df = v.sum(axis=1)**2*(k-1)/(v**2).sum(axis=1)
        h = t.ppf(.975,df)*np.sqrt(v.sum(axis=1))/7
        rates=[np.mean(np.abs(error+d)>h) for d in (0,.2,.3,.4)]
        print("%-62s %6d %7.4f %7.4f %6.3f %6.3f %6.3f"%("",7*k,np.median(h),*rates))

# Heavy-tail check: resample whole roots from released empirical shapes.
# Per task, D = (F40 - S40) - (F5 - S5) with all four drawn independently from A5's
# released per-task distribution (terminal for 40, checkpoint 5 for 5), deviations about the
# task mean scaled by sqrt(1.5) at 40. Start effects are NOT removed, so this is an upper bound.
def emp(w):
    return {n: np.array([(r["y_raw_w"][w] if w!="T" else r["y_raw"])/sig[n] for r in rows["rows"]
                         if r["arm"]=="A5" and r["node"]==n]) for n in nodes}
eT, e5 = emp("T"), emp("5")
print("# U-np nonparametric independent-campaign bound (c=1.5), 5000 reps")
for k in [80, 120, 160]:
    res=[]
    for d_eff in (0,.3):
        rej=0
        for _ in range(5000):
            means=[]; vs=[]
            for n in nodes:
                a=eT[n]-eT[n].mean(); b=e5[n]-e5[n].mean()
                D=(np.sqrt(1.5)*(rng.choice(a,k)-rng.choice(a,k))) - (rng.choice(b,k)-rng.choice(b,k)) + d_eff
                means.append(D.mean()); vs.append(D.var(ddof=1)/k)
            vs=np.array(vs); est=np.mean(means); se=np.sqrt(vs.sum())/7
            df=vs.sum()**2/((vs**2)/(k-1)).sum()
            rej+= abs(est) > t.ppf(.975,df)*se
        res.append(rej/5000)
    print("  roots %d  null %.4f  power(.30) %.3f"%(7*k,*res))
~~~

Pilot precision (scenario L2): with 56 roots the Welch df is 15.4, the 10–90 % range of the estimated-to-true
total SD ratio is 0.76–1.22 and the required-n ratio is 0.59–1.48. With 84 roots the df is 24.2, the SD ratio
0.81–1.18 and the required-n ratio 0.66–1.38.

Scratch artefacts are kept in `~/.paperb-coordinator/rev-budget-20261213/`: `sim.py`, `sim_stdout.txt`,
`review_sim/` and the released inputs as copied.

## Re-check 13 Dec (v1.1)

**What was checked.**

- Design v1.1: branch `writer-20261213-07-budget-design-v1-1` @ `8ad82a02dd6fa1901dee8932c87a98f825890233`. Proposal SHA-256 `973f26fd…4bea8c`, matches the report.
- Writer report: `origin/coord/writer` `55522149d`, `reports/20261213-07-budget-design-v1-1.md`.
- Data: released aggregates only, as before.

**Verdict on v1.1: ACCEPTED WITH MINORS.** M1–M5 and m1–m3 are addressed as specified. Two minors remain, and one of them (R1) must be fixed before the decision sheet goes to the author.

**Simulation re-run.** I extracted the embedded script (SHA-256 `c51c89fc…b0cfd1`, matches the report) and ran it with `python -I` from the research root at `origin/main`, using Python 3.11.5, NumPy 1.24.3 and SciPy 1.11.1. Stdout SHA-256 is `0f95cb1f…3d90b8`, byte-identical to the report.

All of the following match the v1.1 table and my own v1.0 re-anchored runs to within Monte Carlo error:

- Power at 560 roots, at 0.20 / 0.30:
  - L2 (central): .6464 / .9359
  - L3: .4807 / .8125
  - L4: .4607 / .7979
  - U: .5238 / .8583
  - T: .5876 / .9061
- Null rejection: .048–.052.
- Sizing cutoffs: 3.5165 … 6.6225.
- Pilot variance: df 15.43, upper-limit multiplier 1.2026.
- Share of simulated pilots whose sizing fits the 560 ceiling: L2 62.0 %, L4 18.1 %.

**Item-by-item.**

| Item | Status in v1.1 |
|---|---|
| M1 anchor and pairing | **Addressed.** Variance is re-anchored on LADDER−A2 (3.806, 1.253× the old anchor). Low and high caps get separate variance terms (r = 0.479 at W = 5, 0.760 at W = 10; growth c at W = 40 varied). Power at 0.20 and 0.30 is reported, and the text states that no released result supports 0.30. Shared random numbers within root × cap follow rev 7 §4.1 (proposer key has no arm component; shared training/split and verification seeds). The design does **not** rely on that pairing being achieved: seed replay and identical first responses must be shown on the actual device class first, L4 models weakened pairing, and the stage is sized from the spread the pilot actually measures. |
| m1 descriptive gap | **Addressed.** A table shows +0.067, −0.016, −0.054, +0.012, labelled as unpaired, descriptive summaries. |
| M2 donors | **Addressed.** M is secondary, limited to the 168-root shape sample, and optional. F versus S needs no donor. Matching uses quarter-bins of the fraction of W remaining, with at least 2 donor roots per reachable stratum at both caps, frozen before the roster. If support is unknown or fails, only F and S are priced. Paced arms are not priced. |
| M3 staging | **Addressed.** There is an external 56-root pilot, never pooled. Stage 1 has at most 560 roots and is sized on the pilot's upper 80 % limit, with no rounding down. There are explicit stop/redesign rules. The bounding readout is predeclared ("upper limit < 0.30 rules out amplification of 0.30 or more") and the text notes this is not an equivalence claim. Costs recompute: 224 / 5,040 / 17,920 / 4,480 for the pilot; 2,912 and 3,248 stage 1 campaigns without and with M; 647.1 / 721.8 proposer GPU-h. |
| M4 saturation | **Addressed.** The flag is 20 %: STOP and redesign if 12 or more of the 56 pilot roots (or cumulative stage-1 waves) end with F at 80 calls but fewer than 40 runs. Per-task flags trigger reporting. The text notes that S cannot saturate. |
| M5 wording and alternative | **Addressed.** The claim sentence includes "switch from unavailable to feasible verification". It states that Kev and the G2 margins operate outside their W = 20 calibration at W = 40. A 10-vs-40 alternative is given, chosen once before the pilot. Its cost delta recomputes: +560 pilot runs; +4,760 stage-1 runs (5,600 − 1,680 + 840). |
| m2 / m3 | **Addressed.** Calls are charged to the 80-call counter and W is charged for worker attempts. Stops are defined for worker failure (18.53 % pooled), the first invalid audit, and wave-level saturation, and none of them resize the stage. |

**The "cost shortfall" comes from my v1.0 review.** The ≤50 GPU-h pilot ceiling I proposed counted proposer time only, at the illustrative 10 s per call. Adding at most 8,960 Kev forecasts (+2.49 GPU-h), warmup and isolation pushes the stage-wide worst case past 50. v1.1 then requires "measured worst-case reservations … within the ceiling", so a whole-stage worst-case reading would never admit the pilot.

The released D.3b rows give the measured rate on the same Ada class:

- Proposer wall-clock seconds per call: pooled 8.72 for A5 (p95 10.81, max 11.56) and 8.07 for A3.
- Whole-pilot worst case (every campaign at 80 calls, max rate): 17,920 × 11.56 s = 57.5 h, plus 2.5 h of forecasts, about 60 h before warmup.
- Expected use at the released pace (about 1.0 call per run for S, about 1.3 for F): about 5,800 calls, roughly 15–20 GPU-h.

The shortfall is therefore an artifact of costing the worst case for the whole stage. It is not a real feasibility gap.

**Remaining items.**

- **R1 (required before the author sees item 7).** Item 7 recommends a 50 GPU-h all-in ceiling that, by the proposal's own admission text, the pilot cannot satisfy. Either option fixes it:
  - (a) Raise the pilot ceiling to **65 GPU-h all-in**: 60 h measured worst case plus about 5 h for warmup and isolation. Recommended, because it is a one-number change.
  - (b) Keep 50 h as a hard cap enforced by rolling per-root worst-case reservation (`BATCH_EXECUTION.md` §2.4; about 1.03 h per root), with a STOP if it is reached. In that case the admission sentence must say per-root, not whole-stage.
- **R2 (clarify, no new analysis).** The "redesign if A > 1.5 × L2" trigger never binds. The 560-root ceiling already fails once the pilot's upper limit exceeds 6.6225, that is A > 5.507 ≈ 1.03 × L2 (5.3534). Say that the operative rule is "required size > 560 → defer", and that about 38 % of central-scenario pilots will defer.

**Decision sheet.** It has all seven items. Each has a recommendation, an alternative, a cost and exact draft PLAN row text, under "Proposed reply (NOT yet given by the author)". The arithmetic in every row checks. It is **ready to put to the author as-is except item 7** (R1). The shortest correct reply covering the recommended options, with the R1(a) fix:

> "Adopt the seven recommendations of budget design v1.1 for pilot costing only, with item 7's pilot ceiling at 65 GPU-hours all-in. Reserve no resources. Authorize no collection, protected read, retry, release or change to D.3."

If the Writer adopts R1(a) in the row text itself, the proposal's own reply stands unchanged.

Scratch for this re-check is in `~/.paperb-coordinator/rev-budget-20261213/`: `proposal_v11.md`, `sim_v11.py` and `sim_v11_stdout.txt`.

## Declaration review 13 Dec (pilot P launch declaration)

**What was reviewed.**

- Draft: `docs/r1/authorizations/paper_b_budget_pilot_20261213.md` on branch `writer-20261213-17-budget-pilot-draft` @ `101c6855ff65207dc8ee303c6238f5a189e655c7` (base `9ba9d52de`). SHA-256 `5bf580b5…c80007`, matches the report.
- Writer report: `origin/coord/writer` `d203fbb8c`, `reports/20261213-17-budget-pilot-declaration.md`.
- Authorities checked: PLAN §10 rows R1-B-BUDGET-PILOT-COSTING (13 Dec (e)) and R1-COORDINATOR-EXPERIMENT-AUTHORITY (13 Dec (f), main `80431e48f`), and cards `writer/20261213-18` and `local/20261213-15`.
- Data read: released aggregates only.

**Verdict: CHANGES REQUIRED.** Two text-level blockers (D1, D2) must be fixed before the coordinator signs. Everything else implements v1.1 and its minors (`24dea8d2`) faithfully. Nineteen `<pin>`s stay open by design and block signature and launch, as the draft itself says.

**Conformance with v1.1 and the minors.**

| Requirement | Draft | OK |
|---|---|---|
| 56 fresh T0 roots, 8 per task, disjoint from D.3 and Paper C | Lines 80–127 cover this. The check runs against the Paper B registry, both Paper C registries (`registry_v1.json`, `registry_e2_extension_v1.json`), all rev 7 §4.1–4.2 blocks (6201–6218, 6301–6302, 6311–6329, 6501–6679, 6701–6880, 20010–20801) and the actual D26 streams. Zero unintended collisions; an incomplete registry is refused. | ✓ |
| Arm F | Frozen D.3b A5: Kev-4B, rule filter, value screen, posterior keep, KG verification at price 0.1. | ✓ |
| Arm S | G2 LADDER margin, run once per valid proposal including duplicates, no screen, no verify. Margins pinned in `d3_constants.json` `4f5f686b…`. | ✓ |
| W ∈ {5, 40} announced at reset and in the first prompt; randomized per root; shared random numbers within cap | Cells permuted per root, with a fair coin assigning the two proposer streams to the two caps. D26 key has no arm component. Training/split seed is the instance seed. Verification seeds are fresh and shared within each pair. | ✓ |
| 80-call cap, charging, W = 5 verification masking | Calls are charged to the 80-call counter; worker attempts and both verification sides are charged to W. A verify costs 4. At W = 5 at most 3 credits remain, so verification is masked and logged. | ✓ |
| Ten fresh paired audit seeds, both endpoints, auditor isolated | Lines 115–117 and 155–160; 4,480 fits reserved. | ✓ |
| BATCH_EXECUTION units | 7 batches of 8 roots, each within one task. A root is all four cells plus audits. At most 2 cleared lanes with one root each. Refill and handoff only under signature. Retries 0. | ✓ |
| Stop rules | F40 call-capped below 40 runs on 12 or more of 56 roots (≥20 %): STOP and redesign, freezing as soon as the threshold is inevitable. Failed worker attempts above 18.53 %: STOP. Any audit, integrity or cost exception: immediate STOP. | ✓ |
| Sizing only, defer if 7k > 560 | Lines 270–293: ν 15.425, upper-limit multiplier 1.2026, k grid 24…80. Defer if more than 560 roots would be needed. No effect, no bound, never pooled. | ✓ |
| 65 GPU-h all-in | Lines 58 and 171–178. | ✓ (see D2) |
| Pinned digests I could verify on the desk | Design `24dea8d2` → `9fa61d84…` ✓; BATCH_EXECUTION `220db673…` ✓ (unchanged at `80431e48f`); rev 7 `25960536…` ✓; D.3b note `3410b8dd…` ✓; arms record `docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md` `4818c70b…` ✓; constants `4f5f686b…` ✓; D.3a anchor `e4218377…` ✓. GGUF and adapter digests can only be bound by Compute on the host. | ✓ |

**Blockers.**

- **D1. The signature form predates the coordinator-authority row.** The draft is based on `9ba9d52de`, before 13 Dec (f). Line 15 asks for an "author-signed version", the report says it awaits the author's signature, and `planning_base` is `9ba9d52de`. Under R1-COORDINATOR-EXPERIMENT-AUTHORITY and card `writer/20261213-18`, it needs:
  - `signed_by: coordinator (R1-COORDINATOR-EXPERIMENT-AUTHORITY)` and `signed_utc`;
  - a PLAN row R1-B-BUDGET-PILOT-P marked "(coordinator, under R1-COORDINATOR-EXPERIMENT-AUTHORITY)";
  - one line keeping test, evaluation and sealed reads, releases, changes to signed files, claims and scope, evidence-validity STOPs, deletion and credentials with the author;
  - `planning_base` rebased to `80431e48f` or later;
  - a statement from Local -15 that the new runner's signature check accepts this field form.
- **D2. As written, the cost admission rule cannot be satisfied.**
  - Lines 180–181 require "a measured and enforceable upper bound for the whole roster and overhead within 65 hours", and line 175 counts idle allocation.
  - D.3 "proposer GPU seconds" equal campaign wall time, worker time included. The released A5 per-campaign wall time per run reaches 73.6 s at the maximum (p95 21.0 s, pooled 11.45 s).
  - On that basis the whole-roster worst case is 5,040 × 73.6 s ≈ 103 h. Under the 600 s per-run rule it has no useful bound at all.
  - So no fixed whole-roster bound under 65 h can be shown, and the pilot would always defer.
  - Replace the rule with dynamic enforcement under `BATCH_EXECUTION.md` §2.4:
    - (i) Before launch, Compute shows from the non-evidence trials a measured *expected* all-in cost of no more than about half the ceiling.
    - (ii) A root is admitted only if actual charges, plus reservations for in-flight roots, plus the candidate root's reservation at the measured p99 rate, fit within 65 GPU-h.
    - (iii) Reaching 65 is an immediate STOP with the scene preserved. The pilot is then reported as incomplete and not used for sizing.
  - The expected cost is well inside the ceiling. Released per-run wall time is about 11.45 s for A5 and 6.65 s for LADDER. With 56 × 45 runs per arm, campaign time is about 8.0 + 4.7 ≈ 12.7 GPU-h, or about 15–25 GPU-h with startup and idle gaps, provided the Kev sidecar shares the proposer's card. The recorded Kev sidecar service time was only 325 s for 126 A5 campaigns.

**Feasibility and placement (recommendations).**

- **Proposer and sidecar on Ada RTX 6000 48 GB only.** Use one card per lane, with gemma4_31b Q4_K_M (about 20 GB) and the Kev-4B sidecar on the same card. That means two cards at two lanes, and Ada shows 6 free.
  - This is the device class of every released D.3b row, and the shared-seed (D26) determinism check must pass on this class.
  - Do **not** use the TASL RTX 4090s (24 GB) for proposer or sidecar in P. The 31B model plus Kev-4B plus KV cache does not fit comfortably, and it is a different device class within the stage.
  - Use TASL only for CPU worker training, and only if its environment is pinned and identical. TASL-2 CPUs 8–11 are excluded, and TASL-7 has a foreign-occupancy history.
  - Workers and audits are CPU work and fall outside the GPU ceiling. Audits run on deepthought: 4,480 fits at about 2 CPU-s is about 2.5 CPU-h, within the limits of 16 workers and 10 free cores.
- **Ada is interruptible** (COMPUTE.md: "jobs may be interrupted"). With `retries: 0` and an immediate STOP on any infrastructure failure, one preemption ends the pilot.
  - D.3 permitted whole-chunk re-attempts after a classified infrastructure loss.
  - Recommendation for the coordinator, a Level 1 choice for a sizing-only development stage: allow at most one whole-root re-attempt per root and at most 4 per stage, only for a classified infrastructure loss and before that root's audits are read. Use a fresh attempt key with the same seeds, and preserve the original attempt. Otherwise, accept the brittleness explicitly.
- **Pin-to-owner map.** Add a table assigning each `<pin>`:
  - Local: runner and command manifest; harness and paper commits; validator and tests; seed registry; roster and seed map; namespace and replay receipt; ledger checker.
  - Compute: deployment and service manifest; isolation and charge receipts; capacity and reservation model; cleared lanes; signed launch checks.
  - Coordinator: run_id, stage manifest and Tier E review.
- **Card coverage.** `local/20261213-15` covers only runner readiness. The manifest, seed validator, ledger and receipt checker either need `local/20261213-02` (batch-manifest validator) bound explicitly or a scope extension. No Compute card yet covers the pilot's deployment, the A/A and identical-first-response trials on Ada, isolation, the measured-rate cost model or lane clearance. One is needed.

**What must exist before the coordinator can sign and launch.**

1. The D1 and D2 fixes, plus the pin-to-owner table, in a revised draft.
2. **Local -15 delivered and accepted.** The announced-cap runner and audit adapter, with synthetic tests for: reset and prompt W, cell permutation, D26 pairing, the 3-versus-4 remaining-credit guard, first keep, both verification sides, invalid calls and revisions, duplicates, failures, exhaustion at W and at call 80, zero edits, endpoint audits, lost acknowledgement, restart, duplicate intent and STOP propagation. The D.3 paths must stay byte-identical, and the matched full suite and worker review must pass. Local must also confirm that the coordinator signature form is accepted.
3. **Seed registry, roster and seed map, and namespace receipt** with zero collisions against Paper B, Paper C and every rev 7 block.
4. **A Compute card and its receipts.**
   - Deployment manifest for gemma4_31b and Kev-4B on Ada, with GGUF, adapter and calibration digests.
   - Non-evidence A/A restore, identical first responses and seed replay on Ada, sibling sentinel, and cancellation and service isolation, serial and overlapping.
   - The four-charge fixture run on the real harness.
   - A measured per-call and per-run cost model, with expected cost no more than about half of 65 GPU-h and a dynamic reservation rule.
   - Leases for two cleared lanes, and storage of reserved writes plus peak plus 5 GiB.
   - The signed launch checks.
5. **A fresh Tier E review of the launch commit** with all pins bound, covering the payload without the signature fields.
6. **Coordinator signature, the PLAN row and an execution card.** Live limits are re-verified at dispatch.

## Declaration re-check 13 Dec (revision 2)

**What was checked.**

- Draft: `docs/r1/authorizations/paper_b_budget_pilot_20261213.md` on branch `writer-20261213-20-budget-pilot-d1-d2` @ `4e43e2241a4cc79c7bd5ded9539b770ebb66dc11`. SHA-256 `42ff2811…1a1130`, matches the report.
- Writer reports: `origin/coord/writer` `4d496892f`, reports -18 and -20.
- Rules checked against: main `e2dc93b45`, including 13 Dec (f) R1-COORDINATOR-EXPERIMENT-AUTHORITY, (g) R1-COORDINATOR-PROTECTED-AUTHORITY and `BATCH_EXECUTION.md` §4.
- Scheduler status: tier-E review `4650d4dcc` (`BATCH_ADAPTER_TIER_E_REVIEW_20261213.md` §8.4–8.5).
- I diffed the draft against `101c6855f`.

**Verdict: ACCEPTED WITH MINORS.** D1 and D2 are resolved. Three text minors remain (R1–R3 below). None of them changes the experiment. The 19 bindings remain open, and the declaration still cannot be signed until they exist.

| Item | Revision 2 | Status |
|---|---|---|
| D1 signer | `signed_by: coordinator (R1-COORDINATOR-EXPERIMENT-AUTHORITY)`, `signed_utc: null`, `approved: false` | ✓ |
| D1 PLAN row | "R1-B-BUDGET-PILOT-P (coordinator, under R1-COORDINATOR-EXPERIMENT-AUTHORITY)" | ✓ |
| D1 planning base | `80431e48f`, which meets the ≥ (f) requirement | ✓ (see R1) |
| D1 author-reserved list | Present, but it lists the scope of (f) only | **stale; see R1** |
| D1 signature-code check | Local must show the literal coordinator string passes on a signed fixture, and that the draft, a missing UTC, a wrong signer, a stale row and a changed payload are all rejected. No signed file is edited. | ✓ |
| D2 expected cost | Before launch, the expected all-in cost must be ≤ 32 GPU-h, taken from separately authorized non-evidence trials with published rates, overlap, startup, idle and shutdown, and no double counting. | ✓ |
| D2 admission | Before every admission, including a re-attempt, the check `spent + in_flight + candidate_p99 <= 65` must pass atomically. The p99 distribution and its mapping to roots are bound. Future roots are not booked up front. | ✓ |
| D2 enforcement | Each lane is fenced to its funded device time, with metering delay and shutdown reserved. The guard must be shown to work with two active lanes, including between polls. The stage STOPs immediately at 65, and the pilot is then incomplete and unusable for sizing. Compute -13's 4 GPU-h engineering limit is separate and does not add to 65. | ✓ |
| Re-attempt | One whole-root re-attempt per root, 4 per stage. Allowed only for a classified host preemption or device loss before audit, with verified terminal state and reconciled charges. It uses a fresh attempt ID with the same command, seeds and order, charges the lost attempt in full, and stops on two consecutive distinct-root losses. This matches `BATCH_EXECUTION.md` §4 rule for rule. | ✓ |
| Placement | Proposer and Kev both run on RTX 6000 Ada 48 GB only, together on one card per lane: two cards for two lanes. D26 determinism is verified there. TASL hosts supply CPU workers only, with identical pinned environments, and TASL-2 CPUs 8–11 are excluded. Audits run on deepthought CPU with ≤16 workers and ≥10 cores free. | ✓ |
| Pin owner table | All 19 fields have an owner: Local (-15 plus the batch validator), Compute (-13) or the coordinator. Uncovered integration work must be assigned before signing. | ✓ |

**Remaining minors.**

- **R1 (authority text).** Since 13 Dec (g) R1-COORDINATOR-PROTECTED-AUTHORITY, protected reads and releases and changes to signed files, preregistrations or frozen analyses are also coordinator decisions, under that row's safeguards. The author now keeps only claims and scope, evidence-validity STOPs, deletion and credentials.
  - Update the reserved-list sentence to match. This pilot needs no protected read, so the fix is wording only.
  - Rebase `planning_base` to `e2dc93b45` or later, the main commit that contains (g).
- **R2 (state the scheduler dependency as a binding).** The prose already requires the batch accounting fixes (Compute -16, Local -17), non-zero end-to-end charges, a real-host GPU-hour reconciliation and fresh Tier E acceptance. Make these bound inputs:
  - the scheduler commit and the digest of the tier-E *delta* acceptance, either as new fields or folded into `ledger_adapter_monitor_checker_sha256` and `signed_launch_checks_sha256`;
  - the five conditions of tier-E §8.5 listed by name.
- **R3 (cosmetic).** The admission table header now says "excluding lost attempts". Add one line stating that re-attempt work is charged against the same 65 GPU-h and the same per-arm run and call limits. The re-attempt paragraph already implies this.

**Scheduler or a dedicated driver?** The pilot **must run through the batch scheduler with I1–I3 closed**, or through a dedicated driver that independently meets the same five tier-E §8.5 conditions. A smoke-style driver alone is not enough.

- `BATCH_EXECUTION.md` §1 lists a "B, T0 live ablation or budget block" as an ordinary scheduled stage. The D.3c smoke is listed separately, as a special engineering block with its own driver and approval.
- The pilot has 7 batches, 2 lanes, refill and an infrastructure re-attempt rule.
- D2's dynamic admission and STOP at 65 depend on exactly what I3 is missing: per-card, session-wide GPU-hour metering that covers grandchild processes such as llama-server.
- They also depend on what I1 is missing: freezing, rather than silently stalling, on a cap or disk refusal.
- A dedicated driver would have to reimplement that metering, the atomic admission, the freeze and the reconciliation, and then pass its own Tier E. That is no cheaper than fixing the scheduler.
- The D.3c smoke precedent does not transfer, because the smoke has no dynamic GPU ceiling, no refill and no retry.

**What must exist before the coordinator signs.**

1. Revision 3 of the draft with R1–R3, the 19 `<pin>`s bound, and a review bundle hashing the exact payload without the signature fields.
2. **Local -15 accepted.** This covers:
   - the announced-cap runner and audit adapter, with the full synthetic fixture list;
   - D.3 paths byte-identical;
   - a matched full suite and worker review;
   - the signature validator accepting the coordinator string and rejecting the listed negatives;
   - the roster and seed map plus the validator from the accepted batch-validator work.
3. **Compute -13 receipts.** These cover:
   - the Ada deployment manifest, with GGUF, Kev adapter and calibration digests;
   - the Paper B and Paper C registry snapshots and a zero-collision namespace and replay receipt;
   - non-evidence trials on Ada: A/A restore, identical first responses and D26 replay, sibling sentinel, cancellation and overlap isolation, and the four-charge fixture on the real harness;
   - a measured cost model with expected all-in ≤ 32 GPU-h and per-root p99 reservations by task;
   - a demonstration of the two-lane fence;
   - leases for two cleared cards, and storage of reserved writes plus peak plus 5 GiB.
4. **Batch scheduler fixed.**
   - I1, I2 and I3 closed (Compute -16, Local -17).
   - The end-to-end run repeated with generator-default caps and non-zero charges, closing with no stall.
   - One real-host run reconciling GPU-hours on an admitted Ada card.
   - Tier-E delta acceptance.
5. **Fresh independent Tier E acceptance of the exact launch commit**, with all pins bound.
6. **Then** the coordinator signature, publication of the signed note with its digest in the PLAN row, and an execution card. Authority, digests and live limits are verified again at dispatch.

## Declaration rev 3 check 13 Dec

**What was checked.**

- Draft revision 3: branch `writer-20261213-21-budget-declaration-r3` @ `a357cdadb960865e754944057cf8cfeaf48b563a`. SHA-256 `faf8c33d…10768a9`, matches the report. I diffed it against revision 2 (`4e43e2241`).
- Writer report: `origin/coord/writer` `22e5c8841`.
- Local -15 report: `origin/coord/local` `a4c877932`, covering runner branch `e4b789278`. I inspected `r1/c3/budget_pilot.py`, `r1/c3/budget_pilot_audit.py`, `r1/tests/test_budget_pilot.py` and the README.

**Verdict on revision 3: ACCEPTED.** R1–R3 are resolved, and no other text changed beyond the lines below. The declaration remains unsigned. Twenty-one bindings are open: the 19 earlier ones plus the 2 new scheduler fields.

| Item | Revision 3 | Status |
|---|---|---|
| R1 | The author keeps claims and scope, evidence-validity STOPs, deletion and credentials. Protected reads and releases, and changes to signed files, preregistrations or frozen analyses, follow (g) with a fresh review, a separate coordinator row and all (g) safeguards. The text notes the pilot requests none of these. `planning_base` is `e2dc93b45`. | ✓ |
| R2 | New pinned fields `batch_scheduler_commit` (owner Local) and `scheduler_tier_e_delta_acceptance_sha256` (owner coordinator). The five tier-E §8.5 checks are listed by name and bound to them. | ✓ |
| R3 | "Lost attempts and re-attempts count against the same 65 GPU-hours and per-arm run and call limits." | ✓ |
| Scheduler clause | "The pilot runs **only through the batch scheduler**. A dedicated driver is ineligible." The PLAN row adds "through the reviewed batch scheduler with I1–I3 closed". | ✓ |

**Local -15 runner (`e4b789278`, worker review PASS, matched suite 122 = 122 with 0 new) against the declaration's runner requirements.**

The runner provides the following:

| Requirement | What the runner does | Status |
|---|---|---|
| W ∈ {5, 40} announced at launch | The prompt carries "W = … worker runs, at most 80 proposer calls" from the first call. | ✓ |
| 80-call cap | `CALLS = 80` and `max_llm_calls = 80`, with tests. | ✓ |
| F and S arms | Reuses the frozen A5 and LADDER factories. S never verifies. W = 5 masks verification and records the unfunded request. | ✓ |
| Charges | Verification is charged both sides, with the pair seeds. | ✓ |
| Ten-seed audits | Ten fresh audit seeds per cell. Start and terminal are fitted separately with no identical-configuration shortcut. | ✓ |
| Randomized order and shared streams | Per-root PCG64 permutation of the four cells and assignment of the cap streams. Shared D26 streams within each cap. | ✓ |
| Seed map | A manifest builder and validator check the built-in rev 7 ranges, with negative tests. | ✓ |
| Endpoint binding | The terminal configuration is bound to the last keep, or to the restored start if nothing was kept. | ✓ |

The runner does **not** yet cover:

1. **Signature validator.** No code or test checks `signed_by: coordinator (R1-COORDINATOR-EXPERIMENT-AUTHORITY)`. There are also no tests that the draft, a missing UTC, a wrong signer, a stale row or a changed payload are rejected. The README defers this to an "external authorization checker", but the declaration assigns it to Local (`validator_and_tests_sha256`).
2. **The one allowed infrastructure re-attempt.** The runner is r0-only and says "Freeze the unit. No replacement or automatic retry." The declaration allows one whole-root re-attempt with a fresh attempt ID, identical seeds and order, and a new directory. The attempt key and path scheme, and the check that seeds are unchanged, are missing.
3. **Interface built against the first draft (`101c6855`).** It has not been reconciled with revision 3: the re-attempt exception and the cost-admission hooks (per-root p99 reservation inputs and metered charges in the unit receipt) are missing. It is also not integrated with the batch scheduler (`batch_scheduler_commit`), which is still waiting on I1–I3.
4. **Completeness of the seed inventory.** The code checks the supplied pins and the built-in ranges, but it cannot certify that the external registry is complete. That depends on Compute -13's Paper B and Paper C registry snapshots and the collision receipt.
5. **Real inference and review.** F is wired only through a stub, and there is no inference on Ada; device replay is Compute -13's job. The runner also still needs an independent Tier E review beyond the worker review.

**Before the coordinator signs.**

- Local closes runner items 1–3 in one delta and obtains Tier E acceptance.
- Compute -13 delivers its receipts, including the registry snapshots for item 4 and the device replay for item 5.
- I1–I3 are closed and the scheduler receives its delta acceptance.
- All 21 pins are bound.
- The launch commit passes a fresh Tier E review.
- Then sign, publish the PLAN row and create the execution card.

## P1 check 13 Dec (revision 3 with P1)

**What was checked.** The draft is on branch `writer-20261213-21-budget-declaration-r3-p1` @ `4a059f57b` (SHA-256 `284eb1fe…0b920ca`). I diffed it against revision 3 (`a357cdadb`). The Writer report is at `origin/coord/writer` `7cd8a62a6`.

**Verdict: ACCEPTED.** The draft states exactly the Tier E §10 launch condition P1 and the declared limits. Nothing in it contradicts revision 3.

**Scheduler pin**

- `batch_scheduler_commit` is `f30321feb`, the main merge of `b0953f47d` (INERT). That commit is on `origin/main`.
- `scheduler_tier_e_delta_acceptance_sha256` is `f421e9df…`. I recomputed it from `## 10. C1–C4 re-check 13 Dec` through the end of the file at `a4eaa543`, and it matches.
- The whole-file hash `7ee071fb…` also matches.

**P1(a): reserved empty cards**

- Two empty RTX 6000 Ada cards are reserved, one per lane.
- The production `assert_free` check must pass at every admission, and `gpu_probe` is never overridden.
- The text notes that the C1 probe ran on an occupied card and cannot establish eligibility. If two cards cannot be reserved, the pilot defers.
- P1(b) would need new scheduler and review pins plus an R1-CARD-SHARE implementation with its own Tier E acceptance.

**Declared limits**

These match the §10 list item by item:

- `BATCH_GPU_HOURS` is unset everywhere, including on restart.
- One card per lane, two lanes.
- The 65 GPU-h ceiling, with every manifest cap in its own units.
- The charge check is one-sided, with no scheduler charge source.
- Driver-reported resources are not checked against process counters.
- Worker findings 1–4 are carried as accepted limitations.
- Liveness and charge-age limits must be positive values in seconds, and the stage freezes on the fifth consecutive transient refusal (a sibling holding the card does not count).

**Consistency with revision 3**

- The 65 GPU-h fence, the ≤32 GPU-h expected cost, p99 admission and the STOP at 65 are unchanged.
- The whole-root re-attempt rule (one per root, four per stage, within the same caps) is unchanged.
- The placement now reads "two cleared lanes on separate reserved empty Ada cards", which tightens revision 3 without contradicting it.
- The scheduler-only clause is kept.

**Status.** Two of the 21 bindings are now filled; 19 remain open, including the Local runner gaps from the rev 3 check, the Compute -13 receipts and the independent launch review. The declaration still cannot be signed.
