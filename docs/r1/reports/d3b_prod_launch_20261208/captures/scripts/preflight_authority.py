#!/usr/bin/env python3
"""Pre-GPU authority preflight for the D.3b production run.

Runs the reviewed d3b_launch gate on the published main and the signed note before any
campaign process starts.  It reads no label, evaluation value or prediction vector.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent / "code"))
from r1.c3.d3 import adapter
from r1.c3.d3.d3b_launch import read_authority, verify_campaign_environment


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", type=Path, required=True)
    ap.add_argument("--launch", type=Path, required=True)
    ap.add_argument("--note", required=True)
    ap.add_argument("--deployment", type=Path, required=True)
    ap.add_argument("--roster", type=Path, required=True)
    ap.add_argument("--record", type=Path, required=True)
    ap.add_argument("--artifacts", type=Path, required=True)
    ap.add_argument("--base", type=Path, required=True)
    ap.add_argument("--host-config", type=Path, required=True)
    ap.add_argument("--repo-root", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    manifest = adapter.load_manifest(args.manifest)
    launch = json.loads(args.launch.read_text())
    gate_args = SimpleNamespace(
        d3b_note=args.note,
        d3b_deployment=args.deployment,
        d3b_roster=args.roster,
        d3b_record=args.record,
        d3b_artifacts=args.artifacts,
        d3b_base=args.base,
        d3b_host_config=args.host_config,
        repo_root=args.repo_root,
    )
    fields, deployment, env = read_authority(gate_args, manifest, launch)
    verify_campaign_environment(manifest.raw["route"], env)
    out = {
        "status": "PASS",
        "check": "d3b_authority_and_environment",
        "run_id": fields["run_id"],
        "paper_commit": fields["paper_commit"],
        "note_sha256": hashlib.sha256(
            subprocess.check_output(["git", "-C", str(args.repo_root), "show",
                                     f"refs/remotes/origin/main:{args.note}"])
        ).hexdigest(),
        "deployment_sha256": fields["deployment_manifest_sha256"],
        "roster_sha256": deployment["chunk_roster"]["sha256"],
        "campaign_environment_receipt_sha256": fields["campaign_environment_receipt_sha256"],
        "same_job_smoke_receipt_sha256": fields["same_job_smoke_receipt_sha256"],
        "arms_frozen_record_sha256": fields["arms_frozen_record_sha256"],
        "overlay_tree_sha256": env["overlay_tree_sha256"],
        "interpreter": sys.executable,
        "pythonpath": __import__("os").environ.get("PYTHONPATH"),
    }
    args.out.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps(out, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
