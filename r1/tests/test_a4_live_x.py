"""Tests for the live §4A X predictor and proposal-invariant history (local/20261216-10)."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pytest

from r1.c3 import a4_live_binding as LB
from r1.c3 import a4_reduced_x_fit as RX
from r1.c3 import a4_x_context as XC
from r1.c3 import live_ablation as LA
from r1.c3.features import NodeContext, ReplayProposal, ReplayView, featurize_view
from r1.c3.train import serialize as S
from r1.c3.train.types import BIN_OPTIONS, QUESTION

SIGMA = 0.0075


def _node_ctx():
    return NodeContext(node="digits_mlp",
                       start_files={"train.py": "HIDDEN_UNITS = 32\nALPHA = 1e-4\nMAX_ITER = 40\n"},
                       sigma_node=SIGMA, runs_total=20, memory_mode="append_only_summary")


def _ledger_row(b, key, old, new, decision, metric, best, delta):
    return {"budget_index": b, "decision": decision,
            "parsed_metrics": {"val_score": metric}, "current_best_before": best,
            "delta_vs_best": delta,
            "extra": {"manager": {"structured_edit": {"symbol": key, "old": old, "new": new,
                                                      "path": "train.py"}}}}


def _ledger():
    return [
        _ledger_row(1, "HIDDEN_UNITS", "32", "64", "kept", 0.90, None, None),
        _ledger_row(2, "ALPHA", "1e-4", "1e-3", "discarded", 0.89, 0.90, -0.01),
        _ledger_row(3, "MAX_ITER", "40", "80", "kept", 0.93, 0.90, 0.03),
    ]


def _view(rows, i, edit=None):
    if i == len(rows):
        if edit is None:
            raise AssertionError("current view needs an explicit edit")
        return ReplayView(budget_index=rows[-1]["budget_index"] + 1, ledger_prefix=tuple(rows),
                          current_best=rows[-1]["parsed_metrics"]["val_score"],
                          proposal=ReplayProposal(extra={"structured_edit": edit}))
    edit = edit or rows[i]["extra"]["manager"]["structured_edit"]
    return ReplayView(budget_index=rows[i]["budget_index"], ledger_prefix=tuple(rows[:i]),
                      current_best=rows[i]["current_best_before"],
                      proposal=ReplayProposal(extra={"structured_edit": edit}))


def _model_payload():
    features = list(LA.X_BASE_FEATURES) + list(LA.X_MISSING_INDICATORS) + ["mode_is_second"]
    base = list(LA.X_BASE_FEATURES)
    y = [1.0 / 12.0] * 12
    # Distinct rows so predictions are not degenerate.
    x1 = [0.0] * len(features)
    x2 = [0.1] * len(features)
    return {
        "schema": LA.X_MODEL_SCHEMA, "mode": "reduced", "reason": "test",
        "features": features, "base_features": base,
        "modes": ["append_only_summary", "none"], "second_mode": "none",
        "k_neighbors": 20, "shrinkage": 10,
        "tasks": {"digits_mlp": {"means": [0.0] * len(base), "sds": [1.0] * len(base),
                                 "ids": ["r1", "r2"], "X": [x1, x2], "Y": [y, y], "T": y}},
    }


def _write_payload(tmp_path):
    p = tmp_path / "model.json"
    raw = (json.dumps(_model_payload(), sort_keys=True, separators=(",", ":")) + "\n").encode()
    p.write_bytes(raw)
    return p, hashlib.sha256(raw).hexdigest()


def _fake_tokenizer(kind="word"):
    if kind == "word":
        return lambda text, **kwargs: {"input_ids": text.split()}
    if kind == "halfchars":
        return lambda text, **kwargs: {"input_ids": list(range(max(1, (len(text) + 1) // 2)))}
    raise AssertionError(kind)


def test_live_row_equals_training_row_field_by_field_and_predicts(tmp_path):
    rows = _ledger()
    ctx = _node_ctx()
    view = _view(rows, 3, edit={"symbol": "ALPHA", "old": "1e-4", "new": "1e-3", "path": "train.py"})
    res = featurize_view(view, ctx)
    assert res is not None and res.features["budget_index"] == 4
    prompt = S.serialize_view(view, ctx, tokenizers={"fake": _fake_tokenizer("word")})
    live_row = {"node": "digits_mlp", "features": res.features,
                "prompt": {"state": prompt.state, "proposal": prompt.proposal}}
    model_path, model_sha = _write_payload(tmp_path)
    pred = LB.XLivePredictor(model_path, model_sha, node_ctx=ctx)
    live_core = pred.build_row(view, live_row)

    # The frozen fit path builds the same core fields for the same state text + pre-action data.
    payload = {"state": prompt.state, "proposal": prompt.proposal,
               "question": QUESTION, "options": list(BIN_OPTIONS)}
    inp = {"proposal_id": "p1", "node": "digits_mlp", "instance": "digits_mlp__s4", "prompt": payload}
    tgt = {"proposal_id": "p1", "node": "digits_mlp", "instance": "digits_mlp__s4", "y": [1 / 12] * 12}
    table_rows = []
    for r in rows:
        table_rows.append({
            "proposal_id": f"p{r['budget_index']}", "node": "digits_mlp", "task": "digits_mlp",
            "instance": "digits_mlp__s4", "source": "c3_test_append_only_summary",
            "memory_mode": "append_only_summary", "budget_index": r["budget_index"],
            "sigma_node": SIGMA, "sigma_cmp": SIGMA, "metric": r["parsed_metrics"]["val_score"],
            "delta_hat": r["delta_vs_best"], "decision": r["decision"],
            "features": {**res.features, "budget_index": r["budget_index"],
                         "keeps_so_far": {1: 0, 2: 1, 3: 1}[r["budget_index"]],
                         "trials_since_keep": {1: 1, 2: 1, 3: 2}[r["budget_index"]]},
        })
    table_cur = {**table_rows[-1], "proposal_id": "p1", "budget_index": 4,
                 "features": dict(res.features)}
    fit_row = RX.build_x_row(inp, tgt, table_cur, table_rows + [table_cur])
    compare = set(live_core) - {"proposal_id"}
    assert {k: fit_row[k] for k in compare} == {k: live_core[k] for k in compare}

    v1 = pred.predict(view, live_row)
    v2 = pred.predict(view, dict(live_row))
    assert v1["vector"] == v2["vector"]
    assert len(v1["vector"]) == 12 and abs(sum(v1["vector"]) - 1.0) < 1e-9
    expected = LA.ContextModel.from_payload(json.loads(model_path.read_text())).predict([live_core])[0]
    assert np.array_equal(np.asarray(v1["vector"]), expected)


def test_changing_proposal_leaves_x_vector_byte_identical_even_when_history_truncates(tmp_path):
    rows = _ledger()
    ctx = _node_ctx()
    model_path, model_sha = _write_payload(tmp_path)
    pred = LB.XLivePredictor(model_path, model_sha, node_ctx=ctx)
    tok = _fake_tokenizer("halfchars")

    def make_bundle(new_value):
        edit = {"symbol": "ALPHA", "old": "1e-4", "new": new_value, "path": "train.py"}
        view = _view(rows, 3, edit=edit)
        res = featurize_view(view, ctx)
        prompt = S.serialize_view(view, ctx, tokenizers={"fake": tok})
        row = {"node": "digits_mlp", "features": res.features,
               "prompt": {"state": prompt.state, "proposal": prompt.proposal}}
        return view, row, prompt

    short_view, short_row, short_prompt = make_bundle("80")
    assert short_prompt.meta["history_dropped"] == 0
    long_value = None
    long_bundle = None
    for n in range(100, 1600, 25):
        try:
            view, row, prompt = make_bundle("1." + "0" * n + "e-3")
        except S.PromptTooLong:
            continue
        if prompt.meta["history_dropped"] > 0:
            long_value = "1." + "0" * n + "e-3"
            long_bundle = (view, row, prompt)
            break
    assert long_bundle is not None, "expected the long proposal to trigger history truncation"
    long_view, long_row, long_prompt = long_bundle
    assert long_prompt.meta["history_dropped"] > short_prompt.meta["history_dropped"]
    # Prompt state text differs (history lines dropped), but the X row/vector is byte-identical: history
    # comes from the pre-action ledger/features, and the head fields are proposal-independent.
    assert long_row["prompt"]["state"] != short_row["prompt"]["state"]
    r_short = pred.build_row(short_view, short_row)
    r_long = pred.build_row(long_view, long_row)
    assert r_short == r_long
    v_short = pred.predict(short_view, short_row)["vector"]
    v_long = pred.predict(long_view, long_row)["vector"]
    assert np.asarray(v_short, np.float64).tobytes() == np.asarray(v_long, np.float64).tobytes()


def test_live_x_refuses_digest_mismatch_and_missing_fields(tmp_path):
    rows = _ledger()
    ctx = _node_ctx()
    view = _view(rows, 3, edit={"symbol": "ALPHA", "old": "1e-4", "new": "1e-3", "path": "train.py"})
    res = featurize_view(view, ctx)
    prompt = S.serialize_view(view, ctx, tokenizers={"fake": _fake_tokenizer("word")})
    live_row = {"node": "digits_mlp", "features": res.features,
                "prompt": {"state": prompt.state, "proposal": prompt.proposal}}
    model_path, model_sha = _write_payload(tmp_path)
    with pytest.raises(LB.BindingError):
        LB.XLivePredictor(model_path, "0" * 64, node_ctx=ctx)
    pred = LB.XLivePredictor(model_path, model_sha, node_ctx=ctx)
    bad_features = dict(res.features)
    bad_features.pop("keeps_so_far")
    with pytest.raises(LB.BindingError):
        pred.build_row(view, {"node": "digits_mlp", "features": bad_features,
                              "prompt": live_row["prompt"]})
    bad_prompt = {"state": prompt.state.replace("Budget: trial", "No budget: trial"),
                  "proposal": prompt.proposal}
    with pytest.raises(LB.BindingError):
        pred.build_row(view, {"node": "digits_mlp", "features": res.features,
                              "prompt": bad_prompt})
    with pytest.raises(LB.BindingError):
        pred.build_row(None, live_row)
