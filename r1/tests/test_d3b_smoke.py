"""Desk checks of the official smoke with synthetic models and job observations."""
from __future__ import annotations

import json
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np
import pytest

from r1.c3 import arms_freeze
from r1.c3.control import RuleController
from r1.c3.d3 import adapter, d3b_smoke, d3b_smoke_cases, learned
from r1.c3.d3.d3b_launch import LaunchStop, digest, verify_receipts
from r1.c3.d3.d3b_smoke import ENV, PACKAGE, PREP, RECORD, ROOT, AdaSmoke, manager_trial, read_json
from r1.c3.d3.d3b_smoke_cases import CASES, Smoke, SmokeAdmissionRefusal
from r1.c3.d3.d3b_smoke_fixture import Fixture, prompt_sha
from r1.c3.d3_sidecar import D3SidecarPrior, D3SidecarRuleController
from r1.c3.prior_model import FixedPrior
from r1.c3.serve import Sidecar, write_fake_pin, Pin
from r1.c3.train.serialize import POOL
from r1.harness import harness_root

FIXTURE = ROOT / PACKAGE / "fixture.json"
PROBS = [0.0] * 11 + [1.0]
FALLBACK = [0.0, 1.0] + [0.0] * 10


class FakeAda:
    def __init__(self, path):
        self.out = path
        self.fixture = Fixture(FIXTURE)
        self.ctx = self.fixture.context(0.005)
        self.tokenizers = dict.fromkeys(POOL, lambda text, **_: {"input_ids": text.split()})
        prompts = self.fixture.p4_prompts(self.ctx, self.tokenizers)
        self.prompts = self.fixture.campaign_prompts(self.ctx, self.tokenizers, prompts)
        self.reference = {"predictions": {name: {"probs": PROBS} for name in prompts}, "calibration_sha256": "1" * 64}
        self.a3_reference = self.reference["predictions"]
        self.pin = Pin.load(write_fake_pin(path))
        self.sidecar_digest = self.pin.digest
        self.sidecar, self.url = None, None
        self.job_pid = 777
        self.uuid = "gpu-fixture"
        self.forecasts = []
        self.sidecar_pid = 100
        self.failure = None
        self.last_tag = None
        self.fallback = FixedPrior(FALLBACK, "A1")
        self.sidecar_runtime = read_json(ROOT / PREP / "campaign_manifest.draft.json")["route"]["sidecar_runtime"]

    def start_sidecar(self):
        def predict(row):
            capture = {"prompt_sha256": prompt_sha(row["prompt"])}
            if self.failure == "a5_e1_e2":
                capture["prompt_sha256"] = "wrong"
            self.forecasts.append(capture)
            if self.failure == "last_health_exit" and self.last_tag == "before-last-forecast":
                return FALLBACK
            return PROBS

        self.sidecar_pid += 1
        self.sidecar = Sidecar(self.pin, SimpleNamespace(load=lambda _: predict))
        self.url = self.sidecar.start()
        return self.url

    def stop_sidecar(self):
        assert self.sidecar is not None
        if self.failure != "process_loss":
            self.sidecar.stop()
            self.sidecar = None
        return 0

    def controller(self, arm, *, url=None, progress=None):
        if arm == "A3":
            return RuleController(FixedPrior(FALLBACK if self.failure == "a3_e1_e2" else PROBS, "A3"), self.ctx)
        if self.failure == "delayed_response":
            progress = lambda _: None
        attempt = getattr(progress, "__self__", None)
        if attempt and ((self.failure == "reply_failures" and attempt.path.name.startswith("05-"))
                        or (self.failure == "wrong_digest" and attempt.path.name == "07-forecast")):
            url = self.url
        prior = D3SidecarPrior(url or self.url, self.fallback, name="A5", expected_digest=self.sidecar_digest,
                              poll_s=0.01)
        return D3SidecarRuleController(prior, self.ctx, tokenizers=self.tokenizers, on_progress=progress)

    def sidecar_forecasts(self):
        return self.forecasts.copy()

    def check_health(self, url, pid, expected, *, fault=False):
        # Exercise the production health parser over the actual injected HTTP response.
        original = self.probe
        self.probe = SimpleNamespace(alive=lambda _: True, listener_pids=lambda _: [pid],
                                     server_holds_lease=lambda *_: True, timeout=1)
        try:
            return AdaSmoke.check_health(self, url, pid, expected, fault=fault)
        finally:
            self.probe = original

    probe = None
    lease = "fake-lease"

    def cotenants(self):
        return {"count": 0, "memory_mib": []}

    def live(self, tag):
        assert self.sidecar is not None
        self.last_tag = tag
        return {"sidecar_pid": self.sidecar_pid, "gpu_uuid": self.uuid, "model": "fake-Ada", "tag": tag}

    def startup(self):
        if self.failure == "startup":
            raise LaunchStop("fake startup refusal")
        self.start_sidecar()
        return self.live("first")

    def stop_services(self):
        self.stop_sidecar()
        return {"exit": 0}

    def cleanup(self):
        if self.sidecar:
            self.sidecar.stop()
            self.sidecar = None
        return {"exit": 0}

    def finish(self):
        return {"sidecar_runtime": self.sidecar_runtime,
                "manager_usage": {"prompt_tokens": 9, "completion_tokens": 12}}


@pytest.fixture
def host(tmp_path, monkeypatch):
    monkeypatch.setattr(d3b_smoke_cases, "FAULT_RELEASE_SECONDS", 0.25)
    runtime = FakeAda(tmp_path)
    yield runtime
    runtime.cleanup()


def verifier():
    manifest = adapter.load_manifest(ROOT / PREP / "campaign_manifest.draft.json")
    deployment = read_json(ROOT / PREP / "deployment.draft.json")
    env = read_json(ROOT / ENV)
    fields = {"arms_frozen_record_sha256": deployment["arms_frozen_sha256"],
              "campaign_environment_receipt_sha256": digest((ROOT / ENV).read_bytes()), "paper_commit": "e" * 40}
    bindings = {"arms_frozen_sha256": fields["arms_frozen_record_sha256"],
                "campaign_environment_receipt_sha256": fields["campaign_environment_receipt_sha256"],
                "paper_commit": fields["paper_commit"], "harness_commit": manifest.harness_commit}
    return bindings, lambda receipt: verify_receipts(env, receipt, fields, manifest, deployment)


def test_all_cases_with_real_http_and_g7(host):
    bindings, validate = verifier()
    receipt = Smoke(host).run(bindings, validate=validate)
    assert read_json(host.out / "receipt.json")["cases_passed"] == receipt["cases_passed"]
    assert receipt["status"] == "PASS" and receipt["cases_passed"] == list(range(1, 10))
    assert len(host.forecasts) == 4
    assert receipt["cases"][7]["result"]["replays"]["2"]["counts"]["fallbacks"] == 2
    lost = host.out / "06-attempt-01"
    assert read_json(lost / "chunk.json")["status"] == "infrastructure_lost"
    lost_event = json.loads((lost / "events.jsonl").read_text())
    assert (lost_event["campaign_id"], lost_event["trial_id"], lost_event["payload"]["epoch"]) == (
        host.fixture.campaign, "t003", "E1")
    assert lost_event["event_type"] == "forecast_view"
    assert (host.out / "SHA256SUMS").is_file()


@pytest.mark.parametrize("case", CASES)
def test_each_failed_case_prevents_official_pass(host, case):
    if case == "accounting_boundary":
        host.fixture.data["accounting_fresh_forecasts"] = 99
    else:
        host.failure = case
    bindings, validate = verifier()
    with pytest.raises(LaunchStop):
        Smoke(host).run(bindings, validate=validate)
    receipt = read_json(host.out / "receipt.json")
    case_id = CASES.index(case) + 1
    assert receipt["status"] == "FAIL"
    assert receipt["cases_passed"] == list(range(1, case_id))
    assert receipt["cases"][-1] == {"case": case_id, "name": case, "status": "FAIL"}
    with pytest.raises(LaunchStop, match="nine-case"):
        validate(receipt)


def test_end_validation_failure_never_writes_pass(host):
    bindings, validate = verifier()

    def reject_usage(receipt):
        validate({**receipt, "manager_usage": {"prompt_tokens": 0, "completion_tokens": 12}})

    with pytest.raises(LaunchStop, match="positive manager"):
        Smoke(host).run(bindings, validate=reject_usage)
    assert read_json(host.out / "receipt.json")["status"] == "FAIL"


@pytest.mark.parametrize("card_taken_during", [None, "p4-entry-import", "a5-offline"])
def test_ada_startup_writes_strict_a3_reference_before_rechecking_card(tmp_path, monkeypatch, card_taken_during):
    args = SimpleNamespace(out=tmp_path, gpu_uuid="fixture-gpu", lease="fixture-lease", job_id="fixture-job",
                           base=tmp_path, host_config=tmp_path, artifacts=tmp_path)
    host = AdaSmoke(args)
    host.ctx = host.fixture.context(0.005)
    host.manifest_path = ROOT / PREP / "campaign_manifest.draft.json"
    host.manifest = adapter.load_manifest(host.manifest_path)
    host.route = host.manifest.raw["route"]
    host.deployment = read_json(ROOT / PREP / "deployment.draft.json")
    host.env = read_json(ROOT / ENV)
    host.record_sha = "fixture-record"
    host.paths = (ROOT / RECORD, host.record_sha, tmp_path)
    host.pin_args = []
    host.fixture_path = FIXTURE
    host.sidecar_url = host.route["sidecar_url"]
    host.proposer_url = "http://127.0.0.1:18087"

    checkpoint = tmp_path / "booster.txt"
    calibration = tmp_path / "calibration.json"
    calibration.write_text('{"mode": "temperature", "temperature": 1.0}')
    matrices = []

    class Booster:
        def __init__(self, *, model_file):
            assert model_file == str(checkpoint)

        def predict(self, matrix):
            matrices.append(matrix.copy())
            return np.array([np.arange(1, 13, dtype=float)])

    monkeypatch.setitem(sys.modules, "lightgbm", SimpleNamespace(Booster=Booster))
    monkeypatch.setattr(learned, "_record", lambda *_: {"A3": {"checkpoint": checkpoint, "calibration": calibration}})
    monkeypatch.setattr(learned, "_file", lambda _, path: path)
    monkeypatch.setattr(learned, "load_a3", lambda *_: object())
    monkeypatch.setattr(learned, "bind_a5", lambda *_, **__: SimpleNamespace(digest="fixture-a5", files={}))
    monkeypatch.setattr(learned, "check_deployment_prior", lambda *_: None)
    monkeypatch.setattr(d3b_smoke, "modules", lambda _: {"lightgbm": {"origin": host.env["overlay_path"] + "/lgb.py"}})
    monkeypatch.setattr(d3b_smoke.os, "sched_getaffinity", lambda _: set(range(64, 80)), raising=False)
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", host.uuid)
    monkeypatch.setattr(host, "gpu", lambda: {"model": d3b_smoke.ADA_MODEL, "uuid": host.uuid,
                        "driver": host.route["driver"], "memory_total_mib": 100, "memory_free_mib": 100})
    monkeypatch.setattr(host, "freeze", lambda _: host.route["environment"]["extension_proposal"]["freeze_after_sha256"])
    monkeypatch.setattr(host, "ready", lambda *_: None)
    monkeypatch.setattr(host, "start_sidecar", lambda: setattr(host, "sidecar_runtime", host.route["sidecar_runtime"]))
    monkeypatch.setattr(host, "live", lambda tag: {"tag": tag})
    monkeypatch.setattr(host, "snapshot_tokenizers", lambda _: {})
    monkeypatch.setattr(d3b_smoke, "manager_trial", lambda *_: ({"prompt_tokens": 9, "completion_tokens": 2}, {}))
    tokenizers = dict.fromkeys(POOL, lambda text, **_: {"input_ids": text.split()})
    monkeypatch.setattr(d3b_smoke.serialize, "pool_tokenizers", lambda **_: tokenizers)
    apps = [{"gpu_uuid": "another-card", "pid": 900, "used_memory": "4"}]
    host.probe = SimpleNamespace(compute_apps=lambda: apps.copy())
    commands = []

    def command(name, argv, **kwargs):
        commands.append(name)
        if name == card_taken_during:
            apps.append({"gpu_uuid": host.uuid, "pid": 901, "used_memory": "8"})
        if name == "a5-offline":
            reference = {"sidecar_digest": "fixture-a5", "prompts": host.fixture.p4_prompts(host.ctx, tokenizers)}
            Path(argv[-1]).write_text(json.dumps(reference))
        if name == "proposer":
            return SimpleNamespace(pid=123, poll=lambda: 0, wait=lambda: 0)

    monkeypatch.setattr(host, "command", command)
    try:
        if card_taken_during:
            phase = "offline A5 reference" if card_taken_during == "p4-entry-import" else "proposer start"
            with pytest.raises(SmokeAdmissionRefusal, match=f"before {phase}"):
                Smoke(host).run({}, validate=lambda _: pytest.fail("must refuse before case 1"))
            receipt = read_json(tmp_path / "receipt.json")
            assert receipt["failure"]["case"] == 0
            assert receipt["status"] == "FAIL" and receipt["cases"] == receipt["cases_passed"] == []
            assert (tmp_path / "SHA256SUMS").is_file()
            assert commands[-1] == card_taken_during and "proposer" not in commands
        else:
            assert host.startup()["first_health"] == {"tag": "first-health"}
            assert commands[-2:] == ["a5-offline", "proposer"]
    finally:
        host.cleanup()

    reference = json.loads((tmp_path / "a3-reference.json").read_text(), parse_constant=pytest.fail)
    for (name, entry), matrix in zip(reference.items(), matrices, strict=True):
        assert name in {"e1", "fresh_e2"}
        assert matrix.shape == (1, 30) and np.isnan(matrix[0, [19, 20]]).all()
        assert entry["nan_columns"] == np.flatnonzero(np.isnan(matrix[0])).tolist()
        assert entry["features"] == [None if np.isnan(value) else value for value in matrix[0]]
        assert entry["probs"][0] == 0 and sum(entry["probs"]) == pytest.approx(1.0)


def test_sidecar_runtime_receipt_waits_for_complete_line(tmp_path, monkeypatch):
    args = SimpleNamespace(out=tmp_path, gpu_uuid="fixture-gpu", lease="fixture-lease")
    host = AdaSmoke(args)
    host.pin_args = []
    host.route = read_json(ROOT / PREP / "campaign_manifest.draft.json")["route"]
    host.sidecar_url = host.route["sidecar_url"]
    host.sidecar_digest = "fixture-a5"
    receipt = {"digest": host.sidecar_digest, "pid": 123, "url": host.sidecar_url,
               "sidecar_runtime": host.route["sidecar_runtime"], "torch_num_threads": 16}
    log = tmp_path / "sidecar-1.log"
    line = json.dumps(receipt, sort_keys=True).encode() + b"\n"

    def start(*_, **__):
        log.write_bytes(line[:25])
        return SimpleNamespace(pid=123, poll=lambda: None)

    monkeypatch.setattr(host, "command", start)
    monkeypatch.setattr(host, "ready", lambda *_: None)
    monkeypatch.setattr(d3b_smoke.time, "sleep", lambda _: log.write_bytes(line))
    host.start_sidecar()
    assert host.sidecar_runtime_records == [receipt]


def test_staging_manifest_matches_published_metadata():
    staging = read_json(ROOT / PACKAGE / "staging.json")
    for key in ("record", "static"):
        item = staging[key]
        assert digest((ROOT / item["path"]).read_bytes()) == item["sha256"]
    record = arms_freeze.parse_record((ROOT / RECORD).read_text())
    assert set(staging["record_model_roster"]) == set(record["arms"])
    for arm, pins in staging["record_model_roster"].items():
        assert all(record["arms"][arm][key] == pin for key, pin in pins.items())
        assert all(not Path(pin["path"]).is_absolute() for pin in pins.values())


@pytest.mark.parametrize("usage", [{"prompt_tokens": 7, "completion_tokens": 4, "cache_prompt": False},
                                  {"prompt_tokens": 7, "completion_tokens": 0, "cache_prompt": False}, {}])
def test_charged_manager_event_comes_from_harness(tmp_path, monkeypatch, usage):
    from autoresearch.manager.base import ManagerProposal
    from autoresearch.manager.langgraph_manager import _extract_structured_edit
    from r1.c3.d3.summary import SummaryStop

    class Manager:
        mode = "fake-llm-manager"

        def propose_next_trial(self, status, memory, node):
            parsed = {"param": "ALPHA", "old_value": "1e-4", "new_value": "1e-3"}
            assert "ALPHA" in status.current_constants
            edit = _extract_structured_edit(parsed, "synthetic", status.current_constants, node, strict=True)
            assert edit is not None
            return ManagerProposal(self.mode, "synthetic edit", "", ("train.py",), "synthetic",
                                   {"structured_edit": edit, "llm_call": usage})

    monkeypatch.setattr(adapter, "_manager", lambda *_: Manager())
    monkeypatch.setattr(adapter, "apply_proposer_environment", lambda _: None)
    fixture = Fixture(FIXTURE)
    manifest = adapter.load_manifest(ROOT / PREP / "campaign_manifest.draft.json")
    if usage.get("completion_tokens"):
        observed, timing = manager_trial(manifest, fixture, tmp_path)
        assert observed["prompt_tokens"] == 7 and observed["completion_tokens"] == 4
        assert observed["event"]["event_type"] == "llm_call"
        assert "ALPHA = 1e-3" in (tmp_path / "synthetic-workspace" / "train.py").read_text()
        assert timing["wall_seconds"] > timing["proposer_seconds"] > 0 and timing["worker_seconds"] > 0
    else:
        with pytest.raises(SummaryStop):
            manager_trial(manifest, fixture, tmp_path)
