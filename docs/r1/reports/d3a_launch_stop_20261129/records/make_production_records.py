#!/usr/bin/env python3
"""Bind the reviewed D.3a revision-7 launch records to the signed production run id.

Derived from the published binding records at paper commit 421559da.  This script only
changes the run-id fields (production_run_id, retry_ledger.run_id, status); every pin,
seed, lease, manifest digest and hardware field is preserved.  It reads no data value.
"""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path

REC = Path(sys.argv[1])
PROD = "d3a-prod-20261128-a"
BIND = "bound at P9 (R1-D3A-P9, 29 Nov 2026)"
NOTE = "docs/r1/authorizations/d3a_20261129.md"
PAPER = "421559da246170f3dcc53a815f5151b58821d6fb"

def sha(b): return hashlib.sha256(b).hexdigest()
def write(path, obj):
    text = json.dumps(obj, indent=1, sort_keys=True) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return sha(text.encode())

man_bytes = (REC/"manifest.json").read_bytes()
man_sha = sha(man_bytes)
eng = sorted((REC/"launch_records_engineering").glob("*.json"))
assert len(eng) == 49, len(eng)
out = REC/"launch_records"
rows = []
for src in eng:
    rec = json.loads(src.read_text())
    assert rec["schema"] == "r1_d3_launch/v1"
    assert rec["production_run_id"] is None
    assert rec["retry_ledger"]["run_id"] != PROD
    rec["production_run_id"] = PROD
    rec["production_run_id_binding"] = BIND
    rec["retry_ledger"]["run_id"] = PROD
    rec["status"] = "prepared-production"
    rel = f"launch_records/{src.name}"
    digest = write(REC/rel, rec)
    rows.append({
        "arm": rec["arm"], "cpu_lease_path": rec["cpu_lease_path"],
        "gpu_model": rec["hardware"]["campaign_model"],
        "gpu_uuid": rec["hardware"]["proposer_gpu_uuid"],
        "instance_seeds": rec["instance_seeds"], "launch_record": rel,
        "launch_record_sha256": digest, "lease_path": rec["lease_path"],
        "manifest_sha256": man_sha, "node": rec["node"],
        "remote_dir": rec["remote_dir"], "repetition": rec["repetition"],
        "run_id": PROD, "stage": rec["stage"],
    })
rows.sort(key=lambda r: (r["node"], r["arm"]))
matrix = {
    "chunks": len(rows), "production_run_id": PROD,
    "production_run_id_binding": BIND, "rows": rows,
    "schema": "r1_d3_chunk_matrix/v1",
}
write(REC/"chunk_matrix.json", matrix)
exemplar = (out/"A0__digits_mlp__r0.json").read_bytes()
(REC/"launch_A0_digits_mlp_r0.json").write_bytes(exemplar)
assert exemplar == (out/"A0__digits_mlp__r0.json").read_bytes()
ledger = {
    "schema": "r1_d3_production_run_id_ledger/v2",
    "production_run_id": PROD,
    "state": "allocated_used",
    "used_by": [{"stage": "a", "attempt_id": "a01", "paper_commit": PAPER}],
    "manifest_sha256": man_sha,
    "paper_commit": PAPER,
    "note_path": NOTE,
    "predeclaration_sha256": "259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af",
    "production_run_id_binding": BIND,
    "checks": {
        "host_directories": "checked before launch: no *d3a-prod-20261128* run directory on Ada, TASL-2, TASL-7 or deepthought",
        "records": "the signed note d3a_20261129.md names the production run id; the reviewed binding records carried a null production id",
    },
}
write(REC/"run_id_ledger.json", ledger)
# seal the generated record set
sums = []
for p in sorted(REC.rglob("*")):
    if p.is_file() and p.name not in ("PRODUCTION_RECORDS_SHA256SUMS",):
        if p.parent.name in ("launch_records",) or p.name in ("manifest.json","chunk_matrix.json","run_id_ledger.json","launch_A0_digits_mlp_r0.json"):
            sums.append((sha(p.read_bytes()), str(p.relative_to(REC))))
(REC/"PRODUCTION_RECORDS_SHA256SUMS").write_text("".join(f"{h}  {r}\n" for h, r in sums), encoding="utf-8")
print("manifest", man_sha)
print("records", len(rows), "matrix_rows", len(rows))
print("exemplar", sha(exemplar))
print("sums_entries", len(sums))
