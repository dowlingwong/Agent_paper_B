"""Blinded §4A variance-pilot summary (local/20261216-12, repaired by local/20261216-17).

Input: the audit records written by ``a4_audit_runner`` AND the 56-start roster.
Every one of the 112 assigned arms is reconciled against the roster, the sealed start
configuration and its ten exact audit seeds; an absent start/campaign, a failed audit,
a seed or start-configuration mismatch is missing with its cause.  Only centred
quantities are emitted: pairwise variance s^2 = sum_{i<j}(d_i-d_j)^2 / (n(n-1)),
centred residual sum_j(d_i-d_j)/n, equal-task RMS, Satterthwaite df, upper planning SD,
balanced N under the frozen rule, missingness by task/arm/cause and blinded sensitivity
(largest/smallest task variance, leave-one-task-out and leave-one-start-out planning SD
ranges and extremal task).  No uncentred value, sign, interval, arm value or single
difference is stored or printed.  Any missing, degenerate or unreliable variance issues
no N and no planning SD and says why.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
from pathlib import Path
from typing import Any, Mapping

from scipy import stats

from r1.c3 import a4_seed_roster as RS
from r1.c3.a4_audit_runner import SCHEMA as AUDIT_RUN_SCHEMA, K
from r1.c3.a4_reduced_x_fit import PRIMARY_TASKS

SCHEMA = "paperb_a4_blinded_variance/v2"
TASKS = tuple(PRIMARY_TASKS)
N_TASKS = len(TASKS)
PLANNING_MARGIN = 0.20
TARGET_POWER = 0.80
MIN_STARTS_PER_TASK = 16
ALPHA = 0.05
UPPER_CHI2_QUANTILE = 0.10
_HEX64 = re.compile(r"[0-9a-f]{64}")
MISSINGNESS_CODES = frozenset({
    "start_audit_absent",
    "start_audit_failed",
    "start_audit_seeds_mismatch",
    "missing_start_audit_seeds",
    "start_audit_config_invalid",
    "campaign_absent",
    "missing_audit_seeds",
    "audit_seeds_mismatch",
    "missing_start_config_digest",
    "invalid_start_config_digest",
    "missing_final_config_digest",
    "invalid_final_config_digest",
    "start_config_mismatch",
    "audit_runs_incomplete",
    "missing_Y",
    "invalid_Y",
    "invalid_y_raw",
    "missing_sigma",
    "invalid_sigma",
    "campaign_failed",
    "campaign_missing",
    "campaign_budget_stop",
    "campaign_stopped",
    "campaign_failed_AuditStop",
    "campaign_failed_AuditBudgetStop",
    "campaign_failed_AuditRunError",
    "campaign_other",
    "other",
})


class VarianceSummaryError(ValueError):
    """An audit input or variance state that cannot yield a blinded summary."""


def _strict_json(raw: bytes, what: str):
    def pairs(items):
        out = {}
        for key, value in items:
            if key in out:
                raise VarianceSummaryError(f"{what}: duplicate JSON key {key!r}")
            out[key] = value
        return out

    def constant(value):
        raise VarianceSummaryError(f"{what}: non-finite JSON constant {value}")

    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=constant)
    except (UnicodeDecodeError, ValueError) as exc:
        raise VarianceSummaryError(f"{what}: invalid strict JSON") from exc


def _canonical(obj: Any) -> bytes:
    return (json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def _is_finite(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def _q(value: float) -> float:
    return round(float(value), 8)


def load_audits(path: Path | str) -> dict:
    path = Path(path)
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise VarianceSummaryError(f"audits unavailable: {path}: {exc}") from exc
    doc = _strict_json(raw, "audits")
    if not isinstance(doc, Mapping):
        raise VarianceSummaryError("audits must be a JSON object")
    return dict(doc)


def _valid_digest(value: Any) -> bool:
    return isinstance(value, str) and bool(_HEX64.fullmatch(value))


def _public_code(code: Any) -> str:
    return code if isinstance(code, str) and code in MISSINGNESS_CODES else "other"


def _failure_code(rec: Mapping[str, Any]) -> str:
    """Map a non-COMPLETE campaign record to a closed public missingness code."""
    status = rec.get("status")
    if status == "FAILED":
        err = rec.get("error")
        klass = ""
        if isinstance(err, str):
            klass = err.split(":", 1)[0].strip() if ":" in err else err.strip()
        code = f"campaign_failed_{klass}" if klass else "campaign_failed"
        return _public_code(code if code in MISSINGNESS_CODES else "campaign_other")
    if status == "MISSING":
        return "campaign_missing"
    if status == "BUDGET_STOP":
        return "campaign_budget_stop"
    if status == "STOP":
        return "campaign_stopped"
    return "other"


def _verify_arm(rec: Mapping[str, Any], seeds: list[int],
                start_config_sha: str) -> tuple[str | None, float | None]:
    """Return (missing_code, Y) for one assigned arm; refuse divergent audits.

    A COMPLETE arm is verified only when audit_seeds are present and equal, the start
    and final configuration digests are present and valid, the ten audited differences
    are complete, and Y equals their centred value divided by the fixed task sigma.
    """
    if rec.get("status") != "COMPLETE":
        return _failure_code(rec), None
    if "audit_seeds" not in rec or rec.get("audit_seeds") is None:
        return "missing_audit_seeds", None
    if not isinstance(rec.get("audit_seeds"), list) or list(rec["audit_seeds"]) != seeds:
        return "audit_seeds_mismatch", None
    start_digest = rec.get("start_config_sha256")
    if start_digest is None:
        return "missing_start_config_digest", None
    if not _valid_digest(start_digest):
        return "invalid_start_config_digest", None
    if start_digest != start_config_sha:
        return "start_config_mismatch", None
    final_digest = rec.get("final_config_sha256")
    if final_digest is None:
        return "missing_final_config_digest", None
    if not _valid_digest(final_digest):
        return "invalid_final_config_digest", None
    runs = rec.get("runs")
    if not isinstance(runs, list) or len(runs) != len(seeds):
        return "audit_runs_incomplete", None
    by_seed: dict[int, float] = {}
    for run in runs:
        if not isinstance(run, Mapping) or not _is_finite(run.get("delta")):
            return "audit_runs_incomplete", None
        seed = run.get("seed")
        if type(seed) is not int or seed in by_seed:
            return "audit_runs_incomplete", None
        delta = float(run["delta"])
        fin, st = run.get("final"), run.get("start")
        if isinstance(fin, Mapping) and isinstance(st, Mapping) \
                and _is_finite(fin.get("metric")) and _is_finite(st.get("metric")):
            implied = float(fin["metric"]) - float(st["metric"])
            if not math.isclose(implied, delta, rel_tol=1e-9, abs_tol=1e-12):
                raise VarianceSummaryError(
                    "divergent audit: run delta differs from its final and start metrics")
        by_seed[seed] = delta
    if set(by_seed) != set(seeds):
        return "audit_runs_incomplete", None
    if not _is_finite(rec.get("Y")):
        return "missing_Y", None
    sigma = rec.get("sigma_node")
    if sigma is None:
        return "missing_sigma", None
    if not _is_finite(sigma) or float(sigma) <= 0:
        return "invalid_sigma", None
    y_raw = math.fsum(by_seed[s] for s in seeds) / len(seeds)
    expected_y = y_raw / float(sigma)
    if rec.get("y_raw") is not None:
        if not _is_finite(rec.get("y_raw")):
            return "invalid_y_raw", None
        if not math.isclose(float(rec["y_raw"]), y_raw, rel_tol=1e-9, abs_tol=1e-12):
            raise VarianceSummaryError(
                "divergent audit: y_raw differs from the value recomputed from its audited differences")
    if not math.isclose(float(rec["Y"]), expected_y, rel_tol=1e-9, abs_tol=1e-12):
        raise VarianceSummaryError(
            "divergent audit: Y differs from the value recomputed from its ten audited "
            "differences and the fixed task sigma")
    return None, float(rec["Y"])


def _pairwise(values: list[float]) -> tuple[float, float, list[float], int]:
    n = len(values)
    if n < 2:
        residuals = [0.0] if n == 1 else []
        return float("nan"), float("nan"), residuals, max(n - 1, 0)
    residuals = [math.fsum(values[i] - values[j] for j in range(n)) / n for i in range(n)]
    ss = math.fsum((values[i] - values[j]) ** 2 for i in range(n) for j in range(i + 1, n))
    variance = ss / (n * (n - 1))
    return variance, ss, residuals, n - 1


def _paired_differences(audits: Mapping[str, Any], roster: Mapping[str, Any]) -> dict:
    if not isinstance(audits, Mapping) or audits.get("schema") != AUDIT_RUN_SCHEMA:
        raise VarianceSummaryError(f"audit schema must be {AUDIT_RUN_SCHEMA!r}")
    campaigns = audits.get("campaigns")
    if not isinstance(campaigns, list) or not campaigns:
        raise VarianceSummaryError("audits have no campaigns")
    grouped: dict[tuple[str, int], dict[str, Mapping[str, Any]]] = {}
    for rec in campaigns:
        if not isinstance(rec, Mapping):
            raise VarianceSummaryError("audit campaign row is not an object")
        task = rec.get("node", rec.get("task"))
        if task not in TASKS:
            raise VarianceSummaryError(f"audit campaign has an unknown task {task!r}")
        arm = rec.get("arm")
        if arm not in ("F", "X"):
            raise VarianceSummaryError(f"audit campaign arm must be F or X, got {arm!r}")
        seed = rec.get("start_seed")
        if type(seed) is not int or seed <= 0:
            raise VarianceSummaryError("audit campaign start_seed must be a positive integer")
        key = (str(task), int(seed))
        slot = grouped.setdefault(key, {})
        if arm in slot:
            raise VarianceSummaryError(f"duplicate audit campaign for {task} start {seed} arm {arm}")
        slot[arm] = rec
    starts_by_key = {}
    for start in audits.get("starts") or []:
        if not isinstance(start, Mapping):
            raise VarianceSummaryError("audit start row is not an object")
        key = (start.get("node"), start.get("start_seed"))
        if key in starts_by_key:
            raise VarianceSummaryError(f"duplicate start audit record {key}")
        starts_by_key[key] = start

    RS.check_roster(roster)
    expected: dict[tuple[tuple[str, int], str], dict[str, Any]] = {}
    for start in roster["starts"]:
        key = (str(start["task"]), int(start["start_seed"]))
        for arm in start["arm_order"]:
            expected[(key, str(arm))] = {
                "campaign_id": start["campaign_id"], "task": key[0], "start_seed": key[1],
                "arm": str(arm), "audit_seeds": [int(s) for s in start["audit_seeds"]],
            }
    for (task, seed), arms in grouped.items():
        for arm, rec in arms.items():
            key = ((task, seed), arm)
            if key not in expected:
                raise VarianceSummaryError(f"audit campaign {task}/{seed}/{arm} is not assigned by the roster")
            cid = rec.get("campaign_id")
            if cid is not None and cid != expected[key]["campaign_id"]:
                raise VarianceSummaryError(f"audit campaign {task}/{seed}/{arm} names a different campaign id")

    support: dict[str, int] = {task: 0 for task in TASKS}
    failures: dict[str, int] = {task: 0 for task in TASKS}
    missing_by: dict[str, dict[str, dict[str, int]]] = {}
    missing_arm_count = 0
    valid_arm_count = 0
    valid_arms: dict[tuple[str, int, str], float] = {}
    sigma_by_task: dict[str, float] = {}

    def add_missing(task: str, arm: str, cause: str) -> None:
        nonlocal missing_arm_count
        missing_arm_count += 1
        failures[task] += 1
        code = _public_code(cause)
        missing_by.setdefault(task, {}).setdefault(arm, {})
        missing_by[task][arm][code] = missing_by[task][arm].get(code, 0) + 1

    for key, meta in expected.items():
        task, seed, arm = key[0][0], key[0][1], key[1]
        start_rec = starts_by_key.get((task, seed))
        if start_rec is None:
            add_missing(task, arm, "start_audit_absent")
            continue
        if start_rec.get("status") != "COMPLETE":
            add_missing(task, arm, "start_audit_failed")
            continue
        if "audit_seeds" not in start_rec or start_rec.get("audit_seeds") is None:
            add_missing(task, arm, "missing_start_audit_seeds")
            continue
        if not isinstance(start_rec.get("audit_seeds"), list) or \
                list(start_rec["audit_seeds"]) != meta["audit_seeds"]:
            add_missing(task, arm, "start_audit_seeds_mismatch")
            continue
        start_config_sha = start_rec.get("config_sha256")
        if not _valid_digest(start_config_sha):
            add_missing(task, arm, "start_audit_config_invalid")
            continue
        rec = grouped.get((task, seed), {}).get(arm)
        if rec is None:
            add_missing(task, arm, "campaign_absent")
            continue
        cause, y_value = _verify_arm(rec, meta["audit_seeds"], start_config_sha)
        if cause is not None:
            add_missing(task, arm, cause)
            continue
        sigma = float(rec["sigma_node"])
        previous_sigma = sigma_by_task.setdefault(task, sigma)
        if previous_sigma != sigma:
            raise VarianceSummaryError(
                f"divergent audit: task sigma differs across audit records for {task}")
        valid_arms[(task, seed, arm)] = float(y_value)
        valid_arm_count += 1

    diffs: dict[str, list[float]] = {task: [] for task in TASKS}
    seeded_pairs: dict[str, list[tuple[int, float]]] = {task: [] for task in TASKS}
    for start in roster["starts"]:
        task, seed = str(start["task"]), int(start["start_seed"])
        if (task, seed, "F") in valid_arms and (task, seed, "X") in valid_arms:
            d = valid_arms[(task, seed, "F")] - valid_arms[(task, seed, "X")]
            diffs[task].append(d)
            seeded_pairs[task].append((seed, d))
            support[task] += 1
    if valid_arm_count + missing_arm_count != len(expected):
        raise VarianceSummaryError("internal arm reconciliation failed")
    return {
        "diffs": diffs, "support": support, "failures": failures,
        "missing_by": missing_by, "missing_arm_count": missing_arm_count,
        "valid_arm_count": valid_arm_count, "assigned_arm_count": len(expected),
        "seeded_pairs": seeded_pairs,
    }


def _noncentral_t_power(n_per_task: int, sd: float, delta: float = PLANNING_MARGIN,
                        alpha: float = ALPHA) -> float:
    n_total = N_TASKS * n_per_task
    df = n_per_task - 1
    crit = float(stats.t.ppf(1.0 - alpha / 2.0, df))
    nc = float(delta) * math.sqrt(n_total) / float(sd)
    return float(stats.nct.sf(crit, df, nc) + stats.nct.cdf(-crit, df, nc))


def _planning_starts(sd: float, *, margin: float = PLANNING_MARGIN,
                     target_power: float = TARGET_POWER,
                     min_per_task: int = MIN_STARTS_PER_TASK) -> tuple[int, int, float]:
    if not math.isfinite(sd) or sd <= 0:
        raise VarianceSummaryError("upper planning SD must be positive and finite")
    n = int(min_per_task)
    while True:
        power = _noncentral_t_power(n, sd, delta=margin)
        if power >= target_power:
            return n, N_TASKS * n, power
        n += 1
        if n > 10_000_000:
            raise VarianceSummaryError("planning N search exceeded its safety bound")


def _upper_planning_sd(task_variances: list[float], dfs: list[int]) -> tuple[float, float, float]:
    if len(task_variances) != N_TASKS or any(not math.isfinite(v) or v <= 0 for v in task_variances):
        raise VarianceSummaryError("all seven task variances must be positive and finite")
    if any(d <= 0 for d in dfs):
        raise VarianceSummaryError("positive df required for every task")
    pooled_variance = math.fsum(task_variances) / N_TASKS
    num = math.fsum(task_variances) ** 2
    den = math.fsum((v * v) / d for v, d in zip(task_variances, dfs))
    if den <= 0:
        raise VarianceSummaryError("invalid Satterthwaite denominator")
    df_eff = num / den
    if not math.isfinite(df_eff) or df_eff <= 0:
        raise VarianceSummaryError("invalid Satterthwaite effective df")
    lower_chi2 = float(stats.chi2.ppf(UPPER_CHI2_QUANTILE, df_eff))
    if not math.isfinite(lower_chi2) or lower_chi2 <= 0:
        raise VarianceSummaryError("invalid lower chi-square quantile")
    upper_variance = pooled_variance * df_eff / lower_chi2
    return math.sqrt(pooled_variance), math.sqrt(upper_variance), df_eff


def _upper_sd_for(vs: list[float], ds: list[int]) -> float:
    if len(vs) == 0 or any(v <= 0 or not math.isfinite(v) for v in vs) or any(d <= 0 for d in ds):
        raise VarianceSummaryError("leave-out variance not estimable")
    pv = math.fsum(vs) / len(vs)
    num = math.fsum(vs) ** 2
    den = math.fsum((v * v) / d for v, d in zip(vs, ds))
    if den <= 0:
        raise VarianceSummaryError("leave-out Satterthwaite denominator is invalid")
    dfe = num / den
    if not math.isfinite(dfe) or dfe <= 0:
        raise VarianceSummaryError("leave-out Satterthwaite df is invalid")
    chi = float(stats.chi2.ppf(UPPER_CHI2_QUANTILE, dfe))
    if not math.isfinite(chi) or chi <= 0:
        raise VarianceSummaryError("leave-out chi-square quantile is invalid")
    value = math.sqrt(pv * dfe / chi)
    if not math.isfinite(value):
        raise VarianceSummaryError("leave-out planning SD is non-finite")
    return value


def _sensitivity_sections(task_vars: list[float], task_dfs: list[int],
                          seeded: Mapping[str, list[tuple[int, float]]]) -> tuple[dict | None, str | None]:
    """Return (sensitivity, unreliable_reason).  Never skip an unestimable deletion."""
    largest_i = max(range(N_TASKS), key=lambda i: float(task_vars[i]))
    smallest_i = min(range(N_TASKS), key=lambda i: float(task_vars[i]))
    vals: dict[str, float] = {}
    for i, task in enumerate(TASKS):
        vs = [float(task_vars[j]) for j in range(N_TASKS) if j != i]
        ds = [task_dfs[j] for j in range(N_TASKS) if j != i]
        try:
            vals[task] = _upper_sd_for(vs, ds)
        except VarianceSummaryError as exc:
            return None, f"leave-one-task-out not estimable ({task}): {exc}"
    lo_task = min(vals, key=vals.get)
    hi_task = max(vals, key=vals.get)
    start_vals: dict[tuple[str, int], tuple[float, str]] = {}
    for task_i, task in enumerate(TASKS):
        pairs = list(seeded[task])
        if len(pairs) < 2:
            return None, f"leave-one-start-out not computable for {task}: fewer than two pairs"
        for idx, (_seed, _val) in enumerate(pairs):
            remaining = [v for j, (_s, v) in enumerate(pairs) if j != idx]
            var_rem, _ss, _res, df_rem = _pairwise(remaining)
            if len(remaining) < 2 or not math.isfinite(var_rem) or var_rem <= 0 or df_rem <= 0:
                return None, (
                    f"leave-one-start-out leaves a zero or non-finite variance in {task} "
                    "or cannot be computed")
            vs = [float(task_vars[j]) if j != task_i else float(var_rem) for j in range(N_TASKS)]
            ds = [task_dfs[j] if j != task_i else int(df_rem) for j in range(N_TASKS)]
            try:
                value = _upper_sd_for(vs, ds)
            except VarianceSummaryError as exc:
                return None, f"leave-one-start-out not estimable in {task}: {exc}"
            start_vals[(task, idx)] = (value, task)
    k_min = min(start_vals, key=lambda k: start_vals[k][0])
    k_max = max(start_vals, key=lambda k: start_vals[k][0])
    sensitivity = {
        "largest_task_variance": {"task": TASKS[largest_i], "variance": _q(task_vars[largest_i])},
        "smallest_task_variance": {"task": TASKS[smallest_i], "variance": _q(task_vars[smallest_i])},
        "leave_one_task_out_planning_sd": {
            "range": [_q(vals[lo_task]), _q(vals[hi_task])],
            "min_task": lo_task, "max_task": hi_task,
            "estimable_tasks": len(vals), "total_tasks": N_TASKS,
        },
        "leave_one_start_out_planning_sd": {
            "range": [_q(start_vals[k_min][0]), _q(start_vals[k_max][0])],
            "min_task": start_vals[k_min][1], "max_task": start_vals[k_max][1],
            "estimable_leaves": len(start_vals),
        },
    }
    return sensitivity, None


def summarize_audits(audits: Mapping[str, Any], roster: Mapping[str, Any] | None) -> dict:
    """Return the blinded variance summary; never include uncentred/arm values."""
    if roster is None:
        raise VarianceSummaryError("the roster is required; a summary without it is refused")
    data = _paired_differences(audits, roster)
    diffs = data["diffs"]
    support = data["support"]
    failures = data["failures"]
    missing_by = data["missing_by"]
    missing_arm_count = data["missing_arm_count"]
    valid_arm_count = data["valid_arm_count"]
    assigned_arm_count = data["assigned_arm_count"]
    seeded = data["seeded_pairs"]
    task_rows: list[dict[str, Any]] = []
    task_vars: list[float | None] = []
    task_dfs: list[int] = []
    degenerate = False
    for task in TASKS:
        values = diffs[task]
        n = len(values)
        variance, ss, residuals, df = _pairwise(values)
        largest = max((abs(r) for r in residuals), default=None)
        if n < 2 or not math.isfinite(variance) or variance <= 0:
            degenerate = True
            variance = None
        task_vars.append(variance)
        task_dfs.append(df)
        row = {
            "task": task,
            "sample_variance": None if variance is None else _q(variance),
            "df": int(df),
            "largest_abs_centred_residual": None if largest is None else _q(largest),
            "support_count": int(support[task]),
            "failure_count": int(failures[task]),
        }
        task_rows.append(row)

    reliable = all(v is not None and v > 0 for v in task_vars) and all(d > 0 for d in task_dfs)
    complete_pairs = int(sum(support.values()))
    if missing_arm_count > 0:
        status = "MISSING"
        reason = "one or more assigned arms are absent or unusable; no N or planning SD issued"
    elif degenerate or not reliable:
        status = "DEGENERATE"
        reason = "a task has fewer than two complete pairs or zero/non-finite variance; no N or planning SD issued"
    elif (assigned_arm_count != 112 or valid_arm_count != 112 or complete_pairs != 56
          or any(support[task] != 8 for task in TASKS)):
        status = "INCOMPLETE"
        reason = "sizing requires 112 verified arms and 56 complete pairs, eight per task; no N or planning SD issued"
    else:
        status = "OK"
        reason = "all seven tasks have positive reliable variance"
    sensitivity = None
    if status == "OK":
        sensitivity, unreliable = _sensitivity_sections(
            [float(v) for v in task_vars], task_dfs, seeded)
        if unreliable is not None:
            status = "UNRELIABLE_VARIANCE"
            reason = f"{unreliable}; no N, planning SD or sensitivity number issued"
    summary: dict[str, Any] = {
        "schema": SCHEMA,
        "k": K,
        "status": status,
        "status_reason": reason,
        "tasks": task_rows,
        "support_count": complete_pairs,
        "complete_pair_count": complete_pairs,
        "failure_count": int(sum(failures.values())),
        "largest_abs_centred_residual": _q(max(
            (row["largest_abs_centred_residual"] for row in task_rows
             if row["largest_abs_centred_residual"] is not None), default=0.0)),
        "planning_margin": float(PLANNING_MARGIN),
        "planning_target_power": float(TARGET_POWER),
        "min_starts_per_task": int(MIN_STARTS_PER_TASK),
        "pooled_rms_sd": None,
        "pooled_df": int(sum(task_dfs)),
        "satterthwaite_df": None,
        "upper_90_variance_allowance": None,
        "upper_planning_sd": None,
    }
    summary["assigned_arm_count"] = int(assigned_arm_count)
    summary["valid_arm_count"] = int(valid_arm_count)
    summary["missing_arm_count"] = int(missing_arm_count)
    nested_missing = {t: {a: dict(sorted(c.items())) for a, c in sorted(v.items())}
                      for t, v in sorted(missing_by.items())}
    summary["missingness"] = {
        "by_task_arm_cause": nested_missing,
        "by_task": {t: int(failures[t]) for t in TASKS if failures[t]},
        "total_missing_arms": int(missing_arm_count),
    }
    summary["missing_by_task_arm_cause"] = nested_missing
    if status == "OK":
        rms, upper_sd, df_eff = _upper_planning_sd([float(v) for v in task_vars], task_dfs)
        pooled_variance = math.fsum(float(v) for v in task_vars) / N_TASKS
        lower_chi2 = float(stats.chi2.ppf(UPPER_CHI2_QUANTILE, df_eff))
        upper_variance = pooled_variance * df_eff / lower_chi2
        n_per_task, starts_total, power_at_n = _planning_starts(upper_sd)
        summary.update({
            "pooled_rms_sd": _q(rms),
            "satterthwaite_df": _q(df_eff),
            "upper_90_variance_allowance": _q(upper_variance),
            "upper_planning_sd": _q(upper_sd),
            "starts_per_task": int(n_per_task),
            "starts_total": int(starts_total),
            "planning_power": _q(power_at_n),
            "sensitivity": sensitivity,
        })
    return summary


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--audits", required=True, type=Path)
    ap.add_argument("--roster", required=True, type=Path)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args(argv)
    try:
        roster = _strict_json(Path(args.roster).read_bytes(), "roster")
        RS.check_roster(roster)
        summary = summarize_audits(load_audits(args.audits), roster)
        raw = _canonical(summary)
        if args.out is not None:
            out = Path(args.out)
            out.parent.mkdir(parents=True, exist_ok=True)
            fd = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            try:
                os.write(fd, raw)
                os.fsync(fd)
            finally:
                os.close(fd)
    except (VarianceSummaryError, RS.RosterError, OSError, ValueError) as exc:
        print(f"STOP: {exc}")
        return 2
    print(raw.decode("utf-8"), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
