"""Shared parser and pre-action history derivation for §4A context model X.

One parser is used by the frozen reduced-X fit and by the live X predictor
(local/20261216-10).  The Kev prompt truncates history from the oldest end when
the rendered prompt (including the proposal) exceeds the token budget
(``r1.c3.train.serialize``); therefore the history features used by X are
derived from the pre-action ledger/state (``keeps_so_far`` and
``trials_since_keep`` from the featurizer, plus the latest finite non-skipped
``delta_vs_best`` values in sigma units and the full history length), never
from the possibly truncated prompt history.  The prompt state text is still
parsed for the non-history head fields (budget, mode, incumbent metric and
recorded gain).  Missing fields fail closed.
"""
from __future__ import annotations

import json
import math
import re
from typing import Mapping, Sequence

_BUDGET_RE = re.compile(r"Budget: trial (\d+); worker runs used (\d+) of (\d+)")
_BUDGET_OLD_RE = re.compile(r"Budget index \(trial number\): (\d+)")
_MEMORY_RE = re.compile(r"^Memory: (\S+)", re.M)
_INC_RE = re.compile(r"^Incumbent metric: ([^;\n]+); recorded gain since the first valid trial: z = ([^\n]+)$", re.M)
_HIST_RE = re.compile(r"^t(\d+): .*?; (.+)$")
_HISTORY_HEADER = "History (oldest first):"

SKIP_DECISIONS = frozenset({"skipped", "not_run_inert", "not_run_duplicate", "not_run_refused"})


class XContextError(ValueError):
    """Fail-closed refusal for X prompt/state, feature or ledger inputs."""


def _finite(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def parse_state_text(state: str) -> dict:
    """Parse the common Track P prompt state text into head fields and history lines."""
    if not isinstance(state, str) or not state.strip():
        raise XContextError("prompt state is not text")
    out: dict = {"state": state}
    m = _BUDGET_RE.search(state)
    if m:
        out["trial"] = int(m.group(1))
        out["worker_runs_used"] = int(m.group(2))
        out["worker_runs_total"] = int(m.group(3))
        out["remaining_worker_credits"] = out["worker_runs_total"] - out["worker_runs_used"]
        if out["remaining_worker_credits"] < 0:
            raise XContextError("prompt budget line consumes more worker runs than its total")
    else:
        old = _BUDGET_OLD_RE.search(state)
        if old:
            raise XContextError("prompt lacks worker-run budget fields for reduced X")
        raise XContextError("prompt lacks the budget line")
    mem = _MEMORY_RE.search(state)
    if not mem or mem.group(1) not in ("append_only_summary", "none"):
        raise XContextError("prompt lacks a valid memory mode")
    out["mode"] = mem.group(1)
    inc = _INC_RE.search(state)
    if not inc:
        raise XContextError("prompt lacks incumbent/gain line")
    metric_txt, gain_txt = inc.group(1).strip(), inc.group(2).strip()
    try:
        out["incumbent_metric"] = float(metric_txt) if metric_txt.lower() not in ("nan", "n/a") else None
        out["recorded_gain_sigma"] = float(gain_txt) if gain_txt.lower() not in ("nan", "n/a") else None
    except ValueError as exc:
        raise XContextError("prompt incumbent/gain values are not numeric") from exc
    if _HISTORY_HEADER not in state:
        raise XContextError("prompt lacks the history section")
    lines = []
    tail = state.split(_HISTORY_HEADER, 1)[1]
    for line in tail.splitlines():
        m = _HIST_RE.match(line.strip())
        if m:
            lines.append((int(m.group(1)), m.group(2).strip()))
    out["history_lines"] = lines
    if out["trial"] < 1:
        raise XContextError("prompt trial number must be positive")
    if len(lines) > out["trial"] - 1:
        raise XContextError("prompt history lines exceed the prior trial count")
    return out


def parse_prompt_payload(payload, *, require_full_projection: bool = False) -> dict:
    """Parse a serialized prompt payload; ``require_full_projection`` checks the roster keys."""
    if isinstance(payload, str):
        try:
            payload = json.loads(payload)
        except ValueError as exc:
            raise XContextError("prompt payload is not JSON") from exc
    if not isinstance(payload, Mapping):
        raise XContextError("prompt payload is not a mapping")
    if require_full_projection:
        if set(payload) != {"state", "proposal", "question", "options"}:
            raise XContextError("prompt payload keys differ from the common projection")
    elif "state" not in payload:
        raise XContextError("prompt payload lacks state")
    return parse_state_text(payload.get("state"))


def live_row_from_prompt(row: Mapping) -> dict:
    """Parse the live controller row's serialized prompt state (same parser as the fit)."""
    if not isinstance(row, Mapping):
        raise XContextError("live row is not a mapping")
    prompt = row.get("prompt")
    if not isinstance(prompt, Mapping) or "state" not in prompt:
        raise XContextError("live row lacks prompt state")
    return parse_state_text(prompt.get("state"))


def canonical_ledger_row(row, *, table: bool = False) -> dict:
    """Canonical ledger-row projection used for history increment derivation.

    Live harness rows carry ``parsed_metrics``/``delta_vs_best``; sweep table rows
    carry top-level ``metric``/``delta_hat``.  Both map to the same fields here.
    """
    if not isinstance(row, Mapping):
        to_dict = getattr(row, "to_dict", None)
        if to_dict is None:
            raise XContextError("ledger row must be a mapping or expose to_dict()")
        row = to_dict()
    if "budget_index" not in row:
        raise XContextError("ledger row lacks budget_index")
    b = row.get("budget_index")
    if isinstance(b, bool) or not isinstance(b, int) or b < 1:
        raise XContextError(f"invalid ledger budget_index {b!r}")
    if table:
        metric = row.get("metric")
        delta = row.get("delta_hat")
    else:
        metrics = row.get("parsed_metrics") or {}
        metric = metrics.get("val_score", metrics.get("val_auc"))
        if metric is None:
            metric = row.get("metric")
        delta = row.get("delta_vs_best")
    metric = float(metric) if _finite(metric) else None
    delta = float(delta) if _finite(delta) else None
    return {"budget_index": b, "decision": str(row.get("decision") or ""),
            "metric": metric, "delta_vs_best": delta}


def recent_increments(ledger_rows: Sequence[Mapping], *, sigma_node: float) -> list[float]:
    """The three latest finite non-skipped observed increments in sigma units, most recent first."""
    if not _finite(sigma_node) or float(sigma_node) <= 0:
        raise XContextError("sigma_node must be finite and positive")
    rows = sorted(ledger_rows, key=lambda r: r["budget_index"])
    seen = set()
    increments = []
    for r in rows:
        b = r["budget_index"]
        if b in seen:
            raise XContextError(f"duplicate budget_index {b} in ledger prefix")
        seen.add(b)
        if r["decision"] in SKIP_DECISIONS:
            continue
        if r["metric"] is None or r["delta_vs_best"] is None:
            continue
        increments.append(float(r["delta_vs_best"]) / float(sigma_node))
    return increments[-3:][::-1]


def _int_feature(features: Mapping, key: str, *, minimum: int = 0) -> int:
    if key not in features:
        raise XContextError(f"features lack {key}")
    v = features[key]
    if isinstance(v, bool) or not _finite(v):
        raise XContextError(f"feature {key} is not finite")
    iv = int(round(float(v)))
    if abs(float(v) - iv) > 1e-9 or iv < minimum:
        raise XContextError(f"feature {key} is not an integer >= {minimum}")
    return iv


def build_x_row_core(*, task: str, state_info: Mapping, features: Mapping,
                     ledger_rows: Sequence[Mapping], sigma_node: float,
                     masked_dropped_lines: int | None = None, table: bool = False,
                     proposal_id: str | None = None) -> dict:
    """Build one X model row from the parsed state, featurizer state and pre-action ledger."""
    if not isinstance(task, str) or not task:
        raise XContextError("task is required")
    if not isinstance(state_info, Mapping) or not isinstance(features, Mapping):
        raise XContextError("state_info and features must be mappings")
    trial = state_info.get("trial")
    if isinstance(trial, bool) or not isinstance(trial, int) or trial < 1:
        raise XContextError("parsed trial number is missing or invalid")
    if "incumbent_metric" not in state_info or state_info["incumbent_metric"] is None or \
            not _finite(state_info["incumbent_metric"]):
        raise XContextError("incumbent_metric unavailable in the prompt state")
    if "recorded_gain_sigma" not in state_info or state_info["recorded_gain_sigma"] is None or \
            not _finite(state_info["recorded_gain_sigma"]):
        raise XContextError("recorded_gain_sigma unavailable in the prompt state")
    if "remaining_worker_credits" not in state_info or \
            isinstance(state_info["remaining_worker_credits"], bool) or \
            not isinstance(state_info["remaining_worker_credits"], int):
        raise XContextError("remaining_worker_credits unavailable in the prompt state")
    mode = state_info.get("mode")
    if mode not in ("append_only_summary", "none"):
        raise XContextError("valid memory mode required")
    budget_idx = _int_feature(features, "budget_index", minimum=1)
    if budget_idx != trial:
        raise XContextError(f"feature budget_index {budget_idx} differs from prompt trial {trial}")
    prev_keeps = _int_feature(features, "keeps_so_far", minimum=0)
    if prev_keeps == 0:
        trials_since = None
    else:
        trials_since = _int_feature(features, "trials_since_keep", minimum=0)
    canonical = []
    for row in ledger_rows:
        canonical.append(canonical_ledger_row(row, table=table))
    for r in canonical:
        if r["budget_index"] >= trial:
            raise XContextError(
                f"ledger prefix contains trial {r['budget_index']} at or after current trial {trial}")
    increments = recent_increments(canonical, sigma_node=sigma_node)
    out = {
        "proposal_id": proposal_id,
        "task": task,
        "mode": mode,
        "remaining_worker_credits": int(state_info["remaining_worker_credits"]),
        "manager_calls": int(trial),
        "incumbent_metric": float(state_info["incumbent_metric"]),
        "recorded_gain_sigma": float(state_info["recorded_gain_sigma"]),
        "previous_keeps": int(prev_keeps),
        "trials_since_last_keep": trials_since,
        "recent_increments_sigma": increments,
        "history_length": int(trial) - 1,
        "masked_dropped_lines": masked_dropped_lines,
    }
    if proposal_id is None:
        out.pop("proposal_id")
    return out


__all__ = [
    "SKIP_DECISIONS", "XContextError", "build_x_row_core", "canonical_ledger_row",
    "live_row_from_prompt", "parse_prompt_payload", "parse_state_text", "recent_increments",
]
