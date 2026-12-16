"""Blinded §4A variance-pilot summary (local/20261216-12, tier 2).

Input: the audit records written by ``a4_audit_runner``.  Output: only centred variance
summaries per task, degrees of freedom, the pooled RMS paired SD, its one-sided 90 % upper
planning allowance (Satterthwaite effective df, lower 10 % chi-square quantile), the
resulting balanced N under the frozen rule (>= 16 starts per task, >= 80 % noncentral-t
planning power at delta = 0.20 using the upper planning SD and conservative df = N/7 - 1),
failure/support counts and the largest absolute centred residual per task.  No mean, sign,
confidence interval, per-arm value or single uncentred difference is printed, stored or
logged; centring makes the output invariant to an additive shift of either arm.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
from typing import Any, Mapping

from scipy import stats

from r1.c3.a4_audit_runner import SCHEMA as AUDIT_RUN_SCHEMA, K
from r1.c3.a4_reduced_x_fit import PRIMARY_TASKS

SCHEMA = "paperb_a4_blinded_variance/v1"
TASKS = tuple(PRIMARY_TASKS)
N_TASKS = len(TASKS)
PLANNING_MARGIN = 0.20
TARGET_POWER = 0.80
MIN_STARTS_PER_TASK = 16
ALPHA = 0.05
UPPER_CHI2_QUANTILE = 0.10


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
    """Quantize printed numbers so a planted additive shift cannot alter output bytes."""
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


def _valid_campaign(rec: Mapping[str, Any]) -> bool:
    if rec.get("status") != "COMPLETE":
        return False
    if not _is_finite(rec.get("Y")):
        return False
    runs = rec.get("runs")
    if not isinstance(runs, list) or len(runs) != K:
        return False
    return all(isinstance(run, Mapping) and _is_finite(run.get("delta")) for run in runs)


def _paired_differences(audits: Mapping[str, Any]) -> tuple[dict[str, list[float]], dict[str, int], dict[str, int]]:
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

    diffs: dict[str, list[float]] = {task: [] for task in TASKS}
    support: dict[str, int] = {task: 0 for task in TASKS}
    failures: dict[str, int] = {task: 0 for task in TASKS}
    for (task, _seed), arms in grouped.items():
        f_rec, x_rec = arms.get("F"), arms.get("X")
        if f_rec is not None and x_rec is not None and _valid_campaign(f_rec) and _valid_campaign(x_rec):
            diffs[task].append(float(f_rec["Y"]) - float(x_rec["Y"]))
            support[task] += 1
        else:
            failures[task] += 1
    for task in TASKS:
        if not any(key[0] == task for key in grouped):
            raise VarianceSummaryError(f"{task}: no audit records present")
    return diffs, support, failures


def _noncentral_t_power(n_per_task: int, sd: float, delta: float = PLANNING_MARGIN,
                        alpha: float = ALPHA) -> float:
    n_total = N_TASKS * n_per_task
    df = n_per_task - 1
    crit = float(stats.t.ppf(1.0 - alpha / 2.0, df))
    nc = float(delta) * math.sqrt(n_total) / float(sd)
    # Two-sided rejection: T > crit or T < -crit, T ~ noncentral t(df, nc).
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


def summarize_audits(audits: Mapping[str, Any]) -> dict:
    """Return the blinded variance summary; never include uncentred/arm values."""
    diffs, support, failures = _paired_differences(audits)
    task_rows: list[dict[str, Any]] = []
    total_ss = 0.0
    total_df = 0
    sat_num = 0.0
    sat_den = 0.0
    degenerate = False
    for task in TASKS:
        values = diffs[task]
        n = len(values)
        if n < 2:
            degenerate = True
            residuals: list[float] = []
            if n == 1:
                residuals = [0.0]
            variance = None
            df = max(n - 1, 0)
            largest = max((abs(r) for r in residuals), default=None)
        else:
            df = n - 1
            mean = math.fsum(values) / n
            residuals = [value - mean for value in values]
            ss = math.fsum(r * r for r in residuals)
            variance = ss / df
            largest = max(abs(r) for r in residuals)
            if not math.isfinite(variance) or variance <= 0:
                degenerate = True
            else:
                total_ss += ss
                total_df += df
                sat_num += df * variance
                sat_den += df * variance * variance
        row = {
            "task": task,
            "sample_variance": None if variance is None else _q(variance),
            "df": int(df),
            "largest_abs_centred_residual": None if largest is None else _q(largest),
            "support_count": int(support[task]),
            "failure_count": int(failures[task]),
        }
        task_rows.append(row)

    estimable = total_df > 0 and total_ss > 0 and sat_num > 0 and sat_den > 0
    summary: dict[str, Any] = {
        "schema": SCHEMA,
        "k": K,
        "status": "DEGENERATE" if degenerate else "OK",
        "tasks": task_rows,
        "support_count": int(sum(support.values())),
        "failure_count": int(sum(failures.values())),
        "largest_abs_centred_residual": _q(max(
            (row["largest_abs_centred_residual"] for row in task_rows
             if row["largest_abs_centred_residual"] is not None), default=0.0)),
    }
    if estimable:
        pooled_variance = total_ss / total_df
        pooled_rms_sd = math.sqrt(pooled_variance)
        df_eff = (sat_num * sat_num) / sat_den
        if not math.isfinite(df_eff) or df_eff <= 0:
            raise VarianceSummaryError("invalid Satterthwaite effective df")
        lower_chi2 = float(stats.chi2.ppf(UPPER_CHI2_QUANTILE, df_eff))
        if not math.isfinite(lower_chi2) or lower_chi2 <= 0:
            raise VarianceSummaryError("invalid lower chi-square quantile")
        upper_variance = pooled_variance * df_eff / lower_chi2
        upper_planning_sd = math.sqrt(upper_variance)
        summary.update({
            "pooled_rms_sd": _q(pooled_rms_sd),
            "pooled_df": int(total_df),
            "satterthwaite_df": _q(df_eff),
            "upper_90_variance_allowance": _q(upper_variance),
            "upper_planning_sd": _q(upper_planning_sd),
            "planning_margin": float(PLANNING_MARGIN),
            "planning_target_power": float(TARGET_POWER),
            "min_starts_per_task": int(MIN_STARTS_PER_TASK),
        })
    else:
        summary.update({
            "pooled_rms_sd": None, "pooled_df": int(total_df),
            "satterthwaite_df": None, "upper_90_variance_allowance": None,
            "upper_planning_sd": None, "planning_margin": float(PLANNING_MARGIN),
            "planning_target_power": float(TARGET_POWER),
            "min_starts_per_task": int(MIN_STARTS_PER_TASK),
        })
    if not degenerate and estimable:
        n_per_task, starts_total, power_at_n = _planning_starts(upper_planning_sd)
        summary.update({
            "starts_per_task": int(n_per_task),
            "starts_total": int(starts_total),
            "planning_power": _q(power_at_n),
        })
    return summary

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--audits", required=True, type=Path)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args(argv)
    try:
        summary = summarize_audits(load_audits(args.audits))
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
    except (VarianceSummaryError, OSError, ValueError) as exc:
        print(f"STOP: {exc}")
        return 2
    print(raw.decode("utf-8"), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
