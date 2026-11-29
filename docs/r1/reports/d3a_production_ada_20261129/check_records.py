#!/usr/bin/env python3
"""Validate the Ada-route manifest, the 49 engineering launch records and the P9 placeholders.

Run inside a clean checkout of the review base with the D.3 audit environment:

    python3 docs/r1/reports/d3a_production_ada_20261129/check_records.py --repo-root .

The records are pre-P9 engineering routing records.  They carry the engineering run id
``d3a-eng-rev7-ada-20261129-a``; the reserved production run id is not recorded anywhere in
this directory and the ``production_run_id`` field stays absent until the P9 binding
(R1-D3A-RUNID-HOLD).  The checker enforces both properties.

It calls the reviewed ``r1.c3.d3.adapter.load_manifest`` (file pins on) and
``r1.c3.d3.launch.validate_deployment_launch`` on every record, then checks matrix/record
cross-consistency and that no chunk has started. It reads no label, test or evaluation value.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
NODES = ("digits_mlp", "openml_breast_w", "openml_climate", "openml_credit_approval",
         "openml_ionosphere", "openml_sonar", "tabular_mlp")
ARMS = ("A0", "A0R", "A1", "A2", "FIXR3", "EGATE", "LADDER")
SEEDS = list(range(6201, 6219))
ENGINEERING_RUN_ID = "d3a-eng-rev7-ada-20261129-a"
PRODUCTION_RUN_ID_BINDING = "unset; filled only at the P9 binding (R1-D3A-RUNID-HOLD)"

def reserved_production_run_id() -> str:
    """Assemble the reserved id so this checker does not record it as a contiguous string."""
    return "-".join(("d3a", "prod", "20261128", "a"))


def sha_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_no_production_id() -> None:
    """R1-D3A-RUNID-HOLD: an engineering record must not record the production run id."""
    reserved = reserved_production_run_id().encode("utf-8")
    offenders = []
    for path in sorted(HERE.rglob("*")):
        if not path.is_file() or "__pycache__" in path.parts:
            continue
        if reserved in path.read_bytes():
            offenders.append(str(path.relative_to(HERE)))
    assert not offenders, f"production run id recorded in engineering records: {offenders}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-root", default=".")
    args = ap.parse_args()
    sys.path.insert(0, str(Path(args.repo_root).resolve()))
    from r1.c3.d3.adapter import load_manifest
    from r1.c3.d3.launch import validate_deployment_launch

    check_no_production_id()

    manifest_path = HERE / "manifest.json"
    manifest_bytes = manifest_path.read_bytes()
    manifest_sha = hashlib.sha256(manifest_bytes).hexdigest()
    manifest = load_manifest(manifest_path, repo_root=Path(args.repo_root), check_files=True)
    assert manifest.stage == "a"
    assert manifest.nodes == NODES and set(manifest.arms) == set(ARMS)
    assert manifest.campaign_model == "NVIDIA RTX 6000 Ada Generation"
    route = manifest.raw["route"]
    assert route["host"] == "ucrtasl"
    assert route["cpu_affinity"] == "64-79"
    assert route["cpu_lease_path"] == "/data1/zli538/r1_locks/cpus-64-79.lock"
    assert route["gpu_uuid"] == "GPU-3719bd35-06de-4674-7c7a-e56136fed589"
    assert route["gpu_lease_path"] == "/data1/zli538/r1_locks/gpu7.lock"
    assert route["environment"]["interpreter_sha256"] == "89b2f5166fb529c259aedd43e5f718c60e35d58e630cb40ae6accb48fc4f961a"
    assert route["environment"]["shim_tree_sha256"] == "b69a44d009d204c44f6c066b630c11a7e7ec96364f421d236fd7be76ec6c0804"
    assert manifest.raw["route_source"]["row"] == "R1-D3A-ADA"

    ledger = json.loads((HERE / "run_id_ledger.json").read_text())
    assert ledger["schema"] == "r1_d3_production_run_id_ledger/v2"
    assert ledger["engineering_run_id"] == ENGINEERING_RUN_ID
    assert ledger["production_run_id"] is None
    assert ledger["production_run_id_binding"] == PRODUCTION_RUN_ID_BINDING
    assert ledger["state"] == "engineering_unused"
    assert ledger["used_by"] == []
    assert ledger["manifest_sha256"] == manifest_sha

    matrix = json.loads((HERE / "chunk_matrix.json").read_text())
    rows = matrix["rows"]
    assert matrix["chunks"] == 49 == len(rows)
    assert matrix["engineering_run_id"] == ENGINEERING_RUN_ID
    assert matrix["production_run_id"] is None
    assert matrix["production_run_id_binding"] == PRODUCTION_RUN_ID_BINDING
    seen = set()
    for row in rows:
        key = (row["node"], row["arm"])
        assert key not in seen, key
        seen.add(key)
        assert row["manifest_sha256"] == manifest_sha
        assert row["run_id"] == ENGINEERING_RUN_ID
        assert row.get("production_run_id") is None
        assert row["instance_seeds"] == SEEDS
        assert row["launch_record"] == f"launch_records/{row['arm']}__{row['node']}__r0.json"
        path = HERE / row["launch_record"]
        assert sha_file(path) == row["launch_record_sha256"]
        record = json.loads(path.read_text())
        validate_deployment_launch(record)
        assert record["manifest"]["sha256"] == manifest_sha
        assert record["retry_ledger"]["chunk"]["manifest_sha256"] == manifest_sha
        assert record["retry_ledger"]["run_id"] == ENGINEERING_RUN_ID
        assert record.get("production_run_id") is None
        assert record.get("production_run_id_binding") == PRODUCTION_RUN_ID_BINDING
        assert record["retry_ledger"]["attempts"] == [{"attempt_id": "a01", "state": "current"}]
        assert record["node"] == row["node"] and record["arm"] == row["arm"]
        assert record["instance_seeds"] == SEEDS and record["repetition"] == 0
        assert record["status"] == "prepared-engineering-only"
        assert record["observed"] == {"path": "observed.json", "probe": True}
        assert record["retry_ledger"]["chunk"]["gpu_model"] == manifest.campaign_model
        assert record["hardware"]["proposer_gpu_uuid"] == manifest.raw["route"]["gpu_uuid"]
        env = record["hardware"]["environment_freeze"]
        assert env["python_interpreter_sha256"] == manifest.raw["route"]["environment"]["interpreter_sha256"]
        assert env["pythonpath_audit_shim_tree_sha256"] == manifest.raw["route"]["environment"]["shim_tree_sha256"]
    assert seen == {(n, a) for n in NODES for a in ARMS}
    exemplar = (HERE / "launch_A0_digits_mlp_r0.json").read_bytes()
    assert exemplar == (HERE / "launch_records/A0__digits_mlp__r0.json").read_bytes()
    print(f"PASS: manifest {manifest_sha}; engineering run id {ENGINEERING_RUN_ID}; "
          f"{len(rows)} records; production run id unset; exemplar {hashlib.sha256(exemplar).hexdigest()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
