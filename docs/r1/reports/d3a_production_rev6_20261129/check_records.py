#!/usr/bin/env python3
"""Validate the rev6 manifest and all 49 engineering launch records.

Run inside a clean checkout of the review base with the D.3 audit environment:

    python3 docs/r1/reports/d3a_production_rev6_20261129/check_records.py --repo-root .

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
RUN_ID = "d3a-prod-20261128-a"


def sha_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-root", default=".")
    args = ap.parse_args()
    sys.path.insert(0, str(Path(args.repo_root).resolve()))
    from r1.c3.d3.adapter import load_manifest
    from r1.c3.d3.launch import validate_deployment_launch

    manifest_path = HERE / "manifest.json"
    manifest_bytes = manifest_path.read_bytes()
    manifest_sha = hashlib.sha256(manifest_bytes).hexdigest()
    manifest = load_manifest(manifest_path, repo_root=Path(args.repo_root), check_files=True)
    assert manifest.stage == "a"
    assert manifest.nodes == NODES and set(manifest.arms) == set(ARMS)

    matrix = json.loads((HERE / "chunk_matrix.json").read_text())
    rows = matrix["rows"]
    assert matrix["chunks"] == 49 == len(rows)
    seen = set()
    for row in rows:
        key = (row["node"], row["arm"])
        assert key not in seen, key
        seen.add(key)
        assert row["manifest_sha256"] == manifest_sha
        assert row["run_id"] == RUN_ID
        assert row["instance_seeds"] == SEEDS
        assert row["launch_record"] == f"launch_records/{row['arm']}__{row['node']}__r0.json"
        path = HERE / row["launch_record"]
        assert sha_file(path) == row["launch_record_sha256"]
        record = json.loads(path.read_text())
        validate_deployment_launch(record)
        assert record["manifest"]["sha256"] == manifest_sha
        assert record["retry_ledger"]["chunk"]["manifest_sha256"] == manifest_sha
        assert record["retry_ledger"]["run_id"] == RUN_ID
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
    print(f"PASS: manifest {manifest_sha}; {len(rows)} records; exemplar {hashlib.sha256(exemplar).hexdigest()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
