"""Synthetic-fixture tests for the Kev-Pred / Kev-Decision selector ranking (local/20261216-03 A)."""
from __future__ import annotations

import copy
import math

import pytest

from r1.c3 import selector_ranking as S

ONE_HOT_POS = [0.0] * 12
ONE_HOT_POS[10] = 1.0
INERT = [1.0] + [0.0] * 11


def _row(pid, root, task, fold, *, delta_label=0.5, delta_hat=1.0, sigma=1.0,
         soft=ONE_HOT_POS, noop=False, duplicate=False, audit_measured=True,
         skip_known=None, skip_gain=None):
    row = {
        "proposal_id": pid, "root_id": root, "task": task, "fold": fold,
        "sigma_node": sigma, "sigma_cmp": 1.0, "delta_hat": delta_hat,
        "soft": None if soft is None else list(soft),
        "noop": noop, "duplicate": duplicate, "audit_measured": audit_measured,
        "delta_label": delta_label if audit_measured else None,
    }
    if skip_known is not None:
        row["skip_known"] = skip_known
    if skip_gain is not None:
        row["skip_gain"] = skip_gain
    return row


def _grid_rows(per_root=2):
    """2 tasks × 3 folds × 2 roots × per_root rows = 12*per_root rows."""
    rows = []
    for task in ("digits_mlp", "openml_breast_w"):
        for fold in (0, 1, 2):
            for j in range(2):
                root = f"{task}-f{fold}-r{j}"
                for k in range(per_root):
                    pid = f"{root}-e{k}"
                    rows.append(_row(pid, root, task, fold))
    return rows


def _preds_uniform_inert(rows):
    return {r["proposal_id"]: list(INERT) for r in rows}


def _preds_soft(rows):
    return {r["proposal_id"]: list(r["soft"]) for r in rows}


def test_planted_selectors_agree_identical_winners():
    rows = _grid_rows(2)
    preds_a = _preds_soft(rows)
    preds_b = {}
    for r in rows:
        p = list(r["soft"])
        # slightly move mass to another bin: still execute+keep, worse RPS
        p[9] += 1e-4
        p[10] -= 1e-4
        p = [max(0.0, x) for x in p]
        s = sum(p)
        preds_b[r["proposal_id"]] = [x / s for x in p]
    out = S.rank_candidates(rows, {"cand_a": preds_a, "cand_b": preds_b})
    assert out["frozen_spec"]["price_units"] == 0.1
    assert out["frozen_spec"]["verification_access"].startswith("none")
    assert out["frozen_spec"]["bootstrap"]["draws"] == 2000
    for block in [out["overall"]] + list(out["by_fold"].values()):
        assert block["winners"]["Kev-Pred"] == "cand_a"
        # both always run+keep, so decision utility ties; deterministic lexical tie rule
        assert block["winners"]["Kev-Decision"] == "cand_a"
        assert block["scores"]["cand_a"]["Kev-Pred"]["score"] > block["scores"]["cand_b"]["Kev-Pred"]["score"]
        assert block["scores"]["cand_a"]["Kev-Decision"]["score"] == block["scores"]["cand_b"]["Kev-Decision"]["score"]
        assert block["ranks"]["Kev-Decision"]["tied_with_winner"] == ["cand_a", "cand_b"]
        switch = block["switch_summary"]
        assert switch["agreements"] == switch["agreements"] + switch["switches"]
        assert switch["switches"] == 0 and switch["agreements"] == block["scores"]["cand_a"]["Kev-Decision"]["coverage"]["eligible_rows"]
        assert switch["signed_value"]["agreements_at_zero"] is True
        assert switch["signed_value"]["mean_over_all_supported_including_agreements"] == 0.0
    assert out["winner_stability"]["Kev-Pred"]["stable_across_folds"] is True
    assert out["winner_stability"]["Kev-Decision"]["stable_across_folds"] is True
    assert out["spearman"]["overall"] is None  # Decision score is constant across the two candidates


def test_planted_selectors_differ_with_switches_and_signed_value():
    rows = _grid_rows(2)
    # Every root gets one small positive and one negative audited delta; A matches soft
    # and executes/keeps both, B is inert and skips both with known zero gain.
    for i, r in enumerate(rows):
        if i % 2 == 0:
            r["delta_label"] = 0.05
        else:
            r["delta_label"] = -1.0
        r["skip_known"] = True
        r["skip_gain"] = 0.0
    preds = {"a_pred_winner": _preds_soft(rows), "b_decision_winner": _preds_uniform_inert(rows)}
    out = S.rank_candidates(rows, preds)
    overall = out["overall"]
    assert overall["ranks"]["Kev-Pred"]["winner"] == "a_pred_winner"
    assert overall["ranks"]["Kev-Decision"]["winner"] == "b_decision_winner"
    # A mean RPS exactly 0; B positive
    sa = overall["scores"]["a_pred_winner"]
    sb = overall["scores"]["b_decision_winner"]
    assert sa["Kev-Pred"]["mean_rps"] == pytest.approx(0.0)
    assert sb["Kev-Pred"]["mean_rps"] > 0.0
    # A run_keep utility average = ((-0.05) + (-1.1))/2 = -0.575; B skip utility 0
    assert sa["Kev-Decision"]["mean_utility"] == pytest.approx(-0.575)
    assert sb["Kev-Decision"]["mean_utility"] == pytest.approx(0.0)
    assert out["spearman"]["overall"] == pytest.approx(-1.0)
    switch = overall["switch_summary"]
    assert switch["Kev-Pred_winner"] == "a_pred_winner"
    assert switch["Kev-Decision_winner"] == "b_decision_winner"
    assert switch["switches"] == len(rows) and switch["agreements"] == 0
    assert switch["action_pairs"] == {"run_keep->skip": len(rows)}
    assert switch["directions"]["execute_switch"] == len(rows)
    assert switch["directions"]["run_to_skip"] == len(rows)
    assert switch["signed_value"]["switches_supported"] == len(rows)
    assert switch["signed_value"]["switches_unmeasured"] == 0
    # per-row B-A = -utility_A: +0.05 and +1.1; average 0.575
    assert switch["signed_value"]["mean_over_supported_switches"] == pytest.approx(0.575)
    assert switch["signed_value"]["mean_over_all_supported_including_agreements"] == pytest.approx(0.575)
    # every fold reproduces the planted ordering
    for fold in out["by_fold"].values():
        assert fold["ranks"]["Kev-Pred"]["winner"] == "a_pred_winner"
        assert fold["ranks"]["Kev-Decision"]["winner"] == "b_decision_winner"
    assert out["winner_stability"]["Kev-Pred"]["stable_across_folds"] is True
    assert out["winner_stability"]["Kev-Decision"]["stable_across_folds"] is True


def test_averaging_order_and_equal_task_weights():
    # Task T1: root r1 has one row utility +1.0; root r2 has two rows utility 0.0 -> task 0.5
    # Task T2: root r3 has one row utility +2.0; root r4 has three rows utility 0.0 -> task 1.0
    # Overall equal tasks -> 0.75.
    rows = [
        _row("t1r1e0", "t1r1", "task_a", 0, delta_label=1.1),
        _row("t1r2e0", "t1r2", "task_a", 0, delta_label=0.1),
        _row("t1r2e1", "t1r2", "task_a", 0, delta_label=0.1),
        _row("t2r3e0", "t2r3", "task_b", 1, delta_label=2.1),
        _row("t2r4e0", "t2r4", "task_b", 1, delta_label=0.1),
        _row("t2r4e1", "t2r4", "task_b", 1, delta_label=0.1),
        _row("t2r4e2", "t2r4", "task_b", 1, delta_label=0.1),
    ]
    preds = {"only": _preds_soft(rows)}
    out = S.rank_candidates(rows, preds, bootstrap_draws=100)
    score = out["overall"]["scores"]["only"]["Kev-Decision"]
    assert score["mean_utility"] == pytest.approx(0.75)
    cov = score["coverage"]
    assert cov["eligible_rows"] == 7 and cov["scored_rows"] == 7
    assert cov["total_roots"] == 4 and cov["scored_roots"] == 4
    assert cov["total_tasks"] == 2 and cov["scored_tasks"] == 2
    assert out["overall"]["scores"]["only"]["Kev-Pred"]["mean_rps"] == pytest.approx(0.0)


def test_missing_outcomes_reported_not_imputed_zero():
    rows = _grid_rows(1)
    rows[0]["soft"] = None  # missing audited label for RPS
    for r in rows:
        r["audit_measured"] = True
        r["delta_label"] = 0.5
        r["skip_known"] = False  # inert candidate's skip has unknown gain
    preds = {"soft_model": {r["proposal_id"]: (list(ONE_HOT_POS) if r["soft"] is not None else list(INERT))
                            for r in rows},
             "inert_model": _preds_uniform_inert(rows)}
    out = S.rank_candidates(rows, preds, bootstrap_draws=50)
    overall = out["overall"]
    soft_cov = overall["scores"]["soft_model"]["Kev-Pred"]["coverage"]
    assert soft_cov["eligible_rows"] == len(rows)
    assert soft_cov["missing_rows"] == 1 and soft_cov["scored_rows"] == len(rows) - 1
    inert_cov = overall["scores"]["inert_model"]["Kev-Decision"]["coverage"]
    assert inert_cov["missing_rows"] == len(rows) and inert_cov["scored_rows"] == 0
    assert overall["scores"]["inert_model"]["Kev-Decision"]["score"] is None
    assert "inert_model" in overall["ranks"]["Kev-Decision"]["unranked"]
    # soft_model's skipped row for its own prediction? it predicts inert for missing-soft row -> skip unmeasured too
    soft_dec_cov = overall["scores"]["soft_model"]["Kev-Decision"]["coverage"]
    assert soft_dec_cov["missing_rows"] == 1
    # bootstrap for an unranked/no-score decision candidate is None
    assert out["bootstrap"]["Kev-Decision"]["inert_model"] is None


def test_tie_rule_is_deterministic_and_bootstrap_is_reproducible():
    rows = _grid_rows(2)
    p = _preds_soft(rows)
    preds = {"zeta": {k: v for k, v in p.items()}, "alpha": {k: v for k, v in p.items()}}
    out1 = S.rank_candidates(rows, preds, bootstrap_draws=64)
    out2 = S.rank_candidates(rows, preds, bootstrap_draws=64)
    assert out1["overall"]["ranks"]["Kev-Pred"]["winner"] == "alpha"
    assert out1["overall"]["ranks"]["Kev-Decision"]["winner"] == "alpha"
    assert out1["overall"]["ranks"]["Kev-Pred"]["tied_with_winner"] == ["alpha", "zeta"]
    assert out1["bootstrap"] == out2["bootstrap"]
    for sel in ("Kev-Pred", "Kev-Decision"):
        for cand in ("alpha", "zeta"):
            ci = out1["bootstrap"][sel][cand]
            assert ci is not None and len(ci["ci95"]) == 2
            assert ci["ci95"][0] <= ci["ci95"][1]
            assert ci["draws"] == 64 and ci["seed"] == S.BOOTSTRAP_SEED


def test_noop_duplicate_rule_layer_and_invalid_inputs_fail_closed():
    rows = _grid_rows(1)
    rows[0]["noop"] = True
    rows[0]["delta_label"] = None
    rows[0]["audit_measured"] = False
    rows[0]["skip_known"] = True
    rows[0]["skip_gain"] = 0.0
    rows[1]["duplicate"] = True
    rows[1]["delta_label"] = None
    rows[1]["audit_measured"] = False
    rows[1]["skip_known"] = False
    preds = {"m": {r["proposal_id"]: list(ONE_HOT_POS) for r in rows}}
    out = S.rank_candidates(rows, preds, bootstrap_draws=10)
    # no-op is forced skip with known zero; duplicate forced skip but unmeasured here -> coverage miss
    cov = out["overall"]["scores"]["m"]["Kev-Decision"]["coverage"]
    assert cov["missing_rows"] == 1
    # invalid predictions / rows
    bad = copy.deepcopy(preds)
    del bad["m"][rows[0]["proposal_id"]]
    with pytest.raises(S.SelectorError):
        S.rank_candidates(rows, bad)
    bad2 = {"m": {r["proposal_id"]: [0.0] * 12 for r in rows}}
    with pytest.raises(S.SelectorError):
        S.rank_candidates(rows, bad2)
    bad3 = {"m": {r["proposal_id"]: [0.5] * 12 for r in rows}}
    with pytest.raises(S.SelectorError):
        S.rank_candidates(rows, bad3)
    with pytest.raises(S.SelectorError):
        S.rank_candidates([], preds)
    dupe = copy.deepcopy(rows) + [copy.deepcopy(rows[0])]
    with pytest.raises(S.SelectorError):
        S.rank_candidates(dupe, {"m": {r["proposal_id"]: list(ONE_HOT_POS) for r in rows}})
    bad_fold = copy.deepcopy(rows)
    bad_fold[0]["fold"] = 3
    with pytest.raises(S.SelectorError):
        S.rank_candidates(bad_fold, preds)
    bad_row = copy.deepcopy(rows)
    bad_row[0]["audit_measured"] = True
    bad_row[0]["delta_label"] = None
    with pytest.raises(S.SelectorError):
        S.rank_candidates(bad_row, preds)
    bad_row2 = copy.deepcopy(rows)
    bad_row2[0]["noop"] = True
    bad_row2[0]["skip_gain"] = 0.5
    with pytest.raises(S.SelectorError):
        S.rank_candidates(bad_row2, preds)
