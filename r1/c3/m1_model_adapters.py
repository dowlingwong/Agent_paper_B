"""M1 model adapters on top of the Local adapter contract (compute/20261216-02).

Tier 1/2 engineering layer for the four M1 forecast models.  It does not run a model or
perform inference itself: a transport callable returns the provider response (or a strict
JSON string), and this module builds the request, enforces the contract and maps every
category by stable category ID (never by option list position).

* ``d3-mini``, ``d3-ultra`` and ``GLiDE-27B`` are structured-choice decision models:
  the 12 canonical options are presented as ``criteria`` keyed by ``cat_<id>`` so the
  returned ``probabilities`` map is joined back to category IDs explicitly.
* ``Nemotron 3.5 Lightning`` is an instruction-tuned generative model: the forecast is a
  fixed constrained next-token readout over 12 verified single-token identifiers extending
  one common prefix.  Its chosen input mode is part of the binding; the chat template is
  required for the instruction-tuned model (the raw-prefix mode is an explicit recorded
  alternative only).  The rendered input lists the bound identifiers next to their
  categories and ends with the common prefix, token for token.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Mapping, Sequence

import numpy as np

from r1.c3.m1_adapters import (
    CATEGORY_IDS,
    CATEGORY_OPTIONS,
    LIGHTNING_INPUT_MODES,
    M1AdapterError,
    M1TruncatedEdit,
    NO_EDIT_PROPOSAL,
    _validate_binding as _validate_lightning_binding,
    distribution_from_id_map,
    known_answer_check,
    parse_lightning_readout,
    parse_structured_distribution,
    prompt_pair,
    prompt_pair_text,
    readout_distribution,
    verify_single_token_identifiers,
)

MODEL_SPECS: dict[str, dict] = {
    "d3-mini": {
        "repo": "vllm-sr/d3-mini",
        "revision": "df99bf4ca4418bc6908ee68e9b7479af1f3b8800",
        "family": "structured_choice",
        "licence": "apache-2.0",
        "repo_bytes": 9107256747,
        "weight_bytes": 9081227360,
        "parameters": 4539265536,
        "dtype": "bfloat16",
        "gated": False,
    },
    "d3-ultra": {
        "repo": "vllm-sr/d3-ultra",
        "revision": "3ac9ff15579ca9193a0d44f4fa9056f2ea62731d",
        "family": "structured_choice",
        "licence": "apache-2.0",
        "repo_bytes": 52221058173,
        "weight_bytes": 52176025120,
        "parameters": 26085330160,
        "dtype": "bfloat16",
        "gated": False,
    },
    "glide-27b": {
        "repo": "fastino/GLiDE-27B",
        "revision": "061c7d4312670f98261c007f5fd24851a64124dc",
        "family": "structured_choice",
        "licence": "other (fastino-community)",
        "repo_bytes": 52193836931,
        "weight_bytes": 52173420384,
        "parameters": 26085330160,
        "dtype": "bfloat16",
        "gated": False,
    },
    "nemotron-3.5-lightning": {
        "repo": "nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16",
        "revision": "a9904d24bcc1d289a1950fa9d2b978c47cf903b9",
        "family": "generative_readout",
        "licence": "other (openmdw-1.1)",
        "repo_bytes": 65845713051,
        "weight_bytes": 65827374264,
        "parameters": 31577937344,
        "dtype": "bfloat16",
        "gated": False,
    },
}

DEFAULT_QUESTION_KEY = "m1_forecast"
CATEGORY_KEY_PREFIX = "cat_"
DEFAULT_LIGHTNING_PREFIX = "Forecast category: "
DEFAULT_LIGHTNING_IDENTIFIERS: dict[int, str] = {i: chr(ord("A") + i) for i in CATEGORY_IDS}


def category_key(cid: int) -> str:
    return f"{CATEGORY_KEY_PREFIX}{cid:02d}"


def category_from_key(key: str) -> int:
    if not isinstance(key, str) or not key.startswith(CATEGORY_KEY_PREFIX) or len(key) != len(CATEGORY_KEY_PREFIX) + 2:
        raise M1AdapterError(f"unknown category key {key!r}")
    suffix = key[len(CATEGORY_KEY_PREFIX):]
    if not suffix.isdigit() or suffix != f"{int(suffix):02d}":
        raise M1AdapterError(f"unknown category key {key!r}")
    cid = int(suffix)
    if cid not in CATEGORY_IDS:
        raise M1AdapterError(f"unknown category key {key!r}")
    return cid


@dataclass(frozen=True)
class StructuredChoiceAdapter:
    """Structured 12-option decision model adapter (D3-Mini, D3-Ultra, GLiDE-27B)."""

    model_id: str
    question_key: str = DEFAULT_QUESTION_KEY
    option_order: tuple[int, ...] = CATEGORY_IDS

    def __post_init__(self) -> None:
        spec = MODEL_SPECS.get(self.model_id)
        if spec is None:
            raise M1AdapterError(f"unknown M1 model {self.model_id!r}")
        if spec["family"] != "structured_choice":
            raise M1AdapterError(f"{self.model_id} is not a structured-choice model")
        order = tuple(self.option_order)
        if sorted(order) != list(CATEGORY_IDS):
            raise M1AdapterError("option_order must be a permutation of category ids 0..11")
        object.__setattr__(self, "option_order", order)

    @property
    def repo(self) -> str:
        return MODEL_SPECS[self.model_id]["repo"]

    def criteria(self) -> dict[str, str]:
        """Presented criteria keyed by category ID (insertion order = option_order)."""
        return {category_key(cid): CATEGORY_OPTIONS[cid] for cid in self.option_order}

    def render_request(self, prompt) -> dict:
        """Provider request for one DecisionPrompt, using the with/without-edit pair."""
        with_edit, without_edit = prompt_pair(prompt)
        return self._render(with_edit, with_edit_flag=True), self._render(without_edit, with_edit_flag=False)

    def _render(self, prompt, *, with_edit_flag: bool) -> dict:
        return {
            "model": self.repo,
            "state": f"Loop state:\n{prompt.state}\n\nProposed edit:\n{prompt.proposal}\n\nQuestion: {prompt.question}",
            "questions": {
                self.question_key: {
                    "type": "choice",
                    "instructions": (
                        "Return one probability for every category key (all 12 categories, including the inert "
                        "category). Do not omit, merge or pad categories."
                    ),
                    "criteria": self.criteria(),
                }
            },
            "meta": {
                "with_edit": with_edit_flag,
                "option_order": list(self.option_order),
            },
        }

    def parse_response(self, response) -> np.ndarray:
        """Parse a provider structured response (or contract JSON text) into 12 ID-ordered probabilities."""
        if isinstance(response, str):
            return parse_structured_distribution(response)
        if not isinstance(response, Mapping):
            raise M1AdapterError("structured response must be a mapping or strict JSON text")
        if set(response) == {"distribution"}:
            return distribution_from_id_map(response["distribution"])
        answers = response.get("answers")
        if not isinstance(answers, Mapping) or set(answers) != {self.question_key}:
            raise M1AdapterError("provider response must contain exactly the forecast question answer")
        answer = answers[self.question_key]
        if not isinstance(answer, Mapping) or answer.get("type") != "choice":
            raise M1AdapterError("provider answer must be type 'choice'")
        probs = answer.get("probabilities")
        if not isinstance(probs, Mapping):
            raise M1AdapterError("provider answer must contain a probabilities mapping")
        if len(probs) != len(CATEGORY_IDS):
            raise M1AdapterError("provider probabilities must cover all 12 categories")
        id_map: dict[int, float] = {}
        for key, value in probs.items():
            cid = category_from_key(key)
            if cid in id_map:
                raise M1AdapterError(f"duplicate category id {cid} in provider probabilities")
            id_map[cid] = value
        missing = sorted(set(CATEGORY_IDS) - set(id_map))
        extra = sorted(set(id_map) - set(CATEGORY_IDS))
        if missing or extra:
            raise M1AdapterError(f"complete 12-category distribution required; missing={missing}, extra={extra}")
        return distribution_from_id_map({str(cid): id_map[cid] for cid in CATEGORY_IDS})

    def forecast(self, prompt, transport: Callable[[dict], object], *, include_without: bool = True) -> dict:
        """Call the transport on the with-edit request (and optionally the without-edit request)."""
        with_req, without_req = self.render_request(prompt)
        with_dist = self.parse_response(transport(with_req))
        without_dist = self.parse_response(transport(without_req)) if include_without else None
        with_text, without_text = prompt_pair_text(prompt)
        return {
            "model_id": self.model_id,
            "repo": self.repo,
            "with_edit_request": with_req,
            "without_edit_request": without_req if include_without else None,
            "with_edit_text": with_text,
            "without_edit_text": without_text,
            "with_edit_distribution": [float(x) for x in with_dist],
            "without_edit_distribution": None if without_dist is None else [float(x) for x in without_dist],
        }

    def forecast_one(self, prompt, transport: Callable[[dict], object], binding: Mapping | None = None) -> np.ndarray:
        if binding is not None:
            raise M1AdapterError("the structured-choice adapter takes no binding")
        return np.asarray(self.forecast(prompt, transport, include_without=False)["with_edit_distribution"],
                          dtype=float)

    def known_answer_check(self, transport: Callable[[dict], object]) -> dict:
        return known_answer_check(self, transport)


@dataclass(frozen=True)
class LightningReadoutAdapter:
    """Fixed constrained 12-token readout adapter for Nemotron 3.5 Lightning."""

    model_id: str = "nemotron-3.5-lightning"
    question_key: str = DEFAULT_QUESTION_KEY

    def __post_init__(self) -> None:
        spec = MODEL_SPECS.get(self.model_id)
        if spec is None:
            raise M1AdapterError(f"unknown M1 model {self.model_id!r}")
        if spec["family"] != "generative_readout":
            raise M1AdapterError(f"{self.model_id} is not a generative-readout model")

    @property
    def repo(self) -> str:
        return MODEL_SPECS[self.model_id]["repo"]

    def bind(self, tokenize: Callable[[str], Sequence[int]], *, prefix: str = DEFAULT_LIGHTNING_PREFIX,
             identifiers: Mapping[int, str] | None = None, reasoning_mode: str = "unspecified",
             input_mode: str = "chat_template",
             render_chat: Callable[[str], str] | None = None) -> dict:
        """Verify and record the 12 identifiers and chosen input mode.

        The instruction-tuned model needs its chat template: the default
        ``input_mode='chat_template'`` requires ``render_chat(user_text) -> str`` (for example
        ``tokenizer.apply_chat_template([{'role': 'user', 'content': user_text}],
        tokenize=False, add_generation_prompt=True, enable_thinking=False)``).  The rendered
        wrapper is stored in the binding and the tokenizer check proves the final input ends
        with ``prefix_token_ids`` and each identifier is the single next token.
        """
        ids = dict(DEFAULT_LIGHTNING_IDENTIFIERS if identifiers is None else identifiers)
        return verify_single_token_identifiers(
            tokenize, prefix, ids, reasoning_mode=reasoning_mode,
            input_mode=input_mode, render_chat=render_chat,
        )

    def render_request(self, prompt, binding: Mapping) -> tuple[dict, dict]:
        """Provider request for the with/without-edit prompt pair and the verified logit readout."""
        if not isinstance(binding, Mapping) or binding.get("mode") != "next_token_logits_common_prefix":
            raise M1AdapterError("a verified Lightning single-token readout binding is required")
        with_edit, without_edit = prompt_pair(prompt)
        return self._render(with_edit, binding, with_edit_flag=True), self._render(without_edit, binding, with_edit_flag=False)

    def _render(self, prompt, binding: Mapping, *, with_edit_flag: bool) -> dict:
        _validate_lightning_binding(binding)
        input_mode = str(binding["input_mode"])
        if input_mode not in LIGHTNING_INPUT_MODES:
            raise M1AdapterError(f"binding input_mode must be one of {LIGHTNING_INPUT_MODES}")
        raw_ids = binding.get("identifiers")
        if not isinstance(raw_ids, Mapping) or set(raw_ids) != {str(i) for i in CATEGORY_IDS}:
            raise M1AdapterError("binding must record identifiers for all 12 categories")
        identifiers: dict[int, str] = {}
        for cid in CATEGORY_IDS:
            text = raw_ids[str(cid)]
            if not isinstance(text, str) or not text or any(ch in text for ch in "\r\n\t"):
                raise M1AdapterError(f"binding identifier for category {cid} is invalid")
            identifiers[cid] = text
        if len(set(identifiers.values())) != len(CATEGORY_IDS):
            raise M1AdapterError("binding identifiers must be distinct")
        option_lines = [f"{identifiers[cid]}: {CATEGORY_OPTIONS[cid]}" for cid in CATEGORY_IDS]
        options = "\n".join(option_lines)
        # Refuse a binding whose identifiers are not each listed exactly once next to their category.
        for cid in CATEGORY_IDS:
            expected_line = f"{identifiers[cid]}: {CATEGORY_OPTIONS[cid]}"
            if option_lines.count(expected_line) != 1 or options.count(expected_line) != 1:
                raise M1AdapterError(f"identifier {identifiers[cid]!r} is not listed once next to category {cid}")
            if sum(1 for line in option_lines if line.startswith(identifiers[cid] + ": ")) != 1:
                raise M1AdapterError(f"identifier {identifiers[cid]!r} does not appear once in the rendered options")
        body = (
            f"Loop state:\n{prompt.state}\n\nProposed edit:\n{prompt.proposal}\n\n"
            f"Question: {prompt.question}\n\nOptions:\n{options}\n\n"
            "Answer with the identifier of the single best option."
        )
        prefix = str(binding["prefix"])
        if input_mode == "chat_template":
            wrapper_prefix = binding.get("chat_template_prefix")
            wrapper_suffix = binding.get("chat_template_suffix")
            if not isinstance(wrapper_prefix, str) or not isinstance(wrapper_suffix, str):
                raise M1AdapterError("chat_template binding lacks its rendered wrapper")
            text = wrapper_prefix + body + wrapper_suffix + prefix
        else:
            text = body + "\n" + prefix
        if not text.endswith(prefix):
            raise M1AdapterError("rendered model input does not end with the common prefix")
        return {
            "model": self.repo,
            "prompt": text,
            "readout_prefix": prefix,
            "prefix_token_ids": list(binding["prefix_token_ids"]),
            "category_token_ids": dict(binding["category_token_ids"]),
            "identifiers": {str(cid): identifiers[cid] for cid in CATEGORY_IDS},
            "input_mode": input_mode,
            "chat_template_sha256": binding.get("chat_template_sha256"),
            "reasoning_mode": binding["reasoning_mode"],
            "max_new_tokens": 0,
            "meta": {"with_edit": with_edit_flag, "readout_mode": binding["mode"], "input_mode": input_mode},
        }

    def parse_response(self, response, binding: Mapping) -> np.ndarray:
        """Parse a logit readout (mapping or strict JSON) into 12 ID-ordered probabilities."""
        if isinstance(response, str):
            return parse_lightning_readout(response, binding)
        if not isinstance(response, Mapping) or set(response) != {"logits"}:
            raise M1AdapterError("Lightning response must be {'logits': ...} or strict JSON text")
        raw = response["logits"]
        if isinstance(raw, Mapping):
            id_map = {}
            for key, value in raw.items():
                if isinstance(key, str) and key.isdigit():
                    cid = int(key)
                elif isinstance(key, int) and not isinstance(key, bool):
                    cid = key
                else:
                    raise M1AdapterError(f"unknown logit category key {key!r}")
                if cid not in CATEGORY_IDS or cid in id_map:
                    raise M1AdapterError(f"duplicate or unknown category id {cid!r}")
                id_map[str(cid)] = value
            return readout_distribution(id_map, binding)
        from r1.c3.m1_adapters import softmax_logits

        if isinstance(raw, list):
            vals = [_number(v) for v in raw]
            if len(vals) != len(CATEGORY_IDS):
                raise M1AdapterError("exactly 12 logits are required")
            # A list must be in canonical category ID order 0..11; never guess a permutation.
            return readout_distribution({str(cid): vals[cid] for cid in CATEGORY_IDS}, binding)
        raise M1AdapterError("Lightning logits must be a mapping by category id or a 12-list")

    def forecast(self, prompt, binding: Mapping, transport: Callable[[dict], object],
                 *, include_without: bool = True) -> dict:
        with_req, without_req = self.render_request(prompt, binding)
        with_dist = self.parse_response(transport(with_req), binding)
        without_dist = self.parse_response(transport(without_req), binding) if include_without else None
        with_text, without_text = prompt_pair_text(prompt)
        return {
            "model_id": self.model_id,
            "repo": self.repo,
            "reasoning_mode": binding["reasoning_mode"],
            "input_mode": binding["input_mode"],
            "with_edit_request": with_req,
            "without_edit_request": without_req if include_without else None,
            "with_edit_text": with_text,
            "without_edit_text": without_text,
            "with_edit_distribution": [float(x) for x in with_dist],
            "without_edit_distribution": None if without_dist is None else [float(x) for x in without_dist],
        }

    def forecast_one(self, prompt, transport: Callable[[dict], object], binding: Mapping | None = None) -> np.ndarray:
        if binding is None:
            raise M1AdapterError("the Lightning adapter needs a verified binding")
        return np.asarray(self.forecast(prompt, binding, transport, include_without=False)["with_edit_distribution"],
                          dtype=float)

    def known_answer_check(self, transport: Callable[[dict], object], binding: Mapping) -> dict:
        return known_answer_check(self, transport, binding=binding)

def _number(value) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise M1AdapterError(f"logit must be a number, got {value!r}")
    x = float(value)
    if not np.isfinite(x):
        raise M1AdapterError("logit must be finite")
    return x


# --- deterministic fixture transports (for fixture receipts and tests; no model call) ---


def make_structured_fixture_transport(probabilities_by_id: Mapping[int, float], *,
                                      question_key: str = DEFAULT_QUESTION_KEY,
                                      reverse_keys: bool = False) -> Callable[[dict], dict]:
    """Return a fixture transport that answers with the 12 category keys in a chosen order."""
    probs = {int(k): float(v) for k, v in probabilities_by_id.items()}
    if sorted(probs) != list(CATEGORY_IDS):
        raise M1AdapterError("fixture probabilities must cover exactly category ids 0..11")

    def transport(request: dict) -> dict:
        keys = list(request["questions"][question_key]["criteria"])
        if reverse_keys:
            keys = list(reversed(keys))
        out = {k: probs[category_from_key(k)] for k in keys}
        return {"answers": {question_key: {"type": "choice", "probabilities": out}}}

    return transport


def make_fixture_tokenizer(prefix_ids: Sequence[int],
                           category_token_ids: Mapping[int, int],
                           identifiers: Mapping[int, str],
                           prefix: str) -> Callable[[str], list[int]]:
    """A tiny deterministic tokenizer for binding fixtures (prefix + one identifier token)."""
    pids = [int(x) for x in prefix_ids]
    text_to_id = {prefix + identifiers[cid]: int(tok) for cid, tok in category_token_ids.items()}

    def tokenize(text: str) -> list[int]:
        if text == prefix:
            return list(pids)
        if text in text_to_id:
            return list(pids) + [text_to_id[text]]
        raise ValueError(f"fixture tokenizer does not know {text!r}")

    return tokenize


def make_logit_fixture_transport(logits_by_id: Mapping[int, float]) -> Callable[[dict], dict]:
    vals = {int(k): float(v) for k, v in logits_by_id.items()}
    if sorted(vals) != list(CATEGORY_IDS):
        raise M1AdapterError("fixture logits must cover exactly category ids 0..11")

    def transport(request: dict) -> dict:
        return {"logits": {str(cid): vals[cid] for cid in CATEGORY_IDS}}

    return transport


__all__ = [
    "CATEGORY_KEY_PREFIX",
    "DEFAULT_LIGHTNING_IDENTIFIERS",
    "DEFAULT_LIGHTNING_PREFIX",
    "DEFAULT_QUESTION_KEY",
    "LightningReadoutAdapter",
    "MODEL_SPECS",
    "M1AdapterError",
    "M1TruncatedEdit",
    "NO_EDIT_PROPOSAL",
    "StructuredChoiceAdapter",
    "category_from_key",
    "category_key",
    "known_answer_check",
    "make_fixture_tokenizer",
    "make_logit_fixture_transport",
    "make_structured_fixture_transport",
]
