#!/home/dwong/anaconda3/bin/python3
"""Test the controller-only clientdeps folder before pydeps on sys.path.

No service, model or study input. Verifies the 23 pinned distributions, that the
four manager/client modules load from clientdeps, and that the base controller
packages still import. Run with -B / PYTHONDONTWRITEBYTECODE=1.
"""
from __future__ import annotations

import hashlib
import importlib
import importlib.metadata as md
import json
import os
import sys
from pathlib import Path

CLIENTDEPS = Path(sys.argv[1] if len(sys.argv) > 1
                  else "/var/tmp/pbc-20261217-39-clientdeps/clientdeps").resolve()
PYDEPS = Path("/ceph/dwong/pbc-20261216-16-a4/pydeps")
HARNESS = Path("/ceph/dwong/pbc-20261216-16-a4/harness")
sys.path.insert(0, str(PYDEPS))
sys.path.insert(0, str(CLIENTDEPS))
if (HARNESS / "src").is_dir():
    sys.path.insert(0, str(HARNESS / "src"))

VERSIONS = {
    "langgraph": "1.1.10", "langgraph-checkpoint": "4.0.3",
    "langgraph-prebuilt": "1.0.13", "langgraph-sdk": "0.3.14",
    "langchain-core": "1.3.3", "langchain-openai": "1.2.1",
    "langchain-protocol": "0.0.15", "langsmith": "0.8.3", "openai": "2.36.0",
    "ormsgpack": "1.12.2", "pydantic": "2.13.4", "pydantic-core": "2.46.4",
    "typing-inspection": "0.4.2", "typing_extensions": "4.15.0",
    "tiktoken": "0.12.0", "uuid_utils": "0.14.1", "xxhash": "3.7.0",
    "jiter": "0.14.0", "tenacity": "9.1.4", "annotated-types": "0.7.0",
    "distro": "1.9.0", "requests-toolbelt": "1.0.0", "zstandard": "0.25.0",
}
MODULES = ["langgraph.graph", "langchain_core.messages", "langchain_openai", "openai"]
BASE_MODULES = ["torch", "transformers", "tokenizers", "accelerate", "peft", "kev"]

out = {"clientdeps": str(CLIENTDEPS), "checks": {}, "versions": {}, "modules": {},
       "base_modules": {}, "errors": []}


def check(name: str, cond: bool, detail=None) -> None:
    out["checks"][name] = bool(cond)
    if not cond:
        out["errors"].append(name)
    if detail is not None and not cond:
        print(f"FAIL {name}: {detail}", file=sys.stderr)


check("clientdeps_dir_exists", CLIENTDEPS.is_dir(), str(CLIENTDEPS))
for dist, expected in VERSIONS.items():
    try:
        actual = md.version(dist)
        distribution = md.distribution(dist)
        loc = Path(str(getattr(distribution, "_path", ""))).resolve()
        inside = str(loc).startswith(str(CLIENTDEPS) + os.sep)
    except Exception as exc:  # noqa: BLE001
        actual, inside = None, False
        print(f"distribution {dist} failed: {exc}", file=sys.stderr)
    out["versions"][dist] = {"actual": actual, "expected": expected, "inside": inside}
    check("version_" + dist, actual == expected and inside,
          {"actual": actual, "expected": expected, "inside": inside})
for name in MODULES:
    try:
        mod = importlib.import_module(name)
        path = Path(str(getattr(mod, "__file__", ""))).resolve()
        inside = str(path).startswith(str(CLIENTDEPS) + os.sep)
        out["modules"][name] = {"file": str(path), "inside": inside}
        check("module_" + name, inside, str(path))
    except Exception as exc:  # noqa: BLE001
        out["modules"][name] = {"error": f"{type(exc).__name__}: {exc}"}
        check("module_" + name, False, out["modules"][name])
for name in BASE_MODULES:
    try:
        mod = importlib.import_module(name)
        out["base_modules"][name] = {
            "version": getattr(mod, "__version__", None),
            "file": str(getattr(mod, "__file__", None)),
        }
        check("base_" + name, True)
    except Exception as exc:  # noqa: BLE001
        out["base_modules"][name] = {"error": f"{type(exc).__name__}: {exc}"}
        check("base_" + name, False, out["base_modules"][name])

digest_list = CLIENTDEPS.parent / "clientdeps.sha256"
if digest_list.is_file():
    h = hashlib.sha256(digest_list.read_bytes()).hexdigest()
    out["digest_list"] = {"path": str(digest_list), "sha256": h,
                          "lines": len(digest_list.read_text().splitlines())}
    check("digest_list_present", out["digest_list"]["lines"] > 0)

out["ok"] = not out["errors"]
print(json.dumps(out, indent=1, sort_keys=True))
raise SystemExit(0 if out["ok"] else 1)
