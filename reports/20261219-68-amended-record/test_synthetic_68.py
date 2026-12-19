#!/usr/bin/env python3
"""Synthetic-only tests for compute/20261219-68 addendum 4 analysis code.

No real L1 row, outcome, label, increment or prediction value is read; all rows
are generated here.  Run: python3 -B test_synthetic_68.py
"""
from __future__ import annotations
import json
import math
import os
import time

from phase_prior_analysis import (
    AnalysisStop, ORIGINAL_CAP, PRICE_UNITS, BOOTSTRAP_SEED, BOOTSTRAP_DRAWS,
    validate_dist12, mix_dist, runs_from_budget_frac_left, phase_of_runs, row_phase,
    rps, prob_positive, frozen_action, actions_for_rows, aggregate_task_equal,
    bootstrap_root_paired, reliability_table, decision_metrics, directional_changes,
    select_constant_w, calibration_and_rps, analyze,
)
from projection_checks import (
    edit_key, projection_keys, check_join_counts, check_phase_feature_conversion,
    missingness_report,
)


def assert_raises(fn, exc=AnalysisStop):
    try:
        fn()
    except exc:
        return True
    raise AssertionError("expected stop not raised")


def dist(seedval, hot=0, w=1.0):
    v = [0.0] * 12
    v[hot] = 1.0
    return v


def make_rows():
    # 2 tasks, 2 roots per task, rows spanning all phases; synthetic only.
    rows = []
    tasks = ["task_a", "task_b"]
    for ti, task in enumerate(tasks):
        for ri in range(2):
            root = f"{task}__s{100 + ri}"
            for k in [0, 2, 6, 10, 14, 18, 20]:
                b = k
                for rep in range(2):
                    rows.append({
                        "task": task, "root_id": root, "fold": ri % 3,
                        "proposal_id": f"syn:{task}:{root}:t{b:03d}:{rep}",
                        "edit_key": f"edit_{ti}_{ri}_{b}_{rep}",
                        "soft": dist(0, 1 + (k % 11)) if (k + rep) % 3 else None,
                        "delta_label": (0.02 * ((k + rep) % 5 - 2)) if (k + rep) % 3 else None,
                        "audit_measured": bool((k + rep) % 3),
                        "sigma_node": 0.1, "sigma_cmp": 0.1,
                        "delta_hat": 0.01 * ((k + rep) % 4 - 1),
                        "noop": rep == 0 and k == 0, "duplicate": rep == 1 and k == 0,
                        "features": {"budget_frac_left": 1.0 - k / 20.0,
                                     "budget_index": b + 1,
                                     "keeps_so_far": min(k, 3),
                                     "recorded_gain_z": 0.0 if k == 0 else 0.1 * k},
                    })
    return rows


def main():
    t0 = time.process_time()
    checks = []

    def check(name, ok):
        checks.append({"name": name, "ok": bool(ok)})
        if not ok:
            raise AssertionError(name)

    # distributions / mixture
    check("dist_sum_one", abs(sum(validate_dist12([1.0 / 12] * 12)) - 1.0) < 1e-12)
    assert_raises(lambda: validate_dist12([0.0] * 11 + [2.0]))
    assert_raises(lambda: mix_dist(1.2, [1.0] + [0.0] * 11, [1.0] + [0.0] * 11))
    m = mix_dist(0.25, [1.0] + [0.0] * 11, [0.0, 1.0] + [0.0] * 10)
    check("mix_weights", abs(m[0] - 0.25) < 1e-12 and abs(m[1] - 0.75) < 1e-12)

    # budget_frac_left conversion and phase boundaries (exact)
    for k in range(21):
        f = 1.0 - k / 20.0
        kk, u = runs_from_budget_frac_left(f, budget_index=k + 1)
        check(f"budget_conv_{k}", kk == k and abs(u - k / 20.0) < 1e-12)
    assert_raises(lambda: runs_from_budget_frac_left(0.123))
    assert_raises(lambda: runs_from_budget_frac_left(1.0 - 3 / 20.0, budget_index=3))
    assert_raises(lambda: runs_from_budget_frac_left(float("nan")))
    expected_thirds = {0: "early", 6: "early", 7: "middle", 13: "middle", 14: "late", 20: "late"}
    expected_quarters = {0: "early", 4: "early", 5: "middle", 14: "middle", 15: "late", 20: "late"}
    for k, ph in expected_thirds.items():
        check(f"thirds_{k}", phase_of_runs(k, "thirds") == ph)
    for k, ph in expected_quarters.items():
        check(f"quarters_{k}", phase_of_runs(k, "quarters") == ph)
    check("boundary_later_thirds_7", phase_of_runs(7, "thirds") == "middle")
    check("boundary_later_thirds_14", phase_of_runs(14, "thirds") == "late")
    check("boundary_later_quarters_5", phase_of_runs(5, "quarters") == "middle")
    check("boundary_later_quarters_15", phase_of_runs(15, "quarters") == "late")

    # RPS exact formulas
    p = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0]
    check("rps_identical_zero", abs(rps(p, p)) < 1e-15)
    check("rps_positive_prob", abs(prob_positive(p) - 1.0) < 1e-12)
    check("rps_range", 0.0 <= rps([1 / 12] * 12, p) <= 1.0)

    # frozen action layer
    row = {"proposal_id": "syn:r", "sigma_node": 0.1, "sigma_cmp": 0.1, "delta_hat": 0.2,
           "noop": False, "duplicate": False}
    a = frozen_action(row, p)
    check("frozen_action_keys", set(a) >= {"action", "execute", "keep", "pi", "mu", "tau", "t_star", "V_star", "g"})
    check("frozen_action_valid", a["action"] in ("skip", "run_discard", "run_keep"))
    row_n = dict(row, noop=True)
    check("frozen_noop_skip", frozen_action(row_n, p)["action"] == "skip")
    row_d = dict(row, duplicate=True)
    check("frozen_dup_skip", frozen_action(row_d, p)["action"] == "skip")
    assert_raises(lambda: frozen_action(dict(row, sigma_node=0.0), p))
    check("frozen_actions_list", len(actions_for_rows([row, row_n], [p, p])) == 2)

    # aggregation, bootstrap, calibration, decisions, directions
    rows = make_rows()
    preds = {}
    for i, r in enumerate(rows):
        prior = r["soft"] if r["soft"] is not None else [1.0] + [0.0] * 11
        preds.setdefault("prior", []).append(list(prior))
        hist = [1.0] + [0.0] * 11
        preds.setdefault("history", []).append(hist)
    vals = [float(i % 3) for i in range(len(rows))]
    overall, detail = aggregate_task_equal(rows, vals)
    check("aggregate_tasks_equal", abs(overall - sum(detail["task_means"].values()) / 2) < 1e-12)
    check("aggregate_counts", detail["roots_scored"] == 4 and detail["tasks_scored"] == 2)
    boot = bootstrap_root_paired(rows, {"a": vals, "history": [0.0] * len(rows)}, baseline="history", draws=50, seed=7)
    check("bootstrap_fields", boot["draws"] == 50 and boot["seed"] == 7 and len(boot["methods"]["a"]["ci95_linear_percentile"]) == 2)
    boot2 = bootstrap_root_paired(rows, {"a": vals, "history": [0.0] * len(rows)}, baseline="history", draws=50, seed=7)
    check("bootstrap_deterministic", boot == boot2)
    rel = reliability_table([0.1, 0.9], [0.0, 1.0], bands=10)
    check("reliability_ece", rel["n"] == 2 and len(rel["bands"]) == 10)
    actions = actions_for_rows(rows, preds["prior"])
    dm = decision_metrics(rows, actions)
    check("decision_identity",
          abs(dm["metrics"]["U_z"]["sum"]
              - (dm["metrics"]["B_z"]["sum"] - dm["metrics"]["H_z"]["sum"] - dm["metrics"]["C_z"]["sum"])) < 1e-9)
    check("decision_counts", dm["counts"]["eligible_rows"] + dm["counts"]["missing_increment_rows"] == len(rows))
    ch = directional_changes(actions, actions_for_rows(rows, preds["history"]))
    check("directional_counts", ch["agreements"] + ch["switches"] == len(rows))
    cal = calibration_and_rps(rows, preds["prior"])
    check("calibration_fields", "positive_calibration" in cal and "no_effect_calibration" in cal)

    # constant-w selection: prior equals soft -> w=1; equal forecasts -> tie w=0
    tun = [r for r in rows if r["soft"] is not None]
    tp = [r["soft"] for r in tun]
    th = [[1.0] + [0.0] * 11 for _ in tun]
    sel = select_constant_w(tun, tp, th)
    check("select_w_prior_perfect", sel["chosen_w"] == 1.0)
    sel_tie = select_constant_w(tun, tp, tp)
    check("select_w_tie_smallest", sel_tie["chosen_w"] == 0.0 and len(sel_tie["tied_w"]) > 1)

    # full analyze on synthetic rows with tuning split = task_a roots
    tuning = {(r["task"], r["root_id"]) for r in rows if r["task"] == "task_a"}
    out = analyze(rows, preds, tuning_root_keys=tuning)
    check("analyze_schema", out["schema"] == "paperb_phase_prior_analysis/v1")
    check("analyze_phases", set(out["phase_coverage"]["thirds"]) == {"early", "middle", "late"})
    check("analyze_forecasts", "mixed_constant" in out["forecasts"] and "mixed_decay" in out["forecasts"])
    check("analyze_w", out["w_selection"]["tuning_root_keys"] if False else out["w_selection"]["chosen_w"] in [i / 20 for i in range(21)])
    check("analyze_compare", "bootstrap_all" in out["comparisons"]["thirds"] and
          "overlapping_root_sensitivity" in out["comparisons"]["thirds"])
    schema_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs_schema.json")
    schema_doc = json.loads(open(schema_path).read())
    check("outputs_schema_required", all(k in out for k in schema_doc["required"]) and
          schema_doc["properties"]["schema"]["const"] == out["schema"])
    check("outputs_phase_fields",
          all(k in out["forecasts"]["prior"]["thirds"]["early"]
              for k in schema_doc["$defs"]["phase_result"]["required"])
          and all(k in out["forecasts"]["prior"]["thirds"]["early"]["decisions"]["metrics"]
                  for k in schema_doc["$defs"]["phase_result"]["properties"]["decisions"]
                  ["properties"]["metrics"]["required"]))

    # projection keys / joins / feature conversion / missingness
    folds_roots = []
    for f in range(3):
        for t in range(8):
            for j in range(3):
                folds_roots.append({"root_id": f"t{t}__syn_s{f}_{j}", "task": f"t{t}", "fold": f,
                                    "seed": f * 100 + j, "p3_split": "dev"})
    folds_doc = {"schema": "paperb_grouped_dev_audit/v1", "fold_count": 3, "roots": folds_roots,
                 "folds": [], "rule": "synthetic", "split_file_sha256": "0" * 64}
    folds_by_root = {r["root_id"]: r for r in folds_roots}
    e1 = edit_key("t0", "Edit: a: b: 1 -> 2")
    e2 = edit_key("t0", "Edit: a: b: 1 -> 2")
    check("edit_key_deterministic", e1 == e2 and len(e1) == 64)
    keys = projection_keys({"proposal_id": "syn:t0:t0__syn_s0_0:t001", "task": "t0",
                            "root_id": "t0__syn_s0_0", "prompt": {"canonical_edit_text": "Edit: a: b: 1 -> 2"}},
                           folds_by_root)
    check("projection_keys", keys["task_key"] == "t0" and keys["fold_key"] == 0 and
          keys["root_key"] == "t0__syn_s0_0" and keys["descendant_key"].endswith(":t001"))
    # synthetic full-count join fixture (all rows generated, no real data)
    rows2 = []
    counts = {0: (1692, 733), 1: (1676, 693), 2: (1687, 715)}
    for f in range(3):
        roots = [r for r in folds_roots if r["fold"] == f]
        n_rows, n_soft = counts[f]
        for i in range(n_rows):
            r = roots[i % len(roots)]
            rows2.append({"proposal_id": f"syn:{f}:{i}", "task": r["task"], "root_id": r["root_id"],
                          "fold": f, "soft": ([1.0] + [0.0] * 11) if i < n_soft else None,
                          "audit_measured": i < n_soft, "delta_label": 0.01 if i < n_soft else None,
                          "edit_key": f"e{f}_{i}"})
    jc = check_join_counts(rows2, folds_doc)
    check("join_counts", jc["rows"] == 5055 and jc["soft_rows"] == 2141 and
          jc["roots"] == 72 and jc["tasks"] == 8 and jc["unique_descendant_keys"] == 5055)
    bad = rows2[:-1]
    assert_raises(lambda: check_join_counts(bad, folds_doc))
    # phase conversion test fixture: strictly increasing trials and runs 0..20
    crows = []
    for b in range(1, 22):
        k = min(20, max(0, b - 1))
        crows.append({"proposal_id": f"syn:t{b}", "task": "t0", "root_id": "r", "source": "sweep2",
                      "memory_mode": "none", "features": {"budget_frac_left": 1.0 - k / 20.0,
                                                          "budget_index": b}})
    pc = check_phase_feature_conversion(crows)
    check("phase_conversion", pc["rows_checked"] == 21 and pc["violations"] == 0)
    assert_raises(lambda: check_phase_feature_conversion([dict(crows[0], features={"budget_frac_left": 0.123, "budget_index": 1})]))
    mr = missingness_report(rows)
    check("missingness", "field_missing_counts" in mr and "unsupported_reasons" in mr)

    result = {
        "task": "compute/20261219-68 addendum 4",
        "test_scope": "synthetic rows only; no real outcomes, labels, increments or predictions read",
        "checks_total": len(checks),
        "checks_failed": sum(1 for c in checks if not c["ok"]),
        "checks": checks,
        "cpu_seconds": time.process_time() - t0,
        "bootstrap_prefix_check": {"draws": BOOTSTRAP_DRAWS, "seed": BOOTSTRAP_SEED, "price": PRICE_UNITS, "cap": ORIGINAL_CAP},
    }
    outpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "synthetic_test_result.json")
    with open(outpath, "w") as fh:
        json.dump(result, fh, indent=1)
    print(json.dumps({"checks_total": result["checks_total"], "checks_failed": result["checks_failed"],
                      "cpu_seconds": result["cpu_seconds"]}, indent=1))


if __name__ == "__main__":
    main()
