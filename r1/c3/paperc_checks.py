"""Paper C tier 1 development checks (local/20261216-05): exact counterexamples and fixtures.

Read-only / development arithmetic only. Uses exact ``fractions.Fraction`` for every
counterexample and bit-string fixture, and the accepted shared kernel module
``r1.c3.dacbench`` (merged from 68942868f60342c8cf7c5485c64031e7eedd6260).
No validation-grid map (n in {14,22} or the ToySGD c/A/beta/H grid) is computed.
"""
from __future__ import annotations

import json
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from typing import Mapping

from r1.c3 import dacbench as db

SCHEMA = "paperc_tier1_checks/v1"


def frac(x) -> F:
    return x if isinstance(x, F) else F(x)


@dataclass(frozen=True)
class Action:
    reward: F
    transitions: Mapping[str, F] | None = None  # None means terminal END with probability 1
    immediate: F | None = None  # separate immediate mean for myopic tie examples

    def imm(self) -> F:
        return self.reward if self.immediate is None else self.immediate


class Example:
    """Finite acyclic decision tree with exact rational expected values and occupancy."""

    def __init__(self, name: str, states: Mapping[str, Mapping[str, Action]], initial: Mapping[str, F],
                 terminal_values: Mapping[str, F] | None = None):
        self.name = name
        self.states = {s: dict(acts) for s, acts in states.items()}
        self.initial = {s: frac(p) for s, p in initial.items()}
        self.terminal = {s: frac(v) for s, v in (terminal_values or {}).items()}
        if sum(self.initial.values(), F(0)) != 1:
            raise ValueError(f"{name}: initial distribution must sum to 1")
        self._value = {}

    def value(self, state: str, stack=()) -> F:
        if state in self._value:
            return self._value[state]
        if state in stack:
            raise ValueError(f"{self.name}: cycle at {state}")
        acts = self.states.get(state)
        if not acts:
            out = self.terminal.get(state, F(0))
        else:
            vals = []
            for a in acts.values():
                q = a.reward
                if a.transitions is None:
                    pass
                else:
                    if sum(a.transitions.values(), F(0)) != 1:
                        raise ValueError(f"{self.name}: transition probabilities must sum to 1")
                    q += sum(frac(p) * self.value(nxt, stack + (state,)) for nxt, p in a.transitions.items())
                vals.append(q)
            out = max(vals)
        self._value[state] = out
        return out

    def q(self, state: str, action: str) -> F:
        a = self.states[state][action]
        val = a.reward
        if a.transitions is not None:
            val += sum(frac(p) * self.value(nxt) for nxt, p in a.transitions.items())
        return val

    def evaluate(self, policy: Mapping[str, str]) -> dict:
        v_star = {s: self.value(s) for s in set(self.states) | set(self.terminal) | set(self.initial)}
        j_star = sum(frac(p) * v_star[s] for s, p in self.initial.items())
        occ = defaultdict(F)
        for s, p in self.initial.items():
            occ[s] += frac(p)
        # DAG forward pass in topological order by value recursion order (examples are tiny acyclic).
        seen = set()

        def visit(state):
            if not self.states.get(state):
                return
            if state in seen:
                return
            seen.add(state)
            a = self.states[state][policy[state]]
            if a.transitions:
                for nxt, p in a.transitions.items():
                    occ[nxt] += occ[state] * frac(p)
                    visit(nxt)

        for s in sorted(self.initial, key=str):
            visit(s)
        j_policy = F(0)
        gaps = {}
        for s, acts in self.states.items():
            if occ[s] == 0:
                continue
            act = policy[s]
            j_policy += occ[s] * self.states[s][act].reward
            gaps[s] = (v_star[s] - self.q(s, act))
        # Terminal state values contribute to the policy total as well.
        for s in set(occ) - set(self.states):
            if s in self.terminal:
                j_policy += occ[s] * self.terminal[s]
        gap_sum = sum(occ[s] * gaps[s] for s in gaps)
        identity_ok = (j_star - j_policy == gap_sum)
        return {"J_star": j_star, "J_policy": j_policy, "gap_sum": gap_sum,
                "identity_ok": identity_ok, "occupancy": dict(occ), "gaps": gaps,
                "V": v_star}


def _fmt(x: F) -> str:
    return str(x)


def _print_example(ex: Example, policy: Mapping[str, str], extra: Mapping | None = None) -> dict:
    ev = ex.evaluate(policy)
    print(f"COUNTEREXAMPLE {ex.name}")
    print(f"  J* = {_fmt(ev['J_star'])}  J_policy = {_fmt(ev['J_policy'])}  "
          f"J*-J_policy = {_fmt(ev['J_star'] - ev['J_policy'])}")
    print(f"  gap_sum(occupancy*d) = {_fmt(ev['gap_sum'])}  identity_ok = {ev['identity_ok']}")
    for s in sorted(ev["gaps"], key=str):
        print(f"  state {s}: occupancy={_fmt(ev['occupancy'][s])} V*={_fmt(ev['V'][s])} gap={_fmt(ev['gaps'][s])}")
    if extra:
        for k, v in extra.items():
            print(f"  {k} = {v}")
    return {"name": ex.name, "J_star": str(ev["J_star"]), "J_policy": str(ev["J_policy"]),
            "gap_sum": str(ev["gap_sum"]), "identity_ok": ev["identity_ok"],
            "gaps": {str(k): str(v) for k, v in ev["gaps"].items()},
            "occupancy": {str(k): str(v) for k, v in ev["occupancy"].items()},
            **{k: str(v) for k, v in (extra or {}).items()}}


def counterexamples() -> list[dict]:
    results = []
    # 1. Nonadditive objective: max over first and second payoffs; immediate means favor certain 2.
    ex = Example("nonadditive_objective", {
        "start": {
            "certain_2": Action(F(2), {"end": F(1)}, immediate=F(2)),
            "lottery": Action(F(0), {"win3": F(1, 2), "lose0": F(1, 2)}, immediate=F(3, 2)),
        },
    }, {"start": F(1)}, terminal_values={"end": 0, "win3": 2 + 1, "lose0": 0 + 2})
    results.append(_print_example(ex, {"start": "certain_2"}, {
        "optimal_total": "5/2", "myopic_policy_total": "2",
        "immediate_means": "certain 2 > lottery 3/2",
        "expected_max_lottery": "5/2", "expected_max_certain": "2"}))

    # 2. Endogenous price: taking 1 raises tomorrow's fee on certain 2 from 0 to 2.
    ex = Example("endogenous_price", {
        "today": {
            "take": Action(F(1), {"tomorrow_take": F(1)}),
            "skip": Action(F(0), {"tomorrow_skip": F(1)}),
        },
        "tomorrow_take": {"collect": Action(F(0), None)},  # 2 reward - 2 fee = 0 net
        "tomorrow_skip": {"collect": Action(F(2), None)},
    }, {"today": F(1)})
    results.append(_print_example(ex, {"today": "take", "tomorrow_take": "collect"},
                                  {"stated_totals": "take 1 vs skip 2"}))

    # 3. Shared cap: one credit buys today's 1 or tomorrow's 2.
    ex = Example("shared_cap", {
        "today": {
            "spend": Action(F(1), {"tomorrow_no_credit": F(1)}),
            "save": Action(F(0), {"tomorrow_with_credit": F(1)}),
        },
        "tomorrow_no_credit": {"stop": Action(F(0), None)},
        "tomorrow_with_credit": {"spend": Action(F(2), None)},
    }, {"today": F(1)})
    results.append(_print_example(ex, {"today": "spend", "tomorrow_no_credit": "stop"},
                                  {"stated_totals": "greedy 1 vs save 2"}))

    # 4. Proposal feedback: taking 1 closes tomorrow's offer of 2.
    ex = Example("proposal_feedback", {
        "today": {
            "take": Action(F(1), {"offer_closed": F(1)}),
            "skip": Action(F(0), {"offer_open": F(1)}),
        },
        "offer_closed": {"stop": Action(F(0), None)},
        "offer_open": {"take_offer": Action(F(2), None)},
    }, {"today": F(1)})
    results.append(_print_example(ex, {"today": "take", "offer_closed": "stop"},
                                  {"stated_totals": "take 1 vs skip 2; unlimited credits do not repair"}))

    # 5. Edit interaction: install for 1 or skip; identical edit adds 0 after install, 2 otherwise.
    ex = Example("edit_interaction", {
        "today": {
            "install": Action(F(1), {"tomorrow_installed": F(1)}),
            "skip": Action(F(0), {"tomorrow_skipped": F(1)}),
        },
        "tomorrow_installed": {"edit": Action(F(0), None)},
        "tomorrow_skipped": {"edit": Action(F(2), None)},
    }, {"today": F(1)})
    results.append(_print_example(ex, {"today": "install", "tomorrow_installed": "edit"},
                                  {"stated_totals": "install 1 vs skip 2"}))

    # 6. Useful information: pay 1 to reveal fair bit; correct guess earns 4 -> 3 vs 2.
    ex = Example("useful_information", {
        "start": {
            "reveal": Action(F(-1), {"revealed": F(1)}),
            "no_reveal": Action(F(0), {"unrevealed": F(1)}),
        },
        "revealed": {"guess_correct": Action(F(4), None)},
        "unrevealed": {
            "guess0": Action(F(0), {"win0": F(1, 2), "lose0": F(1, 2)}),
            "guess1": Action(F(0), {"win1": F(1, 2), "lose1": F(1, 2)}),
        },
    }, {"start": F(1)}, terminal_values={"win0": 4, "lose0": 0, "win1": 4, "lose1": 0})
    results.append(_print_example(ex, {"start": "no_reveal", "unrevealed": "guess0",
                                       "revealed": "guess_correct"},
                                  {"optimal_reveal_total": "3", "myopic_no_reveal_total": "2",
                                   "stated_totals": "reveal 3 vs no reveal 2"}))
    # reveal after guess negative control: reveal cannot change expected guess payoff 2, pays 1 -> 1 vs 2
    ex_neg = Example("useful_information_reveal_after_guess", {
        "start": {
            "reveal_after": Action(F(-1), {"guess_then_reveal": F(1)}),
            "no_reveal": Action(F(0), {"guess_only": F(1)}),
        },
        "guess_then_reveal": {"guess": Action(F(0), {"w": F(1, 2), "l": F(1, 2)})},
        "guess_only": {"guess": Action(F(0), {"w2": F(1, 2), "l2": F(1, 2)})},
    }, {"start": F(1)}, terminal_values={"w": 4, "l": 0, "w2": 4, "l2": 0})
    results.append(_print_example(ex_neg, {"start": "reveal_after", "guess_then_reveal": "guess"},
                                  {"negative_control": "information after guess has no decision value",
                                   "stated_totals": "reveal after 1 vs no reveal 2"}))

    # 7. Insufficient state: fair bit visible; pooled state assigns each guess 1/2 and zero gap.
    ex = Example("insufficient_state_true", {
        "b0": {"guess0": Action(F(1), None), "guess1": Action(F(0), None)},
        "b1": {"guess0": Action(F(0), None), "guess1": Action(F(1), None)},
    }, {"b0": F(1, 2), "b1": F(1, 2)})
    results.append(_print_example(ex, {"b0": "guess0", "b1": "guess0"},
                                  {"informed_optimum": "1", "always_guess0_expected": "1/2"}))
    ex_pool = Example("insufficient_state_pooled", {
        "pooled": {"guess0": Action(F(1, 2), None), "guess1": Action(F(1, 2), None)},
    }, {"pooled": F(1)})
    results.append(_print_example(ex_pool, {"pooled": "guess0"},
                                  {"pooled_each_guess_value": "1/2", "spurious_gap_for_always_zero": "0"}))

    # 8. Tie boundary: both actions pay 0 now; only second permits 1 later.
    ex = Example("tie_boundary", {
        "start": {
            "first": Action(F(0), {"end0": F(1)}, immediate=F(0)),
            "second": Action(F(0), {"later": F(1)}, immediate=F(0)),
        },
        "later": {"gain": Action(F(1), None)},
    }, {"start": F(1)})
    results.append(_print_example(ex, {"start": "first", "later": "gain"},
                                  {"maximizing_sets": "G={first,second}, L_h={second}, overlap={second}",
                                   "loss_from_first": "1"}))

    # 9. Continuation and occupancy.
    ex = Example("continuation_occupancy", {
        "start": {
            "A": Action(F(1), None),
            "B": Action(F(0), {"after_B": F(1)}),
        },
        "after_B": {
            "stop": Action(F(0), None),
            "pay1_receive3": Action(F(2), None),
        },
    }, {"start": F(1)})
    results.append(_print_example(ex, {"start": "A", "after_B": "stop"},
                                  {"greedy_A_total": "1", "optimal_total": "2",
                                   "first_optimal_gap": "1", "switch_once_B_then_greedy_total": "0",
                                   "switch_once_loss": "1"}))
    ev_switch = ex.evaluate({"start": "B", "after_B": "stop"})
    print("COUNTEREXAMPLE continuation_occupancy switched_once")
    print(f"  J* = {_fmt(ev_switch['J_star'])}  J_policy = {_fmt(ev_switch['J_policy'])}  "
          f"gap_sum = {_fmt(ev_switch['gap_sum'])}  identity_ok = {ev_switch['identity_ok']}")
    print(f"  off-path after_B gap = {_fmt(ev_switch['gaps'].get('after_B'))}; "
          "charging it on the greedy A path would give 1+2=3 != 1")
    results.append({"name": "continuation_occupancy_switched_once",
                    "J_star": str(ev_switch["J_star"]), "J_policy": str(ev_switch["J_policy"]),
                    "gap_sum": str(ev_switch["gap_sum"]), "identity_ok": ev_switch["identity_ok"],
                    "gaps": {str(k): str(v) for k, v in ev_switch["gaps"].items()}})

    # 10. Boundary mismatch: one step terminal outcomes 1 and 0; constant-zero boundary hides loss.
    ex = Example("boundary_mismatch_correct", {
        "start": {"lose": Action(F(0), None), "win": Action(F(1), None)},
    }, {"start": F(1)})
    results.append(_print_example(ex, {"start": "lose"},
                                  {"correct_boundary": "terminal outcomes 1/0; V*=1, policy loses 1"}))
    ex_zero = Example("boundary_mismatch_constant_zero", {
        "start": {"lose": Action(F(0), None), "win": Action(F(0), None)},
    }, {"start": F(1)})
    results.append(_print_example(ex_zero, {"start": "lose"},
                                  {"wrong_boundary": "constant zero reports gap 0 even though policy loses 1"}))
    ex_pop = {
        "population_A": [F(1)],        # one start with terminal 1
        "population_B": [F(0), F(0)],  # two starts with terminal 0
    }
    results.append({"name": "unequal_starting_populations",
                    "population_A_mean": str(sum(ex_pop["population_A"], F(0)) / len(ex_pop["population_A"])),
                    "population_B_mean": str(sum(ex_pop["population_B"], F(0)) / len(ex_pop["population_B"])),
                    "payoff_difference": str(F(1) - F(0)),
                    "action_effect_gap": "0"})
    print("COUNTEREXAMPLE unequal_starting_populations")
    print("  population_A mean = 1; population_B mean = 0; payoff difference = 1; action effect gap = 0")
    return results


# ---------------------------------------------------------------------------------------------- fixtures

FIXTURES_TARGETS = {
    "n10_e_b10": "15.23894151",
    "n10_optimal_first_then_greedy": "15.25976138",
    "n10_optimal": "15.27729701",
    "first_gap_share_pct": "96.73",
    "single_recovery_share_pct": "54.28",
    "score8_first_gap": "0.00072130",
    "score8_single_gain": "-0.00063249",
}


def _transition_tuple(task, n, i, r):
    return db.transition(task, n, i, r)


def _apply_map(task, n, action_by_state, values):
    """(P_a V)(i) where each row i uses its action_by_state radius; n absorbs."""
    out = []
    for i in range(n):
        r = action_by_state[i]
        out.append(sum(p * values[j] for j, p in _transition_tuple(task, n, i, r).items()))
    out.append(values[n])
    return out


def _quantize(x: F) -> str:
    return f"{float(x):.10f}"


def fixtures() -> dict:
    print("FIXTURES")
    out = {"schema": SCHEMA, "targets": FIXTURES_TARGETS, "checks": {}}

    # n=10 full radii, h=2, state 4: OM gap 8/75; matched LO no reversal.
    sol_om10 = db.solve("OM", 10, range(1, 11), 2)
    sol_lo10 = db.solve("LO", 10, range(1, 11), 2)
    n10 = {
        "OM_myopic_radii_i4": list(sol_om10.myopic_radii(4)),
        "OM_optimal_radii_i4_h2": list(sol_om10.optimal_radii(2, 4)),
        "Q8": str(sol_om10.q_tables[1][4][8]), "Q10": str(sol_om10.q_tables[1][4][10]),
        "gap": str(sol_om10.regret(2, 4, 10)),
        "gap_expected": "8/75", "gap_matches": sol_om10.regret(2, 4, 10) == F(8, 75),
        "LO_strict_reversals_h2": list(sol_lo10.strict_reversals(2)),
    }
    print(f"  n=10 OM i=4 h=2: myopic={n10['OM_myopic_radii_i4']} optimal={n10['OM_optimal_radii_i4_h2']} "
          f"Q8={n10['Q8']} Q10={n10['Q10']} gap={n10['gap']} LO_reversals={n10['LO_strict_reversals_h2']}")
    out["checks"]["n10_gap_8_75"] = n10

    # n=20 full radii h=10 strict conflicts 8..11 on OM none LO.
    sol_om20 = db.solve("OM", 20, range(1, 21), 10)
    sol_lo20 = db.solve("LO", 20, range(1, 21), 10)
    n20 = {
        "OM_strict_reversals_h10": list(sol_om20.strict_reversals(10)),
        "LO_strict_reversals_h10": list(sol_lo20.strict_reversals(10)),
        "matches_8_11": tuple(sol_om20.strict_reversals(10)) == (8, 9, 10, 11),
    }
    print(f"  n=20 full radii h=10: OM strict conflicts={n20['OM_strict_reversals_h10']} "
          f"LO={n20['LO_strict_reversals_h10']}")
    out["checks"]["n20_conflicts_8_11"] = n20

    # n=50 radii (1,2,4,8,16) no strict conflicts at the six horizons.
    n50 = {}
    for task in ("LO", "OM"):
        rows = {}
        for h in (2, 3, 5, 10, 20, 40):
            sol = db.solve(task, 50, db.DEFAULT_RADII, h)
            rows[str(h)] = list(sol.strict_reversals(h))
        n50[task] = rows
    print(f"  n=50 radii={db.DEFAULT_RADII}: LO={n50['LO']} OM={n50['OM']}")
    out["checks"]["n50_zero_conflicts"] = n50

    # 96.73% / 54.28% and score-eight sign change (OM n=20 full radii, h=10).
    sol20 = db.solve("OM", 20, range(1, 21), 10)
    sol20_h9 = db.solve("OM", 20, range(1, 21), 9)
    b_map = {i: min(sol20.myopic_radii(i)) for i in range(20)}
    a10_map = {i: min(sol20.optimal_radii(10, i)) for i in range(20)}
    b = [F(i) for i in range(21)]  # B_0(i)=i
    B_tables = [b]
    for _ in range(10):
        b = _apply_map("OM", 20, b_map, b)
        B_tables.append(b)
    B10 = B_tables[10]
    B9 = B_tables[9]
    V10 = list(sol20.value_tables[10])
    V9 = list(sol20.value_tables[9])
    weights = []
    from math import comb
    for i in range(21):
        weights.append(F(comb(20, i), 2 ** 20))
    def expectation(vals):
        return sum(w * v for w, v in zip(weights, vals))
    E_B10 = expectation(B10)
    P_b_V9 = _apply_map("OM", 20, b_map, V9)
    P_a10_B9 = _apply_map("OM", 20, a10_map, B9)
    E_PbV9 = expectation(P_b_V9)
    E_Pa10B9 = expectation(P_a10_B9)
    E_V10 = expectation(V10)
    D = E_V10 - E_B10
    first_gap = E_V10 - E_PbV9
    single_gain = E_Pa10B9 - E_B10
    share_first = float(first_gap / D) * 100 if D != 0 else None
    share_single = float(single_gain / D) * 100 if D != 0 else None
    score8_first = V10[8] - P_b_V9[8]
    score8_single = P_a10_B9[8] - B10[8]
    om_prop = {
        "E_B10": _quantize(E_B10), "E_P_a10star_B9": _quantize(E_Pa10B9), "E_V10": _quantize(E_V10),
        "total_regret_D": _quantize(D), "first_gap": _quantize(first_gap),
        "single_gain": _quantize(single_gain),
        "first_gap_share_pct": round(share_first, 2) if share_first is not None else None,
        "single_recovery_share_pct": round(share_single, 2) if share_single is not None else None,
        "score8_first_gap": _quantize(score8_first), "score8_single_gain": _quantize(score8_single),
        "score8_first_gap_sign": "+" if score8_first > 0 else "-" if score8_first < 0 else "0",
        "score8_single_gain_sign": "+" if score8_single > 0 else "-" if score8_single < 0 else "0",
        "targets_match": {
            "E_B10": _quantize(E_B10) == FIXTURES_TARGETS["n10_e_b10"] or
                      abs(float(E_B10) - float(FIXTURES_TARGETS["n10_e_b10"])) < 5e-8,
            "E_P_a10star_B9": abs(float(E_Pa10B9) - float(FIXTURES_TARGETS["n10_optimal_first_then_greedy"])) < 5e-8,
            "E_V10": abs(float(E_V10) - float(FIXTURES_TARGETS["n10_optimal"])) < 5e-8,
            "first_gap_share": round(share_first, 2) == 96.73 if share_first is not None else False,
            "single_recovery_share": round(share_single, 2) == 54.28 if share_single is not None else False,
            "score8_first_gap": abs(float(score8_first) - 0.00072130) < 5e-9,
            "score8_single_gain": abs(float(score8_single) - (-0.00063249)) < 5e-9,
        },
    }
    print(f"  OM n=20 E[B10]={om_prop['E_B10']} E[P_a10* B9]={om_prop['E_P_a10star_B9']} "
          f"E[V10]={om_prop['E_V10']}")
    print(f"  first gap share={om_prop['first_gap_share_pct']}% single recovery={om_prop['single_recovery_share_pct']}% "
          f"score8 first={om_prop['score8_first_gap']} single={om_prop['score8_single_gain']}")
    print(f"  targets_match={om_prop['targets_match']}")
    out["checks"]["n20_96_73_54_28_score8"] = om_prop

    # Matched LeadingOnes zero gap at n=20 h=10.
    lo20 = db.solve("LO", 20, range(1, 21), 10)
    lo20_h9 = db.solve("LO", 20, range(1, 21), 9)
    b_lo = {i: min(lo20.myopic_radii(i)) for i in range(20)}
    a_lo = {i: min(lo20.optimal_radii(10, i)) for i in range(20)}
    V10_lo = list(lo20.value_tables[10])
    V9_lo = list(lo20.value_tables[9])
    E_V10_lo = sum(w * v for w, v in zip(weights, V10_lo))
    P_b_V9_lo = _apply_map("LO", 20, b_lo, V9_lo)
    E_PbV9_lo = sum(w * v for w, v in zip(weights, P_b_V9_lo))
    lo_gap = E_V10_lo - E_PbV9_lo
    print(f"  matched LO n=20 first gap={_fmt(lo_gap)} (zero denominator ratio undefined)")
    out["checks"]["lo20_zero_gap"] = {"first_gap": str(lo_gap), "zero_gap": lo_gap == 0}

    # ToySGD four sequences at beta=3/5 and 3/8 boundary/both sides.
    rates = (F(1, 4), F(3, 4))
    recs_060 = db.enumerate_quadratic(F(3, 5), rates, 2)
    seqs = {}
    for seq, rec in sorted(recs_060.items(), key=lambda kv: tuple(str(x) for x in kv[0])):
        closed = db.quadratic_two_step_closed_form(F(3, 5), seq[0], seq[1])
        seqs["/".join(str(x) for x in seq)] = {
            "terminal_loss": str(rec.terminal_loss), "closed_form_x2": str(closed),
            "matches": rec.x[-1] == closed and rec.terminal_loss == closed * closed / 2,
        }
    boundary = db.two_step_momentum_boundary()
    toy = {
        "beta_3_5_sequences": seqs,
        "beta_3_5_optimal_first": [str(x) for x in db.optimal_first_rates(F(3, 5), rates, 2)],
        "boundary": str(boundary),
        "boundary_optimal_first": [str(x) for x in db.optimal_first_rates(boundary, rates, 2)],
        "below_optimal_first": [str(x) for x in db.optimal_first_rates(boundary - F(1, 1000), rates, 2)],
        "above_optimal_first": [str(x) for x in db.optimal_first_rates(boundary + F(1, 1000), rates, 2)],
    }
    print(f"  ToySGD beta=3/5 sequences={toy['beta_3_5_sequences']}")
    print(f"  ToySGD boundary={toy['boundary']} at={toy['boundary_optimal_first']} "
          f"below={toy['below_optimal_first']} above={toy['above_optimal_first']}")
    out["checks"]["toysgd"] = toy
    return out


def exposure_audit() -> dict:
    """Reading-only marker summary; no validation grid is computed here."""
    return {
        "question": "Have the §4 candidate validation grids (n in {14,22}; ToySGD c/A/beta/H grid) "
                    "ever been computed in any branch or report?",
        "answer": "no evidence in the inspected repository history/reports",
        "summary": ("The candidate validation grids appear only as prospective design text "
                    "(docs/r1/proposals/DACBENCH_DEFINITIONS_20261215.md; writer/20261215-02; "
                    "writer/20261216-01 stage drafts). No result file, table or report computes "
                    "n in {14,22} bit-string candidate grids or the ToySGD c in {3/4,5/4}, "
                    "A in {(1/5,4/5),(1/6,1/2,5/6)}, beta in {1/7,2/7,4/7,6/7}, H in {3,5} grid."),
        "search": ["git log --all -S for exact grid strings", "git grep across remote refs for grid markers",
                   "inspection of docs/r1/proposals/DACBENCH_DEFINITIONS_20261215.md and Paper C reports"],
        "no_grid_computed": True,
    }


def run() -> dict:
    examples = counterexamples()
    fixtures_out = fixtures()
    exposure = exposure_audit()
    print(f"EXPOSURE_AUDIT {json.dumps(exposure, sort_keys=True)}")
    mismatches = []
    for name, ok in fixtures_out["checks"]["n20_96_73_54_28_score8"]["targets_match"].items():
        if not ok:
            mismatches.append(f"n20_96_73_54_28_score8:{name}")
    if not fixtures_out["checks"]["n10_gap_8_75"]["gap_matches"]:
        mismatches.append("n10_gap_8_75")
    if fixtures_out["checks"]["n20_conflicts_8_11"]["matches_8_11"] is False:
        mismatches.append("n20_conflicts_8_11")
    if any(levels for task_rows in fixtures_out["checks"]["n50_zero_conflicts"].values()
           for levels in task_rows.values()):
        mismatches.append("n50_zero_conflicts")
    if not all(v["matches"] for v in fixtures_out["checks"]["toysgd"]["beta_3_5_sequences"].values()):
        mismatches.append("toysgd_beta_3_5_sequences")
    if any(not e.get("identity_ok", True) for e in examples if "identity_ok" in e):
        mismatches.append("counterexample_gap_identity")
    print(f"MISMATCHES {json.dumps(mismatches)}")
    return {"schema": SCHEMA, "counterexamples": examples, "fixtures": fixtures_out,
            "exposure_audit": exposure, "mismatches": mismatches}


def main() -> int:
    result = run()
    print(f"RESULT_JSON {json.dumps(result, sort_keys=True)}")
    return 0 if not result["mismatches"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
