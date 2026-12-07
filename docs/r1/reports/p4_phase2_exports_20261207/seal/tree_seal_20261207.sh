#!/usr/bin/env bash
# Tree-level seal manifest for the P.4 phase-2 grid artifact tree (compute/20261207-06).
# Read-only over the artifact tree; writes only under $OUT.
set -euo pipefail
R=/data1/zli538/paperb_p4_phase2_20261206
F=$R/out/trackp-p4-p2-a5-20261206-a
OUT=${1:-$R/seal-20261207}
mkdir -p "$OUT"
cd "$R"
T0=$(date -u +%Y-%m-%dT%H:%M:%SZ)
START=$(date +%s)

# 403 = 396 sealed grid cells (389 attempt-01 + 7 attempt-02) + the 7 preserved STOP-era
# attempt-01 trees.  Learning-curve cells carry "-n<rows>" and are sealed separately.
find "$F" -type d -name 'attempt-*' | grep -v -- '-n[0-9]' | LC_ALL=C sort > "$OUT/grid_attempt_dirs.txt"

{
  find "$F" -type f -path '*/attempt-*/*' | grep -v -- '-n[0-9]'
  find "$F" -maxdepth 2 -type f -name 'selection.json'
  find "$R/run" -maxdepth 1 -type f -name 'build-*.json'
} | LC_ALL=C sort > "$OUT/files.txt"

# counts and bytes
printf '%s\n' "grid_attempt_dirs $(wc -l < "$OUT/grid_attempt_dirs.txt")" > "$OUT/counts.txt"
printf '%s\n' "grid_complete_json $(find "$F" -type f -path '*/attempt-*/complete.json' | grep -v -- '-n[0-9]' | wc -l)" >> "$OUT/counts.txt"
printf '%s\n' "preserved_without_complete $(find "$F" -type d -name 'attempt-*' | grep -v -- '-n[0-9]' | while read -r d; do [ -f "$d/complete.json" ] || echo "$d"; done | wc -l)" >> "$OUT/counts.txt"
printf '%s\n' "calibrated_complete $(find "$F" -type f -path '*/calibrated/complete.json' | wc -l)" >> "$OUT/counts.txt"
printf '%s\n' "selection_json $(find "$F" -maxdepth 2 -type f -name 'selection.json' | wc -l)" >> "$OUT/counts.txt"
printf '%s\n' "build_receipts $(find "$R/run" -maxdepth 1 -type f -name 'build-*.json' | wc -l)" >> "$OUT/counts.txt"
printf '%s\n' "learning_attempt_dirs_excluded $(find "$F" -type d -name 'attempt-*' | grep -c -- '-n[0-9]' || true)" >> "$OUT/counts.txt"
printf '%s\n' "files $(wc -l < "$OUT/files.txt")" >> "$OUT/counts.txt"
find "$F" -type f -path '*/attempt-*/*' | grep -v -- '-n[0-9]' | xargs -d '\n' stat -c %s | awk '{s+=$1} END {printf "grid_bytes %d\n", s}' >> "$OUT/counts.txt"
{ find "$F" -maxdepth 2 -type f -name 'selection.json'; find "$R/run" -maxdepth 1 -type f -name 'build-*.json'; } | xargs -d '\n' stat -c %s | awk '{s+=$1} END {printf "metadata_bytes %d\n", s}' >> "$OUT/counts.txt"

# hash every file, relative paths
nice -n 10 ionice -c2 -n7 xargs -d '\n' -P 4 -n 200 sha256sum < "$OUT/files.txt" \
  | sed "s#  $R/##" | LC_ALL=C sort -k2 > "$OUT/SEAL_MANIFEST.sha256"
sha256sum "$OUT/SEAL_MANIFEST.sha256" | awk '{print $1}' > "$OUT/SEAL_MANIFEST.sha256.sha256"
END=$(date +%s)
ELAPSED=$((END-START))
echo "$T0" > "$OUT/started_utc.txt"
date -u +%Y-%m-%dT%H:%M:%SZ > "$OUT/finished_utc.txt"
echo "$ELAPSED" > "$OUT/elapsed_seconds.txt"
sha256sum "$0" | awk '{print $1}' > "$OUT/seal_script.sha256"

python3 - "$OUT" "$T0" "$ELAPSED" <<'PY'
import json, sys, pathlib
out = pathlib.Path(sys.argv[1]); t0 = sys.argv[2]; elapsed = int(sys.argv[3])
counts = dict(line.split(None,1) for line in (out/'counts.txt').read_text().splitlines())
meta = {
  "task": "compute/20261207-06",
  "host": "ada_server (ucrtasl)",
  "user": "zli538",
  "run_root": "/data1/zli538/paperb_p4_phase2_20261206",
  "artifact_tree": "/data1/zli538/paperb_p4_phase2_20261206/out/trackp-p4-p2-a5-20261206-a",
  "scope": "all files under the 403 grid attempt dirs (396 sealed cells + 7 preserved STOP-era attempt-01 trees), the 10 selection.json, and the 20 run/build-*.json receipts",
  "excluded": "learning-curve cells (*-n<rows>) are sealed in the learning readout, not here; build data dirs and launch/assets trees are outside this seal",
  "started_utc": t0,
  "elapsed_seconds": elapsed,
  "counts": counts,
  "manifest_sha256": (out/'SEAL_MANIFEST.sha256.sha256').read_text().strip(),
  "manifest_entries": int(counts["files"]),
  "seal_script_sha256": (out/'seal_script.sha256').read_text().strip(),
  "relative_paths": True,
}
(out/'SEAL_META.json').write_text(json.dumps(meta, indent=2, sort_keys=True)+"\n")
print(json.dumps(meta, indent=2, sort_keys=True))
PY
echo DONE > "$OUT/status"
