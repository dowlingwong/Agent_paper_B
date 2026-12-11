"""D.3c A5 deployment binding and C4 sidecar composition (engineering only).

The frozen A5 artefacts are the published D.3b arms-frozen deployment.  D.3c
adds no serializer: C4's :class:`OnlineT1Proposal` already carries the exact
``trackp_prompt_t1/1`` model row and request bytes.  This module binds those
bytes to the frozen A5 identity and delegates forecasting to the reviewed
``D3SidecarPrior`` failure rule.

It does not start a service, choose a TASL placement, authorize the engineering
smoke, or read any label/test/evaluation value.  The deployment manifest is a
pin record, not a signed authorization.
"""
from __future__ import annotations

import hashlib
import http.client
import json
import math
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping
from urllib.parse import urlparse

from r1.c3 import arms_freeze
from r1.c3 import d3_sidecar as DS
from r1.c3 import serve as serve_mod
from r1.c3.analysis_guard import refuse_sealed
from r1.c3.d3 import learned
from r1.c3.d3c_features import (
    OnlineT1Proposal, model_input_cache_key, prompt_bytes, strict_features_bytes,
)

SCHEMA = "d3c_a5_deployment/v1"
REQUIRED_CODE_PATHS = (
    "r1/c3/d3c_sidecar.py",
    "r1/c3/d3c_features.py",
    "r1/c3/d3_sidecar.py",
    "r1/c3/serve.py",
    "r1/c3/d3/learned.py",
)
REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_MANIFEST = REPO_ROOT / "docs/r1/proposals/d3c_sidecar_20261211/DEPLOYMENT_PINS.json"
_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_LOOPBACK = ("127.0.0.1", "localhost", "::1")


class D3CSidecarError(ValueError):
    """A fail-closed D.3c deployment or composition refusal."""


@dataclass(frozen=True)
class D3CDeployment:
    """One bound frozen A5 deployment and its D.3c pin record."""

    pin: learned.FrozenA5Pin
    manifest: dict[str, Any]

    @property
    def digest(self) -> str:
        return self.pin.digest

    @property
    def version(self) -> str:
        return f"{self.pin.name}/{serve_mod.SERVE_VERSION}/{self.pin.base}"


def _sha(path: Path) -> str:
    return serve_mod.sha256_file(path)


def _load_manifest(path: Path | str | None = None) -> dict[str, Any]:
    manifest_path = Path(path or DEFAULT_MANIFEST)
    refuse_sealed(manifest_path)
    arms_freeze.refuse_input_path(manifest_path)
    lower_name = manifest_path.name.lower()
    if any(token in lower_name for token in ("test", "eval", "label", "sealed")) or \
            manifest_path.parent.name.lower() in {"test", "tests", "eval", "evaluation", "label", "labels", "sealed"}:
        raise D3CSidecarError("D.3c A5 manifest path names a test/evaluation/label/sealed input")
    raw = manifest_path.read_bytes()
    try:
        manifest = json.loads(raw)
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise D3CSidecarError("D.3c A5 deployment manifest is not valid JSON") from exc
    if not isinstance(manifest, dict) or manifest.get("schema") != SCHEMA:
        raise D3CSidecarError(f"D.3c A5 deployment manifest must use {SCHEMA}")
    if set(manifest) != {"schema", "arms_frozen_record", "a5", "code"}:
        raise D3CSidecarError("D.3c A5 deployment manifest has unexpected fields")
    if not isinstance(manifest["arms_frozen_record"], dict) or \
            set(manifest["arms_frozen_record"]) != {"path", "sha256"} or \
            not _HEX64.fullmatch(str(manifest["arms_frozen_record"].get("sha256", ""))):
        raise D3CSidecarError("D.3c A5 manifest has an invalid arms-frozen record pin")
    if not isinstance(manifest["a5"], dict) or not isinstance(manifest["code"], dict):
        raise D3CSidecarError("D.3c A5 manifest sections are malformed")
    return manifest


def _check_code_pins(manifest: Mapping[str, Any]) -> None:
    if set(manifest["code"]) != set(REQUIRED_CODE_PATHS):
        raise D3CSidecarError("D.3c A5 manifest must carry the exact production code pin set")
    for relative, expected in manifest["code"].items():
        if not isinstance(relative, str) or not isinstance(expected, str) or not _HEX64.fullmatch(expected):
            raise D3CSidecarError("D.3c A5 code pins must be relative paths with SHA-256 values")
        path = Path(relative)
        if path.is_absolute() or not (REPO_ROOT / path).resolve().is_relative_to(REPO_ROOT):
            raise D3CSidecarError(f"D.3c A5 code pin escapes the repository: {relative}")
        if _sha(REPO_ROOT / path) != expected:
            raise D3CSidecarError(f"D.3c A5 code pin differs: {relative}")


def _record_a5(record_path: Path, record_sha256: str) -> dict[str, Any]:
    raw = record_path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != record_sha256:
        raise D3CSidecarError("D.3c A5 arms-frozen record differs from its pin")
    try:
        record = arms_freeze.parse_record(raw.decode("utf-8"))
        return record["arms"]["A5"]
    except (KeyError, TypeError, ValueError, UnicodeError, arms_freeze.ArmsFreezeError) as exc:
        raise D3CSidecarError("D.3c A5 arms-frozen record is malformed") from exc


def _check_pin(deployment: D3CDeployment, record_path: Path, record_sha256: str) -> None:
    pin, manifest = deployment.pin, deployment.manifest
    a5 = manifest["a5"]
    required = {
        "base", "checkpoint_tree_sha256", "manifest_sha256", "adapter_file_sha256",
        "heads_file_sha256", "calibration_sha256", "temperature", "p4_arm_pin_sha256",
        "host_config_sha256", "composite_digest", "base_files",
    }
    if set(a5) != required or not isinstance(a5["base_files"], dict):
        raise D3CSidecarError("D.3c A5 manifest has an invalid artifact field set")
    for key in required - {"base", "temperature", "base_files"}:
        if not isinstance(a5[key], str) or not _HEX64.fullmatch(a5[key]):
            raise D3CSidecarError(f"D.3c A5 manifest has an invalid {key}")
    if type(a5["temperature"]) not in (int, float) or \
            not (math.isfinite(float(a5["temperature"])) and a5["temperature"] > 0):
        raise D3CSidecarError("D.3c A5 manifest has an invalid calibration temperature")
    try:
        calibration = json.loads(Path(pin.files["calibration"]["path"]).read_bytes())
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise D3CSidecarError("D.3c A5 calibration is unreadable or malformed") from exc
    if not isinstance(calibration, dict) or calibration.get("temperature") != a5["temperature"]:
        raise D3CSidecarError("D.3c A5 manifest temperature differs from the bound calibration")
    if manifest["arms_frozen_record"]["sha256"] != record_sha256:
        raise D3CSidecarError("D.3c A5 manifest binds another arms-frozen record")
    entry = _record_a5(record_path, record_sha256)
    expected_entry = {
        "checkpoint_tree_sha256": entry["checkpoint"]["sha256"],
        "calibration_sha256": entry["calibration"]["sha256"],
        "p4_arm_pin_sha256": entry["p4_arm_pin"]["sha256"],
    }
    for key, expected in expected_entry.items():
        if a5[key] != expected:
            raise D3CSidecarError(f"D.3c A5 manifest {key} differs from the arms-frozen record")
    expected_files = {
        "adapter": a5["adapter_file_sha256"],
        "head": a5["heads_file_sha256"],
        "manifest": a5["manifest_sha256"],
        "calibration": a5["calibration_sha256"],
        "p4_arm_pin": a5["p4_arm_pin_sha256"],
        "host_config": a5["host_config_sha256"],
        "arms_frozen": record_sha256,
    }
    for key, expected in expected_files.items():
        if pin.files.get(key, {}).get("sha256") != expected:
            raise D3CSidecarError(f"D.3c A5 {key} differs from the deployment manifest")
    expected_base_names = {key[len("base/"):] for key in pin.files if key.startswith("base/")}
    if set(a5["base_files"]) != expected_base_names:
        raise D3CSidecarError("D.3c A5 manifest must carry the exact frozen base-file set")
    for name, expected in a5["base_files"].items():
        if not isinstance(name, str) or not isinstance(expected, str) or not _HEX64.fullmatch(expected):
            raise D3CSidecarError("D.3c A5 base-file pins are malformed")
        if pin.files.get(f"base/{name}", {}).get("sha256") != expected:
            raise D3CSidecarError(f"D.3c A5 base file {name} differs from the deployment manifest")
    if pin.name != "A5" or pin.base != a5["base"] or pin.digest != a5["composite_digest"]:
        raise D3CSidecarError("D.3c A5 composite identity differs from the deployment manifest")


def bind_d3c_a5(record_path: Path | str, record_sha256: str, artifacts: Path | str, *,
                base: Path | str, host_config: Path | str,
                manifest_path: Path | str | None = None) -> D3CDeployment:
    """Bind the published A5 artefacts and the D.3c deployment record before serving."""
    manifest = _load_manifest(manifest_path)
    pin = learned.bind_a5(Path(record_path), record_sha256, Path(artifacts),
                          base=Path(base), host_config=Path(host_config))
    deployment = D3CDeployment(pin, manifest)
    _check_pin(deployment, Path(record_path), record_sha256)
    _check_code_pins(manifest)
    return deployment


def make_prior(deployment: D3CDeployment, url: str, fallback) -> DS.D3SidecarPrior:
    """Use the reviewed D.3 client with the D.3c composite A5 pin."""
    return DS.D3SidecarPrior(url, fallback, name="A5", expected_digest=deployment.digest)


def _endpoint(url: str) -> tuple[str, int]:
    try:
        parsed = urlparse(url)
        host, port = parsed.hostname, parsed.port
    except ValueError as exc:
        raise D3CSidecarError("D.3c sidecar endpoint is malformed") from exc
    if parsed.scheme != "http" or host not in _LOOPBACK or port is None or \
            DS.sidecar_url(port, host) != url:
        raise D3CSidecarError("D.3c sidecar must use its exact http loopback endpoint")
    return host, port


def check_health(deployment: D3CDeployment, url: str) -> dict[str, Any]:
    """Read one health response and require status, version and composite digest."""
    host, port = _endpoint(url)
    conn = http.client.HTTPConnection(host, port, timeout=DS.CONNECT_TIMEOUT_S)
    try:
        conn.request("GET", "/health")
        response = conn.getresponse()
        raw = response.read()
    except (OSError, http.client.HTTPException) as exc:
        raise DS.SidecarLost(f"D.3c A5 health endpoint is unavailable: {exc!r}"[:300]) from exc
    finally:
        conn.close()
    if response.status != 200:
        raise DS.SidecarLost(f"D.3c A5 health endpoint returned HTTP {response.status}")
    try:
        payload = json.loads(raw.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise DS.SidecarLost("D.3c A5 health endpoint returned invalid JSON") from exc
    if not isinstance(payload, dict) or payload.get("status") != "ok":
        raise DS.SidecarLost("D.3c A5 health endpoint is not ready")
    if payload.get("digest") != deployment.digest:
        raise DS.SidecarPinMismatch(
            f"D.3c A5 health digest {payload.get('digest')!r} differs from {deployment.digest!r}")
    if payload.get("version") != deployment.version:
        raise D3CSidecarError("D.3c A5 health version differs from the frozen deployment")
    return payload


def forecast_online(deployment: D3CDeployment, prior: DS.D3SidecarPrior,
                    online: OnlineT1Proposal):
    """Send C4's exact T1 row/bytes through the pinned D.3 sidecar client."""
    if not isinstance(prior, DS.D3SidecarPrior) or prior.name != "A5" or \
            prior.expected_digest != deployment.digest or prior.digest != deployment.digest:
        raise D3CSidecarError("D.3c A5 prior is not bound to this deployment")
    expected_model_row = {
        "node": online.row["node"], "features": online.row["features"],
        "prompt": {"state": online.prompt.state, "proposal": online.prompt.proposal},
    }
    if online.model_input_bytes != DS._body(expected_model_row) or \
            online.model_input_bytes != DS._body(online.model_row):
        raise D3CSidecarError("D.3c C4 model input bytes differ from the sidecar contract")
    if online.features_bytes != strict_features_bytes(online.row["features"]) or \
            online.prompt_bytes != prompt_bytes(online.prompt):
        raise D3CSidecarError("D.3c C4 feature/prompt bytes are internally inconsistent")
    expected_cache_key = model_input_cache_key(online.row, online.prompt, model_digest=deployment.digest)
    if online.cache_key != expected_cache_key:
        raise D3CSidecarError("D.3c C4 cache key is not bound to this A5 deployment")
    forecast = prior.forecast(online.model_row)
    if forecast.llm_calls != 0 or forecast.digest != deployment.digest:
        raise D3CSidecarError("D.3c A5 forecast has the wrong call or artifact identity")
    if forecast.fallback is None and forecast.version != deployment.version:
        raise D3CSidecarError("D.3c A5 forecast version differs from the frozen deployment")
    return forecast


def serve(deployment: D3CDeployment, loader=None) -> serve_mod.Sidecar:
    """Construct the reviewed A5 service; process start and placement belong to C8."""
    return serve_mod.Sidecar(deployment.pin, loader or learned.FrozenA5Loader())


__all__ = [
    "D3CDeployment", "D3CSidecarError", "DEFAULT_MANIFEST", "REQUIRED_CODE_PATHS", "SCHEMA", "bind_d3c_a5",
    "check_health", "forecast_online", "make_prior", "serve",
]
