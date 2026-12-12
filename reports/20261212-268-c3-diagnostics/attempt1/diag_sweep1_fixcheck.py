import json, os, subprocess, sys, time, traceback, hashlib
from pathlib import Path
P = Path("/work/dwong/test_release_20261212/paper")
def sh(*a):
    return subprocess.run(a, capture_output=True, text=True, check=False)
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
print("python", sys.version.split()[0])
print("cwd", os.getcwd())
print("AR_HARNESS_ROOT", os.environ.get("AR_HARNESS_ROOT"))
print("HEAD", sh("git","-C",str(P),"rev-parse","HEAD").stdout.strip())
print("origin_main", sh("git","-C",str(P),"rev-parse","refs/remotes/origin/main").stdout.strip())
print("status_porcelain", json.dumps(sh("git","-C",str(P),"status","--porcelain").stdout.splitlines()[:10]))
print("release_py_sha256", sha(P/"r1/c3/release.py"))
H = Path(os.environ.get("AR_HARNESS_ROOT",""))
print("harness_head", sh("git","-C",str(H),"rev-parse","HEAD").stdout.strip())
t0=time.time()
try:
    from r1.c3 import release_checks
    out = release_checks.sweep1_integrity(
        table_dir=Path("/ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table"),
        audit_dir=Path("/ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/output"),
        paper_root=P,
        index=P/"results/r1/pilot/C3_sweep_index_20261028T033315Z.json",
        classification=P/"results/r1/evidence/C3_sweep_classification_20261028.json")
    c = out.get("completion") or {}
    print("DIAG_PASS", out.get("completion_sha256"))
    print("completion_counts", json.dumps(c.get("counts"), sort_keys=True))
    print("completion_label_block_sha256", c.get("label_block_sha256"))
    print("completion_evaluation_block_sha256", c.get("evaluation_block_sha256"))
    print("completion_proposals_sha256", c.get("proposals_sha256"))
except Exception as e:
    print("DIAG_FAIL", type(e).__name__, "|", str(e))
    traceback.print_exc()
print("elapsed_s", round(time.time()-t0,1))
