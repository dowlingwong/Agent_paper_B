"""Training-exposure map for §4A (local/20261217-29, tier 2 engineering).

Keys only: proposal text, configuration and task fields of permitted P3 train/dev
rows.  The parser uses the released prompt renderer's normal form (``serialize``)
and the released literal reader (``diagnostics.di_test.scalar``); no label,
increment, evaluation, test or gate file is read and no outcome is joined here.
The map classifies each campaign proposal opportunity, skips included, as an
exact match on (task, active configuration, edit), a same-task-edit match under
another configuration, or neither.  Outcomes enter only the confirmation analysis.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
from pathlib import Path
from typing import Any, Mapping, Sequence

from r1.c3 import a4_x_context as XC
from r1.c3 import p3_split
from r1.c3.a4_reduced_x_fit import PRIMARY_TASKS
from r1.c3.train import serialize as S
from r1.diagnostics.di_test import scalar

SCHEMA = "paperb_a4_exposure_map/v1"
CLASSIFY_SCHEMA = "paperb_a4_exposure_classification/v1"
SEED_SCHEMA = "paperb_a4_exposure_seed_check/v1"
CLASSES = ("exact", "same_task_edit_other_config", "neither")
ENTRY_KEYS = frozenset({"proposal_id", "instance", "node", "prompt"})
OPTIONAL_OPP_KEYS = frozenset({"proposal_id", "arm", "node", "prompt", "decision", "skipped", "root_id"})
FORBIDDEN_NAMES = frozenset({
    "label_block.jsonl", "label_block.test.jsonl", "label_block.traindev.jsonl",
    "evaluation_block.jsonl", "evaluation_block.all.jsonl", "runs.jsonl", "predictions.json",
})
_CONFIG_PREFIX = S.incumbent_lines({}, None, None, 1.0)[0]
_EDIT_NO_STRUCTURED = S.edit_text(None)
_EDIT_RE = re.compile(r"^(?P<symbol>[^:]+): (?P<old>.*?) -> (?P<new>.*?) \(file (?P<path>[^()]+)\)$")
_NODE_RE = re.compile(r"^Node: (\S+) \(")
_KV_RE = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)=([^,]*)(?:, |$)")


class ExposureMapError(ValueError):
    """Fail-closed refusal with a fixed public code and private detail."""

    def __init__(self, code: str, detail: str = ""):
        self.code = str(code)
        self.detail = str(detail)
        super().__init__(self.code)


def _err(code: str, detail: str = "") -> ExposureMapError:
    return ExposureMapError(code, detail)


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _strict_json(raw: bytes, what: str):
    def pairs(items):
        out = {}
        for key, value in items:
            if key in out:
                raise _err("input_json_invalid", f"{what}: duplicate key {key!r}")
            out[key] = value
        return out

    def constant(value):
        raise _err("input_json_invalid", f"{what}: non-finite constant {value}")

    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=constant)
    except ExposureMapError:
        raise
    except (UnicodeDecodeError, ValueError) as exc:
        raise _err("input_json_invalid", f"{what}: {exc}") from exc


def _canonical_bytes(obj: Any) -> bytes:
    return (json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def _refuse_path(path: Path) -> None:
    p = Path(path)
    names = {p.name, p.resolve().name}
    lowered = {n.lower() for n in names}
    if lowered & FORBIDDEN_NAMES or any("test" in n or "evaluation" in n for n in lowered):
        raise _err("forbidden_input_path", str(p))
    if any(part in ("r1_sealed", "a5-predict-only") for part in p.parts):
        raise _err("forbidden_input_path", str(p))
    if p.suffix != ".jsonl":
        raise _err("input_not_jsonl", str(p))


def _write_exclusive(path: Path | str, raw: bytes) -> None:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(fd, raw)
        os.fsync(fd)
    finally:
        os.close(fd)


def _assignment() -> dict[str, dict[str, Any]]:
    return p3_split.assignment(p3_split.load(p3_split.V2_PATH))


def _parse_config(state: str) -> tuple[dict[str, Any], str]:
    lines = state.splitlines()
    found = [line for line in lines if line.startswith(_CONFIG_PREFIX)]
    if len(found) != 1:
        raise _err("prompt_config_missing", f"found {len(found)} incumbent configuration lines")
    rest = found[0][len(_CONFIG_PREFIX):]
    parsed: dict[str, Any] = {}
    pos = 0
    while pos < len(rest):
        m = _KV_RE.match(rest, pos)
        if m is None:
            raise _err("prompt_config_invalid", repr(rest[pos:pos + 60]))
        key, raw_value = m.group(1), m.group(2).strip()
        if key in parsed:
            raise _err("prompt_config_invalid", f"duplicate key {key}")
        parsed[key] = scalar(raw_value)
        pos = m.end()
    if not parsed:
        raise _err("prompt_config_missing", "empty incumbent configuration")
    canonical = S.incumbent_lines(parsed, None, None, 1.0)[0]
    return parsed, canonical


def _parse_proposal(proposal: Any) -> tuple[dict[str, str] | None, str]:
    if not isinstance(proposal, str) or not proposal.strip():
        raise _err("prompt_proposal_invalid", "proposal is not text")
    first = proposal.splitlines()[0]
    if first == f"Edit: {_EDIT_NO_STRUCTURED}":
        return None, f"Edit: {_EDIT_NO_STRUCTURED}"
    if not first.startswith("Edit: "):
        raise _err("prompt_proposal_invalid", first[:80])
    m = _EDIT_RE.fullmatch(first[len("Edit: "):])
    if m is None:
        raise _err("prompt_proposal_invalid", first[:80])
    edit = {
        "symbol": m.group("symbol"),
        "old": S.fmt(scalar(m.group("old").strip())),
        "new": S.fmt(scalar(m.group("new").strip())),
        "path": m.group("path"),
    }
    canonical = "Edit: " + S.edit_text(edit)
    return edit, canonical


def parse_prompt_opportunity(node: Any, payload: Any) -> dict[str, Any]:
    """Parse one released prompt payload into canonical task/config/edit keys."""
    if not isinstance(node, str) or node not in p3_split.T0_NODES:
        raise _err("task_invalid", repr(node))
    try:
        XC.parse_prompt_payload(payload, require_full_projection=True)
    except XC.XContextError as exc:
        raise _err("prompt_invalid", str(exc)) from exc
    if not isinstance(payload, Mapping) or set(payload) != {"state", "proposal", "question", "options"}:
        raise _err("prompt_invalid", "prompt payload keys differ from the common projection")
    options = payload.get("options")
    if not isinstance(options, list) or len(options) != 12 or not all(isinstance(x, str) for x in options):
        raise _err("prompt_invalid", "prompt options are not twelve strings")
    if not isinstance(payload.get("question"), str) or not payload["question"]:
        raise _err("prompt_invalid", "prompt question is not text")
    state = payload.get("state")
    if not isinstance(state, str):
        raise _err("prompt_invalid", "prompt state is not text")
    m = _NODE_RE.match(state)
    if m is None or m.group(1) != node:
        raise _err("prompt_task_mismatch", f"row node {node!r} vs state node {m.group(1) if m else None!r}")
    _config, active_config = _parse_config(state)
    edit, edit_text = _parse_proposal(payload.get("proposal"))
    exact_key = json.dumps([node, active_config, edit_text], sort_keys=True, separators=(",", ":"))
    task_edit_key = json.dumps([node, edit_text], sort_keys=True, separators=(",", ":"))
    return {"node": node, "active_config": active_config, "edit": edit, "edit_text": edit_text,
            "exact_key": exact_key, "task_edit_key": task_edit_key}


def _load_exposure_file(path: Path | str, expected_sha256: str, *, split_doc: dict | None = None,
                        assign: dict | None = None) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    path = Path(path)
    _refuse_path(path)
    if not isinstance(expected_sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", expected_sha256):
        raise _err("input_digest_required", str(path))
    raw = path.read_bytes()
    actual = _sha(raw)
    if actual != expected_sha256:
        raise _err("input_digest_mismatch", f"{path}: {actual} != {expected_sha256}")
    assign = assign if assign is not None else _assignment()
    out: list[dict[str, Any]] = []
    seen: set[str] = set()
    meta_counts: dict[str, Any] = {"rows": 0, "by_split": {}, "by_node": {}, "by_source": {}}
    for line_no, line in enumerate(raw.splitlines(), 1):
        if not line.strip():
            continue
        row = _strict_json(line, f"{path.name}:{line_no}")
        if not isinstance(row, Mapping):
            raise _err("input_row_invalid", f"{path.name}:{line_no} not an object")
        if set(row) != ENTRY_KEYS:
            extra = sorted(set(row) - ENTRY_KEYS)
            missing = sorted(ENTRY_KEYS - set(row))
            raise _err("input_row_keys_invalid",
                       f"{path.name}:{line_no} extra={extra} missing={missing}")
        pid, inst, node = row["proposal_id"], row["instance"], row["node"]
        if not isinstance(pid, str) or not pid or pid in seen:
            raise _err("input_row_invalid", f"{path.name}:{line_no} bad or duplicate proposal_id")
        if not isinstance(inst, str) or not isinstance(node, str):
            raise _err("input_row_invalid", f"{path.name}:{line_no} bad instance/node")
        entry = assign.get(inst)
        if entry is None or entry["node"] != node:
            raise _err("input_row_identity_invalid", f"{path.name}:{line_no} {pid}")
        if entry["split"] == "test":
            raise _err("input_contains_test_row", f"{path.name} sha256={actual} row={pid} instance={inst}")
        if entry["split"] not in ("train", "dev"):
            raise _err("input_split_invalid", f"{path.name}:{line_no} split={entry['split']}")
        opportunity = parse_prompt_opportunity(node, row["prompt"])
        opportunity.update({"proposal_id": pid, "instance": inst, "split": entry["split"]})
        out.append(opportunity)
        seen.add(pid)
        meta_counts["rows"] += 1
        meta_counts["by_split"][entry["split"]] = meta_counts["by_split"].get(entry["split"], 0) + 1
        meta_counts["by_node"][node] = meta_counts["by_node"].get(node, 0) + 1
        source = pid.split(":", 1)[0]
        meta_counts["by_source"][source] = meta_counts["by_source"].get(source, 0) + 1
    meta = {"path": str(path), "sha256": actual, "rows": meta_counts["rows"],
            "by_split": dict(sorted(meta_counts["by_split"].items())),
            "by_node": dict(sorted(meta_counts["by_node"].items())),
            "by_source": dict(sorted(meta_counts["by_source"].items()))}
    return out, meta


def build_map(files: Sequence[tuple[str, Path | str, str]]) -> dict[str, Any]:
    """Build the keys-only training-exposure map from cleared train/dev input files."""
    if not files:
        raise _err("inputs_required")
    assign = _assignment()
    exact: set[str] = set()
    task_edit: set[str] = set()
    inputs = []
    by_split: dict[str, int] = {}
    by_node: dict[str, int] = {}
    for label, path, sha in files:
        rows, meta = _load_exposure_file(path, sha, assign=assign)
        meta["label"] = str(label)
        inputs.append(meta)
        for row in rows:
            exact.add(row["exact_key"])
            task_edit.add(row["task_edit_key"])
        for split, n in meta["by_split"].items():
            by_split[split] = by_split.get(split, 0) + n
        for node, n in meta["by_node"].items():
            by_node[node] = by_node.get(node, 0) + n
    body = {
        "schema": SCHEMA,
        "inputs": inputs,
        "counts": {"rows": int(sum(i["rows"] for i in inputs)),
                   "unique_exact_keys": len(exact),
                   "unique_task_edit_keys": len(task_edit),
                   "by_split": dict(sorted(by_split.items())),
                   "by_node": dict(sorted(by_node.items()))},
        "exact_keys": sorted(exact),
        "task_edit_keys": sorted(task_edit),
    }
    body["map_sha256"] = _sha(_canonical_bytes(body))
    return body


def _map_sets(map_doc: Mapping[str, Any]) -> tuple[set[str], set[str], str]:
    if not isinstance(map_doc, Mapping) or map_doc.get("schema") != SCHEMA:
        raise _err("map_schema_invalid")
    body = dict(map_doc)
    digest = body.pop("map_sha256", None)
    if not isinstance(digest, str) or digest != _sha(_canonical_bytes(body)):
        raise _err("map_digest_mismatch")
    exact = map_doc.get("exact_keys")
    task_edit = map_doc.get("task_edit_keys")
    if not isinstance(exact, list) or not isinstance(task_edit, list) or \
            not all(isinstance(x, str) for x in exact) or not all(isinstance(x, str) for x in task_edit):
        raise _err("map_keys_invalid")
    return set(exact), set(task_edit), digest


def _load_opportunities(path: Path | str, expected_sha256: str) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    path = Path(path)
    _refuse_path(path)
    if not isinstance(expected_sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", expected_sha256):
        raise _err("input_digest_required", str(path))
    raw = path.read_bytes()
    actual = _sha(raw)
    if actual != expected_sha256:
        raise _err("input_digest_mismatch", f"{path}: {actual} != {expected_sha256}")
    out = []
    for line_no, line in enumerate(raw.splitlines(), 1):
        if not line.strip():
            continue
        row = _strict_json(line, f"{path.name}:{line_no}")
        if not isinstance(row, Mapping):
            raise _err("opportunity_invalid", f"{path.name}:{line_no} not an object")
        extra = set(row) - OPTIONAL_OPP_KEYS
        missing = {"proposal_id", "arm", "node", "prompt"} - set(row)
        if extra or missing:
            raise _err("opportunity_keys_invalid",
                       f"{path.name}:{line_no} extra={sorted(extra)} missing={sorted(missing)}")
        arm = row["arm"]
        if not isinstance(arm, str) or arm not in ("F", "X"):
            raise _err("opportunity_arm_invalid", f"{path.name}:{line_no} arm={arm!r}")
        parsed = parse_prompt_opportunity(row["node"], row["prompt"])
        parsed["arm"] = arm
        parsed["proposal_id"] = row["proposal_id"]
        out.append(parsed)
    return out, {"path": str(path), "sha256": actual, "rows": len(out)}


def classify_opportunities(map_doc: Mapping[str, Any], opportunities: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Classify opportunities by arm and task against a frozen exposure map."""
    exact, task_edit, map_sha = _map_sets(map_doc)
    counts: dict[str, dict[str, dict[str, int]]] = {}
    for arm in ("F", "X"):
        counts[arm] = {task: {cls: 0 for cls in CLASSES} for task in PRIMARY_TASKS}
    for row in opportunities:
        arm = row.get("arm")
        if arm not in ("F", "X"):
            raise _err("opportunity_arm_invalid", repr(arm))
        node = row.get("node")
        if isinstance(row, Mapping) and "exact_key" in row and "task_edit_key" in row:
            parsed = row
        else:
            parsed = parse_prompt_opportunity(node, row.get("prompt"))
        if parsed["exact_key"] in exact:
            cls = "exact"
        elif parsed["task_edit_key"] in task_edit:
            cls = "same_task_edit_other_config"
        else:
            cls = "neither"
        target = counts[arm].setdefault(node, {c: 0 for c in CLASSES})
        target[cls] += 1
    arms_out = {}
    for arm in ("F", "X"):
        tasks = counts[arm]
        totals = {cls: int(sum(tasks[t][cls] for t in tasks)) for cls in CLASSES}
        arms_out[arm] = {
            "tasks": {t: {**tasks[t], "total": int(sum(tasks[t].values()))} for t in sorted(tasks)},
            "totals": {**totals, "total": int(sum(totals.values()))},
        }
    return {
        "schema": CLASSIFY_SCHEMA,
        "map_sha256": map_sha,
        "arms": arms_out,
    }


def check_roster_audit_seed_overlap(roster: Mapping[str, Any], *,
                                     historical_seeds: Sequence[int] | None = None) -> dict[str, Any]:
    """Check §4A confirmation audit seeds against historical label seed sets."""
    from r1.c3 import a4_confirmation_roster as CR
    try:
        report = CR.check_confirmation_roster(roster)
    except CR.ConfirmationRosterError as exc:
        raise _err("roster_invalid", str(exc)) from exc
    if historical_seeds is None:
        from r1.c3 import gate_input_builder as B
        historical = sorted(set(int(x) for x in B.T0_LABEL_SEEDS) | set(int(x) for x in B.D3_LABEL_SEEDS))
    else:
        historical = sorted({int(x) for x in historical_seeds})
    audit = sorted({int(seed) for start in roster["starts"] for seed in start["audit_seeds"]})
    common = sorted(set(audit) & set(historical))
    return {
        "schema": SEED_SCHEMA,
        "roster_sha256": report["roster_sha256"],
        "historical_label_seeds": historical,
        "roster_audit_seed_count": len(audit),
        "unique_roster_audit_seeds": len(set(audit)),
        "common_seeds": common,
        "common_count": len(common),
        "expected_zero": len(common) == 0,
        "pass": len(common) == 0,
    }


def _pairs(items: Sequence[str], what: str) -> dict[str, str]:
    out = {}
    for item in items:
        if "=" not in item:
            raise _err("cli_argument_invalid", f"{what} must be LABEL=VALUE")
        label, value = item.split("=", 1)
        if not label or not value or label in out:
            raise _err("cli_argument_invalid", f"{what} label={label!r}")
        out[label] = value
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build-map")
    b.add_argument("--input", action="append", default=[])
    b.add_argument("--expected-sha256", action="append", default=[])
    b.add_argument("--out", required=True, type=Path)
    c = sub.add_parser("classify")
    c.add_argument("--map", required=True, type=Path)
    c.add_argument("--expected-map-sha256", required=True)
    c.add_argument("--opportunities", required=True, type=Path)
    c.add_argument("--expected-sha256", required=True)
    c.add_argument("--out", required=True, type=Path)
    s = sub.add_parser("check-seeds")
    s.add_argument("--roster", required=True, type=Path)
    s.add_argument("--out", type=Path)
    args = ap.parse_args(argv)
    try:
        if args.cmd == "build-map":
            inputs = _pairs(args.input, "--input")
            shas = _pairs(args.expected_sha256, "--expected-sha256")
            if set(inputs) != set(shas):
                raise _err("cli_argument_invalid", "input and expected-sha256 labels differ")
            doc = build_map([(label, path, shas[label]) for label, path in sorted(inputs.items())])
            raw = _canonical_bytes(doc)
            _write_exclusive(args.out, raw)
            print(json.dumps({"schema": doc["schema"], "rows": doc["counts"]["rows"],
                              "unique_exact_keys": doc["counts"]["unique_exact_keys"],
                              "unique_task_edit_keys": doc["counts"]["unique_task_edit_keys"],
                              "map_sha256": doc["map_sha256"], "file_sha256": _sha(raw),
                              "out": str(args.out)}, sort_keys=True))
            return 0
        if args.cmd == "classify":
            map_raw = args.map.read_bytes()
            if _sha(map_raw) != args.expected_map_sha256:
                raise _err("map_digest_mismatch", "map file digest differs from --expected-map-sha256")
            map_doc = _strict_json(map_raw, "map")
            opps, meta = _load_opportunities(args.opportunities, args.expected_sha256)
            result = classify_opportunities(map_doc, opps)
            result["opportunities"] = meta
            raw = _canonical_bytes(result)
            _write_exclusive(args.out, raw)
            print(json.dumps({"schema": result["schema"], "map_sha256": result["map_sha256"],
                              "opportunities_sha256": meta["sha256"],
                              "file_sha256": _sha(raw), "out": str(args.out)}, sort_keys=True))
            return 0
        if args.cmd == "check-seeds":
            roster = _strict_json(args.roster.read_bytes(), "roster")
            result = check_roster_audit_seed_overlap(roster)
            raw = _canonical_bytes(result)
            if args.out is not None:
                _write_exclusive(args.out, raw)
            print(json.dumps({"schema": result["schema"], "common_count": result["common_count"],
                              "pass": result["pass"], "roster_sha256": result["roster_sha256"]},
                             sort_keys=True))
            return 0
    except (ExposureMapError, OSError, ValueError, TypeError, KeyError) as exc:
        print(f"STOP: {getattr(exc, 'code', 'input_invalid')}")
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
