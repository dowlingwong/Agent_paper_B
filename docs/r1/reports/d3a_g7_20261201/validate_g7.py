import json, math, sys
from collections import Counter
from pathlib import Path
from r1.c3 import d3_analysis as D3

out = Path(sys.argv[1])
t = json.loads(out.read_text())
D3.validate_table(t, "D.3a")
rows = t["rows"]
keys = [(r["arm"], r["node"], r["instance_seed"], r["repetition"]) for r in rows]
print("schema", t["schema"])
print("stage", t["stage"])
print("predeclaration_sha256", t["predeclaration_sha256"])
print("noise_source_sha256", t["noise_source_sha256"])
print("arms", t["arms"])
print("a6_entered", t["a6_entered"])
print("repetitions", t["repetitions"])
print("rows", len(rows))
print("unique_keys", len(set(keys)))
print("per_arm", dict(sorted(Counter(r["arm"] for r in rows).items())))
print("per_node", dict(sorted(Counter(r["node"] for r in rows).items())))
print("per_arm_node", len(set((r["arm"], r["node"]) for r in rows)))
print("sigma_node", json.dumps(t["sigma_node"], sort_keys=True))
bad_y = [r for r in rows if not (isinstance(r["y_raw"], (int, float)) and math.isfinite(r["y_raw"]))]
print("nonfinite_y_raw", len(bad_y))
bad_sig = [n for n, v in t["sigma_node"].items() if not (isinstance(v, (int, float)) and math.isfinite(v) and v > 0)]
print("bad_sigma", bad_sig)
print("row_keys", sorted(rows[0]))
print("last_keep_null", sum(1 for r in rows if r.get("last_keep_run") is None))
print("final_eq_start", sum(1 for r in rows if r["final_config_hash"] == r["start_config_hash"]))
print("y_raw_zero", sum(1 for r in rows if r["y_raw"] == 0))
print("status_counts", {s: sum(1 for r in rows if r["status"] == s) for s in sorted(set(r["status"] for r in rows))})
print("ended_on_counts", {str(s): sum(1 for r in rows if str(r["ended_on"]) == str(s)) for s in sorted(set(str(r["ended_on"]) for r in rows))})
print("VALIDATE_OK")
