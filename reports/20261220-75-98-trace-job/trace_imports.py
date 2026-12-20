"""compute -75 add. 98 item 2: attempted-import trace through the production K/P sidecar entry path.

    <runtime python> -B trace_imports.py OUT.json -- --pin PIN --torch [serve args]

Installs a sys.meta_path finder at position 0 that records every import attempt (find_spec is called for every
module not yet in sys.modules, including attempts inside try/except that fail), then runs ``r1.c3.serve`` exactly
as ``python -B -m r1.c3.serve`` does (``runpy._run_module_as_main``, sys.path[0] = the cwd). The finder only
records and returns None, so resolution is unchanged. CPU-only: CUDA_VISIBLE_DEVICES must be empty.
Writes OUT.json whatever the outcome; exit 0 when the trace was written.
"""
import importlib.abc
import json
import os
import runpy
import sys
import time
import traceback

WATCH = ("causal_conv1d", "kev", "laya", "startlux_decide", "fla", "flash_linear_attention", "mamba_ssm")
STOP_PACKAGES = ("causal_conv1d", "kev", "laya", "startlux_decide")
SELF = os.path.abspath(__file__)
T0 = time.monotonic()
events = []


def _origin(limit=4):
    out, f = [], sys._getframe(2)
    while f is not None and len(out) < limit:
        fn = f.f_code.co_filename
        if not (fn.startswith("<frozen") or os.path.abspath(fn) == SELF):
            out.append(f"{fn}:{f.f_lineno}")
        f = f.f_back
    return out


class AttemptTracer(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        events.append({"seq": len(events), "t": round(time.monotonic() - T0, 6), "name": fullname,
                       "from": _origin()})
        return None


def main() -> int:
    out = sys.argv[1]
    assert sys.argv[2] == "--"
    serve_args = sys.argv[3:]
    if os.environ.get("CUDA_VISIBLE_DEVICES", None) != "":
        raise SystemExit("CUDA_VISIBLE_DEVICES must be set and empty")
    cwd = os.getcwd()
    sys.path[0] = cwd                      # what -m puts first
    sys.argv = ["-m"] + serve_args         # runpy replaces argv[0] with the module file
    sys.meta_path.insert(0, AttemptTracer())
    outcome = {"kind": "returned", "value": None}
    try:
        runpy._run_module_as_main("r1.c3.serve", alter_argv=True)
    except SystemExit as exc:
        outcome = {"kind": "SystemExit", "value": repr(exc.code)}
    except BaseException as exc:  # record, do not hide
        outcome = {"kind": type(exc).__name__, "value": str(exc),
                   "traceback": traceback.format_exception(type(exc), exc, exc.__traceback__)}
    sys.meta_path[:] = [f for f in sys.meta_path if not isinstance(f, AttemptTracer)]
    names = [e["name"] for e in events]
    watched = {}
    for w in WATCH:
        hits = [e for e in events if e["name"] == w or e["name"].startswith(w + ".")]
        watched[w] = {"attempts": len(hits), "resolved": w in sys.modules,
                      "first": hits[0] if hits else None}
    cuda = None
    if "torch" in sys.modules:
        t = sys.modules["torch"]
        cuda = {"torch_version": getattr(t, "__version__", None),
                "cuda_initialized": bool(t.cuda.is_initialized()),
                "torch_file": getattr(t, "__file__", None)}
    r1_files = sorted({m.__file__ for n, m in list(sys.modules.items())
                       if (n == "r1" or n.startswith("r1.")) and getattr(m, "__file__", None)})
    doc = {"schema": "paperb_b4f_import_trace/v1", "argv": serve_args, "cwd": cwd,
           "executable": sys.executable, "version": sys.version, "dont_write_bytecode": sys.dont_write_bytecode,
           "env": {k: os.environ.get(k) for k in ("CUDA_VISIBLE_DEVICES", "PYTHONPATH", "PYTHONNOUSERSITE",
                                                   "PYTHONDONTWRITEBYTECODE", "LD_LIBRARY_PATH", "LD_PRELOAD")},
           "outcome": outcome, "n_attempts": len(events), "n_distinct": len(set(names)),
           "watched": watched,
           "stop_package_attempted": sorted(w for w in STOP_PACKAGES if watched[w]["attempts"]),
           "torch": cuda, "r1_modules": r1_files, "events": events}
    with open(out, "w") as fh:
        json.dump(doc, fh, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
