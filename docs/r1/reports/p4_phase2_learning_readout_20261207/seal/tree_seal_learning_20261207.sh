#!/usr/bin/env bash
# Tree-level seal for the P.4 phase-2 learning-curve cells (compute/20261207-06 item 5).
# Read-only over the run tree; writes only under OUT.  Paths are relative to the output root
# and the manifest is directly checkable with `sha256sum -c` from that root.
set -euo pipefail
R=/data1/zli538/paperb_p4_phase2_20261206
F=$R/out/trackp-p4-p2-a5-20261206-a
OUT=${1:?usage: tree_seal_learning_20261207.sh OUT_DIR}
mkdir -p "$OUT"
START=$(date -u +%Y-%m-%dT%H:%M:%SZ)

find "$F/full" -type d -name '*-n[0-9]*' | LC_ALL=C sort > "$OUT/learning_attempt_dirs.txt"
n_dirs=$(wc -l < "$OUT/learning_attempt_dirs.txt")
[ "$n_dirs" -eq 72 ] || { echo "FATAL: expected 72 learning cell dirs, found $n_dirs" >&2; exit 1; }

: > "$OUT/files.txt"
while IFS= read -r d; do find "$d" -type f >> "$OUT/files.txt"; done < "$OUT/learning_attempt_dirs.txt"
LC_ALL=C sort -o "$OUT/files.txt" "$OUT/files.txt"
n_files=$(wc -l < "$OUT/files.txt")
bytes=$(xargs -d '\n' stat -c %s < "$OUT/files.txt" | awk '{s+=$1} END {print s+0}')
n_complete=$(grep -c '/complete\.json$' "$OUT/files.txt" || true)
n_suites=$(grep -c '/suites\.json$' "$OUT/files.txt" || true)

# `sha256sum` wants two spaces between digest and path; strip the absolute prefix only.
( cd "$F" && xargs -d '\n' -P 4 -n 100 sha256sum < "$OUT/files.txt" ) \
  | sed "s#$F/##" | LC_ALL=C sort -k2 > "$OUT/SEAL_MANIFEST.sha256"
sha256sum "$OUT/SEAL_MANIFEST.sha256" | awk '{print $1}' > "$OUT/SEAL_MANIFEST.sha256.sha256"

python3 - "$OUT" "$START" "$n_dirs" "$n_files" "$bytes" "$n_complete" "$n_suites" <<'PY'
import json, sys, pathlib, time
out = pathlib.Path(sys.argv[1])
meta = {
  "task": "compute/20261207-06",
  "record": "p4_phase2_learning_readout_20261207",
  "host": "ada_server (ucrtasl)",
  "user": "zli538",
  "run_root": "/data1/zli538/paperb_p4_phase2_20261206",
  "output_root": "out/trackp-p4-p2-a5-20261206-a",
  "scope": "all files under the 72 learning-curve attempt dirs (4 arms x 2 variants x 3 points x 3 seeds)",
  "cell_dirs": int(sys.argv[3]),
  "files": int(sys.argv[4]),
  "cell_bytes": int(sys.argv[5]),
  "complete_json": int(sys.argv[6]),
  "suites_json": int(sys.argv[7]),
  "started_utc": sys.argv[2],
  "finished_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
  "manifest_sha256": (out / "SEAL_MANIFEST.sha256.sha256").read_text().strip(),
  "method": "sha256sum over every file; paths relative to the output root; manifest written in standard sha256sum format",
}
(out / "SEAL_META.json").write_text(json.dumps(meta, indent=2, sort_keys=True) + "\n")
print(json.dumps(meta, indent=2, sort_keys=True))
PY
echo DONE > "$OUT/status"
