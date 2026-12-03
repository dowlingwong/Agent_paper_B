import hashlib, json, subprocess
from pathlib import Path

S = Path("/home/dowling/r1_tracks/t1_tasl/sealed_g5/c3_t1_labels_20261128_addendum_1")
NODE = "mlgym_titanic"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


nd = S / NODE
rec = {"node": NODE, "root": str(S), "node_receipt": None, "attempts": [], "wave_checks": {}, "errors": []}
rp = nd / "_node" / "SEAL_RECEIPT.json"
node_receipt = json.loads(rp.read_text()) if rp.exists() else {}
if rp.exists():
    rec["node_receipt"] = {
        "sha256": sha(rp),
        "sealed_utc": node_receipt.get("sealed_utc"),
        "ended": node_receipt.get("ended"),
        "kind": node_receipt.get("kind"),
        "run_id": node_receipt.get("run_id"),
        "addendum_note_sha256": node_receipt.get("addendum_note_sha256"),
        "spec_sha256": node_receipt.get("spec_sha256"),
        "seal_mode": node_receipt.get("seal_mode"),
        "attempts": node_receipt.get("attempts"),
        "files": node_receipt.get("files"),
    }
else:
    rec["errors"].append("missing node receipt")

# Follow the node receipt's own attempt order so the committed JSON reproduces the record's table.
receipt_attempts = [Path(p) for p in (node_receipt.get("attempts") or [])]
candidates = [p for p in nd.rglob("SEAL_RECEIPT.json") if "_node" not in p.parts]
candidates.sort()
by_rel = {str(c.parent.relative_to(nd)): c for c in candidates}


def receipt_rel(p):
    parts = Path(p).parts
    return str(Path(*parts[parts.index(NODE) + 1:]))


ordered = []
for a in receipt_attempts:
    rel = receipt_rel(a)
    if rel in by_rel:
        ordered.append(by_rel[rel])
    else:
        rec["errors"].append(f"node receipt attempt has no seal receipt: {rel}")
seen = set(ordered)
ordered += [c for c in candidates if c not in seen]
rec["attempt_order"] = [str(p.parent.relative_to(nd)) for p in ordered]

for rp2 in ordered:
    d = json.loads(rp2.read_text())
    jr = rp2.parent / "job_record.json"
    dg = rp2.parent / "diagnostics.json"
    j = json.loads(jr.read_text()) if jr.exists() else {}
    g = json.loads(dg.read_text()) if dg.exists() else {}
    att = {
        "rel": str(rp2.parent.relative_to(nd)),
        "seal_sha256": sha(rp2),
        "sealed_utc": d.get("sealed_utc"),
        "job": j.get("job", d.get("job")),
        "chunk": j.get("chunk", d.get("chunk")),
        "attempt": j.get("attempt", d.get("attempt")),
        "wave": j.get("wave"),
        "engine_rc": j.get("engine_rc"),
        "stop": j.get("stop"),
        "stop_class": j.get("stop_class"),
        "finished_utc": j.get("finished_utc"),
        "gpu_seconds": j.get("gpu_seconds"),
        "K": j.get("K"),
        "K_diag": g.get("K"),
        "out_tar_sha256": j.get("out_tar_sha256"),
        "addendum_note_sha256": j.get("addendum_note_sha256"),
        "spec_sha256": j.get("spec_sha256"),
        "run_id": j.get("run_id"),
        "worker_host": j.get("worker_host"),
        "lease": j.get("lease"),
        "cpu_leases": j.get("cpu_leases"),
        "affinity": j.get("affinity"),
        "diag_stop": g.get("stop"),
        "diag_stop_class": g.get("stop_class"),
        "diag_stop_class_reason": g.get("stop_class_reason"),
        "wave_e5": g.get("wave_e5"),
        "label_seed_runs": g.get("label_seed_runs"),
        "runs_planned_label": g.get("runs_planned_label"),
        "runs_planned_evaluation": g.get("runs_planned_evaluation"),
        "files": d.get("files"),
        "job_record_sha256": d.get("job_record_sha256"),
    }
    sums = rp2.parent / "SHA256SUMS"
    if sums.exists():
        r = subprocess.run(["sha256sum", "-c", "SHA256SUMS"], cwd=rp2.parent, capture_output=True, text=True)
        att["sha256sum_rc"] = r.returncode
        att["sha256sum_fail"] = [
            l for l in (r.stdout + r.stderr).splitlines() if "成功" not in l and ": OK" not in l
        ][:5]
    else:
        att["sha256sum_rc"] = None
        att["sha256sum_fail"] = ["SHA256SUMS missing"]
    rec["attempts"].append(att)

for wc in sorted((nd / "_node").glob("wave_checks_wave*.json")):
    d = json.loads(wc.read_text())
    rec["wave_checks"][wc.name] = {"sha256": sha(wc), "stops": d.get("stops"), "warnings": d.get("warnings")}

print(json.dumps(rec, indent=1, sort_keys=True))
