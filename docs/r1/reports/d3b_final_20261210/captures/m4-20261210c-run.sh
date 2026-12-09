#!/bin/bash
set -uo pipefail
ROOT=/work/dwong/d3b_audit_20261210
ST=$ROOT/staged-d3b-audit-20261210-a
OUT=$ROOT/out-d3b-terminal-audit-20261210-b
A=/work/dwong/d3a_audit_20261130/out-d3a-terminal-audit-20261201-a
CODE=/work/dwong/d3b_audit_20261209b/code
H=/work/dwong/d3-audit-harness-20261128
PY=/ceph/dwong/r1_prepare_20261025/venv/bin/python3
D=$ROOT/m4-20261210c
cd "$CODE"
export PYTHONPATH="$CODE" AR_HARNESS_ROOT="$H" PYTHONDONTWRITEBYTECODE=1
"$PY" -B "$ROOT/m4_start_config_seed_compare.py" "$ST" "$OUT" "$A" "$D/m4_seed_compare.json" >"$D/m4.stdout" 2>"$D/m4.stderr"
rc=$?
echo "M4_EXIT=$rc"
cat "$D/m4.stdout"
cat "$D/m4.stderr" >&2
sha256sum "$ROOT/m4_start_config_seed_compare.py" "$D/run.sh" "$D/m4_seed_compare.json" "$D/m4.stdout" "$D/m4.stderr" > "$D/SHA256SUMS"
echo "M4_DONE $(date -u +%FT%TZ)"
exit "$rc"
