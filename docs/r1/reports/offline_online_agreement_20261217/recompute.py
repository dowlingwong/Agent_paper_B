"""Registered descriptive analysis (e), D.3 pre-declaration R7 section on offline-online agreement.

Runs the released r1.c3.d3_analysis.offline_online_agreement on two released files. No campaign, gate or audit
file is opened. Usage (repository root): PYTHONPATH=.:<harness>/src python -B <this file> > result.json
"""
import hashlib, json
from pathlib import Path

from r1.c3 import d3_analysis as A

GATE = Path("results/r1/evidence/d3_offline_online_utility/gate_utility.json")
LOOP = Path("docs/r1/reports/d3b_final_20261210/analysis.json")
gate = json.loads(GATE.read_text())["per_node_utility"]
sec = json.loads(LOOP.read_text())["secondary"]
means = {"A2": sec["D.3a"]["node_arm_mean_y"]["A2"]}
means.update({a: sec["D.3b"]["node_arm_mean_y"][a] for a in ("A3", "A5")})
out = A.offline_online_agreement(gate, means)
out["inputs_sha256"] = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in (GATE, LOOP)}
print(json.dumps(out, indent=1, sort_keys=True))
