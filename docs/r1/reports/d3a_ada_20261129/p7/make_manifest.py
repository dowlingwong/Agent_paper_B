#!/usr/bin/env python3
"""Build the Ada-route D.3 campaign manifest for the P7 engineering smoke.

ENGINEERING_ONLY. The design values, seeds, budgets, pre-declaration (revision 6) and
analysis pins are unchanged from the reviewed TASL-2 manifest; only the recorded
campaign model, host, leases, interpreter/shim and server paths move to the Ada route.
The model sha256 is computed from the staged file, not typed.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path("/data1/zli538/paperb_d3a_20261129")
REPO = ROOT / "repo" / "paper"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    model = ROOT / "models" / "google_gemma-4-31B-it-Q4_K_M.gguf"
    binary = ROOT / "opt" / "llama.cpp" / "build" / "bin" / "llama-server"
    env = {
        "interpreter": "/home/zli538/.local/share/uv/python/cpython-3.11.12-linux-x86_64-gnu/bin/python3.11",
        "interpreter_sha256": sha256(
            Path("/home/zli538/.local/share/uv/python/cpython-3.11.12-linux-x86_64-gnu/bin/python3.11")
        ),
        "packages": {"numpy": "2.4.4", "pandas": "3.0.3", "scikit-learn": "1.8.0", "scipy": "1.17.1"},
        "python": str(ROOT / "venv" / "bin" / "python"),
        "python_version": "3.11.12",
        "pythonpath_audit_shim": str(ROOT / "pydeps_audit_ada"),
        "shim_tree_sha256": "b69a44d009d204c44f6c066b630c11a7e7ec96364f421d236fd7be76ec6c0804",
    }
    manifest = {
        "schema": "r1_d3_campaign_manifest/v1",
        "stage": "a",
        "campaign_model": "NVIDIA RTX 6000 Ada Generation",
        "campaign_model_source": {
            "path": "docs/r1/proposals/d3_design_20261126/D3_G1_G6_DESIGN_REV6_LAUNCHERS_20261126.md",
            "sha256": "0d696535d94395c85592c7ac9483790483966bbe0bf48961d132c50aa49b922d",
        },
        "proposer": {
            "model": "gemma4_31b", "alias": "gemma4_31b",
            "base_url": "http://127.0.0.1:8095/v1",
            "model_sha256": sha256(model),
            "schema": "manager_proposal/v1", "temperature": 0.2, "thinking": False,
        },
        "harness_commit": "9bb416805175149eb87b71f28d77530572aa4bce",
        "constants": {
            "path": "docs/r1/reports/d3_g2_20261127/d3_constants.json",
            "sha256": "4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93",
        },
        "noise": {
            "path": "results/r1/noise/D28_REPAIR_20261027/summary.json",
            "sha256": "3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310",
        },
        "predeclaration": {
            "path": "docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261128_R6.md",
            "sha256": "a3026628b0fce2a05e862323d3572d4b08f008a234b5196dee75013069e02227",
        },
        "split": {
            "path": "r1/c3/splits/c3_p3_split_v1.json",
            "sha256": "b5967dd74a5b2a8bfd5f936aa57d00a231199eb36eedad5f005e3e0d6a71e569",
        },
        "W": 20, "llm_cap": 80, "trial_budget": 80,
        "memory_mode": "append_only_summary",
        "verify_runs": 2, "verify_seed_base": 20000, "verify_split_policy": "vary",
        "nodes": ["digits_mlp", "openml_breast_w", "openml_climate", "openml_credit_approval",
                  "openml_ionosphere", "openml_sonar", "tabular_mlp"],
        "arms": ["A0", "A0R", "A1", "A2", "FIXR3", "EGATE", "LADDER"],
        "data_cache_root": str(ROOT / "work" / "data_cache"),
        "route": {
            "host": "ucrtasl",
            "gpu_uuid": "GPU-3719bd35-06de-4674-7c7a-e56136fed589",
            "gpu_model": "NVIDIA RTX 6000 Ada Generation",
            "driver": "545.23.08",
            "launcher": "direct-ssh-tmux",
            "cpu_affinity": "64-79",
            "cpu_lease_path": "/data1/zli538/r1_locks/cpus-64-79.lock",
            "gpu_lease_path": "/data1/zli538/r1_locks/gpu7.lock",
            "required_memory_mib": 22000,
            "scope": "systemd-run --user --scope -p Delegate=yes -p MemoryMax=20G -p MemorySwapMax=0",
            "environment": {
                "python": env["python"],
                "python_version": env["python_version"],
                "interpreter": env["interpreter"],
                "interpreter_sha256": env["interpreter_sha256"],
                "pythonpath_audit_shim": env["pythonpath_audit_shim"],
                "shim_tree_sha256": env["shim_tree_sha256"],
                "packages": env["packages"],
            },
            "llama_server_sha256": sha256(binary),
            "llama_server_build": "0.7.0-dev (build 11669, commit 620d2225c)",
            "model_path": str(model),
            "server_argv": [
                str(binary), "-m", str(model), "--host", "127.0.0.1", "--port", "8095",
                "-ngl", "999", "-c", "32768", "-np", "1", "--jinja",
                "--chat-template-kwargs", '{"enable_thinking":false}',
                "--cache-type-k", "q8_0", "--cache-type-v", "q8_0", "--no-webui",
            ],
        },
    }
    out = Path(__file__).resolve().parent / "manifest.json"
    out.write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")
    # The adapter hashes the four pinned files against this checkout before a run.
    print(json.dumps({"manifest": str(out), "sha256": sha256(out)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
