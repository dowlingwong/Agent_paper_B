"""D.3c A5 deployment binding and C4 sidecar composition (synthetic only)."""
from __future__ import annotations

import copy
import hashlib
import json
import socket
import threading
from dataclasses import replace
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import numpy as np
import pytest

from r1.c3 import arms_freeze
from r1.c3 import d3_sidecar as DS
from r1.c3 import d3c_features as D
from r1.c3 import d3c_sidecar as C
from r1.c3.d3 import learned
from r1.c3.prior_model import FixedPrior
from r1.c3.serve import FakeLoader
from r1.c3.train import serialize as S
from r1.c3.train.metrics import apply_temperature
from r1.tests.test_d3_learned import frozen as frozen_fixture
from r1.tests.test_d3c_c4_features import (
    CAMPAIGN, DIFF, NODE, SIGMA, SUITE, TOKS, current_entry, ledger,
)

A5 = [0.1, 0.0, 0.0, 0.05, 0.1, 0.15, 0.2, 0.2, 0.1, 0.05, 0.03, 0.02]
A1 = [0.3, 0.02, 0.03, 0.08, 0.15, 0.17, 0.1, 0.06, 0.05, 0.02, 0.01, 0.01]


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _manifest_for(pin, record_sha256: str, root: Path) -> dict:
    calibration = json.loads(Path(pin.files["calibration"]["path"]).read_text())
    return {
        "schema": C.SCHEMA,
        "arms_frozen_record": {"path": "synthetic/arms.md", "sha256": record_sha256},
        "a5": {
            "base": pin.base,
            "checkpoint_tree_sha256": arms_freeze.tree_sha256(root / "best"),
            "manifest_sha256": pin.files["manifest"]["sha256"],
            "adapter_file_sha256": pin.files["adapter"]["sha256"],
            "heads_file_sha256": pin.files["head"]["sha256"],
            "calibration_sha256": pin.files["calibration"]["sha256"],
            "temperature": calibration["temperature"],
            "p4_arm_pin_sha256": pin.files["p4_arm_pin"]["sha256"],
            "host_config_sha256": pin.files["host_config"]["sha256"],
            "composite_digest": pin.digest,
            "base_files": {key[len("base/"):]: value["sha256"]
                           for key, value in pin.files.items() if key.startswith("base/")},
        },
        "code": {relative: C._sha(C.REPO_ROOT / relative) for relative in C.REQUIRED_CODE_PATHS},
    }


@pytest.fixture
def deployment(frozen_fixture, tmp_path):
    args, kwargs = frozen_fixture
    pin = learned.bind_a5(*args, **kwargs)
    manifest = _manifest_for(pin, args[1], args[2])
    path = tmp_path / "deployment.json"
    path.write_text(json.dumps(manifest, indent=1, sort_keys=True))
    bound = C.bind_d3c_a5(*args, **kwargs, manifest_path=path)
    return bound, args, kwargs, path


def _online(step: int, digest: str):
    prefix = ledger()[:step]
    state, raw = f"ONLINE{step}", f"ONLINE{step}r"
    return D.build_online_t1(
        prefix, campaign_id=CAMPAIGN, node=NODE, spec_suite=SUITE,
        metric_direction="maximize", sigma_node=SIGMA, step=step,
        proposal_diff=DIFF, provenance={"code_state_sha256": state, "code_state_raw_sha256": raw},
        model_digest=digest, diff_status="applied", tokenizers=TOKS,
    )


class Stub:
    """Loopback A5 stub capturing exact request bytes and serving one reply."""

    def __init__(self, deployment, reply=None, health=None, close=False):
        self.deployment = deployment
        self.reply = reply
        self.health = health if health is not None else {
            "status": "ok", "version": deployment.version, "digest": deployment.digest,
        }
        self.close = close
        self.requests = []
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def _send(self, status, payload):
                body = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                outer.requests.append(("GET", self.path, b""))
                if self.path == "/health":
                    return self._send(200, outer.health)
                return self._send(404, {"error": "not found"})

            def do_POST(self):
                body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
                outer.requests.append(("POST", self.path, body))
                if outer.close:
                    self.connection.shutdown(socket.SHUT_RDWR)
                    return
                if outer.reply is None:
                    return self._send(200, {
                        "probs": A5, "version": outer.deployment.version,
                        "digest": outer.deployment.digest, "compute_s": 0.001,
                    })
                status, payload = outer.reply
                return self._send(status, payload)

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"

    def stop(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)


@pytest.fixture
def stub_factory():
    made = []

    def make(*args, **kwargs):
        stub = Stub(*args, **kwargs)
        made.append(stub)
        return stub

    yield make
    for stub in made:
        stub.stop()


def test_published_manifest_recomputes_the_frozen_composite_digest():
    manifest = C._load_manifest()
    C._check_code_pins(manifest)
    a5 = manifest["a5"]
    files = {f"base/{name}": {"path": f"synthetic/{name}", "sha256": digest}
             for name, digest in a5["base_files"].items()}
    files.update({
        "adapter": {"path": "synthetic/adapter", "sha256": a5["adapter_file_sha256"]},
        "head": {"path": "synthetic/head", "sha256": a5["heads_file_sha256"]},
        "manifest": {"path": "synthetic/manifest", "sha256": a5["manifest_sha256"]},
        "calibration": {"path": "synthetic/calibration", "sha256": a5["calibration_sha256"]},
        "p4_arm_pin": {"path": "synthetic/p4", "sha256": a5["p4_arm_pin_sha256"]},
        "host_config": {"path": "synthetic/host", "sha256": a5["host_config_sha256"]},
        "arms_frozen": {"path": "synthetic/arms", "sha256": manifest["arms_frozen_record"]["sha256"]},
    })
    pin = learned.FrozenA5Pin(
        "A5", a5["base"], files,
        {"family": "kev", "base_path": "synthetic/base", "head_form": "softmax12",
         "dtype": "bfloat16", "attn": "sdpa"},
    )
    assert pin.digest == a5["composite_digest"] == \
        "a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e"


@pytest.mark.parametrize("step", [20, 21, 79, 80])
def test_c4_request_bytes_are_the_exact_live_sidecar_body(deployment, stub_factory, monkeypatch, step):
    dep = deployment[0]
    online = _online(step, dep.digest)
    stub = stub_factory(dep)
    prior = C.make_prior(dep, stub.url, FixedPrior(A1, "A1"))

    def no_t0_serializer(*args, **kwargs):
        raise AssertionError("D.3c must not call the T0 serialize_view path")

    monkeypatch.setattr(S, "serialize_view", no_t0_serializer)
    forecast = C.forecast_online(dep, prior, online)
    assert stub.requests == [("POST", "/forecast", online.model_input_bytes)]
    assert forecast.fallback is None and forecast.digest == dep.digest
    assert forecast.version == dep.version and forecast.llm_calls == 0
    np.testing.assert_allclose(forecast.probs, A5)
    assert (prior.forecasts, prior.fallbacks) == (1, 0)


def test_health_identity_and_refusals(deployment, stub_factory):
    dep = deployment[0]
    stub = stub_factory(dep)
    assert C.check_health(dep, stub.url) == stub.health
    stub.health = {"status": "ok", "version": dep.version, "digest": "0" * 64}
    with pytest.raises(DS.SidecarPinMismatch):
        C.check_health(dep, stub.url)
    stub.health = {"status": "ok", "version": "wrong", "digest": dep.digest}
    with pytest.raises(C.D3CSidecarError, match="version"):
        C.check_health(dep, stub.url)
    stub.health = {"status": "loading", "version": dep.version, "digest": dep.digest}
    with pytest.raises(DS.SidecarLost, match="not ready"):
        C.check_health(dep, stub.url)
    with pytest.raises(C.D3CSidecarError, match="loopback"):
        C.check_health(dep, "http://192.0.2.1:8765")


def test_failure_rule_is_the_reviewed_d3_client_rule(deployment, stub_factory):
    dep = deployment[0]
    online = _online(21, dep.digest)
    malformed = stub_factory(dep, reply=(200, b"not json"))
    prior = C.make_prior(dep, malformed.url, FixedPrior(A1, "A1"))
    forecast = C.forecast_online(dep, prior, online)
    assert forecast.fallback.startswith("prior_unavailable") and prior.fallbacks == 1
    np.testing.assert_allclose(forecast.probs, A1)

    wrong = stub_factory(dep, reply=(200, {
        "probs": A5, "version": dep.version, "digest": "0" * 64, "compute_s": 0.0,
    }))
    prior = C.make_prior(dep, wrong.url, FixedPrior(A1, "A1"))
    with pytest.raises(DS.SidecarPinMismatch):
        C.forecast_online(dep, prior, online)
    assert prior.fallbacks == 0

    lost = stub_factory(dep, close=True)
    prior = C.make_prior(dep, lost.url, FixedPrior(A1, "A1"))
    with pytest.raises(DS.SidecarLost):
        C.forecast_online(dep, prior, online)
    assert prior.fallbacks == 0


@pytest.mark.parametrize("probs", [[0.5] * 11, [0.5] * 12, [-0.1, 1.1] + [0.0] * 10])
def test_malformed_probability_answers_fall_back_once(deployment, stub_factory, probs):
    dep = deployment[0]
    online = _online(20, dep.digest)
    stub = stub_factory(dep, reply=(200, {
        "probs": probs, "version": dep.version, "digest": dep.digest, "compute_s": 0.0,
    }))
    prior = C.make_prior(dep, stub.url, FixedPrior(A1, "A1"))
    forecast = C.forecast_online(dep, prior, online)
    assert forecast.fallback.startswith("prior_unavailable")
    assert (prior.forecasts, prior.fallbacks) == (1, 1)
    assert len(stub.requests) == 1


def test_calibration_temperature_is_applied_once_in_bin_order(deployment):
    pin = deployment[0].pin
    temperature = json.loads(Path(pin.files["calibration"]["path"]).read_text())["temperature"]
    logits = np.array([-7, -8, -9, -6, -5, -4, -3, 0, 2, 3, 4, 8], dtype=float)

    class Tensor:
        def cpu(self):
            return self

        def numpy(self):
            return logits

    probabilities = learned.FrozenA5Loader()._probabilities(pin, None)(Tensor())
    np.testing.assert_allclose(probabilities, apply_temperature(logits, temperature))
    assert len(probabilities) == 12 and np.all(np.isfinite(probabilities))
    assert np.all(np.asarray(probabilities) >= 0) and np.sum(probabilities) == pytest.approx(1.0)


def test_service_composition_uses_the_frozen_pin_and_fake_loader(deployment):
    dep = deployment[0]
    service = C.serve(dep, loader=FakeLoader({"default": A5}))
    url = service.start()
    try:
        assert C.check_health(dep, url)["digest"] == dep.digest
        prior = C.make_prior(dep, url, FixedPrior(A1, "A1"))
        forecast = C.forecast_online(dep, prior, _online(80, dep.digest))
        assert forecast.fallback is None and service.calls == 1
    finally:
        service.stop()


@pytest.mark.parametrize("field", [
    "checkpoint_tree_sha256", "manifest_sha256", "adapter_file_sha256",
    "heads_file_sha256", "calibration_sha256", "p4_arm_pin_sha256",
    "host_config_sha256", "composite_digest",
])
def test_changed_artifact_pin_refuses_before_serving(deployment, field):
    dep, args, kwargs, path = deployment
    manifest = copy.deepcopy(dep.manifest)
    manifest["a5"][field] = "0" * 64
    path.write_text(json.dumps(manifest))
    with pytest.raises(C.D3CSidecarError):
        C.bind_d3c_a5(*args, **kwargs, manifest_path=path)


def test_changed_base_file_temperature_or_record_refuses(deployment):
    dep, args, kwargs, path = deployment
    for mutate in (
        lambda m: m["a5"]["base_files"].__setitem__("config.json", "0" * 64),
        lambda m: m["a5"]["base_files"].pop("config.json"),
        lambda m: m["a5"]["base_files"].__setitem__("extra.json", "0" * 64),
        lambda m: m["a5"].__setitem__("temperature", 2.0),
        lambda m: m["arms_frozen_record"].__setitem__("sha256", "0" * 64),
    ):
        manifest = copy.deepcopy(dep.manifest)
        mutate(manifest)
        path.write_text(json.dumps(manifest))
        with pytest.raises(C.D3CSidecarError):
            C.bind_d3c_a5(*args, **kwargs, manifest_path=path)


def test_code_pin_set_escape_and_mismatch_refuse(deployment, monkeypatch):
    manifest = copy.deepcopy(deployment[0].manifest)
    manifest["code"].pop("r1/c3/d3c_sidecar.py")
    with pytest.raises(C.D3CSidecarError, match="exact production code pin set"):
        C._check_code_pins(manifest)
    with monkeypatch.context() as patch:
        patch.setattr(C, "REQUIRED_CODE_PATHS", ("../outside",))
        manifest["code"] = {"../outside": "0" * 64}
        with pytest.raises(C.D3CSidecarError, match="escapes"):
            C._check_code_pins(manifest)
    manifest = copy.deepcopy(deployment[0].manifest)
    manifest["code"]["r1/c3/d3c_sidecar.py"] = "0" * 64
    with pytest.raises(C.D3CSidecarError, match="code pin differs"):
        C._check_code_pins(manifest)


def test_cache_key_and_prior_identity_are_bound(deployment):
    dep = deployment[0]
    online = _online(21, dep.digest)
    wrong = D.build_online_t1(
        ledger()[:21], campaign_id=CAMPAIGN, node=NODE, spec_suite=SUITE,
        metric_direction="maximize", sigma_node=SIGMA, step=21, proposal_diff=DIFF,
        provenance={"code_state_sha256": "ONLINE21", "code_state_raw_sha256": "ONLINE21r"},
        model_digest="0" * 64, diff_status="applied", tokenizers=TOKS,
    )
    prior = C.make_prior(dep, "http://127.0.0.1:9", FixedPrior(A1, "A1"))
    with pytest.raises(C.D3CSidecarError, match="cache key"):
        C.forecast_online(dep, prior, wrong)
    other = C.make_prior(dep, prior.url, FixedPrior(A1, "A1"))
    other.digest = "0" * 64
    with pytest.raises(C.D3CSidecarError, match="prior"):
        C.forecast_online(dep, other, online)
    a6 = DS.D3SidecarPrior(prior.url, FixedPrior(A1, "A1"), name="A6", expected_digest=dep.digest)
    with pytest.raises(C.D3CSidecarError, match="prior"):
        C.forecast_online(dep, a6, online)
    other = C.make_prior(dep, prior.url, FixedPrior(A1, "A1"))
    other.expected_digest = "0" * 64
    with pytest.raises(C.D3CSidecarError, match="prior"):
        C.forecast_online(dep, other, online)


def test_mutated_model_row_or_feature_bytes_refuse_before_io(deployment):
    dep = deployment[0]
    online = _online(21, dep.digest)
    prior = C.make_prior(dep, "http://127.0.0.1:9", FixedPrior(A1, "A1"))
    mutated_row = copy.deepcopy(online.model_row)
    mutated_row["prompt"]["state"] = "mutated"
    online = replace(online, model_row=mutated_row, model_input_bytes=DS._body(mutated_row))
    with pytest.raises(C.D3CSidecarError, match="model input bytes"):
        C.forecast_online(dep, prior, online)
    online = replace(_online(21, dep.digest), features_bytes=b"{}")
    with pytest.raises(C.D3CSidecarError, match="feature/prompt bytes"):
        C.forecast_online(dep, prior, online)


def test_manifest_path_is_guarded_before_read(tmp_path):
    with pytest.raises((RuntimeError, ValueError), match="sealed|not allowed|refus|evaluation"):
        C._load_manifest(tmp_path / "evaluation_block.jsonl")
    with pytest.raises(C.D3CSidecarError, match="test/evaluation/label/sealed"):
        C._load_manifest(tmp_path / "test_labels.json")
    with pytest.raises(C.D3CSidecarError, match="test/evaluation/label/sealed"):
        C._load_manifest(tmp_path / "tests" / "data.json")
