import sys, traceback
from pathlib import Path
sys.path.insert(0, "/work/dwong/test_release_20261212/paper")
from r1.c3 import release_checks
PAPER = Path("/work/dwong/test_release_20261212/paper")
table = Path("/work/dwong/s2_audit_20261122/table")
audit = Path("/work/dwong/s2_audit_20261122/paper/results/r1/evidence/C3_audit_EVIDENCE_20261122T164726Z")
index = PAPER / "docs/r1/reports/s2_audit_20261121/precondition2/C3_sweep2_index_s2ev-20261119-a.json"
try:
    r = release_checks.sweep2_integrity(table, audit, paper_root=PAPER, index=index)
    print("PASS", r.get("check"), r.get("completion_sha256"))
except Exception as exc:
    print("FAIL", type(exc).__name__, ":", str(exc))
    traceback.print_exc()
