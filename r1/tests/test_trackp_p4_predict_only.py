"""Desk tests with synthetic scores, proposals, artifacts and author decisions."""
from __future__ import annotations

from contextlib import contextmanager, nullcontext
from importlib.util import find_spec
import json
from pathlib import Path
import subprocess
import sys
from types import ModuleType, SimpleNamespace

import numpy as np
import pytest

from r1.c3.train import types
from r1.scripts.htcondor.trackp_p4 import p4_predict_only as pred


def _rows(nodes, modes, source):
    rows = []
    for node in sorted(nodes):
        for trial, mode in enumerate(modes, 1):
            instance = f"{node}__s100"
            rows.append({"proposal_id": f"{source}.{mode}:{instance}:t{trial:03d}", "node": node,
                         "instance_seed": 100, "instance": instance, "budget_index": trial,
                         "memory_mode": mode, "noop": trial == 1, "features": {"synthetic": trial}})
    return rows


def test_roster_covers_test_proposals_and_only_held_out_nodes():
    t0 = _rows(pred.B.ALL_T0, pred.B.T0_MODES, "s2")
    t1 = _rows(pred.T1_NODES, ["history"], "g5")
    assign = {row["instance"]: {"split": "test", "node": row["node"]} for row in t0 + t1}
    assert pred.arm_rows(t0, t1, "A5", assign, len(t0) + len(t1)) == t0 + t1
    assert {row["node"] for row in pred.arm_rows(t0, t1, "A5@lono:digits_mlp", assign, 2)} == {"digits_mlp"}
    assert {row["node"] for row in pred.arm_rows(t0, t1, "A5@loso:MLGym", assign, 5)} == {
        "mlgym_breakout_minatar", "mlgym_cifar10", "mlgym_fmnist", "mlgym_houseprice", "mlgym_titanic"
    }
    with pytest.raises(pred.PredictStop, match="coverage count"):
        pred.arm_rows(t0, t1, "A5", assign, len(t0) + len(t1) + 1)
    with pytest.raises(pred.PredictStop, match="unique"):
        pred.arm_rows(t0 + t0[:1], t1, "A5", assign, len(t0) + len(t1))


def test_prediction_vectors_use_phase2_temperature_once_and_include_noops():
    rows = [{"proposal_id": "inert", "noop": True}, {"proposal_id": "live", "noop": False}]
    logits = np.array([[3, *range(11)]], dtype=np.float32)
    temp = {"mode": "temperature", "temperature": 1.7}
    payload = pred.predictions(rows, {"live": object()}, logits, temp)
    assert payload["schema"] == pred.PREDICTIONS_SCHEMA
    probs = np.exp(logits - logits.max(axis=-1, keepdims=True))
    probs /= probs.sum(-1, keepdims=True)
    expected = pred.AF.apply_calibration(probs, rows[1:], temp)[0]
    assert payload["predictions"]["live"] == pytest.approx(expected)
    assert payload["predictions"]["inert"] == [1, *([0] * 11)]
    with pytest.raises(pred.PredictStop, match="nonfinite"):
        pred.predictions(rows, {"live": object()}, np.full((1, 12), np.nan), temp)
    with pytest.raises(pred.PredictStop, match="roster"):
        pred.predictions(rows, {"different": object()}, logits, temp)


def test_path_and_record_boundaries_refuse_labels_and_symlinks(tmp_path):
    with pytest.raises(pred.PredictStop, match="namespace"):
        pred.safe_path(tmp_path / "labels" / "renamed.json")
    with pytest.raises(ValueError):
        pred.safe_path(tmp_path / "test" / "proposals.jsonl")
    fixture = tmp_path / "campaign.json"
    fixture.write_text("{}")
    alias = tmp_path / "alias.json"
    alias.symlink_to(fixture)
    with pytest.raises(pred.PredictStop, match="unaliased"):
        pred.safe_path(alias)
    for field in ("delta_label", "y_eval", "candidate_metrics", "labels", "label_kind"):
        with pytest.raises(pred.PredictStop, match="field"):
            pred.require_feature_records([{"outer": {"inner": {field: 1}}}])
    pred.require_feature_records([{"delta_hat": -1, "parsed_metrics": {"validation": 2}}])


def test_table_bytes_and_fields_are_checked(tmp_path):
    raw = {"build.json": b"{}", "proposals.jsonl": b'{"node":"synth","source":"g5","features":{"a":null}}\n'}
    for name, value in raw.items():
        (tmp_path / name).write_bytes(value)
    spec = {"table": str(tmp_path), "table_sha256": {name: pred.sha(value) for name, value in raw.items()}}
    rows, _ = pred.table("g5", spec)
    assert np.isnan(rows[0]["features"]["a"])
    (tmp_path / "proposals.jsonl").write_text('{"label_kind":"audit"}\n')
    with pytest.raises(pred.PredictStop, match="SHA-256"):
        pred.table("g5", spec)


def test_prompts_fail_closed_on_missing_or_changed_replay(monkeypatch):
    from r1.c3.train import serialize_t1

    source = [{"proposal_id": "live", "features": {"fixture": 1}, "noop": False}]
    monkeypatch.setattr(serialize_t1, "table_diff_mode", lambda *_: True)
    monkeypatch.setattr(pred, "t0_prompts", lambda *_: ({}, "x"))
    args = (source, source, [], {}, {}, Path("/synthetic"), {})
    with pytest.raises(pred.PredictStop, match="could not be rendered"):
        pred.prompts_for(*args)
    prompt = types.DecisionPrompt(state="synthetic", proposal="synthetic")
    monkeypatch.setattr(pred, "t0_prompts", lambda *_: ({"live": (prompt, {"fixture": 9})}, "x"))
    with pytest.raises(pred.PredictStop, match="feature vector"):
        pred.prompts_for(*args)
    monkeypatch.setattr(pred, "t0_prompts", lambda *_: ({"live": (prompt, source[0]["features"])}, "hash"))
    rendered, digests = pred.prompts_for(*args)
    assert rendered == {"live": prompt}
    assert digests == {"prompt_sha256": pred.sha(pred.json_bytes({"live": pred.SD.prompt_to_dict(prompt)})),
                       "sweep2_campaign_files_sha256": "hash"}


def test_published_authorization_refuses_drafts_and_later_test_release(tmp_path):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(tmp_path), *args], text=True).strip()

    git("init", "--quiet")
    git("config", "user.name", "Synthetic")
    git("config", "user.email", "synthetic@example.test")
    (tmp_path / "runner").touch()
    git("add", "runner")
    git("commit", "-qm", "Synthetic executable")
    code = git("rev-parse", "HEAD")
    git("switch", "-qc", "publication")
    note = tmp_path / pred.NOTE
    note.parent.mkdir(parents=True)
    plan = tmp_path / "docs/r1/PLAN.md"
    stage = "## 10. Open decisions\n\n### 8 December 2026 (author)\n\n| ID | Decision |\n|---|---|\n"

    def publish(*, approved, run_id=pred.RUN_ID, row_count=1, suffix=""):
        note.write_text(f"approved: {approved}\nrun_id: {run_id}\ncode_commit: {code}\n"
                        f"inputs_manifest_sha256: {'f' * 64}\nreporting_threshold_held_device_hours: 12\n"
                        "scope: gate-source proposal features only; freeze before test label release\n"
                        "dev_replay_tolerance: 0.001\n"
                        "signed_by: Synthetic\n")
        digest = pred.sha(note.read_bytes())
        row = (f"| {pred.ROW} | Use the signed P.4 phase-2 A5 predict-only authorization "
               f"`{pred.NOTE}` (sha256 `{digest}`). |\n")
        plan.write_text(stage + row * row_count + suffix)
        git("add", "docs")
        git("commit", "-qm", "Synthetic publication")
        return git("rev-parse", "HEAD")

    draft = publish(approved="false")
    prior_row = ("| R1-P4-PHASE2-A5-PREDICT-ONLY | Use the signed P.4 phase-2 A5 predict-only authorization "
                 "`docs/r1/authorizations/trackp_p4_predict_only_20261208.md` "
                 f"(sha256 `{'a' * 64}`). |\n")
    prior_only = publish(approved="true", row_count=0, suffix=prior_row)
    wrong_run = publish(approved="true", run_id="trackp-p4-p2-a5-predict-20261208-a")
    duplicate = publish(approved="true", row_count=2)
    signed = publish(approved="true", suffix=prior_row)
    released = publish(approved="true", suffix="| R1-T1-LABELS-TEST-RELEASE | Synthetic release. |\n")
    git("switch", "--quiet", "--detach", code)
    with pytest.raises(pred.PredictStop, match="does not authorize"):
        pred.binding(tmp_path, draft)
    with pytest.raises(pred.PredictStop, match="does not authorize"):
        pred.binding(tmp_path, wrong_run)
    for rejected in (prior_only, duplicate):
        with pytest.raises(pred.PredictStop, match="exact author decision is absent"):
            pred.binding(tmp_path, rejected)
    assert pred.binding(tmp_path, signed)["code_commit"] == code
    with pytest.raises(pred.PredictStop, match="already published"):
        pred.binding(tmp_path, released)
    (tmp_path / "runner").write_text("dirty")
    with pytest.raises(pred.PredictStop, match="clean checkout"):
        pred.binding(tmp_path, signed)


@pytest.fixture
def production_test_torch(monkeypatch):
    """Keep the CLI regression runnable when only its synthetic model is available."""
    if find_spec("torch") is not None:
        import torch

        yield torch
        return

    class ArrayTensor(np.ndarray):
        def float(self):
            return self.astype(np.float32, copy=False)

        def cpu(self):
            return self

        def numpy(self):
            return np.asarray(self)

    @contextmanager
    def no_grad():
        yield

    torch = ModuleType("torch")
    torch.float32 = np.float32
    torch.arange = lambda *args, **kwargs: np.arange(*args, **kwargs).view(ArrayTensor)
    torch.zeros = lambda shape: np.zeros(shape, dtype=np.float32).view(ArrayTensor)
    torch.ones = lambda shape: np.ones(shape, dtype=np.float32).view(ArrayTensor)
    torch.no_grad = no_grad
    torch.nn = ModuleType("torch.nn")
    torch.nn.functional = ModuleType("torch.nn.functional")
    with monkeypatch.context() as patch:
        for module in (torch, torch.nn, torch.nn.functional):
            patch.setitem(sys.modules, module.__name__, module)
        # Clear consumers imported under the stub so later tests see the actual environment.
        from r1.c3 import train
        from r1 import scripts

        consumers = [(train, "losses"), (train, "trainer"), (train, "sft"), (scripts, "trackp")]
        new_imports = [(package, name) for package, name in consumers
                       if f"{package.__name__}.{name}" not in sys.modules]
        try:
            yield torch
        finally:
            for package, name in new_imports:
                imported = sys.modules.pop(f"{package.__name__}.{name}", None)
                if imported is not None and getattr(package, name, None) is imported:
                    delattr(package, name)


@pytest.mark.parametrize("arm", ["A5", "A5-qwen3.5-0.8b-base", "A5@lono:digits_mlp", "A5@loso:MLGym"])
def test_production_cli_writes_predictions_and_completion(arm, tmp_path, monkeypatch, capsys, production_test_torch):
    """Use fake inputs and a CPU forward through the signed production CLI path."""
    torch = production_test_torch
    from r1.c3.train import serialize, serialize_t1
    from r1.scripts import trackp
    from r1.scripts.htcondor.trackp_p4 import p4_a5_replay_probe as probe, p4_predict_kernels as kernels

    root = tmp_path.resolve()

    def fixture(name, raw):
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        return {"path": name, "sha256": pred.sha(raw)}

    t0 = _rows(pred.B.ALL_T0, pred.B.T0_MODES, "s2")
    t1 = [row | {"noop": False} for row in _rows(pred.T1_NODES, ["history"], "g5")]
    all_rows = t0 + t1
    assign = {row["instance"]: {"split": "dev" if row["node"] == "digits_mlp" else "test", "node": row["node"]}
              for row in all_rows}
    expected = [row for row in all_rows if arm in pred.FULL or row["node"] in pred.FOLDS[arm]]
    dev = [row for row in t0 if row["node"] == "digits_mlp"]
    noop = [1.0] + [0.0] * 11
    reference = {row["proposal_id"]: noop if row["noop"] else [0.0] + [1.0 / 11] * 11 for row in dev}
    prompt = types.DecisionPrompt(state="synthetic", proposal="fake change")
    dev_prompt_sha = pred.sha(pred.json_bytes({pid: pred.SD.prompt_to_dict(prompt) for pid in reference}))
    table_source = {"index_sha256": "1" * 64}
    setting_source = {"sha256": "2" * 64}
    settings = {"full": {"block": 16}, "tail": {"block": 8}}
    source_arm = "A5-qwen3.5-0.8b-base" if arm in pred.QWEN_ARMS else "A5"
    host = fixture(pred.P4.HOST_CONFIG, b"synthetic host")
    pin = {"arm": next(base for base, source in kernels.SOURCE_BY_BASE.items() if source == source_arm),
           "head_form": "synthetic", "staged_weights_sha256": {}, "host_config_sha256": host["sha256"],
           "grid": [{"run_dir": "synthetic"}]}
    inputs = fixture(pred.INPUTS, pred.json_bytes({
        "schema": "trackp_p4_predict_only_inputs/v1",
        "arms": {key: {"n_predictions": len(expected)} for key in pred.ARMS},
        "tables": {"sweep2": table_source, "g5": {}},
        "secondary_qwen_bin_tokens": {"source_arms": sorted(pred.QWEN_ARMS),
                                      "implementation": fixture("qwen.py", b"synthetic readout")},
        "kernel_settings": dict.fromkeys(pred.FULL, setting_source),
        "kernel_reference_logits": dict.fromkeys(pred.FULL, "synthetic"),
    }))

    def fake_prompts(rows, wanted):
        return {row["proposal_id"]: (prompt, row["features"]) for row in rows if row["proposal_id"] in wanted}

    def ledger_prompts(replay_root, source, wanted, tokens):
        assert replay_root == root and source == table_source
        return fake_prompts(t0, wanted), "3" * 64

    def dev_reference(_, ids):
        assert ids == reference.keys()
        return reference, "4" * 64

    monkeypatch.setattr(pred, "ROOT", root)
    monkeypatch.setattr(pred, "sys", SimpleNamespace(flags=SimpleNamespace(isolated=True),
                                                      dont_write_bytecode=True, stderr=sys.stderr))
    monkeypatch.setitem(sys.modules, "triton.runtime.autotuner", SimpleNamespace(Autotuner=object, Heuristics=object))
    monkeypatch.setenv("AR_HARNESS_ROOT", str(root))
    monkeypatch.setenv("HF_HOME", str(root / "hf"))
    monkeypatch.setenv("HF_HUB_OFFLINE", "1")
    monkeypatch.setenv("TRANSFORMERS_OFFLINE", "1")
    uuid = "GPU-00000000-0000-0000-0000-000000000001"
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", uuid)
    monkeypatch.setattr(pred, "authorize", lambda: {"inputs_sha256": inputs["sha256"], "dev_replay_tolerance": 0.0001})
    monkeypatch.setattr(pred, "verify_inference_code", lambda *_: None)
    monkeypatch.setattr(pred, "verify_coverage_binding", lambda *_: None)
    monkeypatch.setattr(pred, "load_arm", lambda *_: (pin, assign))
    monkeypatch.setattr(pred, "kernel_settings", lambda *_: (
        setting_source, settings, {"dev_prompt_sha256": dev_prompt_sha}, pin))
    monkeypatch.setattr(pred.P4, "git", lambda *_: pred.P4.CALLER.encode())
    monkeypatch.setattr(pred.P4, "assets_and_runtime", lambda *_: ({}, {"synthetic": True}))
    monkeypatch.setattr(pred, "verify_pin", lambda *_: (root, {"mode": "temperature", "temperature": 1.0}))
    monkeypatch.setattr(pred, "table", lambda part, _: (t0 if part == "sweep2" else t1, {}))
    monkeypatch.setattr(pred, "t0_prompts", ledger_prompts)
    monkeypatch.setattr(pred, "read_dev_reference", dev_reference)
    monkeypatch.setattr(serialize, "pool_tokenizers", lambda **_: {})
    monkeypatch.setattr(serialize_t1, "table_diff_mode", lambda *_: True)
    monkeypatch.setattr(serialize_t1, "table_prompts", lambda rows, _, **kw: fake_prompts(rows, kw["wanted"]))

    out = root / pred.RUN_ID / arm / "attempt-01"

    @contextmanager
    def lease(config, leased_uuid, leased_arm, attempt, authority, *, run_id):
        assert (leased_uuid, leased_arm, attempt, run_id) == (uuid, arm, 1, pred.RUN_ID)
        out.mkdir(parents=True)
        receipt = {"stop": None}
        yield out, receipt
        receipt["held_device_hours"] = 0.0

    class Model:
        bin_ids = torch.arange(12, dtype=torch.float32)

        def eval(self):
            pass

        def load(self, checkpoint):
            assert checkpoint == root

        def _token_rows(self, ids):
            return ids[:, None]

        def forward(self, prompts, return_state=False):
            assert prompts and return_state == (arm in pred.QWEN_ARMS)
            return {"belief_logits": torch.zeros((len(prompts), 12)), "state": torch.ones((len(prompts), 1))}

    monkeypatch.setattr(pred, "prediction_lease", lease)
    monkeypatch.setattr(trackp, "_build", lambda *_: (Model(), None, None, None))
    monkeypatch.setattr(kernels, "check_environment", lambda: None)
    monkeypatch.setattr(kernels, "KernelBatches",
                        lambda *_: SimpleNamespace(batch=lambda _: nullcontext(), observed=settings))
    monkeypatch.setattr(kernels, "check_trace", lambda path, **_: {"autotune_lines": len(path.read_text().splitlines())})
    monkeypatch.setattr(probe, "gpu_check", lambda leased_uuid: {"uuid": leased_uuid})

    result = pred.main(["predict", "--arm", arm, "--attempt", "1", "--assets", str(root), "--harness", str(root),
                        "--replay-root", str(root)])
    captured = capsys.readouterr()
    assert result == 0, captured.err
    payload = (out / "predictions.json").read_bytes()
    vectors = json.loads(payload)["predictions"]
    assert vectors.keys() == {row["proposal_id"] for row in expected}
    for row in expected:
        assert vectors[row["proposal_id"]] == pytest.approx(noop if row["noop"] else [0.0] + [1.0 / 11] * 11)
    receipt = json.loads((out / "complete.json").read_bytes())
    assert receipt["schema"] == "trackp_p4_predict_only_receipt/v1"
    assert receipt["authority"]["run_id"] == pred.RUN_ID
    assert receipt["predictions_sha256"] == pred.sha(payload)
    assert receipt["n_predictions"] == len(expected) and receipt["missing_for_gate"] == []
    assert receipt["kernel_replay"]["source_arm"] == source_arm
    assert receipt["kernel_replay"]["settings_sha256"] == setting_source["sha256"]
    assert receipt["kernel_replay"]["assignments"] == settings
    assert receipt["lease"]["held_device_hours"] == 0.0
    if arm in pred.FULL:
        assert receipt["dev_replay"]["dev_prompt_sha256"] == dev_prompt_sha
        assert receipt["dev_replay"]["n_compared"] == len(reference)
    else:
        assert "dev_replay" not in receipt
    if arm in pred.QWEN_ARMS:
        native = (out / "qwen-bin-logits.json").read_bytes()
        assert receipt["qwen_bin_logits_sha256"] == pred.sha(native)
        assert json.loads(native) == {"schema": "trackp_p4_qwen_bin_logits/v1",
                                      "inert_proposal_ids": sorted(row["proposal_id"] for row in expected if row["noop"]),
                                      "logits": {row["proposal_id"]: list(range(12)) for row in expected if not row["noop"]}}
    else:
        assert not (out / "qwen-bin-logits.json").exists()


def test_package_reproduces_all_preselect_values_and_qwen_readout_binding():
    inputs = json.loads((pred.ROOT / pred.INPUTS).read_bytes())
    assert inputs["arms"].keys() == pred.ARMS
    pred.verify_coverage_binding(pred.ROOT, inputs)
    assert sum(entry["n_predictions"] for entry in inputs["arms"].values()) == 32674
    for arm, binding in inputs["arms"].items():
        pin = json.loads(pred.checked(pred.ROOT / binding["pin"]["path"], binding["pin"]["sha256"]))
        source = pin["sources"]["selection"]
        selection = json.loads(pred.checked(pred.ROOT / source["path"], source["sha256"]))
        preselect = pred.checked(pred.ROOT / binding["preselect"]["path"], binding["preselect"]["sha256"])
        assert arm == pin["freeze_arm"]
        assert preselect == pred.json_bytes(pred.preselect_record(pin, selection))
        assert "calibration_published_main" in pin["launch"]
        assert "published_main" not in pin["launch"]
    model_code = inputs["secondary_qwen_bin_tokens"]["implementation"]
    pred.checked(pred.ROOT / model_code["path"], model_code["sha256"])


def test_sweep2_replay_checks_extract_bytes_before_using_a_prompt(tmp_path, monkeypatch):
    monkeypatch.setattr(pred, "ROOT", tmp_path)
    batch = tmp_path / "batch"
    sweep = batch / "sweeps" / "none"
    instance = "digits_mlp__s104"
    ledger = sweep / "ledgers" / instance / "root_trials.jsonl"
    root = sweep / "roots" / f"{instance}.json"
    mode = sweep / "manifest.json"
    files = {ledger: b'{"budget_index":1,"delta_vs_best":0.1}\n',
             root: b'{"start_files":{}}', mode: b'{}'}
    for path, data in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    extract = tmp_path / "EXTRACT.json"
    extract.write_bytes(pred.json_bytes({"files": {p.relative_to(batch).as_posix(): {"sha256": pred.sha(data)}
                                                   for p, data in files.items()}}))
    manifest = str(mode.relative_to(tmp_path))
    index = tmp_path / "index.json"
    index.write_bytes(pred.json_bytes({"sweeps": [{"manifest": manifest}], "sweep2": {"extract": {
        "path": "batch/EXTRACT.json", "sha256": pred.sha(extract.read_bytes())}}}))
    source = {"index": str(index), "index_sha256": pred.sha(index.read_bytes()),
              "extract": {"path": "EXTRACT.json", "sha256": pred.sha(extract.read_bytes())}}
    proposal_id = f"s2:{instance}:t002"
    prompt = types.DecisionPrompt(state="synthetic", proposal="synthetic")
    spec = {"runs": 20, "memory_mode": "none"}
    monkeypatch.setattr(pred.D, "sweep_replay_inputs",
                        lambda *_, **kw: {"specs": {"s2": (spec, sweep)},
                                         "noise": {"digits_mlp": {"sigma_node": 1.0}}})
    monkeypatch.setattr(pred.SD, "campaign_prompts", lambda *_, **kw: {proposal_id: (prompt, {})})
    rendered, _ = pred.t0_prompts(tmp_path, source, {proposal_id}, {})
    assert rendered == {proposal_id: (prompt, {})}
    ledger.write_bytes(files[ledger].replace(b"0.1", b"0.2"))
    with pytest.raises(pred.PredictStop, match="SHA-256"):
        pred.t0_prompts(tmp_path, source, {proposal_id}, {})



def test_inference_modules_match_phase2_caller(tmp_path, monkeypatch):
    pred.verify_inference_code(pred.ROOT)
    path = tmp_path / "module.py"
    path.write_text("changed")
    monkeypatch.setattr(pred, "INFERENCE_PATHS", (path.name,))
    monkeypatch.setattr(pred.P4, "git", lambda *_: b"original")
    with pytest.raises(pred.PredictStop, match="inference module differs"):
        pred.verify_inference_code(tmp_path)


def test_dev_reference_digest_membership_and_replay(tmp_path, monkeypatch):
    monkeypatch.setattr(pred, "ROOT", tmp_path)
    monkeypatch.setattr(pred, "PHASE2_ROOT", tmp_path)
    path = tmp_path / "cell/calibrated/predictions.json"
    path.parent.mkdir(parents=True)
    receipt = tmp_path / "calibration-receipt.json"
    inert = [1.0] + [0.0] * 11
    live = [0.0, 0.7, 0.3] + [0.0] * 9
    pinned = {"inert": inert, "live": live}
    selection = "1" * 64
    checkpoint = "2" * 64
    temperature = "3" * 64
    tree = "4" * 64
    data = "5" * 64
    path.write_bytes(pred.json_bytes({"arm": "kev-4b", "variant": "pooled", "fold": "full",
                                     "lr": 1e-4, "seed": 0, "data_sha256": data,
                                     "checkpoint_sha256": checkpoint, "selection_sha256": selection,
                                     "calibration_sha256": temperature, "probabilities": pinned}))
    digest = pred.sha(path.read_bytes())
    receipt.write_bytes(pred.json_bytes({"selection_sha256": selection, "temperature_sha256": temperature,
                                         "best_tree_sha256": tree, "predictions_sha256": digest}))
    pin = {"arm": "kev-4b", "variant": "pooled", "sources": {"selection": {"sha256": selection},
           "calibration_complete": {"path": receipt.name, "sha256": pred.sha(receipt.read_bytes())}},
           "grid": [{"run_dir": "cell", "best_tree_sha256": tree, "temperature_sha256": temperature,
                     "best_manifest": {"sha256": checkpoint}, "data_sha256": data, "lr": 1e-4, "seed": 0}]}
    reference = pred.read_dev_reference(pin, {"inert", "live", "extra_dev"})
    same = pred.compare_dev_replay({"test-feature-only": live, **pinned}, *reference)
    assert same == {"phase2_predictions_sha256": digest, "n_compared": 2,
                    "max_abs_error": 0.0, "absolute_tolerance": 1e-3}
    with pytest.raises(pred.PredictStop, match="exceeded"):
        pred.compare_dev_replay(pinned | {"live": [0.0, 0.702, 0.298] + [0.0] * 9}, *reference)
    with pytest.raises(pred.PredictStop, match="omit"):
        pred.compare_dev_replay({"live": live}, *reference)
    with pytest.raises(pred.PredictStop, match="undeclared"):
        pred.read_dev_reference(pin, {"live"})
    path.write_bytes(path.read_bytes() + bytes([10]))
    with pytest.raises(pred.PredictStop, match="SHA-256"):
        pred.read_dev_reference(pin, set(pinned))


def test_qwen_uses_one_forward_for_primary_and_native_logits():
    torch = pytest.importorskip("torch")

    class Qwen:
        bin_ids = torch.arange(12)
        calls = 0

        def eval(self):
            pass

        def _token_rows(self, ids):
            return torch.stack([ids, ids * 2], dim=1).float()

        def forward(self, prompts, return_state):
            assert return_state and not torch.is_grad_enabled()
            self.calls += 1
            return {"belief_logits": torch.zeros((len(prompts), 12)),
                    "state": torch.tensor([[2.0, prompt] for prompt in prompts])}

    model = Qwen()
    primary, native = pred.qwen_logits(model, {"first": 3.0, "second": 5.0})
    assert model.calls == 1
    assert primary.tolist() == [[0.0] * 12] * 2
    assert native == {"first": [8.0 * i for i in range(12)], "second": [12.0 * i for i in range(12)]}
    prompts, _, _ = pred.score_in_order(model, {"later": 3.0, "another": 5.0, "inert": 0.0},
                                        {"later", "inert"}, qwen=True)
    assert list(prompts) == ["inert", "later", "another"]
    assert model.calls == 3


def test_attempt_admission_receipts_and_one_verified_card_loss_retry(tmp_path, monkeypatch):
    from r1.c3.train import run
    from r1.scripts.htcondor.trackp_p4 import p4_direct

    monkeypatch.setattr(pred, "PHASE2_ROOT", tmp_path)
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", "GPU-synthetic")
    original_gpu_lease = run.gpu_lease
    monkeypatch.setattr(run, "gpu_lease",
                        lambda *a, **k: original_gpu_lease(*a, **k, marker_path=tmp_path / "marker"))
    monkeypatch.setattr(run, "_leased_card", lambda *_: (0, "GPU-synthetic"))
    monkeypatch.setattr(run, "foreign_compute_processes", lambda _: {"count": 0, "memory_mib": 0})
    monkeypatch.setattr(run, "_check_cuda_card", lambda _: None)
    card = {"uuid": "GPU-synthetic", "name": "Ada", "compute_capability": "8.9", "memory_free_mib": 0}

    def query_card(_):
        if not card:
            raise p4_direct.Refusal("missing card")
        return card.copy()

    monkeypatch.setattr(p4_direct, "query_card", query_card)
    config = {"direct": {"lock_dir": str(tmp_path / "locks"), "min_free_mib": 100},
              "gpu": {"name": "Ada", "compute_capability": "8.9"}}
    arm = "A5"
    arm_root = tmp_path / pred.RUN_ID / arm
    authority = {"code_commit": "original", "published_main": "first"}

    def lease(attempt, binding=authority):
        return pred.prediction_lease(config, "GPU-synthetic", arm, attempt, binding)

    with pytest.raises(pred.PredictStop, match="free-memory floor"), lease(1):
        pytest.fail("admission should have refused")
    assert not (arm_root / "attempt-01").exists()

    card.update(memory_free_mib=100)
    admitted = card.copy()
    with pytest.raises(RuntimeError, match="GPU error"), lease(1):
        card.clear()
        raise RuntimeError("GPU error")
    first = arm_root / "attempt-01/lease-receipt.json"
    persisted = json.loads(first.read_bytes())
    assert persisted["stop_class"] == "infrastructure"
    assert persisted["card_loss"] == "missing card"
    card.update(admitted)
    with pytest.raises(pred.PredictStop, match="infrastructure STOP"), lease(2, {"code_commit": "changed"}):
        pytest.fail("retry should have refused a different authority")
    with lease(2, authority | {"published_main": "later"}) as (out, record):
        assert out == arm_root / "attempt-02"
        assert record["attempt"] == 2
    assert json.loads((out / "lease-receipt.json").read_bytes())["stop"] is None
    with pytest.raises(pred.PredictStop, match="already exists"), lease(2):
        pytest.fail("retry should have refused the prior directory")



def test_dev_projection_carries_only_primary_dev_prompts(tmp_path):
    from r1.c3.train import p4_phase2

    prompt = pred.SD.prompt_to_dict(types.DecisionPrompt(state="synthetic", proposal="synthetic"))
    instance = {"dev": "digits_mlp__s100", "train": "digits_mlp__s101", "test": "digits_mlp__s102"}
    assign = {name: {"split": split, "node": "digits_mlp"} for split, name in instance.items()}
    source = "c3_20261121T013137Z_none"
    pid = f"{source}:{instance['dev']}:t001"
    data = tmp_path / "out/full/pooled/data"
    data.mkdir(parents=True)
    original_rows = [{"proposal_id": pid if split == "val" else f"{source}:{instance['train']}:t002",
                      "tier": "T0", "node": "digits_mlp", "corpus": "sweep2", "split": split,
                      "label_kind": "rule_noop", "prompt": prompt, "y": [1.0] + [0.0] * 11}
                     for split in ("val", "train")]
    data_rows = "".join(json.dumps(row) + chr(10) for row in original_rows).encode()
    (data / "rows.jsonl").write_bytes(data_rows)
    manifest = pred.json_bytes({"rows_sha256": pred.sha(data_rows), "label_status": p4_phase2.PHASE2_LABEL,
                                "counts": {"val": 1}, "phase2": {"paper_commit": pred.P4.CALLER,
                                "fold": "full", "variant": "pooled",
                                "predup_primary_sha256": pred.sha(pid.encode())}})
    (data / "sft_data.json").write_bytes(manifest)
    pin = {"freeze_arm": "A5", "variant": "pooled", "grid": [{"data_sha256": pred.sha(manifest),
           "run_dir": "out/full/pooled/kev/attempt-01"}]}
    projected = pred.stage_dev_prompts(tmp_path, pin, assign)
    projection = tmp_path / "dev-only.json"
    raw = pred.json_bytes(projected)
    projection.write_bytes(raw)
    prompts, rows, ids = pred.load_dev_prompts(projection, pred.sha(raw), pin, assign)
    assert list(prompts) == [pid] and ids == {pid}
    assert rows == [{"proposal_id": pid, "prompt": json.loads(json.dumps(prompt)), "noop": True}]
    rows[0]["proposal_id"] = f"{source}:{instance['test']}:t001"
    with pytest.raises(pred.PredictStop, match="development rows"):
        pred.dev_proposal_ids({"rows": rows}, assign)
    with pytest.raises(pred.PredictStop, match="SHA-256"):
        pred.load_dev_prompts(projection, "0" * 64, pin, assign)
    with pytest.raises(ValueError):
        pred.load_dev_prompts(tmp_path / "test" / "prompts.json", pred.sha(raw), pin, assign)


def test_dev_source_gate_and_production_approval_are_distinct(monkeypatch):
    real_git = pred.P4.git
    monkeypatch.setattr(pred.P4, "git", lambda root, *args: b"" if args[0] == "status" else real_git(root, *args))
    authority = pred.dev_scope(pred.ROOT, "5766d5a092d496942997fb497d95d43d95ac63ba")
    assert authority["scope"] == "released development engineering only"
    assert authority["run_id"] == pred.DEV_RUN
    assert authority["phase2_note_sha256"] == pred.PHASE2_NOTE_SHA


def test_infrastructure_retry_refuses_prior_prediction_output(tmp_path):
    (tmp_path / "attempt-01").mkdir()
    (tmp_path / "attempt-01/predictions.json").touch()
    with pytest.raises(pred.PredictStop, match="prediction output"):
        pred.check_attempt(tmp_path, 2, {"code_commit": "fixture"}, "A5")


def test_verify_pin_refuses_missing_and_changed_checkpoint_tree(tmp_path):
    grid = {"run_dir": "cell/attempt-01", "best_tree_sha256": "0" * 64}
    pin = {"grid": [grid]}
    with pytest.raises(pred.PredictStop, match="checkpoint tree is missing"):
        pred.verify_pin(tmp_path, tmp_path, pin, {}, tmp_path)
    checkpoint = tmp_path / grid["run_dir"] / "stage_s/best"
    checkpoint.mkdir(parents=True)
    (checkpoint / "manifest.json").write_text("{}")
    with pytest.raises(pred.PredictStop, match="differs from the frozen pin"):
        pred.verify_pin(tmp_path, tmp_path, pin, {}, tmp_path)
    grid["best_tree_sha256"] = pred.AF.tree_sha256(checkpoint)
    grid["best_manifest"] = {"sha256": "1" * 64}
    with pytest.raises(pred.PredictStop, match="SHA-256 differs"):
        pred.verify_pin(tmp_path, tmp_path, pin, {}, tmp_path)



def test_engineering_cli_refuses_replay_root_before_any_data_access(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(pred.sys, "flags", SimpleNamespace(isolated=True))
    monkeypatch.setattr(pred.sys, "dont_write_bytecode", True)

    def publication_should_not_be_read():
        pytest.fail("the CLI must refuse before opening the publication")

    monkeypatch.setattr(pred, "published_main", publication_should_not_be_read)
    args = ["predict", "--arm", "A5", "--attempt", "1", "--assets", str(tmp_path),
            "--harness", str(tmp_path), "--dev-replay-only", "--dev-prompts-sha256", "0" * 64]
    assert pred.main([*args, "--replay-root", str(tmp_path / "test")]) == 2
    assert "staged dev projection digest" in capsys.readouterr().err


def test_kernel_sources_bind_full_arms_and_fold_bases():
    from r1.scripts.htcondor.trackp_p4 import p4_predict_kernels as kernels

    inputs = json.loads((pred.ROOT / pred.INPUTS).read_bytes())
    assert inputs["kernel_settings"].keys() == pred.FULL
    for base, arm in kernels.SOURCE_BY_BASE.items():
        _, settings, identity, source = pred.kernel_settings(inputs, arm)
        assert identity["reference_logits_sha256"] == inputs["kernel_reference_logits"][arm]
        assert len(settings["full"]) == len(settings["tail"]) == 6
        assert source["arm"] == base
        if arm == "A5":
            assert settings["full"] != settings["tail"]
    for arm, entry in inputs["arms"].items():
        pin = json.loads((pred.ROOT / entry["pin"]["path"]).read_bytes())
        source_arm = kernels.SOURCE_BY_BASE[pin["arm"]]
        expected = json.loads((pred.ROOT / inputs["arms"][source_arm]["pin"]["path"]).read_bytes())
        for key in ("arm", "head_form", "staged_weights_sha256", "host_config_sha256"):
            assert pin[key] == expected[key], (arm, key)


def test_kernel_capture_cannot_bypass_dev_scope(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(pred.sys, "flags", SimpleNamespace(isolated=1))
    monkeypatch.setattr(pred.sys, "dont_write_bytecode", True)
    monkeypatch.setattr(pred, "published_main", lambda: pytest.fail("must refuse before publication lookup"))
    argv = ["predict", "--arm", "A5-kev-0.8b", "--attempt", "1", "--assets", str(tmp_path),
            "--harness", str(tmp_path), "--capture-kernel-pins"]
    assert pred.main(argv) == 2
    assert "kernel capture is dev-only" in capsys.readouterr().err


def test_kernel_batch_capture_and_pin_before_forward(tmp_path):
    from r1.scripts.htcondor.trackp_p4 import p4_predict_kernels as kernels

    class Config:
        def __init__(self, warps):
            self.warps = warps

        def all_kwargs(self):
            return {"num_warps": self.warps}

    class Autotuner:
        def __init__(self, name):
            self.base_fn = SimpleNamespace(__module__="fla.fake", __name__=name)
            self.configs = [Config(1), Config(4)]
            self.cache = {}

        def run(self, size):
            self.best_config = self.configs[-1 if size == 16 else 0]
            return self.best_config.warps

    class Heuristics:
        def __init__(self, wrapped):
            self.fn = wrapped

    def load_module(name):
        assert name == "fla.fake"
        return module

    module = SimpleNamespace(kernel=Heuristics(Autotuner("kernel")))
    capture = kernels.KernelBatches(Autotuner, Heuristics, load_module=load_module)
    with capture.batch(16):
        assert module.kernel.fn.run(16) == 4
    with capture.batch(3):
        assert module.kernel.fn.run(3) == 1
    assert capture.observed == {"full": {"fla.fake.kernel": {"num_warps": 4}},
                                "tail": {"fla.fake.kernel": {"num_warps": 1}}}
    with pytest.raises(pred.PredictStop, match="executed before"):
        kernels.KernelBatches(Autotuner, Heuristics, capture.observed, load_module=load_module)

    module.kernel = Heuristics(Autotuner("kernel"))
    pinned = kernels.KernelBatches(Autotuner, Heuristics, capture.observed, load_module=load_module)
    with pinned.batch(16):
        assert len(module.kernel.fn.configs) == 1
        assert module.kernel.fn.run(3) == 4
        with pytest.raises(pred.PredictStop, match="unbound Triton autotuner"):
            Autotuner("decoy").run(16)
    with pinned.batch(3):
        assert module.kernel.fn.run(16) == 1
    assert pinned.observed == capture.observed

    trace = tmp_path / "autotune.stdout"
    trace.write_text("Triton autotuning for function decoy finished\n")
    assert kernels.check_trace(trace, capture=True)["autotune_lines"] == 1
    with pytest.raises(pred.PredictStop, match="autotune line"):
        kernels.check_trace(trace, capture=False)
