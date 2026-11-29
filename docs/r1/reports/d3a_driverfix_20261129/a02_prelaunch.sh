#!/bin/bash
# compute/20261129-20 item 2: a02 prelaunch checks on the published note and the paper commit.
# Run on Ada as zli538.  Does not start a server or take a lease.
set -uo pipefail
PB=/data1/zli538/paperb_d3a_20261129/work/d3a_prod_launch_20261129
REC=$PB/record
V=$PB/driver_launch_a02_20261129
mkdir -p "$V"
OUT=$V/PRELAUNCH_CHECKS.txt
: > "$OUT"
say() { echo "$*" | tee -a "$OUT"; }
sha() { sha256sum "$1" | cut -d' ' -f1; }

say "utc=$(date -u +%FT%TZ)"
cd "$PB/repo" || exit 1
git fetch origin >/dev/null 2>&1 || true
say "checkout_head=$(git rev-parse HEAD)"
say "published_main=$(git rev-parse origin/main)"
say "paper_commit=421559da246170f3dcc53a815f5151b58821d6fb"

# The B.2 authority overlay: the three bound authority files come byte-identically from
# published main; the code checkout stays at the paper commit.
for f in docs/r1/PLAN.md \
         docs/r1/authorizations/d3a_20261129.md \
         docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md; do
  git show "origin/main:$f" > "$f" || { say "STOP read $f from main"; exit 1; }
done
say "outside_docs_diff_lines=$(git diff 421559da -- . ':(exclude)docs' | wc -l)"
say "r1_dirty_lines=$(git status --porcelain r1 | wc -l)"
for f in docs/r1/PLAN.md \
         docs/r1/authorizations/d3a_20261129.md \
         docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md; do
  l=$(sha "$f"); m=$(git show "origin/main:$f" | sha256sum | cut -d' ' -f1)
  say "authority $f local=$l main=$m equal=$([ "$l" = "$m" ] && echo yes || echo no)"
done
say "note_sha256=$(sha docs/r1/authorizations/d3a_20261129.md)"
say "predecl_sha256=$(sha docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)"
say "note_approved=$(grep -m1 '^approved:' docs/r1/authorizations/d3a_20261129.md | cut -d' ' -f2)"
say "note_run_id=$(grep -m1 '^run_id:' docs/r1/authorizations/d3a_20261129.md | cut -d' ' -f2)"
say "note_paper_commit=$(grep -m1 '^paper_commit:' docs/r1/authorizations/d3a_20261129.md | cut -d' ' -f2)"
say "manifest_sha256=$(sha "$REC/manifest.json")"
say "chunks_tsv_sha=$(sha "$REC/chunks.tsv")"
say "driver_sha256=$(sha "$REC/production_driver.sh")"
say "production_records_sha=$(sha "$REC/PRODUCTION_RECORDS_SHA256SUMS")"
say "run_id_ledger_state=$(python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print(d["state"])' "$REC/run_id_ledger.json")"
say "run_id_ledger_used_by=$(python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print(d["used_by"])' "$REC/run_id_ledger.json")"
say "production_dirs_before=$(find /data1/zli538/paperb_d3a_20261129/runs -maxdepth 1 -name '*d3a-prod-20261128*' 2>/dev/null | wc -l)"
say "card7=$(nvidia-smi -i 7 --query-gpu=index,uuid,memory.used,memory.free,utilization.gpu --format=csv,noheader)"
say "card7_apps=$(nvidia-smi --query-compute-apps=gpu_uuid,pid,used_memory --format=csv,noheader | grep -c 'GPU-3719bd35-06de-4674-7c7a-e56136fed589' || true)"
say "gpu7_lease_free=$(flock -n /data1/zli538/r1_locks/gpu7.lock -c true && echo yes || echo no)"
say "cpus_64_79_lease_free=$(flock -n /data1/zli538/r1_locks/cpus-64-79.lock -c true && echo yes || echo no)"
say "disk_free=$(df -h /data1/zli538 | tail -1 | awk '{print $4}')"
say "our_jobs=$(pgrep -u zli538 -af 'p4_(direct|job)\.py|run_p7_ada|eint_(dev|smoke)|d3a_prod_ada' | grep -v prelaunch | wc -l)"
say "prelaunch_done=yes"
