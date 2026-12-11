"""D.3c outcome table, run accounting and descriptive analysis (C7).

ENGINEERING_ONLY until a signed D.3c pre-declaration and launch note bind this
module.  The module consumes the accepted v2-diff harness summary/ledger contract
and a Y-audit row produced by the D.3c audit unit.  It opens no label, test or
evaluation file and never reads a sealed tree.

The author has not yet chosen whether the shared baseline is charged inside
``W = 20`` (the accepted C2 harness behaviour) or is a separate setup charge
(the current draft proposal).  ``baseline_policy`` is therefore explicit and
required.  The separate policy uses one receipt per instance, forbids per-arm
baseline charges and accounts the shared setup once; neither policy is silently
selected.  ``verify_seed_policy`` is likewise explicit: A0 is verify-less,
controlled arms use either fresh per-call pairs or one authorized fixed pair per
instance.  Reusing a fixed pair instead of the draft's fresh per-call pairs, and
adapting the accepted C2 harness to the separate-baseline policy, remain
pre-launch author/engineering decisions.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import sys
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

import numpy as np

from r1.c3 import d3c_namespaces as N
from r1.c3.analysis_guard import refuse_sealed

STAGE = "D.3c"
SCHEMA = "r1_d3c_outcome/v1"
ANALYSIS_SCHEMA = "r1_d3c_analysis/v1"
ANALYSIS_KEYS = frozenset({"schema", "stage", "baseline_policy", "verify_seed_policy", "fixed_verify_pairs",
                           "bootstrap", "per_node", "coverage", "compute_and_mechanisms", "charges",
                           "shared_baseline_charges"})
CAMPAIGN_SCHEMA = "r1_d3c_campaign_input/v1"
CAMPAIGNS_SCHEMA = "r1_d3c_campaigns/v1"
AUDIT_SCHEMA = "r1_d3c_y_audit/v1"
SIGMA_SCHEMA = "r1_d3c_sigma_node/v1"
SIGMA_SOURCE_SCHEMA = "r1_d3c_sigma_source/v1"
BASELINE_SCHEMA = "r1_d3c_shared_baseline/v1"
VERIFY_SCHEMA = "trackg_d3c_verify/v1"
SUMMARY_SCHEMA = "trackg_v2_diff_campaign_summary/v1"
LEDGER_SCHEMA = "trackg_v2_diff_campaign_ledger/v1"
ARMS = ("A0", "A2", "A3", "A5")
NODES = N.NODES
NODE_METRIC_DIRECTIONS = {node: "maximize" for node in NODES}
INSTANCE_BLOCKS = N.INSTANCE_BLOCKS
W = 20
LLM_CALL_CAP = 80
AUDIT_K = 10
BOOT = 10_000
BASELINE_POLICIES = ("counted_in_w", "separate_shared_setup")
VERIFY_SEED_POLICIES = ("none", "per_call", "fixed_pair")
CONTRASTS = (("A2", "A0"), ("A3", "A2"), ("A5", "A2"), ("A3", "A0"), ("A5", "A0"))
SUMMARY_KEYS = frozenset({
    "schema", "worker_run_cap", "worker_runs", "worker_runs_remaining", "llm_call_cap", "llm_calls",
    "llm_calls_remaining", "proposal_cap", "proposals", "ended_on", "incumbent", "best",
})
CAMPAIGN_KEYS = frozenset({
    "schema", "arm", "node", "instance_seed", "gpu_model", "infra_attempts", "start_config_hash",
    "final_config_hash", "baseline_worker_runs", "compute", "summary", "ledger", "metric_direction",
    "verify_seed_policy", "verify_seeds", "verify_call_index",
})
COMPUTE_KEYS = frozenset({
    "worker_seconds", "baseline_worker_seconds", "proposer_gpu_seconds", "sidecar_gpu_seconds",
    "controller_seconds", "wall_seconds",
})
AUDIT_KEYS = frozenset({
    "schema", "campaign_id", "start_config_hash", "final_config_hash", "audit_seeds",
    "start_metrics", "final_metrics", "worker_seconds", "gpu_model",
})
SIGMA_KEYS = frozenset({"schema", "source_sha256", "values"})
BASELINE_KEYS = frozenset({"schema", "node", "instance_seed", "instance_id", "config_hash", "metric",
                           "worker_runs", "worker_seconds", "gpu_model"})
TABLE_KEYS = frozenset({
    "schema", "stage", "arms", "nodes", "instances_per_node", "worker_run_budget", "proposer_call_cap",
    "memory_mode", "audit_k", "baseline_policy", "verify_seed_policy", "fixed_verify_pairs", "sigma_node",
    "shared_baselines", "rows",
})
ROW_KEYS = frozenset({
    "campaign_id", "stage", "arm", "node", "instance_id", "instance_seed", "memory_mode", "status",
    "y_raw", "worker_runs", "baseline_worker_runs", "trial_worker_runs", "verify_worker_runs",
    "llm_calls", "proposals", "ended_on", "audit_seeds", "start_config_hash", "final_config_hash",
    "gpu_model", "infra_attempts", "audit_worker_seconds", *COMPUTE_KEYS, "executes", "skips",
    "verifies", "keeps", "invalid_proposals", "failed_proposals", "duplicates_proposed", "duplicates_executed",
    "rule_skips", "value_skips", "distinct_configs_executed", "unfundable", "terminal_no_run", "metric_direction",
    "verify_seed_policy",
})
MECHANISM_KEYS = (
    "executes", "skips", "verifies", "keeps", "invalid_proposals", "failed_proposals", "duplicates_proposed",
    "duplicates_executed", "rule_skips", "value_skips", "distinct_configs_executed", "unfundable", "terminal_no_run",
)
_HEX64 = re.compile(r"[0-9a-f]{64}")
_FORBIDDEN_NAME = re.compile(r"(label|evaluation|eval_block|test_block|_test\.|split|sealed)", re.I)
_MAX_BYTES = 64 * 1024 * 1024


class D3COutcomeError(ValueError):
    """A fail-closed C7 refusal; no output is written."""


def _is_int(value: Any) -> bool:
    return type(value) is int


def _is_num(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def _hex64(value: Any) -> bool:
    return isinstance(value, str) and _HEX64.fullmatch(value) is not None


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _json_bytes(value: Any) -> bytes:
    return (json.dumps(value, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()


def _safe_path(path: str | Path) -> Path:
    path = Path(path)
    try:
        refuse_sealed(path)
    except RuntimeError as exc:
        raise D3COutcomeError("r1_sealed paths are never C7 inputs or outputs") from exc
    if _FORBIDDEN_NAME.search(path.name):
        raise D3COutcomeError("C7 refuses label, test, evaluation, split and sealed file names")
    return path


def _read_bytes(path: str | Path) -> bytes:
    path = _safe_path(path)
    if not path.is_file() or path.is_symlink():
        raise D3COutcomeError(f"C7 byte input is absent or not a regular file: {path}")
    if path.stat().st_size > _MAX_BYTES:
        raise D3COutcomeError("C7 byte input is too large")
    try:
        return path.read_bytes()
    except OSError as exc:
        raise D3COutcomeError(f"cannot read C7 byte input {path}") from exc


def _read_json(path: str | Path) -> Any:
    path = _safe_path(path)
    if not path.is_file() or path.is_symlink():
        raise D3COutcomeError(f"C7 JSON input is absent or not a regular file: {path}")
    if path.stat().st_size > _MAX_BYTES:
        raise D3COutcomeError("C7 JSON input is too large")
    try:
        return json.loads(path.read_text())
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise D3COutcomeError(f"cannot read C7 JSON input {path}") from exc


def _read_jsonl(path: str | Path) -> list[dict]:
    path = _safe_path(path)
    if not path.is_file() or path.is_symlink():
        raise D3COutcomeError(f"C7 JSONL input is absent or not a regular file: {path}")
    if path.stat().st_size > _MAX_BYTES:
        raise D3COutcomeError("C7 JSONL input is too large")
    try:
        rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise D3COutcomeError(f"cannot read C7 JSONL input {path}") from exc
    if any(not isinstance(row, dict) for row in rows):
        raise D3COutcomeError("every C7 JSONL row must be an object")
    return rows


def _write_json(value: Any, path: str | Path) -> Path:
    path = _safe_path(path)
    if path.suffix != ".json":
        raise D3COutcomeError("C7 output must be a .json file")
    data = _json_bytes(value)
    if len(data) > _MAX_BYTES:
        raise D3COutcomeError("C7 output is too large")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
    except BaseException:
        path.unlink(missing_ok=True)
        raise
    return path


def instance_id(node: str, instance_seed: int) -> str:
    if node not in INSTANCE_BLOCKS or type(instance_seed) is not int or \
            not INSTANCE_BLOCKS[node][0] <= instance_seed <= INSTANCE_BLOCKS[node][1]:
        raise D3COutcomeError("D.3c node/instance seed is outside the declared roster")
    return f"{node}__s{instance_seed}"


def campaign_id(arm: str, node: str, instance_seed: int) -> str:
    if arm not in ARMS:
        raise D3COutcomeError("D.3c arm is outside A0/A2/A3/A5")
    return f"d3c:{arm}:{instance_id(node, instance_seed)}"


def _check_policy(policy: str) -> None:
    if policy not in BASELINE_POLICIES:
        raise D3COutcomeError(f"baseline_policy must be one of {BASELINE_POLICIES}")


def _check_sigma(sigma: Any, sigma_source: bytes | None = None) -> dict:
    if not isinstance(sigma, dict) or set(sigma) != SIGMA_KEYS or sigma.get("schema") != SIGMA_SCHEMA or \
            not _hex64(sigma.get("source_sha256")) or not isinstance(sigma.get("values"), dict) or \
            set(sigma["values"]) != set(NODES):
        raise D3COutcomeError("D.3c sigma object has the wrong schema, source pin or node set")
    if any(not _is_num(sigma["values"][node]) or float(sigma["values"][node]) <= 0 for node in NODES):
        raise D3COutcomeError("every D.3c sigma_node must be finite and positive")
    if sigma_source is not None:
        if not isinstance(sigma_source, bytes) or _sha(sigma_source) != sigma["source_sha256"]:
            raise D3COutcomeError("D.3c sigma source bytes differ from the pinned SHA-256")
        try:
            source = json.loads(sigma_source)
        except (UnicodeError, json.JSONDecodeError) as exc:
            raise D3COutcomeError("D.3c sigma source is not valid JSON") from exc
        if not isinstance(source, dict) or set(source) != {"schema", "values"} or \
                source.get("schema") != SIGMA_SOURCE_SCHEMA or source.get("values") != sigma["values"]:
            raise D3COutcomeError("D.3c sigma source values differ from the outcome table")
    return sigma


def _check_shared_baselines(rows: list[dict], baseline_policy: str) -> list[dict]:
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise D3COutcomeError("D.3c shared baselines must be a list of objects")
    if baseline_policy == "counted_in_w":
        if rows:
            raise D3COutcomeError("counted_in_w tables must not carry shared baseline receipts")
        return []
    expected = [(node, seed) for node in NODES
                for seed in range(INSTANCE_BLOCKS[node][0], INSTANCE_BLOCKS[node][1] + 1)]
    if [(row.get("node"), row.get("instance_seed")) for row in rows] != expected:
        raise D3COutcomeError("separate_shared_setup needs exactly one ordered baseline receipt per instance")
    for baseline in rows:
        if not isinstance(baseline, dict) or set(baseline) != BASELINE_KEYS or \
                baseline.get("schema") != BASELINE_SCHEMA or baseline["instance_id"] != \
                instance_id(baseline["node"], baseline["instance_seed"]) or not _hex64(baseline["config_hash"]) or \
                not _is_num(baseline["metric"]) or not _is_int(baseline["worker_runs"]) or \
                baseline["worker_runs"] < 1 or not _is_num(baseline["worker_seconds"]) or \
                float(baseline["worker_seconds"]) < 0 or not isinstance(baseline["gpu_model"], str) or \
                not baseline["gpu_model"].strip():
            raise D3COutcomeError("D.3c shared baseline receipt is malformed")
    return rows


def _check_fixed_verify_pairs(policy: str, pairs: Any) -> dict:
    if policy == "per_call":
        if pairs != {}:
            raise D3COutcomeError("per_call tables must not carry fixed verify pairs")
        return {}
    if policy != "fixed_pair" or not isinstance(pairs, dict):
        raise D3COutcomeError("fixed_pair tables need an instance-to-pair mapping")
    expected = {f"{node}__s{seed}" for node in NODES
                for seed in range(INSTANCE_BLOCKS[node][0], INSTANCE_BLOCKS[node][1] + 1)}
    if set(pairs) != expected:
        raise D3COutcomeError("fixed verify pairs must cover exactly the 36 D.3c instances")
    for instance, value in pairs.items():
        node, seed_text = instance.rsplit("__s", 1)
        seed = int(seed_text)
        if not isinstance(value, list) or len(value) != 3 or not _is_int(value[0]) or \
                not 1 <= value[0] <= LLM_CALL_CAP or not _is_int(value[1]) or not _is_int(value[2]):
            raise D3COutcomeError("fixed verify pair entry is malformed")
        if value[1:] != [N.verify_seed(seed, value[0], 0), N.verify_seed(seed, value[0], 1)]:
            raise D3COutcomeError("fixed verify pair is outside the authorized instance namespace")
    return pairs


def _check_compute(compute: Any) -> dict:
    if not isinstance(compute, dict) or set(compute) != COMPUTE_KEYS or \
            any(not _is_num(compute[key]) or float(compute[key]) < 0 for key in COMPUTE_KEYS):
        raise D3COutcomeError("D.3c compute charges must be exactly the six finite non-negative fields")
    return compute


def _check_summary(summary: Any, *, production: bool = True) -> dict:
    if not isinstance(summary, dict) or set(summary) != SUMMARY_KEYS or summary.get("schema") != SUMMARY_SCHEMA:
        raise D3COutcomeError("D.3c campaign summary does not use the accepted v2-diff schema")
    for key in ("worker_run_cap", "worker_runs", "worker_runs_remaining", "llm_call_cap", "llm_calls",
                "llm_calls_remaining", "proposal_cap", "proposals"):
        if not _is_int(summary[key]):
            raise D3COutcomeError(f"D.3c campaign summary {key} must be an integer")
    if production and (summary["worker_run_cap"] != W or summary["llm_call_cap"] != LLM_CALL_CAP or
                       summary["proposal_cap"] < LLM_CALL_CAP):
        raise D3COutcomeError("D.3c campaign summary caps differ from W=20 and the 80-call cap")
    if summary["worker_run_cap"] < 0 or summary["llm_call_cap"] < 0 or summary["proposal_cap"] < 0 or \
            summary["worker_runs"] < 0 or summary["llm_calls"] < 0 or \
            summary["worker_runs_remaining"] != summary["worker_run_cap"] - summary["worker_runs"] or \
            summary["llm_calls_remaining"] != summary["llm_call_cap"] - summary["llm_calls"] or \
            summary["proposals"] > summary["llm_calls"]:
        raise D3COutcomeError("D.3c campaign summary counters are inconsistent")
    if summary["ended_on"] not in ("worker_runs", "llm_call_cap", "no_fundable_candidate"):
        raise D3COutcomeError("D.3c campaign summary ended_on is invalid")
    if not isinstance(summary["incumbent"], str) or not summary["incumbent"] or \
            not (summary["best"] is None or _is_num(summary["best"])):
        raise D3COutcomeError("D.3c campaign summary incumbent/best is malformed")
    return summary


def _run_records(entry: Mapping[str, Any]) -> list[dict]:
    runs = entry.get("runs")
    if not isinstance(runs, list) or any(not isinstance(row, dict) for row in runs):
        raise D3COutcomeError("D.3c ledger entry runs must be a list of objects")
    return runs


def _executed(records: Iterable[Mapping[str, Any]]) -> int:
    return sum(1 for row in records if row.get("executed") is True)


def _entry_config(entry: Mapping[str, Any]) -> str | None:
    records = entry.get("runs")
    if isinstance(records, list):
        for record in reversed(records):
            if isinstance(record, dict) and record.get("executed") is True and \
                    isinstance(record.get("code_state_sha256"), str) and record["code_state_sha256"]:
                return record["code_state_sha256"]
    return None


def _check_outcome(decision: str, outcome: Any, *, ran: bool) -> None:
    if isinstance(outcome, Mapping) and "code_state_sha256" in outcome:
        raise D3COutcomeError("D.3c final_outcome must not carry a configuration hash outside the run record")
    if not ran:
        if outcome is not None:
            raise D3COutcomeError("a non-executed D.3c proposal must not carry a final outcome")
        return
    if decision == "worker_runs" and outcome is None:
        return
    if not isinstance(outcome, Mapping):
        raise D3COutcomeError("an executed D.3c proposal needs a final outcome")
    expected = {"baseline": "ok", "kept": "ok", "discarded": "ok", "discarded_divergent": "divergent",
                "infrastructure_failure_final": "infrastructure_failure", "no_fundable_candidate": "ok",
                "llm_call_cap": "ok"}
    if decision == "worker_runs":
        if outcome.get("kind") not in ("ok", "infrastructure_failure"):
            raise D3COutcomeError("worker_runs terminal outcome kind is invalid")
    elif outcome.get("kind") != expected.get(decision):
        raise D3COutcomeError(f"D.3c decision {decision!r} is incompatible with its outcome kind")


def _check_verify(verify: Any, step: int, instance_seed: int, *, verify_seed_policy: str,
                  declared_verify_seeds: Any, production: bool = True) -> None:
    keys = {"schema", "r", "seeds", "planned_runs", "runs", "pairs", "charged_worker_runs", "complete"}
    if not isinstance(verify, dict) or set(verify) != keys or verify.get("schema") != VERIFY_SCHEMA or \
            verify.get("complete") is not True or verify.get("r") != 2 or verify.get("charged_worker_runs") != 4:
        raise D3COutcomeError("malformed or incomplete D.3c verify block does not use the accepted complete r=2 schema")
    seeds = verify.get("seeds")
    if not isinstance(seeds, list) or len(seeds) != 2 or any(type(seed) is not int for seed in seeds) or \
            not seeds[0] < seeds[1]:
        raise D3COutcomeError("D.3c verify seeds must be two strictly increasing integers")
    if production and verify_seed_policy == "per_call" and \
            seeds != [N.verify_seed(instance_seed, step, 0), N.verify_seed(instance_seed, step, 1)]:
        raise D3COutcomeError("D.3c verify seeds differ from the declared instance/call namespace")
    if production and verify_seed_policy == "fixed_pair" and seeds != declared_verify_seeds:
        raise D3COutcomeError("D.3c verify seeds differ from the campaign's declared fixed pair")
    planned, runs, pairs = verify.get("planned_runs"), verify.get("runs"), verify.get("pairs")
    if not isinstance(planned, list) or len(planned) != 4 or not isinstance(runs, list) or len(runs) != 4 or \
            not isinstance(pairs, list) or len(pairs) != 2:
        raise D3COutcomeError("D.3c verify needs four planned/actual runs and two pairs")
    expected = []
    prefixes = set()
    for index in range(4):
        pair_index, role_index = divmod(index, 2)
        pair_number, seed = pair_index + 1, seeds[pair_index]
        role = "candidate" if role_index == 0 else "incumbent"
        run = planned[index]
        if not isinstance(run, dict) or set(run) != {"run_id", "pair_index", "seed", "role"}:
            raise D3COutcomeError("D.3c verify planned run is malformed")
        match = re.fullmatch(r"(.+)_verify_([ci])([12])", run["run_id"]) if isinstance(run["run_id"], str) else None
        if match is None or match.group(2) != ("c" if role == "candidate" else "i") or \
                match.group(3) != str(pair_number) or run["pair_index"] != pair_number or \
                run["seed"] != seed or run["role"] != role:
            raise D3COutcomeError("D.3c verify planned runs do not bind the declared pairs")
        prefixes.add(match.group(1))
        expected.append(run)
    if len(prefixes) != 1 or next(iter(prefixes)) != f"s{step:03d}":
        raise D3COutcomeError("D.3c verify planned runs do not share the campaign step prefix")
    by_id = {row.get("run_id"): row for row in runs if isinstance(row, dict)}
    if len(by_id) != 4:
        raise D3COutcomeError("D.3c verify actual run IDs are duplicated or malformed")
    for pair_index, pair in enumerate(pairs, start=1):
        if not isinstance(pair, dict) or set(pair) != {"seed", "candidate", "incumbent", "candidate_value",
                                                       "incumbent_value", "delta"} or pair["seed"] != seeds[pair_index - 1]:
            raise D3COutcomeError("D.3c verify pair is malformed or names another seed")
        for role, planned_index in (("candidate", 2 * (pair_index - 1)), ("incumbent", 2 * (pair_index - 1) + 1)):
            record = pair[role]
            planned_run = expected[planned_index]
            if not isinstance(record, dict) or record.get("run_id") != planned_run["run_id"] or \
                    record.get("executed") is not True or record.get("charged_worker_run") is not True or \
                    record.get("verify_role") != role or record.get("verify_pair") != pair_index or \
                    record.get("verify_seed") != planned_run["seed"] or by_id.get(planned_run["run_id"]) != record:
                raise D3COutcomeError("D.3c verify pair record is not bound to its planned charged run")
            record_seeds = record.get("seeds")
            if not isinstance(record_seeds, Mapping) or record_seeds.get("train") != planned_run["seed"] or \
                    record_seeds.get("split") != planned_run["seed"]:
                raise D3COutcomeError("D.3c verify pair record does not use the declared seed")
            outcome = record.get("outcome")
            value = pair["candidate_value"] if role == "candidate" else pair["incumbent_value"]
            if not isinstance(outcome, Mapping) or outcome.get("kind") not in {"ok", "divergent"}:
                raise D3COutcomeError("completed D.3c verify cannot contain an infrastructure outcome")
            if outcome.get("kind") == "ok":
                if not _is_num(value) or outcome.get("value") != value:
                    raise D3COutcomeError("D.3c verify pair value does not match its ok run record")
            elif value is not None:
                raise D3COutcomeError("a divergent D.3c verify run must have no comparison value")
        if (pair["candidate_value"] is None) != (pair["incumbent_value"] is None) or \
                (pair["delta"] is None) != (pair["candidate_value"] is None or pair["incumbent_value"] is None):
            raise D3COutcomeError("D.3c verify delta requires both finite candidate and incumbent values")
        if pair["candidate_value"] is not None and pair["delta"] != pair["candidate_value"] - pair["incumbent_value"]:
            raise D3COutcomeError("D.3c verify delta must equal candidate minus incumbent")


def _account_campaign(campaign: Mapping[str, Any], baseline_policy: str, *, production: bool = True) -> dict:
    """Validate one raw harness campaign and derive C7 accounting without deciding termination."""
    _check_policy(baseline_policy)
    if not isinstance(campaign, dict) or set(campaign) != CAMPAIGN_KEYS or campaign.get("schema") != CAMPAIGN_SCHEMA:
        raise D3COutcomeError("D.3c campaign input has the wrong schema or keys")
    arm, node, seed = campaign["arm"], campaign["node"], campaign["instance_seed"]
    cid = campaign_id(arm, node, seed)
    if campaign.get("verify_seed_policy") not in VERIFY_SEED_POLICIES:
        raise D3COutcomeError(f"{cid}: verify_seed_policy must be none, per_call or fixed_pair")
    declared_verify_seeds = campaign.get("verify_seeds")
    verify_call_index = campaign.get("verify_call_index")
    if arm == "A0":
        if campaign["verify_seed_policy"] != "none" or declared_verify_seeds is not None or verify_call_index is not None:
            raise D3COutcomeError(f"{cid}: A0 is verify-less and cannot declare verify seeds")
    elif campaign["verify_seed_policy"] == "none":
        raise D3COutcomeError(f"{cid}: controlled arms need per_call or fixed_pair verify seeds")
    if campaign["verify_seed_policy"] == "fixed_pair":
        if not isinstance(declared_verify_seeds, list) or len(declared_verify_seeds) != 2 or \
                any(type(seed) is not int for seed in declared_verify_seeds) or \
                not declared_verify_seeds[0] < declared_verify_seeds[1] or \
                not _is_int(verify_call_index) or not 1 <= verify_call_index <= LLM_CALL_CAP:
            raise D3COutcomeError(f"{cid}: fixed_pair verify seeds/call index are malformed")
        if declared_verify_seeds != [N.verify_seed(seed, verify_call_index, 0),
                                     N.verify_seed(seed, verify_call_index, 1)]:
            raise D3COutcomeError(f"{cid}: fixed_pair verify seeds are outside the authorized instance namespace")
    elif campaign["verify_seed_policy"] == "per_call" and \
            (declared_verify_seeds is not None or verify_call_index is not None):
        raise D3COutcomeError(f"{cid}: per_call verify seeds must be derived, not separately declared")
    if campaign.get("metric_direction") != NODE_METRIC_DIRECTIONS[node]:
        raise D3COutcomeError(f"{cid}: metric_direction differs from the pinned node specification")
    if not isinstance(campaign["gpu_model"], str) or not campaign["gpu_model"].strip() or \
            len(campaign["gpu_model"]) > 128:
        raise D3COutcomeError(f"{cid}: gpu_model must be a non-empty short string")
    if not _is_int(campaign["infra_attempts"]) or campaign["infra_attempts"] < 1 or \
            not _is_int(campaign["baseline_worker_runs"]) or campaign["baseline_worker_runs"] < 0 or \
            not _hex64(campaign["start_config_hash"]) or not _hex64(campaign["final_config_hash"]):
        raise D3COutcomeError(f"{cid}: metadata, baseline charge or config hashes are malformed")
    compute = _check_compute(campaign["compute"])
    if baseline_policy == "separate_shared_setup" and (campaign["baseline_worker_runs"] != 0 or
            float(compute["baseline_worker_seconds"]) != 0):
        raise D3COutcomeError(f"{cid}: separate_shared_setup campaigns must not carry baseline charges")
    if arm != "A5" and float(compute["sidecar_gpu_seconds"]) != 0:
        raise D3COutcomeError(f"{cid}: only A5 may charge sidecar GPU time")
    if arm == "A0" and float(compute["controller_seconds"]) != 0:
        raise D3COutcomeError(f"{cid}: A0 has no controller charge")
    summary = _check_summary(campaign["summary"], production=production)
    ledger = campaign["ledger"]
    if not isinstance(ledger, list) or any(not isinstance(entry, dict) for entry in ledger):
        raise D3COutcomeError(f"{cid}: ledger must be a list of objects")
    for entry in ledger:
        if entry.get("schema") != LEDGER_SCHEMA or not _is_int(entry.get("step")) or entry["step"] < 0 or \
                not isinstance(entry.get("decision"), str):
            raise D3COutcomeError(f"{cid}: malformed ledger entry")
        if entry["decision"].startswith("stop_"):
            raise D3COutcomeError(f"{cid}: a stopped campaign cannot enter an outcome table")
        if arm == "A0" and entry.get("verify") is not None:
            raise D3COutcomeError(f"{cid}: A0 cannot carry a verify block")

    baseline = [entry for entry in ledger if entry["step"] == 0]
    summaries = [entry for entry in ledger if entry["decision"] == "campaign_summary"]
    proposals = [entry for entry in ledger if entry["step"] >= 1 and entry["decision"] != "campaign_summary"]
    if baseline_policy == "separate_shared_setup" and baseline:
        raise D3COutcomeError(f"{cid}: separate_shared_setup campaigns must reference the shared receipt, not a baseline ledger entry")
    if (baseline_policy == "counted_in_w" and len(baseline) != 1) or len(baseline) > 1 or \
            (baseline and baseline[0]["decision"] != "baseline") or len(summaries) != 1 or \
            summaries[0]["step"] != summary["proposals"] or summaries[0].get("summary") != summary or \
            ledger[-1] is not summaries[0] or (baseline and ledger[0] is not baseline[0]):
        raise D3COutcomeError(f"{cid}: ledger needs one baseline and one exact final summary")
    if [entry["step"] for entry in proposals] != list(range(1, summary["proposals"] + 1)):
        raise D3COutcomeError(f"{cid}: proposal ledger steps are not exactly 1..proposals in order")
    baseline_runs = _executed(_run_records(baseline[0])) if baseline else campaign["baseline_worker_runs"]
    if baseline_runs != campaign["baseline_worker_runs"]:
        raise D3COutcomeError(f"{cid}: baseline worker-run charge differs from its ledger entry")
    if baseline_policy == "counted_in_w" and baseline_runs < 1:
        raise D3COutcomeError(f"{cid}: counted_in_w requires an executed baseline")
    if baseline and _entry_config(baseline[0]) != campaign["start_config_hash"]:
        raise D3COutcomeError(f"{cid}: start configuration hash differs from the baseline ledger state")
    if baseline:
        _check_outcome("baseline", baseline[0].get("final_outcome"), ran=baseline_runs > 0)
    if summary["ended_on"] == "no_fundable_candidate" and \
            (not proposals or proposals[-1]["decision"] != "no_fundable_candidate"):
        raise D3COutcomeError(f"{cid}: no_fundable_candidate is not the final ledger decision")

    trial_runs = verify_runs = executes = skips = verifies = keeps = invalid = unfundable = failed = terminal_no_run = 0
    duplicates_proposed = duplicates_executed = rule_skips = value_skips = 0
    configs: set[str] = set()
    last_kept_config = None
    for entry in proposals:
        records = _run_records(entry)
        ran = _executed(records)
        trial_runs += ran
        executes += ran > 0
        rule = entry.get("rule_layer") if isinstance(entry.get("rule_layer"), dict) else {}
        rule_action = rule.get("action")
        decision = entry["decision"]
        _check_outcome(decision, entry.get("final_outcome"), ran=ran)
        ran_decisions = {"kept", "discarded", "discarded_divergent", "infrastructure_failure_final",
                         "no_fundable_candidate", "llm_call_cap", "worker_runs"}
        no_run_decisions = {"skipped", "invalid_proposal", "llm_call_cap", "worker_runs"}
        if ran:
            if decision not in ran_decisions or rule_action == "skip":
                raise D3COutcomeError(f"{cid}: executed proposal has an invalid decision/rule combination")
        else:
            if decision not in no_run_decisions and not (decision.startswith("not_run_") and rule_action == "skip"):
                raise D3COutcomeError(f"{cid}: non-executed proposal has an invalid decision/rule combination")
            if rule_action == "execute":
                raise D3COutcomeError(f"{cid}: a non-executed proposal cannot carry an execute rule")
        is_skip = decision == "skipped" or rule_action == "skip"
        skips += is_skip
        invalid += decision == "invalid_proposal"
        terminal_no_run += not ran and decision in ("llm_call_cap", "worker_runs")
        unfundable += decision == "no_fundable_candidate"
        failed += decision == "infrastructure_failure_final"
        rule_skips += rule_action == "skip"
        value_skips += entry["decision"] == "skipped" and rule_action != "skip"
        if rule.get("rule") == "rule_duplicate":
            duplicates_proposed += 1
            duplicates_executed += rule_action == "execute" and ran > 0
        verify = entry.get("verify")
        if verify is not None:
            outcome = entry.get("final_outcome")
            if not ran or not isinstance(outcome, Mapping) or outcome.get("kind") != "ok" or \
                    decision not in ("kept", "discarded"):
                raise D3COutcomeError(f"{cid}: verify requires an executed OK non-terminal proposal")
            _check_verify(verify, entry["step"], seed, verify_seed_policy=campaign["verify_seed_policy"],
                          declared_verify_seeds=declared_verify_seeds, production=production)
            verify_runs += 4
            verifies += 1
        config = _entry_config(entry) if ran else None
        if ran:
            if not _hex64(config):
                raise D3COutcomeError(f"{cid}: an executed proposal has no canonical configuration hash")
            configs.add(config)
        keeps += entry["decision"] == "kept"
        if entry["decision"] == "kept":
            last_kept_config = config

    if executes + skips + invalid + terminal_no_run != summary["proposals"]:
        raise D3COutcomeError(f"{cid}: proposal outcome counts do not cover every proposal")
    if failed > executes or keeps > executes or duplicates_executed > executes or duplicates_executed > duplicates_proposed or \
            rule_skips > skips or value_skips > skips or len(configs) > executes:
        raise D3COutcomeError(f"{cid}: mechanism counts are internally inconsistent")
    derived_final = last_kept_config or campaign["start_config_hash"]
    if derived_final != campaign["final_config_hash"]:
        raise D3COutcomeError(f"{cid}: final configuration hash differs from the last kept ledger state")
    expected_runs = trial_runs + verify_runs + (campaign["baseline_worker_runs"]
                                                if baseline_policy == "counted_in_w" else 0)
    if summary["worker_runs"] != expected_runs:
        raise D3COutcomeError(f"{cid}: summary worker_runs differs from ledger charges under {baseline_policy}")
    return {
        "campaign_id": cid, "arm": arm, "node": node, "instance_seed": seed,
        "instance_id": instance_id(node, seed), "gpu_model": campaign["gpu_model"],
        "infra_attempts": campaign["infra_attempts"], "start_config_hash": campaign["start_config_hash"],
        "final_config_hash": campaign["final_config_hash"], "baseline_worker_runs": campaign["baseline_worker_runs"],
        "worker_runs": summary["worker_runs"], "trial_worker_runs": trial_runs, "verify_worker_runs": verify_runs,
        "llm_calls": summary["llm_calls"], "proposals": summary["proposals"], "ended_on": summary["ended_on"],
        "compute": compute, "executes": executes, "skips": skips, "verifies": verifies, "keeps": keeps,
        "invalid_proposals": invalid, "failed_proposals": failed, "duplicates_proposed": duplicates_proposed,
        "duplicates_executed": duplicates_executed, "rule_skips": rule_skips, "value_skips": value_skips,
        "distinct_configs_executed": len(configs), "unfundable": unfundable,
        "terminal_no_run": terminal_no_run, "metric_direction": campaign["metric_direction"],
    }


def _check_ended_on(account: Mapping[str, Any]) -> None:
    runs, calls, ended, arm = account["worker_runs"], account["llm_calls"], account["ended_on"], account["arm"]
    if runs > W or calls > LLM_CALL_CAP:
        raise D3COutcomeError(f"{account['campaign_id']}: a campaign over W or over the call cap is a STOP")
    if runs == W:
        expected = "worker_runs"
    elif calls == LLM_CALL_CAP:
        expected = "llm_call_cap"
    elif ended == "no_fundable_candidate" and arm in ("A2", "A3", "A5"):
        expected = "no_fundable_candidate"
    else:
        raise D3COutcomeError(f"{account['campaign_id']}: campaign has not ended under the declared caps")
    if ended != expected:
        raise D3COutcomeError(f"{account['campaign_id']}: ended_on differs from the cap rule")


def _audits_by_campaign(audits: Iterable[Mapping[str, Any]]) -> dict[str, dict]:
    by: dict[str, dict] = {}
    for audit in audits:
        if not isinstance(audit, dict) or set(audit) != AUDIT_KEYS or audit.get("schema") != AUDIT_SCHEMA or \
                not isinstance(audit.get("campaign_id"), str) or not audit["campaign_id"] or \
                not _hex64(audit.get("start_config_hash")) or not _hex64(audit.get("final_config_hash")):
            raise D3COutcomeError("D.3c Y-audit row has the wrong schema, keys or config hashes")
        seeds = audit.get("audit_seeds")
        if not isinstance(seeds, list) or len(seeds) != AUDIT_K or any(type(seed) is not int for seed in seeds):
            raise D3COutcomeError("D.3c Y-audit row must name exactly ten integer seeds")
        for key in ("start_metrics", "final_metrics"):
            values = audit.get(key)
            if not isinstance(values, list) or len(values) != AUDIT_K or any(not _is_num(v) for v in values):
                raise D3COutcomeError("D.3c Y-audit metrics must be ten finite values")
        if not _is_num(audit.get("worker_seconds")) or float(audit["worker_seconds"]) < 0 or \
                not isinstance(audit.get("gpu_model"), str) or not audit["gpu_model"].strip():
            raise D3COutcomeError("D.3c Y-audit worker_seconds/GPU metadata is malformed")
        if audit["campaign_id"] in by:
            raise D3COutcomeError(f"{audit['campaign_id']}: duplicate Y-audit row")
        by[audit["campaign_id"]] = audit
    return by


def build_row(campaign: Mapping[str, Any], audit: Mapping[str, Any] | None, baseline_policy: str) -> dict:
    account = _account_campaign(campaign, baseline_policy)
    _check_ended_on(account)
    cid = account["campaign_id"]
    if audit is not None:
        checked = _audits_by_campaign([audit])
        if cid not in checked:
            raise D3COutcomeError(f"{cid}: Y-audit row names another campaign")
        audit = checked[cid]
    if account["worker_runs"] == 0:
        if audit is not None:
            raise D3COutcomeError(f"{cid}: a zero-run campaign has no Y-audit row")
        if account["final_config_hash"] != account["start_config_hash"]:
            raise D3COutcomeError(f"{cid}: a zero-run campaign must end at its start configuration")
        y_raw, audit_seconds, audit_seeds = 0.0, 0.0, list(N.audit_seed(account["instance_seed"], k)
                                                               for k in range(AUDIT_K))
    else:
        if audit is None:
            raise D3COutcomeError(f"{cid}: the final/start Y-audit row is missing")
        expected_seeds = [N.audit_seed(account["instance_seed"], k) for k in range(AUDIT_K)]
        if audit["audit_seeds"] != expected_seeds:
            raise D3COutcomeError(f"{cid}: Y-audit seeds differ from the declared namespace law")
        if audit["start_config_hash"] != account["start_config_hash"] or \
                audit["final_config_hash"] != account["final_config_hash"] or \
                audit["gpu_model"] != account["gpu_model"]:
            raise D3COutcomeError(f"{cid}: Y-audit configuration/GPU hashes differ from the campaign")
        deltas = np.asarray(audit["final_metrics"], dtype=float) - np.asarray(audit["start_metrics"], dtype=float)
        if account["metric_direction"] == "minimize":
            deltas = -deltas
        y_raw = float(np.mean(deltas))
        if account["start_config_hash"] == account["final_config_hash"] and not np.all(deltas == 0):
            raise D3COutcomeError(f"{cid}: identical start/final configurations must have zero Y for every seed")
        audit_seconds = float(audit["worker_seconds"])
        audit_seeds = expected_seeds
    row = {
        "campaign_id": cid, "stage": STAGE, "arm": account["arm"], "node": account["node"],
        "instance_id": account["instance_id"], "instance_seed": account["instance_seed"],
        "memory_mode": "history", "status": "complete", "y_raw": y_raw,
        "metric_direction": account["metric_direction"], "verify_seed_policy": campaign["verify_seed_policy"],
        "worker_runs": account["worker_runs"], "baseline_worker_runs": account["baseline_worker_runs"],
        "trial_worker_runs": account["trial_worker_runs"], "verify_worker_runs": account["verify_worker_runs"],
        "llm_calls": account["llm_calls"], "proposals": account["proposals"], "ended_on": account["ended_on"],
        "audit_seeds": audit_seeds, "start_config_hash": account["start_config_hash"],
        "final_config_hash": account["final_config_hash"], "gpu_model": account["gpu_model"],
        "infra_attempts": account["infra_attempts"], "audit_worker_seconds": audit_seconds,
        **account["compute"],
    }
    for key in MECHANISM_KEYS:
        row[key] = account[key]
    if set(row) != ROW_KEYS:
        raise D3COutcomeError("internal D.3c outcome-row schema mismatch")
    return row


def _check_row(row: Any) -> None:
    if not isinstance(row, dict) or set(row) != ROW_KEYS:
        raise D3COutcomeError("D.3c outcome row has the wrong keys")
    if row["stage"] != STAGE or row["arm"] not in ARMS or row["memory_mode"] != "history" or \
            row["status"] != "complete" or row["metric_direction"] not in ("maximize", "minimize") or \
            row["verify_seed_policy"] not in VERIFY_SEED_POLICIES or \
            row["campaign_id"] != campaign_id(row["arm"], row["node"], row["instance_seed"]) or \
            row["instance_id"] != instance_id(row["node"], row["instance_seed"]):
        raise D3COutcomeError("D.3c outcome row identity is invalid")
    if not _is_num(row["y_raw"]):
        raise D3COutcomeError("D.3c outcome y_raw must be finite")
    for key in ("worker_runs", "baseline_worker_runs", "trial_worker_runs", "verify_worker_runs", "llm_calls",
                "proposals", "infra_attempts", *MECHANISM_KEYS):
        if not _is_int(row[key]) or row[key] < 0:
            raise D3COutcomeError(f"D.3c outcome row {key} must be a non-negative integer")
    for key in ("audit_worker_seconds", *COMPUTE_KEYS):
        if not _is_num(row[key]) or float(row[key]) < 0:
            raise D3COutcomeError(f"D.3c outcome row {key} must be finite and non-negative")
    if not _hex64(row["start_config_hash"]) or not _hex64(row["final_config_hash"]) or \
            not isinstance(row["gpu_model"], str) or not row["gpu_model"].strip():
        raise D3COutcomeError("D.3c outcome row config/GPU metadata is malformed")
    expected_seeds = [N.audit_seed(row["instance_seed"], k) for k in range(AUDIT_K)]
    if row["audit_seeds"] != expected_seeds:
        raise D3COutcomeError("D.3c outcome row audit seeds differ from the namespace law")
    if row["verify_worker_runs"] != 4 * row["verifies"] or row["trial_worker_runs"] < row["executes"] or \
            row["executes"] + row["skips"] + row["invalid_proposals"] + row["terminal_no_run"] != row["proposals"] or \
            row["proposals"] > row["llm_calls"] or row["failed_proposals"] > row["executes"] or \
            row["unfundable"] > row["executes"] or row["keeps"] > row["executes"] or \
            row["duplicates_executed"] > min(row["duplicates_proposed"], row["executes"]) or \
            row["rule_skips"] + row["value_skips"] > row["skips"] or \
            row["distinct_configs_executed"] > row["executes"]:
        raise D3COutcomeError("D.3c outcome-row accounting is inconsistent")
    if row["worker_runs"] == 0 and (row["y_raw"] != 0 or row["audit_worker_seconds"] != 0 or \
            row["final_config_hash"] != row["start_config_hash"]):
        raise D3COutcomeError("a zero-run D.3c row must have zero Y, zero audit charge and unchanged config")
    if row["start_config_hash"] == row["final_config_hash"] and row["y_raw"] != 0:
        raise D3COutcomeError("identical D.3c start/final configurations must have zero Y")
    if row["metric_direction"] != NODE_METRIC_DIRECTIONS[row["node"]]:
        raise D3COutcomeError("D.3c row metric direction differs from the pinned node specification")
    if row["arm"] != "A5" and float(row["sidecar_gpu_seconds"]) != 0:
        raise D3COutcomeError("only A5 may charge sidecar GPU time")
    if row["arm"] == "A0" and row["verify_seed_policy"] != "none":
        raise D3COutcomeError("A0 outcome rows must be verify-less")
    if row["arm"] != "A0" and row["verify_seed_policy"] == "none":
        raise D3COutcomeError("controlled D.3c outcome rows need a verify seed policy")
    if row["arm"] == "A0" and (float(row["controller_seconds"]) != 0 or row["verifies"] != 0 or
                               row["unfundable"] != 0 or row["value_skips"] != 0):
        raise D3COutcomeError("A0 cannot have controller, verify, unfundable or value-skip charges")
    if row["arm"] != "A0" and row["duplicates_executed"] != 0:
        raise D3COutcomeError("controlled D.3c arms must skip rule-layer duplicates")
    _check_ended_on(row)


def validate_table(table: Any, *, sigma_source: bytes) -> dict:
    if not isinstance(table, dict) or set(table) != TABLE_KEYS or table.get("schema") != SCHEMA or \
            table.get("stage") != STAGE or table.get("arms") != list(ARMS) or table.get("nodes") != list(NODES) or \
            table.get("instances_per_node") != 12 or table.get("worker_run_budget") != W or \
            table.get("proposer_call_cap") != LLM_CALL_CAP or table.get("memory_mode") != "history" or \
            table.get("audit_k") != AUDIT_K:
        raise D3COutcomeError("D.3c outcome table has the wrong schema or design constants")
    _check_policy(table["baseline_policy"])
    if table.get("verify_seed_policy") not in ("per_call", "fixed_pair"):
        raise D3COutcomeError("D.3c outcome table verify_seed_policy is invalid")
    _check_fixed_verify_pairs(table["verify_seed_policy"], table.get("fixed_verify_pairs"))
    _check_sigma(table["sigma_node"], sigma_source)
    shared_baselines = _check_shared_baselines(table.get("shared_baselines"), table["baseline_policy"])
    baseline_by_instance = {row["instance_id"]: row for row in shared_baselines}
    rows = table.get("rows")
    if not isinstance(rows, list) or len(rows) != len(ARMS) * len(NODES) * 12 or \
            any(not isinstance(row, dict) for row in rows):
        raise D3COutcomeError("D.3c outcome table must contain exactly 144 campaign objects")
    expected = [(arm, node, seed) for arm in ARMS for node in NODES
                for seed in range(INSTANCE_BLOCKS[node][0], INSTANCE_BLOCKS[node][1] + 1)]
    if [(row.get("arm"), row.get("node"), row.get("instance_seed")) for row in rows] != expected:
        raise D3COutcomeError("D.3c outcome table is duplicate, partial, out of order or off-roster")
    gpu_by_instance: dict[str, str] = {}
    direction_by_instance: dict[str, str] = {}
    for row in rows:
        _check_row(row)
        if row["arm"] == "A0":
            if row["verify_seed_policy"] != "none":
                raise D3COutcomeError("A0 outcome rows must be verify-less")
        elif row["verify_seed_policy"] != table["verify_seed_policy"]:
            raise D3COutcomeError("D.3c controlled outcome row verify policy differs from the table")
        baseline_expected = row["trial_worker_runs"] + row["verify_worker_runs"] + \
            (row["baseline_worker_runs"] if table["baseline_policy"] == "counted_in_w" else 0)
        if row["worker_runs"] != baseline_expected:
            raise D3COutcomeError("D.3c outcome row worker_runs differs from its baseline policy")
        key = row["instance_id"]
        if gpu_by_instance.setdefault(key, row["gpu_model"]) != row["gpu_model"]:
            raise D3COutcomeError("D.3c arms of one instance must share one GPU model")
        if direction_by_instance.setdefault(key, row["metric_direction"]) != row["metric_direction"]:
            raise D3COutcomeError("D.3c arms of one instance must share one metric direction")
        if table["baseline_policy"] == "separate_shared_setup":
            baseline = baseline_by_instance[key]
            if row["baseline_worker_runs"] != 0 or float(row["baseline_worker_seconds"]) != 0 or \
                    row["start_config_hash"] != baseline["config_hash"] or row["gpu_model"] != baseline["gpu_model"]:
                raise D3COutcomeError("D.3c shared baseline receipt does not bind this campaign's start/GPU/charge")
    return table


def build_table(campaigns: Iterable[Mapping[str, Any]], audits: Iterable[Mapping[str, Any]], *,
                sigma_node: Mapping[str, Any], sigma_source: bytes, baseline_policy: str,
                shared_baselines: Iterable[Mapping[str, Any]] = ()) -> dict:
    _check_policy(baseline_policy)
    sigma = _check_sigma(sigma_node, sigma_source)
    baselines = _check_shared_baselines(list(shared_baselines), baseline_policy)
    by_audit = _audits_by_campaign(audits)
    rows, used = [], set()
    verify_policies = set()
    fixed_pairs: dict[str, list[int]] = {}
    for campaign in campaigns:
        account = _account_campaign(campaign, baseline_policy)
        if campaign["arm"] != "A0":
            verify_policies.add(campaign["verify_seed_policy"])
        if campaign["verify_seed_policy"] == "fixed_pair":
            key = account["instance_id"]
            pair = [campaign["verify_call_index"], *campaign["verify_seeds"]]
            if fixed_pairs.setdefault(key, pair) != pair:
                raise D3COutcomeError("D.3c arms of one instance must share one fixed verify pair")
        cid = account["campaign_id"]
        if cid in used:
            raise D3COutcomeError(f"{cid}: duplicate campaign input")
        used.add(cid)
        rows.append(build_row(campaign, by_audit.get(cid), baseline_policy))
    if set(by_audit) - used:
        raise D3COutcomeError(f"{len(set(by_audit) - used)} Y-audit rows have no campaign input")
    order = {arm: index for index, arm in enumerate(ARMS)}
    rows.sort(key=lambda row: (order[row["arm"]], NODES.index(row["node"]), row["instance_seed"]))
    if len(verify_policies) != 1:
        raise D3COutcomeError("D.3c controlled arms must use one verify_seed_policy")
    verify_policy = next(iter(verify_policies))
    fixed_verify_pairs = _check_fixed_verify_pairs(verify_policy, fixed_pairs if verify_policy == "fixed_pair" else {})
    table = {
        "schema": SCHEMA, "stage": STAGE, "arms": list(ARMS), "nodes": list(NODES),
        "instances_per_node": 12, "worker_run_budget": W, "proposer_call_cap": LLM_CALL_CAP,
        "memory_mode": "history", "audit_k": AUDIT_K, "baseline_policy": baseline_policy,
        "verify_seed_policy": verify_policy, "fixed_verify_pairs": fixed_verify_pairs,
        "sigma_node": sigma, "shared_baselines": baselines, "rows": rows,
    }
    return validate_table(table, sigma_source=sigma_source)


def load_table(path: str | Path, *, sigma_source: bytes) -> dict:
    return validate_table(_read_json(path), sigma_source=sigma_source)


def write_table(table: Mapping[str, Any], path: str | Path, *, sigma_source: bytes) -> Path:
    validate_table(table, sigma_source=sigma_source)
    return _write_json(table, path)


def _bootstrap_contrast(diffs: np.ndarray, rng: np.random.Generator, boot: int) -> dict:
    if diffs.shape != (12,) or not np.all(np.isfinite(diffs)):
        raise D3COutcomeError("D.3c contrast needs twelve finite paired instance differences")
    draws = diffs[rng.integers(0, 12, size=(boot, 12))].mean(axis=1)
    lo, hi = np.quantile(draws, [0.025, 0.975], method="linear")
    return {"estimate": float(np.mean(diffs)), "sd": float(np.std(diffs, ddof=1)), "n": 12,
            "ci95_bootstrap": [float(lo), float(hi)]}


def analyse(table: Mapping[str, Any], *, bootstrap_seed: int, boot: int = BOOT,
            sigma_source: bytes) -> dict:
    validate_table(table, sigma_source=sigma_source)
    if type(bootstrap_seed) is not int or bootstrap_seed < 0 or type(boot) is not int or boot < 1000:
        raise D3COutcomeError("bootstrap_seed must be a non-negative integer and boot must be at least 1000")
    rng = np.random.Generator(np.random.PCG64(bootstrap_seed))
    sigma = table["sigma_node"]["values"]
    per_node = {}
    for node in NODES:
        node_rows = [row for row in table["rows"] if row["node"] == node]
        values = {}
        for arm in ARMS:
            rows = sorted((row for row in node_rows if row["arm"] == arm), key=lambda row: row["instance_seed"])
            values[arm] = np.asarray([float(row["y_raw"]) / float(sigma[node]) for row in rows], dtype=float)
        arm_means = {arm: {"mean": float(np.mean(values[arm])), "sd": float(np.std(values[arm], ddof=1)),
                           "n": len(values[arm])} for arm in ARMS}
        contrasts = {}
        for arm, reference in CONTRASTS:
            contrasts[f"{arm}-{reference}"] = _bootstrap_contrast(values[arm] - values[reference], rng, boot)
        per_node[node] = {"arm_means": arm_means, "contrasts": contrasts}

    compute_and_mechanisms = {}
    charges = {}
    for arm in ARMS:
        rows = [row for row in table["rows"] if row["arm"] == arm]
        cell = {"campaigns": len(rows),
                "ended_on": {key: sum(row["ended_on"] == key for row in rows)
                             for key in ("worker_runs", "llm_call_cap", "no_fundable_candidate")}}
        for key in ("worker_runs", "baseline_worker_runs", "trial_worker_runs", "verify_worker_runs",
                    "llm_calls", "proposals", *MECHANISM_KEYS):
            cell[f"mean_{key}"] = float(np.mean([row[key] for row in rows]))
        for key in ("audit_worker_seconds", *COMPUTE_KEYS):
            cell[f"sum_{key}"] = float(sum(row[key] for row in rows))
        compute_and_mechanisms[arm] = cell
        charges[arm] = {
            "baseline_worker_seconds": float(sum(row["baseline_worker_seconds"] for row in rows)),
            "worker_seconds": float(sum(row["worker_seconds"] for row in rows)),
            "audit_worker_seconds": float(sum(row["audit_worker_seconds"] for row in rows)),
            "proposer_gpu_seconds": float(sum(row["proposer_gpu_seconds"] for row in rows)),
            "sidecar_gpu_seconds": float(sum(row["sidecar_gpu_seconds"] for row in rows)),
            "controller_seconds": float(sum(row["controller_seconds"] for row in rows)),
            "wall_seconds": float(sum(row["wall_seconds"] for row in rows)),
        }
    coverage = {node: {"campaigns_per_arm": 12,
                       "complete_pairs": {f"{arm}-{reference}": 12 for arm, reference in CONTRASTS}}
                for node in NODES}
    shared_charges = {
        "campaigns": len(table["shared_baselines"]),
        "worker_runs": int(sum(row["worker_runs"] for row in table["shared_baselines"])),
        "worker_seconds": float(sum(row["worker_seconds"] for row in table["shared_baselines"])),
    }
    return {
        "schema": ANALYSIS_SCHEMA, "stage": STAGE, "baseline_policy": table["baseline_policy"],
        "verify_seed_policy": table["verify_seed_policy"],
        "fixed_verify_pairs": table["fixed_verify_pairs"],
        "bootstrap": {"replicates": boot, "seed": bootstrap_seed, "generator": "numpy.random.Generator(PCG64)",
                      "interval": "95% percentile bootstrap, linear quantile",
                      "resampling": "paired whole instances within node; duplicate draws are distinct"},
        "per_node": per_node, "coverage": coverage, "compute_and_mechanisms": compute_and_mechanisms,
        "charges": charges, "shared_baseline_charges": shared_charges,
    }


def _contains_confirmatory_key(value: Any) -> bool:
    if isinstance(value, dict):
        forbidden = {"verdict", "p", "p_value", "p_two_sided", "p_holm", "reject", "reject_holm",
                     "holm_direction", "holm", "alpha", "t"}
        return any(key in forbidden or _contains_confirmatory_key(item) for key, item in value.items())
    if isinstance(value, list):
        return any(_contains_confirmatory_key(item) for item in value)
    return False


def _validate_analysis(report: Any) -> None:
    if not isinstance(report, dict) or set(report) != ANALYSIS_KEYS or report.get("schema") != ANALYSIS_SCHEMA or \
            report.get("stage") != STAGE or report.get("baseline_policy") not in BASELINE_POLICIES or \
            report.get("verify_seed_policy") not in ("per_call", "fixed_pair") or _contains_confirmatory_key(report):
        raise D3COutcomeError("D.3c analysis report has the wrong schema or a confirmatory verdict")
    _check_fixed_verify_pairs(report["verify_seed_policy"], report["fixed_verify_pairs"])
    bootstrap = report["bootstrap"]
    if not isinstance(bootstrap, dict) or set(bootstrap) != {"replicates", "seed", "generator", "interval", "resampling"} or \
            not _is_int(bootstrap["replicates"]) or bootstrap["replicates"] < 1000 or \
            not _is_int(bootstrap["seed"]) or bootstrap["seed"] < 0:
        raise D3COutcomeError("D.3c analysis bootstrap metadata is malformed")
    contrast_names = {f"{arm}-{reference}" for arm, reference in CONTRASTS}
    if not isinstance(report["per_node"], dict) or set(report["per_node"]) != set(NODES) or \
            not isinstance(report["coverage"], dict) or set(report["coverage"]) != set(NODES):
        raise D3COutcomeError("D.3c analysis node coverage is malformed")
    for node in NODES:
        cell = report["per_node"][node]
        if not isinstance(cell, dict) or set(cell) != {"arm_means", "contrasts"} or \
                not isinstance(cell["arm_means"], dict) or set(cell["arm_means"]) != set(ARMS) or \
                not isinstance(cell["contrasts"], dict) or set(cell["contrasts"]) != contrast_names:
            raise D3COutcomeError("D.3c analysis per-node schema is malformed")
        for arm in ARMS:
            mean = cell["arm_means"][arm]
            if not isinstance(mean, dict) or set(mean) != {"mean", "sd", "n"} or \
                    not _is_num(mean["mean"]) or not _is_num(mean["sd"]) or mean["sd"] < 0 or mean["n"] != 12:
                raise D3COutcomeError("D.3c analysis arm mean is malformed")
        for contrast in cell["contrasts"].values():
            if not isinstance(contrast, dict) or set(contrast) != {"estimate", "sd", "n", "ci95_bootstrap"} or \
                    not _is_num(contrast["estimate"]) or not _is_num(contrast["sd"]) or contrast["sd"] < 0 or \
                    contrast["n"] != 12 or not isinstance(contrast["ci95_bootstrap"], list) or \
                    len(contrast["ci95_bootstrap"]) != 2 or any(not _is_num(v) for v in contrast["ci95_bootstrap"]) or \
                    contrast["ci95_bootstrap"][0] > contrast["ci95_bootstrap"][1]:
                raise D3COutcomeError("D.3c analysis contrast is malformed")
        coverage = report["coverage"][node]
        if not isinstance(coverage, dict) or set(coverage) != {"campaigns_per_arm", "complete_pairs"} or \
                coverage["campaigns_per_arm"] != 12 or not isinstance(coverage["complete_pairs"], dict) or \
                set(coverage["complete_pairs"]) != contrast_names or any(v != 12 for v in coverage["complete_pairs"].values()):
            raise D3COutcomeError("D.3c analysis coverage cell is malformed")
    mean_keys = {f"mean_{key}" for key in ("worker_runs", "baseline_worker_runs", "trial_worker_runs",
                                           "verify_worker_runs", "llm_calls", "proposals", *MECHANISM_KEYS)}
    sum_keys = {f"sum_{key}" for key in ("audit_worker_seconds", *COMPUTE_KEYS)}
    if not isinstance(report["compute_and_mechanisms"], dict) or \
            set(report["compute_and_mechanisms"]) != set(ARMS) or not isinstance(report["charges"], dict) or \
            set(report["charges"]) != set(ARMS):
        raise D3COutcomeError("D.3c analysis compute/charge arms are malformed")
    for arm in ARMS:
        cell = report["compute_and_mechanisms"][arm]
        if not isinstance(cell, dict) or set(cell) != {"campaigns", "ended_on", *mean_keys, *sum_keys} or \
                cell["campaigns"] != 36 or not isinstance(cell["ended_on"], dict) or \
                set(cell["ended_on"]) != {"worker_runs", "llm_call_cap", "no_fundable_candidate"} or \
                any(not _is_int(v) or v < 0 for v in cell["ended_on"].values()) or \
                any(not _is_num(cell[key]) for key in mean_keys | sum_keys):
            raise D3COutcomeError("D.3c analysis compute/mechanism cell is malformed")
        charge = report["charges"][arm]
        charge_keys = {"baseline_worker_seconds", "worker_seconds", "audit_worker_seconds",
                       "proposer_gpu_seconds", "sidecar_gpu_seconds", "controller_seconds", "wall_seconds"}
        if not isinstance(charge, dict) or set(charge) != charge_keys or \
                any(not _is_num(charge[key]) or charge[key] < 0 for key in charge_keys):
            raise D3COutcomeError("D.3c analysis charge cell is malformed")
    shared = report["shared_baseline_charges"]
    if not isinstance(shared, dict) or set(shared) != {"campaigns", "worker_runs", "worker_seconds"} or \
            not _is_int(shared["campaigns"]) or not _is_int(shared["worker_runs"]) or \
            not _is_num(shared["worker_seconds"]):
        raise D3COutcomeError("D.3c shared baseline charge summary is malformed")


def write_analysis(report: Mapping[str, Any], path: str | Path) -> Path:
    _validate_analysis(report)
    return _write_json(report, path)


def _load_campaigns(path: str | Path) -> list[dict]:
    obj = _read_json(path)
    if not isinstance(obj, dict) or set(obj) != {"schema", "campaigns"} or \
            obj.get("schema") != CAMPAIGNS_SCHEMA or not isinstance(obj.get("campaigns"), list):
        raise D3COutcomeError("D.3c campaigns file has the wrong schema")
    return obj["campaigns"]


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    build = sub.add_parser("build", help="build the validated 144-row D.3c outcome table")
    build.add_argument("--campaigns", required=True)
    build.add_argument("--audits", required=True)
    build.add_argument("--sigma-node", required=True)
    build.add_argument("--sigma-source", required=True)
    build.add_argument("--shared-baselines", help="JSON list of once-per-instance baseline receipts for separate_shared_setup")
    build.add_argument("--baseline-policy", required=True, choices=BASELINE_POLICIES)
    build.add_argument("--out", required=True)
    run = sub.add_parser("analyse", help="descriptive per-node paired bootstrap analysis; no verdict")
    run.add_argument("--table", required=True)
    run.add_argument("--sigma-source", required=True)
    run.add_argument("--bootstrap-seed", required=True, type=int)
    run.add_argument("--boot", type=int, default=BOOT)
    run.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    try:
        if args.cmd == "build":
            baselines = _read_json(args.shared_baselines) if args.shared_baselines else []
            if not isinstance(baselines, list):
                raise D3COutcomeError("shared baselines file must contain a JSON list")
            table = build_table(_load_campaigns(args.campaigns), _read_jsonl(args.audits),
                                sigma_node=_read_json(args.sigma_node), sigma_source=_read_bytes(args.sigma_source),
                                baseline_policy=args.baseline_policy, shared_baselines=baselines)
            out = write_table(table, args.out, sigma_source=_read_bytes(args.sigma_source))
        else:
            report = analyse(load_table(args.table, sigma_source=_read_bytes(args.sigma_source)),
                             bootstrap_seed=args.bootstrap_seed, boot=args.boot,
                             sigma_source=_read_bytes(args.sigma_source))
            out = write_analysis(report, args.out)
        print(json.dumps({"pass": True, "path": str(out), "sha256": _sha(out.read_bytes())}, sort_keys=True))
        return 0
    except (D3COutcomeError, OSError, ValueError) as exc:
        print(json.dumps({"pass": False, "kind": "protocol", "reason": str(exc)}, sort_keys=True), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
