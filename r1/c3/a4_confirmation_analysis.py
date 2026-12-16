"""Frozen §4A confirmation analysis (local/20261216-19, tier 2).

Implements design sections 5-8 of the 16 Dec 2026 Science ruling for the locked
F-X branch (M and T omitted): equal-task mean F - X with the Welch-Satterthwaite
two-sided 95 % t interval, raw task units, task estimates, paired within-task
whole-start bootstrap sensitivity, leave-one-start-out, leave-one-task-out and
influential-loss sensitivities, the conditional F - L contrast with its one-test
Holm family, missingness reconciliation by task/arm/cause, worst/best bounds
only with prospective finite metric bounds, and the decision-language categories
with the 0.20 practical margin.

The program refuses to run without the confirmation stage's PLAN row and rejects
pilot-schema or pilot-block inputs.  No output is written on a refusal.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import random
import re
import subprocess
from pathlib import Path
from typing import Any, Mapping

from scipy import stats

from r1.c3 import a4_confirmation_roster as CR
from r1.c3.a4_audit_runner import SCHEMA as AUDIT_SCHEMA, K as AUDIT_K
from r1.c3.a4_reduced_x_fit import PRIMARY_TASKS

SCHEMA = "paperb_a4_confirmation_analysis/v1"
CONFIG_SCHEMA = "paperb_a4_confirmation_analysis_config/v1"
PLAN_ROW_ID = "R1-B-4A-CONFIRMATION"
TASKS = tuple(PRIMARY_TASKS)
N_TASKS = len(TASKS)
ARMS = ("F", "X", "L")
PRIMARY_CONTRAST = ("F", "X")
SECONDARY_CONTRAST = ("F", "L")
PRACTICAL_MARGIN = 0.20
ALPHA = 0.05
_HEX64 = re.compile(r"[0-9a-f]{64}")


class ConfirmationAnalysisError(ValueError):
    """A guard, config, roster, input record or analysis state was refused."""


def _strict_json(raw: bytes, what: str):
    def pairs(items):
        out = {}
        for key, value in items:
            if key in out:
                raise ConfirmationAnalysisError(f"{what}: duplicate JSON key {key!r}")
            out[key] = value
        return out

    def constant(value):
        raise ConfirmationAnalysisError(f"{what}: non-finite JSON constant {value}")

    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=constant)
    except (UnicodeDecodeError, ValueError) as exc:
        raise ConfirmationAnalysisError(f"{what}: invalid strict JSON") from exc


def _canonical(obj: Any) -> bytes:
    return (json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def _q(value: float | None) -> float | None:
    if value is None:
        return None
    value = float(value)
    if not math.isfinite(value):
        return None
    return round(value, 8)


def _finite(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


# --------------------------------------------------------------------------- PLAN row guard

def check_stage_plan_row_text(plan_text: str) -> dict[str, Any]:
    """Require exactly one non-empty PLAN §10 table row with the stage row id."""
    if not isinstance(plan_text, str):
        raise ConfirmationAnalysisError("PLAN text must be a string")
    section = False
    fenced: str | None = None
    html: str | None = None
    comment = False
    matches: list[tuple[int, str]] = []
    for line_no, raw in enumerate(plan_text.splitlines(), 1):
        if html:
            if re.search(r"</" + re.escape(html) + r"\s*>", raw, re.I):
                html = None
            continue
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})", raw)
        if fenced:
            if re.match(r"^ {0,3}" + re.escape(fenced[0]) + r"{" + str(len(fenced)) + r",}\s*$", raw):
                fenced = None
            continue
        if marker:
            fenced = marker.group(1)
            continue
        line, rest = "", raw
        while rest:
            if comment:
                pos = rest.find("-->")
                if pos < 0:
                    rest = ""
                    break
                rest = rest[pos + 3:]
                comment = False
                continue
            pos = rest.find("<!--")
            if pos < 0:
                line += rest
                break
            line += rest[:pos]
            rest = rest[pos + 4:]
            comment = True
        if not line.strip() or line.expandtabs(4).startswith("    "):
            continue
        tag = re.match(r"^ {0,3}<([A-Za-z][\w-]*)\b[^>]*>", line)
        if tag:
            if not re.search(r"</" + re.escape(tag.group(1)) + r"\s*>", line, re.I):
                html = tag.group(1)
            continue
        if line.startswith("## "):
            section = bool(re.match(r"^## 10\.(?:\s|$)", line))
            continue
        if line.startswith("## ") or line.startswith("# "):
            section = False
            continue
        if not section or not line.lstrip().startswith("|"):
            continue
        parts = line.strip().split("|")
        cells = parts[1:-1] if parts[-1] == "" else parts[1:]
        if len(cells) < 2:
            continue
        first = cells[0].strip().strip("*` ")
        decision = cells[1].strip()
        if first == PLAN_ROW_ID:
            if not decision:
                raise ConfirmationAnalysisError(f"PLAN row {PLAN_ROW_ID} has an empty decision")
            matches.append((line_no, decision))
    if len(matches) != 1:
        raise ConfirmationAnalysisError(
            f"exactly one PLAN §10 row {PLAN_ROW_ID} is required, found {len(matches)}")
    line_no, decision = matches[0]
    return {
        "id": PLAN_ROW_ID,
        "present": True,
        "line": line_no,
        "decision_sha256": hashlib.sha256(decision.encode("utf-8")).hexdigest(),
    }


def require_stage_plan_row(repo_root: Path | str | None = None) -> dict[str, Any]:
    """Check the committed PLAN row; refuse if the worktree PLAN differs from HEAD."""
    root = Path(repo_root) if repo_root is not None else Path(__file__).resolve().parents[3]
    try:
        head = subprocess.run(["git", "-C", str(root), "rev-parse", "--verify", "HEAD"],
                              capture_output=True, text=True, check=True).stdout.strip()
        if not re.fullmatch(r"[0-9a-f]{40}", head):
            raise ConfirmationAnalysisError("checkout HEAD is not a 40-hex commit")
        committed = subprocess.run(["git", "-C", str(root), "show", f"{head}:docs/r1/PLAN.md"],
                                   capture_output=True, check=True).stdout
        worktree_plan = (root / "docs/r1/PLAN.md").read_bytes()
    except (OSError, subprocess.SubprocessError) as exc:
        raise ConfirmationAnalysisError(f"cannot read committed PLAN: {exc}") from exc
    if committed != worktree_plan:
        raise ConfirmationAnalysisError("PLAN differs from committed HEAD")
    result = check_stage_plan_row_text(committed.decode("utf-8"))
    result["head"] = head
    result["plan_sha256"] = hashlib.sha256(committed).hexdigest()
    return result


# --------------------------------------------------------------------------- config / input validation

def validate_config(config: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(config, Mapping) or config.get("schema") != CONFIG_SCHEMA:
        raise ConfirmationAnalysisError(f"config schema must be {CONFIG_SCHEMA!r}")
    allowed = {"schema", "bootstrap_seed", "bootstrap_replicates", "practical_margin",
               "metric_bounds", "metric_bounds_source"}
    extra = set(config) - allowed
    if extra:
        raise ConfirmationAnalysisError(f"config has unknown keys: {sorted(extra)}")
    seed = config.get("bootstrap_seed")
    if type(seed) is not int or seed < 0:
        raise ConfirmationAnalysisError("config bootstrap_seed must be a non-negative integer")
    reps = config.get("bootstrap_replicates")
    if type(reps) is not int or reps < 1:
        raise ConfirmationAnalysisError("config bootstrap_replicates must be a positive integer")
    margin = config.get("practical_margin")
    if not _finite(margin) or not math.isclose(float(margin), PRACTICAL_MARGIN, rel_tol=0.0, abs_tol=1e-12):
        raise ConfirmationAnalysisError("config practical_margin must equal the design value 0.20")
    bounds = config.get("metric_bounds")
    clean_bounds = None
    if bounds is not None:
        if not isinstance(bounds, Mapping) or set(bounds) != set(TASKS):
            raise ConfirmationAnalysisError("config metric_bounds must name exactly the seven tasks")
        clean_bounds = {}
        for task in TASKS:
            entry = bounds[task]
            if isinstance(entry, Mapping):
                if set(entry) != {"lo", "hi"}:
                    raise ConfirmationAnalysisError(f"metric_bounds[{task}] must be {{lo, hi}}")
                lo, hi = entry.get("lo"), entry.get("hi")
            elif isinstance(entry, (list, tuple)) and len(entry) == 2:
                lo, hi = entry
            else:
                raise ConfirmationAnalysisError(f"metric_bounds[{task}] must be [lo, hi] or {{lo, hi}}")
            if not _finite(lo) or not _finite(hi) or float(lo) >= float(hi):
                raise ConfirmationAnalysisError(f"metric_bounds[{task}] must have finite lo < hi")
            clean_bounds[task] = [float(lo), float(hi)]
    source = config.get("metric_bounds_source")
    if source is not None and not isinstance(source, str):
        raise ConfirmationAnalysisError("config metric_bounds_source must be a string")
    return {
        "schema": CONFIG_SCHEMA,
        "bootstrap_seed": int(seed),
        "bootstrap_replicates": int(reps),
        "practical_margin": float(margin),
        "metric_bounds": clean_bounds,
        "metric_bounds_source": source,
    }


def _valid_start_record(start: Mapping[str, Any], meta: Mapping[str, Any]) -> str | None:
    if start.get("status") != "COMPLETE":
        return "start_audit_failed"
    if list(start.get("audit_seeds") or []) != meta["audit_seeds"]:
        return "start_audit_seeds_mismatch"
    sha = start.get("config_sha256")
    if not isinstance(sha, str) or not _HEX64.fullmatch(sha):
        return "start_config_invalid"
    runs = start.get("runs")
    if not isinstance(runs, list) or len(runs) != AUDIT_K:
        return "start_audit_incomplete"
    seeds = set()
    for row in runs:
        if not isinstance(row, Mapping) or type(row.get("seed")) is not int or \
                not _finite(row.get("metric")) or row["seed"] in seeds:
            return "start_audit_incomplete"
        seeds.add(row["seed"])
    if seeds != set(meta["audit_seeds"]):
        return "start_audit_seeds_mismatch"
    return None


def _valid_campaign_record(rec: Mapping[str, Any], meta: Mapping[str, Any],
                           start: Mapping[str, Any], sigma: float) -> tuple[tuple[float, float] | None, str | None]:
    if rec.get("status") != "COMPLETE":
        status = str(rec.get("status") or "missing").lower()
        error_class = ""
        err = rec.get("error")
        if isinstance(err, str) and err:
            token = err.split(":", 1)[0].strip()
            if token and token[0].isalpha():
                error_class = f"_{token}"
        return None, f"campaign_{status}{error_class}"
    if list(rec.get("audit_seeds") or []) != meta["audit_seeds"]:
        return None, "audit_seeds_mismatch"
    runs = rec.get("runs")
    if not isinstance(runs, list) or len(runs) != AUDIT_K:
        return None, "audit_runs_incomplete"
    by_seed: dict[int, float] = {}
    for run in runs:
        if not isinstance(run, Mapping) or type(run.get("seed")) is not int or \
                not _finite(run.get("delta")) or run["seed"] in by_seed:
            return None, "audit_runs_incomplete"
        by_seed[run["seed"]] = float(run["delta"])
    if set(by_seed) != set(meta["audit_seeds"]):
        return None, "audit_seeds_mismatch"
    y_raw = rec.get("y_raw")
    y = rec.get("Y")
    if not _finite(y_raw) or not _finite(y):
        return None, "nonfinite_Y"
    computed_raw = math.fsum(by_seed[s] for s in meta["audit_seeds"]) / AUDIT_K
    if not math.isclose(float(y_raw), computed_raw, rel_tol=1e-7, abs_tol=1e-9):
        return None, "y_raw_runs_mismatch"
    if not math.isclose(float(y), float(y_raw) / float(sigma), rel_tol=1e-7, abs_tol=1e-9):
        return None, "Y_sigma_mismatch"
    if rec.get("start_config_sha256") != start.get("config_sha256"):
        return None, "start_config_mismatch"
    return (float(y_raw), float(y)), None


def validate_inputs(audits: Mapping[str, Any], roster: Mapping[str, Any]) -> dict[str, Any]:
    roster_report = CR.check_confirmation_roster(roster)
    if not isinstance(audits, Mapping) or audits.get("schema") != AUDIT_SCHEMA:
        raise ConfirmationAnalysisError(f"audits schema must be {AUDIT_SCHEMA!r}")
    if audits.get("k") != AUDIT_K:
        raise ConfirmationAnalysisError(f"audits must use k={AUDIT_K}")
    sigma_doc = audits.get("sigma")
    if not isinstance(sigma_doc, Mapping) or set(sigma_doc) != set(TASKS):
        raise ConfirmationAnalysisError("audit sigma must name exactly the seven tasks")
    sigma: dict[str, float] = {}
    for task in TASKS:
        if not _finite(sigma_doc[task]) or float(sigma_doc[task]) <= 0:
            raise ConfirmationAnalysisError(f"audit sigma[{task}] must be positive and finite")
        sigma[task] = float(sigma_doc[task])

    expected: dict[tuple[tuple[str, int], str], dict[str, Any]] = {}
    for start in roster["starts"]:
        key = (str(start["task"]), int(start["start_seed"]))
        for arm in start["arm_order"]:
            expected[(key, str(arm))] = {
                "campaign_id": start["campaign_id"], "task": key[0],
                "start_seed": key[1], "arm": str(arm),
                "audit_seeds": [int(s) for s in start["audit_seeds"]],
            }
    starts_doc = audits.get("starts")
    if not isinstance(starts_doc, list):
        raise ConfirmationAnalysisError("audits.starts must be a list")
    starts_by_key: dict[tuple[str, int], Mapping[str, Any]] = {}
    for row in starts_doc:
        if not isinstance(row, Mapping):
            raise ConfirmationAnalysisError("audit start record is not an object")
        seed_value = row.get("start_seed")
        if type(seed_value) is not int:
            raise ConfirmationAnalysisError("audit start record has a non-integer start_seed")
        key = (str(row.get("node")), seed_value)
        if key in starts_by_key:
            raise ConfirmationAnalysisError(f"duplicate start audit record {key}")
        if not any((str(s["task"]), int(s["start_seed"])) == key for s in roster["starts"]):
            raise ConfirmationAnalysisError(f"audit start record {key} is not in the confirmation roster")
        starts_by_key[key] = row
    campaigns_doc = audits.get("campaigns")
    if not isinstance(campaigns_doc, list):
        raise ConfirmationAnalysisError("audits.campaigns must be a list")
    grouped: dict[tuple[tuple[str, int], str], Mapping[str, Any]] = {}
    for rec in campaigns_doc:
        if not isinstance(rec, Mapping):
            raise ConfirmationAnalysisError("audit campaign row is not an object")
        task = rec.get("node")
        seed = rec.get("start_seed")
        arm = rec.get("arm")
        if task not in TASKS or type(seed) is not int or arm not in ARMS:
            raise ConfirmationAnalysisError("audit campaign has an unknown task, seed or arm")
        key = ((str(task), int(seed)), str(arm))
        if key not in expected:
            raise ConfirmationAnalysisError(
                "audit campaign is not in the confirmation roster (pilot or foreign input refused)")
        if key in grouped:
            raise ConfirmationAnalysisError(f"duplicate audit campaign {key}")
        if rec.get("campaign_id") != expected[key]["campaign_id"]:
            raise ConfirmationAnalysisError(f"audit campaign {key} names a different campaign_id")
        grouped[key] = rec

    missing_by: dict[str, dict[str, dict[str, int]]] = {}
    by_cause: dict[str, int] = {}
    valid_arms: dict[tuple[str, int, str], dict[str, float]] = {}

    def add_missing(task: str, arm: str, cause: str) -> None:
        missing_by.setdefault(task, {}).setdefault(arm, {})
        missing_by[task][arm][cause] = missing_by[task][arm].get(cause, 0) + 1
        by_cause[cause] = by_cause.get(cause, 0) + 1

    start_by_pair: dict[tuple[str, int], Mapping[str, Any]] = {}
    for start in roster["starts"]:
        task, seed = str(start["task"]), int(start["start_seed"])
        key = (task, seed)
        meta0 = expected[((task, seed), start["arm_order"][0])]
        start_rec = starts_by_key.get(key)
        start_cause = "start_audit_absent"
        if start_rec is not None:
            start_cause = _valid_start_record(start_rec, meta0)
        if start_cause is not None:
            for arm in start["arm_order"]:
                add_missing(task, arm, str(start_cause))
            continue
        start_by_pair[key] = start_rec
        for arm in start["arm_order"]:
            meta = expected[(key, arm)]
            rec = grouped.get((key, arm))
            if rec is None:
                add_missing(task, arm, "campaign_absent")
                continue
            valid, cause = _valid_campaign_record(rec, meta, start_rec, sigma[task])
            if cause is not None:
                add_missing(task, arm, cause)
            else:
                assert valid is not None
                valid_arms[(task, seed, arm)] = {"y_raw": valid[0], "Y": valid[1]}

    total_missing = int(sum(by_cause.values()))
    primary_missing = sum(count for task, arms in missing_by.items()
                          for arm, causes in arms.items() if arm in PRIMARY_CONTRAST
                          for count in causes.values())
    secondary_missing = sum(count for task, arms in missing_by.items()
                            for arm, causes in arms.items() if arm == "L"
                            for count in causes.values())
    nested = {t: {a: dict(sorted(c.items())) for a, c in sorted(v.items())}
              for t, v in sorted(missing_by.items())}
    missingness = {
        "by_task_arm_cause": nested,
        "by_task": {t: int(sum(sum(c.values()) for c in arms.values()))
                    for t, arms in sorted(missing_by.items())},
        "by_arm": {arm: int(sum(sum(arms.get(arm, {}).values())
                                for arms in missing_by.values()))
                   for arm in ARMS},
        "by_cause": dict(sorted(by_cause.items())),
        "total_missing_arms": total_missing,
        "primary_missing_arms": int(primary_missing),
        "secondary_missing_arms": int(secondary_missing),
    }
    return {
        "roster_report": roster_report,
        "sigma": sigma,
        "valid_arms": valid_arms,
        "missingness": missingness,
        "start_by_pair": start_by_pair,
    }


# --------------------------------------------------------------------------- inference

def _task_rows(roster: Mapping[str, Any], valid_arms: Mapping[tuple[str, int, str], Mapping[str, float]],
               arm_a: str, arm_b: str, field: str) -> list[dict[str, Any]]:
    rows = []
    for task in TASKS:
        pairs = []
        for start in roster["starts"]:
            if start["task"] != task:
                continue
            key_f = (task, int(start["start_seed"]), arm_a)
            key_c = (task, int(start["start_seed"]), arm_b)
            if key_f in valid_arms and key_c in valid_arms:
                d = float(valid_arms[key_f][field]) - float(valid_arms[key_c][field])
                pairs.append((start["campaign_id"], int(start["start_seed"]), d))
        values = [p[2] for p in pairs]
        n = len(values)
        mean = math.fsum(values) / n if n else None
        variance = None
        if n >= 2:
            variance = math.fsum((v - float(mean)) ** 2 for v in values) / (n - 1)
            if not math.isfinite(variance):
                variance = None
        rows.append({
            "task": task, "n": n, "pairs": pairs, "mean": mean,
            "sample_variance": variance,
            "standard_error": None if variance is None or n < 2 else variance / n,
            "degenerate": n < 2 or variance is None or variance <= 0,
        })
    return rows


def _inference(rows: list[dict[str, Any]]) -> dict[str, Any]:
    tasks = [row for row in rows]
    means = [row["mean"] for row in tasks]
    degenerate = [row["task"] for row in tasks if row["degenerate"] or row["n"] < 2
                  or row["sample_variance"] is None or row["sample_variance"] <= 0]
    estimable = (len(tasks) == N_TASKS and not degenerate and all(_finite(m) for m in means))
    if not estimable:
        theta = None
        if len(tasks) == N_TASKS and all(_finite(row["mean"]) for row in tasks):
            theta = math.fsum(float(row["mean"]) for row in tasks) / N_TASKS
        return {
            "estimable": False,
            "degenerate_tasks": degenerate,
            "theta": _q(theta),
            "se": None, "df": None, "t_statistic": None, "p_value": None,
            "ci95": None,
        }
    ns = [int(row["n"]) for row in tasks]
    variances = [float(row["sample_variance"]) for row in tasks]
    v = [variances[i] / ns[i] for i in range(N_TASKS)]
    theta = math.fsum(float(m) for m in means) / N_TASKS
    sum_v = math.fsum(v)
    se = math.sqrt(sum_v) / N_TASKS
    den = math.fsum(v_i * v_i / (ns[i] - 1) for i, v_i in enumerate(v))
    if se <= 0 or not math.isfinite(se) or den <= 0 or not math.isfinite(den):
        return {
            "estimable": False, "degenerate_tasks": [row["task"] for row in tasks],
            "theta": _q(theta), "se": None, "df": None, "t_statistic": None,
            "p_value": None, "ci95": None,
        }
    df = (sum_v * sum_v) / den
    if not math.isfinite(df) or df <= 0:
        return {
            "estimable": False, "degenerate_tasks": [row["task"] for row in tasks],
            "theta": _q(theta), "se": None, "df": None, "t_statistic": None,
            "p_value": None, "ci95": None,
        }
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


def _decision_flags(inference: Mapping[str, Any], margin: float = PRACTICAL_MARGIN) -> dict[str, Any]:
    if not inference.get("estimable") or inference.get("ci95") is None:
        return {
            "positive": False, "adverse": False, "reject_null": False,
            "contains_zero": None, "within_practical_band": None,
            "beyond_practical_margin": None, "decision_category": "withheld",
        }
    low, high = inference["ci95"]
    theta = inference["theta"]
    p = inference["p_value"]
    contains_zero = low <= 0.0 <= high
    within_band = low >= -margin and high <= margin
    if low > 0:
        category = "positive"
    elif high < 0:
        category = "adverse"
    elif contains_zero and within_band:
        category = "practical_null"
    else:
        category = "imprecise"
    return {
        "positive": bool(low > 0),
        "adverse": bool(high < 0),
        "reject_null": bool(p is not None and p <= ALPHA),
        "contains_zero": bool(contains_zero),
        "within_practical_band": bool(within_band),
        "beyond_practical_margin": bool(low > margin or high < -margin),
        "decision_category": category,
    }


def _leave_one_out(rows: list[dict[str, Any]]) -> dict[str, Any]:
    base = _inference(rows)
    if not base["estimable"]:
        return {"estimable": False, "reason": "primary contrast not estimable"}
    base_flags = _decision_flags(base)

    # leave-one-task-out (equal mean over the remaining tasks)
    task_entries = []
    for index, row in enumerate(rows):
        remaining = [r for j, r in enumerate(rows) if j != index]
        means = [float(r["mean"]) for r in remaining]
        ns = [int(r["n"]) for r in remaining]
        variances = [float(r["sample_variance"]) for r in remaining]
        if any(n < 2 or v <= 0 or not math.isfinite(v) for n, v in zip(ns, variances)):
            continue
        v = [variances[i] / ns[i] for i in range(len(remaining))]
        theta = math.fsum(means) / len(remaining)
        se = math.sqrt(math.fsum(v)) / len(remaining)
        den = math.fsum(v_i * v_i / (ns[i] - 1) for i, v_i in enumerate(v))
        if se <= 0 or den <= 0:
            continue
        df = (math.fsum(v) ** 2) / den
        crit = float(stats.t.ppf(1.0 - ALPHA / 2.0, df))
        p = float(2.0 * stats.t.sf(abs(theta / se), df))
        inf = {"estimable": True, "theta": _q(theta), "se": _q(se), "df": _q(df),
               "t_statistic": _q(theta / se), "p_value": _q(p),
               "ci95": [_q(theta - crit * se), _q(theta + crit * se)]}
        flags = _decision_flags(inf)
        changed = (flags["positive"] != base_flags["positive"]
                   or flags["reject_null"] != base_flags["reject_null"]
                   or flags["decision_category"] != base_flags["decision_category"])
        task_entries.append({
            "excluded_task": row["task"], "theta": _q(theta), "ci95": inf["ci95"],
            "p_value": _q(p), "decision_category": flags["decision_category"],
            "changes_primary_decision": bool(changed),
        })
    task_changes = [e for e in task_entries if e["changes_primary_decision"]]

    # leave-one-start-out
    start_entries = []
    skipped = 0
    for task_index, row in enumerate(rows):
        for campaign_id, start_seed, value in row["pairs"]:
            remaining_values = [v for cid, seed, v in row["pairs"]
                                if not (cid == campaign_id and seed == start_seed)]
            n_rem = len(remaining_values)
            if n_rem < 2:
                skipped += 1
                continue
            mean_rem = math.fsum(remaining_values) / n_rem
            var_rem = math.fsum((v - mean_rem) ** 2 for v in remaining_values) / (n_rem - 1)
            if var_rem <= 0 or not math.isfinite(var_rem):
                skipped += 1
                continue
            means = [float(r["mean"]) for r in rows]
            ns = [int(r["n"]) for r in rows]
            variances = [float(r["sample_variance"]) for r in rows]
            means[task_index], ns[task_index], variances[task_index] = mean_rem, n_rem, var_rem
            v = [variances[i] / ns[i] for i in range(N_TASKS)]
            theta = math.fsum(means) / N_TASKS
            se = math.sqrt(math.fsum(v)) / N_TASKS
            den = math.fsum(v_i * v_i / (ns[i] - 1) for i, v_i in enumerate(v))
            if se <= 0 or den <= 0:
                skipped += 1
                continue
            df = (math.fsum(v) ** 2) / den
            crit = float(stats.t.ppf(1.0 - ALPHA / 2.0, df))
            p = float(2.0 * stats.t.sf(abs(theta / se), df))
            inf = {"estimable": True, "theta": _q(theta), "se": _q(se), "df": _q(df),
                   "t_statistic": _q(theta / se), "p_value": _q(p),
                   "ci95": [_q(theta - crit * se), _q(theta + crit * se)]}
            flags = _decision_flags(inf)
            changed = (flags["positive"] != base_flags["positive"]
                       or flags["reject_null"] != base_flags["reject_null"]
                       or flags["decision_category"] != base_flags["decision_category"])
            theta_change = float(base["theta"]) - float(theta)
            entry = {
                "task": row["task"], "start_seed": int(start_seed),
                "campaign_id": campaign_id, "pair_difference": _q(value),
                "theta_without": _q(theta), "theta_change_on_removal": _q(theta_change),
                "ci95_without": inf["ci95"], "p_value_without": _q(p),
                "decision_category": flags["decision_category"],
                "changes_primary_decision": bool(changed),
            }
            start_entries.append(entry)
    start_changes = [e for e in start_entries if e["changes_primary_decision"]]
    by_influence = sorted(start_entries, key=lambda e: (-abs(float(e["theta_change_on_removal"])),
                                                        e["task"], e["start_seed"]))
    losses = [e for e in start_entries if float(e["pair_difference"]) < 0]
    losses.sort(key=lambda e: (-float(e["theta_change_on_removal"]), e["task"], e["start_seed"]))
    theta_values = [float(e["theta_without"]) for e in start_entries]
    ci_lows = [e["ci95_without"][0] for e in start_entries if e["ci95_without"]]
    ci_highs = [e["ci95_without"][1] for e in start_entries if e["ci95_without"]]
    return {
        "estimable": True,
        "leave_one_task_out": {
            "tasks": task_entries,
            "verdict_changing_tasks": [e["excluded_task"] for e in task_changes],
            "theta_range": [_q(min(float(e["theta"]) for e in task_entries)),
                            _q(max(float(e["theta"]) for e in task_entries))] if task_entries else None,
        },
        "leave_one_start_out": {
            "estimable_leaves": len(start_entries),
            "skipped_leaves": skipped,
            "theta_range": [_q(min(theta_values)), _q(max(theta_values))] if theta_values else None,
            "ci_low_range": [_q(min(ci_lows)), _q(max(ci_lows))] if ci_lows else None,
            "ci_high_range": [_q(min(ci_highs)), _q(max(ci_highs))] if ci_highs else None,
            "verdict_changes": len(start_changes),
            "verdict_changing": start_changes[:20],
            "most_influential": by_influence[:10],
            "max_abs_theta_change": (_q(max(abs(float(e["theta_change_on_removal"]))
                                             for e in start_entries)) if start_entries else None),
        },
        "influential_losses": {
            "negative_pair_starts": len(losses),
            "top": losses[:10],
        },
        "verdict_changing_tasks": [e["excluded_task"] for e in task_changes],
        "verdict_changing_starts": len(start_changes),
        "unstable_tails": bool(task_changes or start_changes),
    }


def _bootstrap(roster: Mapping[str, Any], valid_arms: Mapping[tuple[str, int, str], Mapping[str, float]],
               config: Mapping[str, Any]) -> dict[str, Any]:
    pairs_by_task: dict[str, list[tuple[float, float]]] = {}
    for task in TASKS:
        values = []
        for start in roster["starts"]:
            if start["task"] != task:
                continue
            seed = int(start["start_seed"])
            keys = {(task, seed, arm) for arm in ARMS}
            if not keys.issubset(valid_arms):
                return {"computed": False, "reason": "missing_arm_in_roster"}
            f, x, l = (valid_arms[(task, seed, arm)]["Y"] for arm in ARMS)
            values.append((float(f) - float(x), float(f) - float(l)))
        if len(values) < 2:
            return {"computed": False, "reason": "fewer_than_two_starts_in_task"}
        pairs_by_task[task] = values
    rng = random.Random(int(config["bootstrap_seed"]))
    reps = int(config["bootstrap_replicates"])
    theta_fx = []
    theta_fl = []
    for _ in range(reps):
        means_fx = []
        means_fl = []
        for task in TASKS:
            values = pairs_by_task[task]
            n = len(values)
            idx = [rng.randrange(n) for _ in range(n)]
            means_fx.append(math.fsum(values[i][0] for i in idx) / n)
            means_fl.append(math.fsum(values[i][1] for i in idx) / n)
        theta_fx.append(math.fsum(means_fx) / N_TASKS)
        theta_fl.append(math.fsum(means_fl) / N_TASKS)

    def one(values: list[float]) -> dict[str, Any]:
        vals = sorted(values)
        mean = math.fsum(vals) / len(vals)
        var = math.fsum((v - mean) ** 2 for v in vals) / (len(vals) - 1) if len(vals) > 1 else None
        lo_idx = max(0, int(math.floor(0.025 * (len(vals) - 1))))
        hi_idx = min(len(vals) - 1, int(math.ceil(0.975 * (len(vals) - 1))))
        return {
            "computed": True,
            "seed": int(config["bootstrap_seed"]),
            "replicates": reps,
            "mean": _q(mean),
            "sd": _q(math.sqrt(var)) if var is not None else None,
            "percentile_interval_95": [_q(vals[lo_idx]), _q(vals[hi_idx])],
            "basis": "whole-start resampling within task; all three arms kept together",
        }
    return {"computed": True, "primary_F_minus_X": one(theta_fx),
            "secondary_F_minus_L": one(theta_fl)}


def _metric_bounds_sensitivity(roster: Mapping[str, Any], valid_arms: Mapping[tuple[str, int, str], Mapping[str, float]],
                               config: Mapping[str, Any], sigma: Mapping[str, float]) -> dict[str, Any]:
    bounds = config.get("metric_bounds")
    if bounds is None:
        return {"computed": False, "reason": "prospective_metric_bounds_not_supplied"}
    total_starts_per_task = int(roster["starts_per_task"])
    missing_pairs = 0
    worst_norm, best_norm, worst_raw, best_raw = [], [], [], []
    per_task = []
    for task in TASKS:
        observed = []
        for start in roster["starts"]:
            if start["task"] != task:
                continue
            seed = int(start["start_seed"])
            if (task, seed, "F") in valid_arms and (task, seed, "X") in valid_arms:
                observed.append(float(valid_arms[(task, seed, "F")]["y_raw"])
                                - float(valid_arms[(task, seed, "X")]["y_raw"]))
        n_missing = total_starts_per_task - len(observed)
        missing_pairs += n_missing
        lo, hi = bounds[task]
        span = float(hi) - float(lo)
        worst_raw_task = (math.fsum(observed) - n_missing * 2.0 * span) / total_starts_per_task
        best_raw_task = (math.fsum(observed) + n_missing * 2.0 * span) / total_starts_per_task
        worst_raw.append(worst_raw_task)
        best_raw.append(best_raw_task)
        worst_norm.append(worst_raw_task / float(sigma[task]))
        best_norm.append(best_raw_task / float(sigma[task]))
        per_task.append({
            "task": task, "observed_pairs": len(observed), "missing_primary_pairs": n_missing,
            "bounds": [float(lo), float(hi)],
            "worst_raw_task_mean": _q(worst_raw_task), "best_raw_task_mean": _q(best_raw_task),
            "worst_normalized_task_mean": _q(worst_raw_task / float(sigma[task])),
            "best_normalized_task_mean": _q(best_raw_task / float(sigma[task])),
        })
    if missing_pairs == 0:
        return {"computed": False, "reason": "no_primary_missing_pairs"}
    return {
        "computed": True,
        "basis": "missing primary pairs set to the extreme difference allowed by the finite metric bounds",
        "metric_bounds_source": config.get("metric_bounds_source"),
        "theta_worst_normalized": _q(min(worst_norm)),
        "theta_best_normalized": _q(max(best_norm)),
        "theta_worst_raw": _q(min(worst_raw)),
        "theta_best_raw": _q(max(best_raw)),
        "by_task": per_task,
    }


def _contrast_report(roster: Mapping[str, Any], valid_arms: Mapping[tuple[str, int, str], Mapping[str, float]],
                     arm_a: str, arm_b: str) -> dict[str, Any]:
    rows = _task_rows(roster, valid_arms, arm_a, arm_b, "Y")
    raw_rows = _task_rows(roster, valid_arms, arm_a, arm_b, "y_raw")
    inference = _inference(rows)
    raw_inference = _inference(raw_rows)
    tasks = []
    for row, raw_row in zip(rows, raw_rows):
        tasks.append({
            "task": row["task"],
            "n_complete_pairs": row["n"],
            "mean_difference": _q(row["mean"]),
            "sample_variance": _q(row["sample_variance"]),
            "standard_error": _q(row["standard_error"]),
            "mean_difference_raw": _q(raw_row["mean"]),
            "sample_variance_raw": _q(raw_row["sample_variance"]),
            "degenerate": bool(row["degenerate"]),
        })
    return {
        "arms": f"{arm_a}_minus_{arm_b}",
        "estimable": inference["estimable"],
        "degenerate_tasks": inference["degenerate_tasks"],
        "theta": inference["theta"],
        "se": inference["se"],
        "df": inference["df"],
        "t_statistic": inference["t_statistic"],
        "p_value": inference["p_value"],
        "ci95": inference["ci95"],
        "decision": _decision_flags(inference),
        "tasks": tasks,
        "raw_task_units": {
            "overall": raw_inference,
            "decision": _decision_flags(raw_inference),
        },
        "n_complete_pairs_total": int(sum(r["n"] for r in rows)),
    }


def analyze(audits: Mapping[str, Any], roster: Mapping[str, Any],
            config: Mapping[str, Any], *, plan_row: Mapping[str, Any] | None = None) -> dict[str, Any]:
    cfg = validate_config(config)
    validated = validate_inputs(audits, roster)
    roster_report = validated["roster_report"]
    valid_arms = validated["valid_arms"]
    missingness = validated["missingness"]
    sigma = validated["sigma"]
    primary = _contrast_report(roster, valid_arms, *PRIMARY_CONTRAST)
    primary_missing = int(missingness["primary_missing_arms"]) > 0
    secondary_missing = int(missingness["secondary_missing_arms"]) > 0
    primary_degenerate = not primary["estimable"]
    primary_status = "withheld"
    if primary_missing:
        primary_status = "MISSING_PRIMARY"
    elif primary_degenerate:
        primary_status = "DEGENERATE_PRIMARY"
    elif secondary_missing:
        primary_status = "OK_PRIMARY_SECONDARY_MISSING"
    else:
        primary_status = "OK"

    if primary_status == "OK" or primary_status == "OK_PRIMARY_SECONDARY_MISSING":
        verdict = primary["decision"]["decision_category"].upper()
        confirmatory = verdict
    else:
        confirmatory = "WITHHELD"
    primary["descriptive_only"] = primary_status not in ("OK", "OK_PRIMARY_SECONDARY_MISSING")

    secondary = _contrast_report(roster, valid_arms, *SECONDARY_CONTRAST)
    secondary_tested = False
    secondary_holm_p = None
    secondary_holm_reject = None
    if confirmatory != "WITHHELD" and primary["decision"]["positive"]:
        if not secondary_missing and secondary["estimable"] and secondary["p_value"] is not None:
            secondary_tested = True
            # With M omitted the conditional Holm family contains only F-L.
            secondary_holm_p = _q(min(1.0, float(secondary["p_value"])))
            secondary_holm_reject = bool(secondary_holm_p is not None and secondary_holm_p <= ALPHA)
    secondary["test"] = {
        "tested": bool(secondary_tested),
        "descriptive_only": not bool(secondary_tested),
        "family": ["F-L"] if secondary_tested else [],
        "holm_adjusted_p": secondary_holm_p,
        "holm_reject_at_0_05": secondary_holm_reject,
        "condition": "primary lower 95% bound > 0",
    }

    sensitivity = None
    bootstrap = None
    if primary_status in ("OK", "OK_PRIMARY_SECONDARY_MISSING") and primary["estimable"]:
        rows = _task_rows(roster, valid_arms, *PRIMARY_CONTRAST, "Y")
        sensitivity = _leave_one_out(rows)
        if int(missingness["total_missing_arms"]) == 0:
            bootstrap = _bootstrap(roster, valid_arms, cfg)
        else:
            bootstrap = {"computed": False, "reason": "missingness_present"}
    elif primary_status == "DEGENERATE_PRIMARY":
        sensitivity = {"estimable": False, "reason": "degenerate_primary_variance"}
        bootstrap = {"computed": False, "reason": "degenerate_primary_variance"}
    else:
        # Complete-pair descriptive sensitivities are deliberately not replaced by imputed data.
        rows = _task_rows(roster, valid_arms, *PRIMARY_CONTRAST, "Y")
        if all(row["n"] >= 2 and not row["degenerate"] for row in rows):
            sensitivity = _leave_one_out(rows)
            sensitivity["basis"] = "complete_pairs_only_descriptive"
        else:
            sensitivity = {"estimable": False, "reason": "primary_missingness_and_incomplete_tasks"}
        bootstrap = {"computed": False, "reason": "primary_missingness"}

    unstable = bool(sensitivity and sensitivity.get("estimable") and sensitivity.get("unstable_tails"))
    flags = {
        "primary_missing": bool(primary_missing),
        "secondary_missing": bool(secondary_missing),
        "degenerate_variance": bool(primary_degenerate),
        "degenerate_tasks": list(primary["degenerate_tasks"]),
        "unstable_tails": unstable,
        "primary_positive": bool(confirmatory != "WITHHELD" and primary["decision"]["positive"]),
    }
    if primary_status not in ("OK", "OK_PRIMARY_SECONDARY_MISSING"):
        method = ("primary missingness withholds the confirmatory verdict; complete-pair summaries are "
                  "descriptive" if primary_missing else
                  "degenerate task variance withholds the confirmatory verdict")
    elif primary_status == "OK_PRIMARY_SECONDARY_MISSING":
        method = "primary complete; secondary F-L missing or withheld; complete-pair F-X inference reported"
    else:
        method = "frozen equal-task Welch-Satterthwaite confirmation analysis"
    return {
        "schema": SCHEMA,
        "stage_plan_row": dict(plan_row) if plan_row is not None else None,
        "roster_sha256": roster_report["roster_sha256"],
        "n": roster_report["n"],
        "starts_per_task": roster_report["starts_per_task"],
        "audit_k": roster_report["audit_k"],
        "arms": list(ARMS),
        "primary_contrast": "F-X",
        "secondary_contrast": "F-L",
        "practical_margin": float(cfg["practical_margin"]),
        "alpha": float(ALPHA),
        "status": primary_status,
        "method": method,
        "confirmatory_verdict": confirmatory,
        "primary": primary,
        "secondary": secondary,
        "missingness": missingness,
        "bootstrap": bootstrap,
        "sensitivity": sensitivity,
        "missingness_bounds_sensitivity": _metric_bounds_sensitivity(roster, valid_arms, cfg, sigma),
        "flags": flags,
        "bootstrap_config": {"seed": cfg["bootstrap_seed"],
                             "replicates": cfg["bootstrap_replicates"]},
    }


def run_confirmation_analysis(audits: Mapping[str, Any], roster: Mapping[str, Any],
                              config: Mapping[str, Any], *,
                              plan_text: str | None = None,
                              repo_root: Path | str | None = None) -> dict[str, Any]:
    """Require the stage PLAN row before touching analysis inputs or emitting output."""
    if plan_text is not None:
        plan_row = check_stage_plan_row_text(plan_text)
        plan_row["source"] = "supplied_text"
    else:
        plan_row = require_stage_plan_row(repo_root)
        plan_row["source"] = "committed_HEAD"
    return analyze(audits, roster, config, plan_row=plan_row)


# --------------------------------------------------------------------------- synthetic checks

def _synthetic_plan_text() -> str:
    return (
        "## 10. Open decisions\n\n"
        "### 16 December 2026 — synthetic confirmation check (author)\n\n"
        "| ID | Decision |\n"
        "|---|---|\n"
        f"| {PLAN_ROW_ID} | Synthetic test row; no authority. |\n"
    )


def _synthetic_audits(roster: Mapping[str, Any], *, effect: float, variance: float,
                      task_override: Mapping[str, Any] | None = None) -> dict[str, Any]:
    sigma = {task: 1.0 for task in TASKS}
    starts = []
    campaigns = []
    task_override = task_override or {}
    for start in roster["starts"]:
        task = start["task"]
        seed = int(start["start_seed"])
        cfg_sha = hashlib.sha256(f"{task}:{seed}".encode()).hexdigest()
        seeds = list(start["audit_seeds"])
        start_runs = [{"seed": s, "metric": 0.0,
                       "run_sha256": hashlib.sha256(f"start:{seed}:{s}".encode()).hexdigest(),
                       "cached": False} for s in seeds]
        starts.append({"node": task, "start_seed": seed, "status": "COMPLETE",
                       "config_sha256": cfg_sha, "audit_seeds": seeds, "runs": start_runs})
        idx = int(start["order"])
        local = idx % int(roster["starts_per_task"])
        pattern = variance if local % 2 == 0 else -variance
        for arm in start["arm_order"]:
            spec = task_override.get(task, {})
            if arm == "F":
                delta = float(spec.get("F", effect)) + pattern
            elif arm == "X":
                delta = float(spec.get("X", 0.0)) + pattern * 0.0
            else:
                delta = float(spec.get("L", 0.1)) + pattern * 0.5
            if spec.get("constant_pair") is True and arm == "F":
                delta = float(spec.get("X", 0.0)) + float(spec.get("pair_effect", effect))
            runs = [{"seed": s, "delta": delta,
                     "start": {"metric": 0.0, "run_sha256": "a" * 64, "cached": False},
                     "final": {"metric": delta, "run_sha256": "b" * 64, "cached": False}}
                    for s in seeds]
            y_raw = math.fsum(r["delta"] for r in runs) / AUDIT_K
            campaigns.append({
                "campaign_id": start["campaign_id"], "arm": arm, "node": task,
                "start_seed": seed, "status": "COMPLETE", "error": None,
                "audit_seeds": seeds, "runs": runs, "y_raw": y_raw,
                "Y": y_raw / sigma[task], "start_config_sha256": cfg_sha,
                "start_config": {"run": "start"},
            })
    return {"schema": AUDIT_SCHEMA, "status": "COMPLETE", "k": AUDIT_K,
            "sigma": sigma, "starts": starts, "campaigns": campaigns,
            "failures": []}


def synthetic_checks() -> dict[str, Any]:
    roster = CR.build_confirmation_roster(112)
    plan_text = _synthetic_plan_text()
    base_config = {
        "schema": CONFIG_SCHEMA, "bootstrap_seed": 20261216,
        "bootstrap_replicates": 200, "practical_margin": PRACTICAL_MARGIN,
        "metric_bounds": {task: [0.0, 1.0] for task in TASKS},
        "metric_bounds_source": "synthetic fixture only",
    }
    results: dict[str, Any] = {}

    known = _synthetic_audits(roster, effect=0.5, variance=0.02)
    known_out = run_confirmation_analysis(known, roster, base_config, plan_text=plan_text)
    assert known_out["status"] == "OK"
    assert known_out["confirmatory_verdict"] == "POSITIVE"
    assert known_out["flags"]["primary_positive"] is True
    assert known_out["secondary"]["test"]["tested"] is True
    assert known_out["primary"]["ci95"][0] > 0
    results["known_effect"] = {"status": known_out["status"],
                               "verdict": known_out["confirmatory_verdict"],
                               "ci95": known_out["primary"]["ci95"]}

    no_effect = _synthetic_audits(roster, effect=0.0, variance=0.1)
    no_out = run_confirmation_analysis(no_effect, roster, base_config, plan_text=plan_text)
    assert no_out["status"] == "OK"
    assert no_out["confirmatory_verdict"] != "POSITIVE"
    assert no_out["primary"]["ci95"][0] <= 0.0 <= no_out["primary"]["ci95"][1]
    assert no_out["secondary"]["test"]["tested"] is False
    assert no_out["secondary"]["test"]["descriptive_only"] is True
    results["no_effect"] = {"status": no_out["status"],
                            "verdict": no_out["confirmatory_verdict"],
                            "ci95": no_out["primary"]["ci95"]}

    missing = _synthetic_audits(roster, effect=0.5, variance=0.02)
    first = roster["starts"][0]
    victim = first["campaign_id"]
    missing["campaigns"] = [r for r in missing["campaigns"]
                            if not (r["campaign_id"] == victim and r["arm"] == "F")]
    miss_out = run_confirmation_analysis(missing, roster, base_config, plan_text=plan_text)
    assert miss_out["status"] == "MISSING_PRIMARY"
    assert miss_out["confirmatory_verdict"] == "WITHHELD"
    assert miss_out["missingness"]["primary_missing_arms"] == 1
    assert miss_out["missingness"]["by_task_arm_cause"][first["task"]]["F"] == {"campaign_absent": 1}
    assert miss_out["missingness_bounds_sensitivity"]["computed"] is True
    assert miss_out["primary"]["theta"] is not None
    results["one_arm_missing"] = {
        "status": miss_out["status"], "verdict": miss_out["confirmatory_verdict"],
        "missingness": miss_out["missingness"]["by_task_arm_cause"],
    }

    degenerate = _synthetic_audits(roster, effect=0.5, variance=0.02,
                                   task_override={"digits_mlp": {
                                       "constant_pair": True, "X": 0.0, "pair_effect": 0.5}})
    deg_out = run_confirmation_analysis(degenerate, roster, base_config, plan_text=plan_text)
    assert deg_out["status"] == "DEGENERATE_PRIMARY"
    assert deg_out["confirmatory_verdict"] == "WITHHELD"
    assert "digits_mlp" in deg_out["flags"]["degenerate_tasks"]
    assert deg_out["primary"]["ci95"] is None
    results["one_task_degenerate"] = {
        "status": deg_out["status"], "verdict": deg_out["confirmatory_verdict"],
        "degenerate_tasks": deg_out["flags"]["degenerate_tasks"],
    }
    return {"schema": "paperb_a4_confirmation_synthetic_check/v1", "pass": True,
            "cases": results}


# --------------------------------------------------------------------------- CLI

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--audits", type=Path)
    ap.add_argument("--roster", type=Path)
    ap.add_argument("--config", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--repo-root", type=Path)
    ap.add_argument("--synthetic-check", action="store_true")
    args = ap.parse_args(argv)
    if args.synthetic_check:
        try:
            result = synthetic_checks()
        except (ConfirmationAnalysisError, CR.ConfirmationRosterError,
                AssertionError, KeyError, ValueError) as exc:
            print(f"STOP: synthetic check failed: {exc}")
            return 2
        print(json.dumps(result, indent=1, sort_keys=True))
        return 0
    if args.audits is None or args.roster is None or args.config is None:
        ap.error("--audits, --roster and --config are required unless --synthetic-check is given")
    try:
        plan_row = require_stage_plan_row(args.repo_root)
        roster = _strict_json(Path(args.roster).read_bytes(), "roster")
        config = _strict_json(Path(args.config).read_bytes(), "config")
        audits = _strict_json(Path(args.audits).read_bytes(), "audits")
        result = analyze(audits, roster, config, plan_row=plan_row)
        raw = _canonical(result)
        if args.out is not None:
            out = Path(args.out)
            out.parent.mkdir(parents=True, exist_ok=True)
            fd = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            try:
                os.write(fd, raw)
                os.fsync(fd)
            finally:
                os.close(fd)
        printed = {
            "status": result["status"], "confirmatory_verdict": result["confirmatory_verdict"],
            "primary_theta": result["primary"]["theta"], "primary_ci95": result["primary"]["ci95"],
            "secondary_holm_reject": result["secondary"]["test"]["holm_reject_at_0_05"],
            "out": None if args.out is None else str(args.out),
            "result_sha256": hashlib.sha256(raw).hexdigest(),
        }
    except (ConfirmationAnalysisError, CR.ConfirmationRosterError, OSError, ValueError) as exc:
        print(f"STOP: {exc}")
        return 2
    print(json.dumps(printed, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
