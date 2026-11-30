#!/usr/bin/env python3
"""Build the Paper C measurement (a) runtime attestation on deepthought.

Run on deepthought with the approved audit venv first on PATH:

    PATH=/ceph/dwong/r1_prepare_20261025/venv/bin:$PATH \
      python3 -B build_runtime.py > RUNTIME.json

The probe block is the one R1 ``r1/c3/audit.worker_runtime`` performs at audit
start (audit.py:194-204).  The two cache trees are the authenticated Sweep 1
OpenML caches in the untouched B.2 audit harness at the pinned harness commit;
their tree digests are checked against the e1/B.2 record before the runtime is
emitted.  Diagnostics go to stderr; stdout is the runtime JSON only.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

HARNESS = Path("/ceph/dwong/r1_prepare_20261025/"
               "r1_c3_sweep_ENGINEERING_ONLY_20261027_2YSBbw/autoresearch_harness")
VENV = Path("/ceph/dwong/r1_prepare_20261025/venv")
HARNESS_COMMIT = "6adf3859de66c4814fcf376eed59880fbd8eeaf7"
# e1 post-run / B.2 record (docs/r1/reports/b2_audit_20261119/environment.json)
CACHE_TREE = {
    "openml_credit_approval": "05cf63a22a3c4e3a391fac7eb78fe6a36ba6c5b9e9071bee1e05760aef97dcb3",
    "openml_ionosphere": "1079cb09c620388b48062855a8849337cd132fcd8cf1c31c4cece6a578cb0c4e",
}
FREE_CPU_FLOOR = 10

PROBE = """import hashlib, importlib.metadata as m, json, os, sys
p={}
for d in m.distributions():
 n=(d.metadata.get('Name') or '').lower().replace('_','-')
 if not n or n in p: raise ValueError('duplicate or missing package name')
 p[n]=d.version
v={n:m.version(n) for n in ('scikit-learn','numpy','scipy','pandas')}
print(json.dumps({'worker_python':sys.executable,'worker_python_realpath':os.path.realpath(sys.executable),
 'prefix':sys.prefix,'base_prefix':sys.base_prefix,
 'versions':v,'package_list_sha256':hashlib.sha256(json.dumps(p,sort_keys=True,separators=(',',':')).encode()).hexdigest()}))
"""


def tree_digest(root: Path) -> str:
    """r1.scripts.c3_env_replay.tree_digest, copied verbatim."""
    h = hashlib.sha256()
    if root.exists():
        for p in sorted(root.rglob("*")):
            if p.is_file():
                h.update(str(p.relative_to(root)).encode() + b"\0" + p.read_bytes() + b"\0")
    return h.hexdigest()


def cache_map(node: str) -> dict:
    root = HARNESS / "nodes" / node / "data_cache"
    if root.is_symlink() or any(p.is_symlink() for p in root.rglob("*")):
        raise SystemExit(f"{node}: cache contains a symlink")
    files = {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
             for p in sorted(root.rglob("*")) if p.is_file()}
    if not files:
        raise SystemExit(f"{node}: cache is empty")
    digest = tree_digest(root)
    if digest != CACHE_TREE[node]:
        raise SystemExit(f"{node}: tree digest {digest} != e1/B.2 {CACHE_TREE[node]}")
    return {"path": str(root), "sha256": files}


def main() -> int:
    command = None
    for directory in os.environ.get("PATH", "").split(os.pathsep):
        candidate = Path(directory) / "python3"
        if candidate.is_file() and os.access(candidate, os.X_OK):
            command = str(candidate)
            break
    if command is None:
        raise SystemExit("python3 is not on PATH")
    observed = json.loads(subprocess.check_output([command, "-B", "-c", PROBE], text=True, timeout=30))
    if observed["prefix"] == observed["base_prefix"]:
        raise SystemExit("worker python3 is not a virtual environment")
    if observed["worker_python"] != str(VENV / "bin" / "python3"):
        raise SystemExit(f"unexpected worker interpreter {observed['worker_python']}")
    expected = {
        "worker_python": observed["worker_python"],
        "worker_prefix": observed["prefix"],
        "worker_versions": observed["versions"],
        "package_list_sha256": observed["package_list_sha256"],
    }
    runtime = {
        "expected_worker": expected,
        "free_cpu_floor": FREE_CPU_FLOOR,
        "caches": {node: cache_map(node) for node in sorted(CACHE_TREE)},
    }
    text = json.dumps(runtime, indent=2, sort_keys=True) + "\n"
    sys.stderr.write(f"worker_command_python={command}\n")
    sys.stderr.write(f"worker_python_realpath={observed['worker_python_realpath']}\n")
    sys.stderr.write(f"runtime_sha256={hashlib.sha256(text.encode()).hexdigest()}\n")
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
