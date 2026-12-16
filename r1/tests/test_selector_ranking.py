"""Synthetic-fixture tests for the corrected Kev-Pred / Kev-Decision selector ranking (local/20261216-03 A, -06)."""
from __future__ import annotations

import copy
import math

import pytest

from r1.c3 import selector_ranking as S

ONE_HOT_POS = [0.0] * 12
ONE_HOT_POS[10] = 1.0
INERT = [1.0] + [0.0] * 11


def _row(pid, root, task, fold, *, delta_label=0.5, delta_hat=1.0, sigma=1.0,
         soft=ONE_HOT_POS, noop=False, duplicate=False, audit_measured=True):
    return {
        "proposal_id": pid, "root_id": root, "task": task, "fold": fold,
        "sigma_node": sigma, "sigma_cmp": 1.0, "delta_hat": delta_hat,
        "soft": None if soft is None else list(soft),
        "noop": noop, "duplicate": duplicate, "audit_measured": audit_measured,
        "delta_label": delta_label if audit_measured else None,
    }


def _grid_rows(per_root=2):
    rows = []
    for task in ("digits_mlp", "openml_breast_w"):
        for fold in (0, 1, 2):
            for j in range(2):
                root = f"{task}-f{fold}-r{j}"
                for k in range(per_root):
                    rows.append(_row(f"{root}-e{k}", root, task, fold))
    return rows


def _preds_soft(rows):
    return {r["proposal_id"]: list(r["soft"]) for r in rows}


def _preds_inert(rows):
    return {r["proposal_id"]: list(INERT) for r in rows}


def _one_seed(**settings):
    return {name: {0: preds} for name, preds in settings.items()}


def test_planted_selectors_agree_identical_winners():
    rows = _grid_rows(2)
    preds_a = _preds_soft(rows)
    preds_b = {}
    for r in rows:
        p = list(r["soft"])
        p[9] += 1e-4
        p[10] -= 1e-4
        p = [max(0.0, x) for x in p]
        s = sum(p)
        preds_b[r["proposal_id"]] = [x / s for x in p]
    out = S.rank_candidates(rows, _one_seed(cand_a=preds_a, cand_b=preds_b))
    assert out["schema"] == "paperb_kev_selector_ranking/v2"
    assert out["frozen_spec"]["price_units"] == 0.1
    assert out["frozen_spec"]["verification_access"].startswith("none")
    assert out["frozen_spec"]["bootstrap"]["draws"] == 2000
    for block in [out["overall"]] + list(out["by_fold"].values()):
        assert block["winners"]["Kev-Pred"] == "cand_a"
        assert block["winners"]["Kev-Decision"] == "cand_a"
        assert block["scores"]["cand_a"]["Kev-Pred"]["score"] > block["scores"]["cand_b"]["Kev-Pred"]["score"]
        assert block["scores"]["cand_a"]["Kev-Decision"]["score"] == block["scores"]["cand_b"]["Kev-Decision"]["score"]
        assert block["ranks"]["Kev-Decision"]["tied_with_winner"] == ["cand_a", "cand_b"]
        switch = block["switch_summary"]
        assert switch["switches"] == 0
        assert switch["agreements"] == block["common_support"]["rows"]
        assert switch["signed_value"]["agreements_at_zero"] is True
        assert switch["signed_value"]["mean_over_all_supported_including_agreements"] == 0.0
    assert out["winner_stability"]["Kev-Pred"]["stable_across_folds"] is True
    assert out["winner_stability"]["Kev-Decision"]["stable_across_folds"] is True
    assert out["spearman"]["overall"] is None


def test_planted_skip_harmful_edit_beats_running_it():
    # planted (a): with audited increments, ordinary skip is known (0 retained / 0 charged)
    rows = _grid_rows(2)
    for i, r in enumerate(rows):
        r["delta_label"] = 1.1 if i % 2 == 0 else -1.0
        r["audit_measured"] = True
        assert "skip_known" not in r
    preds = _one_seed(run_always=_preds_soft(rows), skip_bad=_preds_inert(rows))
    out = S.rank_candidates(rows, preds)
    overall = out["overall"]
    assert overall["ranks"]["Kev-Decision"]["winner"] == "skip_bad"
    # A always run+keep: mean utility = ((1.1-0.1) + (-1.0-0.1))/2 = -0.05; B inert skip = 0
    assert overall["scores"]["run_always"]["Kev-Decision"]["mean_utility"] == pytest.approx(-0.05)
    assert overall["scores"]["skip_bad"]["Kev-Decision"]["mean_utility"] == pytest.approx(0.0)
    assert overall["scores"]["run_always"]["Kev-Pred"]["mean_rps"] == pytest.approx(0.0)
    assert overall["scores"]["skip_bad"]["Kev-Pred"]["mean_rps"] > 0.0
    assert overall["ranks"]["Kev-Pred"]["winner"] == "run_always"
    assert out["spearman"]["overall"] == pytest.approx(-1.0)
    switch = overall["switch_summary"]
    assert switch["Kev-Pred_winner"] == "run_always"
    assert switch["Kev-Decision_winner"] == "skip_bad"
    assert switch["switches"] == len(rows) and switch["agreements"] == 0
    assert switch["action_pairs"] == {"run_keep->skip": len(rows)}
    assert switch["directions"]["run_to_skip"] == len(rows)
    assert switch["signed_value"]["switches_supported"] == len(rows)
    assert switch["signed_value"]["mean_over_supported_switches"] == pytest.approx(0.05)


def test_common_support_prevents_missing_rows_changing_order():
    # planted (b): candidate A lacks a prediction on one row; the common set drops it for all.
    rows = _grid_rows(1)  # 12 rows, one per root
    for r in rows:
        r["audit_measured"] = True
        r["delta_label"] = 0.5
    # A matches soft on its 5 rows, B is worse on the same 5 rows; on the 6th B is perfect.
    common_rows = rows[:-1]
    missing_row = rows[-1]
    pred_a = {r["proposal_id"]: list(r["soft"]) for r in common_rows}
    pred_b = {}
    for r in common_rows:
        p = list(r["soft"])
        p[9] += 0.05
        p[10] -= 0.05
        p = [max(0.0, x) for x in p]
        s = sum(p)
        pred_b[r["proposal_id"]] = [x / s for x in p]
    pred_b[missing_row["proposal_id"]] = list(missing_row["soft"])
    out = S.rank_candidates(rows, _one_seed(A=pred_a, B=pred_b), bootstrap_draws=50)
    overall = out["overall"]
    assert overall["common_support"]["rows"] == len(common_rows)
    assert overall["common_support"]["excluded"] == {"missing_prediction": 1}
    assert overall["ranks"]["Kev-Pred"]["winner"] == "A"
    assert overall["ranks"]["Kev-Decision"]["winner"] == "A"
    cov_a = overall["coverage"]["A"]
    cov_b = overall["coverage"]["B"]
    assert cov_a["common_rows"] == cov_b["common_rows"] == len(common_rows)
    assert cov_a["by_seed"]["0"]["prediction_rows_in_scope"] == len(common_rows)
    assert cov_b["by_seed"]["0"]["prediction_rows_in_scope"] == len(rows)
    # wider RPS is reported separately and shows B's larger coverage; it does not enter the rank
    assert overall["scores"]["A"]["wider_rps"]["scored_rows_by_seed"]["0"] == len(common_rows)
    assert overall["scores"]["B"]["wider_rps"]["scored_rows_by_seed"]["0"] == len(rows)
    assert overall["scores"]["A"]["wider_rps"]["mean_rps"] == pytest.approx(0.0)
    assert overall["scores"]["B"]["wider_rps"]["mean_rps"] > 0.0
    # changing coverage by adding another missing row for A still keeps all scored rows common
    pred_a2 = dict(pred_a)
    pred_a2.pop(common_rows[0]["proposal_id"])
    out2 = S.rank_candidates(rows, _one_seed(A=pred_a2, B=pred_b), bootstrap_draws=50)
    assert out2["overall"]["common_support"]["rows"] == len(rows) - 2
    assert out2["overall"]["ranks"]["Kev-Pred"]["winner"] == "A"
    assert out2["overall"]["ranks"]["Kev-Decision"]["winner"] == "A"


def test_seed_averaging_lucky_single_seed_cannot_win_and_missing_seed_reported():
    # planted (c): two settings over three seeds; "lucky" has one perfect seed + two inert seeds.
    rows = _grid_rows(1)
    for r in rows:
        r["audit_measured"] = True
        r["delta_label"] = 0.5
    soft = _preds_soft(rows)
    inert = _preds_inert(rows)
    preds = {
        "stable": {0: soft, 1: soft, 2: soft},
        "lucky": {0: soft, 1: inert, 2: inert},
        "partial": {0: soft, 1: soft},  # missing seed 2 -> incomplete, never ranked
    }
    out = S.rank_candidates(rows, preds, expected_seeds=[0, 1, 2], bootstrap_draws=50)
    assert out["expected_seeds"] == [0, 1, 2]
    assert set(out["candidates"]) == {"stable", "lucky"}
    assert "partial" in out["incomplete_settings"]
    assert out["incomplete_settings"]["partial"]["missing_seeds"] == [2]
    overall = out["overall"]
    assert overall["ranks"]["Kev-Pred"]["winner"] == "stable"
    assert overall["ranks"]["Kev-Decision"]["winner"] == "stable"
    # lucky averages one 0.4-utility seed and two 0-utility seeds = 0.1333; stable = 0.4
    assert overall["scores"]["lucky"]["Kev-Decision"]["mean_utility"] == pytest.approx(0.4 / 3.0)
    assert overall["scores"]["stable"]["Kev-Decision"]["mean_utility"] == pytest.approx(0.4)
    assert "partial" not in overall["scores"]


def test_wider_rps_and_skill_baselines_when_supplied():
    rows = _grid_rows(1)
    for r in rows:
        r["audit_measured"] = True
        r["delta_label"] = 0.5
    soft = _preds_soft(rows)
    inert = _preds_inert(rows)
    # baseline equal to the candidate gives zero baseline RPS -> skill undefined, never divided by zero
    out = S.rank_candidates(
        rows, {"m": {0: soft}},
        skill_baselines={"training_prior": inert, "history_only": soft}, bootstrap_draws=20)
    skill = out["overall"]["scores"]["m"]["Kev-Pred"]["skill"]
    assert skill["training_prior"]["skill"] == pytest.approx(1.0)
    assert skill["history_only"]["skill"] is None
    assert "zero baseline" in skill["history_only"]["reason"]
    # no baselines -> empty skill mapping
    out2 = S.rank_candidates(rows, {"m": {0: soft}}, bootstrap_draws=20)
    assert out2["overall"]["scores"]["m"]["Kev-Pred"]["skill"] == {}
    assert out2["overall"]["scores"]["m"]["wider_rps"]["mean_rps"] == pytest.approx(0.0)


def test_averaging_order_and_equal_task_weights():
    rows = [
        _row("t1r1e0", "t1r1", "task_a", 0, delta_label=1.1),
        _row("t1r2e0", "t1r2", "task_a", 0, delta_label=0.1),
        _row("t1r2e1", "t1r2", "task_a", 0, delta_label=0.1),
        _row("t2r3e0", "t2r3", "task_b", 1, delta_label=2.1),
        _row("t2r4e0", "t2r4", "task_b", 1, delta_label=0.1),
        _row("t2r4e1", "t2r4", "task_b", 1, delta_label=0.1),
        _row("t2r4e2", "t2r4", "task_b", 1, delta_label=0.1),
    ]
    out = S.rank_candidates(rows, {"only": {0: _preds_soft(rows)}}, bootstrap_draws=100)
    score = out["overall"]["scores"]["only"]["Kev-Decision"]
    assert score["mean_utility"] == pytest.approx(0.75)
    cov = score["coverage"]
    assert cov["eligible_rows"] == 7 and cov["common_rows"] == 7
    assert out["overall"]["common_support"]["rows"] == 7
    assert out["overall"]["scores"]["only"]["Kev-Pred"]["mean_rps"] == pytest.approx(0.0)


def test_missing_outcomes_reported_not_imputed_zero():
    rows = _grid_rows(1)
    rows[0]["soft"] = None  # missing audited soft label for RPS
    rows[1]["audit_measured"] = False
    rows[1]["delta_label"] = None  # missing audited increment for all one-step outcomes
    for i, r in enumerate(rows):
        if i not in (0, 1):
            r["audit_measured"] = True
            r["delta_label"] = 0.5
    soft_preds = {r["proposal_id"]: (list(r["soft"]) if r["soft"] is not None else list(INERT))
                  for r in rows}
    preds = _one_seed(soft_model=soft_preds, inert_model=_preds_inert(rows))
    out = S.rank_candidates(rows, preds, bootstrap_draws=50)
    overall = out["overall"]
    assert overall["common_support"]["rows"] == len(rows) - 2
    assert overall["common_support"]["excluded"] == {"missing_soft_label": 1, "missing_audited_increment": 1}
    for setting in ("soft_model", "inert_model"):
        assert overall["scores"][setting]["Kev-Pred"]["coverage"]["common_rows"] == len(rows) - 2
        assert overall["scores"][setting]["Kev-Decision"]["coverage"]["common_rows"] == len(rows) - 2
    # all rows missing increments -> empty common set, no score, unranked, no zero imputation
    bad = [dict(r) for r in rows]
    for r in bad:
        r["noop"] = False
        r["audit_measured"] = False
        r["delta_label"] = None
    out_bad = S.rank_candidates(bad, preds, bootstrap_draws=10)
    assert out_bad["overall"]["common_support"]["rows"] == 0
    assert out_bad["overall"]["scores"]["soft_model"]["Kev-Decision"]["score"] is None
    assert "soft_model" in out_bad["overall"]["ranks"]["Kev-Decision"]["unranked"]


def test_tie_rule_deterministic_and_bootstrap_reproducible():
    rows = _grid_rows(2)
    p = _preds_soft(rows)
    preds = {"zeta": {0: p}, "alpha": {0: p}}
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
    rows[0]["audit_measured"] = False  # forced no-op has known zero, still enters common set
    rows[1]["duplicate"] = True
    rows[1]["audit_measured"] = False
    rows[1]["delta_label"] = None  # forced duplicate unmeasured -> coverage, not common set
    preds = _one_seed(m={r["proposal_id"]: list(ONE_HOT_POS) for r in rows})
    out = S.rank_candidates(rows, preds, bootstrap_draws=10)
    assert out["overall"]["common_support"]["excluded"] == {"missing_audited_increment": 1}
    assert out["overall"]["common_support"]["rows"] == len(rows) - 1
    # invalid inputs
    bad = {"m": {0: dict(preds["m"][0])}}
    del bad["m"][0][rows[0]["proposal_id"]]  # allowed, but excluded from common set
    out_missing = S.rank_candidates(rows, bad, bootstrap_draws=5)
    assert out_missing["overall"]["common_support"]["rows"] == len(rows) - 2
    assert out_missing["overall"]["common_support"]["excluded"] == {
        "missing_audited_increment": 1, "missing_prediction": 1}
    bad_extra = {"m": {0: {**preds["m"][0], "unknown-pid": list(ONE_HOT_POS)}}}
    with pytest.raises(S.SelectorError):
        S.rank_candidates(rows, bad_extra)
    with pytest.raises(S.SelectorError):
        S.rank_candidates(rows, {"m": {0: {r["proposal_id"]: [0.0] * 12 for r in rows}}})
    with pytest.raises(S.SelectorError):
        S.rank_candidates(rows, {"m": {0: {r["proposal_id"]: [0.5] * 12 for r in rows}}})
    with pytest.raises(S.SelectorError):
        S.rank_candidates([], preds)
    with pytest.raises(S.SelectorError):
        S.rank_candidates(rows, {"m": {-1: preds["m"][0]}})
    incomplete = S.rank_candidates(rows, {"m": {0: preds["m"][0]}}, expected_seeds=[0, 1], bootstrap_draws=5)
    assert incomplete["candidates"] == []
    assert incomplete["incomplete_settings"]["m"]["missing_seeds"] == [1]
    assert incomplete["overall"]["ranks"]["Kev-Pred"]["winner"] is None
    dupe = copy.deepcopy(rows) + [copy.deepcopy(rows[0])]
    with pytest.raises(S.SelectorError):
        S.rank_candidates(dupe, preds)
    bad_fold = copy.deepcopy(rows)
    bad_fold[0]["fold"] = 3
    with pytest.raises(S.SelectorError):
        S.rank_candidates(bad_fold, preds)
    bad_row = copy.deepcopy(rows)
    bad_row[0]["audit_measured"] = True
    bad_row[0]["delta_label"] = None
    with pytest.raises(S.SelectorError):
        S.rank_candidates(bad_row, preds)
    with pytest.raises(S.SelectorError):
        S.rank_candidates(rows, preds, skill_baselines={"bad": {"unknown": list(ONE_HOT_POS)}})
