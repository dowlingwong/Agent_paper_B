"""M1 adapter contract for the four new forecast models (local/20261216-03 part C).

Tier 2 engineering contract for compute/20261216-02. It supplies:

* the 12 canonical categories by stable ID (0 = inert; 1..11 = the standardised-gain
  intervals), with ``BIN_OPTIONS`` labels and the inert bin preserved;
* strict JSON distribution/logit parsers that map by category ID, never by option
  position, and refuse missing/duplicate/unknown categories, non-normalised
  probabilities, non-finite values and invalid JSON (no padding or coercion);
* the Lightning fixed single-token readout binding over one common prefix with a
  recorded reasoning mode and a normalised softmax over the 12 verified IDs;
* a with/without-edit ``DecisionPrompt`` pair where the without version replaces the
  whole proposal block (and drops edit-derived meta) so no derived edit clue leaks;
* explicit failure on a truncated edit (never silently score a cut edit).

This module does not run a model, tokenizer or inference service.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, replace
from typing import Callable, Mapping, Sequence

import numpy as np

from r1.c3.labels import BIN_NAMES, INERT, N_BINS
from r1.c3.train.types import BIN_OPTIONS, QUESTION, DecisionPrompt

CATEGORY_IDS: tuple[int, ...] = tuple(range(N_BINS))
CATEGORY_NAMES: tuple[str, ...] = tuple(BIN_NAMES)
CATEGORY_OPTIONS: tuple[str, ...] = tuple(BIN_OPTIONS)
assert len(CATEGORY_IDS) == len(CATEGORY_NAMES) == len(CATEGORY_OPTIONS) == 12
assert INERT == 0

PROB_SUM_TOL = 1e-3
NO_EDIT_PROPOSAL = "No proposed edit is shown. Forecast from the state and history alone."
TRUNCATION_FLAGS = ("truncated", "edit_truncated", "proposal_truncated", "diff_truncated", "truncated_edit")
TRUNCATION_MARKERS = ("[cut]", "[truncated]", "<truncated>")
SAFE_WITHOUT_META_KEYS = ("proposal_id", "split", "option_perm")
REASONING_MODE_NOTE = (
    "The Lightning readout is taken after one fixed common prefix over 12 verified single-token "
    "category identifiers. Record the reasoning mode with the binding; changing the reasoning mode "
    "in a way that changes tokenisation, the prefix token IDs or any identifier token ID is an "
    "incompatible interface and a coverage result, not a silent re-bind."
)


class M1AdapterError(ValueError):
    """An incompatible or invalid M1 adapter input/response."""


class M1InvalidJSON(M1AdapterError):
    """The response is not strict JSON of the required shape."""


class M1TruncatedEdit(M1AdapterError):
    """The proposed edit was truncated; it must be a coverage/failure result, never scored."""


def category_id(value) -> int:
    """Canonical category ID 0..11 from an int or its exact decimal string; no coercion."""
    if isinstance(value, bool):
        raise M1AdapterError(f"category id cannot be bool: {value!r}")
    if isinstance(value, int):
        cid = value
    elif isinstance(value, str) and value.isdigit() and value == str(int(value)):
        cid = int(value)
    else:
        raise M1AdapterError(f"category id must be an int 0..11 or exact decimal string, got {value!r}")
    if cid not in CATEGORY_IDS:
        raise M1AdapterError(f"unknown category id {value!r}; expected 0..11")
    return cid


def option_labels(order: Sequence[int] | None = None) -> tuple[str, ...]:
    """Option texts in a presented order (a permutation of the 12 canonical IDs), default canonical."""
    if order is None:
        return CATEGORY_OPTIONS
    ids = [category_id(x) for x in order]
    if sorted(ids) != list(CATEGORY_IDS):
        raise M1AdapterError("option order must be a permutation of category ids 0..11")
    return tuple(CATEGORY_OPTIONS[i] for i in ids)


def _no_duplicate_pairs(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise M1InvalidJSON(f"duplicate JSON key {key!r}")
        out[key] = value
    return out


def _reject_constant(value):
    raise M1InvalidJSON(f"non-finite JSON constant {value!r}")


def parse_strict_json(text: str) -> dict:
    if not isinstance(text, str) or not text.strip():
        raise M1InvalidJSON("empty response is not JSON")
    try:
        obj = json.loads(text, object_pairs_hook=_no_duplicate_pairs, parse_constant=_reject_constant)
    except M1InvalidJSON:
        raise
    except (ValueError, TypeError) as exc:
        raise M1InvalidJSON(f"response is not strict JSON: {exc}") from exc
    if not isinstance(obj, dict):
        raise M1InvalidJSON("response top level must be a JSON object")
    return obj


def _as_number(value, what: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise M1AdapterError(f"{what} must be a number, got {value!r}")
    x = float(value)
    if not math.isfinite(x):
        raise M1AdapterError(f"{what} must be finite, got {value!r}")
    return x


def _parse_id_value_map(raw, value_key: str) -> dict[int, float]:
    """Parse either {id: value} or [{category_id: id, <value_key>: value}] into {int id: float}."""
    out: dict[int, float] = {}
    if isinstance(raw, Mapping):
        for key, value in raw.items():
            cid = category_id(key)
            if cid in out:
                raise M1AdapterError(f"duplicate category id {cid}")
            out[cid] = _as_number(value, f"category {cid} {value_key}")
    elif isinstance(raw, list):
        for item in raw:
            if not isinstance(item, Mapping) or set(item) != {"category_id", value_key}:
                raise M1AdapterError(
                    f"each distribution/logit item must have exactly category_id and {value_key}")
            cid = category_id(item["category_id"])
            if cid in out:
                raise M1AdapterError(f"duplicate category id {cid}")
            out[cid] = _as_number(item[value_key], f"category {cid} {value_key}")
    else:
        raise M1AdapterError(f"{value_key} mapping/list required, got {type(raw).__name__}")
    missing = sorted(set(CATEGORY_IDS) - set(out))
    extra = sorted(set(out) - set(CATEGORY_IDS))
    if missing or extra:
        raise M1AdapterError(f"complete 12-category distribution required; missing={missing}, extra={extra}")
    return out


def distribution_from_id_map(raw, *, tol: float = PROB_SUM_TOL) -> np.ndarray:
    """Normalise a complete 12-category probability map/list **by category ID**, preserving bin 0."""
    by_id = _parse_id_value_map(raw, "probability")
    vals = np.array([by_id[i] for i in CATEGORY_IDS], dtype=float)
    if np.any(vals < 0.0) or np.any(vals > 1.0):
        raise M1AdapterError("probabilities must lie in [0, 1]")
    total = float(vals.sum())
    if not math.isfinite(total) or total <= 0.0:
        raise M1AdapterError("probability sum must be positive and finite")
    if not math.isclose(total, 1.0, abs_tol=tol, rel_tol=0.0):
        raise M1AdapterError(f"probabilities must sum to 1 within {tol:g}, got {total!r}")
    if not math.isclose(total, 1.0, abs_tol=1e-12, rel_tol=0.0):
        vals = vals / total
    return vals


def parse_structured_distribution(text: str) -> np.ndarray:
    """Parse a structured-model response of the contract shape ``{"distribution": ...}``.

    The distribution is mapped by category ID; option order does not enter this mapping.
    """
    obj = parse_strict_json(text)
    if set(obj) != {"distribution"}:
        raise M1AdapterError("structured response must have exactly the key 'distribution'")
    return distribution_from_id_map(obj["distribution"])


def logits_from_id_map(raw) -> np.ndarray:
    by_id = _parse_id_value_map(raw, "logit")
    return np.array([by_id[i] for i in CATEGORY_IDS], dtype=float)


def softmax_logits(logits: Sequence[float]) -> np.ndarray:
    arr = np.asarray(logits, dtype=float)
    if arr.shape != (N_BINS,) or not np.all(np.isfinite(arr)):
        raise M1AdapterError("exactly 12 finite logits are required")
    shifted = arr - float(np.max(arr))
    ex = np.exp(shifted)
    out = ex / float(ex.sum())
    if not np.all(np.isfinite(out)) or not math.isclose(float(out.sum()), 1.0, abs_tol=1e-12, rel_tol=0.0):
        raise M1AdapterError("softmax did not produce a finite normalised distribution")
    return out


def parse_structured_logits(text: str) -> np.ndarray:
    obj = parse_strict_json(text)
    if set(obj) != {"logits"}:
        raise M1AdapterError("logit response must have exactly the key 'logits'")
    return softmax_logits(logits_from_id_map(obj["logits"]))


def verify_single_token_identifiers(tokenize: Callable[[str], Sequence[int]], prefix: str,
                                    identifiers: Mapping[int, str], *, reasoning_mode: str) -> dict:
    """Verify 12 category identifiers each extend one fixed common prefix by one token.

    ``identifiers`` maps canonical category IDs 0..11 to identifier text. Returns a binding
    record that includes the required reasoning mode; any multi-token, duplicate or missing
    identifier is refused (incompatible interface / coverage result).
    """
    if not isinstance(prefix, str) or not prefix:
        raise M1AdapterError("a fixed non-empty common prefix is required")
    if not isinstance(reasoning_mode, str) or not reasoning_mode:
        raise M1AdapterError("record the reasoning mode with the single-token readout binding")
    try:
        prefix_ids = list(tokenize(prefix))
    except Exception as exc:
        raise M1AdapterError(f"tokenizer refused the common prefix ({exc})") from exc
    if not prefix_ids or any(isinstance(t, bool) or not isinstance(t, int) or t < 0 for t in prefix_ids):
        raise M1AdapterError("tokenizer returned invalid prefix token ids")
    ids = {category_id(k): v for k, v in identifiers.items()}
    if set(ids) != set(CATEGORY_IDS):
        raise M1AdapterError("identifiers must cover exactly category ids 0..11")
    if any(not isinstance(v, str) or not v for v in ids.values()):
        raise M1AdapterError("each identifier must be non-empty text")
    if len(set(ids.values())) != N_BINS:
        raise M1AdapterError("identified texts must be distinct")
    token_ids: dict[int, int] = {}
    for cid in CATEGORY_IDS:
        try:
            toks = list(tokenize(prefix + ids[cid]))
        except Exception as exc:
            raise M1AdapterError(f"tokenizer refused category {cid} identifier ({exc})") from exc
        if len(toks) != len(prefix_ids) + 1 or toks[:-1] != prefix_ids:
            raise M1AdapterError(
                f"category {cid} identifier must extend the common prefix by exactly one token")
        tok = toks[-1]
        if isinstance(tok, bool) or not isinstance(tok, int) or tok < 0:
            raise M1AdapterError(f"category {cid} identifier has an invalid token id")
        token_ids[cid] = tok
    if len(set(token_ids.values())) != N_BINS:
        raise M1AdapterError("the 12 category identifiers must map to 12 distinct token ids")
    return {"mode": "next_token_logits_common_prefix", "prefix": prefix,
            "prefix_token_ids": prefix_ids, "category_token_ids": {str(k): v for k, v in token_ids.items()},
            "reasoning_mode": reasoning_mode, "note": REASONING_MODE_NOTE}


def _validate_binding(binding: Mapping) -> dict[int, int]:
    if not isinstance(binding, Mapping) or binding.get("mode") != "next_token_logits_common_prefix":
        raise M1AdapterError("a verified Lightning single-token readout binding is required")
    raw = binding.get("category_token_ids")
    if not isinstance(raw, Mapping) or set(raw) != {str(i) for i in CATEGORY_IDS}:
        raise M1AdapterError("binding must cover exactly category ids 0..11")
    ids = {}
    for cid in CATEGORY_IDS:
        tok = raw[str(cid)]
        if isinstance(tok, bool) or not isinstance(tok, int) or tok < 0:
            raise M1AdapterError(f"binding token id for category {cid} is invalid")
        ids[cid] = tok
    if len(set(ids.values())) != N_BINS:
        raise M1AdapterError("binding category token ids must be distinct")
    if not isinstance(binding.get("reasoning_mode"), str) or not binding.get("reasoning_mode"):
        raise M1AdapterError("binding must record the reasoning mode")
    return ids


def readout_distribution(logits_by_category_id, binding: Mapping) -> np.ndarray:
    """Normalised softmax over the bound 12 single-token category logits (inert bin kept)."""
    _validate_binding(binding)
    by_id = _parse_id_value_map(logits_by_category_id, "logit")
    return softmax_logits([by_id[i] for i in CATEGORY_IDS])


def parse_lightning_readout(text: str, binding: Mapping) -> np.ndarray:
    obj = parse_strict_json(text)
    if set(obj) != {"logits"}:
        raise M1AdapterError("logit response must have exactly the key 'logits'")
    return readout_distribution(obj["logits"], binding)


def _validate_categories_prompt(prompt: DecisionPrompt) -> None:
    if not isinstance(prompt, DecisionPrompt):
        raise M1AdapterError("a DecisionPrompt is required")
    if (len(prompt.options) != N_BINS or len(set(prompt.options)) != N_BINS
            or set(prompt.options) != set(CATEGORY_OPTIONS)):
        raise M1AdapterError("options must be a permutation of the 12 canonical category labels")
    if not isinstance(prompt.state, str) or not isinstance(prompt.question, str):
        raise M1AdapterError("prompt state/question must be text")


def check_edit_not_truncated(prompt: DecisionPrompt) -> None:
    """Refuse a missing, marker-truncated or metadata-truncated proposed edit."""
    if not isinstance(prompt.proposal, str) or not prompt.proposal.strip():
        raise M1TruncatedEdit("with-edit prompt has no proposal text")
    meta = prompt.meta or {}
    if not isinstance(meta, Mapping):
        raise M1TruncatedEdit("prompt meta is not a mapping")
    for key in TRUNCATION_FLAGS:
        if meta.get(key):
            raise M1TruncatedEdit(f"edit is truncated: meta[{key!r}] is set")
    diff = meta.get("diff")
    if isinstance(diff, Mapping):
        if diff.get("truncated") or (isinstance(diff.get("lines_kept"), int)
                                     and isinstance(diff.get("lines_total"), int)
                                     and diff["lines_kept"] < diff["lines_total"]):
            raise M1TruncatedEdit("diff excerpt is truncated")
        if isinstance(diff.get("chars_kept"), int) and isinstance(diff.get("chars_total"), int) \
                and diff["chars_kept"] < diff["chars_total"]:
            raise M1TruncatedEdit("diff excerpt is truncated")
    low = prompt.proposal.casefold()
    for marker in TRUNCATION_MARKERS:
        if marker in low:
            raise M1TruncatedEdit(f"proposal carries truncation marker {marker!r}")


def prompt_pair(prompt: DecisionPrompt) -> tuple[DecisionPrompt, DecisionPrompt]:
    """Return (with_edit, without_edit); the without version has a fixed proposal and safe meta only."""
    _validate_categories_prompt(prompt)
    check_edit_not_truncated(prompt)
    safe_meta = {k: prompt.meta[k] for k in SAFE_WITHOUT_META_KEYS if isinstance(prompt.meta, Mapping) and k in prompt.meta}
    safe_meta["without_edit"] = True
    without = replace(prompt, proposal=NO_EDIT_PROPOSAL, meta=safe_meta)
    return prompt, without


def prompt_pair_text(prompt: DecisionPrompt) -> tuple[str, str]:
    """Neutral renderings of the with/without-edit prompts (same state/question/options)."""
    with_prompt, without_prompt = prompt_pair(prompt)

    def render(p: DecisionPrompt) -> str:
        opts = "\n".join(f"{k}. {o}" for k, o in enumerate(p.options))
        return f"{p.state}\n\nProposal:\n{p.proposal}\n\nQuestion: {p.question}\nOptions:\n{opts}"

    return render(with_prompt), render(without_prompt)
