"""Frozen §4F analysis of the four-policy new-start comparison (tier 2).

Implements the analysis contract of ``local/20261219-74`` and Science ruling
20261219-b-4f-design-v2:

* inputs: the frozen §4F roster, audited final-minus-start raw terminal gains
  over the ten shared audit seeds per start and frozen task sigma_node;
* primary contrast: equal-task paired Kev-Decision (K) minus Kev-Pred (P),
  averaged over the ten audit seeds per start and divided once by frozen task
  sigma_node, with a two-sided 95 % stratified paired t interval using
  Satterthwaite degrees of freedom;
* fitted LADDER (L) and History-only (X) are references; all reference
  contrasts are descriptive; no confirmatory or equivalence claim;
* report the position relative to zero and separately to +0.20 (the smallest
  useful gain);
* include agreements and legitimate cap stops, preserve failures, and mark
  missing/invalid endpoints so the planned complete-pair interpretation is
  blocked without replacement, discretionary retry or outcome-dependent
  resizing;
* first actionable disagreement is computed only on matched pre-action
  histories, separating proposal divergence and unavailable prefixes.

No experiment, fit, launch, read or reservation is performed here.
"""
from __future__ import annotations

import hashlib
import json
import math
from typing import Any, Mapping, Sequence

from scipy import stats

from r1.c3 import b4f_roster as R
from r1.c3.a4_reduced_x_fit import PRIMARY_TASKS

SCHEMA = "paperb_b4f_analysis/v1"
AUDITS_SCHEMA = "paperb_b4f_audits/v1"
TASKS = tuple(PRIMARY_TASKS)
N_TASKS = len(TASKS)
ARMS = R.ARMS
PRIMARY = ("K", "P")
REFERENCE_CONTRASTS = (("K", "L"), ("K", "X"), ("P", "L"), ("P", "X"), ("L", "X"))
PRACTICAL_MARGIN = R.PRACTICAL_MARGIN
ALPHA = R.ALPHA


class B4FAnalysisError(ValueError):
    """A §4F analysis input, guard, endpoint or inference check failed."""


def _finite(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def _q(value: Any) -> float | None:
    if value is None:
        return None
    if not _finite(value):
        raise B4FAnalysisError("non-finite value in analysis output")
    return round(float(value), 12)


def _canonical(obj: Any) -> bytes:
    import json
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _task_rows(roster: Mapping[str, Any], values: Mapping[tuple[str, int, str], float],
               arm_a: str, arm_b: str) -> tuple[list[dict[str, Any]], int]:
    rows = []
    missing_starts = 0
    for task in TASKS:
        pairs = []
        for start in roster["starts"]:
            if start["task"] != task:
                continue
            seed = int(start["start_seed"])
            key_a = (task, seed, arm_a)
            key_b = (task, seed, arm_b)
            if key_a in values and key_b in values:
                pairs.append((start["campaign_id"], seed,
                              float(values[key_a]) - float(values[key_b])))
            else:
                missing_starts += 1
        vals = [p[2] for p in pairs]
        n = len(vals)
        mean = math.fsum(vals) / n if n else None
        variance = None
        if n >= 2:
            variance = math.fsum((v - float(mean)) ** 2 for v in vals) / (n - 1)
            if not math.isfinite(variance):
                variance = None
        rows.append({
            "task": task, "n": n, "pairs": pairs, "mean": mean,
            "sample_variance": variance,
            "standard_error": None if variance is None or n < 2 else math.sqrt(variance / n),
            "degenerate": n < 2 or variance is None or variance <= 0,
            "zero_difference_pairs": sum(1 for v in vals if v == 0.0),
        })
    return rows, missing_starts


def _inference(rows: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    means = [row["mean"] for row in rows]
    degenerate = [row["task"] for row in rows
                  if row["degenerate"] or row["n"] < 2
                  or row["sample_variance"] is None or row["sample_variance"] <= 0]
    estimable = (len(rows) == N_TASKS and not degenerate and all(_finite(m) for m in means))
    if not estimable:
        theta = None
        if len(rows) == N_TASKS and all(_finite(row["mean"]) for row in rows):
            theta = math.fsum(float(row["mean"]) for row in rows) / N_TASKS
        return {
            "estimable": False,
            "degenerate_tasks": degenerate,
            "theta": _q(theta),
            "se": None, "df": None, "t_statistic": None, "p_value": None, "ci95": None,
        }
    ns = [int(row["n"]) for row in rows]
    variances = [float(row["sample_variance"]) for row in rows]
    v = [variances[i] / ns[i] for i in range(N_TASKS)]
    theta = math.fsum(float(m) for m in means) / N_TASKS
    sum_v = math.fsum(v)
    se = math.sqrt(sum_v) / N_TASKS
    den = math.fsum(v_i * v_i / (ns[i] - 1) for i, v_i in enumerate(v))
    if se <= 0 or not math.isfinite(se) or den <= 0 or not math.isfinite(den):
        return {
            "estimable": False, "degenerate_tasks": [row["task"] for row in rows],
            "theta": _q(theta), "se": None, "df": None, "t_statistic": None,
            "p_value": None, "ci95": None,
        }
    df = (sum_v * sum_v) / den
    t_stat = theta / se
    p_value = float(2.0 * stats.t.sf(abs(t_stat), df))
    crit = float(stats.t.ppf(1.0 - ALPHA / 2.0, df))
    return {
        "estimable": True,
        "degenerate_tasks": [],
        "theta": _q(theta),
        "se": _q(se),
        "df": _q(df),
        "t_statistic": _q(t_stat),
        "p_value": _q(p_value),
        "ci95": [_q(theta - crit * se), _q(theta + crit * se)],
    }


def _position(inference: Mapping[str, Any], margin: float = PRACTICAL_MARGIN) -> dict[str, Any]:
    if not inference.get("estimable") or inference.get("ci95") is None:
        return {"zero": None, "margin": None, "margin_value": margin}
    low, high = inference["ci95"]
    theta = float(inference["theta"])
    zero = {
        "theta": _q(theta),
        "contains_zero": bool(low <= 0.0 <= high),
        "above_zero": bool(low > 0.0),
        "below_zero": bool(high < 0.0),
        "interval": [low, high],
    }
    shifted = [_q(low - margin), _q(high - margin)]
    margin_pos = {
        "margin": margin,
        "theta_minus_margin": _q(theta - margin),
        "interval_minus_margin": shifted,
        "above_margin": bool(low > margin),
        "below_margin": bool(high < margin),
        "spans_margin": bool(not (low > margin) and not (high < margin)),
    }
    return {"zero": zero, "margin": margin_pos, "margin_value": margin}


def _contrast(roster: Mapping[str, Any], values: Mapping[tuple[str, int, str], float],
              arm_a: str, arm_b: str, *, role: str) -> dict[str, Any]:
    rows, missing_starts = _task_rows(roster, values, arm_a, arm_b)
    inference = _inference(rows)
    planned_complete = missing_starts == 0
    status = "OK"
    if not planned_complete:
        status = "MISSING_ENDPOINT"
    elif not inference["estimable"]:
        status = "DEGENERATE"
    estimable = bool(planned_complete and inference["estimable"])
    doc = {
        "arms": f"{arm_a}_minus_{arm_b}",
        "role": role,
        "descriptive_only": True,
        "equivalence_claim": False,
        "planned_complete_pair_interpretation": bool(planned_complete),
        "missing_endpoint_starts": int(missing_starts),
        "status": status,
        "estimable": estimable,
        "degenerate_tasks": inference["degenerate_tasks"],
        "theta": inference["theta"] if estimable else None,
        "se": inference["se"] if estimable else None,
        "df": inference["df"] if estimable else None,
        "t_statistic": inference["t_statistic"] if estimable else None,
        "p_value": inference["p_value"] if estimable else None,
        "ci95": inference["ci95"] if estimable else None,
        "position": _position(inference) if estimable else
        {"zero": None, "margin": None, "margin_value": PRACTICAL_MARGIN},
        "n_complete_pairs_total": int(sum(r["n"] for r in rows)),
        # add. 128 (item 6): paired denominators; surviving pairs never support the unconditional comparison.
        "paired_denominators": {"planned_starts": int(len(roster["starts"])),
                                "complete_pairs": int(sum(r["n"] for r in rows)),
                                "missing_pair_starts": int(missing_starts)},
        "unconditional_comparison_supported": bool(planned_complete),
        "tasks": [
            {
                "task": row["task"],
                "n_complete_pairs": row["n"],
                "mean_difference": _q(row["mean"]),
                "sample_variance": _q(row["sample_variance"]),
                "standard_error": _q(row["standard_error"]),
                "degenerate": bool(row["degenerate"]),
                "zero_difference_pairs": int(row["zero_difference_pairs"]),
            }
            for row in rows
        ],
        "complete_pair_descriptive": None,
    }
    if not planned_complete and inference["estimable"]:
        doc["complete_pair_descriptive"] = {
            "interpretation": "descriptive complete pairs only; planned complete-pair interpretation blocked",
            "theta": inference["theta"], "se": inference["se"], "df": inference["df"],
            "ci95": inference["ci95"],
        }
    return doc


def terminal_digest(term: Mapping[str, Any]) -> str:
    payload = json.dumps(term, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(payload.encode()).hexdigest()


def eligible_terminal(term, unit_id, arm, attempt, snapshot_hash):
    if not isinstance(term, dict) or not isinstance(attempt, str) or not attempt:
        return False
    if not isinstance(snapshot_hash, str) or len(snapshot_hash) != 64 or any(
            c not in "0123456789abcdef" for c in snapshot_hash):
        return False
    # b4f_executor -> d3.adapter._ended_on -> accounting.table_ended_on.
    # No FIXR3/EGATE unfundable exit exists for these four policies.
    if term.get("ended_on") not in ("worker_runs", "llm_call_cap"):
        return False
    return (term.get("schema") == "paperb_b4f_arm_terminal/v1"
            and term.get("unit_id") == unit_id and term.get("arm") == arm
            and term.get("campaign_id") == f"b4f:{arm}:{unit_id}"
            and term.get("attempt_id") == attempt
            and term.get("final_snapshot_sha256") == snapshot_hash
            and term.get("endpoint_status") != "MISSING"
            and term.get("cap_stop") is True
            and (term.get("status") == "COMPLETE" or (
                term.get("status") == "STOP"
                and term.get("stop_class") == term.get("ended_on")))
            and not term.get("early_final_error"))


def _sealed_start(start, unit_id, attempt, settlement):
    """The caller supplies the independent durable runner settlement, never audit metadata."""
    if not isinstance(settlement, Mapping) or settlement.get("unit_id") != unit_id:
        return False
    evidence = settlement.get("evidence")
    if not isinstance(evidence, Mapping) or not isinstance(start, Mapping):
        return False
    try:
        return (start.get("campaign_id") == unit_id and start.get("attempt_id") == attempt
                and evidence.get("attempt_id") == attempt
                and evidence.get("audit_start_sha256") == terminal_digest(start))
    except (ValueError, TypeError):
        return False


UNIT_STOP_STATUSES = ("stopped",)
UNIT_STOP_EVIDENCE_KEYS = ("stop_reason", "first_stop_reason", "unit_stop")


def unit_stop_through_settlement(settlement) -> str | None:
    """add. 128 (Science trace r3 items 4 and 7, D14): the cause of a unit-level stop recorded anywhere from
    admission through settlement, including during or after the last audit fit, or None.

    A start whose settlement records a unit stop is never scored, so a stop inside the audit gives the same
    result as one just before it. Isolated arm failures do not set these fields (the runner settles such a
    unit ``interrupted`` with ``invalid_arms``), so valid unaffected arms keep their endpoints: this is not a
    blanket complete-status filter.
    """
    if not isinstance(settlement, Mapping):
        return "no_settlement"
    if settlement.get("status") in UNIT_STOP_STATUSES:
        return f"settlement_status_{settlement.get('status')}"
    evidence = settlement.get("evidence")
    if isinstance(evidence, Mapping):
        for key in UNIT_STOP_EVIDENCE_KEYS:
            value = evidence.get(key)
            if value not in (None, False, ""):
                return str(value) if not isinstance(value, bool) else key
    return None


FINALIZATION_SCHEMA = "b4f_controller_finalization/v1"


def authenticated_finalization(fin, unit_id, attempt, settlement) -> bool:
    """add. 128: the independent controller's finalization of one start (``b4f_controller``): its own
    digest, the unit and attempt, the SHA-256 of the exact settlement document, no unit stop through
    settlement (the last audit fit included), a complete audit and a valid span."""
    if not isinstance(fin, Mapping) or fin.get("schema") != FINALIZATION_SCHEMA:
        return False
    body = {k: v for k, v in fin.items() if k != "finalization_sha256"}
    try:
        if fin.get("finalization_sha256") != hashlib.sha256(_canonical(body)).hexdigest():
            return False
        settlement_sha = hashlib.sha256(_canonical(settlement)).hexdigest()
    except (TypeError, ValueError):
        return False
    return (fin.get("unit_id") == unit_id and fin.get("attempt_id") == attempt
            and fin.get("settlement_sha256") == settlement_sha
            and fin.get("scorable") is True and fin.get("unit_stop") is None
            and fin.get("audit_complete") is True and fin.get("span_valid") is True)


def authenticated_endpoint(doc, unit_id, arm, attempt, *, start=None, settlement=None):
    if not _sealed_start(start, unit_id, attempt, settlement):
        return False
    if unit_stop_through_settlement(settlement) is not None:
        return False
    arms = start.get("arms")
    seals = settlement["evidence"].get("terminal_seals")
    if not isinstance(arms, Mapping) or not isinstance(seals, Mapping):
        return False
    if not isinstance(doc, Mapping) or terminal_digest(doc) != terminal_digest(arms.get(arm)):
        return False
    term = doc.get("search_terminal")
    return (eligible_terminal(term, unit_id, arm, attempt, doc.get("final_snapshot_sha256"))
            and doc.get("search_status") == term["status"]
            and doc.get("cap_stop") is term["cap_stop"]
            and doc.get("search_terminal_sha256") == terminal_digest(term) == seals.get(arm))


def validate_audits(audits: Mapping[str, Any], roster: Mapping[str, Any],
                    task_scales: Mapping[str, Any], *, settlements=None,
                    finalizations=None) -> tuple[dict, dict]:
    """Validate audit records against the roster, endpoint rules and frozen sigma.

    ``finalizations`` (add. 128, inactive until the controller path is activated): when supplied, every
    scored start also needs the controller's authenticated finalization of its exact settlement."""
    try:
        roster_report = R.check_roster(roster)
    except R.RosterError as exc:
        raise B4FAnalysisError(str(exc)) from exc
    if isinstance(task_scales, Mapping) and "sigma_node" in task_scales:
        sigma_raw = task_scales["sigma_node"]
    else:
        sigma_raw = task_scales
    if not isinstance(sigma_raw, Mapping) or set(sigma_raw) != set(TASKS):
        raise B4FAnalysisError("task_scales must provide sigma_node for the seven primary tasks")
    sigma = {}
    for task in TASKS:
        value = sigma_raw[task]
        if not _finite(value) or float(value) <= 0:
            raise B4FAnalysisError(f"{task}: frozen sigma_node must be positive and finite")
        sigma[task] = float(value)
    if not isinstance(audits, Mapping) or audits.get("schema") != AUDITS_SCHEMA:
        raise B4FAnalysisError(f"audits schema must be {AUDITS_SCHEMA!r}")
    starts = audits.get("starts")
    if not isinstance(starts, list) or len(starts) != len(roster["starts"]):
        raise B4FAnalysisError("audits must contain one record for every roster start")
    roster_by_id = {row["campaign_id"]: row for row in roster["starts"]}
    seen: set[str] = set()
    values: dict[tuple[str, int, str], float] = {}
    raw_values: dict[tuple[str, int, str], float] = {}
    missing: list[dict[str, Any]] = []
    cap_stops_by_arm = {arm: 0 for arm in ARMS}
    traces_report: dict[str, Any] = {}
    for rec in starts:
        if not isinstance(rec, Mapping):
            raise B4FAnalysisError("audit start record must be an object")
        cid = rec.get("campaign_id")
        if cid not in roster_by_id or cid in seen:
            raise B4FAnalysisError(f"audit start {cid!r} is unknown or duplicated")
        seen.add(cid)
        row = roster_by_id[cid]
        task = rec.get("task")
        seed = rec.get("start_seed")
        if task != row["task"] or seed != row["start_seed"]:
            raise B4FAnalysisError(f"audit start {cid}: task/start_seed differ from roster")
        if "audit_seeds" in rec and list(rec["audit_seeds"]) != list(row["audit_seeds"]):
            raise B4FAnalysisError(f"audit start {cid}: audit_seeds differ from roster")
        arms = rec.get("arms")
        if not isinstance(arms, Mapping) or set(arms) != set(ARMS):
            raise B4FAnalysisError(f"audit start {cid}: arms must contain exactly K, P, L, X")
        settlement = settlements.get(cid) if isinstance(settlements, Mapping) else None
        unit_stop = (unit_stop_through_settlement(settlement)
                     if _sealed_start(rec, cid, rec.get("attempt_id"), settlement) else None)
        finalized = True
        if finalizations is not None:
            fin = finalizations.get(cid) if isinstance(finalizations, Mapping) else None
            finalized = authenticated_finalization(fin, cid, rec.get("attempt_id"), settlement)
        for arm in ARMS:
            arm_doc = arms[arm]
            if not isinstance(arm_doc, Mapping):
                raise B4FAnalysisError(f"audit start {cid} arm {arm}: record must be an object")
            status = arm_doc.get("status")
            gains = arm_doc.get("audit_raw_gains")
            valid = (
                status == "COMPLETE"
                and finalized
                and authenticated_endpoint(arm_doc, cid, arm, rec.get("attempt_id"),
                                           start=rec, settlement=settlement)
                and isinstance(gains, list)
                and len(gains) == R.AUDIT_K
                and all(_finite(g) for g in gains)
            )
            if not valid:
                if unit_stop is not None:
                    cause = f"unit_stop: {unit_stop}"
                elif not finalized and status == "COMPLETE":
                    cause = "no_authenticated_finalization"
                else:
                    cause = (arm_doc.get("failure") or arm_doc.get("missing_reason")
                             or "invalid_or_missing_endpoint")
                missing.append({
                    "campaign_id": cid, "task": task, "start_seed": int(seed),
                    "arm": arm, "status": status, "cause": cause,
                    "scope": arm_doc.get("missing_scope") or ("unit" if unit_stop is not None else "arm"),
                })
                continue
            if arm_doc.get("cap_stop") is True:
                cap_stops_by_arm[arm] += 1
            raw_mean = math.fsum(float(g) for g in gains) / R.AUDIT_K
            raw_values[(task, int(seed), arm)] = raw_mean
            values[(task, int(seed), arm)] = raw_mean / sigma[task]
        # Optional first-disagreement traces for K vs P.
        if ("traces" in rec and _sealed_start(rec, cid, rec.get("attempt_id"), settlement)
                and unit_stop is None and finalized):
            traces = rec["traces"]
            if not isinstance(traces, Mapping) or "K" not in traces or "P" not in traces:
                raise B4FAnalysisError(f"audit start {cid}: traces must include K and P")
            traces_report[cid] = first_actionable_disagreement(traces["K"], traces["P"])
    missing_by_arm = {arm: sum(1 for m in missing if m["arm"] == arm) for arm in ARMS}
    missing_by_task = {task: sum(1 for m in missing if m["task"] == task) for task in TASKS}
    # add. 128 (Science trace r3 item 6): arm-specific failures by cause and scope.
    by_arm_cause: dict[str, dict[str, int]] = {arm: {} for arm in ARMS}
    by_scope: dict[str, int] = {}
    for m in missing:
        by_arm_cause[m["arm"]][m["cause"]] = by_arm_cause[m["arm"]].get(m["cause"], 0) + 1
        by_scope[m["scope"]] = by_scope.get(m["scope"], 0) + 1
    missingness = {
        "total_missing_endpoints": len(missing),
        "by_arm": missing_by_arm,
        "by_arm_cause": by_arm_cause,
        "by_scope": by_scope,
        "by_task": missing_by_task,
        "records": missing,
        "primary_missing": bool(missing_by_arm["K"] or missing_by_arm["P"]),
        "cap_stops_by_arm": cap_stops_by_arm,
        "no_replacement_or_retry": True,
    }
    return values, {"raw": raw_values, "sigma_node": sigma, "missingness": missingness,
                    "traces": traces_report, "roster_report": roster_report}


def _arm_summary(roster: Mapping[str, Any], raw_map: Mapping[tuple[str, int, str], float],
                 values: Mapping[tuple[str, int, str], float],
                 sigma: Mapping[str, float]) -> dict[str, Any]:
    out = {}
    for arm in ARMS:
        per_task = []
        complete_tasks = 0
        task_means = []
        for task in TASKS:
            rows = [row for row in roster["starts"] if row["task"] == task]
            vals = [values[(task, int(row["start_seed"]), arm)] for row in rows
                    if (task, int(row["start_seed"]), arm) in values]
            raws = [raw_map[(task, int(row["start_seed"]), arm)] for row in rows
                    if (task, int(row["start_seed"]), arm) in raw_map]
            complete = len(vals) == len(rows)
            if complete and rows:
                complete_tasks += 1
                mean_norm = math.fsum(vals) / len(vals)
                task_means.append(mean_norm)
            else:
                mean_norm = None
            per_task.append({
                "task": task, "n_valid": len(vals), "n_planned": len(rows),
                "complete": bool(complete),
                "mean_raw": _q(math.fsum(raws) / len(raws)) if raws else None,
                "mean_normalized": _q(mean_norm),
            })
        out[arm] = {
            "name": R.ARM_NAMES[arm],
            "complete_all_tasks": complete_tasks == N_TASKS,
            "equal_task_mean_normalized": _q(math.fsum(task_means) / N_TASKS)
            if complete_tasks == N_TASKS else None,
            "tasks": per_task,
        }
    return out


def analyze(audits: Mapping[str, Any], roster: Mapping[str, Any],
            scoring_config: Mapping[str, Any], task_scales: Mapping[str, Any], *, settlements=None,
            finalizations=None) -> dict[str, Any]:
    """Run the frozen descriptive §4F analysis and return the report document."""
    try:
        scoring = R.check_scoring_rules(scoring_config)
    except R.RosterError as exc:
        raise B4FAnalysisError(str(exc)) from exc
    values, meta = validate_audits(audits, roster, task_scales, settlements=settlements,
                                   finalizations=finalizations)
    raw_map = meta["raw"]
    sigma = meta["sigma_node"]
    missingness = meta["missingness"]
    primary = _contrast(roster, values, *PRIMARY, role="primary")
    primary["predicted_direction"] = "K > P"
    refusal_flags = {
        "primary_missing": bool(missingness["primary_missing"]),
        "primary_degenerate": primary["status"] == "DEGENERATE",
        "reference_missing": any(
            _contrast(roster, values, a, b, role="reference")["missing_endpoint_starts"] > 0
            for a, b in REFERENCE_CONTRASTS),
    }
    status = "OK"
    if missingness["primary_missing"]:
        status = "MISSING_PRIMARY"
    elif primary["status"] == "DEGENERATE":
        status = "DEGENERATE_PRIMARY"
    references = {}
    for a, b in REFERENCE_CONTRASTS:
        doc = _contrast(roster, values, a, b, role="reference")
        references[f"{a}-{b}"] = doc
    return {
        "schema": SCHEMA,
        "roster_sha256": meta["roster_report"]["roster_sha256"],
        "n": meta["roster_report"]["n"],
        "starts_per_task": meta["roster_report"]["starts_per_task"],
        "audit_k": R.AUDIT_K,
        "arms": list(ARMS),
        "descriptive_only": True,
        "confirmatory_claim": False,
        "equivalence_claim": False,
        "status": status,
        "scoring": scoring,
        "task_sigma_node": {task: sigma[task] for task in TASKS},
        "primary_contrast": primary,
        "reference_contrasts": references,
        "arm_summaries": _arm_summary(roster, raw_map, values, sigma),
        "missingness": missingness,
        "flags": refusal_flags,
        "first_actionable_disagreements": meta["traces"] if meta["traces"] else {
            "available": False, "reason": "no_traces_supplied"},
        "costs": audits.get("costs") if isinstance(audits.get("costs"), Mapping) else None,
    }


def _action_key(action: Any) -> str:
    if isinstance(action, str):
        return action
    if isinstance(action, Mapping):
        return "|".join(f"{k}={action[k]}" for k in sorted(action))
    return repr(action)


def first_actionable_disagreement(trace_a: Any, trace_b: Any) -> dict[str, Any]:
    """First actionable disagreement on matched pre-action histories.

    Each trace is a list of step objects with at least
    ``pre_action_history_sha256``, ``proposal_sha256``, ``remaining`` (budgets),
    and ``action``.  Steps are compared only while histories, proposals and
    remaining budgets match; a proposal difference is reported separately and
    a missing/mismatched prefix or unequal length is an unavailable prefix.
    """
    if not isinstance(trace_a, list) or not isinstance(trace_b, list):
        raise B4FAnalysisError("traces must be lists of step objects")
    common = min(len(trace_a), len(trace_b))
    for index in range(common):
        a = trace_a[index]
        b = trace_b[index]
        if not isinstance(a, Mapping) or not isinstance(b, Mapping):
            raise B4FAnalysisError(f"step {index} must be an object")
        hist_a = a.get("pre_action_history_sha256")
        hist_b = b.get("pre_action_history_sha256")
        if not isinstance(hist_a, str) or not hist_a or not isinstance(hist_b, str) or not hist_b:
            return {"found": False, "reason": "unavailable_prefix", "step": index,
                    "compared_steps": index}
        if hist_a != hist_b:
            return {"found": False, "reason": "unavailable_prefix", "step": index,
                    "detail": "pre_action_history_mismatch", "compared_steps": index}
        if a.get("remaining") != b.get("remaining"):
            return {"found": False, "reason": "unavailable_prefix", "step": index,
                    "detail": "remaining_budget_mismatch", "compared_steps": index}
        prop_a = a.get("proposal_sha256")
        prop_b = b.get("proposal_sha256")
        if not isinstance(prop_a, str) or not prop_a or not isinstance(prop_b, str) or not prop_b:
            return {"found": False, "reason": "unavailable_prefix", "step": index,
                    "detail": "proposal_unavailable", "compared_steps": index}
        if prop_a != prop_b:
            return {"found": False, "reason": "proposal_divergence", "step": index,
                    "proposal_a": prop_a, "proposal_b": prop_b,
                    "pre_action_history_sha256": hist_a, "compared_steps": index}
        action_a = a.get("action")
        action_b = b.get("action")
        if action_a is None or action_b is None:
            return {"found": False, "reason": "unavailable_prefix", "step": index,
                    "detail": "action_unavailable", "compared_steps": index}
        if _action_key(action_a) != _action_key(action_b):
            return {
                "found": True,
                "step": index,
                "pre_action_history_sha256": hist_a,
                "proposal_sha256": prop_a,
                "remaining": a.get("remaining"),
                "action_a": action_a,
                "action_b": action_b,
                "compared_steps": index,
            }
    if len(trace_a) != len(trace_b):
        return {"found": False, "reason": "unavailable_prefix", "step": common,
                "detail": "trace_length_mismatch", "lengths": [len(trace_a), len(trace_b)],
                "compared_steps": common}
    return {"found": False, "reason": "no_disagreement", "step": None,
            "compared_steps": common}
