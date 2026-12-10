"""Synthetic, label-free unit tests for the P1/P2 theory diagnostics.

No real label row, proposal table, root ledger, sealed path, test instance or
evaluation value is opened.  The integration fixture below is fabricated in
memory and uses only the public P3 instance assignment.
"""
from __future__ import annotations

import copy
import hashlib
import json
from collections import Counter
from pathlib import Path

import numpy as np
import pytest

from r1.c3 import p3_split, release, theory_diagnostics as TD


NODE = "digits_mlp"
MODE = "none"
SOURCE = "c3_synthetic_none"
INSTANCE = "digits_mlp__s134"
SIGMA = 0.5


def _edit(symbol="LR", new="0.2"):
    return {"path": "train.py", "symbol": symbol, "old": "0.1", "new": new, "type": "python_constant"}


def _raw(instance, mode, budget, *, edit=None, metric=0.6, best=0.5, delta=0.1, decision="discarded"):
    return {
        "campaign_id": instance,
        "node_id": instance.rsplit("__s", 1)[0],
        "memory_mode": mode,
        "budget_index": budget,
        "current_best_before": best,
        "delta_vs_best": delta,
        "decision": decision,
        "execution_status": "success",
        "parsed_metrics": {"val_score": metric},
        "extra": {"manager": {"structured_edit": edit}} if edit is not None else {},
    }


def _table_row(instance, mode, budget, *, edit=None, delta=0.1, incumbent="inc-a", candidate="cand-b", source=None):
    edit = edit or _edit()
    return {
        "proposal_id": f"{source or ('c3_synthetic_' + mode)}:{instance}:t{budget:03d}",
        "instance": instance,
        "instance_seed": int(instance.rsplit("__s", 1)[1]),
        "node": instance.rsplit("__s", 1)[0],
        "source": source or ("c3_synthetic_" + mode),
        "memory_mode": mode,
        "budget_index": budget,
        "sigma_node": SIGMA,
        "edit": edit,
        "delta_hat": delta,
        "candidate_hash": candidate,
        "incumbent_hash": incumbent,
    }


def _label(row, *, delta_label=0.12, sigma=SIGMA):
    return {
        "proposal_id": row["proposal_id"],
        "node": row["node"],
        "label_kind": "audit",
        "seeds": [7001, 7002, 7003, 7004, 7005],
        "delta_label": delta_label,
        "se_label": 0.01,
        "soft_parameters": {"sigma_node": sigma, "k_label": 5, "inert": False},
    }


def _assignment(instances=None):
    instances = instances or [INSTANCE]
    return {i: {"node": i.rsplit("__s", 1)[0], "split": "train"} for i in instances}


def _preflight(table_rows, campaigns, *, chronology="raw_ledger", assignment=None, instance=INSTANCE):
    return TD.SourcePreflight(
        source="synthetic",
        report={},
        assignment=assignment or _assignment([instance]),
        index={},
        table_rows=table_rows,
        campaigns=campaigns,
        chronology=chronology,
        source_names={MODE: SOURCE},
    )


def _one_row_world():
    edit = _edit()
    raw = _raw(INSTANCE, MODE, 2, edit=edit, metric=0.6, best=0.5, delta=0.1)
    table = _table_row(INSTANCE, MODE, 2, edit=edit, delta=0.1)
    label = _label(table)
    return table, label, {(MODE, INSTANCE): [raw]}


def test_preflight_mode_never_invokes_receipted_label_reader(monkeypatch, tmp_path):
    def forbidden(*args, **kwargs):
        raise AssertionError("preflight must not read labels")

    monkeypatch.setattr(release, "traindev_labels", forbidden)
    report = TD.preflight_all(["sweep1"], tmp_path)
    assert report["mode"] == "preflight"
    assert report["sources"]["sweep1"]["label_reads"] == 0
    assert report["sources"]["sweep1"]["status"] == "blocked"


def test_chronology_budget_gaps_fall_back_but_corruption_refuses():
    assert TD._chronology_mode({}, Counter({"budget_gap": 1}), 144, 144) == "table_only_fallback"
    assert TD._chronology_mode({}, Counter({"missing_ledger": 1}), 144, 143) == "table_only_fallback"
    assert TD._chronology_mode({}, Counter(), 144, 144) == "raw_ledger"
    for key in ("identity_mismatch", "invalid_budget", "duplicate_budget", "nonmonotonic_budget"):
        with pytest.raises(TD.DiagnosticsError, match="before label read"):
            TD._chronology_mode({}, Counter({key: 1}), 144, 144)


def test_preflight_never_opens_test_instance_ledger_paths(monkeypatch, tmp_path):
    split_path = tmp_path / TD.SPLIT_PATH
    split_path.parent.mkdir(parents=True)
    split_path.write_bytes(p3_split.DEFAULT_PATH.read_bytes())
    assignment = TD._assignment(tmp_path)
    split = p3_split.load()
    test_instances = set(split["t0"]["nodes"][NODE]["test"])
    provenance = {"synthetic": True}
    index_sweeps = []
    classification_sweeps = []
    for mode in TD.MODES:
        name = f"C3_sweep_{mode}_synthetic"
        old = Path("results/r1/pilot") / name
        new = Path("results/r1/evidence") / name
        manifest_rel = old / "manifest.json"
        ledgers_rel = old / "provenance/ledgers/roots"
        index_sweeps.append(
            {"memory_mode": mode, "out": str(old), "manifest": str(manifest_rel), "ledgers": str(ledgers_rel)}
        )
        manifest_path = tmp_path / new / "manifest.json"
        manifest_path.parent.mkdir(parents=True)
        manifest_path.write_text(
            json.dumps(
                {
                    "memory_mode": mode, "nodes": list(p3_split.T0_NODES),
                    "root_failures": 0, "launch_provenance": provenance,
                }
            ) + "\n",
            encoding="utf-8",
        )
        classification_sweeps.append(
            {
                "memory_mode": mode, "old_dir": str(old), "new_dir": str(new),
                "manifest_sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
            }
        )
        for node in p3_split.T0_NODES:
            blocks = split["t0"]["nodes"][node]
            for instance in blocks["test"] + blocks["dev"] + blocks["train"]:
                path = tmp_path / new / "provenance/ledgers/roots" / instance / "root_trials.jsonl"
                path.parent.mkdir(parents=True)
                if instance in test_instances:
                    path.write_text("TEST_INSTANCE_SENTINEL_MUST_NOT_BE_OPENED\n", encoding="utf-8")
                else:
                    path.write_text("", encoding="utf-8")
    index = {
        "schema": "r1.c3_sweep_index/1", "written_utc": "20261028T033315Z",
        "nodes": list(p3_split.T0_NODES), "instances": 18, "runs": 20,
        "sweeps": index_sweeps, "launch_provenance": provenance,
    }
    index_path = tmp_path / TD.SWEEP1_INDEX_PATH
    index_path.parent.mkdir(parents=True, exist_ok=True)
    index_path.write_text(json.dumps(index) + "\n", encoding="utf-8")
    classification = {
        "schema": "r1.c3_classification/1", "label": "EVIDENCE", "decision_id": "R1-SWEEP1-CLASSIFY",
        "index": {"path": TD.SWEEP1_INDEX_PATH, "sha256": hashlib.sha256(index_path.read_bytes()).hexdigest()},
        "sweeps": classification_sweeps,
    }
    classification_path = tmp_path / TD.SWEEP1_CLASSIFICATION_PATH
    classification_path.parent.mkdir(parents=True, exist_ok=True)
    classification_path.write_text(json.dumps(classification) + "\n", encoding="utf-8")
    index_sha = hashlib.sha256(index_path.read_bytes()).hexdigest()
    monkeypatch.setattr(TD, "SWEEP1_INDEX_SHA256", index_sha)
    monkeypatch.setitem(TD.INDEX_PINS, "sweep1", index_sha)
    monkeypatch.setattr(
        TD, "SWEEP1_CLASSIFICATION_SHA256", hashlib.sha256(classification_path.read_bytes()).hexdigest()
    )
    opened = []
    original = TD._read_ledger

    def recording_read(path):
        opened.append(path)
        assert path.parent.name in assignment
        assert path.parent.name not in test_instances
        return original(path)

    monkeypatch.setattr(TD, "_read_ledger", recording_read)
    preflight = TD.preflight_source("sweep1", tmp_path)
    assert preflight.report["status"] == "available"
    assert len(opened) == 144
    assert all(path.parent.name in assignment for path in opened)


def test_sweep1_classification_sidecar_is_pinned_before_path_mapping(monkeypatch, tmp_path):
    index = {
        "sweeps": [
            {"memory_mode": mode, "out": f"results/r1/pilot/C3_sweep_{mode}_20261027T000000Z"}
            for mode in TD.MODES
        ]
    }
    with pytest.raises(TD.DiagnosticsError, match="classification sidecar is unavailable"):
        TD._sweep1_classification(tmp_path, index)

    def sidecar(new_dir=None):
        sweeps = []
        for mode in TD.MODES:
            old = f"results/r1/pilot/C3_sweep_{mode}_20261027T000000Z"
            sweeps.append(
                {
                    "memory_mode": mode,
                    "old_dir": old,
                    "new_dir": new_dir or f"results/r1/evidence/C3_sweep_{mode}_20261027T000000Z",
                    "manifest_sha256": "a" * 64,
                }
            )
        return {
            "schema": "r1.c3_classification/1", "label": "EVIDENCE",
            "decision_id": "R1-SWEEP1-CLASSIFY",
            "index": {"path": TD.SWEEP1_INDEX_PATH, "sha256": TD.SWEEP1_INDEX_SHA256},
            "sweeps": sweeps,
        }

    path = tmp_path / TD.SWEEP1_CLASSIFICATION_PATH
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(sidecar()) + "\n", encoding="utf-8")
    with pytest.raises(TD.DiagnosticsError, match="classification sidecar hash"):
        TD._sweep1_classification(tmp_path, index)
    monkeypatch.setattr(TD, "SWEEP1_CLASSIFICATION_SHA256", hashlib.sha256(path.read_bytes()).hexdigest())
    assert set(TD._sweep1_classification(tmp_path, index)) == set(TD.MODES)

    path.write_text(json.dumps(sidecar(new_dir="results/r1/evidence/wrong")) + "\n", encoding="utf-8")
    monkeypatch.setattr(TD, "SWEEP1_CLASSIFICATION_SHA256", hashlib.sha256(path.read_bytes()).hexdigest())
    with pytest.raises(TD.DiagnosticsError, match="path mapping mismatch"):
        TD._sweep1_classification(tmp_path, index)


def test_raw_features_are_causal_and_earlier_result_changes_only_augmented_view():
    edits = [_edit("A", "1"), _edit("B", "2"), _edit("C", "3"), _edit("D", "4")]
    campaign = [
        _raw(INSTANCE, MODE, 1, edit=edits[0], metric=0.6, best=0.5, delta=0.1, decision="kept"),
        _raw(INSTANCE, MODE, 2, edit=edits[1], metric=0.59, best=0.6, delta=-0.01),
        _raw(INSTANCE, MODE, 3, edit=edits[2], metric=0.61, best=0.6, delta=0.01),
        _raw(INSTANCE, MODE, 4, edit=edits[3], metric=0.62, best=0.6, delta=0.02),
    ]
    item = _table_row(INSTANCE, MODE, 3, edit=edits[2], delta=0.01, incumbent="inc-a", candidate="cand-c")
    item["attempt_position"] = 3
    item["sigma_node"] = SIGMA
    tokens, numeric = TD.build_feature_record(item, campaign, "raw_ledger")
    assert "cur:position=3" in tokens
    assert "slot1:position=1" in tokens and "slot2:position=2" in tokens
    assert numeric["cur:position"] == 3.0
    assert numeric["aug:slot1:delta_z"] == pytest.approx(0.2)

    current_future = copy.deepcopy(campaign)
    current_future[2]["delta_vs_best"] = 999.0
    current_future[2]["parsed_metrics"]["val_score"] = -999.0
    current_future[3]["delta_vs_best"] = -999.0
    current_future[3]["decision"] = "kept"
    tokens_cf, numeric_cf = TD.build_feature_record(item, current_future, "raw_ledger")
    assert (tokens_cf, numeric_cf) == (tokens, numeric)

    earlier = copy.deepcopy(campaign)
    earlier[0]["delta_vs_best"] = 0.4
    tokens_e, numeric_e = TD.build_feature_record(item, earlier, "raw_ledger")
    assert tokens_e == tokens
    assert numeric_e["aug:slot1:delta_z"] == pytest.approx(0.8)
    assert numeric_e["aug:slot1:delta_z"] != numeric["aug:slot1:delta_z"]


def test_missing_proposal_marker_and_fixed_fallback_gap_markers():
    campaign = [
        _raw(INSTANCE, MODE, 1, edit=None, metric=0.6, best=0.5, delta=0.1, decision="kept"),
        _raw(INSTANCE, MODE, 2, edit=_edit("B", "2"), metric=0.59, best=0.6, delta=-0.01),
    ]
    item = _table_row(INSTANCE, MODE, 2, edit=_edit("C", "3"), delta=0.01)
    item["attempt_position"] = 2
    item["sigma_node"] = SIGMA
    tokens, _ = TD.build_feature_record(item, campaign, "raw_ledger")
    assert "slot1:present=0" in tokens
    assert "slot1:missing=1" in tokens
    assert "slot1:symbol=A" not in tokens

    first = _table_row(INSTANCE, MODE, 2, edit=_edit("B", "2"), delta=-0.01)
    current = _table_row(INSTANCE, MODE, 5, edit=_edit("C", "3"), delta=0.01)
    current["sigma_node"] = SIGMA
    fallback_tokens, fallback_numeric = TD.build_feature_record(
        current, [first, current], "table_only_fallback"
    )
    assert "cur:position=unknown" in fallback_tokens
    assert "cur:position=5" not in fallback_tokens
    assert "gap:after_budget=0:before_budget=2:missing=1" in fallback_tokens
    assert "gap:after_budget=2:before_budget=5:missing=2" in fallback_tokens
    assert "table_slot0:symbol=B" in fallback_tokens
    assert "cur:position" not in fallback_numeric
    assert TD._fallback_campaign(current, [current, first]) == [current, first]

    fallback_preflight = _preflight([first, current], {}, chronology="table_only_fallback")
    pairs, pair_report, losses = TD.build_pairs([current], fallback_preflight)
    assert pairs == []
    assert pair_report["status"] == "unavailable"
    assert losses["p2_rows_lost_to_fallback"] == 1


def test_proposal_table_pin_and_order_are_checked_before_row_use(monkeypatch, tmp_path):
    table = _table_row(INSTANCE, MODE, 2)
    (tmp_path / "proposals.jsonl").write_text(json.dumps(table) + "\n", encoding="utf-8")
    with pytest.raises(TD.DiagnosticsError, match="proposal table hash"):
        TD._read_table_traindev(tmp_path, "sweep1", _assignment(), {MODE: SOURCE})

    later = _table_row(INSTANCE, MODE, 5)
    earlier = _table_row(INSTANCE, MODE, 2)
    path = tmp_path / "proposals.jsonl"
    path.write_text(json.dumps(later) + "\n" + json.dumps(earlier) + "\n", encoding="utf-8")
    monkeypatch.setitem(TD.PROPOSAL_PINS, "sweep1", hashlib.sha256(path.read_bytes()).hexdigest())
    with pytest.raises(TD.DiagnosticsError, match="not strictly monotonic"):
        TD._read_table_traindev(tmp_path, "sweep1", _assignment(), {MODE: SOURCE})


def test_join_is_one_to_one_and_fails_closed_on_sigma_or_identity_mismatch():
    table, label, campaigns = _one_row_world()
    joined, report, losses = TD.join_labels(
        "synthetic", [table], [label], campaigns, "raw_ledger", _assignment(), {MODE: SOURCE}
    )
    assert len(joined) == 1
    assert report["one_to_one_join"] is True
    assert report["sigma_equality_required"] is True
    assert not losses

    with pytest.raises(TD.DiagnosticsError):
        TD.join_labels(
            "synthetic", [table, table], [label], campaigns, "raw_ledger", _assignment(), {MODE: SOURCE}
        )
    bad_sigma = copy.deepcopy(label)
    bad_sigma["soft_parameters"]["sigma_node"] = SIGMA + 0.01
    with pytest.raises(TD.DiagnosticsError, match="sigma_node mismatch"):
        TD.join_labels(
            "synthetic", [table], [bad_sigma], campaigns, "raw_ledger", _assignment(), {MODE: SOURCE}
        )
    bad_node = copy.deepcopy(label)
    bad_node["node"] = "openml_wdbc"
    with pytest.raises(TD.DiagnosticsError, match="node mismatch"):
        TD.join_labels(
            "synthetic", [table], [bad_node], campaigns, "raw_ledger", _assignment(), {MODE: SOURCE}
        )
    bad_mode = copy.deepcopy(table)
    bad_mode["memory_mode"] = "append_only_summary"
    with pytest.raises(TD.DiagnosticsError, match="memory-mode mismatch"):
        TD.join_labels(
            "synthetic", [bad_mode], [label], campaigns, "raw_ledger", _assignment(), {MODE: SOURCE}
        )


def _spell_world():
    edit = lambda symbol: _edit(symbol, symbol.lower())
    specs = [
        # budget, incumbent, candidate, best, metric, delta, decision
        (1, "inc0", "cand1", 0.5, 0.6, 0.1, "kept"),
        (2, "cand1", "cand2", 0.6, 0.58, -0.02, "discarded"),
        (3, "cand1", "cand3", 0.6, 0.59, -0.01, "discarded"),
        (4, "cand1", "cand4", 0.6, 0.62, 0.02, "kept"),
        (5, "cand4", "cand5", 0.62, 0.61, -0.01, "discarded"),
        (6, "cand4", "cand1", 0.62, 0.63, 0.01, "kept"),
        (7, "cand1", "cand7", 0.63, 0.62, -0.01, "discarded"),
    ]
    raw_rows, table_rows, labels = [], [], []
    for budget, incumbent, candidate, best, metric, delta, decision in specs:
        ed = edit(f"K{budget}")
        raw_rows.append(
            _raw(INSTANCE, MODE, budget, edit=ed, metric=metric, best=best, delta=delta, decision=decision)
        )
        if budget == 1:
            continue
        row = _table_row(
            INSTANCE, MODE, budget, edit=ed, delta=delta, incumbent=incumbent, candidate=candidate
        )
        table_rows.append(row)
        labels.append(_label(row, delta_label=delta + 0.001 * budget))
    preflight = _preflight(table_rows, {(MODE, INSTANCE): raw_rows})
    joined, _, _ = TD.join_labels(
        "synthetic", table_rows, labels, preflight.campaigns, "raw_ledger", preflight.assignment, preflight.source_names
    )
    return preflight, joined


def test_spells_keep_boundary_reentry_and_first_after_keep():
    preflight, joined = _spell_world()
    pairs, report, losses = TD.build_pairs(joined, preflight)
    assert [p["group"] for p in pairs] == ["within", "within", "boundary", "within", "boundary"]
    assert pairs[3]["first_after_keep"] is True
    assert pairs[0]["first_after_keep"] is False
    assert pairs[2]["candidate_becomes_comparator"] is True
    assert joined[-1]["spell"] > joined[0]["spell"]  # re-entry starts a new spell
    assert report["spells_in_full_table_campaigns"] >= 3
    assert not losses

    bad = copy.deepcopy(joined)
    bad_preflight = copy.deepcopy(preflight)
    bad_preflight.campaigns[(MODE, INSTANCE)][1]["parsed_metrics"]["val_score"] += 0.1
    bad_pairs, _, bad_losses = TD.build_pairs(bad, bad_preflight)
    assert len(bad_pairs) == 4
    assert bad_losses["comparison_orientation_mismatch"] == 1


def test_missing_intervening_event_is_not_invented_as_adjacent():
    edit = _edit()
    first = _table_row(INSTANCE, MODE, 2, edit=edit, delta=0.1)
    third = _table_row(INSTANCE, MODE, 4, edit=edit, delta=0.1, incumbent="inc-a", candidate="cand-c")
    raw_rows = [
        _raw(INSTANCE, MODE, 2, edit=edit, metric=0.6, best=0.5, delta=0.1),
        _raw(INSTANCE, MODE, 3, edit=None, metric=None, best=0.5, delta=None, decision="skipped"),
        _raw(INSTANCE, MODE, 4, edit=edit, metric=0.6, best=0.5, delta=0.1),
    ]
    preflight = _preflight([first, third], {(MODE, INSTANCE): raw_rows})
    joined, _, _ = TD.join_labels(
        "synthetic", [first, third], [_label(first), _label(third)], preflight.campaigns,
        "raw_ledger", preflight.assignment, preflight.source_names,
    )
    pairs, _, losses = TD.build_pairs(joined, preflight)
    assert pairs == []
    assert losses["nonadjacent_proposal_ordinals"] == 1


def test_root_equal_weighted_moments_and_undefined_are_not_zero_filled():
    pairs = [
        {"bootstrap_root": "a", "earlier_residual": 0.0, "later_residual": 0.0},
        {"bootstrap_root": "a", "earlier_residual": 2.0, "later_residual": 4.0},
        {"bootstrap_root": "a", "earlier_residual": 4.0, "later_residual": 8.0},
        {"bootstrap_root": "b", "earlier_residual": 1.0, "later_residual": 3.0},
    ]
    moment = TD._weighted_pair_moments(pairs)
    weights = np.array([1 / 3, 1 / 3, 1 / 3, 1.0])
    x = np.array([0.0, 2.0, 4.0, 1.0])
    y = np.array([0.0, 4.0, 8.0, 3.0])
    mx, my = np.average(x, weights=weights), np.average(y, weights=weights)
    covariance = np.average((x - mx) * (y - my), weights=weights)
    variance_x = np.average((x - mx) ** 2, weights=weights)
    variance_y = np.average((y - my) ** 2, weights=weights)
    assert moment["status"] == "estimable"
    assert moment["roots"] == 2
    assert moment["covariance"] == pytest.approx(covariance)
    assert moment["correlation"] == pytest.approx(covariance / np.sqrt(variance_x * variance_y))

    zero_variance = [
        {"bootstrap_root": "a", "earlier_residual": 1.0, "later_residual": 2.0},
        {"bootstrap_root": "b", "earlier_residual": 1.0, "later_residual": 3.0},
    ]
    undefined = TD._weighted_pair_moments(zero_variance)
    assert undefined["status"] == "undefined"
    assert undefined["reason"] == "zero_residual_variance"
    assert undefined["correlation"] is None
    assert TD._weighted_pair_moments(pairs[:1])["reason"] == "fewer_than_two_represented_roots"
    empty = TD._weighted_pair_moments([])
    assert empty["status"] == "undefined"
    assert empty["correlation"] is None and empty["covariance"] is None
    distinct = TD._p2_distinct_sensitivity([], [(NODE, MODE)])
    assert distinct["pooled_point"] is None
    assert distinct["coverage"][0]["correlation"] is None
    assert distinct["coverage"][0]["status"] == "undefined"


def test_bootstrap_duplicate_draws_are_distinct_and_undefined_fraction_is_reported():
    pair = {
        "node": NODE, "memory_mode": MODE, "instance": "root-a", "group": "within",
        "earlier_residual": 0.0, "later_residual": 0.0,
    }
    resampled = TD._resampled_cell_pairs([pair], NODE, MODE, "within", [0, 0], ["root-a"])
    assert len(resampled) == 2
    assert len({p["bootstrap_root"] for p in resampled}) == 2
    assert TD._weighted_pair_moments(resampled)["roots"] == 2

    pairs = []
    for mode in TD.MODES:
        for root, shift in (("root-a", 0.0), ("root-b", 0.2)):
            for group, values in (("within", ((0.0, 0.1), (1.0, 0.8))), ("boundary", ((0.2, 0.4), (0.9, 0.7)))):
                for earlier, later in values:
                    pairs.append(
                        {
                            "node": NODE, "memory_mode": mode, "instance": root, "group": group,
                            "earlier_residual": earlier + shift, "later_residual": later + shift,
                        }
                    )
    pooled, node_intervals, mode_intervals = TD._bootstrap_p2_nodes(
        pairs, {NODE: ["root-a", "root-b", "empty-root"]}, [NODE],
        seed=TD.P2_BOOTSTRAP_SEED, replicates=200,
    )
    assert pooled["undefined_fraction"] > 0
    assert pooled["undefined_fraction"] < 1
    assert pooled["within_minus_boundary"]["ci95"] is not None
    assert node_intervals[NODE]["undefined_or_inestimable_replicates"] > 0
    assert mode_intervals[(NODE, MODE)]["within_undefined_replicates"] > 0


def _synthetic_p2_pairs():
    pairs = []

    def add_group(node, mode, group, kind):
        for root_index, root in enumerate(("root-0", "root-1")):
            for k in (0, 1):
                x = float(root_index + k)
                if kind == "positive":
                    y = x
                elif kind == "negative":
                    y = -x
                else:
                    y = float(k if root_index == 0 else 1 - k)
                pairs.append(
                    {
                        "node": node, "memory_mode": mode, "instance": root, "bootstrap_root": root, "group": group,
                        "earlier_residual": x, "later_residual": y,
                        "distinct_candidates": True, "first_after_keep": False,
                    }
                )

    for mode in TD.MODES:
        add_group("node-a", mode, "within", "positive" if mode == "none" else "negative")
        add_group("node-a", mode, "boundary", "zero")
    add_group("node-b", "none", "within", "positive")
    add_group("node-b", "none", "boundary", "zero")
    return pairs


def test_p2_bootstrap_uses_the_same_node_draw_for_both_modes(monkeypatch):
    pairs = _synthetic_p2_pairs()
    pairs = [pair for pair in pairs if pair["node"] == "node-a"]
    calls = []
    original = TD._resample_selected_pairs

    def recording_resample(selected, draws, roots):
        calls.append(tuple(int(draw) for draw in draws))
        return original(selected, draws, roots)

    monkeypatch.setattr(TD, "_resample_selected_pairs", recording_resample)
    TD._bootstrap_p2_nodes(
        pairs, {"node-a": ["root-0", "root-1", "root-2"]}, ["node-a"],
        seed=TD.P2_BOOTSTRAP_SEED, replicates=1,
    )
    assert len(calls) == 4  # within/boundary for each of the two modes
    assert len(set(calls)) == 1


def test_p2_bootstrap_evaluates_later_nodes_after_an_undefined_node():
    pairs = [pair for pair in _synthetic_p2_pairs() if pair["node"] == "node-a"]
    roots = {"node-b": ["b0", "b1", "b2"], "node-a": ["root-0", "root-1", "root-2"]}
    result, node_intervals, mode_intervals = TD._bootstrap_p2_nodes(
        pairs, roots, ["node-b", "node-a"], seed=TD.P2_BOOTSTRAP_SEED, replicates=40
    )
    assert result["status"] == "unavailable"
    assert result["undefined_replicates"] == 40
    # node-b is undefined first; node-a's auxiliary intervals must still be
    # evaluated in every replicate rather than inheriting node-b's failure.
    assert node_intervals["node-a"]["undefined_or_inestimable_replicates"] < 40
    assert mode_intervals[("node-a", "none")]["within_undefined_replicates"] < 40
    assert mode_intervals[("node-a", "append_only_summary")]["boundary_undefined_replicates"] < 40


def test_p2_primary_averages_modes_within_node_and_excludes_incomplete_nodes(monkeypatch):
    pairs = _synthetic_p2_pairs()
    monkeypatch.setattr(TD, "PRIMARY_NODES", ("node-a", "node-b"))
    monkeypatch.setattr(TD, "build_pairs", lambda *args: (pairs, {"status": "available"}, {}))
    assignment = {
        f"{node}__s{index}": {"node": node, "split": "train"}
        for node in ("node-a", "node-b")
        for index in range(3)
    }
    preflight = TD.SourcePreflight(
        source="synthetic", report={}, assignment=assignment, index={}, table_rows=[],
        campaigns={}, chronology="raw_ledger", source_names={},
    )
    result = TD.analyze_p2([], preflight, assignment, replicates=80)
    assert result["pooled"]["included_nodes"] == ["node-a"]
    assert result["pooled"]["excluded_nodes"] == ["node-b"]
    assert result["pooled"]["within_correlation"]["point"] == pytest.approx(0.0)
    assert result["pooled"]["boundary_correlation"]["point"] == pytest.approx(0.0)
    node_b = next(item for item in result["node_summaries"] if item["node"] == "node-b")
    assert node_b["status"] == "undefined"
    assert node_b["reason"] == "one_or_both_required_memory_modes_undefined"
    assert result["cells_label"].startswith("descriptive per-mode cells")


def test_authorized_handoff_block_is_active():
    root = Path(__file__).resolve().parents[2]
    text = (root / "docs/r1/reports/theory_diagnostics_20261210/PREFLIGHT.md").read_text()
    handoff = text.split("Paste-ready Compute handoff", 1)[1]
    assert "Status: AUTHORIZED FOR COMPUTE; NO LOCAL RUN." in handoff
    assert "3bc3eba98df33ef61a5c825b37a4fd01512a40f1" in handoff
    block = handoff.split("```text\n", 1)[1].split("\n```", 1)[0]
    command_lines = [line for line in block.splitlines() if line.strip()]
    assert command_lines
    assert all(not line.startswith("#") for line in command_lines)
    assert any(line.startswith("PYTHONPATH=") for line in command_lines)
    assert any("theory_diagnostics run" in line for line in command_lines)


def test_all_unsupported_p2_renders_unavailable(monkeypatch):
    monkeypatch.setattr(TD, "PRIMARY_NODES", ("node-a",))
    monkeypatch.setattr(TD, "build_pairs", lambda *args: ([], {"status": "available"}, {}))
    assignment = {f"node-a__s{index}": {"node": "node-a", "split": "train"} for index in range(3)}
    preflight = TD.SourcePreflight(
        source="synthetic", report={}, assignment=assignment, index={}, table_rows=[],
        campaigns={}, chronology="raw_ledger", source_names={},
    )
    p2 = TD.analyze_p2([], preflight, assignment, replicates=10)
    assert p2["pooled"]["status"] == "unavailable"
    unavailable_p1 = {"pooled": {"status": "unavailable", "reason": "synthetic"}, "nodes": {}}
    report = {
        "mode": "run", "status": "complete", "environment": {},
        "code": {"sha256": "0" * 64, "revision": "synthetic", "dirty": False},
        "sources": {
            "synthetic": {
                "status": "complete",
                "p1": {
                    "chronology": "raw_ledger", "position": "synthetic",
                    "primary_crossfit": unavailable_p1,
                    "train_to_dev_sensitivity": unavailable_p1,
                    "unseen_pair_sensitivity": unavailable_p1,
                },
                "p2": p2,
            }
        },
    }
    markdown = TD.render_markdown(report)
    assert "Pooled P2 unavailable" in markdown
    assert "NA" in markdown


def _integration_world():
    split = p3_split.load()
    blocks = split["t0"]["nodes"][NODE]
    instances = blocks["train"] + blocks["dev"]
    assignment = {i: {"node": NODE, "split": "train" if i in blocks["train"] else "dev"} for i in instances}
    table_rows, labels, campaigns = [], [], {}
    sentinel = "PROTECTED_SENTINEL_NEVER_EMIT_9f31"
    for mode in TD.MODES:
        source = "c3_synthetic_" + mode
        for root_index, instance in enumerate(instances):
            raw_rows = []
            incumbent, best = "inc0", 0.5
            for budget in range(1, 6):
                candidate = f"{mode}:{instance}:c{budget}"
                if budget == 1:
                    metric, delta, decision = 0.6, 0.1, "kept"
                elif budget in (2, 3):
                    metric, delta, decision = best - 0.02 + 0.01 * (budget - 2), -0.02 + 0.01 * (budget - 2), "discarded"
                elif budget == 4:
                    metric, delta, decision = best + 0.02, 0.02, "kept"
                else:
                    metric, delta, decision = best - 0.01, -0.01, "discarded"
                ed = _edit(f"K{budget}", str(budget))
                raw = _raw(instance, mode, budget, edit=ed, metric=metric, best=best, delta=delta, decision=decision)
                raw["raw_proposal_chars"] = sentinel
                raw_rows.append(raw)
                if budget >= 2:
                    row = _table_row(
                        instance, mode, budget, edit=ed, delta=delta, incumbent=incumbent,
                        candidate=candidate, source=source,
                    )
                    table_rows.append(row)
                    labels.append(_label(row, delta_label=delta + 0.001 * ((root_index % 3) - 1) * budget))
                if decision == "kept":
                    incumbent, best = candidate, metric
            campaigns[(mode, instance)] = raw_rows
    preflight = TD.SourcePreflight(
        source="synthetic", report={}, assignment=assignment, index={}, table_rows=table_rows,
        campaigns=campaigns, chronology="raw_ledger",
        source_names={mode: "c3_synthetic_" + mode for mode in TD.MODES},
    )
    return preflight, labels, sentinel


def test_synthetic_integration_and_output_boundary(tmp_path):
    preflight, labels, sentinel = _integration_world()
    analysis = TD.analyze_source(preflight, labels, replicates=40)
    assert analysis["status"] == "complete"
    assert analysis["p1"]["primary_crossfit"]["pooled"]["status"] == "available"
    assert analysis["p1"]["primary_crossfit"]["pooled"]["ci95"]["improvement"] is not None
    assert analysis["p1"]["primary_crossfit"]["pooled"]["cluster_counts"][NODE] == 9
    assert analysis["p1"]["primary_crossfit"]["fold_rule"] == (
        "int(sha256('theory_diagnostics_p1/v1:' + instance_id).hexdigest(), 16) % 3"
    )
    assert sum(analysis["p1"]["primary_crossfit"]["nodes"][NODE]["fold_cluster_counts"].values()) == 9
    assert sum(analysis["p1"]["primary_crossfit"]["pooled"]["fold_cluster_counts"][NODE].values()) == 9
    assert sum(analysis["p1"]["primary_crossfit"]["fold_cluster_counts"][NODE].values()) == 9
    assert analysis["p1"]["primary_crossfit"]["fold_rule_version"] == "theory_diagnostics_p1/v1"
    assert analysis["p1"]["train_to_dev_sensitivity"]["pooled"]["cluster_counts"][NODE] == 3
    assert analysis["p1"]["train_to_dev_sensitivity"]["nodes"][NODE]["train_roots"] == 6
    assert analysis["p1"]["train_to_dev_sensitivity"]["nodes"][NODE]["dev_roots"] == 3
    assert analysis["p2"]["pair_construction"]["within_pairs"] > 0
    assert analysis["p2"]["pair_construction"]["boundary_pairs"] > 0
    assert analysis["p2"]["pooled"]["included_nodes"] == [NODE]
    assert set(analysis["p2"]["pooled"]["excluded_nodes"]) == set(TD.PRIMARY_NODES) - {NODE}

    report = {
        "schema": TD.SCHEMA, "mode": "run", "status": "complete", "methods": TD.METHODS,
        "authority": TD.AUTHORITY, "environment": {}, "code": {"sha256": "0" * 64, "revision": "synthetic", "dirty": False},
        "sources": {"synthetic": analysis},
    }
    protected = copy.deepcopy(report)
    protected["sources"]["synthetic"]["delta_label"] = sentinel
    with pytest.raises(TD.DiagnosticsError, match="protected key"):
        TD.write_outputs(protected, tmp_path / "refused")

    outputs = TD.write_outputs(report, tmp_path / "out", stem="synthetic")
    json_bytes = Path(outputs["json"]).read_bytes()
    markdown_bytes = Path(outputs["markdown"]).read_bytes()
    assert outputs["json_sha256"] == hashlib.sha256(json_bytes).hexdigest()
    assert outputs["markdown_sha256"] == hashlib.sha256(markdown_bytes).hexdigest()
    parsed = json.loads(json_bytes)
    assert parsed["outputs"]["markdown"]["sha256"] == outputs["markdown_sha256"]
    assert sentinel.encode() not in json_bytes
    assert sentinel.encode() not in markdown_bytes
    assert b"digits_mlp__s134" not in json_bytes
    assert b"digits_mlp__s134" not in markdown_bytes
    assert b'"delta_label":' not in json_bytes
    assert (SOURCE + ":" + INSTANCE + ":t002").encode() not in json_bytes


def _minimal_output_report():
    return {
        "mode": "preflight", "status": "blocked", "environment": {},
        "code": {"sha256": "0" * 64, "revision": "synthetic", "dirty": False},
        "sources": {},
    }


@pytest.mark.parametrize("stem", ["../escape", "a/b", ".", "..", ""])
def test_output_stem_must_be_a_safe_basename(tmp_path, stem):
    with pytest.raises(TD.DiagnosticsError, match="safe basename"):
        TD.write_outputs(_minimal_output_report(), tmp_path / "out", stem=stem)


def test_output_publication_refuses_existing_pair_without_changes(tmp_path):
    out = tmp_path / "out"
    TD.write_outputs(_minimal_output_report(), out, stem="safe")
    json_path, markdown_path = out / "safe.json", out / "safe.md"
    before = (json_path.read_bytes(), markdown_path.read_bytes())
    with pytest.raises(TD.DiagnosticsError, match="already exists"):
        TD.write_outputs(_minimal_output_report(), out, stem="safe")
    assert (json_path.read_bytes(), markdown_path.read_bytes()) == before


def test_output_publication_refuses_symlink_without_partial_pair(tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    target = tmp_path / "target"
    target.write_text("unchanged", encoding="utf-8")
    (out / "safe.md").symlink_to(target)
    with pytest.raises(TD.DiagnosticsError, match="already exists"):
        TD.write_outputs(_minimal_output_report(), out, stem="safe")
    assert not (out / "safe.json").exists()
    assert target.read_text(encoding="utf-8") == "unchanged"


def test_output_publication_rolls_back_a_partial_pair(monkeypatch, tmp_path):
    real_link = TD.os.link
    calls = []

    def fail_second_link(source, destination):
        calls.append((source, destination))
        if len(calls) == 2:
            raise OSError("synthetic second-publication failure")
        return real_link(source, destination)

    monkeypatch.setattr(TD.os, "link", fail_second_link)
    with pytest.raises(TD.DiagnosticsError, match="no partial pair"):
        TD.write_outputs(_minimal_output_report(), tmp_path / "out", stem="safe")
    assert not (tmp_path / "out" / "safe.json").exists()
    assert not (tmp_path / "out" / "safe.md").exists()
    assert list((tmp_path / "out").iterdir()) == []


def test_run_orders_preflight_and_receipt_before_any_label_read(monkeypatch, tmp_path):
    events = []
    preflight, _, _ = _one_row_world()
    dummy = TD.SourcePreflight(
        source="sweep1", report={}, assignment=_assignment(), index={}, table_rows=[preflight],
        campaigns={}, chronology="table_only_fallback", source_names={MODE: SOURCE},
    )

    def pf(source, root, **kwargs):
        events.append("preflight")
        return dummy

    receipt_roots = {}

    def receipt(root, source):
        events.append("receipt")
        receipt_roots[source] = root

    def labels(root, source):
        events.append("labels")
        return []

    def analyze(pf, label_rows, **kwargs):
        events.append("analyze")
        return {"source": "sweep1", "status": "complete"}

    monkeypatch.setattr(TD, "preflight_source", pf)
    monkeypatch.setattr(TD, "_verify_receipt", receipt)
    monkeypatch.setattr(TD, "_receipted_labels", labels)
    monkeypatch.setattr(TD, "analyze_source", analyze)
    specific_root = tmp_path / "documented_sweep1_root"
    report = TD.run_all(
        ["sweep1"], tmp_path, release_roots={"sweep1": specific_root},
        table_dirs={"sweep1": tmp_path / "table"}, replicates=2,
    )
    assert events == ["preflight", "receipt", "labels", "analyze"]
    assert receipt_roots["sweep1"] == specific_root
    assert report["status"] == "complete"


def test_run_does_not_read_labels_when_preflight_is_blocked(monkeypatch, tmp_path):
    def blocked(*args, **kwargs):
        raise TD.DiagnosticsError("synthetic preflight refusal")

    def forbidden(*args, **kwargs):
        raise AssertionError("labels must not be read after a blocked preflight")

    monkeypatch.setattr(TD, "preflight_source", blocked)
    monkeypatch.setattr(TD, "_receipted_labels", forbidden)
    report = TD.run_all(
        ["sweep1"], tmp_path, release_root=tmp_path / "release",
        table_dirs={"sweep1": tmp_path / "table"}, replicates=2,
    )
    assert report["status"] == "blocked"
    assert report["sources"]["sweep1"]["label_reads"] == 0
