"""§4A live policy binding: released D3SidecarRuleController + supplied priors + ledger/shadow (local/20261216-10).

Tier 2 development code and synthetic-campaign proof only. No model service, real campaign,
protected read, launch or Science signature.

Live arms are F, X and L (T is an optional helper only if the core design fits).  Donor support
failed on the accepted branch, so **no live M arm is built**; the donor code in
``r1.c3.live_ablation`` is retained for the offline record only and no shadow donor calls exist.

F and X use the **released** ``D3SidecarRuleController`` unchanged; only the prior is replaced:
  F: the actual-edit sidecar forecast **unchanged** (the released A5 service already applies the
     frozen temperature in ``FrozenA5Loader._probabilities``; no second scaling is applied);
  X: the context-model forecast vector (reduced X on the accepted branch, masked count unavailable);
  T: optional unweighted task mean of the 757 training soft targets (no temperature scaling).
L uses the released ``LadderController`` with the locked G2 constants (G2 sha256 pinned).

F and X share the controller's operational A5 filter order, recipient noise lookup, prior
moments, index, price, posterior/retention and verification access (two paired seeds, four
charged worker runs).  ``SharedRuleLayer`` in ``live_ablation`` is replay-only.

Before every controller action a hash-chained ledger record is sealed.  The shadow arm is
computed only after the action's ledger record is sealed (and at E2 only when a forecast is
actually made there), is logged separately, and never enters the policy, proposer or returned
``ControlDecision``.  A ``SidecarLost`` exception propagates in every arm alike (released
infrastructure handling).
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
import math
import os
import re
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

import numpy as np

from r1.c3 import a4_x_context as XC
from r1.c3 import live_ablation as LA
from r1.c3.d3_controllers import LadderController
from r1.c3.d3_sidecar import D3SidecarPrior, D3SidecarRuleController, SidecarLost, SidecarPinMismatch
from r1.c3.labels import N_BINS
from r1.c3.prior_model import Forecast

SCHEMA = "paperb_a4_live_binding/v1"
# Frozen A5 temperature is recorded for provenance only; the released sidecar already applies it.
TEMPERATURE = 1.0392511862253513
PROPOSER_REVISION = "gemma4_31b_it"
DECODING = "thinking_off,temperature0.2,D26_seed,context32768"
PRICE_UNITS = 0.1
LIVE_ARMS = ("F", "X", "L")
OPTIONAL_ARMS = ("T",)
A4_ARMS = LIVE_ARMS + OPTIONAL_ARMS
G2_REL = LA.G2_REL
G2_SHA256 = LA.G2_SHA256
_HEX64 = re.compile(r"[0-9a-f]{64}")


class BindingError(ValueError):
    """Fail-closed refusal in the live binding."""

    stop_class = "unclassified_scientific"


class PinDriftBindingError(BindingError):
    """A pinned model/configuration digest does not match the file or pin."""

    stop_class = "digest_or_pin_drift"


class InputMismatchBindingError(BindingError):
    """Inputs, rows or configurations disagree where a scientific STOP is required."""

    stop_class = "input_mismatch"


def sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _validated_probs(value, what: str) -> tuple[float, ...]:
    """Validate a 12-bin forecast and return its exact values (no renormalisation)."""
    if not isinstance(value, (list, tuple, np.ndarray)):
        raise BindingError(f"{what}: 12-bin distribution required")
    arr = np.asarray(value, dtype=float)
    if arr.shape != (N_BINS,) or not np.all(np.isfinite(arr)) or np.any(arr < 0.0):
        raise BindingError(f"{what}: need 12 finite nonnegative probabilities")
    if abs(float(arr.sum()) - 1.0) > 1e-6:
        raise BindingError(f"{what}: probabilities must sum to 1 within 1e-6")
    return tuple(float(x) for x in arr)


def _dist12(value, what: str) -> np.ndarray:
    """Normalise a supplied vector (used by offline/test and X/T supplied-vector paths only)."""
    if not isinstance(value, (list, tuple, np.ndarray)):
        raise BindingError(f"{what}: 12-bin distribution required")
    arr = np.asarray(value, dtype=float)
    if arr.shape != (N_BINS,) or not np.all(np.isfinite(arr)) or np.any(arr < 0.0):
        raise BindingError(f"{what}: need 12 finite nonnegative probabilities")
    if abs(float(arr.sum()) - 1.0) > 1e-6:
        raise BindingError(f"{what}: probabilities must sum to 1 within 1e-6")
    return arr / float(arr.sum())


def apply_temperature_once(probs, temperature: float = TEMPERATURE) -> tuple[float, ...]:
    """OFFLINE diagnostic helper only (not used by F): apply T once to bins 1..11, keep bin 0."""
    if not (math.isfinite(float(temperature)) and float(temperature) > 0):
        raise BindingError("temperature must be finite and positive")
    arr = _dist12(probs, "temperature input")
    p0 = float(arr[0])
    rest = arr[1:].astype(float)
    total_rest = float(rest.sum())
    if total_rest <= 0.0:
        return tuple([p0] + [0.0] * (N_BINS - 1))
    q = rest / total_rest
    logits = np.full(q.shape, -np.inf, dtype=float)
    mask = q > 0.0
    logits[mask] = np.log(q[mask])
    scaled = logits / float(temperature)
    mx = np.max(scaled)
    ex = np.exp(scaled - mx)
    ex = ex / float(ex.sum())
    out = [p0] + [float(x) * total_rest for x in ex]
    out_arr = np.asarray(out, float)
    if len(ex) and float(ex.sum()) > 0:
        k = 1 + int(np.argmax(ex))
        others = math.fsum(float(out_arr[j]) for j in range(N_BINS) if j != k)
        out_arr[k] = 1.0 - others
        residual = 1.0 - math.fsum(float(x) for x in out_arr)
        if residual:
            out_arr[k] += residual
    return tuple(float(x) for x in out_arr)


class ReleasedSidecarPrior:
    """Released-A5 sidecar prior: supplies the service reply unchanged (no second scaling)."""

    llm_calls_per_forecast = 0
    rule_layer = True

    def __init__(self, inner, *, name: str = "A5", expected_digest: str | None = None):
        if not callable(getattr(inner, "forecast", None)):
            raise BindingError("inner sidecar prior must provide forecast()")
        self.inner, self.name = inner, name
        self.version = str(getattr(inner, "version", name))
        self.digest = str(getattr(inner, "digest", "unpinned"))
        if expected_digest is not None:
            if not _HEX64.fullmatch(str(expected_digest)):
                raise PinDriftBindingError("expected_digest must be 64 lowercase hex characters")
            if self.digest != expected_digest:
                raise SidecarPinMismatch(f"sidecar digest {self.digest!r} != pin {expected_digest!r}")
        self.forecast_calls = 0
        self._view = None
        self.captured: dict | None = None

    def begin_decide(self, view):
        self._view = view
        self.captured = None

    def forecast(self, row, *, on_progress=None) -> Forecast:
        if on_progress is not None:
            try:
                raw = self.inner.forecast(row, on_progress=on_progress)
            except TypeError:
                raw = self.inner.forecast(row)
        else:
            raw = self.inner.forecast(row)
        probs = _validated_probs(raw.probs, "released sidecar forecast")
        self.forecast_calls += 1
        info = {**raw.info, "temperature_applied": False, "bin0": float(probs[0]),
                "raw_vector_sha256": sha256_bytes(np.asarray(probs, float).tobytes()),
                "supplied_vector_sha256": sha256_bytes(np.asarray(probs, float).tobytes()),
                "sidecar_released_unchanged": True}
        out = dataclasses.replace(raw, probs=probs, info=info)
        self.captured = {
            "kind": "F", "row_with_prompt": dict(row),
            "original_vector": np.asarray(probs, float),
            "supplied_vector": np.asarray(probs, float),
            "bin0": float(probs[0]),
            "matching_cell": [], "donor_id": "none", "draws": [],
            "version": out.version, "digest": out.digest, "fallback": out.fallback,
            "temperature_applied": False, "sidecar_released_unchanged": True,
        }
        return out


class SuppliedVectorPrior:
    """Prior that supplies one frozen 12-bin vector per decision; the policy never sees its source id."""

    llm_calls_per_forecast = 0
    rule_layer = True

    def __init__(self, provider: Callable[[Any, Mapping], Any], *, arm: str,
                 version: str | None = None, digest: str | None = None):
        if not callable(provider):
            raise BindingError("supplied vector provider must be callable(view, row)")
        self.provider, self.arm = provider, arm
        self.version = version or f"{arm}/supplied/v1"
        self.digest = digest or "supplied"
        self.forecast_calls = 0
        self._view = None
        self.captured: dict | None = None

    def begin_decide(self, view):
        self._view = view
        self.captured = None

    def forecast(self, row, *, on_progress=None) -> Forecast:
        result = self.provider(self._view, row)
        if isinstance(result, Mapping):
            meta = dict(result)
            raw_vec = meta.get("vector", meta.get("probs"))
        else:
            meta, raw_vec = {}, result
        vec = _dist12(raw_vec, f"{self.arm} supplied vector")
        v = str(meta.get("version", self.version))
        d = str(meta.get("digest", self.digest))
        self.forecast_calls += 1
        out = Forecast(probs=tuple(float(x) for x in vec), version=v, digest=d, latency_s=0.0,
                       info={k: v for k, v in meta.items() if k in ("fallback",)})
        orig = meta.get("original_vector")
        orig_arr = _dist12(orig, f"{self.arm} original vector") if orig is not None else None
        self.captured = {
            "kind": self.arm, "row_with_prompt": dict(row),
            "original_vector": orig_arr, "supplied_vector": vec.copy(),
            "bin0": float(vec[0]),
            "matching_cell": list(meta.get("matching_cell") or meta.get("cell") or []),
            "donor_id": str(meta.get("donor_id", "none")),
            "draws": list(meta.get("draws") or meta.get("draw_indices") or []),
            "version": v, "digest": d, "fallback": meta.get("fallback"),
            "provider_meta": {k: meta.get(k) for k in ("parent_id", "parent_index", "row_index",
                                                       "eligible_parent_count") if k in meta},
        }
        return out


class XLivePredictor:
    """Live X predictor: load the frozen reduced model.json, parse the live prompt state with the
    same shared parser as the fit, derive history from the pre-action ledger, predict one vector."""

    def __init__(self, model_path: Path | str, expected_sha256: str, *, node_ctx):
        if not isinstance(expected_sha256, str) or not _HEX64.fullmatch(expected_sha256):
            raise PinDriftBindingError("X model digest must be a full 64-hex sha256")
        path = Path(model_path)
        try:
            raw = path.read_bytes()
        except OSError as exc:
            raise PinDriftBindingError(f"X model file unavailable: {exc}") from exc
        actual = sha256_bytes(raw)
        if actual != expected_sha256:
            raise PinDriftBindingError(f"X model sha256 {actual} differs from the pinned digest {expected_sha256}")
        try:
            payload = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise PinDriftBindingError("X model file is not valid JSON") from exc
        try:
            model = LA.ContextModel.from_payload(payload)
        except LA.A4Error as exc:
            raise BindingError(f"X model refused: {exc}") from exc
        if model.mode != "reduced":
            raise InputMismatchBindingError("live X model must be reduced X; full X needs the separately authorized masked replay")
        self.model_path, self.sha256, self.model, self.node_ctx = path, actual, model, node_ctx
        self.version = f"X/context_reduced/{actual[:16]}"
        self.digest = actual

    def build_row(self, view, row: Mapping) -> dict:
        if view is None:
            raise InputMismatchBindingError("live X needs the pre-action view")
        if not isinstance(row, Mapping):
            raise InputMismatchBindingError("live X row must be a mapping")
        try:
            state_info = XC.live_row_from_prompt(row)
        except XC.XContextError as exc:
            raise InputMismatchBindingError(f"live X prompt state refused: {exc}") from exc
        features = row.get("features")
        if not isinstance(features, Mapping):
            raise InputMismatchBindingError("live X row lacks featurizer features")
        ledger_prefix = getattr(view, "ledger_prefix", None)
        if ledger_prefix is None:
            raise InputMismatchBindingError("live X view lacks the pre-action ledger prefix")
        node = getattr(self.node_ctx, "node", None)
        if not isinstance(node, str) or not node:
            raise InputMismatchBindingError("live X needs a node context")
        sigma_node = float(getattr(self.node_ctx, "sigma_node", float("nan")))
        try:
            return XC.build_x_row_core(
                task=node, state_info=state_info, features=features, ledger_rows=ledger_prefix,
                sigma_node=sigma_node, masked_dropped_lines=None, table=False, proposal_id="live")
        except XC.XContextError as exc:
            raise InputMismatchBindingError(f"live X row refused: {exc}") from exc

    def predict(self, view, row: Mapping) -> dict:
        xrow = self.build_row(view, row)
        try:
            vec = self.model.predict([xrow])[0]
        except LA.A4Error as exc:
            raise InputMismatchBindingError(f"live X prediction refused: {exc}") from exc
        probs = _validated_probs(vec, "live X prediction")
        return {"vector": list(probs), "matching_cell": [], "donor_id": "none", "draws": [],
                "version": self.version, "digest": self.digest, "x_row": xrow}


class LiveA4Arm:
    """Thin wrapper: released controller unchanged, sealed pre-action ledger, optional shadow arm."""

    deterministic = True

    def __init__(self, arm: str, controller, *, ledger_path: Path | str, start_id: str,
                 prior=None, shadow_prior=None, shadow_x=None,
                 model_pin: Mapping | None = None, calibration_pin: Mapping | None = None,
                 shadow_log_path: Path | str | None = None):
        if arm == "M":
            raise BindingError("live M is omitted by the accepted §4A branch (donor support failed); donor code is offline only")
        if arm not in A4_ARMS:
            raise BindingError(f"unknown A4 arm {arm!r}")
        if not isinstance(start_id, str) or not start_id:
            raise BindingError("start_id must be a non-empty string")
        if arm == "X" and shadow_prior is None:
            raise BindingError("X: a shadow sidecar prior is required")
        if arm == "F" and shadow_x is None:
            raise BindingError("F: a CPU shadow X predictor is required")
        self.arm, self.controller, self.prior = arm, controller, prior
        self.start_id = start_id
        self.ledger = LA.ForecastLedger(Path(ledger_path))
        if shadow_prior is not None:
            self.shadow_wrapper = (shadow_prior if isinstance(shadow_prior, ReleasedSidecarPrior)
                                   else ReleasedSidecarPrior(shadow_prior))
        else:
            self.shadow_wrapper = None
        self.shadow_x = shadow_x
        self.shadow_log_path = Path(shadow_log_path) if shadow_log_path is not None else None
        self.ctx = getattr(controller, "ctx", None)
        self.model_pin = dict(model_pin or {"arm": arm})
        self.calibration_pin = dict(calibration_pin or {
            "temperature_applied": False, "bin0": "as_served" if arm == "F" else "not_applicable"})
        self.version = getattr(controller, "version", f"a4_live/{arm}")
        self.deterministic = getattr(controller, "deterministic", True)
        self.decide_calls = 0
        self.ledger_seals = 0
        self.shadow_records: list[dict] = []
        self._meta_by_budget: dict[int, dict] = {}
        self._pending_e2: dict | None = None
        self._decision_events: list[dict] = []

    # ---- released controller surface ------------------------------------
    def campaign_kwargs(self, **kwargs):
        kw = self.controller.campaign_kwargs(**kwargs)
        kw["controller"] = self
        # E2 calls the campaign's keep-prior provider directly; bind it through this
        # wrapper so the fresh-E2 forecast is captured, sealed and shadowed like E1.
        kw["keep_prior"] = self.keep_prior
        return kw

    def __getattr__(self, name):
        # Expose the wrapped released controller's state to the G1 snapshot projection
        # (``_plans``, ``_pending``, ``log``, ``revisions_requested``).
        if name.startswith("__"):
            raise AttributeError(name)
        return getattr(self.controller, name)

    def _prior_calls(self) -> int:
        return int(getattr(self.prior, "forecast_calls", 0)) if self.prior is not None else 0

    def keep_prior(self, view):
        b = int(getattr(view, "budget_index", 0))
        before = self._prior_calls()
        if self.prior is not None and hasattr(self.prior, "begin_decide"):
            self.prior.begin_decide(view)
        result = self.controller.keep_prior(view)
        after = self._prior_calls()
        if after > before:
            meta = getattr(self.prior, "captured", None)
            if meta is None:
                raise InputMismatchBindingError("E2 forecast made without a captured prior record")
            self._pending_e2 = {"budget_index": b, "meta": meta}
            self._meta_by_budget[b] = meta
        return result

    # ---- ledger / shadow -------------------------------------------------
    def _ledger_record(self, view, decision, meta: dict | None) -> dict:
        payload = view.canonical_payload() if hasattr(view, "canonical_payload") else {}
        prefix_sha = sha256_bytes(json.dumps(payload.get("ledger_prefix", []), sort_keys=True,
                                             separators=(",", ":"), default=str).encode())
        proposal_sha = sha256_bytes(json.dumps(payload.get("proposal"), sort_keys=True,
                                               separators=(",", ":"), default=str).encode())
        budget = dict(getattr(view, "budget", {}) or {})
        charges = {k: budget.get(k) for k in ("worker_runs_used", "worker_runs_remaining",
                                              "llm_calls_used", "llm_calls_remaining")}
        charges["trial_index"] = int(getattr(view, "budget_index", 0))
        orig = meta.get("original_vector") if meta else None
        sup = meta.get("supplied_vector") if meta else None
        thresholds: dict[str, Any] = {
            "price_g": float(getattr(self.controller, "g", 0.0) or 0.0),
            "verify_runs": getattr(self.controller, "verify_runs", None),
        }
        if hasattr(self.controller, "eta"):
            thresholds.update({"ladder_c": float(getattr(self.controller, "c")),
                               "ladder_eta": float(getattr(self.controller, "eta"))})
        noise = {"sigma_node": float(getattr(self.ctx, "sigma_node", float("nan")))}
        if hasattr(self.controller, "sigma_cmp"):
            noise["sigma_cmp"] = {k: float(v) for k, v in self.controller.sigma_cmp.items()}
        supplied_bin0 = float(sup[0]) if sup is not None and len(sup) else None
        original_bin0 = float(orig[0]) if orig is not None and len(orig) else None
        randomization = {
            "arm": self.arm, "start_id": self.start_id,
            "request_index": int(getattr(view, "budget_index", 0)),
            "epoch": str(getattr(view, "epoch", "")),
            "action_selected": str(getattr(decision, "action", "")),
            "prior_version": meta.get("version") if meta else None,
            "prior_digest": meta.get("digest") if meta else None,
            "sidecar_fallback": meta.get("fallback") if meta else None,
            "supplied_bin0": supplied_bin0,
        }
        if meta and meta.get("provider_meta"):
            randomization["lookup"] = meta["provider_meta"]
        record = {
            "prefix_sha256": prefix_sha, "proposal_sha256": proposal_sha,
            "charges": charges,
            "matching_cell": [str(x) for x in (meta.get("matching_cell") if meta else [])],
            "donor_id": str(meta.get("donor_id", "none")) if meta else "none",
            "draw_indices": list(meta.get("draws", [])) if meta else [],
            "original_vector_sha256": sha256_bytes(np.asarray(orig, float).tobytes()) if orig is not None else None,
            "original_vector_status": "available" if orig is not None else "shadow_after_action",
            "supplied_vector_sha256": sha256_bytes(np.asarray(sup, float).tobytes()) if sup is not None else None,
            "original_bin0": original_bin0, "supplied_bin0": supplied_bin0,
            "model_pin": dict(self.model_pin), "calibration_pin": dict(self.calibration_pin),
            "noise": noise, "thresholds": thresholds, "randomization": randomization,
        }
        return record

    def _append_shadow(self, rec: dict) -> None:
        self.shadow_records.append(rec)
        if self.shadow_log_path is not None:
            self.shadow_log_path.parent.mkdir(parents=True, exist_ok=True)
            with self.shadow_log_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec, sort_keys=True, allow_nan=False) + "\n")
                fh.flush()
                os.fsync(fh.fileno())

    def _call_shadow_sidecar(self, meta: dict, view, decision, sealed_hash: str, seq_after: int,
                             epoch: str) -> None:
        if self.shadow_wrapper is None:
            return
        row = meta.get("row_with_prompt")
        if row is None:
            raise InputMismatchBindingError("shadow sidecar needs the serialized actual-edit row")
        shadow_forecast = self.shadow_wrapper.forecast(dict(row))
        cap = self.shadow_wrapper.captured or {}
        raw_vec = [float(x) for x in shadow_forecast.probs]
        rec = {
            "arm": self.arm, "shadow_arm": "F", "start_id": self.start_id,
            "budget_index": int(getattr(view, "budget_index", 0)),
            "epoch": epoch,
            "action_sealed_ledger_hash": sealed_hash,
            "ledger_seq_after_action_seal": seq_after,
            "shadow_vector": raw_vec, "shadow_raw_vector": raw_vec,
            "shadow_vector_sha256": sha256_bytes(np.asarray(raw_vec, float).tobytes()),
            "shadow_raw_vector_sha256": sha256_bytes(np.asarray(raw_vec, float).tobytes()),
            "shadow_bin0": float(raw_vec[0]),
            "shadow_version": shadow_forecast.version,
            "shadow_digest": shadow_forecast.digest,
            "shadow_fallback": shadow_forecast.fallback,
            "temperature": None, "temperature_applications_for_shadow": 0,
            "sidecar_released_unchanged": True,
            "policy_supplied_vector_sha256": meta.get("supplied_vector_sha256")
                if "supplied_vector_sha256" in meta
                else sha256_bytes(np.asarray(meta["supplied_vector"], float).tobytes()),
            "visibility": "shadow-only; not returned to policy or proposer",
        }
        self._append_shadow(rec)

    def _call_shadow_x(self, meta: dict, view, decision, sealed_hash: str, seq_after: int,
                       epoch: str) -> None:
        if self.shadow_x is None:
            return
        row = meta.get("row_with_prompt")
        if row is None:
            raise InputMismatchBindingError("shadow X needs the serialized live row")
        result = self.shadow_x(view, dict(row))
        if isinstance(result, Mapping):
            vec = result.get("vector", result.get("probs"))
            version = result.get("version", "X/context/v1")
            digest = result.get("digest", "unknown")
        else:
            vec, version, digest = result, "X/context/v1", "unknown"
        probs = _validated_probs(vec, "shadow X vector")
        rec = {
            "arm": self.arm, "shadow_arm": "X", "start_id": self.start_id,
            "budget_index": int(getattr(view, "budget_index", 0)),
            "epoch": epoch,
            "action_sealed_ledger_hash": sealed_hash,
            "ledger_seq_after_action_seal": seq_after,
            "shadow_vector": [float(x) for x in probs],
            "shadow_raw_vector": [float(x) for x in probs],
            "shadow_vector_sha256": sha256_bytes(np.asarray(probs, float).tobytes()),
            "shadow_raw_vector_sha256": sha256_bytes(np.asarray(probs, float).tobytes()),
            "shadow_bin0": float(probs[0]),
            "shadow_version": str(version), "shadow_digest": str(digest),
            "shadow_fallback": None,
            "temperature": None, "temperature_applications_for_shadow": 0,
            "sidecar_released_unchanged": None,
            "policy_supplied_vector_sha256": meta.get("supplied_vector_sha256")
                if "supplied_vector_sha256" in meta
                else sha256_bytes(np.asarray(meta["supplied_vector"], float).tobytes()),
            "visibility": "shadow-only; not returned to policy or proposer",
        }
        self._append_shadow(rec)

    def decide(self, view, mask):
        epoch = str(getattr(view, "epoch", ""))
        b = int(getattr(view, "budget_index", 0))
        fresh_meta = None
        if epoch == "E2" and self._pending_e2 and self._pending_e2.get("budget_index") == b:
            fresh_meta = self._pending_e2["meta"]
            self._pending_e2 = None
        elif epoch != "E2" and self.prior is not None and hasattr(self.prior, "begin_decide"):
            self.prior.begin_decide(view)
        before = self._prior_calls()
        decision = self.controller.decide(view, mask)
        after = self._prior_calls()
        if after > before:
            fresh_meta = getattr(self.prior, "captured", None)
        meta = fresh_meta if fresh_meta is not None else self._meta_by_budget.get(b)
        if meta is not None:
            self._meta_by_budget[b] = meta
        self.decide_calls += 1
        record = self._ledger_record(view, decision, meta)
        sealed_hash = self.ledger.seal(record)
        self.ledger_seals += 1
        seq_after = self.ledger.count
        self._decision_events.append({"budget_index": b, "epoch": epoch,
                                      "action": str(getattr(decision, "action", "")),
                                      "ledger_seq": seq_after})
        # Shadow only after the action ledger record is sealed; E2 shadows only when a fresh
        # forecast was made at E2 (E1-cached forecasts are not shadowed again).
        if fresh_meta is not None:
            if self.arm == "X":
                self._call_shadow_sidecar(fresh_meta, view, decision, sealed_hash, seq_after, epoch)
            elif self.arm == "F":
                self._call_shadow_x(fresh_meta, view, decision, sealed_hash, seq_after, epoch)
        if self.arm == "F":
            sup = meta.get("supplied_vector") if meta is not None else None
            detail = dict(decision.detail)
            detail["f_bin0"] = float(sup[0]) if sup is not None and len(sup) else None
            detail["f_temperature_applied"] = False
            detail["f_sidecar_released"] = True
            decision = dataclasses.replace(decision, detail=detail)
        return decision

    def shadow_audit_records(self) -> list[dict]:
        return [dict(r) for r in self.shadow_records]


# ----------------------------------------------------------------------------------- factories

def _fallback_fixed_distribution() -> list[float]:
    return [0.1] + [0.9 / 11.0] * 11


def load_x_predictor(node_ctx, model_path: Path | str, expected_sha256: str) -> XLivePredictor:
    """Load the frozen reduced-X model with its digest checked and construct the live predictor."""
    return XLivePredictor(model_path, expected_sha256, node_ctx=node_ctx)


def make_f_arm(node_ctx, tokenizers, sidecar_prior: D3SidecarPrior, *, shadow_x: Callable | None = None,
               ledger_path, start_id: str, fallback=None, on_progress=None,
               shadow_x_model_path: Path | str | None = None,
               shadow_x_model_sha256: str | None = None,
               model_pin: Mapping | None = None, calibration_pin: Mapping | None = None,
               shadow_log_path: Path | str | None = None,
               sigma_cmp: Mapping[str, float] | None = None,
               verify_runs: int | None = None, split_policy: str | None = None) -> LiveA4Arm:
    if shadow_x is None:
        if shadow_x_model_path is None or shadow_x_model_sha256 is None:
            raise BindingError("F: a CPU shadow X predictor (or its frozen model path and digest) is required")
        shadow_x = load_x_predictor(node_ctx, shadow_x_model_path, shadow_x_model_sha256).predict
    prior = ReleasedSidecarPrior(sidecar_prior, name="A5")
    options = {"fallback": fallback, "on_progress": on_progress}
    if sigma_cmp is not None:
        options["sigma_cmp"] = dict(sigma_cmp)
    if verify_runs is not None:
        options["verify_runs"] = int(verify_runs)
    if split_policy is not None:
        options["split_policy"] = str(split_policy)
    controller = D3SidecarRuleController(prior, node_ctx, tokenizers=tokenizers, **options)
    pin = dict(model_pin or {"arm": "F", "sidecar_digest": prior.digest,
                             "frozen_temperature": TEMPERATURE, "temperature_applied": False})
    cal = dict(calibration_pin or {"temperature_applied": False, "bin0": "as_served",
                                   "sidecar_released_unchanged": True})
    return LiveA4Arm("F", controller, ledger_path=ledger_path, start_id=start_id, prior=prior,
                     shadow_x=shadow_x, model_pin=pin, calibration_pin=cal,
                     shadow_log_path=shadow_log_path)


def make_x_arm(node_ctx, tokenizers, supply: Callable[[Any, Mapping], Any] | None = None, *,
               ledger_path, start_id: str, shadow_prior: D3SidecarPrior, fallback=None,
               x_model_path: Path | str | None = None, x_model_sha256: str | None = None,
               model_pin: Mapping | None = None, calibration_pin: Mapping | None = None,
               shadow_log_path: Path | str | None = None,
               on_progress=None, sigma_cmp: Mapping[str, float] | None = None,
               verify_runs: int | None = None, split_policy: str | None = None) -> LiveA4Arm:
    """X: context forecast supplied by ``supply(view, row)`` or by the frozen X model path+digest."""
    if supply is None:
        if x_model_path is None or x_model_sha256 is None:
            raise BindingError("X: a supply callable or the frozen model path and digest is required")
        predictor = load_x_predictor(node_ctx, x_model_path, x_model_sha256)
        supply = predictor.predict
        model_pin = model_pin or {"arm": "X", "model_sha256": predictor.sha256, "mode": "reduced"}
        calibration_pin = calibration_pin or {"temperature": None, "scaling": "none"}
    prior = SuppliedVectorPrior(supply, arm="X", version="X/context/v1")
    options = {"fallback": fallback, "on_progress": on_progress}
    if sigma_cmp is not None:
        options["sigma_cmp"] = dict(sigma_cmp)
    if verify_runs is not None:
        options["verify_runs"] = int(verify_runs)
    if split_policy is not None:
        options["split_policy"] = str(split_policy)
    controller = D3SidecarRuleController(prior, node_ctx, tokenizers=tokenizers, **options)
    return LiveA4Arm("X", controller, ledger_path=ledger_path, start_id=start_id, prior=prior,
                     shadow_prior=shadow_prior, model_pin=model_pin, calibration_pin=calibration_pin,
                     shadow_log_path=shadow_log_path)


def make_t_arm(node_ctx, tokenizers, task_mean_vector: Sequence[float], *, ledger_path, start_id: str,
               fallback=None, model_pin: Mapping | None = None,
               calibration_pin: Mapping | None = None, on_progress=None,
               sigma_cmp: Mapping[str, float] | None = None,
               verify_runs: int | None = None, split_policy: str | None = None) -> LiveA4Arm:
    vec = _dist12(task_mean_vector, "T task mean")
    digest = sha256_bytes(vec.tobytes())

    def provider(view, row):
        return {"vector": vec, "matching_cell": [], "donor_id": "none", "draws": [],
                "version": "T/task_mean/v1", "digest": digest}

    prior = SuppliedVectorPrior(provider, arm="T", version="T/task_mean/v1", digest=digest)
    options = {"fallback": fallback, "on_progress": on_progress}
    if sigma_cmp is not None:
        options["sigma_cmp"] = dict(sigma_cmp)
    if verify_runs is not None:
        options["verify_runs"] = int(verify_runs)
    if split_policy is not None:
        options["split_policy"] = str(split_policy)
    controller = D3SidecarRuleController(prior, node_ctx, tokenizers=tokenizers, **options)
    return LiveA4Arm("T", controller, ledger_path=ledger_path, start_id=start_id, prior=prior,
                     model_pin=model_pin, calibration_pin=calibration_pin)


def make_ladder_arm(node_ctx, *, ledger_path, start_id: str, task: str | None = None,
                    g2_constants: Mapping | None = None, model_pin: Mapping | None = None,
                    calibration_pin: Mapping | None = None) -> LiveA4Arm:
    constants = g2_constants if g2_constants is not None else LA.load_g2_ladder()
    task = node_ctx.node if task is None else task
    if task not in constants:
        raise InputMismatchBindingError(f"LADDER task {task!r} lacks a G2 constant")
    c = float(constants[task]["c"])
    controller = LadderController(node_ctx, c=c)
    pin = dict(model_pin or {"G2_sha256": G2_SHA256, "task": task, "c": c})
    return LiveA4Arm("L", controller, ledger_path=ledger_path, start_id=start_id,
                     prior=None, model_pin=pin, calibration_pin=calibration_pin or {"temperature": None})


__all__ = [
    "A4_ARMS", "BindingError", "DECODING", "LiveA4Arm", "PRICE_UNITS", "PROPOSER_REVISION",
    "ReleasedSidecarPrior", "SCHEMA", "SidecarLost", "SidecarPinMismatch", "SuppliedVectorPrior",
    "TEMPERATURE", "XLivePredictor", "apply_temperature_once", "load_x_predictor",
    "make_f_arm", "make_ladder_arm",
    "make_t_arm", "make_x_arm", "LIVE_ARMS", "OPTIONAL_ARMS",
]
