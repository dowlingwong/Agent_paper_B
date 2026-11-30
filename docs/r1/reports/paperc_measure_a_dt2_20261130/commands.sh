#!/bin/sh
# Reproduce the deepthought2 runtime/timing attestation for compute/20261130-12.
# Read-only w.r.t. the sealed scene; run on deepthought2.
set -eu
V=/ceph/dwong/r1_prepare_20261025/venv
H=/ceph/dwong/r1_prepare_20261025/r1_c3_sweep_ENGINEERING_ONLY_20261027_2YSBbw/autoresearch_harness
P=/ceph/dwong/paperc_measure_a_20261130/paper
A=/ceph/dwong/paperc_measure_a_20261130/dt2_attest_20261130
cd "$A"
PATH="$V/bin:$PATH" python3 -B build_runtime.py > RUNTIME.json 2> build.stderr
sha256sum RUNTIME.json
diff -q RUNTIME.json /ceph/srv/dwong/paperb/paperc_measure_a/20261130T0925Z-a01/runtime.json
cd "$P"
PATH="$V/bin:$PATH" AR_HARNESS_ROOT="$H" PYTHONPATH=. "$V/bin/python3" -B - <<'PY'
import json, os
from r1.c3 import audit
runtime = json.load(open("/ceph/dwong/paperc_measure_a_20261130/dt2_attest_20261130/RUNTIME.json"))
print(json.dumps(audit.worker_runtime(runtime["expected_worker"], "python3 -m paperc.incumbent_audits", os.environ), indent=2, sort_keys=True))
PY
python3 "$A/attest_timing.py" > timing.out 2> timing.err
python3 "$A/extra_timing.py" > extra_timing.out 2> extra_timing.err
grep '"timing"' timing.out
grep '"config"' extra_timing.out
grep '"summary"' timing.out
grep '"host_record"' timing.out
