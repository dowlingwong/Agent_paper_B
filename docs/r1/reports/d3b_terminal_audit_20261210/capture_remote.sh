#!/usr/bin/env bash
# Read-only capture of the D.3b terminal audit attempt-b seal evidence.
# Writes only under the output directory given as $1; never prints or copies
# a per-campaign outcome value (Y_*, cache or g7 row content).
set -euo pipefail

OUT="$1"
O=/work/dwong/d3b_audit_20261210/out-d3b-terminal-audit-20261210-b
A=/work/dwong/d3b_audit_20261210/out-d3b-terminal-audit-20261210-a
ST=/work/dwong/d3b_audit_20261210/staged-d3b-audit-20261210-a
LOG=/work/dwong/d3b_audit_20261210/logs/audit-20261210b.log
CODE=/work/dwong/d3b_audit_20261209b/code
HARNESS=/work/dwong/d3-audit-harness-20261128
PREP=/work/dwong/d3b_audit_20261210/prep

mkdir -p "$OUT/attempt-a"
cp "$O/COMPLETE.json" "$OUT/COMPLETE.json"
cp "$O/PREFLIGHT.json" "$OUT/PREFLIGHT.json"
cp "$O/SHA256SUMS" "$OUT/SHA256SUMS"
cp "$A/STOP.json" "$OUT/attempt-a/STOP.json"
cp "$A/SHA256SUMS" "$OUT/attempt-a/SHA256SUMS"
cp "$PREP/run_audit_b.sh" "$OUT/run_audit_b.sh"
cp "$PREP/run_audit.sh" "$OUT/attempt-a/run_audit.sh"

# Seal verification: exit code and aggregate counts only.  The per-file
# "OK" lines are not kept (they would be 6,298 lines of file names).
set +e
( cd "$O" && sha256sum --check --strict SHA256SUMS > /tmp/d3b_seal_verify.txt 2>&1 )
rc=$?
set -e
echo "$rc" > "$OUT/seal_verify.exit"
grep -c ': OK$' /tmp/d3b_seal_verify.txt > "$OUT/seal_verify.ok_count" || true
grep -c -v ': OK$' /tmp/d3b_seal_verify.txt > "$OUT/seal_verify.failed_count" || true
head -3 /tmp/d3b_seal_verify.txt > "$OUT/seal_verify.head"
tail -3 /tmp/d3b_seal_verify.txt > "$OUT/seal_verify.tail"

# Hashes of the seal metadata and of the declared outcome records.  A hash and
# a line count are recorded; no value is read or published.
sha256sum "$O/COMPLETE.json" "$O/PREFLIGHT.json" "$O/SHA256SUMS" \
  "$O/cotenancy.log" "$O/g7_rows.jsonl" "$O/cache.jsonl" \
  "$O/Y_final.jsonl" "$O/Y_keep.jsonl" "$O/Y_w.jsonl" \
  > "$OUT/metadata_sha256.txt"
wc -l "$O/SHA256SUMS" "$O/Y_final.jsonl" "$O/Y_keep.jsonl" "$O/Y_w.jsonl" \
  "$O/g7_rows.jsonl" "$O/cache.jsonl" "$O/cotenancy.log" \
  > "$OUT/record_counts.txt"

# Campaign tree shape.
{
  echo "A3 $(find "$O/parts/A3" -mindepth 3 -maxdepth 3 -type d | wc -l)"
  echo "A5 $(find "$O/parts/A5" -mindepth 3 -maxdepth 3 -type d | wc -l)"
  echo "total $(find "$O/parts" -mindepth 4 -maxdepth 4 -type d | wc -l)"
} > "$OUT/campaign_counts.txt"

# Cotenancy aggregates (sampled metadata, no values).
/ceph/dwong/r1_prepare_20261025/venv/bin/python3 - "$O/cotenancy.log" "$OUT" <<'PY'
import json, sys
src, out = sys.argv[1], sys.argv[2]
rows = [json.loads(l) for l in open(src) if l.strip()]
during = [r for r in rows if r.get("phase") == "during"]
summary = {
    "samples": len(rows),
    "during_samples": len(during),
    "first_utc": rows[0]["utc"],
    "last_utc": rows[-1]["utc"],
    "min_free_for_others": min(r["free_for_others"] for r in rows),
    "max_our_workers": max(r["our_workers"] for r in rows),
    "any_not_ok": any(not r.get("ok") for r in rows),
    "samples_below_10_free": sum(1 for r in rows if r["free_for_others"] < 10),
}
open(out + "/cotenancy_summary.json", "w").write(json.dumps(summary, indent=1, sort_keys=True) + "\n")
PY

# STOP / CAPACITY absence.
( cd "$O" && ls STOP.json CAPACITY.json > "$OUT/stop_capacity_ls.txt" 2>&1 ) || true

# Source binding and staged-input rehash.
{
  echo "captured_utc $(date -u +%FT%TZ)"
  echo "host $(hostname)"
  echo "code_head $(git -C "$CODE" rev-parse HEAD)"
  echo "code_clean $(git -C "$CODE" status --porcelain | wc -l)"
  echo "origin_main $(git -C "$CODE" rev-parse refs/remotes/origin/main)"
  echo "harness_head $(git -C "$HARNESS" rev-parse HEAD)"
  echo "harness_clean $(git -C "$HARNESS" status --porcelain | wc -l)"
} > "$OUT/source_binding.txt"
set +e
( cd "$ST" && sha256sum --check --strict SHA256SUMS > /tmp/d3b_staged_verify.txt 2>&1 )
src=$?
set -e
{
  echo "staged_verify_exit $src"
  echo "staged_entries $(wc -l < "$ST/SHA256SUMS")"
  echo "staged_seal $(sha256sum "$ST/SHA256SUMS" | cut -d' ' -f1)"
  echo "staged_ok $(grep -c ': OK$' /tmp/d3b_staged_verify.txt)"
  echo "staged_failed $(grep -c -v ': OK$' /tmp/d3b_staged_verify.txt)"
} >> "$OUT/source_binding.txt"

# Audit driver identity lines only.  The full log carries worker metric values,
# so only the launcher's own AUDIT_* lines are captured.
sha256sum "$LOG" > "$OUT/audit_log.sha256"
wc -l "$LOG" > "$OUT/audit_log.linecount"
stat -c 'mtime_utc %y size %s' "$LOG" > "$OUT/audit_log.stat"
grep -E '^AUDIT_(START|EXIT|SEAL_PASS)' "$LOG" > "$OUT/audit_log.audit_lines" || true

# Confirm no audit process of ours is still running at capture time.
ps -eo pid,args | grep -E 'd3b_audit' | grep -v grep > "$OUT/audit_processes.txt" || true

# Capture-tree seal (written by the caller after this script returns).
echo "capture complete"
