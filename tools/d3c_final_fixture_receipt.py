#!/usr/bin/env python3
"""Create the D.3c S3 final-fixture receipt from a fresh clone.

Runs the two required no-skip fixture tests against the pinned launch harness,
preserves their synthetic ledger evidence and pytest log, and writes a
values-free receipt with exact commit/tree/file hashes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

LAUNCH_HARNESS = "100dd560a3819853aebe2d366eca581e0bd3014a"


def git(root: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.DEVNULL).decode().strip()


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--harness", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    repo = Path(__file__).resolve().parents[1]
    harness = args.harness.resolve()
    output = args.output.resolve()
    if git(harness, "rev-parse", "HEAD") != LAUNCH_HARNESS:
        raise RuntimeError(f"harness must be exactly {LAUNCH_HARNESS}")
    if git(repo, "status", "--porcelain", "--untracked-files=no"):
        raise RuntimeError("commit the candidate before creating its final-fixture receipt")
    output.mkdir(parents=True, exist_ok=False)
    candidate = git(repo, "rev-parse", "HEAD")
    candidate_tree = git(repo, "rev-parse", "HEAD^{tree}")
    harness_tree = git(harness, "rev-parse", "HEAD^{tree}")
    clone = output / "fresh-repo"
    subprocess.check_call(["git", "clone", "--quiet", "--shared", "--no-checkout", str(repo), str(clone)])
    subprocess.check_call(["git", "-C", str(clone), "checkout", "--quiet", "--detach", candidate])
    if git(clone, "status", "--porcelain", "--untracked-files=no"):
        raise RuntimeError("fresh candidate clone is not clean")
    artifacts = output / "artifacts"
    artifacts.mkdir()
    env = dict(os.environ)
    env.update(AR_HARNESS_ROOT=str(harness), D3C_FINAL_FIXTURE_EVIDENCE=str(artifacts),
               PYTHONPATH=str(clone), PYTHONDONTWRITEBYTECODE="1")
    command = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-rfE",
               "r1/tests/test_d3c_final_fixture_receipt.py"]
    completed = subprocess.run(command, cwd=clone, env=env, text=True, capture_output=True)
    log = completed.stdout + completed.stderr
    (output / "pytest.log").write_text(log)
    (output / "pytest.exit").write_text(str(completed.returncode) + "\n")
    summary = re.search(r"(\d+) passed(?: in ([0-9.]+)s)?", log)
    if completed.returncode != 0 or summary is None or "skipped" in log.lower():
        print(log)
        raise RuntimeError(f"final fixture receipt failed; scene preserved at {output}")
    files = {path.name: sha(path) for path in sorted(artifacts.glob("*.json"))}
    if set(files) != {"static.json", "per-call.json"}:
        raise RuntimeError("final fixture receipt lacks static or per-call evidence")
    static = json.loads((artifacts / "static.json").read_text())
    per_call = json.loads((artifacts / "per-call.json").read_text())
    receipt = {
        "schema": "d3c_final_fixture_receipt/v1",
        "pass": True,
        "candidate_commit": candidate,
        "candidate_tree": candidate_tree,
        "harness_commit": LAUNCH_HARNESS,
        "harness_tree": harness_tree,
        "fresh_clone": True,
        "command": " ".join(command),
        "pytest_exit": completed.returncode,
        "pytest_passed": int(summary.group(1)),
        "pytest_skipped": 0,
        "pytest_log_sha256": sha(output / "pytest.log"),
        "evidence_files_sha256": files,
        "static_verify_seeds": static["verify_seeds"],
        "static_worker_runs": static["summary"]["worker_runs"],
        "per_call_provider_calls": per_call["provider_calls"],
        "per_call_verify_seeds": per_call["verify_seeds"],
        "per_call_worker_runs": per_call["summary"]["worker_runs"],
        "distinct_verify_pairs": len({tuple(seeds) for seeds in per_call["verify_seeds"]}) == 2,
        "protected_partition_reads": 0,
        "note": "Synthetic fixture only; no label, test or evaluation value read.",
    }
    (output / "receipt.json").write_text(json.dumps(receipt, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"scene": str(output), "receipt_sha256": sha(output / "receipt.json"), **receipt},
                     indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
