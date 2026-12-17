import json, os, sys, hashlib
sys.path.insert(0, os.getcwd())
from pathlib import Path
from r1.c3 import a4_audit_runner as AR
from r1.c3.d3 import audit as G6
root = Path(sys.argv[1]); root.mkdir(mode=0o700)
pins = json.load(open(sys.argv[2])); H = Path(os.environ["AR_HARNESS_ROOT"])
good = (H/"nodes"/"digits_mlp"/"train.py").read_text()
for name, text in (("good", good), ("raises", "raise RuntimeError('planted')\n"), ("exit1", "import sys; sys.exit(1)\n")):
    scratch = root/name; scratch.mkdir(mode=0o700)
    run = AR._receipt_runner(G6.harness_runner(scratch, expected_worker=dict(pins["audit_worker"])), root/f"{name}.receipts")
    try:
        out = AR._run_fit_in_group(G6.audit_config, ("digits_mlp", {"train.py": text}, (901,), run, None), {}, 8.0, dict(pins["audit_thread_vars"]))
        v = out["value"]
        print(name, out["kind"], type(v).__name__ if out["kind"] == "error" else "result", getattr(v, "stop_class", None), "missing-audit class" if isinstance(v, G6.AuditFitFailed) else "-")
    except Exception as e: print(name, "raised", type(e).__name__, str(e)[:160])
