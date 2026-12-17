"""Development-only tests for Paper C exact controls (local/20261217-36)."""
from __future__ import annotations

import copy
import hashlib
import json
import math
import os
import subprocess
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path

import pytest

from r1.c3 import dacbench as db
from r1.c3 import paperc_checks as PC
from r1.c3 import paperc_exact_controls as P


def test_grid_counts_match_design_constants():
    c = P.grid_counts()
    assert c["bit_configs"] == 24
    assert c["bit_nonterminal_score_budget_rows"] == 3312
    assert c["bit_action_rows_before_reuse"] == 37904
    assert c["toy_cells"] == 32
    assert c["toy_complete_sequences"] == 2480
    assert len(P.bit_configs()) == 24 and len(P.toy_configs()) == 32


def _brute_transition(task, n, i, r):
    # Enumerate every length-n string at score i and every r-subset of positions.
    counts = {}
    strings = []
    for bits in product((0, 1), repeat=n):
        if db.fitness(task, bits) == i:
            strings.append(bits)
    total = len(strings) * math.comb(n, r)
    for bits in strings:
        for pos in combinations(range(n), r):
            cand = list(bits)
            for k in pos:
                cand[k] ^= 1
            j = max(i, db.fitness(task, cand))
            counts[j] = counts.get(j, 0) + 1
    return {j: F(c, total) for j, c in counts.items()}


def _brute_solution(task, n, radii, H):
    # Independent dynamic programming from brute-force transitions.
    v0 = {i: F(i) for i in range(n + 1)}
    vs = [v0]
    qs = []
    for h in range(1, H + 1):
        prev = vs[-1]
        qh = {}
        vh = {n: F(n)}
        for i in range(n):
            row = {}
            for r in radii:
                tr = _brute_transition(task, n, i, r) if h == 1 else None
                if tr is None:
                    tr = _brute_transition(task, n, i, r)
                row[r] = sum((p * prev[j] for j, p in tr.items()), F(0))
            qh[i] = row
            vh[i] = max(row.values())
        qs.append(qh)
        vs.append(vh)
    return vs, qs


@pytest.mark.parametrize("task", ["LO", "OM"])
@pytest.mark.parametrize("n", [2, 3, 4])
def test_small_strings_against_independent_enumeration(task, n):
    radii = tuple(range(1, n + 1))[:2]
    if not radii:
        radii = (1,)
    H = 3
    vs, qs = _brute_solution(task, n, radii, H)
    sol = db.solve(task, n, radii, H)
    for h in range(H + 1):
        for i in range(n + 1):
            assert sol.value_tables[h][i] == vs[h][i]
    for h in range(1, H + 1):
        for i in range(n):
            for r in radii:
                assert sol.q_tables[h - 1][i][r] == qs[h - 1][i][r]
    one = P.one_two_step(task, n, radii)
    assert all(one["v1"][i] == vs[1][i] for i in range(n + 1))
    assert all(one["v2"][i] == vs[2][i] for i in range(n + 1))
    # independent transition check against the kernel at every state
    for i in range(n):
        for r in radii:
            assert db.transition(task, n, i, r) == _brute_transition(task, n, i, r)


def test_fixtures_of_minus_05_and_known_reversals():
    # Fixtures reproduced by the accepted kernel and paperc_checks (development only).
    result = PC.fixtures()
    assert result["schema"] == PC.SCHEMA
    sol = db.solve("OM", 10, range(1, 11), 2)
    assert sol.myopic_radii(4) == (10,)
    assert sol.optimal_radii(2, 4) == (8,)
    assert sol.q_tables[1][4][8] == F(488, 75)
    assert sol.q_tables[1][4][10] == F(32, 5)
    assert sol.regret(2, 4, 10) == F(8, 75)
    lo = db.solve("LO", 10, range(1, 11), 2)
    assert not (set(lo.myopic_radii(4)) & set(lo.optimal_radii(2, 4)) == set())
    # n=20 full radii h=10 OM conflicts exactly 8..11, LO none.
    assert db.solve("OM", 20, range(1, 21), 10).strict_reversals(10) == (8, 9, 10, 11)
    assert db.solve("LO", 20, range(1, 21), 10).strict_reversals(10) == ()
    # n=50 restricted radii at the six development horizons: no strict conflicts.
    for H in (2, 3, 5, 10, 20, 40):
        for task in ("LO", "OM"):
            assert db.solve(task, 50, (1, 2, 4, 8, 16), H).strict_reversals(H) == ()


def test_leadingones_greedy_never_loses_and_onemax_reversal_appears():
    for task, expect_reversal in (("LO", False), ("OM", True)):
        n, radii, H = 10, tuple(range(1, 11)), 2
        sol = db.solve(task, n, radii, H)
        cfg = {"key": f"{task}:n10:full:H2", "task": task, "n": n,
               "radii_family": "full", "radii": list(radii), "H": H}
        initial = P._initial_distribution(task, n)
        rec = P._bit_config_summary(cfg, sol, initial, 1)
        if expect_reversal:
            assert rec["conflict_count"] >= 1
            assert sol.strict_reversals(2)
        else:
            lo = P._lo_consistency(cfg, sol)
            assert lo["pass"] is True
            assert rec["policies"]["greedy_b"]["D"] == "0"


def test_identity_D_equals_occupancy_weighted_gaps_for_every_policy():
    for task in ("LO", "OM"):
        for n in (4, 6):
            radii = tuple(range(1, n + 1))
            H = 3
            sol = db.solve(task, n, radii, H)
            initial = P._initial_distribution(task, n)
            for policy in ("greedy", "two_step", "static"):
                action = P._bit_action_fn(sol, policy, static_radius=1 if policy == "static" else None)
                m = P.bit_policy_metrics(sol, task, n, radii, H, action, initial)
                assert m["identity_ok"] is True
                assert m["D"] == m["summed_occupancy_weighted_gaps"]
                assert m["ceiling_value"] == str(sum(
                    (p * sol.value_tables[H][i] for i, p in enumerate(initial)), F(0)))
                # terminal score minus policy value equals D exactly
                cap = P._frac(m["ceiling_value"])
                pv = P._frac(m["policy_value"])
                assert cap - pv == P._frac(m["D"])
                assert all(P._frac(s["expected_gap"]) >= 0 for s in m["stages"])
    # first-gap / recovery identities on a development fixture
    sol = db.solve("OM", 10, range(1, 11), 2)
    initial = P._initial_distribution("OM", 10)
    b_map = {i: min(sol.myopic_radii(i)) for i in range(10)}
    l_action = P._bit_action_fn(sol, "two_step")
    l_map = {i: l_action(i, 2) for i in range(10)}
    fg = P._first_gap_and_recovery(sol, "OM", 10, initial, 2, b_map, l_map)
    assert P._frac(fg["D"]) > 0
    assert P._frac(fg["first_gap_share"]) > 0
    assert P._frac(fg["oracle_first_recovery_share"]) > 0


def test_toy_sgd_fixtures_and_two_step_boundary():
    rates = (F(1, 4), F(3, 4))
    expected = {F(1089, 12800), F(9, 12800), F(441, 12800), F(961, 12800)}
    got = set()
    for seq in product(rates, repeat=2):
        x, v = F(1), F(0)
        for a in seq:
            x, v = P._toy_step(x, v, F(1), F(3, 5), a)
        got.add(P._toy_loss(x, F(1)))
        assert db.quadratic_trajectory(F(3, 5), seq, curvature=F(1), x0=1).terminal_loss \
            == P._toy_loss(x, F(1))
    assert got == expected
    assert P.toy_two_step_set(F(1), F(0), F(1), F(1, 4), rates) == (F(3, 4),)
    assert P.toy_two_step_set(F(1), F(0), F(1), F(3, 8), rates) == (F(1, 4), F(3, 4))
    assert P.toy_two_step_set(F(1), F(0), F(1), F(3, 5), rates) == (F(1, 4),)
    # dev static tuning tie rule and deterministic grid
    tuned = P.tune_toy_static_rates()
    assert set(tuned) == {"two", "three"}
    for aset, rate in tuned.items():
        assert F(rate) in P.TOY_RATE_SETS[aset]


def test_toy_sgd_development_cell_scoring_and_prefix_recursion():
    cfg = {"key": "dev:c1:Atwo:beta3/5:H2", "c": "1", "action_set": "two",
           "rates": ["1/4", "3/4"], "beta": "3/5", "H": 2}
    pred_cell = P.toy_first_step_sets(F(1), F(3, 5), (F(1, 4), F(3, 4)))
    rec = P._toy_cell_score(cfg, pred_cell, F(4, 5))
    assert rec["prefix_recursion_ok"] is True
    assert rec["sequences"] == 4
    assert rec["deployed_loss"]["exhaustive_optimum"] == "9/12800"
    enum = P.toy_enumerate_sequences(F(1), (F(1, 4), F(3, 4)), F(3, 5), 2)
    assert enum["prefix_recursion_ok"] is True
    assert enum["sequence_count"] == 4


def test_predict_never_calls_full_horizon_solver(monkeypatch, tmp_path):
    def forbidden(*args, **kwargs):
        raise AssertionError("full-horizon solver called during prediction")
    monkeypatch.setattr(db, "solve", forbidden)
    # build_predictions must use only one/two-step formulas and dev tuning.
    doc = P.build_predictions()
    assert doc["schema"] == P.PRED_SCHEMA
    assert len(doc["predictions"]["ToySGD_discrete"]["cells"]) == 32
    out = tmp_path / "pred.json"
    assert P.main(["predict", "--out", str(out)]) == 0
    raw = out.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    assert json.loads(raw)["schema"] == P.PRED_SCHEMA
    assert sha == hashlib.sha256(P._canonical_bytes(P.build_predictions())).hexdigest()


def test_trigger_policy_values_match_policy_metrics_on_development_cells():
    sol = db.solve("OM", 10, range(1, 11), 3)
    initial = P._initial_distribution("OM", 10)
    pol = P._bit_trigger_policies(sol, "OM", 10, range(1, 11), 3, initial)
    b_metrics = P.bit_policy_metrics(sol, "OM", 10, range(1, 11), 3,
                                     P._bit_action_fn(sol, "greedy"), initial)
    l_metrics = P.bit_policy_metrics(sol, "OM", 10, range(1, 11), 3,
                                     P._bit_action_fn(sol, "two_step"), initial)
    assert pol["b"]["utility"] == P._frac(b_metrics["policy_value"])
    assert pol["rolling_l"]["utility"] == P._frac(l_metrics["policy_value"])
    for name, res in pol.items():
        assert sum(res["terminal_distribution"], F(0)) == 1
        assert res["calls"] <= 1
    # ToySGD deterministic trigger policies on a development cell
    tp = P._toy_trigger_policies(F(1), (F(1, 4), F(3, 4)), F(3, 5), 2)
    assert tp["b"]["terminal_loss"] == F(441, 12800)
    assert tp["rolling_l"]["terminal_loss"] == F(9, 12800)
    assert tp["rolling_l"]["calls"] == 0
    assert tp["rolling_l"]["lookahead_actions"] == 1
    assert tp["first_eligible"]["calls"] == 1


def test_plan_row_and_prediction_publication_refusals(tmp_path):
    plan = ("## 10. Open decisions\n\n"
            "| ID | Decision |\n|---|---|\n"
            f"| {P.PLAN_ROW_ID} | approved exact controls row |\n")
    row = P.check_plan_row_text(plan)
    assert row["id"] == P.PLAN_ROW_ID and row["line"] == 5
    with pytest.raises(P.ExactControlsError):
        P.check_plan_row_text("## 10. Open decisions\n| ID | Decision |\n|---|---|\n")
    dup = plan + f"| {P.PLAN_ROW_ID} | another row |\n"
    with pytest.raises(P.ExactControlsError):
        P.check_plan_row_text(dup)
    # Build a tiny temporary repo to test publication guards without computing a grid.
    repo = tmp_path / "repo"
    repo.mkdir()
    env = dict(os.environ, GIT_AUTHOR_NAME="Test", GIT_AUTHOR_EMAIL="t@example.invalid",
               GIT_COMMITTER_NAME="Test", GIT_COMMITTER_EMAIL="t@example.invalid")

    def git(*args):
        return subprocess.run(["git", "-C", str(repo), *args], check=True,
                              capture_output=True, text=True, env=env).stdout.strip()

    subprocess.run(["git", "init", "-q", "-b", "main", str(repo)], check=True,
                   capture_output=True, env=env)
    (repo / "docs" / "r1").mkdir(parents=True)
    (repo / "docs" / "r1" / "PLAN.md").write_text(plan)
    pred_path = repo / "prediction.json"
    pred_path.write_bytes(P._canonical_bytes(P.build_predictions()))
    git("add", ".")
    git("commit", "-q", "-m", "freeze")
    freeze = git("rev-parse", "HEAD")
    git("update-ref", "refs/remotes/origin/main", freeze)
    sha = hashlib.sha256(pred_path.read_bytes()).hexdigest()
    pub = P.verify_prediction_publication(pred_path, sha, freeze, repo)
    assert pub["commit"] == freeze
    assert P.require_plan_row(repo)["id"] == P.PLAN_ROW_ID
    # wrong digest / commit not on remote / wrong commit format
    with pytest.raises(P.ExactControlsError):
        P.verify_prediction_publication(pred_path, "0" * 64, freeze, repo)
    with pytest.raises(P.ExactControlsError):
        P.verify_prediction_publication(pred_path, sha, "f" * 40, repo)
    with pytest.raises(P.ExactControlsError):
        P.verify_prediction_publication(pred_path, sha, "short", repo)
    # missing PLAN row
    (repo / "docs" / "r1" / "PLAN.md").write_text(
        "## 10. Open decisions\n\n| ID | Decision |\n|---|---|\n")
    git("add", ".")
    git("commit", "-q", "-m", "drop row")
    with pytest.raises(P.ExactControlsError):
        P.require_plan_row(repo)
    # score CLI refuses without a published/PLAN-gated operation before any output
    out = tmp_path / "score-out.json"
    rc = P.main(["score", "--predictions", str(pred_path),
                 "--prediction-sha256", sha, "--prediction-commit", freeze,
                 "--repo-root", str(repo), "--out", str(out)])
    assert rc == 2 and not out.exists()


def test_q2_helpers_on_small_development_cells():
    cfg = {"key": "OM:n10:full:H2", "task": "OM", "n": 10, "radii_family": "full",
           "radii": list(range(1, 11)), "H": 2}
    sol = db.solve("OM", 10, range(1, 11), 2)
    initial = P._initial_distribution("OM", 10)
    rec = P._bit_config_summary(cfg, sol, initial, 1)
    assert "occupancy_by_h" in rec["policies"]["greedy_b"]
    row = P._q2_bit_config_summary(rec, sol, cfg, initial)
    assert all(isinstance(v, F) for v in row.values())
    assert row["flagged_mass"] + row["unflagged_active_mass"] > 0
    toy_cfg = {"key": "dev:c1:Atwo:b3/5:H2", "c": "1", "action_set": "two",
               "rates": ["1/4", "3/4"], "beta": "3/5", "H": 2}
    trow = P._toy_q2_config_summary(toy_cfg)
    assert all(isinstance(v, F) for v in trow.values())
    assert trow["flagged_mass"] + trow["unflagged_active_mass"] == 1


def test_score_pipeline_runs_on_development_cells_only(monkeypatch):
    """Exercise every score endpoint on a tiny development-only grid; no validation cell."""
    bit_dev = []
    for task in ("LO", "OM"):
        for fam, radii in (("full", list(range(1, 11))), ("restricted", [1, 2, 5, 9])):
            bit_dev.append({"key": f"{task}:n10:{fam}:H2", "task": task, "n": 10,
                            "radii_family": fam, "radii": radii, "H": 2})
    toy_dev = [
        {"key": "dev:c1:Atwo:b3/5:H2", "c": "1", "action_set": "two",
         "rates": ["1/4", "3/4"], "beta": "3/5", "H": 2},
        {"key": "dev:c1:Atwo:b1/4:H2", "c": "1", "action_set": "two",
         "rates": ["1/4", "3/4"], "beta": "1/4", "H": 2},
    ]
    monkeypatch.setattr(P, "bit_configs",
                        lambda task=None: [c for c in bit_dev if task is None or c["task"] == task])
    monkeypatch.setattr(P, "toy_configs", lambda: list(toy_dev))
    monkeypatch.setattr(P, "TOY_C", (F(1),))
    monkeypatch.setattr(P, "TOY_RATE_SETS", {"two": (F(1, 4), F(3, 4))})
    monkeypatch.setattr(P, "TOY_BETA", (F(3, 5), F(1, 4)))
    monkeypatch.setattr(P, "TOY_H", (2,))
    monkeypatch.setattr(P, "grid_counts", lambda: {
        "bit_configs": 4, "bit_nonterminal_score_budget_rows": 80,
        "bit_action_rows_before_reuse": 520, "toy_cells": 2,
        "toy_complete_sequences": 8,
    })
    bindings = {
        "schema": P.PRED_SCHEMA,
        "grid": {"dev": True},
        "weights": {"dev": True},
        "formulas": {"dev": True},
        "triggers": {"dev": True},
        "ties": "dev",
        "baselines_development_only": {
            "bit_static_radius_by_task": {"LO": "2", "OM": "1"},
            "toy_static_rate_by_action_set": {"two": "4/5"},
        },
        "continuous_boundaries": P.expectation_boundary_note(),
        "definitions": P.DEFINITIONS,
        "code": P.code_binding(),
    }
    monkeypatch.setattr(P, "prediction_bindings", lambda: bindings)
    cells = {}
    for cfg in toy_dev:
        cells[cfg["key"]] = P.toy_first_step_sets(
            P._frac(cfg["c"]), P._frac(cfg["beta"]), tuple(P._frac(x) for x in cfg["rates"]))
    pred = {
        **bindings,
        "predictions": {
            "OM_conflict": {"full_radius_has_at_least_one_strict_conflict": True,
                            "restricted_conflict_fraction_strictly_less_than_full": True},
            "OM_rolling_two_step_gain": {
                "equal_weight_mean_terminal_gain_over_greedy_positive": True},
            "OM_first_gap_vs_single_recovery": {
                "pooled_full_radius_first_gap_share_exceeds_oracle_first_recovery": True},
            "ToySGD_discrete": {
                "reversal_errors_strictly_less_than_always_no_reversal": True,
                "cells": cells},
            "LeadingOnes_consistency": dict(P.LEADINGONES_CONDITION),
            "Q2_localization": dict(P.Q2_CONDITION),
            "Q1_timing": dict(P.Q1_CONDITION),
            "identity_D_equals_summed_gaps": dict(P.IDENTITY_CONDITION),
        },
    }
    out = P.score_validation_grid(pred)
    assert out["schema"] == P.SCORE_SCHEMA
    assert out["LeadingOnes_consistency"]["pass"] is True
    assert out["qualification"]["blocked"] is False
    assert out["predictions_checks"]["LeadingOnes_consistency"]["pass"] is True
    assert out["predictions_checks"]["identity_D_equals_summed_gaps"]["pass"] is True
    assert len(out["bit_configs"]) == 4 and len(out["toy_cells"]) == 2
    assert out["Q2_localization"]["OneMax"]["aggregate"]["eflag_gain"]
    assert "benchmark_gain" in out["Q2_localization"]["OneMax"]["aggregate"]
    assert "benchmark_gain_all_slots" in out["Q2_localization"]["OneMax"]["aggregate"]
    assert out["Q2_localization"]["OneMax"]["claim"] in ("supported", "withheld")
    assert out["Q1_timing"]["OneMax"]["summary"]["first_flagged"]["mean_utility"]
    assert out["Q1_timing"]["ToySGD"]["summary"]["first_flagged"]["mean_utility"]
    assert out["Q1_timing"]["OneMax"]["claim"] in ("supported", "withheld")
    # LeadingOnes violation blocks qualification.
    monkeypatch.setattr(P, "_lo_consistency", lambda cfg, sol: {
        "key": cfg["key"], "G_subset_L_violations": [{"i": 0, "h": 1}],
        "greedy_regret_nonzero": [], "pass": False})
    blocked = P.score_validation_grid(pred)
    assert blocked["LeadingOnes_consistency"]["blocked"] is True
    assert blocked["qualification"]["blocked"] is True
    assert "LeadingOnes_consistency" in blocked["qualification"]["blocked_reasons"]
    # binding drift is refused before any grid computation
    with pytest.raises(P.ExactControlsError):
        P.score_validation_grid({"schema": P.PRED_SCHEMA})


def test_prediction_conditions_and_code_binding_refusals():
    doc = P.build_predictions()
    # Valid conditions pass the condition validator.
    P._validate_prediction_conditions(doc)
    for name in ("LeadingOnes_consistency", "Q2_localization", "Q1_timing",
                 "identity_D_equals_summed_gaps"):
        bad = copy.deepcopy(doc)
        bad["predictions"].pop(name)
        with pytest.raises(P.ExactControlsError) as ei:
            P._validate_prediction_conditions(bad)
        assert ei.value.code == "prediction_missing"
        bad = copy.deepcopy(doc)
        bad["predictions"][name] = {"wrong": True}
        with pytest.raises(P.ExactControlsError) as ei:
            P._validate_prediction_conditions(bad)
        assert ei.value.code == "prediction_condition_mismatch"
    # Code digest, schema and Python version drift are refused before any grid.
    for field in ("paperc_exact_controls", "dacbench"):
        bad = copy.deepcopy(doc)
        bad["code"][field]["sha256"] = "0" * 64
        with pytest.raises(P.ExactControlsError) as ei:
            P.score_validation_grid(bad)
        assert ei.value.code == "code_binding_mismatch"
    for field, value in (("python_version", "0.0.0"),
                         ("score_schema", "wrong_schema")):
        bad = copy.deepcopy(doc)
        bad["code"][field] = value
        with pytest.raises(P.ExactControlsError) as ei:
            P.score_validation_grid(bad)
        assert ei.value.code == "code_binding_mismatch"
    bad = copy.deepcopy(doc)
    bad["definitions"]["top_10_percent"] = "changed"
    # code/definitions mismatch is checked before grid computation too
    with pytest.raises(P.ExactControlsError) as ei:
        P.score_validation_grid(bad)
    assert ei.value.code == "prediction_binding_mismatch"


def test_q2_stricter_active_mass_benchmark_is_the_criterion():
    cfg = {"key": "OM:n10:full:H2", "task": "OM", "n": 10, "radii_family": "full",
           "radii": list(range(1, 11)), "H": 2}
    sol = db.solve("OM", 10, range(1, 11), 2)
    initial = P._initial_distribution("OM", 10)
    rec = P._bit_config_summary(cfg, sol, initial, 1)
    row = P._q2_bit_config_summary(rec, sol, cfg, initial)
    # Recompute both benchmarks directly from the occupancy at h=2.
    occ = [P._frac(x) for x in rec["policies"]["greedy_b"]["occupancy_by_h"]["2"]]
    active = sum(occ[:10], F(0))
    p_flag = sum((occ[i] for i in range(10) if P._bit_flag("OM", i, 10, 2)), F(0))
    g = {}
    b_action = P._bit_action_fn(sol, "greedy")
    l_action = P._bit_action_fn(sol, "two_step")
    tables = P._policy_tables("OM", 10, b_action, 2)
    for i in range(10):
        g[i] = sum((pr * tables[1][j]
                    for j, pr in db.transition("OM", 10, i, l_action(i, 2)).items()), F(0)) - \
            tables[2][i]
    e_g = sum((occ[i] * g[i] for i in range(10)), F(0))
    assert active < 1 and active > 0 and p_flag > 0
    assert row["benchmark_gain"] == (p_flag / active) * e_g
    assert row["benchmark_gain_all_slots"] == p_flag * e_g
    assert row["benchmark_gain"] >= row["benchmark_gain_all_slots"]
