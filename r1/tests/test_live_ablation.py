"""Synthetic-fixture tests for §4A live-policy controls (local/20261216-04)."""
from __future__ import annotations

import copy
import hashlib
import json
import math
from pathlib import Path

import numpy as np
import pytest

from r1.c3 import live_ablation as L

INERT = [1.0] + [0.0] * 11
POS = [0.0] * 12
POS[10] = 1.0


def _donor_row(pid, root, *, task="digits_mlp", rev="r1", dec="off", mode="append_only_summary",
               cls="local", remaining=5, vector=None):
    return {"proposal_id": pid, "root_id": root, "task": task, "proposer_revision": rev,
            "decoding": dec, "memory_mode": mode, "edit_class": cls,
            "remaining_workers": remaining, "vector": list(vector or POS)}


def _bank_rows():
    rows = []
    for parent in ("rootA", "rootB", "rootC"):
        for j in range(2):
            rows.append(_donor_row(f"{parent}-p{j}", parent))
    rows.append(_donor_row("rootW-1", "rootW", remaining=15))
    rows.append(_donor_row("rootS-1", "rootS", cls="structural"))
    return rows


def test_donor_bank_lookup_seed_cells_no_same_parent_and_empty_fail():
    bank = L.DonorBank(_bank_rows())
    recip = _donor_row("recipient", "rootA")
    got = bank.lookup(recip, start_id="start-1", request_index=0)
    assert got["parent_id"] != "rootA"
    assert got["parent_id"] in got["eligible_parents"] == ["rootB", "rootC"]
    assert got["donor_id"].startswith(got["parent_id"] + "-p")
    assert got["eligible_parent_count"] == 2
    assert got["cell"] == ("digits_mlp", "r1", "off", "append_only_summary", "local", "1-10")
    # deterministic seeded stream by start and request, independently reproducible
    seed = int.from_bytes(hashlib.sha256(b"paperb-a4-donor/v1|start-1|0").digest()[:8], "big")
    rng = np.random.Generator(np.random.PCG64(seed))
    u1, u2 = rng.random(2)
    assert got["draws"] == [float(u1), float(u2)]
    assert got["stream_seed"] == seed
    got2_same = bank.lookup(recip, start_id="start-1", request_index=0)
    assert got2_same["donor_id"] == got["donor_id"]
    assert bank.lookup(recip, start_id="start-1", request_index=1)["stream_seed"] != seed
    # policy-facing lookup returns only the supplied vector (no donor identity)
    vec = bank.supplied_vector(recip, start_id="start-1", request_index=0)
    assert isinstance(vec, np.ndarray) and vec.shape == (12,)
    assert np.allclose(vec, POS)
    # empty cell fails closed (e.g. structural cell has only one parent and it is the recipient)
    with pytest.raises(L.A4Error):
        bank.lookup(_donor_row("r", "rootS", cls="structural"), start_id="s", request_index=0)
    with pytest.raises(L.A4Error):
        bank.supplied_vector(_donor_row("r", "rootS", cls="structural"), start_id="s", request_index=0)
    # no outcome/decision fields in the donor interface
    bad = _donor_row("bad", "rootB")
    bad["delta_label"] = 0.5
    with pytest.raises(L.A4Error):
        L.DonorBank([bad])
    bad2 = _donor_row("bad2", "rootB")
    bad2["audit"] = {"values": [1]}
    with pytest.raises(L.A4Error):
        L.DonorBank([bad2])
    # cell-key boundaries and collapse
    assert L.worker_half(1) == "1-10" and L.worker_half(10) == "1-10"
    assert L.worker_half(11) == "11-20" and L.worker_half(20) == "11-20"
    for bad_n in (0, 21, True, 1.5):
        with pytest.raises(L.A4Error):
            L.worker_half(bad_n)
    collapsed = L.DonorBank(_bank_rows(), collapse_worker_half=True)
    got_c = collapsed.lookup(_donor_row("r", "rootA", remaining=15), start_id="s", request_index=0)
    assert got_c["cell"][-1] == "all"
    assert got_c["eligible_parent_count"] == 3  # rootW now joins the collapsed cell


def test_donor_bank_parent_uniform_then_row_uniform_and_support_report():
    # one parent per row imbalance test: choose over requests and verify both parents occur
    rows = [_donor_row(f"a{i}", "rootA") for i in range(3)] + [_donor_row("b0", "rootB")]
    bank = L.DonorBank(rows)
    recip = _donor_row("r", "rootZ")
    # canonical parent order B then A? sorted parents ['rootA','rootB']; check both appear across seeds
    seen = {bank.lookup(recip, start_id=f"s{i}", request_index=0)["parent_id"] for i in range(60)}
    assert seen == {"rootA", "rootB"}
    # support: three parents in a cell pass min_parents=2; two parents fail held-out from one cell
    report = bank.support_report(min_parents=2)
    assert report["ok"] is False
    rows3 = [_donor_row(f"{p}-1", p) for p in ("rootA", "rootB", "rootC")]
    report3 = L.DonorBank(rows3).support_report(min_parents=2,
                                                live_cells=[_donor_row("x", "rootX")])
    assert report3["ok"] is True and report3["min_remaining_parents"] == 2
    # reachable live cell with no donors fails
    report_bad = L.DonorBank(rows3).support_report(min_parents=2,
                                                   live_cells=[_donor_row("x", "rootX", task="other")])
    assert report_bad["ok"] is False
    # collapse halves changes the cell (different remaining value joins)
    rows_half = [_donor_row("a1", "rootA", remaining=5), _donor_row("b1", "rootB", remaining=15)]
    assert L.DonorBank(rows_half).lookup(_donor_row("r", "rootZ", remaining=15),
                                         start_id="s", request_index=0)["eligible_parent_count"] == 1
    assert L.DonorBank(rows_half, collapse_worker_half=True).lookup(
        _donor_row("r", "rootZ", remaining=15), start_id="s", request_index=0)["eligible_parent_count"] == 2


def _x_rows(n, *, missing_masked_at=None):
    rows = []
    for i in range(n):
        task = L.A4_TASKS[i % len(L.A4_TASKS)]
        prev_keeps = i % 5
        target = [0.0] * 12
        target[i % 12] = 1.0
        row = {
            "proposal_id": f"p{i:04d}", "task": task, "root_id": f"root{i % 29}",
            "mode": "append_only_summary" if i % 2 == 0 else "none",
            "remaining_worker_credits": 1 + (i % 20), "manager_calls": 1 + (i % 40),
            "incumbent_metric": 0.5 + 0.001 * i,
            "recorded_gain_sigma": ((i % 17) - 8) / 10.0,
            "previous_keeps": prev_keeps,
            "trials_since_last_keep": None if prev_keeps == 0 else 1 + (i % 7),
            "recent_increments_sigma": [0.1 * k for k in range(1, (i % 4) + 1)] if i % 4 else [],
            "history_length": i % 17,
            "masked_dropped_lines": (i % 5) if (missing_masked_at is None or i != missing_masked_at) else None,
            "dropped_history_lines": 999,  # actual count must never be used as X
            "target": target,
        }
        rows.append(row)
    return rows


def _dev_row(pid="dev0", task="digits_mlp", mode="append_only_summary"):
    return {
        "proposal_id": pid, "task": task, "root_id": "devroot", "mode": mode,
        "remaining_worker_credits": 7, "manager_calls": 12, "incumbent_metric": 0.93,
        "recorded_gain_sigma": 1.2, "previous_keeps": 2, "trials_since_last_keep": 4,
        "recent_increments_sigma": [0.4, -0.2], "history_length": 15,
        "masked_dropped_lines": 3, "dropped_history_lines": 3,
    }


def test_context_model_requires_757_mode_choice_and_never_uses_actual_dropped():
    train = _x_rows(757)
    dev = _dev_row()
    assert L.choose_x_mode(train, [dev])["mode"] == "full"
    assert "masked_dropped_lines" in L.choose_x_mode(train, [dev])["features"]
    with pytest.raises(L.A4Error):
        L.ContextModel().fit(train[:756], mode="auto")
    # full X uses complete masked count; missing masked count in an eligible row chooses reduced
    dev_missing = _dev_row("dev_missing")
    dev_missing["masked_dropped_lines"] = None
    choice = L.choose_x_mode(train, [dev_missing])
    assert choice["mode"] == "reduced" and choice["missing_count"] == 1
    assert "masked_dropped_lines" not in choice["features"]
    model = L.ContextModel().fit(train, mode="auto", eligible_rows=[dev_missing])
    assert model.mode == "reduced"
    assert "masked_dropped_lines" not in model.feature_names
    pred = model.predict([dev])[0]
    assert pred.shape == (12,) and math.isclose(float(pred.sum()), 1.0, abs_tol=1e-12)
    assert np.all(pred >= 0)
    # changing the ACTUAL dropped count never changes features or predictions (full or reduced)
    dev2 = copy.deepcopy(dev)
    dev2["dropped_history_lines"] = 12345
    assert np.allclose(model.features([dev]), model.features([dev2]))
    assert np.allclose(model.predict([dev])[0], model.predict([dev2])[0])
    full = L.ContextModel().fit(train, mode="full")
    assert "masked_dropped_lines" in full.feature_names
    assert np.allclose(full.features([dev]), full.features([dev2]))
    # in reduced mode mutating masked_dropped_lines also has no effect; full mode uses it
    dev_mask = copy.deepcopy(dev)
    dev_mask["masked_dropped_lines"] = 7
    assert np.allclose(model.features([dev]), model.features([dev_mask]))
    assert not np.allclose(full.features([dev]), full.features([dev_mask]))
    # edit invariance: changing current edit/outcome metadata changes nothing
    dev_edit = copy.deepcopy(dev)
    dev_edit.update({"edit": {"symbol": "ALPHA", "old": "1e-4", "new": "1e-5"},
                     "key": "ALPHA", "edit_class": "structural", "candidate_hash": "deadbeef",
                     "forecast": [0.0] * 11 + [1.0], "audit": {"delta": 9.9},
                     "delta_label": 0.7, "decision": "kept", "proposal": "changed edit",
                     "structural": True, "active_key": False})
    for m in (model, full):
        assert np.allclose(m.features([dev]), m.features([dev_edit]))
        assert np.allclose(m.predict([dev])[0], m.predict([dev_edit])[0])
    # missing required provenance / unknown task fails closed
    bad = copy.deepcopy(dev)
    del bad["manager_calls"]
    with pytest.raises(L.A4Error):
        model.predict([bad])
    with pytest.raises(L.A4Error):
        model.predict([{**dev, "task": "unknown_task"}])
    # known target truth: constant training targets give that distribution everywhere
    for r in train:
        r["target"] = [0.25, 0.25, 0.25, 0.25] + [0.0] * 8
    const_model = L.ContextModel().fit(train, mode="full")
    assert np.allclose(const_model.predict([dev])[0], [0.25] * 4 + [0.0] * 8)


def test_shared_rule_layer_only_supplied_vector_differs():
    rows = [
        {"proposal_id": "e1", "sigma_node": 1.0, "sigma_cmp": 1.0, "delta_hat": 1.0,
         "noop": False, "duplicate": False},
        {"proposal_id": "e2", "sigma_node": 1.0, "sigma_cmp": 1.0, "delta_hat": 1.0,
         "noop": True, "duplicate": False},
        {"proposal_id": "e3", "sigma_node": 1.0, "sigma_cmp": 1.0, "delta_hat": 1.0,
         "noop": False, "duplicate": True},
    ]
    layer = L.SharedRuleLayer()
    f_out = layer.decide(rows, {"e1": POS, "e2": POS, "e3": POS})
    m_out = layer.decide(rows, {"e1": POS, "e2": POS, "e3": POS})
    assert f_out == m_out  # same layer and same vector -> identical decisions (F/M/X paths)
    assert [r["action"] for r in f_out] == ["run_keep", "skip", "skip"]
    # planted vector: only e1 vector changes, other rows unchanged -> only e1 action changes
    s_out = layer.decide(rows, {"e1": INERT, "e2": POS, "e3": POS})
    assert s_out[0]["action"] == "skip" and f_out[0]["action"] == "run_keep"
    assert s_out[1:] == f_out[1:]
    # no-op and duplicate are skipped even with a strong vector
    assert layer.decide(rows, {"e1": INERT, "e2": POS, "e3": POS})[1]["action"] == "skip"
    assert layer.decide(rows, {"e1": INERT, "e2": INERT, "e3": POS})[2]["action"] == "skip"
    # malformed vectors / missing noise fail closed
    with pytest.raises(L.A4Error):
        layer.decide(rows, {"e1": [0.0] * 12, "e2": POS, "e3": POS})
    bad_rows = [dict(r) for r in rows]
    bad_rows[0]["sigma_node"] = -1.0
    with pytest.raises(L.A4Error):
        layer.decide(bad_rows, {"e1": POS, "e2": POS, "e3": POS})


def _ledger_record(donor_id="rootB-p0"):
    return {
        "prefix_sha256": hashlib.sha256(b"prefix").hexdigest(),
        "proposal_sha256": hashlib.sha256(b"proposal").hexdigest(),
        "charges": {"runs": 2, "calls": 3}, "matching_cell": ["digits_mlp", "r1", "off", "none", "local", "1-10"],
        "donor_id": donor_id, "draw_indices": [0.1, 0.2],
        "original_vector_sha256": "a" * 64, "supplied_vector_sha256": "b" * 64,
        "model_pin": {"checkpoint": "868413fa"}, "calibration_pin": {"temperature": 1.0392511862253513},
        "noise": {"sigma_node": 0.1, "sigma_cmp": 0.05}, "thresholds": {"price": 0.1},
        "randomization": {"arm_order": ["F", "M", "X", "L"]},
    }


def test_append_only_forecast_ledger_sealed_before_action_and_policy_blind(tmp_path):
    path = tmp_path / "forecast.jsonl"
    ledger = L.ForecastLedger(path)
    h1 = ledger.seal(_ledger_record())
    assert len(h1) == 64 and ledger.count == 1
    before = path.read_bytes()
    h2 = ledger.seal({**_ledger_record(donor_id="rootC-p1"), "draw_indices": [0.8, 0.9]})
    after = path.read_bytes()
    assert after.startswith(before) and len(after) > len(before)
    assert ledger.count == 2
    ledger2 = L.ForecastLedger(path)  # reopen recovers chain, append-only
    assert ledger2.count == 2 and ledger2.verify()["entries"] == 2
    # required fields and no outcome/decision/audit fields before action
    with pytest.raises(L.A4Error):
        ledger2.seal({k: v for k, v in _ledger_record().items() if k != "donor_id"})
    for key in ("delta_label", "audit", "outcome", "decision", "keep", "execute", "label", "gain"):
        bad = {**_ledger_record(), key: 1}
        with pytest.raises(L.A4Error):
            ledger2.seal(bad)
    # policy-facing seal returns only the supplied vector; donor identity stays in audit ledger
    sealed = L.seal_supplied_forecast(
        ledger2, prefix="pre", proposal="prop", charges={"runs": 1},
        matching_cell=["digits_mlp", "r1", "off", "none", "local", "1-10"],
        donor={"donor_id": "rootB-p0", "draws": [0.1, 0.2]},
        original_vector=POS, supplied_vector=INERT,
        model_pin={"checkpoint": "x"}, calibration_pin={"temperature": 1.0},
        noise={"sigma_node": 1.0}, thresholds={"price": 0.1},
        randomization={"arm_order": ["F", "M"]})
    assert sealed == INERT
    audit_records = ledger2.records_for_audit()
    assert len(audit_records) == 3
    assert audit_records[-1]["record"]["donor_id"] == "rootB-p0"
    assert "donor_id" not in sealed
    # tamper detection
    raw = path.read_bytes()
    tampered = raw.replace(b'"donor_id":"rootB-p0"', b'"donor_id":"rootC-p1"', 1)
    path.write_bytes(tampered)
    with pytest.raises(L.A4Error):
        L.ForecastLedger(path)
    # partial trailing line fails closed
    path.write_bytes(raw + b'{"seq": 3')
    with pytest.raises(L.A4Error):
        L.ForecastLedger(path)


def test_task_equal_mean_and_welch_satterthwaite_known_truth():
    values = {
        "t0": [1.0, 2.0, 3.0], "t1": [2.0, 4.0, 6.0], "t2": [0.0, 0.0, 0.0],
        "t3": [1.0, 1.0, 1.0], "t4": [5.0, 3.0, 4.0], "t5": [2.0, 2.0, 5.0],
        "t6": [10.0, 12.0, 14.0],
    }
    te = L.task_equal_mean(values, expected_tasks=list(values))
    task_means = [float(np.mean(values[t])) for t in sorted(values)]
    assert te["estimate"] == pytest.approx(float(np.mean(task_means)))
    with pytest.raises(L.A4Error):
        L.task_equal_mean(values, expected_tasks=list(values) + ["missing"])
    w = L.welch_satterthwaite(values, expected_tasks=list(values))
    # manual Welch-Satterthwaite formula
    J = len(values)
    vs = []
    for t in sorted(values):
        a = np.array(values[t], float)
        vs.append(float(a.std(ddof=1) ** 2 / len(a)))
    vs = np.array(vs)
    se = math.sqrt(float(vs.sum())) / J
    df = float(vs.sum() ** 2 / np.sum(vs ** 2 / 2.0))
    from scipy import stats
    tcrit = float(stats.t.ppf(0.975, df))
    assert w["estimate"] == pytest.approx(float(np.mean(task_means)))
    assert w["se"] == pytest.approx(se)
    assert w["df"] == pytest.approx(df)
    assert w["ci95"][0] == pytest.approx(w["estimate"] - tcrit * se)
    assert w["ci95"][1] == pytest.approx(w["estimate"] + tcrit * se)
    assert w["degenerate"] is False
    # degenerate variance / short task flagged, no interval
    deg1 = L.welch_satterthwaite({"t0": [1.0], "t1": [2.0], "t2": [3.0]})
    assert deg1["degenerate"] is True and deg1["ci95"] is None and deg1["flags"]
    deg0 = L.welch_satterthwaite({"t0": [1.0, 1.0], "t1": [2.0, 2.0], "t2": [3.0, 3.0]})
    assert deg0["degenerate"] is True and deg0["ci95"] is None
    with pytest.raises(L.A4Error):
        L.task_equal_mean({"t": []})
    with pytest.raises(L.A4Error):
        L.welch_satterthwaite({"t": [1.0, float("nan")]})


def test_paired_start_bootstrap_preserves_pairing_and_known_truth():
    # same starts for all arms; arm A = arm B + 2 exactly -> every resample gives 2
    arm_values = {"A": {"t0": {"s1": 3.0, "s2": 5.0}, "t1": {"s1": 1.0, "s2": 4.0}},
                  "B": {"t0": {"s1": 1.0, "s2": 3.0}, "t1": {"s1": -1.0, "s2": 2.0}},
                  "C": {"t0": {"s1": 2.0, "s2": 2.0}, "t1": {"s1": 0.0, "s2": 0.0}}}
    out = L.paired_start_bootstrap(arm_values, [("A", "B"), ("A", "C")], draws=200, seed=17)
    assert out["contrasts"]["A-B"]["estimate"] == pytest.approx(2.0)
    assert out["contrasts"]["A-B"]["ci95"] == [pytest.approx(2.0), pytest.approx(2.0)]
    # point estimate equals task-equal mean of paired start differences
    diffs = {t: [arm_values["A"][t][s] - arm_values["C"][t][s] for s in sorted(arm_values["A"][t])]
             for t in arm_values["A"]}
    assert out["contrasts"]["A-C"]["estimate"] == pytest.approx(L.task_equal_mean(diffs)["estimate"])
    assert out["contrasts"]["A-C"]["ci95"][0] <= out["contrasts"]["A-C"]["estimate"] <= out["contrasts"]["A-C"]["ci95"][1]
    # deterministic seed
    out2 = L.paired_start_bootstrap(arm_values, [("A", "B")], draws=200, seed=17)
    assert out["contrasts"]["A-B"] == out2["contrasts"]["A-B"]
    # misaligned starts or missing task fail closed (paired arms are never separated)
    bad = copy.deepcopy(arm_values)
    bad["B"]["t0"]["s3"] = 1.0
    with pytest.raises(L.A4Error):
        L.paired_start_bootstrap(bad, [("A", "B")])
    with pytest.raises(L.A4Error):
        L.paired_start_bootstrap(arm_values, [("A", "Z")])


def test_g2_ladder_constants_and_strict_keep():
    g2 = L.load_g2_ladder()
    assert tuple(g2[t]["c"] for t in L.A4_TASKS) == L.G2_C_EXPECTED
    assert all(math.isfinite(g2[t]["eta"]) for t in L.A4_TASKS)
    assert L.ladder_keep(0.01, 0.0, 1.0) is True
    assert L.ladder_keep(0.0, 0.0, 1.0) is False  # strict H > c*sigma_node
    assert L.ladder_keep(-0.01, 0.0, 1.0) is False
    policy = L.LadderPolicy(g2)
    rows = [
        {"proposal_id": "e1", "root_id": "r1", "task": "digits_mlp", "delta_hat": -0.5, "sigma_node": 0.1},
        {"proposal_id": "e2", "root_id": "r1", "task": "digits_mlp", "delta_hat": -0.2, "sigma_node": 0.1},
        {"proposal_id": "e3", "root_id": "r1", "task": "digits_mlp", "delta_hat": -0.5, "sigma_node": 0.1},
    ]
    acts = policy.decide(rows)
    assert [a["action"] for a in acts] == ["run_keep", "run_discard", "run_discard"]
    with pytest.raises(L.A4Error):
        L.load_g2_ladder(expected_sha256="0" * 64)
    with pytest.raises(L.A4Error):
        L.ladder_keep(float("nan"), 0.0, 1.0)
    with pytest.raises(L.A4Error):
        L.ladder_keep(0.1, 0.01, 1.0)  # off the declared 121-point grid
