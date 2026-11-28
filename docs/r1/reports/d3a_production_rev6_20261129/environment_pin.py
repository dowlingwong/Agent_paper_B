#!/usr/bin/env python3
"""Fail-closed check of the signed D.3 rev6 TASL-2 direct environment.

ENGINEERING_ONLY. Reads only the manifest and the files of the signed environment (the venv
interpreter, the audit-package shim tree and four installed package versions). It starts no
server, takes no lease, reads no label, test or evaluation value, and writes one JSON record.

Exit codes: 0 all pins match; 89 a mismatch or an unreadable pin (the driver refuses).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = "r1_d3_environment_pin/v1"
STOP_RC = 89


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def shim_tree_sha256(root: Path) -> str:
    """The tree hash exactly as the rev6 environment basis recorded it.

    The basis command is::

        find . -type f ! -path '*/__pycache__/*' -print0 \
          | sort -z | xargs -0 sha256sum | sha256sum

    The default ``sort`` collation matters, so the checker runs that exact pipeline rather
    than reimplementing it; a different sort order would give a different tree hash.
    """
    command = ("find . -type f ! -path '*/__pycache__/*' -print0 "
               "| sort -z | xargs -0 sha256sum | sha256sum")
    proc = subprocess.run(["bash", "-c", command], cwd=root, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"shim tree hash command failed: {proc.stderr.strip()[-800:]}")
    return proc.stdout.strip().split()[0]


def package_versions(python: str, shim: Path) -> dict[str, str]:
    code = ("import json,pandas,sklearn,numpy,scipy;"
            "print(json.dumps({'numpy':numpy.__version__,'pandas':pandas.__version__,"
            "'scikit-learn':sklearn.__version__,'scipy':scipy.__version__},sort_keys=True))")
    env = dict(os.environ)
    env["PYTHONPATH"] = str(shim)
    proc = subprocess.run([python, "-c", code], capture_output=True, text=True, env=env)
    if proc.returncode != 0:
        raise RuntimeError(f"package import failed: {proc.stderr.strip()[-800:]}")
    return json.loads(proc.stdout.strip().splitlines()[-1])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--python", required=True)
    ap.add_argument("--shim", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    manifest_bytes = Path(args.manifest).read_bytes()
    manifest = json.loads(manifest_bytes)
    expected = manifest["route"]["environment"]
    shim = Path(args.shim)
    record = {
        "schema": SCHEMA,
        "utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "manifest": str(Path(args.manifest).resolve()),
        "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "expected": {
            "python": expected["python"],
            "python_version": expected["python_version"],
            "interpreter": expected["interpreter"],
            "interpreter_sha256": expected["interpreter_sha256"],
            "pythonpath_audit_shim": expected["pythonpath_audit_shim"],
            "shim_tree_sha256": expected["shim_tree_sha256"],
            "packages": expected["packages"],
        },
        "actual": {},
        "checks": {},
        "ok": False,
    }
    try:
        python = Path(args.python)
        resolved = Path(os.path.realpath(python))
        actual_py_sha = sha256_file(resolved)
        actual_shim_sha = shim_tree_sha256(shim)
        record["actual"] = {
            "python": str(python),
            "interpreter": str(resolved),
            "interpreter_sha256": actual_py_sha,
            "pythonpath_audit_shim": str(shim),
            "shim_tree_sha256": actual_shim_sha,
            "packages": {},
        }
        checks = {
            "python_path": str(python) == expected["python"],
            "interpreter_path": str(resolved) == expected["interpreter"],
            "interpreter_sha256": actual_py_sha == expected["interpreter_sha256"],
            "shim_tree_sha256": actual_shim_sha == expected["shim_tree_sha256"],
        }
        # A path or hash mismatch is already a refusal: import nothing from a tree that did not
        # match the signed pin.  Only a fully matching interpreter/shim is asked for versions.
        if all(checks.values()):
            versions = package_versions(str(python), shim)
            record["actual"]["packages"] = versions
            checks["packages"] = versions == expected["packages"]
        record["checks"] = {k: bool(v) for k, v in checks.items()}
        if all(checks.values()):
            record["ok"] = True
            rc = 0
            print("PASS: the TASL-2 direct environment matches the signed rev6 pins")
        else:
            bad = [k for k, v in checks.items() if not v]
            record["refusal"] = f"STOP: signed environment pin mismatch: {', '.join(bad)}"
            print(record["refusal"], file=sys.stderr)
            rc = STOP_RC
    except Exception as exc:  # noqa: BLE001 - unreadable pin is a refusal
        record["error"] = f"{type(exc).__name__}: {exc}"
        record["refusal"] = f"STOP: cannot read a signed environment pin: {exc}"
        print(record["refusal"], file=sys.stderr)
        rc = STOP_RC
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(record, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
