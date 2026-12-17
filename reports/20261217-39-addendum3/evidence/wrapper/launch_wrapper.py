#!/home/dwong/anaconda3/bin/python3
"""Pinned launcher for the §4A variance-pilot batch driver and audit runner.

Every start/resume of `r1.c3.a4_pilot_batch` or `r1.c3.a4_audit_runner` goes
through this wrapper.  It:
  * puts /ceph/dwong/r1_prepare_20261025/venv/bin first on PATH;
  * verifies that `python3` on PATH resolves to the frozen worker interpreter,
    checks that interpreter's SHA-256 and the four locked worker package
    versions, and exits before any study process if one differs;
  * verifies the controller interpreter SHA-256 and recorded package versions
    (the controller keeps the anaconda interpreter because the frozen worker
    venv lacks torch/transformers/tokenizers/filelock needed by F/X);
  * exports the pinned durable checkout, harness root and pydeps path and
    execs the requested controller module.

Usage:
  launch_wrapper.py batch [r1.c3.a4_pilot_batch args...]
  launch_wrapper.py audit [r1.c3.a4_audit_runner args...]
  launch_wrapper.py verify
"""
from __future__ import annotations

import hashlib
import importlib
import importlib.metadata as md
import json
import os
import runpy
import socket
import subprocess
import sys
from pathlib import Path

ALLOWED_DURABLE_ROOTS = ("/var/tmp/pbc-20261217-39-a4", "/work/dwong/pbc-20261217-39-a4/campaign-copy")
DURABLE_ROOT = str(Path(__file__).resolve().parent)
if DURABLE_ROOT not in ALLOWED_DURABLE_ROOTS:
    print("STOP: wrapper root %r is not one of the two allowed durable roots %r" % (DURABLE_ROOT, ALLOWED_DURABLE_ROOTS), file=sys.stderr)
    raise SystemExit(78)
WORKER_BIN = "/ceph/dwong/r1_prepare_20261025/venv/bin"
WORKER_PYTHON = WORKER_BIN + "/python3"
WORKER_PYTHON_REAL = "/ceph/dwong/r1_prepare_20261025/python/cpython-3.13.15-linux-x86_64-gnu/bin/python3.13"
WORKER_PYTHON_SHA = "ce20f82411f2b0ccdf3e2212ca62303519521d73d25178588f1a9c8d4935c866"
WORKER_PREFIX = "/ceph/dwong/r1_prepare_20261025/venv"
WORKER_VERSIONS = {
    "scikit-learn": "1.8.0",
    "numpy": "2.4.4",
    "pandas": "3.0.3",
    "scipy": "1.17.1",
}
WORKER_MODULES = {
    "scikit-learn": "sklearn",
    "numpy": "numpy",
    "pandas": "pandas",
    "scipy": "scipy",
}

CONTROLLER_PYTHON = "/home/dwong/anaconda3/bin/python3"
CONTROLLER_PYTHON_REAL = "/home/dwong/anaconda3/bin/python3.12"
CONTROLLER_PYTHON_SHA = "f418e5f65fcf0fa470e6dd0e95a3c1669d4b2b4dc84eadb287eacd7b514b8108"
CONTROLLER_VERSIONS = {
    "numpy": "1.26.4",
    "pandas": "2.2.2",
    "scikit-learn": "1.5.1",
    "scipy": "1.13.1",
    "torch": "2.5.1+cu121",
    "transformers": "5.17.0",
    "tokenizers": "0.23.1",
    "accelerate": "1.16.0",
    "peft": "0.22.0",
    "filelock": "3.13.1",
    "huggingface_hub": "1.33.0",
    "safetensors": "0.8.0",
    "regex": "2026.12.10",
    "psutil": "7.2.2",
    "requests": "2.32.3",
    "httpx": "0.27.0",
}

PYDEPS_ROOT = "/ceph/dwong/pbc-20261216-16-a4/pydeps"
CLIENTDEPS_ROOT = DURABLE_ROOT + "/clientdeps"
# Controller-only client packages (langgraph/langchain/openai), the versions of the
# released worker venv installed for the Python 3.12 controller.  A5 service and
# workers keep their old path sets; clientdeps is not exported to them.
CLIENT_VERSIONS = {
    "langgraph": "1.1.10",
    "langgraph-checkpoint": "4.0.3",
    "langgraph-prebuilt": "1.0.13",
    "langgraph-sdk": "0.3.14",
    "langchain-core": "1.3.3",
    "langchain-openai": "1.2.1",
    "langchain-protocol": "0.0.15",
    "langsmith": "0.8.3",
    "openai": "2.36.0",
    "ormsgpack": "1.12.2",
    "pydantic": "2.13.4",
    "pydantic-core": "2.46.4",
    "typing-inspection": "0.4.2",
    "typing_extensions": "4.15.0",
    "tiktoken": "0.12.0",
    "uuid_utils": "0.14.1",
    "xxhash": "3.7.0",
    "jiter": "0.14.0",
    "tenacity": "9.1.4",
    "annotated-types": "0.7.0",
    "distro": "1.9.0",
    "requests-toolbelt": "1.0.0",
    "zstandard": "0.25.0",
}
CLIENT_MODULES = {
    "langgraph.graph": "langgraph",
    "langchain_core.messages": "langchain_core",
    "langchain_openai": "langchain_openai",
    "openai": "openai",
}
SRC_ROOT = DURABLE_ROOT + "/src"
HARNESS_ROOT = "/ceph/dwong/pbc-20261216-16-a4/harness"
CPU_SET = tuple(range(80, 88))
CPU_SET_SPEC = "80-87"
HOST = socket.gethostname().split(".")[0]
EXPECTED_CPU = None

# The wrapper is launched with its pinned shebang; add the clientdeps, pydeps and
# checkout paths to the current process before the controller package check.
# CLIENTDEPS_ROOT is inserted last so it precedes PYDEPS_ROOT on sys.path.
for _path in (HARNESS_ROOT + "/src", SRC_ROOT, PYDEPS_ROOT, CLIENTDEPS_ROOT):
    if _path not in sys.path:
        sys.path.insert(0, _path)


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


WORKER_CHECK_CODE = r'''
import hashlib, importlib.metadata as md, json, os, shutil, sys
expected, expected_real, expected_sha, expected_prefix = sys.argv[1:5]
expected_versions = json.loads(sys.argv[5])
module_map = json.loads(sys.argv[6])
expected_affinity = json.loads(sys.argv[7])
out = {"role": "worker", "failures": []}
fail = out["failures"]
which = shutil.which("python3", path=os.environ.get("PATH", ""))
out["which_python3"] = which
if which != expected:
    fail.append("python3 on PATH resolves to %r, expected %r" % (which, expected))
out["python"] = sys.executable
out["python_real"] = os.path.realpath(sys.executable)
if os.path.realpath(expected) != expected_real:
    fail.append("expected worker interpreter realpath is %r, pinned %r" % (
        os.path.realpath(expected), expected_real))
if os.path.realpath(sys.executable) != expected_real:
    fail.append("worker interpreter realpath is %r, pinned %r" % (
        os.path.realpath(sys.executable), expected_real))
out["python_version"] = sys.version.split()[0]
out["interpreter_sha256"] = hashlib.sha256(open(expected_real, "rb").read()).hexdigest()
if out["interpreter_sha256"] != expected_sha:
    fail.append("worker interpreter digest differs from pin")
versions = {}
module_versions = {}
module_files = {}
for dist, module in module_map.items():
    try:
        versions[dist] = md.version(dist)
    except Exception as exc:
        versions[dist] = None
        fail.append("worker metadata %s unreadable: %s" % (dist, exc))
    try:
        mod = __import__(module)
        module_versions[dist] = getattr(mod, "__version__", None)
        module_files[dist] = str(getattr(mod, "__file__", None))
    except Exception as exc:
        module_versions[dist] = None
        module_files[dist] = None
        fail.append("worker module %s import failed: %s" % (module, exc))
    if versions[dist] != expected_versions[dist]:
        fail.append("worker metadata %s=%r, pinned %r" % (
            dist, versions[dist], expected_versions[dist]))
    if module_versions[dist] != expected_versions[dist]:
        fail.append("worker module %s=%r, pinned %r" % (
            dist, module_versions[dist], expected_versions[dist]))
    if module_files[dist] and not module_files[dist].startswith(expected_prefix + "/"):
        fail.append("worker module %s loaded outside venv: %s" % (module, module_files[dist]))
out["versions"] = versions
out["module_versions"] = module_versions
out["module_files"] = module_files
out["cpu_affinity"] = sorted(os.sched_getaffinity(0))
if out["cpu_affinity"] != expected_affinity:
    fail.append("worker cpu affinity %r, pinned %r" % (out["cpu_affinity"], expected_affinity))
out["ok"] = not fail
print(json.dumps(out, sort_keys=True))
'''


def controller_check() -> dict:
    out = {"role": "controller", "failures": []}
    fail = out["failures"]
    exe = sys.executable
    out["python"] = exe
    out["python_real"] = os.path.realpath(exe)
    if os.path.realpath(CONTROLLER_PYTHON) != CONTROLLER_PYTHON_REAL:
        fail.append("controller interpreter realpath differs from pin")
    if os.path.realpath(exe) != CONTROLLER_PYTHON_REAL:
        fail.append("wrapper is not running under pinned controller interpreter: %r" % os.path.realpath(exe))
    out["python_version"] = sys.version.split()[0]
    out["interpreter_sha256"] = sha256_file(CONTROLLER_PYTHON_REAL)
    if out["interpreter_sha256"] != CONTROLLER_PYTHON_SHA:
        fail.append("controller interpreter digest differs from pin")
    versions = {}
    for dist, expected in CONTROLLER_VERSIONS.items():
        try:
            actual = md.version(dist)
        except Exception as exc:
            actual = None
            fail.append("controller package %s unreadable: %s" % (dist, exc))
        versions[dist] = actual
        if actual != expected:
            fail.append("controller package %s=%r, pinned %r" % (dist, actual, expected))
    out["versions"] = versions
    client_versions = {}
    client_modules = {}
    expected_root = os.path.realpath(CLIENTDEPS_ROOT) + os.sep
    if not os.path.isdir(CLIENTDEPS_ROOT):
        fail.append("controller clientdeps directory missing: %s" % CLIENTDEPS_ROOT)
    for dist, expected in CLIENT_VERSIONS.items():
        try:
            actual = md.version(dist)
        except Exception as exc:
            actual = None
            fail.append("controller client package %s unreadable: %s" % (dist, exc))
        client_versions[dist] = actual
        if actual != expected:
            fail.append("controller client package %s=%r, pinned %r" % (dist, actual, expected))
    for name in CLIENT_MODULES:
        try:
            mod = importlib.import_module(name)
            path = getattr(mod, "__file__", None)
        except Exception as exc:
            path = None
            fail.append("controller client module %s import failed: %s" % (name, exc))
        client_modules[name] = path
        if not path:
            fail.append("controller client module %s has no file path" % name)
        elif not os.path.realpath(path).startswith(expected_root):
            fail.append("controller client module %s loaded outside clientdeps: %s" % (name, path))
    out["client_versions"] = client_versions
    out["client_modules"] = client_modules
    out["clientdeps_dir"] = CLIENTDEPS_ROOT
    out["site_packages_extra"] = PYDEPS_ROOT
    out["cpu_affinity"] = sorted(os.sched_getaffinity(0))
    expected_cpu = list(CPU_SET) if EXPECTED_CPU is None else list(EXPECTED_CPU)
    if out["cpu_affinity"] != expected_cpu:
        fail.append("controller cpu affinity %r, pinned %r" % (out["cpu_affinity"], expected_cpu))
    out["cpu_set"] = CPU_SET_SPEC
    out["cpu_set_enforced"] = bool(HOST == "deepthought2" and out["cpu_affinity"] == list(CPU_SET))
    out["host"] = HOST
    out["ok"] = not fail
    return out


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] not in ("batch", "audit", "verify", "job"):
        print("usage: launch_wrapper.py {batch|audit|verify|job} [args...]", file=sys.stderr)
        return 64
    mode = sys.argv[1]
    args = sys.argv[2:]

    # Controller process environment: frozen worker venv first on PATH, no
    # PYTHONPATH (the controller's own sys.path already carries pydeps/src/
    # harness, while worker subprocesses inherit a clean environment).
    env = dict(os.environ)
    env["PATH"] = WORKER_BIN + os.pathsep + env.get("PATH", "")
    env.pop("PYTHONPATH", None)
    env["AR_HARNESS_ROOT"] = HARNESS_ROOT
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    os.environ.clear()
    os.environ.update(env)

    global EXPECTED_CPU
    allowed = os.sched_getaffinity(0)
    if HOST == "deepthought2":
        target = set(CPU_SET)
    else:
        target = set(CPU_SET) if set(CPU_SET) <= set(allowed) else set(allowed)
    try:
        os.sched_setaffinity(0, target)
    except OSError as exc:
        print("STOP: cannot apply pinned CPU set %s: %s" % (CPU_SET_SPEC, exc), file=sys.stderr)
        return 78
    EXPECTED_CPU = tuple(sorted(os.sched_getaffinity(0)))

    controller = controller_check()
    proc = subprocess.run(
        [WORKER_PYTHON, "-B", "-c", WORKER_CHECK_CODE,
         WORKER_PYTHON, WORKER_PYTHON_REAL, WORKER_PYTHON_SHA, WORKER_PREFIX,
         json.dumps(WORKER_VERSIONS, sort_keys=True), json.dumps(WORKER_MODULES, sort_keys=True),
         json.dumps(list(EXPECTED_CPU))],
        env=env, capture_output=True, text=True, timeout=60,
    )
    if proc.returncode != 0:
        worker = {"role": "worker", "ok": False,
                  "failures": ["worker check process failed rc=%d" % proc.returncode],
                  "stdout": proc.stdout, "stderr": proc.stderr}
    else:
        try:
            worker = json.loads(proc.stdout)
        except ValueError as exc:
            worker = {"role": "worker", "ok": False,
                      "failures": ["worker check invalid JSON: %s" % exc],
                      "stdout": proc.stdout, "stderr": proc.stderr}

    record = {
        "schema": "paperb_a4_launch_wrapper_check/v1",
        "wrapper": os.path.realpath(__file__),
        "wrapper_sha256": sha256_file(os.path.realpath(__file__)),
        "durable_root": DURABLE_ROOT,
        "controller": controller,
        "worker": worker,
        "ok": bool(controller.get("ok") and worker.get("ok")),
    }
    line = json.dumps(record, sort_keys=True)
    if mode == "verify":
        print(line)
    else:
        print("A4_WRAPPER_CHECK " + line, file=sys.stderr)
    if not record["ok"]:
        print("STOP: pinned launch wrapper environment check failed", file=sys.stderr)
        return 78
    if mode == "verify":
        return 0

    if mode == "job":
        script = Path(__file__).resolve().parent / "a4_job.py"
        sys.argv = [str(script), *args]
        runpy.run_path(str(script), run_name="__main__")
        return 0
    module = "r1.c3.a4_pilot_batch" if mode == "batch" else "r1.c3.a4_audit_runner"
    sys.argv = [module.replace(".", "/") + ".py", *args]
    runpy.run_module(module, run_name="__main__", alter_sys=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
