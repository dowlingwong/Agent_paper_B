"""§4A live policy binding: released D3SidecarRuleController + supplied priors + ledger/shadow (local/20261216-09).

Tier 2 development code and synthetic-campaign proof only. No model service, real campaign,
protected read, launch or Science signature.

F, M, X and T use the **released** ``D3SidecarRuleController`` unchanged; only its prior is
replaced:
  F: the actual-edit sidecar forecast with the frozen temperature applied exactly once to the
     conditional non-inert bins (bin zero preserved);
  M: one calibrated donor-bank vector supplied by ``r1.c3.live_ablation.DonorBank``;
  X: the context-model forecast vector;
  T: the unweighted task mean of the 757 training soft targets (no temperature scaling).
L uses the released ``LadderController`` with the locked G2 constants (G2 sha256 pinned).

F/M/X/T share the controller's operational A5 filter order, recipient noise lookup, prior
moments, index, price, posterior/retention and verification access (two paired seeds, four
charged worker runs).  ``SharedRuleLayer`` in ``live_ablation`` is replay-only.

Before every controller action a hash-chained ledger record is sealed; M and X call the sidecar
on the actual edit only after that action record is sealed, for isolated shadow records, and the
shadow result never enters the policy, the proposer, or the returned ControlDecision.  A
``SidecarLost`` exception propagates in every arm alike (released infrastructure handling).
"""
from __future__ import annotations

import hashlib
import json
import math
import os
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

import numpy as np

from r1.c3 import live_ablation as LA
from r1.c3.control import _edit_of
from r1.c3.d3_controllers import LadderController
from r1.c3.d3_sidecar import D3SidecarPrior, D3SidecarRuleController, SidecarLost, SidecarPinMismatch
from r1.c3.features import featurize_view
from r1.c3.labels import N_BINS
from r1.c3.prior_model import Forecast, proposal_row

SCHEMA = "paperb_a4_live_binding/v1"
TEMPERATURE = 1.0392511862253513
PROPOSER_REVISION = "gemma4_31b_it"
DECODING = "thinking_off,temperature0.2,D26_seed,context32768"
PRICE_UNITS = 0.1
A4_ARMS = ("F", "M", "X", "T", "L")
G2_REL = LA.G2_REL
G2_SHA256 = LA.G2_SHA256


class BindingError(ValueError):
    """Fail-closed refusal in the live binding."""


def sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _dist12(value, what: str) -> np.ndarray:
    if not isinstance(value, (list, tuple, np.ndarray)):
        raise BindingError(f"{what}: 12-bin distribution required")
    arr = np.asarray(value, dtype=float)
    if arr.shape != (N_BINS,) or not np.all(np.isfinite(arr)) or np.any(arr < 0.0):
        raise BindingError(f"{what}: need 12 finite nonnegative probabilities")
    if abs(float(arr.sum()) - 1.0) > 1e-6:
        raise BindingError(f"{what}: probabilities must sum to 1 within 1e-6")
    return arr / float(arr.sum())


def apply_temperature_once(probs, temperature: float = TEMPERATURE) -> tuple[float, ...]:
    """Apply temperature once to the conditional 11 non-inert bins, preserving bin zero exactly."""
    if not (math.isfinite(float(temperature)) and float(temperature) > 0):
        raise BindingError("temperature must be finite and positive")
    arr = _dist12(probs, "temperature input")
    p0 = float(arr[0])
    rest = arr[1:].astype(float)
    total_rest = float(rest.sum())
    if total_rest <= 0.0:
        # all mass in bin zero: the conditional non-inert distribution is empty; keep it exact
        return tuple([p0] + [0.0] * (N_BINS - 1))
    q = rest / total_rest
    # Softmax(log q / T); zero bins stay zero.
    logits = np.full(q.shape, -np.inf, dtype=float)
    mask = q > 0.0
    logits[mask] = np.log(q[mask])
    scaled = logits / float(temperature)
    mx = np.max(scaled)
    ex = np.exp(scaled - mx)
    ex = ex / float(ex.sum())
    out = [p0] + [float(x) * total_rest for x in ex]
    # preserve bin zero exactly; absorb any floating residual on the largest non-inert bin
    out_arr = np.asarray(out, float)
    if len(ex) and float(ex.sum()) > 0:
        k = 1 + int(np.argmax(ex))
        others = math.fsum(float(out_arr[j]) for j in range(N_BINS) if j != k)
        out_arr[k] = 1.0 - others
        residual = 1.0 - math.fsum(float(x) for x in out_arr)
        if residual:
            out_arr[k] += residual
    return tuple(float(x) for x in out_arr)


class CalibratedSidecarPrior:
    """Sidecar prior wrapper applying the frozen temperature exactly once (F policy and shadow F)."""

    llm_calls_per_forecast = 0
    rule_layer = True

    def __init__(self, inner, temperature: float = TEMPERATURE, *, name: str = "A5"):
        if not callable(getattr(inner, "forecast", None)):
            raise BindingError("inner sidecar prior must provide forecast()")
        self.inner, self.temperature, self.name = inner, float(temperature), name
        self.version = f"{getattr(inner, 'version', name)}/calibrated_once/v1"
        self.digest = getattr(inner, "digest", "unpinned")
        self.temperature_applications = 0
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
        raw_probs = _dist12(raw.probs, "sidecar raw forecast")
        calibrated = apply_temperature_once(raw_probs, self.temperature)
        self.temperature_applications += 1
        out = Forecast(
            probs=calibrated, version=self.version, digest=raw.digest, latency_s=raw.latency_s,
            llm_calls=raw.llm_calls, fallback=raw.fallback,
            info={**raw.info, "temperature_applied_once": self.temperature,
                  "bin0_preserved": True, "raw_vector_sha256": sha256_bytes(raw_probs.tobytes()),
                  "supplied_vector_sha256": sha256_bytes(np.asarray(calibrated, float).tobytes())},
        )
        self.captured = {
            "kind": "F", "row_with_prompt": dict(row),
            "original_vector": raw_probs.copy(), "supplied_vector": np.asarray(calibrated, float),
            "matching_cell": [], "donor_id": "none", "draws": [],
            "version": out.version, "digest": out.digest, "fallback": out.fallback,
            "temperature_applications": self.temperature_applications,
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
        out = Forecast(probs=tuple(float(x) for x in vec), version=v, digest=d, latency_s=0.0,
                       info={k: v for k, v in meta.items() if k in ("fallback",)})
        orig = meta.get("original_vector")
        orig_arr = _dist12(orig, f"{self.arm} original vector") if orig is not None else None
        self.captured = {
            "kind": self.arm, "row_with_prompt": dict(row),
            "original_vector": orig_arr, "supplied_vector": vec.copy(),
            "matching_cell": list(meta.get("matching_cell") or meta.get("cell") or []),
            "donor_id": str(meta.get("donor_id", "none")),
            "draws": list(meta.get("draws") or meta.get("draw_indices") or []),
            "version": v, "digest": d, "fallback": meta.get("fallback"),
            "provider_meta": {k: meta.get(k) for k in ("parent_id", "parent_index", "row_index",
                                                       "eligible_parent_count") if k in meta},
        }
        return out


def _recipient_root(view, start_id: str) -> str:
    return start_id


def _recipient_from_view(view, ctx, start_id: str) -> dict:
    edit = _edit_of(getattr(view, "proposal", None))
    edit_class = "structural" if (edit or {}).get("symbol") == "model_type" else "local"
    budget = dict(getattr(view, "budget", {}) or {})
    rem = budget.get("worker_runs_remaining")
    if isinstance(rem, bool) or not isinstance(rem, int) or not 1 <= rem <= 20:
        raise BindingError(f"remaining worker credits must be an int 1..20, got {rem!r}")
    return {
        "root_id": _recipient_root(view, start_id),
        "task": ctx.node,
        "proposer_revision": PROPOSER_REVISION,
        "decoding": DECODING,
        "memory_mode": ctx.memory_mode,
        "edit_class": edit_class,
        "remaining_workers": rem,
    }


class LiveA4Arm:
    """Thin wrapper: released controller unchanged, sealed pre-action ledger, optional shadow sidecar."""

    deterministic = True

    def __init__(self, arm: str, controller, *, ledger_path: Path | str, start_id: str,
                 prior=None, shadow_prior=None, temperature: float = TEMPERATURE,
                 model_pin: Mapping | None = None, calibration_pin: Mapping | None = None,
                 shadow_log_path: Path | str | None = None):
        if arm not in A4_ARMS:
            raise BindingError(f"unknown A4 arm {arm!r}")
        if not isinstance(start_id, str) or not start_id:
            raise BindingError("start_id must be a non-empty string")
        if arm in ("M", "X") and shadow_prior is None:
            raise BindingError(f"{arm}: a shadow sidecar prior is required")
        self.arm, self.controller, self.prior = arm, controller, prior
        self.start_id = start_id
        self.ledger = LA.ForecastLedger(Path(ledger_path))
        self.shadow_wrapper = (CalibratedSidecarPrior(shadow_prior, temperature)
                               if arm in ("M", "X") else None)
        self.shadow_log_path = Path(shadow_log_path) if shadow_log_path is not None else None
        self.ctx = getattr(controller, "ctx", None)
        self.model_pin = dict(model_pin or {"arm": arm, "temperature": TEMPERATURE})
        self.calibration_pin = dict(calibration_pin or {
            "temperature": TEMPERATURE, "conditioning": "non-inert bins 1..11", "bin0": "preserved"})
        self.version = getattr(controller, "version", f"a4_live/{arm}")
        self.deterministic = getattr(controller, "deterministic", True)
        self.decide_calls = 0
        self.ledger_seals = 0
        self.shadow_records: list[dict] = []
        self._meta_by_budget: dict[int, dict] = {}
        self._decision_events: list[dict] = []

    # ---- released controller surface ------------------------------------
    def campaign_kwargs(self, **kwargs):
        kw = self.controller.campaign_kwargs(**kwargs)
        kw["controller"] = self  # wrapper seals ledger and, for M/X, calls the shadow after sealing
        return kw

    def keep_prior(self, view):
        return self.controller.keep_prior(view)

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
        randomization = {
            "arm": self.arm, "start_id": self.start_id,
            "request_index": int(getattr(view, "budget_index", 0)),
            "epoch": str(getattr(view, "epoch", "")),
            "action_selected": str(getattr(decision, "action", "")),
            "prior_version": meta.get("version") if meta else None,
            "prior_digest": meta.get("digest") if meta else None,
            "sidecar_fallback": meta.get("fallback") if meta else None,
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
            "model_pin": dict(self.model_pin), "calibration_pin": dict(self.calibration_pin),
            "noise": noise, "thresholds": thresholds, "randomization": randomization,
        }
        return record

    def _call_shadow(self, meta: dict, view, decision, sealed_hash: str, seq_after: int) -> None:
        if self.shadow_wrapper is None:
            return
        row = meta.get("row_with_prompt")
        if row is None:
            raise BindingError("shadow sidecar needs the serialized actual-edit row")
        # The wrapper does not touch ControlDecision, its detail, the view, the prior or proposer.
        shadow_forecast = self.shadow_wrapper.forecast(dict(row))
        cap = self.shadow_wrapper.captured or {}
        rec = {
            "arm": self.arm, "start_id": self.start_id,
            "budget_index": int(getattr(view, "budget_index", 0)),
            "epoch": str(getattr(view, "epoch", "")),
            "action_sealed_ledger_hash": sealed_hash,
            "ledger_seq_after_action_seal": seq_after,
            "shadow_vector": [float(x) for x in shadow_forecast.probs],
            "shadow_raw_vector": [float(x) for x in cap.get("original_vector", [])],
            "shadow_vector_sha256": sha256_bytes(np.asarray(shadow_forecast.probs, float).tobytes()),
            "shadow_raw_vector_sha256": sha256_bytes(np.asarray(cap.get("original_vector", []), float).tobytes())
                if cap.get("original_vector") is not None else None,
            "shadow_version": shadow_forecast.version,
            "shadow_digest": shadow_forecast.digest,
            "shadow_fallback": shadow_forecast.fallback,
            "temperature": self.shadow_wrapper.temperature,
            "temperature_applications_for_shadow": self.shadow_wrapper.temperature_applications,
            "policy_supplied_vector_sha256": meta.get("supplied_vector_sha256") if "supplied_vector_sha256" in meta else sha256_bytes(np.asarray(meta["supplied_vector"], float).tobytes()),
            "visibility": "shadow-only; not returned to policy or proposer",
        }
        self.shadow_records.append(rec)
        if self.shadow_log_path is not None:
            self.shadow_log_path.parent.mkdir(parents=True, exist_ok=True)
            with self.shadow_log_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec, sort_keys=True, allow_nan=False) + "\n")
                fh.flush()
                os.fsync(fh.fileno())

    def decide(self, view, mask):
        if self.prior is not None and hasattr(self.prior, "begin_decide"):
            self.prior.begin_decide(view)
        decision = self.controller.decide(view, mask)
        self.decide_calls += 1
        meta = getattr(self.prior, "captured", None) if self.prior is not None else None
        if meta is not None:
            self._meta_by_budget[int(getattr(view, "budget_index", 0))] = meta
        meta_for_record = meta if meta is not None else self._meta_by_budget.get(int(getattr(view, "budget_index", 0)))
        record = self._ledger_record(view, decision, meta_for_record)
        sealed_hash = self.ledger.seal(record)
        self.ledger_seals += 1
        seq_after = self.ledger.count
        self._decision_events.append({"budget_index": int(getattr(view, "budget_index", 0)),
                                      "epoch": str(getattr(view, "epoch", "")),
                                      "action": str(getattr(decision, "action", "")),
                                      "ledger_seq": seq_after})
        # Shadow actual-edit sidecar call happens only after the action record is sealed.
        if self.arm in ("M", "X") and meta is not None and \
                str(getattr(view, "epoch", "")) == "E1":
            self._call_shadow(meta, view, decision, sealed_hash, seq_after)
        return decision

    def shadow_audit_records(self) -> list[dict]:
        """Audit-only shadow accessor; never pass this to the acting policy or proposer."""
        return [dict(r) for r in self.shadow_records]


# ----------------------------------------------------------------------------------- factories

def _fallback_fixed_distribution() -> list[float]:
    return [0.1] + [0.9 / 11.0] * 11


def make_f_arm(node_ctx, tokenizers, sidecar_prior: D3SidecarPrior, *, ledger_path, start_id: str,
               fallback=None, on_progress=None, temperature: float = TEMPERATURE,
               model_pin: Mapping | None = None, calibration_pin: Mapping | None = None) -> LiveA4Arm:
    prior = CalibratedSidecarPrior(sidecar_prior, temperature, name="A5")
    controller = D3SidecarRuleController(prior, node_ctx, tokenizers=tokenizers,
                                         fallback=fallback, on_progress=on_progress)
    return LiveA4Arm("F", controller, ledger_path=ledger_path, start_id=start_id, prior=prior,
                     temperature=temperature, model_pin=model_pin, calibration_pin=calibration_pin)


def make_m_arm(node_ctx, tokenizers, donor_bank: LA.DonorBank, *, ledger_path, start_id: str,
               shadow_prior: D3SidecarPrior, fallback=None, temperature: float = TEMPERATURE,
               model_pin: Mapping | None = None, calibration_pin: Mapping | None = None,
               shadow_log_path: Path | str | None = None) -> LiveA4Arm:
    def provider(view, row):
        recipient = _recipient_from_view(view, node_ctx, start_id)
        req = int(getattr(view, "budget_index", 0))
        looked = donor_bank.lookup(recipient, start_id=start_id, request_index=req)
        return {
            "vector": looked["vector"],
            "matching_cell": list(looked["cell"]),
            "donor_id": looked["donor_id"],
            "draws": list(looked["draws"]),
            "parent_id": looked["parent_id"],
            "parent_index": looked["parent_index"],
            "row_index": looked["row_index"],
            "eligible_parent_count": looked["eligible_parent_count"],
            "version": "M/donor_bank/v1",
            "digest": sha256_bytes(np.asarray(looked["vector"], float).tobytes()),
        }
    prior = SuppliedVectorPrior(provider, arm="M", version="M/donor_bank/v1")
    controller = D3SidecarRuleController(prior, node_ctx, tokenizers=tokenizers, fallback=fallback)
    return LiveA4Arm("M", controller, ledger_path=ledger_path, start_id=start_id, prior=prior,
                     shadow_prior=shadow_prior, temperature=temperature, model_pin=model_pin,
                     calibration_pin=calibration_pin, shadow_log_path=shadow_log_path)


def make_x_arm(node_ctx, tokenizers, supply: Callable[[Any, Mapping], Any], *, ledger_path, start_id: str,
               shadow_prior: D3SidecarPrior, fallback=None, temperature: float = TEMPERATURE,
               model_pin: Mapping | None = None, calibration_pin: Mapping | None = None,
               shadow_log_path: Path | str | None = None) -> LiveA4Arm:
    """X: context forecast supplied by ``supply(view, row) -> vector or {'vector': ...}``."""
    prior = SuppliedVectorPrior(supply, arm="X", version="X/context/v1")
    controller = D3SidecarRuleController(prior, node_ctx, tokenizers=tokenizers, fallback=fallback)
    return LiveA4Arm("X", controller, ledger_path=ledger_path, start_id=start_id, prior=prior,
                     shadow_prior=shadow_prior, temperature=temperature, model_pin=model_pin,
                     calibration_pin=calibration_pin, shadow_log_path=shadow_log_path)


def make_t_arm(node_ctx, tokenizers, task_mean_vector: Sequence[float], *, ledger_path, start_id: str,
               fallback=None, model_pin: Mapping | None = None,
               calibration_pin: Mapping | None = None) -> LiveA4Arm:
    vec = _dist12(task_mean_vector, "T task mean")
    digest = sha256_bytes(vec.tobytes())

    def provider(view, row):
        return {"vector": vec, "matching_cell": [], "donor_id": "none", "draws": [],
                "version": "T/task_mean/v1", "digest": digest}

    prior = SuppliedVectorPrior(provider, arm="T", version="T/task_mean/v1", digest=digest)
    controller = D3SidecarRuleController(prior, node_ctx, tokenizers=tokenizers, fallback=fallback)
    return LiveA4Arm("T", controller, ledger_path=ledger_path, start_id=start_id, prior=prior,
                     model_pin=model_pin, calibration_pin=calibration_pin)


def make_ladder_arm(node_ctx, *, ledger_path, start_id: str, task: str | None = None,
                    g2_constants: Mapping | None = None, model_pin: Mapping | None = None,
                    calibration_pin: Mapping | None = None) -> LiveA4Arm:
    constants = g2_constants if g2_constants is not None else LA.load_g2_ladder()
    task = node_ctx.node if task is None else task
    if task not in constants:
        raise BindingError(f"LADDER task {task!r} lacks a G2 constant")
    c = float(constants[task]["c"])
    controller = LadderController(node_ctx, c=c)
    pin = dict(model_pin or {"G2_sha256": G2_SHA256, "task": task, "c": c})
    return LiveA4Arm("L", controller, ledger_path=ledger_path, start_id=start_id,
                     prior=None, model_pin=pin, calibration_pin=calibration_pin or {"temperature": None})


__all__ = [
    "A4_ARMS", "BindingError", "CalibratedSidecarPrior", "DECODING", "LiveA4Arm", "PRICE_UNITS",
    "PROPOSER_REVISION", "SCHEMA", "SidecarLost", "SidecarPinMismatch", "SuppliedVectorPrior",
    "TEMPERATURE", "apply_temperature_once", "make_f_arm", "make_ladder_arm", "make_m_arm",
    "make_t_arm", "make_x_arm",
]
