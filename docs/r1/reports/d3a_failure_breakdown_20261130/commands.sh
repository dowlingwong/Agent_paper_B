#!/bin/sh
# Exact commands for compute/20261130-09 (D.3a a02 charged-failure breakdown).
# Read-only: nothing below writes to the D.3a evidence tree.
set -eu

BASE_MAIN=e42e2c2c80b5598bad71527b8b073604ff35ed10
ADIR=/data1/zli538/paperb_d3a_20261129/work/d3a_prod_launch_20261129
RUNS=/data1/zli538/paperb_d3a_20261129/runs
HOST=ada_server

# 1. Confirm the base and the signed authority files.
git fetch origin
git rev-parse origin/main                       # e42e2c2c...
git show origin/main:docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md | shasum -a 256
git show origin/main:docs/r1/authorizations/d3a_20261129.md | shasum -a 256

# 2. Copy the committed analysis script to the Ada host and run it there.
scp -q analysis.py "$HOST":/tmp/compute_09_analysis.py
ssh "$HOST" "python3 /tmp/compute_09_analysis.py \
  --runs-root $RUNS \
  --chunks-tsv $ADIR/record/chunks.tsv \
  --driver-log $ADIR/driver_launch_a02_20261129/driver.log \
  --out /tmp/d3a_failure_analysis_09.json \
  --snapshot-label round-20261130-0522 --max-chunk 17" | tee captures/chunks_table.txt
scp -q "$HOST":/tmp/d3a_failure_analysis_09.json captures/analysis.json

# 3. Remote state at the snapshot.
ssh "$HOST" "{ date -u +%Y-%m-%dT%H:%M:%SZ; hostname; \
  ps -o pid,lstart,etime,rss,cmd -p 2016823,2017115; \
  nvidia-smi --query-gpu=index,uuid,memory.used,memory.total,utilization.gpu --format=csv,noheader; \
  tail -8 $ADIR/driver_launch_a02_20261129/driver.log; }" > captures/remote_state.txt

# 4. Hashes of every input used by the breakdown.
ssh "$HOST" "{ echo '# D.3a a02 finalized-chunk inputs, sha256 (compute/20261130-09)'; \
  sha256sum $ADIR/record/chunks.tsv $ADIR/driver_launch_a02_20261129/driver.log; \
  while IFS=\$(printf '\t') read -r lj out; do \
    [ -f \"\$out/summary.json\" ] || continue; \
    sha256sum \"\$lj\" \"\$out/chunk.json\" \"\$out/summary.json\" \"\$out\"/campaigns/*/runs.jsonl; \
  done < $ADIR/record/chunks.tsv; }" > captures/inputs_sha256.txt

# 5. Runtime-error logs (all ten are the pre-admitted truncated-mapping ParserError).
ssh "$HOST" "python3 - <<'PY'
import json, os
B = '$ADIR'
for i, (lj, out) in enumerate(
        [l.split('\t') for l in open(B + '/record/chunks.tsv').read().splitlines()], 1):
    if not os.path.isfile(out + '/summary.json'):
        continue
    for camp in sorted(os.listdir(out + '/campaigns')):
        p = os.path.join(out, 'campaigns', camp, 'runs.jsonl')
        if not os.path.isfile(p):
            continue
        for line in open(p):
            r = json.loads(line).get('record', {})
            if r.get('failure_category') == 'runtime_error':
                log = r.get('raw_log_ref')
                print('=== chunk %d %s %s budget %s' % (
                    i, r.get('campaign_id'), r.get('trial_id'), r.get('budget_index')))
                print('log:', log)
                if log and os.path.isfile(log):
                    txt = open(log, errors='replace').read().splitlines()
                    keep = [x for x in txt if 'Error' in x or 'error' in x or 'Traceback' in x]
                    print('\n'.join(keep[-4:]) if keep else '\n'.join(txt[-3:]))
                print()
PY" > captures/runtime_error_logs.txt

# 6. Tables and file hashes.
python3 render_tables.py captures/analysis.json basis.json > captures/tables.md
shasum -a 256 analysis.py render_tables.py basis.json captures/analysis.json \
  captures/tables.md captures/inputs_sha256.txt captures/runtime_error_logs.txt \
  > captures/deliverable_sha256.txt
