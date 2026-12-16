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


def _valid_runs(rec: Mapping[str, Any], seeds: list[int]) -> bool:
    runs = rec.get("runs")
    if not isinstance(runs, list) or len(runs) != len(seeds):
        return False
    by_seed = {}
    for run in runs:
        if not isinstance(run, Mapping) or not _is_finite(run.get("delta")):
            return False
        seed = run.get("seed")
        if type(seed) is not int or seed in by_seed:
            return False
        by_seed[seed] = float(run["delta"])
    return set(by_seed) == set(seeds)


def _valid_campaign(rec: Mapping[str, Any], seeds: list[int] | None = None) -> bool:
    if rec.get("status") != "COMPLETE":
        return False
    if not _is_finite(rec.get("Y")):
        return False
    if seeds is not None:
        if rec.get("audit_seeds") is not None and list(rec.get("audit_seeds")) != seeds:
            return False
        return _valid_runs(rec, seeds)
    runs = rec.get("runs")
    if not isinstance(runs, list) or len(runs) != K:
        return False
    return all(isinstance(run, Mapping) and _is_finite(run.get("delta")) for run in runs)


def _pairwise(values: list[float]) -> tuple[float, float, list[float], int]:
    n = len(values)
    if n < 2:
        residuals = [0.0] if n == 1 else []
        return float("nan"), float("nan"), residuals, max(n - 1, 0)
    residuals = [math.fsum(values[i] - values[j] for j in range(n)) / n for i in range(n)]
    ss = math.fsum((values[i] - values[j]) ** 2 for i in range(n) for j in range(i + 1, n))
    variance = ss / (n * (n - 1))
    return variance, ss, residuals, n - 1


def _paired_differences(audits: Mapping[str, Any], roster: Mapping[str, Any] | None):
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

    diffs: dict[str, list[float]] = {task: [] for task in TASKS}
    support: dict[str, int] = {task: 0 for task in TASKS}
    failures: dict[str, int] = {task: 0 for task in TASKS}
    missing_by: dict[str, dict[str, dict[str, int]]] = {}
    missing_arm_count = 0
    seeded_pairs: dict[str, list[tuple[int, float]]] = {task: [] for task in TASKS}
    if roster is None:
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
        return diffs, support, failures, missing_by, missing_arm_count, False, seeded_pairs

    RS.check_roster(roster)
    expected = {}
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

    def add_missing(task, arm, cause):
        nonlocal missing_arm_count
        missing_arm_count += 1
        failures[task] += 1
        missing_by.setdefault(task, {}).setdefault(arm, {})
        missing_by[task][arm][cause] = missing_by[task][arm].get(cause, 0) + 1

    for key, meta in expected.items():
        task, seed, arm = key[0][0], key[0][1], key[1]
        start_rec = starts_by_key.get((task, seed))
        if start_rec is None:
            add_missing(task, arm, "start_audit_absent")
            continue
        if start_rec.get("status") != "COMPLETE":
            add_missing(task, arm, "start_audit_failed")
            continue
        if list(start_rec.get("audit_seeds") or []) != meta["audit_seeds"]:
            add_missing(task, arm, "start_audit_seeds_mismatch")
            continue
        rec = grouped.get((task, seed), {}).get(arm)
        if rec is None:
            add_missing(task, arm, "campaign_absent")
            continue
        if rec.get("audit_seeds") is not None and list(rec.get("audit_seeds")) != meta["audit_seeds"]:
            add_missing(task, arm, "audit_seeds_mismatch")
            continue
        if rec.get("status") != "COMPLETE":
            cause = str(rec.get("status") or "campaign_failed").lower()
            err = str(rec.get("error") or "")
            klass = err.split(":", 1)[0].strip() if ":" in err else ""
            add_missing(task, arm, f"campaign_{cause}" + (f"_{klass}" if klass and klass[0].isalpha() else ""))
            continue
        if not _valid_campaign(rec, meta["audit_seeds"]):
            add_missing(task, arm, "audit_runs_incomplete")
            continue
        if rec.get("start_config_sha256") != start_rec.get("config_sha256"):
            add_missing(task, arm, "start_config_mismatch")
            continue
        other_arm = "X" if arm == "F" else "F"
        other = grouped.get((task, seed), {}).get(other_arm)
        if other is not None and other.get("status") == "COMPLETE":
            if other.get("start_config_sha256") != rec.get("start_config_sha256"):
                add_missing(task, arm, "start_config_mismatch")
                continue
        diffs[task].append(float(rec["Y"]))
        seeded_pairs[task].append((seed, float(rec["Y"])))
    # complete pairs are those with both arms counted; recompute diffs from per-arm values
    arms_valid: dict[tuple[str, int, str], float] = {}
    for key, meta in expected.items():
        task, seed, arm = key[0][0], key[0][1], key[1]
        rec = grouped.get((task, seed), {}).get(arm)
        start_rec = starts_by_key.get((task, seed))
        if rec is not None and start_rec is not None and rec.get("status") == "COMPLETE" and \
                start_rec.get("status") == "COMPLETE" and _valid_campaign(rec, meta["audit_seeds"]) and \
                rec.get("audit_seeds") is not None and list(rec["audit_seeds"]) == meta["audit_seeds"] and \
                rec.get("start_config_sha256") == start_rec.get("config_sha256"):
            arms_valid[(task, seed, arm)] = float(rec["Y"])
    diffs = {task: [] for task in TASKS}
    seeded_pairs = {task: [] for task in TASKS}
    support = {task: 0 for task in TASKS}
    for start in roster["starts"]:
        task, seed = str(start["task"]), int(start["start_seed"])
        if (task, seed, "F") in arms_valid and (task, seed, "X") in arms_valid:
            d = arms_valid[(task, seed, "F")] - arms_valid[(task, seed, "X")]
            diffs[task].append(d)
            seeded_pairs[task].append((seed, d))
            support[task] += 1
    return diffs, support, failures, missing_by, missing_arm_count, True, seeded_pairs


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


def summarize_audits(audits: Mapping[str, Any], roster: Mapping[str, Any] | None = None) -> dict:
    """Return the blinded variance summary; never include uncentred/arm values."""
    diffs, support, failures, missing_by, missing_arm_count, has_roster, seeded = \
        _paired_differences(audits, roster)
    task_rows: list[dict[str, Any]] = []
    task_vars: list[float | None] = []
    task_dfs: list[int] = []
    task_sums: list[float] = []
    degenerate = False
    for task in TASKS:
        values = diffs[task]
        n = len(values)
        variance, ss, residuals, df = _pairwise(values)
        largest = max((abs(r) for r in residuals), default=None)
        if n < 2 or not math.isfinite(variance) or variance <= 0:
            degenerate = True
            variance = None if n < 2 or not math.isfinite(variance) else None
        task_vars.append(variance)
        task_dfs.append(df)
        task_sums.append(ss if variance is not None else float("nan"))
        row = {
            "task": task,
            "sample_variance": None if variance is None else _q(variance),
            "df": int(df),
            "largest_abs_centred_residual": None if largest is None else _q(largest),
            "support_count": int(support[task]),
            "failure_count": int(failures[task]),
        }
        task_rows.append(row)

    reliable = (all(v is not None and v > 0 for v in task_vars) and all(d > 0 for d in task_dfs))
    missing_total = missing_arm_count if has_roster else 0
    if has_roster and missing_arm_count > 0:
        status = "MISSING"
        reason = "one or more assigned arms are absent or unusable; no N or planning SD issued"
    elif degenerate or not reliable:
        status = "DEGENERATE"
        reason = "a task has fewer than two complete pairs or zero/non-finite variance; no N or planning SD issued"
    else:
        status = "OK"
        reason = "all seven tasks have positive reliable variance"
    summary: dict[str, Any] = {
        "schema": SCHEMA,
        "k": K,
        "status": status,
        "status_reason": reason,
        "tasks": task_rows,
        "support_count": int(sum(support.values())),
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
    if has_roster:
        summary["assigned_arm_count"] = 112
        summary["missing_arm_count"] = int(missing_arm_count)
        nested_missing = {t: {a: dict(sorted(c.items())) for a, c in sorted(v.items())}
                          for t, v in sorted(missing_by.items())}
        summary["missingness"] = {
            "by_task_arm_cause": nested_missing,
            "by_task": {t: int(failures[t]) for t in TASKS if failures[t]},
            "total_missing_arms": int(missing_arm_count),
        }
        summary["missing_by_task_arm_cause"] = nested_missing
    if reliable and not degenerate:
        rms, upper_sd, df_eff = _upper_planning_sd([float(v) for v in task_vars], task_dfs)
        pooled_variance = math.fsum(float(v) for v in task_vars) / N_TASKS
        lower_chi2 = float(stats.chi2.ppf(UPPER_CHI2_QUANTILE, df_eff))
        upper_variance = pooled_variance * df_eff / lower_chi2
        summary.update({
            "pooled_rms_sd": _q(rms),
            "satterthwaite_df": _q(df_eff),
            "upper_90_variance_allowance": _q(upper_variance),
            "upper_planning_sd": _q(upper_sd),
        })
        if status == "OK":
            n_per_task, starts_total, power_at_n = _planning_starts(upper_sd)
            summary.update({
                "starts_per_task": int(n_per_task),
                "starts_total": int(starts_total),
                "planning_power": _q(power_at_n),
            })
        # Blinded sensitivity (always when all seven variances are reliable)
        largest_i = max(range(N_TASKS), key=lambda i: float(task_vars[i]))
        smallest_i = min(range(N_TASKS), key=lambda i: float(task_vars[i]))
        lo_task, hi_task = None, None
        lot_min, lot_max = None, None
        # leave-one-task-out using six variances: equal weight over the six remaining tasks
        def upper_sd_for(vs: list[float], ds: list[int]) -> float:
            if len(vs) == 0 or any(v <= 0 or not math.isfinite(v) for v in vs) or any(d <= 0 for d in ds):
                raise VarianceSummaryError("leave-out variance not estimable")
            pv = math.fsum(vs) / len(vs)
            num = math.fsum(vs) ** 2
            den = math.fsum((v * v) / d for v, d in zip(vs, ds))
            dfe = num / den
            chi = float(stats.chi2.ppf(UPPER_CHI2_QUANTILE, dfe))
            return math.sqrt(pv * dfe / chi)
        vals = {}
        for i, task in enumerate(TASKS):
            vs = [float(task_vars[j]) for j in range(N_TASKS) if j != i]
            ds = [task_dfs[j] for j in range(N_TASKS) if j != i]
            try:
                vals[task] = upper_sd_for(vs, ds)
            except VarianceSummaryError:
                vals[task] = None
        valid_vals = {k: v for k, v in vals.items() if v is not None}
        if valid_vals:
            lo_task = min(valid_vals, key=valid_vals.get)
            hi_task = max(valid_vals, key=valid_vals.get)
            lot_min, lot_max = valid_vals[lo_task], valid_vals[hi_task]
        start_vals = {}
        for task_i, task in enumerate(TASKS):
            pairs = list(seeded[task])
            if len(pairs) < 3:
                continue
            for idx, (_seed, _val) in enumerate(pairs):
                remaining = [v for j, (_s, v) in enumerate(pairs) if j != idx]
                var_rem, _ss, _res, df_rem = _pairwise(remaining)
                if not math.isfinite(var_rem) or var_rem <= 0 or df_rem <= 0:
                    continue
                vs = [float(task_vars[j]) if j != task_i else float(var_rem) for j in range(N_TASKS)]
                ds = [task_dfs[j] if j != task_i else int(df_rem) for j in range(N_TASKS)]
                try:
                    start_vals[(task, idx)] = (upper_sd_for(vs, ds), task)
                except VarianceSummaryError:
                    continue
        los_min, los_max = None, None
        los_min_task, los_max_task = None, None
        if start_vals:
            k_min = min(start_vals, key=lambda k: start_vals[k][0])
            k_max = max(start_vals, key=lambda k: start_vals[k][0])
            los_min, los_min_task = start_vals[k_min][0], start_vals[k_min][1]
            los_max, los_max_task = start_vals[k_max][0], start_vals[k_max][1]
        summary["sensitivity"] = {
            "largest_task_variance": {"task": TASKS[largest_i], "variance": _q(task_vars[largest_i])},
            "smallest_task_variance": {"task": TASKS[smallest_i], "variance": _q(task_vars[smallest_i])},
            "leave_one_task_out_planning_sd": {
                "range": [None if lot_min is None else _q(lot_min), None if lot_max is None else _q(lot_max)],
                "min_task": lo_task, "max_task": hi_task,
                "estimable_tasks": len(valid_vals), "total_tasks": N_TASKS,
            },
            "leave_one_start_out_planning_sd": {
                "range": [None if los_min is None else _q(los_min), None if los_max is None else _q(los_max)],
                "min_task": los_min_task, "max_task": los_max_task,
                "estimable_leaves": len(start_vals),
            },
        }
    return summary


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--audits", required=True, type=Path)
    ap.add_argument("--roster", type=Path)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args(argv)
    try:
        roster = None
        if args.roster is not None:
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
