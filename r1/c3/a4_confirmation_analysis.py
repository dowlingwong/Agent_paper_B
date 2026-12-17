"""Frozen §4A confirmation analysis (local/20261216-19, tier 2).

Implements design sections 5-8 of the 16 Dec 2026 Science ruling for the locked
F-X branch (M and T omitted): equal-task mean F - X with the Welch-Satterthwaite
two-sided 95 % t interval, raw task units, task estimates, paired within-task
whole-start bootstrap sensitivity, leave-one-start-out, leave-one-task-out and
influential-loss sensitivities, the conditional F - L contrast with its one-test
Holm family, missingness reconciliation by task/arm/cause, worst/best bounds
only with prospective finite metric bounds, and the decision-language categories
with the 0.20 practical margin.

The program requires the confirmation stage's PLAN row and the sealed audit inputs
(audit records with SHA256SUMS, audit plan and digest, pinned constants and digest and
pins), reusing the variance summary's checks.  Public refusals and stored missingness
codes carry fixed codes only; diagnostic detail goes to a private file.  No output is
written on a refusal.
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

from r1.c3 import a4_audit_plan as AP
from r1.c3 import a4_confirmation_roster as CR
from r1.c3 import a4_variance_summary as VS
from r1.c3.a4_audit_runner import (SCHEMA as AUDIT_SCHEMA, K as AUDIT_K,
                                   sigma_from_constants)
from r1.c3.a4_reduced_x_fit import PRIMARY_TASKS

SCHEMA = "paperb_a4_confirmation_analysis/v1"
RECEIPT_SCHEMA = "paperb_a4_confirmation_analysis_receipt/v1"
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
REFUSAL_CODES = frozenset({
    "analysis_input_invalid",
    "audit_binding_invalid",
    "audit_campaign_identity_invalid",
    "audit_campaign_id_mismatch",
    "audit_campaign_invalid",
    "audit_campaign_not_in_roster",
    "audit_k_mismatch",
    "audit_reconciliation_failed",
    "audit_record_invalid",
    "audit_records_digest_invalid",
    "audit_records_digest_mismatch",
    "audit_schema_mismatch",
    "audit_sigma_invalid",
    "audit_sigma_mismatch",
    "audit_start_identity_invalid",
    "audit_start_invalid",
    "audit_start_not_in_roster",
    "audit_sums_invalid",
    "audit_sums_mismatch",
    "audit_sums_required",
    "bound_inputs_required",
    "config_bootstrap_replicates_invalid",
    "config_bootstrap_seed_invalid",
    "config_metric_bounds_invalid",
    "config_metric_bounds_source_invalid",
    "config_practical_margin_invalid",
    "config_schema_invalid",
    "constants_digest_invalid",
    "constants_digest_mismatch",
    "constants_invalid",
    "constants_pin_mismatch",
    "constants_required",
    "divergent_audit",
    "duplicate_audit_campaign",
    "duplicate_start_record",
    "input_json_invalid",
    "input_unavailable",
    "plan_digest_invalid",
    "plan_digest_mismatch",
    "plan_differs_from_committed_head",
    "plan_head_invalid",
    "plan_invalid",
    "plan_outside_roster",
    "plan_read_failed",
    "plan_required",
    "plan_roster_mismatch",
    "plan_row_empty_decision",
    "plan_row_exactly_one_required",
    "plan_text_invalid",
    "pins_required",
    "receipt_invalid",
    "roster_invalid",
})


class ConfirmationAnalysisError(ValueError):
    """A guard, config, roster, input record or analysis state was refused."""

    def __init__(self, code: str, detail: str = ""):
        self.code = str(code)
        self.detail = str(detail)
        super().__init__(self.code)


def _err(code: str, detail: str = "") -> ConfirmationAnalysisError:
    if code not in REFUSAL_CODES:
        detail = f"{code}: {detail}" if detail else str(code)
        code = "analysis_input_invalid"
    return ConfirmationAnalysisError(code, detail)


def _write_private(path: Path | str | None, text: str, scope: str = "confirmation") -> None:
    if path is None:
        return
    try:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        row = {"scope": scope, "error": text}
        fd = os.open(target, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
        try:
            os.write(fd, (json.dumps(row, sort_keys=True) + "\n").encode())
            os.fsync(fd)
        finally:
            os.close(fd)
    except OSError:
        pass


def _strict_json(raw: bytes, what: str):
    def pairs(items):
        out = {}
        for key, value in items:
            if key in out:
                raise _err("input_json_invalid", f"{what}: duplicate JSON key {key!r}")
            out[key] = value
        return out

    def constant(value):
        raise _err("input_json_invalid", f"{what}: non-finite JSON constant {value}")

    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=constant)
    except ConfirmationAnalysisError:
        raise
    except (UnicodeDecodeError, ValueError) as exc:
        raise _err("input_json_invalid", f"{what}: invalid strict JSON: {exc}") from exc


def _canonical(obj: Any) -> bytes:
    return (json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def _raw_json_bytes(obj: Any) -> bytes:
    return (json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()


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
        raise _err("plan_text_invalid", "PLAN text must be a string")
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
                raise _err("plan_row_empty_decision", f"PLAN row {PLAN_ROW_ID} has an empty decision")
            matches.append((line_no, decision))
    if len(matches) != 1:
        raise _err("plan_row_exactly_one_required",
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
            raise _err("plan_head_invalid", "checkout HEAD is not a 40-hex commit")
        committed = subprocess.run(["git", "-C", str(root), "show", f"{head}:docs/r1/PLAN.md"],
                                   capture_output=True, check=True).stdout
        worktree_plan = (root / "docs/r1/PLAN.md").read_bytes()
    except ConfirmationAnalysisError:
        raise
    except (OSError, subprocess.SubprocessError) as exc:
        raise _err("plan_read_failed", f"cannot read committed PLAN: {exc}") from exc
    if committed != worktree_plan:
        raise _err("plan_differs_from_committed_head", "PLAN differs from committed HEAD")
    result = check_stage_plan_row_text(committed.decode("utf-8"))
    result["head"] = head
    result["plan_sha256"] = hashlib.sha256(committed).hexdigest()
    return result


# --------------------------------------------------------------------------- config / input validation

def validate_config(config: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(config, Mapping) or config.get("schema") != CONFIG_SCHEMA:
        raise _err("config_schema_invalid", f"config schema must be {CONFIG_SCHEMA!r}")
    allowed = {"schema", "bootstrap_seed", "bootstrap_replicates", "practical_margin",
               "metric_bounds", "metric_bounds_source"}
    extra = set(config) - allowed
    if extra:
        raise _err("config_schema_invalid", f"config has unknown keys: {sorted(extra)}")
    seed = config.get("bootstrap_seed")
    if type(seed) is not int or seed < 0:
        raise _err("config_bootstrap_seed_invalid",
                   "config bootstrap_seed must be a non-negative integer")
    reps = config.get("bootstrap_replicates")
    if type(reps) is not int or reps < 1:
        raise _err("config_bootstrap_replicates_invalid",
                   "config bootstrap_replicates must be a positive integer")
    margin = config.get("practical_margin")
    if not _finite(margin) or not math.isclose(float(margin), PRACTICAL_MARGIN, rel_tol=0.0, abs_tol=1e-12):
        raise _err("config_practical_margin_invalid",
                   "config practical_margin must equal the design value 0.20")
    bounds = config.get("metric_bounds")
    clean_bounds = None
    if bounds is not None:
        if not isinstance(bounds, Mapping) or set(bounds) != set(TASKS):
            raise _err("config_metric_bounds_invalid",
                       "config metric_bounds must name exactly the seven tasks")
        clean_bounds = {}
        for task in TASKS:
            entry = bounds[task]
            if isinstance(entry, Mapping):
                if set(entry) != {"lo", "hi"}:
                    raise _err("config_metric_bounds_invalid",
                               f"metric_bounds[{task}] must be {{lo, hi}}")
                lo, hi = entry.get("lo"), entry.get("hi")
            elif isinstance(entry, (list, tuple)) and len(entry) == 2:
                lo, hi = entry
            else:
                raise _err("config_metric_bounds_invalid",
                           f"metric_bounds[{task}] must be [lo, hi] or {{lo, hi}}")
            if not _finite(lo) or not _finite(hi) or float(lo) >= float(hi):
                raise _err("config_metric_bounds_invalid",
                           f"metric_bounds[{task}] must have finite lo < hi")
            clean_bounds[task] = [float(lo), float(hi)]
    source = config.get("metric_bounds_source")
    if source is not None and not isinstance(source, str):
        raise _err("config_metric_bounds_source_invalid",
                   "config metric_bounds_source must be a string")
    return {
        "schema": CONFIG_SCHEMA,
        "bootstrap_seed": int(seed),
        "bootstrap_replicates": int(reps),
        "practical_margin": float(margin),
        "metric_bounds": clean_bounds,
        "metric_bounds_source": source,
    }


def _start_record_cause(start: Mapping[str, Any], meta: Mapping[str, Any]) -> str | None:
    """Use the variance summary's start-record checks (fixed public codes)."""
    if start.get("status") != "COMPLETE":
        return "start_audit_failed"
    if "audit_seeds" not in start or start.get("audit_seeds") is None:
        return "missing_start_audit_seeds"
    if not isinstance(start.get("audit_seeds"), list) or \
            list(start["audit_seeds"]) != meta["audit_seeds"]:
        return "start_audit_seeds_mismatch"
    if not VS._valid_digest(start.get("config_sha256")):
        return "start_audit_config_invalid"
    return None


def _arm_raw(rec: Mapping[str, Any], seeds: list[int]) -> float:
    """Raw audited mean after VS._verify_arm has validated all metrics and deltas."""
    raw = rec.get("y_raw")
    if VS._is_finite(raw):
        return float(raw)
    return math.fsum(float(run["final"]["metric"]) - float(run["start"]["metric"])
                     for run in rec["runs"]) / len(seeds)


def validate_inputs(audits: Mapping[str, Any], roster: Mapping[str, Any], *,
                    plan: Mapping[str, Any] | None = None,
                    plan_sha256: str | None = None,
                    audit_records_sha256: str | None = None,
                    audit_sums: Mapping[str, Any] | None = None,
                    constants: Mapping[str, Any] | None = None,
                    constants_sha256: str | None = None,
                    pins: Mapping[str, Any] | None = None) -> dict[str, Any]:
    try:
        roster_report = CR.check_confirmation_roster(roster)
    except CR.ConfirmationRosterError as exc:
        err = CR.ConfirmationRosterError("roster_invalid")
        err.detail = str(exc)
        raise err from exc
    if not isinstance(audits, Mapping):
        raise _err("audit_schema_mismatch", "audits must be a JSON object")
    if audits.get("schema") != AUDIT_SCHEMA:
        raise _err("audit_schema_mismatch", f"schema={audits.get('schema')!r}")
    if audits.get("k") != AUDIT_K:
        raise _err("audit_k_mismatch", f"k={audits.get('k')!r}")
    if not isinstance(plan, Mapping):
        raise _err("plan_required")
    if not VS._valid_digest(plan_sha256):
        raise _err("plan_digest_invalid", f"plan_sha256={plan_sha256!r}")
    if not VS._valid_digest(audit_records_sha256):
        raise _err("audit_records_digest_invalid",
                   f"audit_records_sha256={audit_records_sha256!r}")
    if not isinstance(audit_sums, Mapping):
        raise _err("audit_sums_required")
    if audit_sums.get("audit_records.json") != audit_records_sha256:
        raise _err("audit_sums_mismatch")
    for rel, digest in audit_sums.items():
        if not isinstance(rel, str) or not rel or rel.startswith("/") or \
                ".." in Path(rel).parts or not VS._valid_digest(digest):
            raise _err("audit_sums_invalid", f"entry={rel!r}")
    if not VS._valid_digest(constants_sha256):
        raise _err("constants_digest_invalid", f"constants_sha256={constants_sha256!r}")
    if not isinstance(constants, Mapping):
        raise _err("constants_required")
    if not isinstance(pins, Mapping) or not isinstance(pins.get("d3"), Mapping):
        raise _err("pins_required")
    pinned_constants = pins["d3"].get("constants") or {}
    if not isinstance(pinned_constants, Mapping) or \
            pinned_constants.get("sha256") != constants_sha256:
        raise _err("constants_pin_mismatch")
    if audits.get("plan_sha256") != plan_sha256:
        raise _err("plan_digest_mismatch", "audit records name a different plan sha256")
    if "plan_canonical_sha256" in audits:
        expected_canonical = hashlib.sha256(VS._canonical_bytes(plan)).hexdigest()
        if audits.get("plan_canonical_sha256") != expected_canonical:
            raise _err("plan_digest_mismatch", "plan canonical sha256 differs from the audit plan")
    try:
        plan_rows = VS._plan_rows(plan)
    except VS.VarianceSummaryError as exc:
        raise _err("plan_invalid", exc.detail or str(exc.code)) from exc
    try:
        pinned_sigma = sigma_from_constants(constants, TASKS)
    except Exception as exc:  # noqa: BLE001 - fixed public refusal
        raise _err("constants_invalid", str(exc)) from exc
    sigma = {task: float(pinned_sigma[task]) for task in TASKS}
    sigma_doc = audits.get("sigma")
    if sigma_doc is not None:
        if not isinstance(sigma_doc, Mapping) or set(sigma_doc) != set(TASKS):
            raise _err("audit_sigma_invalid", "audit sigma must name exactly the seven tasks")
        for task in TASKS:
            if not VS._is_finite(sigma_doc[task]) or float(sigma_doc[task]) <= 0:
                raise _err("audit_sigma_invalid", f"audit sigma[{task}] must be positive and finite")
            if float(sigma_doc[task]) != float(pinned_sigma[task]):
                raise _err("audit_sigma_mismatch",
                           f"audit sigma[{task}] differs from the pinned constant")

    expected: dict[tuple[tuple[str, int], str], dict[str, Any]] = {}
    for start in roster["starts"]:
        key = (str(start["task"]), int(start["start_seed"]))
        for arm in start["arm_order"]:
            expected[(key, str(arm))] = {
                "campaign_id": start["campaign_id"], "task": key[0],
                "start_seed": key[1], "arm": str(arm),
                "audit_seeds": [int(s) for s in start["audit_seeds"]],
            }
    plan_keys = {(str(v["task"]), int(v["start_seed"]), key[0])
                 for key, v in plan_rows.items()}
    roster_keys = {(str(meta["task"]), int(meta["start_seed"]), str(meta["campaign_id"]))
                   for meta in expected.values()}
    if plan_keys - roster_keys:
        raise _err("plan_outside_roster", "plan has campaigns outside the confirmation roster")
    starts_doc = audits.get("starts")
    if not isinstance(starts_doc, list):
        raise _err("audit_start_invalid", "audits.starts must be a list")
    starts_by_key: dict[tuple[str, int], Mapping[str, Any]] = {}
    roster_pairs = {(str(s["task"]), int(s["start_seed"])) for s in roster["starts"]}
    for row in starts_doc:
        if not isinstance(row, Mapping):
            raise _err("audit_start_invalid", "audit start record is not an object")
        seed_value = row.get("start_seed")
        if type(seed_value) is not int:
            raise _err("audit_start_invalid", "audit start record has a non-integer start_seed")
        node = row.get("node")
        if not isinstance(node, str) or node not in TASKS:
            raise _err("audit_start_identity_invalid", f"node={node!r}")
        key = (node, seed_value)
        if key in starts_by_key:
            raise _err("duplicate_start_record", f"key={key!r}")
        if key not in roster_pairs:
            raise _err("audit_start_not_in_roster", f"key={key!r}")
        starts_by_key[key] = row
    campaigns_doc = audits.get("campaigns")
    if not isinstance(campaigns_doc, list):
        raise _err("audit_campaign_invalid", "audits.campaigns must be a list")
    grouped: dict[tuple[tuple[str, int], str], Mapping[str, Any]] = {}
    for rec in campaigns_doc:
        if not isinstance(rec, Mapping):
            raise _err("audit_campaign_invalid", "audit campaign row is not an object")
        task = rec.get("node")
        seed = rec.get("start_seed")
        arm = rec.get("arm")
        if task not in TASKS or type(seed) is not int or arm not in ARMS:
            raise _err("audit_campaign_identity_invalid",
                       f"task={task!r} seed={seed!r} arm={arm!r}")
        key = ((str(task), int(seed)), str(arm))
        if key not in expected:
            raise _err("audit_campaign_not_in_roster", f"key={key!r}")
        if key in grouped:
            raise _err("duplicate_audit_campaign", f"key={key!r}")
        if rec.get("campaign_id") != expected[key]["campaign_id"]:
            raise _err("audit_campaign_id_mismatch", f"key={key!r}")
        grouped[key] = rec

    missing_by: dict[str, dict[str, dict[str, int]]] = {}
    by_cause: dict[str, int] = {}
    valid_arms: dict[tuple[str, int, str], dict[str, float]] = {}
    candidate_starts: dict[tuple[str, int, str], dict[int, float]] = {}

    def add_missing(task: str, arm: str, cause: str) -> None:
        code = VS._public_code(cause)
        missing_by.setdefault(task, {}).setdefault(arm, {})
        missing_by[task][arm][code] = missing_by[task][arm].get(code, 0) + 1
        by_cause[code] = by_cause.get(code, 0) + 1

    start_by_pair: dict[tuple[str, int], Mapping[str, Any]] = {}
    for start in roster["starts"]:
        task, seed = str(start["task"]), int(start["start_seed"])
        key = (task, seed)
        meta0 = expected[((task, seed), start["arm_order"][0])]
        start_rec = starts_by_key.get(key)
        start_cause = "start_audit_absent"
        if start_rec is not None:
            start_cause = _start_record_cause(start_rec, meta0)
        if start_cause is not None:
            for arm in start["arm_order"]:
                add_missing(task, arm, str(start_cause))
            continue
        assert start_rec is not None
        start_by_pair[key] = start_rec
        for arm in start["arm_order"]:
            meta = expected[(key, arm)]
            rec = grouped.get((key, arm))
            if rec is None:
                add_missing(task, arm, "campaign_absent")
                continue
            plan_row = plan_rows.get((str(meta["campaign_id"]), arm))
            if plan_row is None:
                add_missing(task, arm, "plan_entry_missing")
                continue
            if plan_row["task"] != task or plan_row["start_seed"] != seed or \
                    plan_row["audit_seeds"] != meta["audit_seeds"]:
                raise _err("plan_roster_mismatch", f"key={(task, seed, arm)!r}")
            try:
                cause, y_value, start_metrics = VS._verify_arm(
                    rec, meta["audit_seeds"], str(start_rec["config_sha256"]),
                    str(plan_row["start_sha"]), str(plan_row["final_sha"]),
                    float(pinned_sigma[task]))
            except VS.VarianceSummaryError as exc:
                code = "divergent_audit" if "divergent" in str(exc.code) else "audit_record_invalid"
                raise _err(code, exc.detail or str(exc.code)) from exc
            except Exception as exc:  # noqa: BLE001 - fixed public refusal
                raise _err("audit_record_invalid", repr(exc)) from exc
            if cause is not None:
                add_missing(task, arm, cause)
                continue
            valid_arms[(task, seed, arm)] = {
                "y_raw": _arm_raw(rec, meta["audit_seeds"]),
                "Y": float(y_value),
            }
            candidate_starts[(task, seed, arm)] = dict(start_metrics or {})

    # Start measurements must agree across all valid arms of one start.
    for start in roster["starts"]:
        task, seed = str(start["task"]), int(start["start_seed"])
        arms_present = [arm for arm in start["arm_order"]
                        if (task, seed, arm) in valid_arms]
        if len(arms_present) < 2:
            continue
        first_metrics = candidate_starts[(task, seed, arms_present[0])]
        mismatch = False
        for arm in arms_present[1:]:
            other = candidate_starts[(task, seed, arm)]
            if set(first_metrics) != set(other) or \
                    any(first_metrics[s] != other[s] for s in first_metrics):
                mismatch = True
                break
        if mismatch:
            for arm in arms_present:
                valid_arms.pop((task, seed, arm), None)
                add_missing(task, arm, "start_measurement_mismatch")

    if len(valid_arms) + int(sum(by_cause.values())) != len(expected):
        raise _err("audit_reconciliation_failed",
                   "internal arm reconciliation failed")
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
            "standard_error": None if variance is None or n < 2 else math.sqrt(variance / n),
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
        # Both arms of a start share the start configuration and the audit seeds, so
        # y_raw(F) - y_raw(X) = final(F) - final(X) lies within [-span, +span]
        # (a4_audit_runner records each run delta as final metric minus start metric).
        worst_raw_task = (math.fsum(observed) - n_missing * span) / total_starts_per_task
        best_raw_task = (math.fsum(observed) + n_missing * span) / total_starts_per_task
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
        "theta_worst_normalized": _q(math.fsum(worst_norm) / N_TASKS),
        "theta_best_normalized": _q(math.fsum(best_norm) / N_TASKS),
        "theta_worst_raw": _q(math.fsum(worst_raw) / N_TASKS),
        "theta_best_raw": _q(math.fsum(best_raw) / N_TASKS),
        "by_task": per_task,
    }


def _contrast_report(roster: Mapping[str, Any], valid_arms: Mapping[tuple[str, int, str], Mapping[str, float]],
                     arm_a: str, arm_b: str) -> dict[str, Any]:
    rows = _task_rows(roster, valid_arms, arm_a, arm_b, "Y")
    raw_rows = _task_rows(roster, valid_arms, arm_a, arm_b, "y_raw")
    inference = _inference(rows)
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
            "standard_error_raw": _q(raw_row["standard_error"]),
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
            "per_task": [
                {
                    "task": raw_row["task"],
                    "n_complete_pairs": raw_row["n"],
                    "mean_difference_raw": _q(raw_row["mean"]),
                    "sample_variance_raw": _q(raw_row["sample_variance"]),
                    "standard_error_raw": _q(raw_row["standard_error"]),
                }
                for raw_row in raw_rows
            ],
        },
        "n_complete_pairs_total": int(sum(r["n"] for r in rows)),
    }


def analyze(audits: Mapping[str, Any], roster: Mapping[str, Any],
            config: Mapping[str, Any], *, plan_row: Mapping[str, Any] | None = None,
            plan: Mapping[str, Any] | None = None,
            plan_sha256: str | None = None,
            audit_records_sha256: str | None = None,
            audit_sums: Mapping[str, Any] | None = None,
            constants: Mapping[str, Any] | None = None,
            constants_sha256: str | None = None,
            pins: Mapping[str, Any] | None = None) -> dict[str, Any]:
    cfg = validate_config(config)
    validated = validate_inputs(
        audits, roster, plan=plan, plan_sha256=plan_sha256,
        audit_records_sha256=audit_records_sha256, audit_sums=audit_sums,
        constants=constants, constants_sha256=constants_sha256, pins=pins)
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


def verify_bound_analysis(result_path: Path | str, receipt_path: Path | str, *,
                          root: Path | str | None = None) -> dict[str, Any]:
    """Verify the analysis result file against its bound receipt; refuse any change."""
    result = Path(result_path)
    receipt_p = Path(receipt_path)
    if result.is_symlink() or receipt_p.is_symlink():
        raise _err("receipt_invalid", "symlink in result or receipt")
    if not result.is_file() or not receipt_p.is_file():
        raise _err("receipt_invalid", "result or receipt missing")
    if root is not None:
        root_resolved = Path(root).resolve()
        for path in (result, receipt_p):
            resolved = path.resolve()
            if resolved != root_resolved and root_resolved not in resolved.parents:
                raise _err("receipt_invalid", "result or receipt outside root")
    try:
        receipt = _strict_json(receipt_p.read_bytes(), "receipt")
    except ConfirmationAnalysisError as exc:
        raise _err("receipt_invalid", exc.detail or exc.code) from exc
    if not isinstance(receipt, Mapping) or receipt.get("schema") != RECEIPT_SCHEMA:
        raise _err("receipt_invalid", "receipt schema")
    raw_path = receipt.get("result_path")
    if not isinstance(raw_path, str) or not raw_path or \
            Path(raw_path).resolve() != result.resolve():
        raise _err("receipt_invalid", "receipt result path differs")
    raw = result.read_bytes()
    if hashlib.sha256(raw).hexdigest() != receipt.get("result_sha256"):
        raise _err("receipt_invalid", "result digest differs from receipt")
    if receipt.get("result_schema") != SCHEMA:
        raise _err("receipt_invalid", "receipt result schema differs")
    for key in ("audit_records_sha256", "plan_sha256", "constants_sha256", "roster_sha256"):
        value = receipt.get(key)
        if not isinstance(value, str) or not _HEX64.fullmatch(value):
            raise _err("receipt_invalid", f"receipt {key} invalid")
    try:
        doc = _strict_json(raw, "result")
    except ConfirmationAnalysisError as exc:
        raise _err("receipt_invalid", exc.detail or exc.code) from exc
    if not isinstance(doc, Mapping) or doc.get("schema") != SCHEMA:
        raise _err("receipt_invalid", "result schema differs")
    return dict(receipt)


def run_confirmation_analysis(audits: Mapping[str, Any], roster: Mapping[str, Any],
                              config: Mapping[str, Any], *,
                              plan_text: str | None = None,
                              repo_root: Path | str | None = None,
                              plan: Mapping[str, Any] | None = None,
                              plan_sha256: str | None = None,
                              audit_records_sha256: str | None = None,
                              audit_sums: Mapping[str, Any] | None = None,
                              constants: Mapping[str, Any] | None = None,
                              constants_sha256: str | None = None,
                              pins: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """Require the stage PLAN row before touching bound analysis inputs or output."""
    if plan_text is not None:
        plan_row = check_stage_plan_row_text(plan_text)
        plan_row["source"] = "supplied_text"
    else:
        plan_row = require_stage_plan_row(repo_root)
        plan_row["source"] = "committed_HEAD"
    return analyze(audits, roster, config, plan_row=plan_row, plan=plan,
                   plan_sha256=plan_sha256, audit_records_sha256=audit_records_sha256,
                   audit_sums=audit_sums, constants=constants,
                   constants_sha256=constants_sha256, pins=pins)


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
            final_sha = hashlib.sha256(f"final:{task}:{seed}:{arm}".encode()).hexdigest()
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
                "final_config_sha256": final_sha, "sigma_node": sigma[task],
                "k": AUDIT_K,
            })
    return {"schema": AUDIT_SCHEMA, "status": "COMPLETE", "k": AUDIT_K,
            "sigma": sigma, "starts": starts, "campaigns": campaigns,
            "failures": [], "plan_sha256": "", "plan_canonical_sha256": ""}


def _synthetic_plan(roster: Mapping[str, Any], audits: Mapping[str, Any]) -> dict[str, Any]:
    by_key = {(str(r["node"]), int(r["start_seed"]), str(r["arm"])): r
              for r in audits.get("campaigns", [])}
    rows = []
    for start in roster["starts"]:
        for arm in start["arm_order"]:
            rec = by_key[(str(start["task"]), int(start["start_seed"]), str(arm))]
            start_sha = rec.get("start_config_sha256", "a" * 64)
            final_sha = rec.get("final_config_sha256", "b" * 64)
            rows.append({
                "campaign_id": start["campaign_id"], "arm": str(arm),
                "node": start["task"], "start_seed": int(start["start_seed"]),
                "audit_seeds": list(start["audit_seeds"]),
                "start_files_sha256": start_sha,
                "configs": [
                    {"role": "start", "config_sha256": start_sha,
                     "seeds": list(start["audit_seeds"]), "config": {"train.py": "X = 1\n"}},
                    {"role": "final", "config_sha256": final_sha,
                     "seeds": list(start["audit_seeds"]), "config": {"train.py": "X = 2\n"}},
                ],
            })
    return {"schema": AP.SCHEMA, "k": AP.K, "campaign_count": len(rows),
            "audit_seeds_source": "synthetic fixture", "campaigns": rows}


def _raw_json(obj: Any) -> bytes:
    return (json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()


def _synthetic_bundle(roster: Mapping[str, Any], audits: Mapping[str, Any]
                      ) -> tuple[dict[str, Any], dict[str, bytes]]:
    plan = _synthetic_plan(roster, audits)
    plan_raw = _raw_json(plan)
    plan_sha = hashlib.sha256(plan_raw).hexdigest()
    audits["plan_sha256"] = plan_sha
    audits["plan_canonical_sha256"] = hashlib.sha256(VS._canonical_bytes(plan)).hexdigest()
    audits_raw = _raw_json(audits)
    audits_sha = hashlib.sha256(audits_raw).hexdigest()
    sums = {"audit_records.json": audits_sha}
    constants = {"nodes": {task: {"sigma_node": 1.0} for task in TASKS}}
    constants_raw = _raw_json(constants)
    constants_sha = hashlib.sha256(constants_raw).hexdigest()
    pins = {"d3": {"constants": {"path": "constants.json", "sha256": constants_sha},
                   "nodes": list(TASKS)}}
    pins_raw = _raw_json(pins)
    roster_raw = _raw_json(roster)
    kwargs = {
        "plan": plan, "plan_sha256": plan_sha,
        "audit_records_sha256": audits_sha, "audit_sums": sums,
        "constants": constants, "constants_sha256": constants_sha, "pins": pins,
    }
    raws = {"plan": plan_raw, "audits": audits_raw, "constants": constants_raw,
            "pins": pins_raw, "roster": roster_raw}
    return kwargs, raws


def _synthetic_binding(roster: Mapping[str, Any], audits: Mapping[str, Any]) -> dict[str, Any]:
    return _synthetic_bundle(roster, audits)[0]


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
    known_kw = _synthetic_binding(roster, known)
    known_out = run_confirmation_analysis(known, roster, base_config,
                                          plan_text=plan_text, **known_kw)
    assert known_out["status"] == "OK"
    assert known_out["confirmatory_verdict"] == "POSITIVE"
    assert known_out["flags"]["primary_positive"] is True
    assert known_out["secondary"]["test"]["tested"] is True
    assert known_out["primary"]["ci95"][0] > 0
    results["known_effect"] = {"status": known_out["status"],
                               "verdict": known_out["confirmatory_verdict"],
                               "ci95": known_out["primary"]["ci95"]}

    no_effect = _synthetic_audits(roster, effect=0.0, variance=0.1)
    no_kw = _synthetic_binding(roster, no_effect)
    no_out = run_confirmation_analysis(no_effect, roster, base_config,
                                       plan_text=plan_text, **no_kw)
    assert no_out["status"] == "OK"
    assert no_out["confirmatory_verdict"] != "POSITIVE"
    assert no_out["primary"]["ci95"][0] <= 0.0 <= no_out["primary"]["ci95"][1]
    assert no_out["secondary"]["test"]["tested"] is False
    assert no_out["secondary"]["test"]["descriptive_only"] is True
    results["no_effect"] = {"status": no_out["status"],
                            "verdict": no_out["confirmatory_verdict"],
                            "ci95": no_out["primary"]["ci95"]}

    missing = _synthetic_audits(roster, effect=0.5, variance=0.02)
    missing_kw = _synthetic_binding(roster, missing)
    first = roster["starts"][0]
    victim = first["campaign_id"]
    missing["campaigns"] = [r for r in missing["campaigns"]
                            if not (r["campaign_id"] == victim and r["arm"] == "F")]
    miss_out = run_confirmation_analysis(missing, roster, base_config,
                                         plan_text=plan_text, **missing_kw)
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
    deg_kw = _synthetic_binding(roster, degenerate)
    deg_out = run_confirmation_analysis(degenerate, roster, base_config,
                                        plan_text=plan_text, **deg_kw)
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

def _exception_code(exc: BaseException) -> str:
    code = getattr(exc, "code", None)
    if isinstance(code, str) and code in REFUSAL_CODES:
        return code
    if isinstance(exc, CR.ConfirmationRosterError):
        return "roster_invalid"
    if isinstance(exc, VS.VarianceSummaryError):
        return "audit_binding_invalid"
    if isinstance(exc, OSError):
        return "input_unavailable"
    return "analysis_input_invalid"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--audits", "--audit-records", dest="audits", type=Path)
    ap.add_argument("--audit-sums", dest="audit_sums", type=Path)
    ap.add_argument("--roster", type=Path)
    ap.add_argument("--config", type=Path)
    ap.add_argument("--plan", "--audit-plan", dest="plan", type=Path)
    ap.add_argument("--plan-sha256", "--audit-plan-sha256", dest="plan_sha256")
    ap.add_argument("--constants", type=Path)
    ap.add_argument("--constants-sha256", "--constants-digest", dest="constants_sha256")
    ap.add_argument("--pins", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--receipt", type=Path)
    ap.add_argument("--private-errors", type=Path)
    ap.add_argument("--repo-root", type=Path)
    ap.add_argument("--synthetic-check", action="store_true")
    args = ap.parse_args(argv)
    if args.synthetic_check:
        try:
            result = synthetic_checks()
        except (ConfirmationAnalysisError, CR.ConfirmationRosterError,
                VS.VarianceSummaryError, AssertionError, KeyError, ValueError) as exc:
            print("STOP: synthetic_check_failed")
            return 2
        print(json.dumps(result, indent=1, sort_keys=True))
        return 0
    required = (args.audits, args.roster, args.config, args.plan, args.plan_sha256,
                args.constants, args.constants_sha256, args.pins)
    if any(value is None for value in required):
        print("STOP: bound_inputs_required")
        return 2
    if args.receipt is not None and args.out is None:
        print("STOP: receipt_invalid")
        return 2
    private = args.private_errors
    if private is None and args.out is not None:
        private = Path(str(args.out) + ".private_errors.jsonl")
    try:
        plan_row = require_stage_plan_row(args.repo_root)
        roster = _strict_json(Path(args.roster).read_bytes(), "roster")
        config = _strict_json(Path(args.config).read_bytes(), "config")
        audits_raw = Path(args.audits).read_bytes()
        audits_sha = hashlib.sha256(audits_raw).hexdigest()
        audits = _strict_json(audits_raw, "audits")
        sums_path = args.audit_sums if args.audit_sums is not None \
            else Path(args.audits).parent / "SHA256SUMS"
        try:
            sums = VS._parse_sums(sums_path)
        except VS.VarianceSummaryError as exc:
            code = "audit_sums_mismatch" if "mismatch" in str(exc.code) else "audit_sums_invalid"
            raise _err(code, exc.detail or str(exc.code)) from exc
        if sums.get(Path(args.audits).name) != audits_sha:
            raise _err("audit_sums_mismatch", "audit records digest differs from SHA256SUMS")
        plan_raw = Path(args.plan).read_bytes()
        if hashlib.sha256(plan_raw).hexdigest() != args.plan_sha256:
            raise _err("plan_digest_mismatch", "audit plan file digest differs from --plan-sha256")
        plan = _strict_json(plan_raw, "plan")
        constants_raw = Path(args.constants).read_bytes()
        if hashlib.sha256(constants_raw).hexdigest() != args.constants_sha256:
            raise _err("constants_digest_mismatch",
                       "constants file digest differs from --constants-sha256")
        constants = _strict_json(constants_raw, "constants")
        pins = _strict_json(Path(args.pins).read_bytes(), "pins")
        result = analyze(
            audits, roster, config, plan_row=plan_row, plan=plan,
            plan_sha256=args.plan_sha256, audit_records_sha256=audits_sha,
            audit_sums=sums, constants=constants,
            constants_sha256=args.constants_sha256, pins=pins)
        raw = _canonical(result)
        result_sha = hashlib.sha256(raw).hexdigest()
        if args.out is not None:
            out = Path(args.out)
            out.parent.mkdir(parents=True, exist_ok=True)
            fd = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            try:
                os.write(fd, raw)
                os.fsync(fd)
            finally:
                os.close(fd)
            if args.receipt is not None:
                receipt = {
                    "schema": RECEIPT_SCHEMA,
                    "result_path": str(out.resolve()),
                    "result_sha256": result_sha,
                    "result_schema": SCHEMA,
                    "audit_records_sha256": audits_sha,
                    "plan_sha256": args.plan_sha256,
                    "constants_sha256": args.constants_sha256,
                    "roster_sha256": roster.get("roster_sha256"),
                    "stage_plan_row": plan_row,
                }
                receipt_raw = _raw_json_bytes(receipt)
                try:
                    receipt_path = Path(args.receipt)
                    receipt_path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
                    fd = os.open(receipt_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                    try:
                        os.write(fd, receipt_raw)
                        os.fsync(fd)
                    finally:
                        os.close(fd)
                except OSError as exc:
                    raise _err("receipt_invalid", f"receipt write failed: {exc}") from exc
        printed = {
            "status": result["status"], "confirmatory_verdict": result["confirmatory_verdict"],
            "primary_theta": result["primary"]["theta"], "primary_ci95": result["primary"]["ci95"],
            "secondary_holm_reject": result["secondary"]["test"]["holm_reject_at_0_05"],
            "out": None if args.out is None else str(args.out),
            "result_sha256": result_sha,
        }
    except (ConfirmationAnalysisError, CR.ConfirmationRosterError, VS.VarianceSummaryError,
            OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        detail = getattr(exc, "detail", "") or str(exc)
        _write_private(private, detail)
        print(f"STOP: {_exception_code(exc)}")
        return 2
    print(json.dumps(printed, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
