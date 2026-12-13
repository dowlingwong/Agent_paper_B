import json, sys
from pathlib import Path
from r1.c3 import release, release_prerequisites, c1_rates
binding = c1_rates.load_binding(Path(sys.argv[1]))
root = Path.cwd()
out = {"binding_sha256": binding.sha256, "cwd": str(root), "head": release._head(root),
       "rows": {}, "partition_dir": {}}
for source in ("sweep1", "sweep2"):
    spec = binding.receipts[source]["test"]
    receipt = json.loads(Path(spec["path"]).read_text())
    row = release.release_row("T0", "test", expected=receipt)
    proof = release_prerequisites.check_prerequisite_proof(
        "T0", row, receipt["prerequisites"], root=root, release_commit=receipt["head"])
    out["rows"][source] = {
        "row_id": row["row_id"], "decision_sha256": row["decision_sha256"],
        "receipt_head": receipt["head"], "release_commit": receipt["release_commit"],
        "chain_status": proof["unit5_chain_check"]["status"],
        "chain_path": proof["unit5_chain_check"].get("path")}
for source in ("sweep1", "sweep2"):
    for stage in ("traindev", "test"):
        p = c1_rates._partition_dir(binding, source, stage)
        er = release.evidence_root(p)
        assert er is None, (source, stage, er)
        out["partition_dir"][f"{source}/{stage}"] = {"path": str(p), "resolved": str(p.resolve())}
out["no_partition_opened"] = True
out["label_values_read"] = False
out["evaluation_values_read"] = False
print(json.dumps(out, indent=1, sort_keys=True))
