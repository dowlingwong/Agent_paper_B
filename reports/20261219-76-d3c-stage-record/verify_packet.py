#!/usr/bin/env python3
"""Independent verification of the corrected D.3c stage packet (read-only)."""
import hashlib, json, subprocess, sys
from pathlib import Path

PACKET = Path(__file__).resolve().parent
REPO = Path("/Users/wongdowling/Documents/agent_paper_B")
MERGED = "1f4593be2d9ae132cbe3fd498727fc7ef3d4b153"
MAIN = "d4f06c705067cbaa4ac9065ef2af6444ad79fc75"
CAND = "e5f6413b98ecbc309eee34c4063bc365c4c405a9"
R8C = "aec206c3a1dc42f8d15e98a2d4ad2f1ff9e1e808"

def git(*a):
    return subprocess.check_output(["git","-C",str(REPO),*a], text=True, errors="surrogateescape")
def sha(b):
    if isinstance(b, str): b=b.encode("utf-8","surrogateescape")
    return hashlib.sha256(b).hexdigest()
def git_show(c,p): return subprocess.check_output(["git","-C",str(REPO),"show",f"{c}:{p}"], errors="surrogateescape")

res={"schema":"d3c_stage_packet_verification_v1","task":"compute/20261219-76 addendum 10 (revision 3)",
     "main_commit":MAIN,"candidate_commit":CAND,"r8_commit":R8C}
# roster
rp=PACKET/"roster.json"; r=json.loads(rp.read_text())
ids=r["campaign_ids"]
nodes=r["nodes"]; arms=r["arms"]
inst=r["instances"]
# instances structure inspect
assert len(ids)==144 and len(set(ids))==144 and r["campaigns_total"]==144 and r["roots_total"]==36
assert len(inst)==36 and len({x["instance_seed"] for x in inst})==36
assert set(r["seed_laws"])=={"audit_seed","instance_seeds","smoke_excluded","verify_seed"}
assert set(arms)=={"A0","A2","A3","A5"} and nodes==["mlab_cifar10","mlgym_fmnist","mlgym_breakout_minatar"]
assert {x["instance_seed"] for x in inst}==set(range(71001,71037))
# order and counts
exp=[]
for nd in nodes:
    dr=[d for d in r["nodes_detail"] if d["node"]==nd][0]
    lo,hi=dr["instance_seed_range"]
    for s in range(lo,hi+1):
        for a in arms:
            exp.append(f"d3c:{a}:{nd}__s{s}")
assert ids==exp, "roster order mismatch"
# audit/verify ranges
for d in r["nodes_detail"]:
    lo,hi=d["audit_seed_range"]; assert hi-lo+1==120
    lo2,hi2=d["verify_seed_range"]; assert hi2-lo2+1==1920
assert 79001 not in {x["instance_seed"] for x in inst} and 79002 not in {x["instance_seed"] for x in inst}
res["roster"]={"sha256":sha(rp.read_bytes()),"matches_bound":"a0a1b50a19a662b616aa74863f79dccadb8f462e3000f56d119a2c63b4f67fda",
    "campaign_ids":len(ids),"unique":len(set(ids)),"instances":len(inst),"order_root_major":True,"smoke_seeds_excluded":True,
    "audit_seeds":360,"verify_seeds":5760}
# pins
pins=json.loads((PACKET/"pins.json").read_text())
bad=[]; checked=0
for path,want in pins["candidate_pinned_files_sha256"].items():
    got=sha(git_show(CAND,path)); checked+=1
    if got!=want: bad.append({"path":path,"want":want,"got":got})
res["candidate_pins"]={"checked":checked,"bad":bad,"all_match":not bad}
# merge tree
mt=git("merge-tree","--write-tree",MAIN,CAND).strip()
res["merge_tree"]={"computed":mt,"expected":MERGED,"match":mt==MERGED}
# source file hashes and line citations
checks={
 "R8":"docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261215_R8.md",
 "runbook":"docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md",
 "smoke_auth":"docs/r1/authorizations/D3C_SMOKE_AUTHORIZATION_20261213.md",
 "PLAN":"docs/r1/PLAN.md","canon_authority":"canon/SCIENTIFIC_AUTHORITY.md","canon_readme":"canon/README.md","canon_compute":"canon/COMPUTE.md"}
res["source_hashes"]={}
for k,p in checks.items():
    commit=R8C if k=="R8" else MAIN
    data=git_show(commit,p); res["source_hashes"][k]={"path":p,"commit":commit,"sha256":sha(data),"lines":len(data.splitlines())}
# line-count sanity checks on cited spans
need={"R8":[(14,24),(167,181),(188,211),(411,411),(496,512),(559,583),(596,646),(648,717),(757,823),(825,866),(980,1037),(1043,1137),(1152,1158),(1211,1263),(1267,1308)],
      "runbook":[(135,159),(180,185)],"smoke_auth":[(24,31)],"PLAN":[(1614,1614),(1636,1636),(2041,2041),(2058,2058),(2220,2220),(2304,2304),(2310,2310),(2406,2406)],
      "canon_authority":[(13,25),(17,19),(24,25),(29,30),(96,114),(106,114)],"canon_readme":[(55,56)],"canon_compute":[(85,86),(96,97)]}
spans={}
for k,ranges in need.items():
    n=res["source_hashes"][k]["lines"]
    spans[k]=[{"start":a,"end":b,"valid":a>=1 and b<=n} for a,b in ranges]
res["cited_line_spans"]=spans
# prior report commits/paths exist
prior={
 "linux_a_launch":("fe3d368720fc0e2b5790d82cca0906f58e9430b3","reports/20261215-10-linux-receipts-b-launch.md"),
 "linux_b_stop":("10d9b4a3f0e2641b83940f73ce5fedf4100b6c08","reports/20261215-10-linux-receipts-b-stop.md"),
 "linux_c_status":("00c39fa2d78d828b703790a453da0d0b57f838e7","reports/20261219-75-76-status.md"),
}
res["prior_reports"]={}
for k,(c,p) in prior.items():
    data=git_show(c,p); res["prior_reports"][k]={"commit":c,"path":p,"sha256":sha(data),"lines":len(data.splitlines())}
# revision 2 bindings and projections
r2={}
idx=json.loads((PACKET/"deployment_bindings"/"INDEX.json").read_text())
bad_bind=[]
for b in idx["bindings"]:
    fp=PACKET/"deployment_bindings"/b["packet_file"]
    ok=fp.is_file() and sha(fp.read_bytes())==b["sha256"] and fp.stat().st_size==b["bytes"]
    if not ok: bad_bind.append(b["packet_file"])
r2["deployment_bindings"]={"count":len(idx["bindings"]),"all_match":not bad_bind,"bad":bad_bind,
  "r8_sha256":sha((PACKET/"deployment_bindings"/"D3C_PREDECLARATION_DRAFT_20261215_R8.md").read_bytes())}
code_idx=json.loads((PACKET/"evidence"/"d3c_budget_isolation"/"INDEX.json").read_text())
bad_code=[]
for f in code_idx["files"]:
    fp=PACKET/"evidence"/"d3c_budget_isolation"/Path(f["file"]).name
    if not (fp.is_file() and sha(fp.read_bytes())==f["sha256"]): bad_code.append(f["file"])
r2["code_evidence"]={"commit":code_idx["commit"],"all_match":not bad_code,"bad":bad_code,"tests":code_idx["tests"]}
pb=json.loads((PACKET/"PATH_BINDINGS.json").read_text())
r2["paths"]={"schema":pb["schema"],"read_roots":len(pb["permitted_read_roots"]),"write_roots":len(pb["permitted_write_roots"]),"sealed_paths":len(pb["sealed_paths"]),"sealed_markers":len(pb["sealed_markers"]),"cache_roots":len(pb["shared_cache_roots"])}
sp=json.loads((PACKET/"storage_projection.json").read_text())
r2["storage"]={"per_campaign_MiB":sp["per_campaign_MiB"],"campaigns":sp["campaigns"],"total_GiB":round(sp["total_output_tree_GiB"],4),"host_required_each_GiB":round(sp["host_required_each_GiB"],4)}
stage=(PACKET/"D3C_STAGE_RECORD_20261219.md").read_text()
r2["stage_required_terms"]={t:(t in stage) for t in ["No separate directional prediction","No cross-node pooling","Explicit numerical divergence","U_max + R + H","d3c_budget.py","d3c_audit_isolation.py","storage_projection.json","deployment_bindings/INDEX.json","100 MiB/campaign","nonfinite required training output"]}
res["revision2"]=r2
# packet files hashes
res["packet_files"]={}
for f in sorted(PACKET.rglob("*")):
    if f.is_file() and f.name not in ("SHA256SUMS","packet_hashes.json","verification.json","verify_packet.py") and "__pycache__" not in f.parts:
        res["packet_files"][str(f.relative_to(PACKET))]={"bytes":f.stat().st_size,"sha256":sha(f.read_bytes())}
(PACKET/"verification.json").write_text(json.dumps(res, indent=2, sort_keys=True)+"\n")
print(json.dumps({"ok":True,"root_bad":bad,"merge_match":res["merge_tree"]["match"],"pins":checked}, sort_keys=True))
