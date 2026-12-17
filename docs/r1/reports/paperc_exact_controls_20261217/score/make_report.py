"""Builds REPORT.md from result.json (arithmetic display only; no scoring). Usage: python make_report.py result.json REPORT.md"""
import json, sys
from fractions import Fraction as F
d = json.load(open(sys.argv[1]))
g = lambda x: "%.5f" % float(F(str(x)))
yn = lambda b: "yes" if b else "no"
c = d["predictions_checks"]; o = []
w = o.append
_l = [(F(r["deployed_loss"]["rolling_two_step_l"]), F(r["deployed_loss"]["greedy_b"])) for r in d["toy_cells"]]
WORSE, SAME = str(sum(a > b for a, b in _l)), str(sum(a == b for a, b in _l))
ro, fg, ty, oc = c["OM_rolling_two_step_gain"], c["OM_first_gap_vs_single_recovery"], c["ToySGD_discrete"], c["OM_conflict"]
w("""# Paper C · exact controls · result of the one scoring run

17 Dec 2026. Stage 20261217-c-exact-controls-stage-v2 (Science ACCEPT), PLAN row R1-PAPERC-EXACT-CONTROLS. One attempt, exit code 0, 2.28 CPU seconds. Predictions, rules and tuning were frozen before (commit 9a0a70f49). The digest was published before the reading (`DIGEST.md`). Everything below is exact arithmetic, shown rounded; every value, map row and tied action stands as a fraction in `result.json`. No interval applies: the grid is a complete census of these constructed cases and says nothing about others.
""")
w("## 1. Summary\n\n| Prespecified endpoint | Result | Holds |\n|---|---|---|")
w(f"| LeadingOnes: greedy is optimal at every state and horizon (qualification) | 12 of 12 configurations | {yn(c['LeadingOnes_consistency']['pass'])} |")
w(f"| D equals the summed gaps (qualification) | {len(c['identity_D_equals_summed_gaps']['failures'])} failures | {yn(c['identity_D_equals_summed_gaps']['pass'])} |")
w(f"| OneMax, all radii: greedy and planning conflict; fewer with restricted radii | {oc['full_total_conflicts']} conflicts, mean fraction {g(oc['full_average_fraction'])}; restricted {oc['restricted_total_conflicts']}, {g(oc['restricted_average_fraction'])} | {yn(oc['pass'])} |")
w(f"| OneMax: rolling two-step planner gains over greedy | mean {g(ro['equal_weight_mean_terminal_gain'])} bits, 12 configurations | {yn(ro['pass'])} |")
w(f"| OneMax: first-gap share above the share one oracle correction recovers | {g(fg['first_gap_share'])} against {g(fg['oracle_first_recovery_share'])} | {yn(fg['pass'])} |")
w(f"| ToySGD: predicted reversals beat always predicting none | {ty['predicted_reversal_errors']} errors of 32 ({ty['misses']} misses, {ty['false_alarms']} false alarms) against {ty['always_no_reversal_errors']} | {yn(ty['pass'])} |")
for q, name in (("Q2_localization", "Q2, flagged decisions carry more gain than a blind rule with as many calls"), ("Q1_timing", "Q1, first flagged decision is the best time for one planner call")):
    for t in ("OneMax", "ToySGD"):
        v = d[q][t]
        if q[1] == "2": r = f"{g(v['aggregate']['eflag_gain'])} against {g(v['benchmark_gain'])} (all-slot benchmark {g(v['benchmark_gain_all_slots'])})"; ok = v["localization_supported"]
        else: r = "above " + str(sum(v["strictly_above_baselines"].values())) + " of 5 controls"; ok = v["timing_advantage"]
        w(f"| {name}: {t} | {r} | {yn(ok)}{'' if ok else ', withheld'} |")
w("""| Q1, Q2: LeadingOnes | not claimed: no flag, no gap | – |

**What fails.** The OneMax timing claim. One call at the first flagged decision gains exactly as much as one call at the first possible decision; the frozen rule asks for strictly more. It needs fewer calls (0.71 against 1.00 on average), but fewer calls was not the criterion.

**What is weaker than it sounds.**
- The first-gap share concerns the **initial** decision: its gap, divided by the total expected regret of greedy. It is exactly 1 in all six full-radius configurations, so under greedy's own visits the initial decision accounts for all of greedy's regret there. (The one restricted configuration with a loss, n = 22 and H = 12, has 0.33; it is outside the pool.) Correcting only that action and then following greedy recovers 54.116 %, because the corrected action changes the states visited later, where greedy loses again.
- On full-radius OneMax every conflict sits at one or two states just below n/2. The flag rule is a window around n/2 taken from the known structure, so Q2 there confirms a window known from the structure and discovers nothing. On about 96 % of the flagged mass greedy and the planner agree. With restricted radii the rolling planner gains nothing.
- On ToySGD harmful switches, where planning two steps ahead loses, occupy 12.5 % of all weighted slots, about 27.1 % of the flagged mass. The rolling planner loses to greedy in """ + WORSE + """ of 32 cells and ties in """ + SAME + """; its mean gain comes from the others. The predicted reversals err in a quarter of the cells, against 22 real reversals, so always predicting none is a weak baseline.
""")
w("## 2. Bit strings, all configurations\n\nGain of the rolling two-step planner over greedy and regret against the optimum, in expected final fitness.\n\n| Configuration | Conflicts | Fraction | Regret greedy | Regret rolling | Regret static | Gain rolling − greedy | First-gap share | One-correction share |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|")
for r in d["bit_configs"]:
    p = r["policies"]; f = r["first_gap_and_recovery"]
    pol = {k: v for k, v in p.items() if k != "ceiling"}
    ks = [next(k for k in pol if k.startswith(s)) for s in ("greedy", "rolling", "static")]
    D = [F(pol[k]["D"]) for k in ks]
    sh = lambda k: g(f[k]) if f.get(k) not in (None, "undefined") and D[0] != 0 else "–"
    ok = next(k for k in f if k.endswith("recovery_share") and "oracle" in k)
    w(f"| {r['key']} | {r['conflict_count']} | {g(r['conflict_fraction'])} | {g(D[0])} | {g(D[1])} | {g(D[2])} | {g(D[0]-D[1])} | {sh('first_gap_share')} | {sh(ok)} |")
w("\n## 3. ToySGD, all cells\n\nLosses after H steps from x = 1. Reversal: the optimal first rate differs from greedy's.\n\n| Cell | Predicted | Actual | Loss greedy | Loss rolling | Loss static | Optimum |\n|---|---|---|---:|---:|---:|---:|")
for r in d["toy_cells"]:
    l = r["deployed_loss"]
    w(f"| {r['key'][7:]} | {yn(r['predicted_reversal'])} | {yn(r['actual_reversal'])}{' (miss)' if r['miss'] else ' (false alarm)' if r['false_alarm'] else ''} | {g(l['greedy_b'])} | {g(l['rolling_two_step_l'])} | {g(l['static_tuned'])} | {g(l['exhaustive_optimum'])} |")
w(f"\nMeans: greedy {g(ty['mean_losses']['greedy_b'])}, rolling {g(ty['mean_losses']['rolling_two_step_l'])}, static {g(ty['mean_losses']['static_tuned'])}, optimum {g(ty['mean_losses']['exhaustive_optimum'])}. Mean regret of the first action: greedy {g(ty['mean_first_action_regret']['greedy'])}, two-step {g(ty['mean_first_action_regret']['two_step'])}. Cells with tied optimal first rates: {ty['ties']}.")
w("\n## 4. Timing controls (Q1)\n\nEach rule may call the two-step planner once; greedy acts otherwise. Rolling has no limit and is the reference. Equal weights.\n\n| Rule | OneMax gain | calls | state shift | ToySGD gain | calls | state shift |\n|---|---:|---:|---:|---:|---:|---:|")
a, b = d["Q1_timing"]["OneMax"]["summary"], d["Q1_timing"]["ToySGD"]["summary"]
for k in ("b", "first_flagged", "first_eligible", "fixed_middle", "uniform_clock", "immediate_margin", "rolling_l"):
    s = lambda z: next(v for m, v in z[k].items() if m.startswith("mean_state_shift"))
    w(f"| {'greedy' if k == 'b' else k} | {g(a[k]['mean_gain_over_b'])} | {g(a[k]['mean_calls'])} | {g(s(a))} | {g(b[k]['mean_gain_over_b'])} | {g(b[k]['mean_calls'])} | {g(s(b))} |")
w("\n## 5. Localization (Q2)\n\n| Quantity | OneMax | ToySGD |\n|---|---:|---:|")
a, b = d["Q2_localization"]["OneMax"]["aggregate"], d["Q2_localization"]["ToySGD"]["aggregate"]
for k, n in (("eflag_gain", "Gain where flagged"), ("benchmark_gain", "Blind rule, same calls, active decisions (criterion)"), ("benchmark_gain_all_slots", "Blind rule over all slots"), ("optimal_gain_mass", "Gain of acting at every decision time, flagged or not"), ("flagged_mass", "Flagged mass"), ("unflagged_active_mass", "Active mass without flag"), ("flag_agreement_mass", "Flagged, both policies agree"), ("flag_harmful_mass", "Flagged, planning loses"), ("unflag_missed_positive_mass", "Not flagged, planning would win")):
    w(f"| {n} | {g(a[k])} | {g(b[k])} |")
w("""
## 6. Limits

Constructed cases with known dynamics. No sampling, no interval, no population, no live search, no statement about Kev. The partial passes make no joint claim. Continuous ToySGD boundaries are not computed. Paper B does not depend on this. Science verdict of 17 Dec 2026: ACCEPT, support **limited** ([verdict](https://github.com/dowlingwong/Agent_paper_B/blob/b5f01d374342ff4224f033e940fd72581ce18acc/reports/20261217-paperc-exact-controls-stage-v2/SCIENCE_RESULT_VERDICT.md)); it binds the wording.

**Correction, 17 Dec 2026.** The first version of this report (3ca9c1ae0) explained the first-gap share as the first nonzero gap on a path. The code and the design mean the gap at the initial decision. The text of section 1 was corrected and its cautions strengthened as the verdict asks; no number changed.
""")
open(sys.argv[2], "w").write("\n".join(o))
