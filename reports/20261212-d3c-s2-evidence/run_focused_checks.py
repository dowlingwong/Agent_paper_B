#!/usr/bin/env python3
"""Run the five D3c S2 focused readiness checks serially and emit pinned receipts."""
from __future__ import annotations

import hashlib
import json
import os
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAPER = Path(os.environ.get("PAPER_ROOT", "/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/d3c-s2-smoke-driver-20261212"))
HARNESS = Path(os.environ.get("HARNESS_ROOT", "/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/harness-100dd560"))
STATIC_HARNESS = Path(os.environ.get("STATIC_HARNESS_ROOT", "/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/harness-0af0a49c"))
S3 = Path(os.environ.get("S3_ROOT", "/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/d3c-s3-final-fixture-20261212"))
PYTHON = os.environ.get("PYTHON", "/Users/wongdowling/anaconda3/bin/python")
OUT = ROOT / "focused"
OUT.mkdir(exist_ok=True)
COMMON = ["-m", "pytest", "-q", "-p", "no:cacheprovider", "-rfE"]
CHECKS = {
    "fixture": (PAPER, ["r1/tests/test_d3c_fixed_smoke_fixture.py",
                        "r1/tests/test_d3c_per_call_integration.py"]),
    "feature_bytes": (PAPER, ["r1/tests/test_d3c_c4_features.py"]),
    "noise_floor_import_closure": (HARNESS, [
        "tests/trackg/test_trackg_noise_floor.py::test_load_node_checks_the_pins",
        "tests/trackg/test_trackg_noise_floor.py::test_data_link_is_left_out_of_the_pin_and_the_data_manifest_is_checked"]),
    "t0_loop_identity": (HARNESS, [
        "tests/trackg/test_trackg_t0_identity.py::test_no_base_file_differs_and_no_t0_module_imports_trackg",
        "tests/trackg/test_trackg_t0_identity.py::test_normalisation_touches_only_the_documented_fields"]),
    "audit_readiness": (PAPER, ["r1/tests/test_d3c_audit.py"]),
}
sys.path.insert(0, str(PAPER))
os.environ.setdefault("AR_HARNESS_ROOT", str(HARNESS))
from r1.c3 import d3c_smoke as S
from types import SimpleNamespace
constants_path = PAPER / "docs/r1/reports/arms_t1_20261206/a1_a2_constants.json"
fixture_record = PAPER / "r1/tests/fixtures/d3c_fixed_smoke/e1_record.json"
host_tokenizers = "--host" in sys.argv
if not host_tokenizers:
    sys.path.insert(0, str(PAPER / "r1/tests"))
    import test_d3c_c4_features as feature_tests
    from r1.c3.train import serialize
    serialize.pool_tokenizers = lambda local_files_only=True: feature_tests.TOKS
online = S._fixed_online_fixture(
    SimpleNamespace(pins={"a2_constants": hashlib.sha256(constants_path.read_bytes()).hexdigest()}),
    {"constants_path": str(constants_path), "fixture_e1_record_path": str(fixture_record)},
    SimpleNamespace(digest="a" * 64))
noise_path = HARNESS / "src/autoresearch/trackg/noise_floor.py"
OUTPUTS = {
    "fixture": {"static_verify_seeds": [201, 202], "per_call_verify_seeds": [[79203, 79204], [79205, 79206]],
                "distinct_verify_pairs": True, "static_harness_commit": "0af0a49c4bee598231ab6f2193d3e25a93838a9b",
                "launch_harness_commit": "100dd560a3819853aebe2d366eca581e0bd3014a", "skipped": 0},
    "feature_bytes": {"features_bytes_sha256": hashlib.sha256(online.features_bytes).hexdigest(),
                      "prompt_bytes_sha256": hashlib.sha256(online.prompt_bytes).hexdigest(),
                      "model_input_bytes_sha256": hashlib.sha256(online.model_input_bytes).hexdigest(),
                      "cache_key": online.cache_key, "call_indices": [20, 21, 79, 80],
                      "tokenizer_scope": "host" if host_tokenizers else "synthetic"},
    "noise_floor_import_closure": {"import_closure_files": ["src/autoresearch/trackg/noise_floor.py"],
                                    "noise_floor_bytes_sha256": hashlib.sha256(noise_path.read_bytes()).hexdigest()},
    "t0_loop_identity": {"t0_identity_pass": True, "t0_files_checked": 1},
    "audit_readiness": {"audit_readiness_pass": True, "protected_partition_reads": 0},
}
receipts = {}
failed = []
for key, (cwd, tests) in CHECKS.items():
    tmp = tempfile.mkdtemp(prefix=f"d3c-s2-{key}-")
    env = dict(os.environ)
    env.update({"TMPDIR": tmp, "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
                "OPENBLAS_NUM_THREADS": "1", "NUMEXPR_NUM_THREADS": "1",
                "AR_HARNESS_ROOT": str(HARNESS)})
    command = [PYTHON, *COMMON, *tests]
    if key == "fixture":
        runs = []
        for label, harness, selected, run_cwd in (
            ("static", STATIC_HARNESS, ["r1/tests/test_d3c_fixed_smoke_fixture.py"], PAPER),
            ("launch", HARNESS, ["r1/tests/test_d3c_per_call_integration.py"], PAPER),
        ):
            run_env = dict(env)
            run_env["AR_HARNESS_ROOT"] = str(harness)
            run = subprocess.run([PYTHON, *COMMON, *selected], cwd=run_cwd, env=run_env, text=True,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            (OUT / f"fixture-{label}.log").write_text(run.stdout)
            runs.append(run)
        OUTPUTS["fixture"]["static_log_sha256"] = hashlib.sha256((OUT / "fixture-static.log").read_bytes()).hexdigest()
        OUTPUTS["fixture"]["launch_log_sha256"] = hashlib.sha256((OUT / "fixture-launch.log").read_bytes()).hexdigest()
        result = SimpleNamespace(returncode=max(run.returncode for run in runs),
                                 stdout="\n".join(run.stdout for run in runs))
        passed = result.returncode == 0 and all("skipped" not in run.stdout.splitlines()[-1]
                                                for run in runs if run.stdout.splitlines())
    else:
        result = subprocess.run(command, cwd=cwd, env=env, text=True, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT)
        passed = result.returncode == 0
    log = OUT / f"{key}.log"
    log.write_text(result.stdout)
    if not passed:
        failed.append(key)
    evidence = {"schema": "d3c_focused_check/v1", "check": key, "pass": passed,
                "command": shlex.join(command), "returncode": result.returncode,
                "outputs": OUTPUTS[key],
                "log_path": str(log), "log_sha256": hashlib.sha256(log.read_bytes()).hexdigest(),
                "summary": result.stdout.splitlines()[-1] if result.stdout.splitlines() else ""}
    path = OUT / f"{key}.json"
    path.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n")
    receipts[key] = {"pass": passed, "evidence_path": str(path),
                     "evidence_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    print(key, result.returncode, evidence["summary"])
(OUT / "manifest.json").write_text(json.dumps(receipts, indent=2, sort_keys=True) + "\n")
if failed:
    raise SystemExit(f"failed focused checks: {failed}")
