#!/usr/bin/env python3
"""Create the D.3c S3 final-fixture receipt from a fresh clone.

Runs the two required no-skip fixture tests against the bound launch harness,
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

def git(root: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.DEVNULL).decode().strip()


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _effective_harness(*, repo: Path, note_path: Path, addendum_path: Path | None,
                       launch_spec_path: Path | None, harness: Path) -> str:
    sys.path.insert(0, str(repo))
    os.environ["AR_HARNESS_ROOT"] = str(harness.resolve())
    from r1.c3 import d3c_smoke as S
    note_path = note_path.resolve()
    try:
        note, _ = S.load_signed_note(note_path, sha(note_path))
    except (OSError, ValueError, S.SmokeStop) as exc:
        raise RuntimeError(f"cannot read the signed note: {exc}") from exc
    supersessions = {}
    if addendum_path is not None:
        try:
            raw = addendum_path.read_text(encoding="utf-8")
            blocks = S._fenced_blocks(raw)
            payload = json.loads("\n".join(blocks[-1])) if blocks else json.loads(raw)
        except (OSError, UnicodeError, json.JSONDecodeError, IndexError, S.SmokeStop) as exc:
            raise RuntimeError(f"cannot parse the addendum: {exc}") from exc
        if not isinstance(payload, dict):
            raise RuntimeError("the addendum payload must be a JSON object")
        supersessions = payload.get("pin_supersessions", {})
    try:
        expected = S.effective_harness_commit(note, {"pin_supersessions": supersessions},
                                              harness_root=harness)
    except S.SmokeStop as exc:
        raise RuntimeError(f"launch harness resolution STOP: {exc}") from exc
    if launch_spec_path is not None:
        try:
            launch = json.loads(launch_spec_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"cannot parse the launch spec: {exc}") from exc
        if not isinstance(launch, dict) or launch.get("harness_commit") != expected:
            raise RuntimeError("the launch spec harness_commit differs from the effective signed harness commit")
    return expected


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--harness", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--note", type=Path, required=True,
                        help="signed D.3c note (the addendum resolves its harness pin)")
    parser.add_argument("--addendum", type=Path,
                        help="launch-binding addendum (used for pin_supersessions)")
    parser.add_argument("--launch-spec", type=Path,
                        help="bound launch spec whose harness_commit must equal the resolver result")
    args = parser.parse_args(argv)
    if args.addendum is None and args.launch_spec is None:
        parser.error("provide --addendum and/or --launch-spec to bind the launch harness")
    repo = Path(__file__).resolve().parents[1]
    harness = args.harness.resolve()
    output = args.output.resolve()
    expected_harness = _effective_harness(
        repo=repo, note_path=args.note, addendum_path=args.addendum,
        launch_spec_path=args.launch_spec, harness=harness)
    if git(harness, "rev-parse", "HEAD") != expected_harness:
        raise RuntimeError(f"harness must be exactly {expected_harness}")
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
               D3C_LAUNCH_HARNESS=expected_harness,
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
        "harness_commit": expected_harness,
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
