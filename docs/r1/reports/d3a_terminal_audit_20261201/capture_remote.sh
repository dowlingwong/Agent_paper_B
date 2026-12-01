#!/bin/bash
# Read-only capture of the sealed D.3a terminal-audit result on deepthought.
# Run on deepthought: bash capture_remote.sh
# Writes only to $BASE/seal-capture-20261201 (outside the sealed audit root) and
# never prints or copies any Y value.
set -u
BASE=/work/dwong/d3a_audit_20261130
OUT=$BASE/out-d3a-terminal-audit-20261201-a
CAP=$BASE/seal-capture-20261201
mkdir -p "$CAP"

date -u > "$CAP/utc.txt"
hostname > "$CAP/hostname.txt"
cat "$BASE/RUNNING.json" > "$CAP/RUNNING.json" 2>/dev/null || echo "{}" > "$CAP/RUNNING.json"
if [ -f "$BASE/run.exit" ]; then cat "$BASE/run.exit" > "$CAP/run.exit"; else echo "missing" > "$CAP/run.exit"; fi
if [ -f "$BASE/run.pid" ]; then
  RP=$(cat "$BASE/run.pid")
  echo "$RP" > "$CAP/run.pid"
  ps -p "$RP" -o pid,etime,stat,cmd --no-headers > "$CAP/run.pid.ps" 2>&1 || echo "(pid gone)" > "$CAP/run.pid.ps"
fi
cat "$BASE/watch.log" > "$CAP/watch.log" 2>/dev/null || true

cp "$OUT/COMPLETE.json" "$CAP/COMPLETE.json" 2>/dev/null || echo "{}" > "$CAP/COMPLETE.json"
cp "$OUT/PREFLIGHT.json" "$CAP/PREFLIGHT.json" 2>/dev/null || echo "{}" > "$CAP/PREFLIGHT.json"

# Hash every top-level artifact and the aggregates (no values are read).
sha256sum "$OUT/SHA256SUMS" "$OUT/COMPLETE.json" "$OUT/PREFLIGHT.json" \
  "$OUT/Y_final.jsonl" "$OUT/Y_keep.jsonl" "$OUT/Y_w.jsonl" "$OUT/g7_rows.jsonl" \
  "$OUT/cache.jsonl" "$OUT/cotenancy.log" > "$CAP/sha256.txt" 2>&1
sha256sum "$BASE/run.20261201T025238Z.out" > "$CAP/runlog.sha256.txt" 2>&1

# Verify the audit's own seal without printing the per-file OK lines.
( cd "$OUT" && sha256sum -c SHA256SUMS ) > "$CAP/seal_verify.full" 2>&1
echo $? > "$CAP/seal_verify.exit"
grep -c 'OK$' "$CAP/seal_verify.full" > "$CAP/seal_verify.ok_count" 2>/dev/null || echo 0 > "$CAP/seal_verify.ok_count"
grep -c 'FAILED' "$CAP/seal_verify.full" > "$CAP/seal_verify.failed_count" 2>/dev/null || echo 0 > "$CAP/seal_verify.failed_count"

# Row and file counts only.
{
  echo "aggregate rows"
  wc -l "$OUT/Y_final.jsonl" "$OUT/Y_keep.jsonl" "$OUT/Y_w.jsonl" "$OUT/g7_rows.jsonl" 2>&1
  echo "parts dirs"
  find "$OUT/parts" -mindepth 3 -maxdepth 3 -type d | wc -l
  echo "parts groups"
  find "$OUT/parts" -mindepth 1 -maxdepth 1 -type d | wc -l
  echo "per-group campaign dirs"
  for g in "$OUT"/parts/*; do printf "%s %s\n" "$(basename "$g")" "$(find "$g" -mindepth 2 -maxdepth 2 -type d | wc -l)"; done
  echo "per-group Y_final files"
  for g in "$OUT"/parts/*; do printf "%s %s\n" "$(basename "$g")" "$(find "$g" -name Y_final.jsonl | wc -l)"; done
} > "$CAP/counts.txt" 2>&1

ls -la "$OUT" > "$CAP/out_ls.txt" 2>&1
tail -40 "$BASE/run.20261201T025238Z.out" > "$CAP/runlog.tail.txt" 2>&1
ls -la "$OUT/STOP.json" "$OUT/CAPACITY.json" > "$CAP/stop_capacity_ls.txt" 2>&1 || echo "no STOP.json and no CAPACITY.json" > "$CAP/stop_capacity_ls.txt"

python3 - "$OUT/cotenancy.log" > "$CAP/cotenancy_summary.json" <<'PY'
import json, sys
mn = None; n = 0; bad = 0; first = None; last = None; phases = {}
for line in open(sys.argv[1], encoding="utf-8"):
    line = line.strip()
    if not line:
        continue
    r = json.loads(line)
    n += 1
    first = first or r.get("utc")
    last = r.get("utc")
    phases[r.get("phase")] = phases.get(r.get("phase"), 0) + 1
    f = r.get("free_for_others")
    if isinstance(f, (int, float)):
        mn = f if mn is None else min(mn, f)
        if f < 10:
            bad += 1
print(json.dumps({"samples": n, "first_utc": first, "last_utc": last,
                  "phases": phases, "min_free_for_others": mn,
                  "samples_below_10": bad,
                  "all_ok": bad == 0}, indent=2, sort_keys=True))
PY

# Summary JSON with the key verdicts.
python3 - "$CAP" "$OUT" > "$CAP/summary.json" <<'PY'
import json, os, sys
cap, out = sys.argv[1], sys.argv[2]
def read(name, default=None):
    try:
        return open(os.path.join(cap, name), encoding="utf-8").read().strip()
    except OSError:
        return default
complete = json.loads(read("COMPLETE.json", "{}") or "{}")
coten = json.loads(read("cotenancy_summary.json", "{}") or "{}")
counts = read("counts.txt", "")
print(json.dumps({
    "complete": complete,
    "run_exit": read("run.exit"),
    "seal_verify_exit": read("seal_verify.exit"),
    "seal_ok_count": read("seal_verify.ok_count"),
    "seal_failed_count": read("seal_verify.failed_count"),
    "cotenancy": coten,
    "has_stop": os.path.exists(os.path.join(out, "STOP.json")),
    "has_capacity": os.path.exists(os.path.join(out, "CAPACITY.json")),
    "counts": counts,
}, indent=2, sort_keys=True))
PY

echo "capture written to $CAP"
ls -la "$CAP"
