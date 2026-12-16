"""Audit-plan builder for §4A finished campaigns (local/20261216-11, tier 2; three arms local/20261216-19).

Reads a list of finished §4A campaign directories produced by
``r1.c3.a4_campaign_runner`` and emits one plan record per campaign with the released
D.3 audit reader's view of ``snapshots/final.json`` (``r1.c3.d3.audit.load_snapshot``) and
the ten paired audit seeds for the start and final configurations; arms of one start
(F, X and L) must share start files, audit seeds and input bindings.  The seeds are read
verbatim from the campaign manifest recorded by the attempt; this module never chooses,
derives or substitutes a seed.  No audit fit or worker run is performed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
from pathlib import Path
from typing import Any, Iterable, Mapping

from r1.c3 import a4_campaign_runner as R
from r1.c3.d3 import audit as G6
from r1.c3.d3.snapshots import config_sha256

SCHEMA = "paperb_a4_audit_plan/v1"
K = R.AUDIT_K


class AuditPlanError(ValueError):
    """A finished campaign, manifest or seed binding cannot form a valid audit plan."""


def _read_json(path: Path, what: str) -> dict:
    if not path.is_file():
        raise AuditPlanError(f"{what} missing: {path}")
    try:
        doc = R._strict_json(path.read_bytes(), what)
    except R.RunnerError as exc:
        raise AuditPlanError(str(exc)) from exc
    if not isinstance(doc, Mapping):
        raise AuditPlanError(f"{what} must be a JSON object")
    return dict(doc)


def _entry(campaign_dir: Path) -> dict[str, Any]:
    given = Path(campaign_dir).resolve()
    if not given.is_dir():
        raise AuditPlanError(f"campaign or attempt directory missing: {given}")
    # Accept either a finished attempt directory (intent.json + terminal.json) or the
    # campaign directory inside its chunk (snapshots/final.json).
    attempt_dir = None
    for cand in (given, *given.parents):
        if (cand / "intent.json").is_file() and (cand / "terminal.json").is_file():
            attempt_dir = cand
            break
    if attempt_dir is None:
        raise AuditPlanError(f"{given}: no intent.json/terminal.json attempt record found")
    intent = _read_json(attempt_dir / "intent.json", "intent.json")
    terminal = _read_json(attempt_dir / "terminal.json", "terminal.json")
    if intent.get("schema") != R.INTENT_SCHEMA or terminal.get("schema") != R.TERMINAL_SCHEMA:
        raise AuditPlanError(f"{given}: unexpected intent/terminal schema")
    if terminal.get("status") not in ("COMPLETE", "STOP", "INFRASTRUCTURE_STOP", "BUDGET_STOP"):
        raise AuditPlanError(f"{given}: unexpected terminal status {terminal.get('status')!r}")
    cdir = Path(str(terminal.get("campaign_dir") or "")).resolve()
    if not cdir.is_dir():
        raise AuditPlanError(f"{given}: terminal campaign_dir missing: {cdir}")
    if given != cdir and given != attempt_dir:
        raise AuditPlanError(f"{given}: is neither the attempt nor the campaign directory {cdir}")
    mpath = terminal.get("manifest_path")
    msha = terminal.get("manifest_sha256")
    if not isinstance(mpath, str) or not isinstance(msha, str):
        raise AuditPlanError(f"{cdir}: terminal lacks the manifest path/digest")
    if intent.get("manifest_path") != mpath or intent.get("manifest_sha256") != msha:
        raise AuditPlanError(f"{cdir}: intent and terminal manifest bindings differ")
    for key in ("attempt", "arm", "campaign_id", "task", "start_seed"):
        if intent.get(key) != terminal.get(key):
            raise AuditPlanError(f"{cdir}: intent and terminal {key} differ")
    if int(intent["attempt"]) < 1:
        raise AuditPlanError(f"{cdir}: bad attempt")
    info = R.validate_manifest_for_load(mpath, msha)
    if info.arm != terminal["arm"] or info.task != terminal["task"]:
        raise AuditPlanError(f"{cdir}: manifest arm/task differs from the attempt")
    if info.start_seed != terminal["start_seed"] or info.campaign_id != terminal["campaign_id"]:
        raise AuditPlanError(f"{cdir}: manifest start/instance id differs from the attempt")
    if int(intent["attempt"]) > info.max_attempts:
        raise AuditPlanError(f"{cdir}: attempt exceeds the manifest limit")
    attempt_number = int(intent["attempt"])
    sibling_max = attempt_number
    for sibling in attempt_dir.parent.iterdir():
        if not sibling.is_dir():
            continue
        match = re.fullmatch(r"attempt-(\d+)", sibling.name)
        if match:
            sibling_max = max(sibling_max, int(match.group(1)))
    if sibling_max > attempt_number:
        raise AuditPlanError(f"{attempt_dir}: attempt {attempt_number} is superseded by attempt {sibling_max}")
    final_path = cdir / "snapshots" / "final.json"
    if not final_path.is_file():
        raise AuditPlanError(f"{cdir}: no sealed snapshots/final.json (campaign not COMPLETE and no valid early incumbent)")
    try:
        # Released audit reader acceptance (plan only; no audit configuration is run).
        snapshot = G6.load_snapshot(final_path, arm=info.arm, node=info.task,
                                    repetition=info.repetition, instance_id=info.campaign_id)
    except G6.AuditStop as exc:
        raise AuditPlanError(f"{cdir}: released audit reader refused final.json: {exc}") from exc
    seeds = list(info.audit_seeds)  # verbatim from the manifest, never chosen here
    if len(seeds) != K or len(set(seeds)) != K:
        raise AuditPlanError(f"{cdir}: manifest audit_seeds are not {K} distinct values")
    if terminal.get("audit_seeds") is not None and list(terminal["audit_seeds"]) != seeds:
        raise AuditPlanError(f"{cdir}: terminal audit_seeds differ from the manifest")
    verified_bindings = R.verify_binding_files(info)
    start_config = dict(snapshot["start_config"])
    final_config = dict(snapshot["incumbent_config"])
    start_sha = config_sha256(start_config)
    final_sha = config_sha256(final_config)
    if start_sha != config_sha256(start_config) or final_sha != snapshot["config_sha256"]:
        raise AuditPlanError(f"{cdir}: snapshot configuration hash differs from its contents")
    start_files_sha = config_sha256(start_config)
    if terminal.get("start_files_sha256") != start_files_sha:
        raise AuditPlanError(f"{cdir}: terminal start-files digest differs from the snapshot files")
    ledger_path = cdir / "a4_ledger.jsonl"
    shadow_path = cdir / "shadow.jsonl"
    if not ledger_path.is_file() or not shadow_path.is_file():
        raise AuditPlanError(f"{cdir}: sealed a4_ledger.jsonl and shadow.jsonl are required")
    ledger_sha = hashlib.sha256(ledger_path.read_bytes()).hexdigest()
    shadow_sha = hashlib.sha256(shadow_path.read_bytes()).hexdigest()
    if terminal.get("prediction_ledger_sha256") != ledger_sha:
        raise AuditPlanError(f"{cdir}: terminal prediction ledger digest differs from sealed a4_ledger.jsonl")
    if terminal.get("shadow_sha256") != shadow_sha:
        raise AuditPlanError(f"{cdir}: terminal shadow digest differs from sealed shadow.jsonl")
    final_bytes = final_path.read_bytes()
    return {
        "campaign_dir": str(cdir),
        "attempt_dir": str(attempt_dir),
        "manifest_path": str(Path(mpath)),
        "manifest_sha256": msha,
        "attempt": attempt_number,
        "terminal_status": terminal.get("status"),
        "bindings": verified_bindings,
        "start_files_sha256": start_files_sha,
        "prediction_ledger_sha256": ledger_sha,
        "shadow_sha256": shadow_sha,
        "stage": str(snapshot["stage"]),
        "arm": info.arm,
        "node": info.task,
        "start_seed": info.start_seed,
        "repetition": info.repetition,
        "campaign_id": info.campaign_id,
        "audit_seeds": seeds,
        "configs": [
            {"role": "start", "config_sha256": start_sha, "seeds": list(seeds),
             "config": start_config},
            {"role": "final", "config_sha256": final_sha, "seeds": list(seeds),
             "config": final_config, "w": int(snapshot["w"]),
             "ended_on": snapshot.get("ended_on"),
             "final_snapshot_sha256": hashlib.sha256(final_bytes).hexdigest()},
        ],
    }


def build_pilot_audit_plan(campaign_dirs: Iterable[Path | str]) -> dict[str, Any]:
    """Build the §4A pilot audit plan for a list of finished campaign directories."""
    dirs = [Path(p) for p in campaign_dirs]
    if not dirs:
        raise AuditPlanError("the pilot audit plan needs at least one finished campaign")
    entries = [_entry(d) for d in dirs]
    seen = set()
    groups: dict[tuple[str, int], dict[str, Any]] = {}
    for row in entries:
        key = (row["campaign_id"], row["arm"])
        if key in seen:
            raise AuditPlanError(f"duplicate campaign entry for {key}")
        seen.add(key)
        group_key = (row["node"], row["start_seed"])
        first = groups.get(group_key)
        if first is None:
            groups[group_key] = {"audit_seeds": list(row["audit_seeds"]),
                                 "start_sha": row["configs"][0]["config_sha256"],
                                 "start_files_sha256": row["start_files_sha256"],
                                 "bindings": dict(row["bindings"])}
        else:
            if row["audit_seeds"] != first["audit_seeds"]:
                raise AuditPlanError(
                    f"{group_key}: arms of one start carry different audit seeds "
                    f"(manifest seeds are read, never reconciled)")
            if row["configs"][0]["config_sha256"] != first["start_sha"]:
                raise AuditPlanError(f"{group_key}: arms of one start carry different start configurations")
            if row["start_files_sha256"] != first["start_files_sha256"]:
                raise AuditPlanError(f"{group_key}: arms of one start carry different start-file digests")
            if row["bindings"] != first["bindings"]:
                raise AuditPlanError(f"{group_key}: arms of one start carry different input binding files")
    return {"schema": SCHEMA, "k": K, "campaign_count": len(entries),
            "audit_seeds_source": "manifest a4.audit_seeds (verbatim)",
            "campaigns": entries}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--campaigns", nargs="+", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args(argv)
    out = Path(args.out)
    if out.exists():
        print(f"STOP: refusing existing audit plan output {out}")
        return 2
    try:
        plan = build_pilot_audit_plan(args.campaigns)
    except (AuditPlanError, R.RunnerError, R.A.AdapterStop, OSError, ValueError) as exc:
        print(f"STOP: {exc}")
        return 2
    raw = (json.dumps(plan, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    out.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(fd, raw)
        os.fsync(fd)
    finally:
        os.close(fd)
    print(json.dumps({"out": str(out), "sha256": hashlib.sha256(raw).hexdigest(),
                      "campaigns": plan["campaign_count"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
