"""D.3c C4 online/offline T1 feature and prompt identity (synthetic only)."""
from __future__ import annotations

import copy
import hashlib
import json
import math

import pytest

from r1.c3 import d3c_features as D
from r1.c3 import d3_sidecar as DS
from r1.c3.features import features_hash
from r1.c3.train import serialize as S
from r1.c3.train import serialize_t1 as S1

G5F = S1.G5F
NODE = "mlgym_fmnist"
SUITE = "mlgym"
SIGMA = 0.05
CAMPAIGN = "g5.history:mlgym_fmnist__s79001"
MODEL_DIGEST = "a" * 64
DIFF = "--- a/train.py\n+++ b/train.py\n@@ -8,1 +8,1 @@\n-LEARNING_RATE = 0.1\n+LEARNING_RATE = 0.2\n"


class Whitespace:
    def __call__(self, text, add_special_tokens=False):
        return {"input_ids": text.split()}


TOKS = {"whitespace": Whitespace()}


def same(a, b):
    return list(a) == list(b) and all(
        (isinstance(x, float) and isinstance(y, float) and math.isnan(x) and math.isnan(y)) or x == y
        for x, y in zip(a.values(), b.values()))


def run(state, raw, *, executed=True):
    record = {"executed": executed}
    if executed:
        record.update(code_state_sha256=state, code_state_raw_sha256=raw)
    record["diff"] = {"code_state_sha256": state, "code_state_raw_sha256": raw}
    return record


def ledger():
    """Eighty contiguous D.3c-style entries, including E1 skips and invalid steps."""
    entries = [{"step": 0, "decision": "baseline", "best_after": 0.40,
                "runs": [run("B", "Br")], "final_outcome": {"kind": "ok", "value": 0.40}}]
    best, incumbent = 0.40, "B"
    for step in range(1, 81):
        kind = step % 10
        entry = {"step": step, "best_after": best}
        if kind == 1:
            state, raw, value = f"K{step}", f"K{step}r", best + 0.05
            entry.update(decision="kept", runs=[run(state, raw)], best_after=value,
                         final_outcome={"kind": "ok", "value": value})
            best, incumbent = value, state
        elif kind == 2:
            entry.update(decision="discarded", runs=[run(f"D{step}", f"D{step}r")],
                         final_outcome={"kind": "ok", "value": best - 0.05})
        elif kind == 3:
            entry.update(decision="not_run_duplicate",
                         runs=[run(f"D{step - 1}", f"D{step - 1}r", executed=False)])
        elif kind == 4:
            entry.update(decision="not_run_inert", runs=[run(incumbent, incumbent + "r", executed=False)])
        elif kind == 5:
            entry.update(decision="invalid_proposal", runs=[])
        elif kind == 6:
            state, raw, value = f"K{step}", f"K{step}r", best + 0.05
            entry.update(decision="kept", runs=[run(state, raw)], best_after=value,
                         final_outcome={"kind": "ok", "value": value})
            best, incumbent = value, state
        elif kind == 7:
            entry.update(decision="discarded", runs=[run(f"D{step}", f"D{step}r")],
                         final_outcome={"kind": "ok", "value": best - 0.05})
        elif kind == 8:
            entry.update(decision="discarded_divergent", runs=[run(f"V{step}", f"V{step}r")],
                         final_outcome={"kind": "divergent"})
        elif kind == 9:
            entry.update(decision="discarded", runs=[run(f"D{step}", f"D{step}r")],
                         final_outcome={"kind": "ok", "value": best - 0.03})
        else:
            state, raw = f"S{step}", f"S{step}r"
            entry.update(decision="skipped", runs=[], diff_application={
                "status": "applied", "provenance": {"code_state_sha256": state,
                                                       "code_state_raw_sha256": raw}})
        entries.append(entry)
    return entries


def current_entry(step, *, state, raw):
    if step % 10 == 0:
        return {"step": step, "decision": "skipped", "best_after": 0.40, "runs": [],
                "diff_application": {"status": "applied", "provenance": {
                    "code_state_sha256": state, "code_state_raw_sha256": raw}}}
    return {"step": step, "decision": "discarded", "best_after": 0.40,
            "runs": [run(state, raw)], "final_outcome": {"kind": "ok", "value": 0.40}}


def online(prefix, step, *, state=None, raw=None, provenance=None, diff_status="applied", proposal_diff=DIFF):
    state = state or f"ONLINE{step}"
    raw = raw or state + "r"
    provenance = provenance or {"code_state_sha256": state, "code_state_raw_sha256": raw}
    return D.build_online_t1(
        prefix, campaign_id=CAMPAIGN, node=NODE, spec_suite=SUITE, metric_direction="maximize",
        sigma_node=SIGMA, step=step, proposal_diff=proposal_diff, provenance=provenance,
        model_digest=MODEL_DIGEST, diff_status=diff_status, tokenizers=TOKS)


@pytest.mark.parametrize("step", [20, 21, 79, 80])
def test_online_offline_features_prompt_and_cache_key_are_byte_identical(step):
    full = ledger()
    prefix = full[:step]
    state, raw = f"ONLINE{step}", f"ONLINE{step}r"
    full = prefix + [current_entry(step, state=state, raw=raw)]
    offline_features, _ = G5F.featurize_ledger(
        full, node=NODE, spec_suite=SUITE, sign=1.0, sigma_node=SIGMA,
        budget_w=80, w_semantics="manager_calls", memory_mode="history")
    live = online(prefix, step, state=state, raw=raw)
    assert live is not None and live.feature_info == {"raw_state_missing": 0}
    assert same(live.row["features"], offline_features[step])
    assert live.row["features"]["budget_frac_left"] == pytest.approx(1.0 - (step - 1) / 80)
    assert features_hash(live.row["features"]) == features_hash(offline_features[step])

    offline_row = {"proposal_id": f"{CAMPAIGN}:t{step:03d}", "node": NODE, "memory_mode": "history",
                   "budget_index": step, "sigma_node": SIGMA, "features": offline_features[step],
                   S1.DIFF_FIELD: DIFF, S1.DIFF_SHA_FIELD: S1.diff_sha256(DIFF)}
    history = D.history_rows_from_prefix(prefix, campaign_id=CAMPAIGN, sign=1.0)
    node_info = {"metric_direction": "maximize", "gate_suite": "MLGym", "sigma_node": SIGMA}
    offline_prompt = S1.t1_prompt(
        offline_row, history, node_info, budget_w=80, tokenizers=TOKS, diff=DIFF,
        diff_sha256_expected=S1.diff_sha256(DIFF), group=offline_row["proposal_id"])
    assert S.render_text(live.prompt) == S.render_text(offline_prompt)
    assert live.prompt.meta == offline_prompt.meta
    assert live.features_bytes == D.strict_features_bytes(offline_row["features"])
    assert live.prompt_bytes == D.prompt_bytes(offline_prompt)
    assert live.model_input_bytes == D._sidecar_request_bytes({
        "node": NODE, "features": offline_row["features"],
        "prompt": {"state": offline_prompt.state, "proposal": offline_prompt.proposal}})
    assert live.model_input_bytes == DS._body(live.model_row)
    assert live.cache_key == D.model_input_cache_key(offline_row, offline_prompt, model_digest=MODEL_DIGEST)
    assert live.cache_key == D.model_input_cache_key(live.row, live.prompt, model_digest=MODEL_DIGEST)


def test_call_20_and_21_use_the_same_80_call_mapping():
    full = ledger()
    at20 = online(full[:20], 20)
    at21 = online(full[:21], 21)
    assert at20.row["features"]["budget_frac_left"] == pytest.approx(1.0 - 19 / 80)
    assert at21.row["features"]["budget_frac_left"] == pytest.approx(1.0 - 20 / 80)
    assert at21.row["features"]["budget_index"] == 21.0


def test_current_and_later_outcomes_cannot_change_online_features_or_prompt():
    full = ledger()
    step = 21
    prefix = copy.deepcopy(full[:step])
    state, raw = f"ONLINE{step}", f"ONLINE{step}r"
    before = online(prefix, step, state=state, raw=raw)
    changed = prefix + [current_entry(step, state=state, raw=raw)]
    changed[-1]["decision"] = "kept"
    changed[-1]["best_after"] = 99.0
    changed[-1]["final_outcome"] = {"kind": "ok", "value": 99.0}
    offline_features, _ = G5F.featurize_ledger(
        changed, node=NODE, spec_suite=SUITE, sign=1.0, sigma_node=SIGMA,
        budget_w=80, w_semantics="manager_calls", memory_mode="history")
    assert same(before.row["features"], offline_features[step])
    after = online(prefix, step, state=state, raw=raw)
    assert before.cache_key == after.cache_key
    assert S.render_text(before.prompt) == S.render_text(after.prompt)


def test_history_rows_match_the_offline_table_delta_rule():
    rows = D.history_rows_from_prefix(ledger()[:10], campaign_id=CAMPAIGN, sign=1.0)
    assert [row["budget_index"] for row in rows] == [1, 2, 3, 4, 6, 7, 8, 9]
    assert [row["delta_hat"] for row in rows[:6]] == pytest.approx([0.05, -0.05, 0.0, 0.0, 0.05, -0.05])
    assert rows[6]["delta_hat"] == "-Infinity"
    assert rows[7]["delta_hat"] == pytest.approx(-0.03)
    assert rows[6]["decision"] == "discarded_divergent"


def test_missing_candidate_returns_none_but_missing_raw_state_refuses():
    prefix = ledger()[:20]
    assert online(prefix, 20, provenance={"code_state_sha256": None}, diff_status="refused") is None
    with pytest.raises(D.D3CFeatureError, match="raw code state"):
        online(prefix, 20, raw=None, provenance={"code_state_sha256": "C", "code_state_raw_sha256": None})
    with pytest.raises(D.D3CFeatureError, match="raw states"):
        bad = copy.deepcopy(prefix)
        for entry in bad:
            for record in entry.get("runs") or []:
                record.pop("code_state_raw_sha256", None)
                (record.get("diff") or {}).pop("code_state_raw_sha256", None)
        online(bad, 20)


def test_prefix_and_scope_refusals_are_fail_closed():
    full = ledger()
    with pytest.raises(D.D3CFeatureError, match="exactly steps"):
        online(full[:21], 20)
    with pytest.raises(D.D3CFeatureError, match="step must be"):
        online(full[:80], 81)
    with pytest.raises(D.D3CFeatureError, match="history"):
        D.build_online_t1(full[:20], campaign_id=CAMPAIGN, node=NODE, spec_suite=SUITE,
                          metric_direction="maximize", sigma_node=SIGMA, step=20, proposal_diff=DIFF,
                          provenance={"code_state_sha256": "C", "code_state_raw_sha256": "Cr"},
                          model_digest=MODEL_DIGEST, memory_mode="none", tokenizers=TOKS)
    with pytest.raises(D.D3CFeatureError, match="metric direction"):
        D.build_online_t1(full[:20], campaign_id=CAMPAIGN, node=NODE, spec_suite=SUITE,
                          metric_direction="sideways", sigma_node=SIGMA, step=20, proposal_diff=DIFF,
                          provenance={"code_state_sha256": "C", "code_state_raw_sha256": "Cr"},
                          model_digest=MODEL_DIGEST, tokenizers=TOKS)


def test_online_sidecar_request_preserves_exact_frozen_bytes():
    row = {"node": NODE, "features": {"x": math.nan}, "prompt": {"state": "s", "proposal": "p"}}
    expected = json.dumps({"row": row}, sort_keys=True, default=str).encode()
    assert D._sidecar_request_bytes(row) == expected
    assert DS._body(row) == expected


def test_tabled_decisions_match_the_offline_assembly():
    from sweep2.t1_tasl import g5_assemble as GA
    assert D.TABLED == GA.TABLED


def test_record_adapter_binds_node_budget_best_and_original_diff():
    full = ledger()
    step = 21
    prefix = full[:step]
    state, raw = f"ONLINE{step}", f"ONLINE{step}r"
    record = {"epoch": "E1", "step": step, "proposal": {"diff": DIFF},
              "diff_application": {"status": "applied", "provenance": {
                  "code_state_sha256": state, "code_state_raw_sha256": raw}},
              "ledger_prefix": prefix, "best": prefix[-1]["best_after"],
              "budget": {"proposal_cap": 80, "proposal_calls_used": step, "llm_call_cap": 80},
              "node": {"name": NODE, "metric_direction": "maximize"}}
    live = D.build_online_t1_from_record(record, instance_seed=79001, node=NODE, spec_suite=SUITE,
                                         sigma_node=SIGMA, model_digest=MODEL_DIGEST, tokenizers=TOKS)
    assert live.row["proposal_id"] == f"{CAMPAIGN}:t021"
    assert live.row[S1.DIFF_FIELD] == DIFF
    for mutate in ("budget", "best", "node", "diff", "status"):
        bad = copy.deepcopy(record)
        if mutate == "budget":
            bad["budget"]["llm_call_cap"] = 79
        elif mutate == "best":
            bad["best"] += 1.0
        elif mutate == "node":
            bad["node"]["name"] = "mlab_cifar10"
        elif mutate == "diff":
            bad["proposal"]["diff"] = None
        else:
            bad["diff_application"]["status"] = "unknown"
        with pytest.raises(D.D3CFeatureError):
            D.build_online_t1_from_record(bad, instance_seed=79001, node=NODE, spec_suite=SUITE,
                                          sigma_node=SIGMA, model_digest=MODEL_DIGEST, tokenizers=TOKS)


def test_status_flag_mismatch_and_controlled_skip_history_are_explicit():
    prefix = ledger()[:20]
    with pytest.raises(D.D3CFeatureError, match="disagrees"):
        D.build_online_t1(prefix, campaign_id=CAMPAIGN, node=NODE, spec_suite=SUITE,
                          metric_direction="maximize", sigma_node=SIGMA, step=20, proposal_diff=DIFF,
                          provenance={"code_state_sha256": "C", "code_state_raw_sha256": "Cr"},
                          model_digest=MODEL_DIGEST, diff_status="duplicate", tokenizers=TOKS)
    skipped = copy.deepcopy(ledger()[:11])
    assert 10 not in [row["budget_index"] for row in D.history_rows_from_prefix(
        skipped, campaign_id=CAMPAIGN, sign=1.0)]
    skipped[10]["rule_layer"] = {"rule": "rule_noop"}
    rows = D.history_rows_from_prefix(skipped, campaign_id=CAMPAIGN, sign=1.0)
    assert rows[-1]["budget_index"] == 10 and rows[-1]["decision"] == "not_run_inert"
    skipped[10]["rule_layer"] = {"rule": "rule_duplicate"}
    rows = D.history_rows_from_prefix(skipped, campaign_id=CAMPAIGN, sign=1.0)
    assert rows[-1]["budget_index"] == 10 and rows[-1]["decision"] == "not_run_duplicate"


def test_cache_key_changes_with_model_input_or_features():
    full = ledger()
    first = online(full[:20], 20)
    second = online(full[:20], 20, proposal_diff=DIFF.replace("LEARNING_RATE = 0.2", "LEARNING_RATE = 0.3"))
    assert first.cache_key != second.cache_key
    row = dict(first.row)
    row["features"] = dict(row["features"])
    row["features"]["budget_index"] = 99.0
    assert D.model_input_cache_key(row, first.prompt, model_digest=MODEL_DIGEST) != first.cache_key
    assert D.t1_cache_key(features_bytes=first.features_bytes, prompt_bytes_=first.prompt_bytes,
                          diff_sha256=first.row[S1.DIFF_SHA_FIELD], model_digest="b" * 64) != first.cache_key
