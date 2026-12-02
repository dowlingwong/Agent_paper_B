import hashlib, json, os, subprocess
from pathlib import Path

S = Path("/home/dowling/r1_tracks/t1_tasl/sealed_g5/c3_t1_labels_20261128")
NODES = ["mlab_cifar10","mlab_imdb","mlab_ogbn_arxiv","mlgym_cifar10","mlgym_fmnist","mlgym_breakout_minatar","mlgym_houseprice"]
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda:f.read(1<<20), b""): h.update(b)
    return h.hexdigest()
out={"schema":"g5_t1_release_inputs/1","root":str(S),"nodes":{}}
for n in NODES:
    nd=S/n
    rec={"node":n,"node_receipt":None,"attempts":[],"wave_checks":{},"errors":[]}
    rp=nd/"_node"/"SEAL_RECEIPT.json"
    if rp.exists():
        d=json.loads(rp.read_text())
        rec["node_receipt"]={"sha256":sha(rp),"sealed_utc":d.get("sealed_utc"),"ended":d.get("ended"),
            "attempts":d.get("attempts"),"kind":d.get("kind"),"run_id":d.get("run_id"),
            "files":d.get("files")}
    else: rec["errors"].append("missing node receipt")
    for ap in sorted(nd.glob("*/*/attempt-*/SEAL_RECEIPT.json")) + sorted(nd.glob("*/*/*/attempt-*/SEAL_RECEIPT.json")):
        pass
    # generic: every SEAL_RECEIPT under node except _node
    for rp2 in sorted(p for p in nd.rglob("SEAL_RECEIPT.json") if "_node" not in p.parts):
        rel=rp2.relative_to(nd)
        d=json.loads(rp2.read_text())
        jr=rp2.parent/"job_record.json"; dg=rp2.parent/"diagnostics.json"
        j=json.loads(jr.read_text()) if jr.exists() else {}
        g=json.loads(dg.read_text()) if dg.exists() else {}
        att={"rel":str(rel),"seal_sha256":sha(rp2),"sealed_utc":d.get("sealed_utc"),
             "job":j.get("job",d.get("job")),"chunk":j.get("chunk",d.get("chunk")),
             "attempt":j.get("attempt",d.get("attempt")),"wave":j.get("wave"),
             "engine_rc":j.get("engine_rc"),"stop":j.get("stop"),"stop_class":j.get("stop_class"),
             "finished_utc":j.get("finished_utc"),"gpu_seconds":j.get("gpu_seconds"),
             "K":j.get("K"),"out_tar_sha256":j.get("out_tar_sha256"),
             "files":d.get("files"),"job_record_sha256":d.get("job_record_sha256"),
             "spec_sha256":d.get("spec_sha256"),"run_id":d.get("run_id"),
             "diag_stop":g.get("stop"),"diag_stop_class":g.get("stop_class")}
        # SHA256SUMS verify
        sums=rp2.parent/"SHA256SUMS"
        if sums.exists():
            r=subprocess.run(["sha256sum","-c","SHA256SUMS"],cwd=rp2.parent,capture_output=True,text=True)
            att["sha256sum_rc"]=r.returncode
            att["sha256sum_fail"]=[l for l in (r.stdout+r.stderr).splitlines() if "成功" not in l and ": OK" not in l][:5]
        else:
            att["sha256sum_rc"]=None; att["sha256sum_fail"]=["SHA256SUMS missing"]
        rec["attempts"].append(att)
    for wc in sorted((nd/"_node").glob("wave_checks_wave*.json")):
        d=json.loads(wc.read_text())
        rec["wave_checks"][wc.name]={"sha256":sha(wc),"stops":d.get("stops"),"warnings":d.get("warnings")}
    out["nodes"][n]=rec
print(json.dumps(out,indent=1,sort_keys=True))
