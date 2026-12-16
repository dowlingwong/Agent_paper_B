"""Synthetic-fixture tests for the M1 adapter contract (local/20261216-03 part C)."""
from __future__ import annotations

import json
import math

import numpy as np
import pytest

from r1.c3 import m1_adapters as A
from r1.c3.labels import BIN_NAMES
from r1.c3.train.types import BIN_OPTIONS, QUESTION, DecisionPrompt


def probs():
    vals = [0.25, 0.10, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.10, 0.10, 0.075, 0.075]
    assert math.isclose(sum(vals), 1.0)
    return vals


def test_categories_by_id_and_inert_bin():
    assert A.CATEGORY_IDS == tuple(range(12))
    assert len(A.CATEGORY_OPTIONS) == 12 and len(set(A.CATEGORY_OPTIONS)) == 12
    assert A.CATEGORY_OPTIONS == BIN_OPTIONS
    assert A.CATEGORY_NAMES == tuple(BIN_NAMES)
    assert A.CATEGORY_NAMES[0] == "inert" and len(A.CATEGORY_NAMES[1:]) == 11
    assert A.CATEGORY_OPTIONS[0] == "no effect: the edit leaves the active configuration unchanged"
    assert A.category_id(0) == 0 and A.category_id(11) == 11
    assert A.category_id("0") == 0 and A.category_id("11") == 11
    for bad in (-1, 12, True, False, 1.0, "00", "01", "+1", " 1", ""):
        with pytest.raises(A.M1AdapterError):
            A.category_id(bad)
    with pytest.raises(A.M1AdapterError):
        A.option_labels([0] * 12)
    with pytest.raises(A.M1AdapterError):
        A.option_labels(list(range(11)))
    perm = [11, 0, 5, 1, 2, 3, 4, 6, 7, 8, 9, 10]
    assert A.option_labels(perm) == tuple(BIN_OPTIONS[i] for i in perm)


def test_distribution_maps_by_category_id_not_option_order():
    p = probs()
    mapping = {str(i): p[i] for i in range(12)}
    list_canonical = [{"category_id": i, "probability": p[i]} for i in range(12)]
    order = [11, 3, 0, 7, 1, 9, 2, 8, 4, 10, 5, 6]
    list_shuffled = [{"category_id": i, "probability": p[i]} for i in order]
    for raw in (mapping, list_canonical, list_shuffled):
        got = A.distribution_from_id_map(raw)
        assert got.shape == (12,)
        assert np.allclose(got, np.array(p))
        assert got[0] == p[0]  # inert bin preserved, not zeroed or renormalised away
        assert math.isclose(float(got.sum()), 1.0, abs_tol=1e-12)
    # full JSON contract, both shapes and arbitrary order
    obj_map = {"distribution": mapping}
    obj_list = {"distribution": list_shuffled}
    assert np.allclose(A.parse_structured_distribution(json.dumps(obj_map)), p)
    assert np.allclose(A.parse_structured_distribution(json.dumps(obj_list)), p)


def test_normalisation_and_boundary_cases():
    # exact boundary mass on inert, and on the top interval
    inert_only = A.distribution_from_id_map({str(i): (1.0 if i == 0 else 0.0) for i in range(12)})
    assert inert_only[0] == 1.0 and list(inert_only[1:]) == [0.0] * 11
    top_only = A.distribution_from_id_map({str(i): (1.0 if i == 11 else 0.0) for i in range(12)})
    assert top_only[11] == 1.0 and top_only[0] == 0.0
    # within tolerance accepted and normalised; outside rejected
    near = {str(i): (0.9505 if i == 0 else 0.05 if i == 1 else 0.0) for i in range(12)}
    got = A.distribution_from_id_map(near)
    assert math.isclose(float(got.sum()), 1.0, abs_tol=1e-12)
    for bad in (
        {str(i): (1.01 if i == 0 else 0.0) for i in range(12)},
        {str(i): (-0.01 if i == 0 else 0.0) for i in range(12)},
        {str(i): (1.0 if i == 0 else 0.0) for i in range(11)},              # missing 11: no padding
        {**{str(i): 0.0 for i in range(12)}, "12": 1.0},                      # extra id
        {**{str(i): 0.0 for i in range(12)}, "nan": 1.0},
        {str(i): 0.0 for i in range(12)},                                     # zero sum
        {str(i): True for i in range(12)},
        {str(i): float("nan") for i in range(12)},
        {str(i): float("inf") for i in range(12)},
    ):
        with pytest.raises(A.M1AdapterError):
            A.distribution_from_id_map(bad)
    # duplicate list IDs rejected
    dup = [{"category_id": 0, "probability": 0.5}, {"category_id": 0, "probability": 0.5}] + [
        {"category_id": i, "probability": 0.0} for i in range(1, 12)]
    with pytest.raises(A.M1AdapterError):
        A.distribution_from_id_map(dup)
    # probability > 1 even if another compensates is rejected by range check
    with pytest.raises(A.M1AdapterError):
        A.distribution_from_id_map({**{str(i): 0.0 for i in range(12)}, "0": 1.2, "1": -0.2})


def test_invalid_json_failures():
    p = probs()
    good = {"distribution": {str(i): p[i] for i in range(12)}}
    for text in ("", "   ", "not json", "[]", '"text"', "{", "{}", json.dumps({"dist": good["distribution"]}),
                 json.dumps({**good, "extra": 1})):
        with pytest.raises(A.M1AdapterError):
            A.parse_structured_distribution(text)
    # duplicate JSON keys must not be silently resolved
    body = json.dumps(good["distribution"])
    dup_text = '{"distribution": {"0": 0.5, "0": 0.5, ' + body[len('{"0": 0.25'):]
    with pytest.raises(A.M1InvalidJSON):
        A.parse_structured_distribution(dup_text)
    # NaN/Infinity JSON literals refused
    nan_text = json.dumps(good).replace(str(p[0]), "NaN", 1)
    with pytest.raises(A.M1InvalidJSON):
        A.parse_structured_distribution(nan_text)
    # missing bin refused (not padded)
    missing = dict(good["distribution"])
    del missing["11"]
    with pytest.raises(A.M1AdapterError):
        A.parse_structured_distribution(json.dumps({"distribution": missing}))
    # wrong item shape refused
    bad_item = {"distribution": [{"category_id": i, "p": p[i]} for i in range(12)]}
    with pytest.raises(A.M1AdapterError):
        A.parse_structured_distribution(json.dumps(bad_item))


def test_logits_softmax_and_boundaries():
    logits = {str(i): float(i - 5) for i in range(12)}
    got = A.parse_structured_logits(json.dumps({"logits": logits}))
    assert math.isclose(float(got.sum()), 1.0, abs_tol=1e-12)
    assert np.all(got > 0) and got[11] > got[0]
    # option/order independence for list logits
    order = [0, 11, 5, 1, 2, 3, 4, 6, 7, 8, 9, 10]
    lst = [{"category_id": i, "logit": logits[str(i)]} for i in order]
    assert np.allclose(A.parse_structured_logits(json.dumps({"logits": lst})), got)
    # stable huge logits, inert preserved as a category even when tiny/zero
    huge = A.softmax_logits([1000.0, -1000.0] + [0.0] * 10)
    assert math.isclose(float(huge.sum()), 1.0, abs_tol=1e-12) and huge[0] == pytest.approx(1.0)
    for bad in ({str(i): 0.0 for i in range(11)}, {**{str(i): 0.0 for i in range(12)}, "12": 1.0},
                {str(i): float("inf") for i in range(12)}):
        with pytest.raises(A.M1AdapterError):
            A.logits_from_id_map(bad)
    with pytest.raises(A.M1AdapterError):
        A.softmax_logits([1.0] * 11)
    with pytest.raises(A.M1InvalidJSON):
        A.parse_structured_logits("not json")


def _fake_tokenizer(text: str):
    # character-level tokenizer: prefix + single-character identifier -> one extra token
    return [ord(ch) for ch in text]


def _binding():
    ids = {i: chr(ord("a") + i) for i in range(12)}
    return A.verify_single_token_identifiers(_fake_tokenizer, "P", ids, reasoning_mode="off")


def test_lightning_single_token_binding_and_readout():
    binding = _binding()
    assert binding["mode"] == "next_token_logits_common_prefix"
    assert binding["prefix"] == "P" and binding["prefix_token_ids"] == [ord("P")]
    assert binding["reasoning_mode"] == "off"
    assert len(set(binding["category_token_ids"].values())) == 12
    assert "reasoning mode" in binding["note"]
    logits = {str(i): float(i) / 10.0 for i in range(12)}
    got = A.readout_distribution(logits, binding)
    assert math.isclose(float(got.sum()), 1.0, abs_tol=1e-12)
    expected = A.softmax_logits([float(i) / 10.0 for i in range(12)])
    assert np.allclose(got, expected)
    # list form in a different order maps by category id
    order = [11, 0, 3, 5, 1, 2, 4, 6, 7, 8, 9, 10]
    lst = [{"category_id": i, "logit": logits[str(i)]} for i in order]
    assert np.allclose(A.parse_lightning_readout(json.dumps({"logits": lst}), binding), expected)
    # changing the recorded reasoning mode is explicit in the binding, not silently ignored
    binding_think = A.verify_single_token_identifiers(_fake_tokenizer, "P",
                                                      {i: chr(ord("a") + i) for i in range(12)},
                                                      reasoning_mode="on")
    assert binding_think["reasoning_mode"] == "on"
    # invalid bindings / identifiers refused
    with pytest.raises(A.M1AdapterError):
        A.verify_single_token_identifiers(_fake_tokenizer, "P", {i: "a" for i in range(12)},
                                          reasoning_mode="off")
    with pytest.raises(A.M1AdapterError):
        A.verify_single_token_identifiers(_fake_tokenizer, "P", {i: "ab" for i in range(12)},
                                          reasoning_mode="off")
    with pytest.raises(A.M1AdapterError):
        A.verify_single_token_identifiers(_fake_tokenizer, "P", {i: chr(ord("a") + i) for i in range(11)},
                                          reasoning_mode="off")
    with pytest.raises(A.M1AdapterError):
        A.verify_single_token_identifiers(_fake_tokenizer, "P", {i: chr(ord("a") + i) for i in range(12)},
                                          reasoning_mode="")
    with pytest.raises(A.M1AdapterError):
        A.verify_single_token_identifiers(lambda text: [1, 2], "P",
                                          {i: chr(ord("a") + i) for i in range(12)}, reasoning_mode="off")
    bad_binding = dict(binding, reasoning_mode="")
    with pytest.raises(A.M1AdapterError):
        A.readout_distribution(logits, bad_binding)


def _prompt(options=BIN_OPTIONS, meta=None):
    proposal = ("Edit: SENTINEL_SYMBOL: 12345 -> 67890 (file sentinel_file.py)\n"
                "Edited key is active for this node's model; structural key\n"
                "Active configuration equals the incumbent: yes; evaluated before in this campaign: no\n"
                "Times this key was edited before: 0; same edit before: 0; reverses the last edit of this key: no")
    state = ("Node: digits_mlp (mlp family; 1797 rows, 64 features, 10 classes, minority share 0.100)\n"
             "Metric: val_score (higher is better); noise level sigma_node = 0.01\n"
             "Memory: append_only_summary\n"
             "Budget: trial 2; worker runs used 2 of 20\n"
             "Incumbent configuration (active keys): ALPHA=0.0001, BATCH_SIZE=64\n"
             "Incumbent metric: 0.95; recorded gain since the first valid trial: z = +0.00\n"
             "History (oldest first):\n"
             "t1: HIDDEN_UNITS 32 -> 64; kept, z +1.00")
    return DecisionPrompt(state=state, proposal=proposal, question=QUESTION, options=tuple(options),
                          group="digits_mlp__s134", meta=meta or {})


def test_prompt_pair_without_version_leaks_no_derived_edit_clue():
    meta = {"proposal_id": "sweep2:digits_mlp__s134:t002", "split": "dev",
            "option_perm": list(range(12)), "diff": {"sha256": "deadbeef", "lines_kept": 2, "lines_total": 2},
            "proposal_diff": "Edit: SENTINEL_SYMBOL: 12345 -> 67890", "prompt_version": "trackp_prompt/v2"}
    prompt = _prompt(meta=meta)
    with_edit, without = A.prompt_pair(prompt)
    with_text, without_text = A.prompt_pair_text(prompt)
    assert with_edit is prompt
    assert without.proposal == A.NO_EDIT_PROPOSAL
    assert without.state == prompt.state and without.question == prompt.question
    assert without.options == prompt.options and without.group == prompt.group
    assert set(without.meta) == {"proposal_id", "split", "option_perm", "without_edit"}
    assert without.meta["without_edit"] is True
    assert "deadbeef" not in json.dumps(without.meta)
    # no derived clue from the current edit reaches the without-edit prompt text
    for clue in ("SENTINEL_SYMBOL", "12345", "67890", "sentinel_file.py", "Edited key",
                 "Active configuration equals", "evaluated before", "Times this key",
                 "structural key", "reverses the last edit"):
        assert clue in with_text
        assert clue not in without_text
    assert A.NO_EDIT_PROPOSAL in without_text
    assert without_text.split("\n\nProposal:\n", 1)[0] == with_text.split("\n\nProposal:\n", 1)[0]
    assert without_text.split("\n\nQuestion:", 1)[1] == with_text.split("\n\nQuestion:", 1)[1]


def test_prompt_pair_option_order_and_invalid_options():
    perm = [11, 0, 5, 1, 2, 3, 4, 6, 7, 8, 9, 10]
    prompt = _prompt(options=A.option_labels(perm))
    with_edit, without = A.prompt_pair(prompt)
    assert with_edit.options == without.options == A.option_labels(perm)
    with_text, without_text = A.prompt_pair_text(prompt)
    assert "0. " + BIN_OPTIONS[11] in without_text and "1. " + BIN_OPTIONS[0] in without_text
    with pytest.raises(A.M1AdapterError):
        A.prompt_pair(_prompt(options=BIN_OPTIONS[:-1]))
    with pytest.raises(A.M1AdapterError):
        A.prompt_pair(_prompt(options=(BIN_OPTIONS[0],) * 12))


def test_truncated_edit_is_a_failure():
    for meta, marker in (
        ({"edit_truncated": True}, None),
        ({"truncated": True}, None),
        ({"proposal_truncated": True}, None),
        ({"diff": {"lines_kept": 1, "lines_total": 2}}, None),
        ({"diff": {"chars_kept": 10, "chars_total": 20}}, None),
        ({}, "SENTINEL_SYMBOL: 12345 [cut]"),
        ({}, "Edit: X: [truncated]"),
    ):
        p = _prompt(meta=meta)
        if marker is not None:
            p = DecisionPrompt(state=p.state, proposal=marker, question=p.question, options=p.options,
                               group=p.group, meta=meta)
        with pytest.raises(A.M1TruncatedEdit):
            A.prompt_pair(p)
    p = _prompt()
    empty = DecisionPrompt(state=p.state, proposal="   ", question=p.question, options=p.options,
                           group=p.group, meta={})
    with pytest.raises(A.M1TruncatedEdit):
        A.prompt_pair(empty)
