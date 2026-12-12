from pathlib import Path
from r1.c3 import release_checks
P = Path("/work/dwong/test_release_20261212/paper")
args = dict(table_dir=Path("/ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table"),
            audit_dir=Path("/ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/output"),
            paper_root=P,
            index=P/"results/r1/pilot/C3_sweep_index_20261028T033315Z.json",
            classification=P/"results/r1/evidence/C3_sweep_classification_20261028.json")
try:
    out = release_checks.sweep1_integrity(**args)
    print("DIAG_PASS", out["completion_sha256"])
except Exception as e:
    print("DIAG_FAIL", type(e).__name__, "|", str(e))
