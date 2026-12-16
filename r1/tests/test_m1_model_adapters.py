"""Synthetic-fixture tests for the M1 model adapters (compute/20261216-02)."""
from __future__ import annotations

import json
import math

import numpy as np
import pytest

from r1.c3 import m1_model_adapters as M
from r1.c3.m1_adapters import (
    CATEGORY_IDS,
    CATEGORY_OPTIONS,
    M1AdapterError,
    M1TruncatedEdit,
    NO_EDIT_PROPOSAL,
    option_labels,
)
from r1.c3.train.types import BIN_OPTIONS, QUESTION, DecisionPrompt

PROBS = [0.25, 0.10, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.10, 0.10, 0.075, 0.075]
assert math.isclose(sum(PROBS), 1.0)
PROB_MAP = {i: PROBS[i] for i in CATEGORY_IDS}
LOGITS = {i: float(i - 5) for i in CATEGORY_IDS}


def prompt(edit: str = "set learning_rate from 0.01 to 0.001", *, with_options: bool = False) -> DecisionPrompt:
    return DecisionPrompt(
        state="Task digits_mlp; budget 20 runs used; incumbent 0.8123.",
        proposal=edit,
        question=QUESTION,
        options=BIN_OPTIONS,
        group="g1",
        meta={"proposal_id": "p-1", "split": "dev", "private_label": "SECRET"},
    )


def test_model_specs_pin_exact_public_revisions():
    assert M.MODEL_SPECS["d3-mini"]["revision"] == "df99bf4ca4418bc6908ee68e9b7479af1f3b8800"
    assert M.MODEL_SPECS["d3-ultra"]["revision"] == "3ac9ff15579ca9193a0d44f4fa9056f2ea62731d"
    assert M.MODEL_SPECS["glide-27b"]["revision"] == "061c7d4312670f98261c007f5fd24851a64124dc"
    assert M.MODEL_SPECS["nemotron-3.5-lightning"]["revision"] == "a9904d24bcc1d289a1950fa9d2b978c47cf903b9"
    assert all(not spec["gated"] for spec in M.MODEL_SPECS.values())
    assert len({s["repo"] for s in M.MODEL_SPECS.values()}) == 4
    for spec in M.MODEL_SPECS.values():
        assert spec["weight_bytes"] > 0 and spec["repo_bytes"] >= spec["weight_bytes"]


@pytest.mark.parametrize("model_id", ["d3-mini", "d3-ultra", "glide-27b"])
def test_structured_adapter_maps_by_category_id_not_option_position(model_id):
    adapter = M.StructuredChoiceAdapter(model_id)
    transport = M.make_structured_fixture_transport(PROB_MAP, reverse_keys=True)
    out = adapter.forecast(prompt(), transport)
    got = np.array(out["with_edit_distribution"])
    assert got.shape == (12,)
    assert np.allclose(got, PROBS)
    assert got[0] == PROBS[0]  # inert bin preserved
    assert math.isclose(float(got.sum()), 1.0, abs_tol=1e-12)
    # Request presents all 12 criteria keyed by category ID in canonical order.
    criteria = out["with_edit_request"]["questions"][adapter.question_key]["criteria"]
    assert list(criteria) == [M.category_key(i) for i in CATEGORY_IDS]
    assert list(criteria.values()) == list(CATEGORY_OPTIONS)
    assert out["with_edit_request"]["meta"]["with_edit"] is True
    assert out["without_edit_request"]["meta"]["with_edit"] is False


def test_option_order_stability_and_presentation():
    perm = (11, 0, 5, 1, 2, 3, 4, 6, 7, 8, 9, 10)
    canonical = M.StructuredChoiceAdapter("d3-mini")
    permuted = M.StructuredChoiceAdapter("d3-mini", option_order=perm)
    transport = M.make_structured_fixture_transport(PROB_MAP, reverse_keys=True)
    a = np.array(canonical.forecast(prompt(), transport)["with_edit_distribution"])
    b = np.array(permuted.forecast(prompt(), transport)["with_edit_distribution"])
    assert np.allclose(a, b)
    criteria = permuted.forecast(prompt(), transport)["with_edit_request"]["questions"][permuted.question_key]["criteria"]
    assert list(criteria) == [M.category_key(i) for i in perm]
    assert list(criteria.values()) == [CATEGORY_OPTIONS[i] for i in perm]
    with pytest.raises(M1AdapterError):
        M.StructuredChoiceAdapter("d3-mini", option_order=tuple(range(11)))
    with pytest.raises(M1AdapterError):
        M.StructuredChoiceAdapter("nemotron-3.5-lightning")


def test_prompt_options_permutation_does_not_change_mapping():
    perm = [11, 3, 0, 7, 1, 9, 2, 8, 4, 10, 5, 6]
    p = DecisionPrompt(state="s", proposal="edit", question=QUESTION,
                       options=option_labels(perm), group="g")
    adapter = M.StructuredChoiceAdapter("glide-27b")
    transport = M.make_structured_fixture_transport(PROB_MAP)
    got = np.array(adapter.forecast(p, transport)["with_edit_distribution"])
    assert np.allclose(got, PROBS)  # still category-ID order, not presented order
    bad = DecisionPrompt(state="s", proposal="edit", question=QUESTION, options=BIN_OPTIONS[:-1], group="g")
    with pytest.raises(M1AdapterError):
        adapter.forecast(bad, transport)


def test_boundaries_and_invalid_structured_responses():
    adapter = M.StructuredChoiceAdapter("d3-mini")
    inert = {i: (1.0 if i == 0 else 0.0) for i in CATEGORY_IDS}
    top = {i: (1.0 if i == 11 else 0.0) for i in CATEGORY_IDS}
    assert adapter.forecast(prompt(), M.make_structured_fixture_transport(inert))["with_edit_distribution"][0] == 1.0
    assert adapter.forecast(prompt(), M.make_structured_fixture_transport(top))["with_edit_distribution"][11] == 1.0
    # Missing category is refused, never padded.
    missing = {i: PROBS[i] for i in CATEGORY_IDS if i != 11}

    def bad_missing(request):
        return {"answers": {adapter.question_key: {"type": "choice",
                "probabilities": {M.category_key(i): missing[i] for i in missing}}}}

    with pytest.raises(M1AdapterError):
        adapter.forecast(prompt(), bad_missing)
    # Non-normalised probabilities refused (no auto-renormalisation beyond the contract tolerance).
    skewed = dict(PROB_MAP)
    skewed[0] = 0.9

    def bad_sum(request):
        return {"answers": {adapter.question_key: {"type": "choice",
                "probabilities": {M.category_key(i): skewed[i] for i in CATEGORY_IDS}}}}

    with pytest.raises(M1AdapterError):
        adapter.forecast(prompt(), bad_sum)
    # Unknown category key refused.
    def bad_key(request):
        return {"answers": {adapter.question_key: {"type": "choice",
                "probabilities": {**{M.category_key(i): PROBS[i] for i in range(11)}, "cat_12": PROBS[11]}}}}

    with pytest.raises(M1AdapterError):
        adapter.forecast(prompt(), bad_key)
    # Contract JSON string response accepted; invalid JSON and duplicate keys refused.
    good_json = json.dumps({"distribution": {str(i): PROBS[i] for i in CATEGORY_IDS}})
    assert np.allclose(adapter.parse_response(good_json), PROBS)
    with pytest.raises(M1AdapterError):
        adapter.parse_response("{not json")
    dup = '{"distribution": {"0": 0.5, "0": 0.5, "1": 0.0}}'
    with pytest.raises(M1AdapterError):
        adapter.parse_response(dup)


def test_edit_pair_and_truncation_refusal_never_calls_transport():
    adapter = M.StructuredChoiceAdapter("d3-mini")
    calls = []

    def transport(request):
        calls.append(request)
        return M.make_structured_fixture_transport(PROB_MAP)(request)

    out = adapter.forecast(prompt("UNIQUE_EDIT_TOKEN: change lr 0.1 -> 0.01"), transport)
    assert len(calls) == 2
    assert "UNIQUE_EDIT_TOKEN" in out["with_edit_text"]
    assert "UNIQUE_EDIT_TOKEN" not in out["without_edit_text"]
    assert NO_EDIT_PROPOSAL in out["without_edit_text"]
    assert "private_label" not in out["without_edit_request"].get("meta", {})
    assert "SECRET" not in json.dumps(out["without_edit_request"])
    assert out["without_edit_request"]["state"].count(NO_EDIT_PROPOSAL) == 1

    for bad in (
        prompt(""),
        prompt("   "),
        prompt("patch ... [truncated]"),
        DecisionPrompt(state="s", proposal="x", question=QUESTION, options=BIN_OPTIONS,
                       meta={"truncated": True, "proposal_id": "p"}),
        DecisionPrompt(state="s", proposal="x", question=QUESTION, options=BIN_OPTIONS,
                       meta={"diff": {"lines_kept": 2, "lines_total": 9}}),
    ):
        before = len(calls)
        with pytest.raises(M1TruncatedEdit):
            adapter.forecast(bad, transport)
        assert len(calls) == before  # refused before any model/transport call


def test_lightning_binding_readout_and_reasoning_mode():
    adapter = M.LightningReadoutAdapter()
    identifiers = {i: f" <cat{i}>" for i in CATEGORY_IDS}
    token_ids = {i: 1000 + i for i in CATEGORY_IDS}
    tokenizer = M.make_fixture_tokenizer([1, 2, 3], token_ids, identifiers, M.DEFAULT_LIGHTNING_PREFIX)
    binding = adapter.bind(tokenizer, identifiers=identifiers, reasoning_mode="reasoning_off")
    assert binding["reasoning_mode"] == "reasoning_off"
    assert binding["prefix"] == M.DEFAULT_LIGHTNING_PREFIX
    assert binding["category_token_ids"]["0"] == 1000
    transport = M.make_logit_fixture_transport(LOGITS)
    out = adapter.forecast(prompt(), binding, transport)
    got = np.array(out["with_edit_distribution"])
    assert got.shape == (12,) and math.isclose(float(got.sum()), 1.0, abs_tol=1e-12)
    assert got[11] > got[0] > 0.0  # inert remains a positive category; logits increase with id
    assert out["reasoning_mode"] == "reasoning_off"
    assert out["with_edit_request"]["category_token_ids"] == binding["category_token_ids"]
    assert out["with_edit_request"]["prefix_token_ids"] == binding["prefix_token_ids"]
    # Mapping and canonical 12-list logits agree; order is fixed, never guessed.
    assert np.allclose(adapter.parse_response({"logits": {str(i): LOGITS[i] for i in CATEGORY_IDS}}, binding), got)
    assert np.allclose(adapter.parse_response({"logits": [LOGITS[i] for i in CATEGORY_IDS]}, binding), got)
    with pytest.raises(M1AdapterError):
        adapter.parse_response({"logits": [LOGITS[i] for i in range(11)]}, binding)
    with pytest.raises(M1AdapterError):
        adapter.parse_response("not json", binding)
    dup = '{"logits": {"0": 1.0, "0": 2.0}}'
    with pytest.raises(M1AdapterError):
        adapter.parse_response(dup, binding)
    # The without-edit request drops the edit clue while keeping the readout binding.
    assert out["without_edit_request"]["meta"]["with_edit"] is False
    assert "set learning_rate" not in out["without_edit_text"]


def test_lightning_incompatible_interface_is_refused():
    adapter = M.LightningReadoutAdapter()
    identifiers = {i: f" <cat{i}>" for i in CATEGORY_IDS}
    token_ids = {i: 1000 + i for i in CATEGORY_IDS}
    tokenizer = M.make_fixture_tokenizer([1, 2, 3], token_ids, identifiers, M.DEFAULT_LIGHTNING_PREFIX)
    with pytest.raises(M1AdapterError):
        adapter.bind(tokenizer, prefix="", identifiers=identifiers, reasoning_mode="reasoning_off")
    with pytest.raises(M1AdapterError):
        adapter.bind(tokenizer, identifiers=identifiers, reasoning_mode="")  # reasoning mode must be recorded
    missing = {i: identifiers[i] for i in range(11)}
    with pytest.raises(M1AdapterError):
        adapter.bind(tokenizer, identifiers=missing, reasoning_mode="reasoning_off")
    # Multi-token identifier (fixture tokenizer returns prefix + two tokens).
    def multi_tok(text):
        if text == M.DEFAULT_LIGHTNING_PREFIX:
            return [1, 2, 3]
        return [1, 2, 3, 7, 8]

    with pytest.raises(M1AdapterError):
        adapter.bind(multi_tok, identifiers=identifiers, reasoning_mode="reasoning_off")
    # Duplicate token ids across categories.
    dup_ids = {i: 1000 for i in CATEGORY_IDS}
    dup_tok = M.make_fixture_tokenizer([1, 2, 3], dup_ids, identifiers, M.DEFAULT_LIGHTNING_PREFIX)
    with pytest.raises(M1AdapterError):
        adapter.bind(dup_tok, identifiers=identifiers, reasoning_mode="reasoning_off")
    # Unverified or wrong binding cannot be used for readout.
    good = adapter.bind(tokenizer, identifiers=identifiers, reasoning_mode="reasoning_off")
    with pytest.raises(M1AdapterError):
        adapter.parse_response({"logits": {str(i): 1.0 for i in CATEGORY_IDS}},
                               {k: v for k, v in good.items() if k != "reasoning_mode"})
