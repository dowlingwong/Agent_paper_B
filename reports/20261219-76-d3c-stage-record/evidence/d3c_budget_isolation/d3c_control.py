"""D.3c paper-side controllers for the v2-diff engine (ENGINEERING_ONLY).

The accepted D.3 rule logic is carried over to the harness C1 callback
contract: rule-layer skips, the frozen A2/A3/A5 prior, E1 execute/skip, KG
verify and the Bayes keep rule.  The harness E1 context does not carry the
complete ledger prefix, so the driver binds the campaign's append-only ledger
path and this controller reads exactly steps ``0..step-1`` before featurising.
No label, test or evaluation value is read.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Mapping

from r1.c3 import d3c_features as F
from r1.c3 import rules
from r1.c3.arms import TAU_FLOOR_Z
from r1.c3.offline_eval import G_PRIMARY
from r1.c3.prior_model import Forecast
from r1.theory.acceptance import KGIndexPolicy, NodeNoise


class D3CControlError(ValueError):
    """A fail-closed D.3c controller refusal."""


@dataclass(frozen=True)
class _Plan:
    forecast: Forecast
    pi: float
    mu: float
    tau: float
    sigma: float
    cache_key: str


def _decision(action: str, worker_runs: int, context: Any, *, version: str,
              forecast: Mapping[str, Any] | None = None, detail: Mapping[str, Any] | None = None,
              llm_calls: int = 0):
    from autoresearch.trackg.controller_v2_diff import D3CDecision
    return D3CDecision(action, worker_runs, llm_calls=llm_calls, forecast=forecast or {},
                       detail=detail or {}, controller_version=version, input_hash=context.input_hash())


def _read_prefix(path: Path, step: int) -> list[dict]:
    try:
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise D3CControlError(f"cannot read the D.3c ledger prefix: {exc}") from exc
    if [row.get("step") for row in rows] != list(range(step)):
        raise D3CControlError("D.3c ledger prefix is not exactly steps 0..step-1")
    return rows


class D3CController:
    """A2/A3/A5 controller and keep rule for one campaign."""

    def __init__(self, prior: Any, *, arm: str, node: str, campaign_id: str, spec_suite: str,
                 metric_direction: str, sigma_node: float, model_digest: str,
                 tokenizers: Mapping[str, Any] | None = None, ledger_path: Path | None = None,
                 feature_builder: Callable[[Mapping[str, Any], list[dict]], F.OnlineT1Proposal | None] | None = None,
                 forecast_callable: Callable[[F.OnlineT1Proposal], Forecast] | None = None,
                 verify_runs: int = 2, g: float | None = None,
                 isolation_guard: Any | None = None):
        if arm not in {"A2", "A3", "A5"} or prior is None:
            raise D3CControlError("D.3c controlled arms are A2, A3 and A5")
        if metric_direction not in {"maximize", "minimize"} or not math.isfinite(sigma_node) or sigma_node <= 0:
            raise D3CControlError("D.3c controller needs a valid metric direction and sigma_node")
        if verify_runs != 2:
            raise D3CControlError("D.3c verify uses exactly r=2")
        self.prior, self.arm, self.node, self.campaign_id = prior, arm, node, campaign_id
        self.spec_suite, self.metric_direction = spec_suite, metric_direction
        self.sigma_node, self.model_digest = float(sigma_node), model_digest
        self.tokenizers, self.ledger_path = tokenizers, ledger_path
        self.feature_builder = feature_builder
        self.forecast_callable = forecast_callable or (lambda online: prior.forecast(online.model_row))
        self.verify_runs, self.g = verify_runs, float(G_PRIMARY * sigma_node if g is None else g)
        self.isolation_guard = isolation_guard
        self.version = f"d3c_rule_controller/v1[{arm}:{getattr(prior, 'version', 'prior')}]"
        self.plans: dict[int, _Plan] = {}
        self.forecasts = self.fallbacks = 0

    def _prefix(self, context: Any) -> list[dict]:
        record = context.to_record()
        if self.ledger_path is not None:
            if self.isolation_guard is not None:
                self.isolation_guard.check_read(self.ledger_path)
            rows = _read_prefix(self.ledger_path, context.step)
            if self.isolation_guard is not None:
                rows = self.isolation_guard.validate_history(rows)
            return rows
        prefix = record.get("ledger_prefix")
        if not isinstance(prefix, list) or [row.get("step") for row in prefix] != list(range(context.step)):
            raise D3CControlError("D.3c controller has no exact ledger prefix")
        if self.isolation_guard is not None:
            prefix = self.isolation_guard.validate_history(prefix)
        return prefix

    def _online(self, context: Any) -> F.OnlineT1Proposal | None:
        record = context.to_record()
        prefix = self._prefix(context)
        if self.feature_builder is not None:
            return self.feature_builder(record, prefix)
        proposal = record["proposal"]
        application = record["diff_application"]
        return F.build_online_t1(
            prefix, campaign_id=self.campaign_id, node=self.node, spec_suite=self.spec_suite,
            metric_direction=self.metric_direction, sigma_node=self.sigma_node, step=context.step,
            proposal_diff=proposal["diff"], provenance=application.get("provenance"),
            model_digest=self.model_digest, diff_status=application.get("status"),
            memory_mode="history", tokenizers=self.tokenizers)

    def decide_e1(self, context: Any):
        record = context.to_record()
        status = record["diff_application"].get("status")
        if status in {"inert", "duplicate"}:
            reason = "rule_noop" if status == "inert" else "rule_duplicate"
            return _decision("skip", 0, context, version=self.version,
                             detail={"rule": reason, "diff_status": status})
        if status == "refused":
            return _decision("skip", 0, context, version=self.version,
                             detail={"reason": "refused_diff_has_no_candidate_features"})
        online = self._online(context)
        if online is None:
            return _decision("execute", 1, context, version=self.version,
                             detail={"reason": "no_features"})
        forecast = self.forecast_callable(online)
        self.forecasts += 1
        self.fallbacks += int(bool(forecast.fallback))
        pi, mu, tau = forecast.moments(self.sigma_node, TAU_FLOOR_Z)
        sigma = self.sigma_node
        execute = bool(rules.execute(pi, mu, tau, sigma, self.g))
        threshold = float(rules.bayes_threshold(mu, tau, sigma))
        value = float(rules.proposal_value(pi, mu, tau, sigma))
        self.plans[context.step] = _Plan(forecast, pi, mu, tau, sigma, online.cache_key)
        detail = {"pi": pi, "mu": mu, "tau": tau, "sigma": sigma, "g": self.g,
                  "execute": execute, "t_star": threshold, "V": value,
                  "prior_version": forecast.version, "prior_digest": forecast.digest,
                  "probs": list(forecast.probs), "cache_key": online.cache_key,
                  "fallback": forecast.fallback, "llm_calls": int(forecast.llm_calls)}
        return _decision("execute" if execute else "skip", 1 if execute else 0, context,
                         version=self.version, forecast={"probs": list(forecast.probs),
                                                         "digest": forecast.digest,
                                                         "version": forecast.version,
                                                         "fallback": forecast.fallback},
                         detail=detail, llm_calls=int(forecast.llm_calls))

    def decide_e2(self, context: Any):
        if context.verify is not None:
            return _decision("continue", 0, context, version=self.version,
                             detail={"rule": "verify_complete"})
        plan = self.plans.get(context.e1.step)
        if plan is None or context.delta_vs_best is None:
            return _decision("continue", 0, context, version=self.version,
                             detail={"rule": "kg_index_policy", "reason": "no_forecast_or_no_comparison"})
        noise = NodeNoise(mu0=plan.mu, tau=plan.tau, sigma_t=plan.sigma, sigma_s=0.0)
        policy = KGIndexPolicy(nn=noise, r=self.verify_runs, g=self.g, policy="vary")
        left = context.budget.worker_runs_remaining
        action = policy.decide(float(context.delta_vs_best), 10 ** 9 if left is None else int(left))
        return _decision("verify" if action == "verify" else "continue", 4 if action == "verify" else 0,
                         context, version=self.version,
                         detail={"rule": "kg_index_policy", "action": action,
                                 "delta_hat": float(context.delta_vs_best),
                                 "mu": plan.mu, "tau": plan.tau, "sigma": plan.sigma})

    def decide(self, context: Any):
        from autoresearch.control_plane.action_versions import KeepPrior, bayes_keep, verify_posterior_mean
        plan = self.plans.get(context.e1.step)
        delta = context.delta_vs_best
        if plan is None or delta is None:
            keep = delta is not None and float(delta) > 0.0
            return _decision("keep" if keep else "discard", 0, context, version=self.version,
                             detail={"rule": "default", "reason": "no_forecast_or_no_comparison"})
        prior = KeepPrior(mu=plan.mu, tau=plan.tau, sigma=plan.sigma,
                          source=f"d3c:{plan.forecast.version}:{plan.forecast.digest}")
        if context.verify is not None:
            pairs = [pair for pair in context.verify.pairs if pair.delta is not None]
            if not pairs:
                keep = bayes_keep(float(delta), prior)
                posterior = None
            else:
                sign = 1.0 if self.metric_direction == "maximize" else -1.0
                dbar = sign * math.fsum(float(pair.delta) for pair in pairs) / len(pairs)
                posterior = verify_posterior_mean(float(delta), dbar, len(pairs), prior, "vary")
                keep = posterior > 0.0
        else:
            posterior = None
            keep = bayes_keep(float(delta), prior)
        return _decision("keep" if keep else "discard", 0, context, version=self.version,
                         detail={"rule": "bayes_threshold/v1", "threshold": prior.threshold,
                                 "delta_hat": float(delta), "posterior_mean": posterior,
                                 "verify_used": context.verify is not None})


__all__ = ["D3CControlError", "D3CController"]
