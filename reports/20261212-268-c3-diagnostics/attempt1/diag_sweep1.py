from pathlib import Path
from r1.c3 import release_checks
import traceback
args = dict(table_dir=Path("/ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table"),
            audit_dir=Path("/ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/output"),
            paper_root=Path("/work/dwong/s2_audit_20261122/paper"),
            index=Path("/work/dwong/s2_audit_20261122/paper/results/r1/pilot/C3_sweep_index_20261028T033315Z.json"),
            classification=Path("/work/dwong/s2_audit_20261122/paper/results/r1/evidence/C3_sweep_classification_20261028.json"))
try:
    out = release_checks.sweep1_integrity(**args)
    print("DIAG_PASS", out["completion_sha256"])
except Exception as e:
    print("DIAG_FAIL", type(e).__name__, "|", str(e))
    traceback.print_exc(limit=3)
