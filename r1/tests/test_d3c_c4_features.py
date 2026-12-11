"""D.3c C4 online/offline T1 feature and prompt identity (synthetic only)."""
from __future__ import annotations

import copy
import hashlib
import json
import math
from pathlib import Path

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
LEDGER_SCHEMA = "trackg_v2_diff_campaign_ledger/v1"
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
    offline_features, _ = G5F.featurize_d3c_ledger(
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
    expected_features_bytes = json.dumps(
        {key: None if isinstance(value, float) and math.isnan(value) else value
         for key, value in offline_row["features"].items()},
        sort_keys=True, allow_nan=False).encode("utf-8")
    assert live.features_bytes == expected_features_bytes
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
    offline_features, _ = G5F.featurize_d3c_ledger(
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
    with pytest.raises(D.D3CFeatureError, match="raw code state"):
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
    with pytest.raises(D.D3CFeatureError, match="unknown diff status"):
        online(full[:20], 20, diff_status=None)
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


def test_empty_or_non_text_baseline_raw_state_is_not_treated_as_complete():
    for bad_raw in ("", 0, False, 123):
        prefix = copy.deepcopy(ledger()[:20])
        baseline = prefix[0]["runs"][0]
        baseline["code_state_raw_sha256"] = bad_raw
        baseline["diff"]["code_state_raw_sha256"] = bad_raw
        with pytest.raises(D.D3CFeatureError, match="raw code state"):
            online(prefix, 20)
        with pytest.raises(D.D3CFeatureError, match="raw code state"):
            online(prefix, 20, provenance={"code_state_sha256": None}, diff_status="refused")


def test_prior_not_run_and_controlled_skip_rows_are_validated():
    prefix = copy.deepcopy(ledger()[:20])
    prefix[3]["runs"][0]["code_state_raw_sha256"] = None
    prefix[3]["runs"][0]["diff"]["code_state_raw_sha256"] = None
    with pytest.raises(D.D3CFeatureError, match="raw code state"):
        online(prefix, 20)

    prefix = copy.deepcopy(ledger()[:20])
    prefix[3]["runs"][0]["code_state_sha256"] = 123
    prefix[3]["runs"][0]["diff"]["code_state_sha256"] = 123
    with pytest.raises(D.D3CFeatureError, match="text candidate code state"):
        online(prefix, 20)

    prefix = copy.deepcopy(ledger()[:20])
    prefix[3]["runs"][0]["code_state_sha256"] = "NEVER_SEEN"
    prefix[3]["runs"][0]["diff"]["code_state_sha256"] = "NEVER_SEEN"
    with pytest.raises(D.D3CFeatureError, match="duplicate flag disagrees"):
        online(prefix, 20)

    prefix = copy.deepcopy(ledger()[:20])
    prefix[3]["runs"][0]["code_state_sha256"] = "K1"
    prefix[3]["runs"][0]["diff"]["code_state_sha256"] = "K1"
    with pytest.raises(D.D3CFeatureError, match="duplicate flag disagrees"):
        online(prefix, 20)

    prefix = copy.deepcopy(ledger()[:20])
    skip = prefix[10]
    skip["rule_layer"] = {"rule": "rule_noop"}
    skip["diff_application"]["status"] = "inert"
    skip["diff_application"]["provenance"] = {"code_state_sha256": "K6", "code_state_raw_sha256": None}
    with pytest.raises(D.D3CFeatureError, match="raw code state"):
        online(prefix, 20)

    prefix = copy.deepcopy(ledger()[:20])
    skip = prefix[10]
    skip["rule_layer"] = {"rule": "rule_noop"}
    skip["diff_application"]["status"] = "inert"
    skip["diff_application"]["provenance"] = {"code_state_sha256": 123, "code_state_raw_sha256": "K6r"}
    with pytest.raises(D.D3CFeatureError, match="text candidate code state"):
        online(prefix, 20)

    prefix = copy.deepcopy(ledger()[:20])
    skip = prefix[10]
    skip["rule_layer"] = {"rule": "rule_noop"}
    skip["diff_application"]["status"] = "applied"
    skip["diff_application"]["provenance"] = {"code_state_sha256": "K6", "code_state_raw_sha256": "K6r"}
    with pytest.raises(D.D3CFeatureError, match="applied status disagrees"):
        online(prefix, 20)

    prefix = copy.deepcopy(ledger()[:20])
    skip = prefix[10]
    skip["rule_layer"] = {"rule": "rule_duplicate"}
    skip["diff_application"]["status"] = "duplicate"
    skip["diff_application"]["provenance"] = {"code_state_sha256": "K6", "code_state_raw_sha256": "K6r"}
    with pytest.raises(D.D3CFeatureError, match="duplicate (flag|status) disagrees"):
        online(prefix, 20)

    prefix = copy.deepcopy(ledger()[:20])
    prefix[10]["rule_layer"] = {"rule": "rule_noop"}
    prefix[10]["diff_application"]["status"] = None
    prefix[10]["diff_application"]["provenance"] = {"code_state_sha256": "K6", "code_state_raw_sha256": "K6r"}
    with pytest.raises(D.D3CFeatureError, match="missing or unknown diff status"):
        online(prefix, 20)

    prefix = copy.deepcopy(ledger()[:20])
    prefix[1]["diff_application"] = {"status": "applied", "provenance": []}
    with pytest.raises(D.D3CFeatureError, match="provenance must be an object"):
        online(prefix, 20)

    prefix = copy.deepcopy(ledger()[:20])
    prefix[10]["diff_application"]["provenance"] = []
    with pytest.raises(D.D3CFeatureError, match="provenance must be an object"):
        online(prefix, 20)


def test_non_text_prior_and_current_code_states_are_refused():
    prefix = copy.deepcopy(ledger()[:20])
    prior = prefix[1]["runs"][0]
    prior["code_state_raw_sha256"] = 123
    prior["diff"]["code_state_raw_sha256"] = 123
    with pytest.raises(D.D3CFeatureError, match="raw code state"):
        online(prefix, 20)

    prefix = copy.deepcopy(ledger()[:20])
    prior = prefix[1]["runs"][0]
    prior["code_state_sha256"] = 123
    prior["diff"]["code_state_sha256"] = 123
    with pytest.raises(D.D3CFeatureError, match="text candidate code state"):
        online(prefix, 20)

    with pytest.raises(D.D3CFeatureError, match="candidate code state must be text"):
        online(ledger()[:20], 20, provenance={"code_state_sha256": 123,
                                              "code_state_raw_sha256": "Cr"})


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
    with pytest.raises(D.D3CFeatureError, match="duplicate diff status disagrees"):
        D.build_online_t1(prefix, campaign_id=CAMPAIGN, node=NODE, spec_suite=SUITE,
                          metric_direction="maximize", sigma_node=SIGMA, step=20, proposal_diff=DIFF,
                          provenance={"code_state_sha256": "K16", "code_state_raw_sha256": "K16r"},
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


def oracle_ledger(wave):
    """A G.5-shaped ledger plus the raw D.3c controlled-skip records."""
    suffix = f"w{wave}"
    baseline, baseline_raw = f"B{suffix}", f"B{suffix}r"
    kept, kept_raw = f"K{suffix}", f"K{suffix}r"
    discarded, discarded_raw = f"D2{suffix}", f"D2{suffix}r"
    divergent, divergent_raw = f"V{suffix}", f"V{suffix}r"
    current, current_raw = f"D7{suffix}", f"D7{suffix}r"

    def run(state, raw, *, incumbent=None, executed=True):
        record = {"executed": executed, "code_state_sha256": state, "code_state_raw_sha256": raw,
                  "diff": {"code_state_sha256": state, "code_state_raw_sha256": raw}}
        if incumbent is not None:
            record["incumbent_code_state_sha256"] = incumbent
        return record

    def entry(step, decision, *, state=None, raw=None, value=None, best=0.45, status="applied",
              rule=None, incumbent=None, executed=True):
        item = {"schema": LEDGER_SCHEMA, "step": step, "decision": decision, "best_after": best,
                "proposal": {"diff": f"--- a/train.py\n+++ b/train.py\n@@ wave {wave} step {step}\n"
                                      f"-LEARNING_RATE = 0.1\n+LEARNING_RATE = 0.{step}\n"},
                "diff_application": {"status": status, "provenance": {
                    "code_state_sha256": state, "code_state_raw_sha256": raw}}}
        if rule is not None:
            item["rule_layer"] = {"rule": rule}
        if executed:
            item["runs"] = [run(state, raw, incumbent=incumbent)]
        else:
            item["runs"] = []
        if decision == "kept":
            item["final_outcome"] = {"kind": "ok", "value": value}
        elif decision == "discarded":
            item["final_outcome"] = {"kind": "ok", "value": value}
        elif decision == "discarded_divergent":
            item["final_outcome"] = {"kind": "divergent"}
        return item

    return [
        {"schema": LEDGER_SCHEMA, "step": 0, "decision": "baseline", "best_after": 0.40,
         "runs": [run(baseline, baseline_raw)], "final_outcome": {"kind": "ok", "value": 0.40}},
        entry(1, "kept", state=kept, raw=kept_raw, value=0.45, incumbent=baseline),
        entry(2, "discarded", state=discarded, raw=discarded_raw, value=0.40, incumbent=kept),
        entry(3, "skipped", state=kept, raw=kept_raw, status="inert", rule="rule_noop", executed=False),
        entry(4, "skipped", state=discarded, raw=discarded_raw, status="duplicate",
              rule="rule_duplicate", executed=False),
        entry(5, "skipped", state=f"P{suffix}", raw=f"P{suffix}r", executed=False),
        entry(6, "discarded_divergent", state=divergent, raw=divergent_raw, incumbent=kept),
        entry(7, "discarded", state=current, raw=current_raw, value=0.43, incumbent=kept),
    ]


def normalize_oracle_ledger(entries):
    """Independent offline normalization of controlled skips to G.5 table rows."""
    normalized = copy.deepcopy(entries)
    for item in normalized[1:]:
        if item["decision"] != "skipped":
            continue
        rule = (item.get("rule_layer") or {}).get("rule")
        if rule == "rule_noop":
            item["decision"] = "not_run_inert"
        elif rule == "rule_duplicate":
            item["decision"] = "not_run_duplicate"
        else:
            continue
        provenance = item["diff_application"]["provenance"]
        item["runs"] = [{"executed": False,
                         "code_state_sha256": provenance["code_state_sha256"],
                         "code_state_raw_sha256": provenance["code_state_raw_sha256"],
                         "diff": dict(provenance)}]
    return normalized


def test_online_matches_actual_node_rows_bytes_for_controlled_skips(monkeypatch):
    """Independent oracle through g5_assemble.node_rows, not the online history mapper."""
    from sweep2.t1_tasl import g5_assemble as GA

    # This oracle deliberately routes D.3c controlled-skip ledgers through the
    # G.5 row assembler.  Use the explicit D.3c featurizer entry point; the G.5
    # entry point must refuse diff_application (D3C-B1).
    monkeypatch.setattr(GA.F, "featurize_ledger", GA.F.featurize_d3c_ledger)
    spec = json.loads((Path(__file__).resolve().parents[2] / "sweep2/t1_tasl/g5_tasl_spec.json").read_text())
    spec["instances"]["seeds"] = [5101, 5102]
    spec["memory"]["modes"] = ["history"]
    spec["campaign"]["W"] = 80
    spec["campaign"]["W_semantics"] = "manager_calls"
    monkeypatch.setattr(GA.J, "WAVE_INSTANCES", {1: [1], 2: [2]})

    raw = {1: oracle_ledger(1), 2: oracle_ledger(2)}
    normalized = {wave: normalize_oracle_ledger(entries) for wave, entries in raw.items()}
    ledgers = {wave: {f"instance_{wave}_history": [json.dumps(item) for item in entries]}
               for wave, entries in normalized.items()}
    plans, units = {}, set()
    for wave, entries in normalized.items():
        incumbent = entries[0]["runs"][0]["code_state_sha256"]
        units.add(incumbent)
        groups = []
        for item in entries[1:]:
            if item["decision"] not in GA.J.RAN:
                continue
            candidate = item["runs"][-1]["code_state_sha256"]
            groups.append({"parent_state": incumbent, "candidate_state": candidate,
                           "parent_unit": incumbent, "candidate_unit": candidate,
                           "group": f"wave{wave}-step{item['step']}"})
            units.update((incumbent, candidate))
            if item["decision"] == "kept":
                incumbent = candidate
        plans[wave] = {"groups": groups}
    label_seeds = [7001, 7002]
    data = {"ledgers": ledgers, "plans": plans,
            "values": {(unit, seed): ("ok", 0.5) for unit in units for seed in label_seeds},
            "seeds": {"label": label_seeds, "evaluation": []}}
    result = GA.node_rows(spec, NODE, data, {"sign": 1.0, "suite": SUITE}, SIGMA,
                          "traindev", "neg_inf")
    campaign = f"g5.history:{NODE}__s5101"
    offline = next(row for row in result["table"] if row["proposal_id"] == f"{campaign}:t007")
    offline_history = []
    for row in result["table"]:
        if row["proposal_id"].startswith(campaign + ":") and row["budget_index"] < 7:
            delta = "-Infinity" if row["decision"] == "discarded_divergent" else row["delta_hat"]
            offline_history.append({"proposal_id": row["proposal_id"], "budget_index": row["budget_index"],
                                    "decision": row["decision"], "delta_hat": delta})

    live = D.build_online_t1(
        raw[1][:7], campaign_id=campaign, node=NODE, spec_suite=SUITE, metric_direction="maximize",
        sigma_node=SIGMA, step=7, proposal_diff=raw[1][7]["proposal"]["diff"],
        provenance=raw[1][7]["diff_application"]["provenance"], model_digest=MODEL_DIGEST,
        diff_status="applied", tokenizers=TOKS)
    assert live is not None
    assert [row["budget_index"] for row in live.history_rows] == [1, 2, 3, 4, 6]
    assert [row["decision"] for row in live.history_rows] == ["kept", "discarded", "not_run_inert",
                                                               "not_run_duplicate", "discarded_divergent"]
    assert len(offline_history) == len(live.history_rows)
    for online_row, offline_row in zip(live.history_rows, offline_history):
        assert online_row["proposal_id"] == offline_row["proposal_id"]
        assert online_row["budget_index"] == offline_row["budget_index"]
        assert online_row["decision"] == offline_row["decision"]
        if online_row["decision"] == "discarded_divergent":
            assert online_row["delta_hat"] == offline_row["delta_hat"] == "-Infinity"
        else:
            assert online_row["delta_hat"] == pytest.approx(offline_row["delta_hat"])
    assert same(live.row["features"], offline["features"])
    expected_features_bytes = json.dumps(
        {key: None if isinstance(value, float) and math.isnan(value) else value
         for key, value in offline["features"].items()}, sort_keys=True, allow_nan=False).encode("utf-8")
    assert live.features_bytes == expected_features_bytes
    offline_prompt = S1.t1_prompt(
        offline, offline_history, {"metric_direction": "maximize", "gate_suite": "MLGym", "sigma_node": SIGMA},
        budget_w=80, tokenizers=TOKS, diff=offline[S1.DIFF_FIELD],
        diff_sha256_expected=offline[S1.DIFF_SHA_FIELD], group=offline["proposal_id"])
    assert S.render_text(live.prompt) == S.render_text(offline_prompt)
    assert live.prompt.meta == offline_prompt.meta
    assert live.prompt_bytes == D.prompt_bytes(offline_prompt)
    assert live.model_input_bytes == D._sidecar_request_bytes({
        "node": NODE, "features": offline["features"],
        "prompt": {"state": offline_prompt.state, "proposal": offline_prompt.proposal}})
    assert live.cache_key == D.model_input_cache_key(offline, offline_prompt, model_digest=MODEL_DIGEST)
