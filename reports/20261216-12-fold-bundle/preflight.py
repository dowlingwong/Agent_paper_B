import json, os, sys
from pathlib import Path

ROOT = Path("/tmp/pbc-20261216-12-fold-bundle-attempt4")
SRC = ROOT / "src"
HARNESS = ROOT / "harness"
os.environ["AR_HARNESS_ROOT"] = str(HARNESS)

from r1 import harness as H
os.environ["PYTHONPATH"] = str(SRC)
print("python", sys.version.split()[0], "executable", sys.executable)
print("harness_root", H.import_harness())
print("harness_commit", H.harness_commit())

from r1.c3 import dataset as D
import r1.harness as h
print("sys.path0", sys.path[0])

cfg1 = dict(index=SRC / "results/r1/pilot/C3_sweep_index_20261028T033315Z.json",
            paper_root=SRC,
            classification=SRC / "results/r1/evidence/C3_sweep_classification_20261028.json")
cfg2 = dict(index=Path("/work/dwong/s2_audit_20261122/paper/results/r1/evidence/C3_sweep2_batch_s2ev-20261119-a/C3_sweep2_index_s2ev-20261119-a.json"),
            paper_root=Path("/work/dwong/s2_audit_20261122/paper"),
            classification=None)
for name, cfg in (("sweep1", cfg1), ("sweep2", cfg2)):
    inp = D.sweep_replay_inputs(cfg["index"], paper_root=cfg["paper_root"], classification=cfg["classification"])
    specs = inp["specs"]
    print(name, "ok", json.dumps({
        "index_path": str(inp["index_path"]),
        "root": str(inp["root"]),
        "specs": {k: {"dir": str(v[1]), "runs": v[0]["runs"], "memory_mode": v[0]["memory_mode"]} for k, v in specs.items()},
        "noise_nodes": len(inp["noise"]),
        "decision_label": (inp["decision"] or {}).get("label"),
    }, sort_keys=True))

from r1.c3.train import serialize as S
toks = S.pool_tokenizers()
print("tokenizers", sorted(toks))
