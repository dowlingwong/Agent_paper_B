#!/bin/bash
set -u
BASE=/tmp/pbc-20261216-23b-check
STUB=$BASE/stubs
mkdir -p "$STUB/r1/c3"
: > "$STUB/r1/__init__.py"; : > "$STUB/r1/c3/__init__.py"
cat > "$STUB/r1/c3/a4_audit_plan.py" <<'PY'
import json
from pathlib import Path
def build_pilot_audit_plan(dirs):
    root = Path(__file__).resolve()
    entries = [
        {"campaign_id": "digits_mlp__s13000001", "arm": "F", "attempt": 1,
         "prediction_ledger_sha256": "80fec7d0bda9519cf8e5012f9395b86c2692ba02d7bcc33563426247b4d8a97a"},
        {"campaign_id": "digits_mlp__s13000001", "arm": "X", "attempt": 1,
         "prediction_ledger_sha256": "bdca68a88ac6915559c22da3722a5b9a7650badfe4573da44a0e992d4e0955e7"},
    ]
    return {"campaigns": entries}
PY
cat > "$STUB/r1/c3/a4_audit_runner.py" <<'PY'
import json
from pathlib import Path
def run_audit_plan(plan_path, out_dir, **kwargs):
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    records = {"status": "COMPLETE", "starts": [], "campaigns": [], "failures": [],
               "audit_cpu": {"used_child_cpu_seconds": 0.0}}
    (out_dir / "audit_records.json").write_text(json.dumps(records))
    return records
PY
rm -rf "$BASE/bindroot"; cp -a "$BASE/root" "$BASE/bindroot"
cd "$BASE/bindroot"
git -C src fetch -q origin refs/heads/coord/coordinator:refs/remotes/origin/coord/coordinator
ACCEPTED=93ac9dabb970b399de5942f6bcad0c63344e4c04
REL=reports/20261216-4a-pilot-stage-v3/forecast-digests.json
PYTHONPATH="$STUB" /home/dwong/anaconda3/bin/python3 -B a4_job.py audit test-23b-bind --forecast-digests-commit "$ACCEPTED:$REL" \
  > "$BASE/bind.out" 2> "$BASE/bind.err"; rc=$?
echo "bind_rc=$rc"; head -30 "$BASE/bind.out"; head -20 "$BASE/bind.err"
echo '---binding---'; cat audit/test-23b-bind/forecast-digests-binding.json
