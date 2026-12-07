#!/usr/bin/env bash
# Export the 72 learning-cell JSONs (aggregate dev scores + metadata only) and build
# the sanitized readout.  Run on Ada after run/learning.status is DONE.
set -euo pipefail
R=/data1/zli538/paperb_p4_phase2_20261206
F=$R/out/trackp-p4-p2-a5-20261206-a
OUT=${1:-$R/learning-readout-20261207}
HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$OUT/cells"
n=0
while IFS= read -r c; do
  [ -f "$c/complete.json" ] && [ -f "$c/suites.json" ] || continue
  rel=${c#"$F"/full/}
  dest="$OUT/cells/$(dirname "$rel")/attempt-01"
  mkdir -p "$dest"
  cp -p "$c/complete.json" "$c/suites.json" "$dest/"
  n=$((n+1))
done < <(find "$F" -type d -name 'attempt-*' | grep -- '-n[0-9]' | LC_ALL=C sort)
( cd "$OUT" && find cells -type f | LC_ALL=C sort | xargs sha256sum > CELLS.sha256 )
echo "cells $n"
python3 "$HERE/build_readout.py" "$OUT/cells" --out-dir "$OUT"
