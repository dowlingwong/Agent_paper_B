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


def _chat_wrapper(text: str) -> str:
    return "<|im_start|>user\n" + text + "<|im_end|>\n<|im_start|>assistant\n<think></think>"


def _char_tokenizer(text: str) -> list[int]:
    return [ord(ch) for ch in text]


def _letters() -> dict[int, str]:
    return {i: chr(ord("A") + i) for i in CATEGORY_IDS}


def test_lightning_chat_template_binding_renders_identifiers_and_prefix_suffix():
    adapter = M.LightningReadoutAdapter()
    identifiers = _letters()
    binding = adapter.bind(_char_tokenizer, identifiers=identifiers, reasoning_mode="reasoning_off",
                           render_chat=_chat_wrapper)  # default input_mode is chat_template
    assert binding["input_mode"] == "chat_template"
    assert binding["identifiers"] == {str(i): identifiers[i] for i in CATEGORY_IDS}
    assert binding["chat_template_prefix"].startswith("<|im_start|>user\n")
    assert binding["chat_template_suffix"].endswith("<think></think>")
    assert binding["reasoning_mode"] == "reasoning_off"
    assert binding["prefix"] == M.DEFAULT_LIGHTNING_PREFIX
    assert binding["category_token_ids"] == {str(i): ord(identifiers[i]) for i in CATEGORY_IDS}
    transport = M.make_logit_fixture_transport(LOGITS)
    out = adapter.forecast(prompt(), binding, transport)
    got = np.array(out["with_edit_distribution"])
    assert got.shape == (12,) and math.isclose(float(got.sum()), 1.0, abs_tol=1e-12)
    assert got[11] > got[0] > 0.0
    assert out["reasoning_mode"] == "reasoning_off" and out["input_mode"] == "chat_template"
    for request in (out["with_edit_request"], out["without_edit_request"]):
        text = request["prompt"]
        assert text.endswith(binding["prefix"])
        full_ids = _char_tokenizer(text)
        prefix_ids = binding["prefix_token_ids"]
        assert full_ids[-len(prefix_ids):] == prefix_ids
        assert request["prefix_token_ids"] == prefix_ids
        lines = [line for line in text.splitlines() if line.startswith(tuple(identifiers.values()))]
        for cid in CATEGORY_IDS:
            line = f"{identifiers[cid]}: {CATEGORY_OPTIONS[cid]}"
            assert lines.count(line) == 1
            assert text.splitlines().count(line) == 1
        assert request["category_token_ids"] == binding["category_token_ids"]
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
    assert out["without_edit_request"]["meta"]["with_edit"] is False
    assert "set learning_rate" not in out["without_edit_text"]


def test_lightning_permuted_identifiers_map_back_to_same_category():
    adapter = M.LightningReadoutAdapter()
    permuted = {i: chr(ord("A") + (11 - i)) for i in CATEGORY_IDS}
    binding = adapter.bind(_char_tokenizer, identifiers=permuted, reasoning_mode="reasoning_off",
                           render_chat=_chat_wrapper)
    for cid in CATEGORY_IDS:
        assert binding["category_token_ids"][str(cid)] == ord(permuted[cid])
    transport = M.make_logit_fixture_transport(LOGITS)
    out = adapter.forecast(prompt(), binding, transport)
    expected = np.array([np.exp(LOGITS[i] - max(LOGITS.values())) for i in CATEGORY_IDS], dtype=float)
    expected = expected / expected.sum()
    assert np.allclose(out["with_edit_distribution"], expected)
    lines = [line for line in out["with_edit_request"]["prompt"].splitlines()
             if ": " in line and line.split(": ", 1)[0] in permuted.values()]
    assert len(lines) == 12
    for cid in CATEGORY_IDS:
        assert lines.count(f"{permuted[cid]}: {CATEGORY_OPTIONS[cid]}") == 1
    # A model whose logits are read at the bound category token IDs maps back to the category.
    token_logits = {tok: 0.0 for tok in binding["category_token_ids"].values()}
    token_logits[ord(permuted[7])] = 10.0
    by_category = {str(cid): token_logits[binding["category_token_ids"][str(cid)]] for cid in CATEGORY_IDS}
    dist = adapter.parse_response({"logits": by_category}, binding)
    assert int(np.argmax(dist)) == 7


def test_lightning_binding_readout_and_reasoning_mode():
    adapter = M.LightningReadoutAdapter()
    identifiers = {i: f" <cat{i}>" for i in CATEGORY_IDS}
    token_ids = {i: 1000 + i for i in CATEGORY_IDS}
    tokenizer = M.make_fixture_tokenizer([1, 2, 3], token_ids, identifiers, M.DEFAULT_LIGHTNING_PREFIX)
    binding = adapter.bind(tokenizer, identifiers=identifiers, reasoning_mode="reasoning_off",
                           input_mode="raw_prefix")
    assert binding["reasoning_mode"] == "reasoning_off" and binding["input_mode"] == "raw_prefix"
    assert binding["prefix"] == M.DEFAULT_LIGHTNING_PREFIX
    assert binding["category_token_ids"]["0"] == 1000
    transport = M.make_logit_fixture_transport(LOGITS)
    out = adapter.forecast(prompt(), binding, transport)
    got = np.array(out["with_edit_distribution"])
    assert got.shape == (12,) and math.isclose(float(got.sum()), 1.0, abs_tol=1e-12)
    assert got[11] > got[0] > 0.0
    assert out["reasoning_mode"] == "reasoning_off" and out["input_mode"] == "raw_prefix"
    assert out["with_edit_request"]["category_token_ids"] == binding["category_token_ids"]
    assert out["with_edit_request"]["prefix_token_ids"] == binding["prefix_token_ids"]
    assert out["with_edit_request"]["prompt"].endswith(binding["prefix"])
    assert out["without_edit_request"]["meta"]["with_edit"] is False
    assert "set learning_rate" not in out["without_edit_text"]


def test_lightning_incompatible_interface_is_refused():
    adapter = M.LightningReadoutAdapter()
    identifiers = {i: f" <cat{i}>" for i in CATEGORY_IDS}
    token_ids = {i: 1000 + i for i in CATEGORY_IDS}
    tokenizer = M.make_fixture_tokenizer([1, 2, 3], token_ids, identifiers, M.DEFAULT_LIGHTNING_PREFIX)
    # Chat-template mode is the default and requires the renderer; raw mode must be explicit.
    with pytest.raises(M1AdapterError, match="chat_template"):
        adapter.bind(tokenizer, identifiers=identifiers, reasoning_mode="reasoning_off")
    with pytest.raises(M1AdapterError):
        adapter.bind(tokenizer, prefix="", identifiers=identifiers, reasoning_mode="reasoning_off",
                     input_mode="raw_prefix")
    with pytest.raises(M1AdapterError):
        adapter.bind(tokenizer, identifiers=identifiers, reasoning_mode="")
    missing = {i: identifiers[i] for i in range(11)}
    with pytest.raises(M1AdapterError):
        adapter.bind(tokenizer, identifiers=missing, reasoning_mode="reasoning_off", input_mode="raw_prefix")

    def multi_tok(text):
        if text == M.DEFAULT_LIGHTNING_PREFIX:
            return [1, 2, 3]
        return [1, 2, 3, 7, 8]

    with pytest.raises(M1AdapterError):
        adapter.bind(multi_tok, identifiers=identifiers, reasoning_mode="reasoning_off", input_mode="raw_prefix")
    dup_ids = {i: 1000 for i in CATEGORY_IDS}
    dup_tok = M.make_fixture_tokenizer([1, 2, 3], dup_ids, identifiers, M.DEFAULT_LIGHTNING_PREFIX)
    with pytest.raises(M1AdapterError):
        adapter.bind(dup_tok, identifiers=identifiers, reasoning_mode="reasoning_off", input_mode="raw_prefix")
    good = adapter.bind(tokenizer, identifiers=identifiers, reasoning_mode="reasoning_off", input_mode="raw_prefix")
    with pytest.raises(M1AdapterError):
        adapter.parse_response({"logits": {str(i): 1.0 for i in CATEGORY_IDS}},
                               {k: v for k, v in good.items() if k != "reasoning_mode"})
    with pytest.raises(M1AdapterError):
        adapter.parse_response({"logits": {str(i): 1.0 for i in CATEGORY_IDS}},
                               {k: v for k, v in good.items() if k != "input_mode"})
    with pytest.raises(M1AdapterError):
        adapter.parse_response({"logits": {str(i): 1.0 for i in CATEGORY_IDS}},
                               {k: v for k, v in good.items() if k != "identifiers"})
    # Chat-template binding verifies the final token boundary and wrapper linearity.
    def bad_prefix_tokenizer(text):
        if text.endswith(M.DEFAULT_LIGHTNING_PREFIX):
            return [7, 8, 9]  # not M.DEFAULT_LIGHTNING_PREFIX token ids [1,2,3] at binding time
        return [1, 2, 3]
    with pytest.raises(M1AdapterError):
        adapter.bind(bad_prefix_tokenizer, identifiers=identifiers, reasoning_mode="reasoning_off",
                     render_chat=_chat_wrapper)
    with pytest.raises(M1AdapterError, match="exactly once"):
        adapter.bind(_char_tokenizer, identifiers=_letters(), reasoning_mode="reasoning_off",
                     render_chat=lambda text: "no placeholder")
    with pytest.raises(M1AdapterError, match="fixed wrapper"):
        adapter.bind(_char_tokenizer, identifiers=_letters(), reasoning_mode="reasoning_off",
                     render_chat=lambda text: "pre" + text + "post" if text.startswith("__M1_USER") else "other")
    with pytest.raises(M1AdapterError, match="chat_template"):
        adapter.bind(_char_tokenizer, identifiers=_letters(), reasoning_mode="reasoning_off",
                     input_mode="chat_template")
    # A binding whose identifiers are malformed or absent cannot render options.
    binding = adapter.bind(_char_tokenizer, identifiers=_letters(), reasoning_mode="reasoning_off",
                           render_chat=_chat_wrapper)
    for bad_ids in ({"0": "A", "1": "A"}, {"0": "A\n"}):
        bad = dict(binding)
        bad["identifiers"] = {**binding["identifiers"], **bad_ids}
        with pytest.raises(M1AdapterError):
            adapter.render_request(prompt(), bad)
    bad = dict(binding)
    bad["identifiers"] = {k: v for k, v in binding["identifiers"].items() if k != "0"}
    with pytest.raises(M1AdapterError):
        adapter.render_request(prompt(), bad)


def _structured_one_hot(cid: int) -> dict:
    return {"answers": {M.DEFAULT_QUESTION_KEY: {
        "type": "choice",
        "probabilities": {M.category_key(i): (1.0 if i == cid else 0.0) for i in CATEGORY_IDS},
    }}}


def test_known_answer_check_passes_obvious_answers_and_refuses_bad_models():
    adapter = M.StructuredChoiceAdapter("d3-mini")
    expected_sequence = list(M.known_answer_check.__globals__["KNOWN_ANSWER_EXPECTED"])
    calls = []

    def good_structured(request):
        cid = expected_sequence[len(calls)]
        calls.append(cid)
        return _structured_one_hot(cid)

    result = adapter.known_answer_check(good_structured)
    assert result["passed"] is True and result["requests"] == 3 and len(calls) == 3
    # A model that always prefers one category/letter is caught.
    with pytest.raises(M1AdapterError, match="refused"):
        adapter.known_answer_check(lambda request: _structured_one_hot(8))
    # Equal vectors across the three requests are refused even when each is a valid distribution.
    with pytest.raises(M1AdapterError, match="equal"):
        adapter.known_answer_check(
            lambda request: {"answers": {M.DEFAULT_QUESTION_KEY: {
                "type": "choice",
                "probabilities": {M.category_key(i): 1.0 / 12.0 for i in CATEGORY_IDS}}}})

    # Lightning adapter uses the same function (with its binding) and makes exactly three requests.
    lightning = M.LightningReadoutAdapter()
    binding = lightning.bind(_char_tokenizer, identifiers=_letters(), reasoning_mode="reasoning_off",
                             render_chat=_chat_wrapper)
    lightning_calls = []

    def good_lightning(request):
        cid = expected_sequence[len(lightning_calls) % len(expected_sequence)]
        lightning_calls.append(cid)
        return {"logits": {str(i): (20.0 if i == cid else 0.0) for i in CATEGORY_IDS}}

    out = M.known_answer_check(lightning, good_lightning, binding=binding)
    assert out["passed"] is True and len(lightning_calls) == 3
    assert lightning.known_answer_check(good_lightning, binding)["passed"] is True

    def always_one_letter(request):
        # Always prefers category 8 (letter I) regardless of the prompt.
        return {"logits": {str(i): (20.0 if i == 8 else 0.0) for i in CATEGORY_IDS}}

    with pytest.raises(M1AdapterError, match="refused"):
        M.known_answer_check(lightning, always_one_letter, binding=binding)
