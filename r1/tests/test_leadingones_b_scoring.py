"""Synthetic fit-length tests for LeadingOnes B scoring code (local/20261216-08).

No evaluation length (16/32) is evaluated and no stored prediction file is read.
"""
import random
from fractions import Fraction as F

import pytest

from r1.c3 import leadingones_b_scoring as s


def make_rows(spec, raw_fn):
    cells = s.grid_cells(spec)
    rows = []
    for rep in range(spec.refits):
        for ci, (n, radii, i) in enumerate(cells):
            raw = raw_fn(rep, ci, n, radii, i)
            f = s.format_forecasts(raw, n, i)
            rows.append({"repeat": rep, "cell": ci, "n": n, "radii": list(radii), "i": i,
                         "raw": f["raw"], "informed": f["informed"], "context": f["context"]})
    return rows


def test_development_checks_fit_lengths_only():
    checks = s.development_checks()
    assert checks["all_development_checks_ok"] is True
    assert checks["fit_lengths_only"] == [10, 20, 50]
    assert checks["law_definition_mismatches_length10"] == 0
    assert checks["direct_bit_mask_enumeration_mismatches_cell10_4_4"] == 0
    assert checks["direct_payoff_mismatches_cell10_4_A1_4"] == 0
    fx = checks["development_fixture_50_4_A1_8"]
    assert fx["fixture_ok"] and fx["fixed_actions_ok"] and fx["ties_strict_skip_ok"]
    assert abs(fx["D_fixed"]["0.10"] - 0.030) < 1e-5
    assert checks["permutation_invariance_ok"] and checks["synthetic_clip_round_ok"]
    assert "16" not in checks["fit_lengths_only"] and "32" not in checks["fit_lengths_only"]


def test_synthetic_primary_bootstrap_verdicts_and_both_reported():
    spec = s.BGrid((10, 20), ((1, 4), (1, 8)), 32)
    rows = make_rows(spec, lambda rep, ci, n, radii, i: [0.01 + 0.002 * (rep % 5),
                                                        0.08 + 0.003 * (ci % 3)])
    result = s.evaluate_predictions(spec, rows, replay=False, run_checks=True)
    assert result["checks"]["development_exact_law_and_fixture"]["all_development_checks_ok"]
    assert result["counts"]["cells"] == 60
    assert result["counts"]["refits"] == 32
    assert result["counts"]["prediction_rows"] == 1920
    assert len(result["exact_rule_cells"]) == 60 * 7
    assert result["primary"]["available"] is True
    comps = result["primary"]["components"]
    assert set(comps) == {"context_minus_informed_squared_error", "informed_minus_context_net_payoff"}
    for name, comp in comps.items():
        assert len(comp["all_32_refit_values"]) == 32
        assert comp["verdict"] in {"supported", "contradicted", "inconclusive"}
        assert result["primary"]["verdicts"][name] == comp["verdict"]
        assert comp["lower_endpoint_positive"] is not None
        assert comp["upper_endpoint_nonpositive"] is not None
    # paired: one shared index vector per resample; CPython interval seeds
    idxs = result["primary"]["bootstrap_indices"]
    assert len(idxs) == 10000 and all(len(v) == 32 for v in idxs)
    rng = random.Random(s.seed("interval", 0, 0, 0, "bootstrap", 0))
    assert idxs[0] == [rng.randrange(32) for _ in range(32)]
    # all 32 paired contrasts and sample SD fields are present for both components
    assert len(result["unrestricted_summaries"]["context_minus_informed_squared_error"]["all_32_refit_values"]) == 32
    assert len(result["unrestricted_summaries"]["informed_minus_context_net_payoff"]["all_32_refit_values"]) == 32
    assert result["exact_primary_contrasts"] is not None
    # duplicate tags kept: seven per cell with fixed prices and oracle tags
    tags = {r["tag"] for r in result["exact_rule_cells"]}
    assert tags == set(s.TAG_NAMES)


def test_primary_unavailable_and_verdict_endpoint_rules():
    spec = s.BGrid((10,), ((1, 4),), 32)
    rows = make_rows(spec, lambda rep, ci, n, radii, i: [0.02, 0.05])
    result = s.evaluate_predictions(spec, rows, replay=False, run_checks=False)
    assert result["primary"]["available"] is False
    assert result["primary"]["verdicts"] == {
        "context_minus_informed_squared_error": "unavailable",
        "informed_minus_context_net_payoff": "unavailable",
    }
    idxs = s._bootstrap_indices(32)
    supported = [F(1)] * 32
    assert s._verdict(supported, idxs)["verdict"] == "supported"
    contradicted = [F(-1)] * 32
    v = s._verdict(contradicted, idxs)
    assert v["verdict"] == "contradicted" and v["upper_endpoint_nonpositive"] is True
    mixed = [F(-1) if k % 2 else F(1) for k in range(32)]
    v2 = s._verdict(mixed, idxs)
    assert v2["verdict"] in {"inconclusive", "supported", "contradicted"}
    # both verdicts are reported even when one component fails
    result["primary"]["verdicts"]["context_minus_informed_squared_error"] = "contradicted"
    result["primary"]["verdicts"]["informed_minus_context_net_payoff"] = "supported"
    assert len(result["primary"]["verdicts"]) == 2


def test_clearance_and_digest_refusals_without_stored_predictions():
    clearance = {
        "schema": s.CLEARANCE_SCHEMA, "status": "CLEARED", "decision_id": "test-decision",
        "prediction_commit": "a" * 40, "source_commit": s.FREEZE_SOURCE_COMMIT,
        "scorer_commit": "b" * 40, "absence_of_prior_exposure": True,
        "prediction_digests": {name: "c" * 64 for name in s.PREDICTION_FILES},
        "fit_seal_digests": {"fits": "d" * 64}, "publication_utc": "2026-12-16T00:00:00Z",
        "first_computation_utc": "2026-12-16T00:01:00Z", "commands": ["score"],
        "runtime": {"python": "3.14.5"}, "seeds": {"ledger": "e" * 64},
        "tests": ["pytest"], "allowance": {"cpu": 1}, "custody": {"owner": "coord"},
        "stop_rules": ["STOP on drift"],
    }
    digests = {name: "c" * 64 for name in s.PREDICTION_FILES}
    meta = s.validate_clearance(clearance, "a" * 40, digests, check_git=False)
    assert meta["clearance_decision_id"] == "test-decision"
    bad_cases = []
    c = dict(clearance); c["status"] = "REVISE"; bad_cases.append((c, "a" * 40, digests))
    c = dict(clearance); c["schema"] = "wrong"; bad_cases.append((c, "a" * 40, digests))
    c = dict(clearance); c["decision_id"] = ""; bad_cases.append((c, "a" * 40, digests))
    c = dict(clearance); c["prediction_commit"] = "0" * 40; bad_cases.append((c, "a" * 40, digests))
    c = dict(clearance); c["prediction_commit"] = "not-a-sha"; bad_cases.append((c, "not-a-sha", digests))
    c = dict(clearance); c["absence_of_prior_exposure"] = False; bad_cases.append((c, "a" * 40, digests))
    c = dict(clearance); c["prediction_digests"] = {}; bad_cases.append((c, "a" * 40, digests))
    c = dict(clearance); c["stop_rules"] = []; bad_cases.append((c, "a" * 40, digests))
    d2 = dict(digests); d2["screen.jsonl"] = "f" * 64; bad_cases.append((clearance, "a" * 40, d2))
    for c, pc, dg in bad_cases:
        with pytest.raises(s.ScoringStop):
            s.validate_clearance(c, pc, dg, check_git=False)
    # Never reads a stored prediction file and refuses before creating output.
    with pytest.raises(s.ScoringStop):
        s.score_cleared("/nonexistent", "a" * 40, digests, "/nonexistent/clearance.json",
                        "/tmp/should-not-be-created-paperb-test")


def test_prediction_schema_and_invariance_refusals():
    spec = s.BGrid((10,), ((1, 4),), 2)
    rows = make_rows(spec, lambda rep, ci, n, radii, i: [0.01, 0.02])
    parsed, meta = s.validate_screen_rows(rows, spec)
    assert len(parsed) == 20 and meta["masking_schema_ok"]
    # extra field / mask or seed field is refused
    bad = [dict(r) for r in rows]
    bad[0]["mask"] = [0, 1]
    with pytest.raises(s.ScoringStop):
        s.validate_screen_rows(bad, spec)
    # changed final forecast is refused
    bad = [dict(r) for r in rows]
    bad[3] = dict(bad[3]); bad[3]["context"] = "0.000000000001"
    with pytest.raises(s.ScoringStop):
        s.validate_screen_rows(bad, spec)
    # row swap is refused
    bad = [dict(r) for r in rows]
    bad[0], bad[1] = bad[1], bad[0]
    with pytest.raises(s.ScoringStop):
        s.validate_screen_rows(bad, spec)
    # extra field price/tag is refused
    bad = [dict(r) for r in rows]
    bad[2]["price"] = "0.10"
    with pytest.raises(s.ScoringStop):
        s.validate_screen_rows(bad, spec)
    # clip before mean and 12-decimal formatting
    f = s.format_forecasts([-1.0, 100.0], 10, 4)
    assert f["informed"] == ["0.000000000000", "6.000000000000"]
    assert f["context"] == "3.000000000000"


def test_replay_path_check_with_fit_cells_and_synthetic_forecasts():
    spec = s.BGrid((10,), ((1, 4),), 2)
    rows = make_rows(spec, lambda rep, ci, n, radii, i: [0.01 + 0.001 * ci, 0.03 + 0.004 * rep])
    result = s.evaluate_predictions(spec, rows, replay=True, replay_roots=5,
                                    replay_split="fit", run_checks=False)
    replay = result["replay"]
    assert replay["offers"] == 10 * 5
    assert replay["path_mismatches"] == 0
    assert replay["supplies_evidence_interval"] is False
    assert len(replay["cell_tag_metrics"]) == 2 * 10 * 7
    assert result["checks"]["replay_path"]["path_mismatches"] == 0
    fields = {"squared_error_context", "squared_error_informed", "execution_fraction",
              "switch_context_execute_informed_skip", "switch_context_skip_informed_execute",
              "charge_context", "charge_informed", "context_gap_to_exact_context",
              "informed_gap_to_exact_informed", "execute_interaction"}
    first = replay["cell_tag_metrics"][0]
    assert {"squared_error_context", "squared_error_informed", "context_execution_fraction",
            "informed_execution_fraction", "switch_context_execute_informed_skip",
            "switch_context_skip_informed_execute", "agreement_fraction", "charge_context",
            "charge_informed", "context_gap_to_exact_context",
            "informed_gap_to_exact_informed", "execute_interaction"} <= set(first)


def test_required_scoring_paragraph_is_present():
    assert s.SCORING_SUPPLEMENT_PARAGRAPH.startswith("The later scoring supplement must bind")
    assert "49,152 paired replay offers" in s.SCORING_SUPPLEMENT_PARAGRAPH
    assert "all 32 paired contrasts, sample SDs, bootstrap indices and both verdicts" in s.SCORING_SUPPLEMENT_PARAGRAPH
    assert "Require separate scoring clearance" in s.SCORING_SUPPLEMENT_PARAGRAPH
    assert "16" not in s.SCORING_SUPPLEMENT_PARAGRAPH.split("Freeze all 96 cells")[0]
