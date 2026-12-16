#!/bin/bash
# Focused rerun against the final prepared a4_job.py (sha256 70d58eef...) on deepthought.
# Fresh base path; preserves earlier /tmp/pbc-20261216-23e-audit evidence.
set -euo pipefail
BASE=/tmp/pbc-20261216-23-prep/t_audit_final
if [ -e "$BASE" ]; then echo "EXISTS $BASE"; exit 2; fi
mkdir -p "$BASE"
cp -a /tmp/pbc-20261216-23b-check/root "$BASE/root"
cp /tmp/pbc-20261216-23-prep/evidence/a4_job.py "$BASE/root/a4_job.py"
chmod 755 "$BASE/root/a4_job.py"
CODE=/tmp/pbc-20261216-23c-check/code
REL=reports/20261216-4a-pilot-stage-v3/forecast-digests.json
ACCEPTED=93ac9dabb970b399de5942f6bcad0c63344e4c04
mkdir -p "$BASE/root/src/docs/r1/reports/d3_g2_20261127"
cp "$CODE/docs/r1/reports/d3_g2_20261127/d3_constants.json" "$BASE/root/src/docs/r1/reports/d3_g2_20261127/d3_constants.json"
PYBIN=/home/dwong/anaconda3/bin/python3
"$PYBIN" - "$BASE/root/pins-full.json" <<'PY'
import json,sys
p=sys.argv[1]; d=json.load(open(p)); d["limits"]["audit_fits"]=80; d["limits"]["audit_cpu_hours"]=4.3
open(p,"w").write(json.dumps(d,indent=1,sort_keys=True)+"\n")
PY
mkdir -p "$BASE/root/audit/prior-limit/out"
cat > "$BASE/root/audit/prior-limit/out/audit_records.json" <<'JSON'
{"audit_cpu":{"used_child_cpu_seconds":12.5},"audit_fits":{"used":5,"limit":5,"started_this_run":5,"prior_started":0,"planned":60,"stop":true,"admission":{"kind":"initial"}},"status":"BUDGET_STOP","starts":[],"campaigns":[],"failures":[]}
JSON
cat > "$BASE/root/audit/prior-limit/out/audit_fits_state.json" <<'JSON'
{"schema":"paperb_a4_audit_fits_state/v1","fits_started":7,"fits_limit":80}
JSON
cd "$BASE/root"
set +e
A4_FOCUS_TEST=1 PYTHONPATH="/tmp/pbc-20261216-23c-check/shim:$CODE" AR_HARNESS_ROOT=/ceph/dwong/pbc-20261216-16-a4/harness "$PYBIN" -B a4_job.py audit test-state-max --forecast-digests-commit "$ACCEPTED:$REL" --prior-audit-dir "$BASE/root/audit/prior-limit" --repeat-cpu-seconds-bound 60 > "$BASE/out" 2> "$BASE/err"
rc=$?
echo "state_max_rc=$rc"
tail -3 "$BASE/out"; tail -3 "$BASE/err"
"$PYBIN" - "$BASE/root/audit/test-state-max/out/audit_records.json" "$BASE/root/audit/test-state-max/audit-cpu-resume-receipt.json" <<'PY'
import json,sys
d=json.load(open(sys.argv[1])); r=json.load(open(sys.argv[2]))
print("records", d.get("status"), d.get("audit_fits"))
print("receipt", r.get("audit_fits_used_prior"), r.get("audit_fits_limit"), r.get("audit_fits_source"))
assert d["status"]=="COMPLETE"
assert d["audit_fits"]["prior_started"]==7 and d["audit_fits"]["used"]==67 and d["audit_fits"]["started_this_run"]==60
assert r["audit_fits_used_prior"]==7 and r["audit_fits_limit"]==80
assert "fits_started (7)" in r["audit_fits_source"] and "used (5)" in r["audit_fits_source"]
PY
mkdir -p "$BASE/root/audit/bad-state/out"
cp "$BASE/root/audit/prior-limit/out/audit_records.json" "$BASE/root/audit/bad-state/out/audit_records.json"
echo '{"schema":"wrong","fits_started":1,"fits_limit":80}' > "$BASE/root/audit/bad-state/out/audit_fits_state.json"
A4_FOCUS_TEST=1 PYTHONPATH="/tmp/pbc-20261216-23c-check/shim:$CODE" AR_HARNESS_ROOT=/ceph/dwong/pbc-20261216-16-a4/harness "$PYBIN" -B a4_job.py audit test-bad-state --forecast-digests-commit "$ACCEPTED:$REL" --prior-audit-dir "$BASE/root/audit/bad-state" --repeat-cpu-seconds-bound 60 > "$BASE/bad.out" 2> "$BASE/bad.err"
rcb=$?
echo "bad_state_rc=$rcb"; cat "$BASE/bad.err"
test ! -e "$BASE/root/audit/test-bad-state" && echo "bad_state_no_output"
test "$rc" -eq 0 && test "$rcb" -ne 0
