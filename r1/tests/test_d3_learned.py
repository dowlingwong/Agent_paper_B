"""Synthetic D.3b forecasts through the G1 and G7 interfaces."""
from __future__ import annotations

import hashlib
import json
from types import SimpleNamespace

import numpy as np
import pytest
import yaml

from r1.c3 import arms_freeze
from r1.c3.d3 import adapter, assemble, learned
from r1.c3.d3.campaign_chunk import main as chunk_main, sha256sums
from r1.c3.d3.snapshots import SnapshotRecorder
from r1.c3.serve import PinError, Sidecar
from r1.c3.train import serialize
from r1.c3.train.types import BIN_OPTIONS
from r1.tests.test_d3_adapter import HARNESS, FakeWorker, ToggleManager, _spec, load_manifest, manifest_dict
from r1.tests.test_trackp_serialize import _ledger, _long_ledger, _view


def _sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _json(path, data):
    path.write_text(json.dumps(data))
    return path


def _pin(path, root):
    return {"path": path.relative_to(root).as_posix(), "sha256": _sha(path)}


@pytest.fixture
def frozen(tmp_path, monkeypatch):
    base = tmp_path / "base"
    base.mkdir()
    names = ["config.json", "model.safetensors", "tokenizer.json", "tokenizer_config.json"]
    files = {}
    for name in names:
        path = base / name
        path.write_text(name)
        files[name] = {"sha256": _sha(path)}
    model = {"family": "kev", "base_repo": "synthetic/base", "base_revision": "c" * 40}
    config = _json(tmp_path / "host.json", {"bases": {"kev": model}, "gpu": {"dtype": "bfloat16"}})
    monkeypatch.setattr(yaml, "safe_load", lambda _: {"models": {"synthetic": {
        "repo": model["base_repo"], "revision": model["base_revision"], "files": files}}})
    checkpoint = tmp_path / "best"
    (checkpoint / "adapter").mkdir(parents=True)
    adapter_file = checkpoint / "adapter" / "adapter_model.safetensors"
    head_file = checkpoint / "heads.safetensors"
    adapter_file.write_text("adapter")
    head_file.write_text("heads")
    a5_temp = _json(checkpoint / "temperature.json", {"temperature": 2.5, "fitted_on": "val"})
    manifest = _json(checkpoint / "manifest.json", {"family": "kev", "head_form": "softmax12",
                     "pointer_temperature": 1.0, "files": {
                         str(p.relative_to(checkpoint)): _sha(p) for p in (adapter_file, head_file)}})
    tree = arms_freeze.tree_sha256(checkpoint)
    p4 = _json(tmp_path / "p4.json", {"schema": "trackp_p4_arm_pin/v1", "arm": "kev", "base": model,
                                   "host_config_sha256": _sha(config),
                                   "staged_weights_sha256": {f"synthetic/{k}": v["sha256"]
                                                             for k, v in files.items()},
                                   "grid": [{"best_tree_sha256": tree, "temperature_sha256": _sha(a5_temp),
                                             "best_manifest": {"name": "manifest.json", "sha256": _sha(manifest)}}]})
    a3 = tmp_path / "booster.txt"
    a3.write_text("synthetic booster")
    a3_temp = _json(tmp_path / "a3-temperature.json", {"mode": "temperature", "temperature": 2.0})
    data = {"schema": arms_freeze.RECORD_SCHEMA, "arms": {
        "A3": {"checkpoint": _pin(a3, tmp_path), "calibration": _pin(a3_temp, tmp_path),
               "calibration_mode": "temperature"},
        "A5": {"checkpoint": {"path": "best", "sha256": tree}, "calibration": _pin(a5_temp, tmp_path),
               "p4_arm_pin": _pin(p4, tmp_path)}}}
    record = tmp_path / "arms-frozen.md"
    record.write_text("synthetic record\n\n```json\n" + json.dumps(data) + "\n```\n")
    return (record, _sha(record), tmp_path), {"base": base, "host_config": config}


def test_frozen_a3_matches_non_inert_temperature_and_refuses_changed_calibration(frozen):
    args, _ = frozen
    raw = np.arange(1, 13, dtype=float)
    raw /= raw.sum()

    class Booster:
        def __init__(self, *, model_file):
            assert model_file == str(args[2] / "booster.txt")

        def model_to_string(self):
            return "synthetic booster"

        def predict(self, matrix):
            assert matrix.shape == (1, len(learned.arms_freeze.FEATURES))
            return [raw]

    prior = learned.load_a3(*args, booster_loader=Booster)
    row = {"features": {k: 0.0 for k in learned.arms_freeze.FEATURES}}
    p = np.sqrt(raw[1:] / raw[1:].sum())
    expected = np.r_[0.0, p / p.sum()]
    np.testing.assert_allclose(prior.forecast(row).probs, expected)
    stage = load_manifest(stage="b", arms=["A3", "A5"])
    constants = adapter.load_constants(stage)
    node = adapter.load_registered_node("digits_mlp", repo_root=HARNESS)
    ctx = adapter.node_context("digits_mlp", HARNESS / "nodes" / "digits_mlp", node, constants)
    ctl = adapter.build_controller("A3", ctx, constants, learned={"A3": adapter.LearnedArm("A3", prior)})
    assert ctl.prior is prior and ctl.verify_runs == 2
    _json(args[2] / "a3-temperature.json", {"mode": "temperature", "temperature": 3.0})
    with pytest.raises(PinError, match="a3-temperature"):
        learned.load_a3(*args, booster_loader=Booster)


@pytest.mark.parametrize("relative", ["best/temperature.json", "best/heads.safetensors",
                                     "best/adapter/adapter_model.safetensors", "best/manifest.json",
                                     "base/tokenizer.json", "base/model.safetensors", "p4.json", "host.json"])
def test_a5_refuses_changed_frozen_bytes(frozen, relative):
    args, kwargs = frozen
    pin = learned.bind_a5(*args, **kwargs)
    (args[2] / relative).write_text("changed")
    with pytest.raises(PinError, match="sha256|SHA-256"):
        pin.verify() if relative != "best/temperature.json" else learned.bind_a5(*args, **kwargs)


def test_frozen_a5_uses_sft_input_once_per_new_forecast_and_keeps_bin_order(frozen, tmp_path, monkeypatch, capsys):
    torch = pytest.importorskip("torch")
    args, kwargs = frozen
    pin = learned.bind_a5(*args, **kwargs)
    prompts = []
    logits = np.array([-7, -8, -9, -6, -5, -4, -3, 0, 2, 3, 4, 8])

    class Model:
        def load(self, path):
            assert path == tmp_path / "best"

        def eval(self):
            pass

        def __call__(self, batch):
            prompts.extend(batch)
            return {"belief_logits": torch.tensor([logits.tolist()])}

    class CharacterTokenizer:
        def __call__(self, text, *, add_special_tokens):
            assert not add_special_tokens
            return {"input_ids": list(text[::2])}

    tokenizers = dict.fromkeys(serialize.POOL, CharacterTokenizer())
    def local_pool(*, local_files_only):
        assert local_files_only
        return tokenizers

    monkeypatch.setattr(serialize, "pool_tokenizers", local_pool)
    loader = learned.FrozenA5Loader(lambda model: Model())
    service = Sidecar(pin, loader)
    url = service.start()
    try:
        manifest = _json(tmp_path / "campaign-manifest.json", manifest_dict(stage="b", arms=["A3", "A5"]))
        assert chunk_main([
            "check-learned", "--manifest", str(manifest), "--record", str(args[0]), "--record-sha256", args[1],
            "--artifacts", str(args[2]), "--arm", "A5", "--node", "digits_mlp", "--base", str(kwargs["base"]),
            "--host-config", str(kwargs["host_config"]), "--sidecar-url", url,
        ]) == 0
        receipt = json.loads(capsys.readouterr().out)
        assert receipt["digest"] == pin.digest and receipt["label"] == "ENGINEERING_ONLY"
        assert receipt["verify_seeds"]["seed_count"] == 160
        assert service.calls == 0
        stage = adapter.load_manifest(manifest)
        constants = adapter.load_constants(stage)
        factory = adapter.make_campaign_factory(
            stage, constants, harness=HARNESS, apply_env=False,
            manager_factory=lambda m, s, r: ToggleManager(), worker_factory=lambda p, s: FakeWorker(p, s),
            learned={"A5": adapter.LearnedArm("A5", pin, sidecar_url=url)},
        )
        spec = _spec(arm="A5", stage="b")
        campaign_dir = tmp_path / "campaign"
        recorder = SnapshotRecorder(out_dir=campaign_dir, stage="b", arm="A5", node=spec.node, repetition=0,
                                    instance_id=spec.instance_id(6201))
        options, _ = factory(spec, 6201, campaign_dir, recorder)
        ctl = options["controller"]
        assert options["verify_seed_base"] == 20000 and options["verify_runs"] == 2
        assert options["action_versions"].verify_split_policy == "vary"

        def view(replay, epoch, provisional=None):
            return SimpleNamespace(**{**vars(replay), "epoch": epoch}, budget={}, provisional=provisional,
                                   input_hash=lambda: "fixture")

        long = _long_ledger(40)
        e1 = view(_view(long, len(long) - 1), "E1")
        expected = serialize.serialize_view(e1, ctl.ctx, tokenizers=tokenizers)
        assert expected.meta["history_dropped"] > 0
        first = ctl.decide(e1, {"continue": True, "skip": True})
        assert first.llm_calls == 0 and service.calls == 1
        assert (prompts[0].state, prompts[0].proposal, prompts[0].options) == (
            expected.state, expected.proposal, BIN_OPTIONS)
        p = np.exp((logits - logits.max()) / 2.5)
        np.testing.assert_allclose(first.detail["probs"], p / p.sum())
        e2 = view(_view(long, len(long) - 1), "E2", {"own_outcome": "PRIVATE"})
        assert ctl.keep_prior(e2).source.endswith(":e1_forecast")
        assert service.calls == 1
        from r1.c3.features import ReplayProposal

        changed = e2.proposal.extra["structured_edit"]
        e2.proposal = ReplayProposal(extra={"structured_edit": {**changed, "new": "0.99"}})
        assert ctl.keep_prior(e2).source.endswith(":e2_forecast")
        decision = ctl.decide(e2, {"verify": False})
        assert decision.llm_calls == 0 and service.calls == 2
        assert decision.detail["keep_prior_origin"] == "e2_forecast"
        assert "PRIVATE" not in prompts[-1].state
        expected = serialize.serialize_view(e2, ctl.ctx, tokenizers=tokenizers)
        assert (prompts[-1].state, prompts[-1].proposal) == (expected.state, expected.proposal)

        rows = _ledger()
        duplicate = view(_view([{**rows[0]}, {**rows[1]},
                                {**rows[1], "budget_index": 3}], 2), "E1")
        assert ctl.decide(duplicate, {"skip": True}).detail["skip_reason"] == "rule_duplicate"
        noop = view(_view([rows[0], rows[1]], 1), "E1")
        live = rows[0]["extra"]["manager"]["structured_edit"]
        noop.proposal = ReplayProposal(extra={"structured_edit": {**live, "old": "64"}})
        assert ctl.decide(noop, {"skip": True}).detail["skip_reason"] == "rule_noop"
        assert service.calls == 2
    finally:
        service.stop()


def test_g7_fallback_gate_uses_sealed_events_of_completed_attempts(tmp_path):
    chunk = tmp_path / "accepted"
    campaign = chunk / "campaigns" / "digits_mlp__s6201"
    campaign.mkdir(parents=True)
    meta = {"stage": "b", "arm": "A5", "node": "digits_mlp", "repetition": 0,
            "status": "complete", "instances": [campaign.name]}
    _json(chunk / "chunk.json", meta)
    _json(campaign / "summary.json", {"arm": "A5", "node": "digits_mlp", "repetition": 0,
                                     "instance_seed": 6201, "status": "complete"})
    valid = {"event_type": "control_decision", "payload": {"detail": {"sidecar_compute_s": 0.01}}}
    fallback = {"event_type": "control_decision", "payload": {"detail": {"fallback": "prior_unavailable: error"}}}
    unavailable = {"event_type": "prior_unavailable", "payload": {}}
    events = campaign / "events.jsonl"

    def write_events(stream):
        events.write_text("".join(json.dumps({"campaign_id": campaign.name, **e}) + "\n" for e in stream))

    write_events([valid] * 99 + [fallback, unavailable])
    sha256sums(chunk)
    assert assemble.check_stage_b_fallbacks([chunk])["share"] == 0.01
    with pytest.raises(assemble.AssembleStop, match="repeated logical"):
        assemble.check_stage_b_fallbacks([chunk, chunk])
    write_events([valid] * 98 + [fallback, unavailable] * 2)
    with pytest.raises(assemble.AssembleStop, match="seal"):
        assemble.check_stage_b_fallbacks([chunk])
    sha256sums(chunk)
    with pytest.raises(assemble.AssembleStop, match="2/100"):
        assemble.check_stage_b_fallbacks([chunk])
    _json(chunk / "chunk.json", {**meta, "status": "stopped"})
    with pytest.raises(assemble.AssembleStop, match="complete accepted attempt"):
        assemble.check_stage_b_fallbacks([chunk])
