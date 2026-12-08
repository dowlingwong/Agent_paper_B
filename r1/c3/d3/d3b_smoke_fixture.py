"""Fixed synthetic causal input and separate P.4 and booster references."""
from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path

from r1.c3.arms import feature_matrix
from r1.c3 import arms_freeze
from r1.c3.d3.d3b_launch import digest, require
from r1.c3.features import NodeContext, ReplayProposal, ReplayView, featurize_view
from r1.c3.prior_model import proposal_row
from r1.c3.train import serialize
from r1.c3.train.types import BIN_OPTIONS, DecisionPrompt


def prompt_fields(prompt):
    return {"state": prompt.state, "proposal": prompt.proposal}


def prompt_sha(fields):
    return digest(json.dumps(fields, sort_keys=True, ensure_ascii=False).encode())


@dataclass(frozen=True)
class SmokeView(ReplayView):
    """The controller sees a causal view and has no current outcome field."""

    def input_hash(self):
        return prompt_sha({"epoch": self.epoch, "budget_index": self.budget_index,
                           "ledger_prefix": self.ledger_prefix, "current_best": self.current_best,
                           "proposal": self.proposal.extra})


class Fixture:
    def __init__(self, path):
        raw = Path(path).read_bytes()
        self.sha256 = digest(raw)
        self.data = json.loads(raw)
        require(self.data["schema"] == "r1_d3b_synthetic_smoke_fixture/v1"
                and self.data["node"] == "digits_mlp", "expected the synthetic digits_mlp fixture")
        self.campaign = self.data["campaign_id"]

    def context(self, sigma):
        return NodeContext(self.data["node"], self.data["start_files"], sigma, 20, "append_only_summary", 80)

    def view(self, name):
        fresh = name == "fresh_e2"
        slot = self.data["fresh_e2" if fresh else "e1"]
        return SmokeView(slot["budget_index"], tuple(self.data["earlier_trials"]), slot["current_best"],
                         ReplayProposal(extra={"structured_edit": slot["edit"]}),
                         "E1" if name == "e1" else "E2")

    def p4_prompts(self, ctx, tokenizers):
        from r1.c3.train.sft_data import campaign_prompts

        result = {}
        for name in ("e1", "fresh_e2"):
            view = self.view(name)
            # This placeholder makes the synthetic target row eligible for the offline
            # replay. campaign_prompts passes only the preceding rows to serialization.
            target = {"budget_index": view.budget_index, "current_best_before": view.current_best,
                      "decision": "discarded", "parsed_metrics": {"val_score": self.data["sft_target_placeholder"]},
                      "extra": {"manager": view.proposal.extra}}
            prompts = campaign_prompts([*view.ledger_prefix, target], ctx, instance=self.campaign,
                                       source="engineering", tokenizers=tokenizers)
            prompt, _ = prompts[f"engineering:{self.campaign}:t{view.budget_index:03d}"]
            require(tuple(prompt.options) == BIN_OPTIONS, "P.4 replay bin order differs")
            result[name] = prompt_fields(prompt)
        return result

    def campaign_prompts(self, ctx, tokenizers, reference):
        result = {}
        for name in ("e1", "fresh_e2"):
            prompt = serialize.serialize_view(self.view(name), ctx, tokenizers=tokenizers)
            require(prompt is not None and tuple(prompt.options) == BIN_OPTIONS, "campaign prompt or bin order differs")
            fields = prompt_fields(prompt)
            counts = {key: serialize.count_tokens(tok, serialize.render_text(prompt))
                      for key, tok in tokenizers.items()}
            require(fields == reference[name] and set(counts) == set(serialize.POOL)
                    and all(type(n) is int and n > 0 for n in counts.values()),
                    "campaign/P.4 prompt bytes or tokenizer pool differ")
            result[name] = {"sha256": prompt_sha(fields), "tokens": counts}
        require(result["e1"]["sha256"] != result["fresh_e2"]["sha256"], "fresh E2 view equals E1")
        return result


def a3_reference(paths, fixture, ctx):
    import lightgbm
    import numpy as np

    from r1.c3.d3.learned import _file, _record
    record, record_sha, root = paths
    entry = _record(record, record_sha)["A3"]
    booster = lightgbm.Booster(model_file=str(_file(root, entry["checkpoint"])))
    calibration = json.loads(_file(root, entry["calibration"]).read_bytes())
    probabilities = {}
    for name in ("e1", "fresh_e2"):
        view = fixture.view(name)
        features = featurize_view(view, ctx)
        require(features is not None and not features.noop and not features.duplicate,
                "A3 reference fixture must be non-inert")
        rows = [proposal_row(ctx.node, features.features, features.edit)]
        matrix, columns = feature_matrix(rows)
        raw = np.array(booster.predict(matrix), dtype=float, copy=True)
        raw[:, 0] = 0
        raw /= raw.sum(axis=1, keepdims=True)
        # LightGBM receives the original missing values. Only the diagnostic
        # copy uses strict JSON nulls, with their zero-based columns recorded.
        features_row = matrix[0].tolist()
        nan_columns = np.flatnonzero(np.isnan(matrix[0])).tolist()
        for column in nan_columns:
            features_row[column] = None
        probabilities[name] = {"probs": arms_freeze.apply_calibration(raw, rows, calibration)[0].tolist(),
                               "feature_order": list(columns), "features": features_row, "nan_columns": nan_columns}
    return probabilities


def a5_reference(pin, prompts):
    """Load the model independently of Sidecar and apply frozen E5 once to raw logits."""
    import torch

    from r1.c3.d3.learned import _temperature
    from r1.c3.train.metrics import apply_temperature
    from r1.c3.train.model import build_model

    require(torch.cuda.is_available(), "the offline A5 reference requires the leased CUDA device")
    spec = pin.model
    kwargs = {"head_form": spec["head_form"], "device": "cuda"}
    if spec["family"] != "laya":
        kwargs["dtype"] = getattr(torch, spec["dtype"])
    if "attn" in spec:
        kwargs["attn"] = spec["attn"]
    model = build_model(spec["family"], spec["base_path"], **kwargs)
    model.load(Path(pin.files["manifest"]["path"]).parent)
    model.eval()
    temperature = _temperature(json.loads(Path(pin.files["calibration"]["path"]).read_bytes()))
    predictions = {}
    with torch.no_grad():
        for name, fields in prompts.items():
            logits = model([DecisionPrompt(**fields)])["belief_logits"][0].float().cpu().numpy()
            predictions[name] = {"logits": logits.tolist(), "probs": apply_temperature(logits, temperature).tolist()}
    return {"predictions": predictions, "prompts": prompts, "sidecar_digest": pin.digest,
            "calibration_sha256": pin.files["calibration"]["sha256"], "temperature": temperature,
            "bin_order": list(BIN_OPTIONS), "torch_cuda": torch.version.cuda}
