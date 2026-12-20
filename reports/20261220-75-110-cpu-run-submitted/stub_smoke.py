"""Tier 1 Mac check: the unchanged hold's cuda_hold() against the stub torch (no tree, no server)."""
import importlib.util
import json
import os
import sys

W = "/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-r172"
sys.path.insert(0, W)  # stub_torch
import stub_torch as torch  # noqa: E402

spec = importlib.util.spec_from_file_location(
    "hold", f"{W}/src/tools/b4f_proof_hold/b4f_proof_hold/__main__.py")
hold = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hold)
os.environ["CUDA_VISIBLE_DEVICES"] = "GPU-0f1e2d3c-aaaa-bbbb-cccc-0123456789ab"
rec = hold.cuda_hold(torch)
print(json.dumps(rec, sort_keys=True))
assert rec["cuda_ok"] is True and rec["memory_allocated_after_clear"] == 0
assert rec["device_uuid"] == "0f1e2d3c-aaaa-bbbb-cccc-0123456789ab" and rec["device_name"] == "STUB-NO-CUDA"
del os.environ["CUDA_VISIBLE_DEVICES"]
try:
    hold.cuda_hold(torch)
    raise SystemExit("stub without CUDA_VISIBLE_DEVICES must fail")
except RuntimeError as exc:
    print("no-card refusal ok:", exc)
print("STUB SMOKE OK")
