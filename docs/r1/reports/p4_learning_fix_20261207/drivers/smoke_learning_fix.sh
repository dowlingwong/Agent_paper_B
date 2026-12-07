#!/bin/bash
# Read-only smoke for the P.4 learning-stage fix (compute/20261207-04).
# Proves, before any fit starts, that
#   1. the full-fold selection passes the new fail-closed check;
#   2. the signed launcher's own reader opens the same file and accepts it via
#      verify_selection() with the launch binding recorded by a completed grid
#      cell;
#   3. the learning generator emits the expected pending job count, one list per
#      GPU, with every arm/variant/rate coming from that selection.
# It starts no training and reads no label value.
set -uo pipefail
ROOT=/data1/zli538/paperb_p4_phase2_20261206
OUT=$ROOT/out/trackp-p4-p2-a5-20261206-a
PY=/data1/zli538/paperb_p4_20261127/venv/bin/python
ENTRY_ROOT=$ROOT/launch-4b79adc3
SEL=$OUT/full/selection.json
RUN=$ROOT/run

echo "smoke_utc $(date -u +%FT%TZ)"
echo "selection_sha256 $(sha256sum "$SEL" | cut -d' ' -f1)"

echo "== check_learning_selection.py"
"$PY" -B "$RUN/check_learning_selection.py" "$SEL" || { echo "SMOKE FAIL check"; exit 2; }

echo "== signed launcher read path (p4_phase2._json + verify_selection)"
PYTHONPATH="$ENTRY_ROOT:${PYTHONPATH:-}" "$PY" -B - "$OUT" <<'PY' || { echo "SMOKE FAIL launcher read"; exit 2; }
import json
import sys
from pathlib import Path

out = Path(sys.argv[1])
sys.path.insert(0, str(out.parents[1] / "launch-4b79adc3"))
from r1.c3.train import p4_phase2
from r1.scripts.htcondor.trackp_p4.p4_phase2_launch import verify_selection

selection, sha = p4_phase2._json(out / "full" / "selection.json")
cell = json.loads(next((out / "full" / "pooled").glob("kev-0.8b-lr*-s0/attempt-01/complete.json")).read_text())
verify_selection(selection, {"spec_sha256": cell["launch"]["spec_sha256"],
                             "project_signed_launch_commit": cell["launch"]["project_signed_launch_commit"]},
                 "full")
print(json.dumps({"selection_sha256": sha, "fold": selection["fold"],
                  "launch": selection["launch"], "checked": 8}, indent=1))
PY

echo "== gen_learning.py job lists"
"$PY" -B "$ROOT/run/gen_learning.py" > /tmp/p4-learning-smoke-jobs.json || { echo "SMOKE FAIL gen_learning"; exit 2; }
cat /tmp/p4-learning-smoke-jobs.json
"$PY" -B - "$RUN" <<'PY' || { echo "SMOKE FAIL job lists"; exit 2; }
import json
import sys
from pathlib import Path

run = Path(sys.argv[1])
summary = json.loads(Path("/tmp/p4-learning-smoke-jobs.json").read_text())
lists = [list((run / f"learning-jobs.{i}").read_text().splitlines()) for i in range(8)]
total = sum(len(row) for row in lists)
if total != summary["pending"]:
    raise SystemExit(f"job lists hold {total} rows, generator says {summary['pending']}")
if summary["pending"] != 72:
    raise SystemExit(f"expected 72 pending learning cells, got {summary['pending']}")
arms = {"kev-0.8b", "kev-4b", "qwen3.5-0.8b-base", "qwen3.5-4b-base"}
rows = [line.split("\t") for line in sum(lists, [])]
if not all(len(row) == 5 for row in rows) or {row[1] for row in rows} != arms:
    raise SystemExit("job list shape/arms differ")
if {row[0] for row in rows} != {"pooled", "sweep2_only"}:
    raise SystemExit("job list variants differ")
print(json.dumps({"pending": summary["pending"], "per_lane": summary["lane_jobs"],
                  "lane_loads": summary["lane_loads"], "total_rows": total}, indent=1))
PY
rm -f /tmp/p4-learning-smoke-jobs.json
echo "SMOKE PASS"
