#!/usr/bin/env python3
"""Render the 49 D.3a rev6 engineering launch records from ``manifest.json``.

ENGINEERING_ONLY. The records are routing records, not evidence: every record says
``status: prepared-engineering-only`` and carries ``observed: {path, probe: true}``.
They carry the engineering run id ``d3a-eng-rev6-20261129-a``; the reserved production
run id is an unset field that is filled only at the P9 binding (R1-D3A-RUNID-HOLD).
Run from this directory:

    python3 render_records.py --repo-commit fd7e98f3...

The script reads no label, test or evaluation value; it only writes JSON files under this
record directory. It is deterministic: the same manifest and repo commit give the same bytes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
NODES = ("digits_mlp", "openml_breast_w", "openml_climate", "openml_credit_approval",
         "openml_ionosphere", "openml_sonar", "tabular_mlp")
ARMS = ("A0", "A0R", "A1", "A2", "FIXR3", "EGATE", "LADDER")
SEEDS = list(range(6201, 6219))
ENGINEERING_RUN_ID = "d3a-eng-rev6-20261129-a"
PRODUCTION_RUN_ID = None  # filled only at the P9 binding (R1-D3A-RUNID-HOLD)
PRODUCTION_RUN_ID_BINDING = "unset; filled only at the P9 binding (R1-D3A-RUNID-HOLD)"
REMOTE_ROOT = "/home/dowling/r1_tracks/work/d3a_prod_20261128/runs"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_json(path: Path, obj) -> str:
    text = json.dumps(obj, indent=1, sort_keys=True) + "\n"
    path.write_text(text, encoding="utf-8")
    return sha256_bytes(text.encode())


def environment(manifest: dict, repo_commit: str) -> dict:
    route = manifest["route"]
    env = route["environment"]
    return {
        "cpu_affinity": f"{route['cpu_affinity']} (probe, driver, workers, server, chunk)",
        "harness_commit": manifest["harness_commit"],
        "llamacpp": route["server_argv"][0],
        "llamacpp_sha256": route["llama_server_sha256"],
        "model": f"{manifest['proposer']['alias']} Q4_K_M",
        "model_sha256": manifest["proposer"]["model_sha256"],
        "packages": env["packages"],
        "python": env["python"],
        "python_interpreter": env["interpreter"],
        "python_interpreter_sha256": env["interpreter_sha256"],
        "python_version": env["python_version"],
        "pythonpath_audit_shim": env["pythonpath_audit_shim"],
        "pythonpath_audit_shim_tree_sha256": env["shim_tree_sha256"],
        "repo_commit": repo_commit,
        "server_argv_sha256": sha256_bytes(
            json.dumps(route["server_argv"], sort_keys=True, separators=(",", ":")).encode()),
    }


def launch(manifest: dict, manifest_sha: str, repo_commit: str, arm: str, node: str) -> dict:
    route = manifest["route"]
    return {
        "W": manifest["W"],
        "arm": arm,
        "campaign_model_source": manifest["campaign_model_source"],
        "cpu_lease_path": route["cpu_lease_path"],
        "hardware": {
            "campaign_model": manifest["campaign_model"],
            "cpu_affinity": route["cpu_affinity"],
            "environment_freeze": environment(manifest, repo_commit),
            "proposer_gpu_uuid": route["gpu_uuid"],
            "proposer_model": manifest["proposer"]["alias"],
            "required_memory_mib": 22000,
        },
        "host": route["host"],
        "instance_seeds": SEEDS,
        "launcher": "ssh",
        "lease_path": route["gpu_lease_path"],
        "llm_cap": manifest["llm_cap"],
        "manifest": {"path": "manifest.json", "sha256": manifest_sha},
        "node": node,
        "observed": {"path": "observed.json", "probe": True},
        "production_run_id": PRODUCTION_RUN_ID,
        "production_run_id_binding": PRODUCTION_RUN_ID_BINDING,
        "remote_dir": f"{REMOTE_ROOT}/{arm}__{node}__r0",
        "repetition": 0,
        "retry_ledger": {
            "attempts": [{"attempt_id": "a01", "state": "current"}],
            "chunk": {
                "arm": arm,
                "gpu_model": manifest["campaign_model"],
                "instance_seeds": SEEDS,
                "manifest_sha256": manifest_sha,
                "node": node,
                "repetition": 0,
                "stage": manifest["stage"],
            },
            "run_id": ENGINEERING_RUN_ID,
            "schema": "r1_d3_retry_ledger/v1",
        },
        "schema": "r1_d3_launch/v1",
        "scope": route["scope"],
        "stage": manifest["stage"],
        "status": "prepared-engineering-only",
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-commit", default="fd7e98f37cf05a89baae20d1d84756753d24cf7e")
    args = ap.parse_args()
    manifest_bytes = (HERE / "manifest.json").read_bytes()
    manifest = json.loads(manifest_bytes)
    manifest_sha = sha256_bytes(manifest_bytes)
    out_dir = HERE / "launch_records"
    out_dir.mkdir(exist_ok=True)
    rows = []
    for node in NODES:
        for arm in ARMS:
            record = launch(manifest, manifest_sha, args.repo_commit, arm, node)
            rel = f"launch_records/{arm}__{node}__r0.json"
            digest = write_json(HERE / rel, record)
            rows.append({
                "arm": arm,
                "cpu_lease_path": record["cpu_lease_path"],
                "gpu_model": record["hardware"]["campaign_model"],
                "gpu_uuid": record["hardware"]["proposer_gpu_uuid"],
                "instance_seeds": SEEDS,
                "launch_record": rel,
                "launch_record_sha256": digest,
                "lease_path": record["lease_path"],
                "manifest_sha256": manifest_sha,
                "node": node,
                "remote_dir": record["remote_dir"],
                "repetition": 0,
                "run_id": ENGINEERING_RUN_ID,
                "stage": manifest["stage"],
            })
    write_json(HERE / "chunk_matrix.json", {
        "chunks": len(rows),
        "engineering_run_id": ENGINEERING_RUN_ID,
        "production_run_id": PRODUCTION_RUN_ID,
        "production_run_id_binding": PRODUCTION_RUN_ID_BINDING,
        "rows": rows,
        "schema": "r1_d3_chunk_matrix/v1",
    })
    # The exemplar is byte-identical to the A0/digits_mlp record.
    exemplar = (out_dir / "A0__digits_mlp__r0.json").read_bytes()
    (HERE / "launch_A0_digits_mlp_r0.json").write_bytes(exemplar)
    print(f"manifest_sha256={manifest_sha}")
    print(f"records={len(rows)} exemplar={sha256_bytes(exemplar)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
