#!/bin/bash
set -euo pipefail
[ "$#" -eq 5 ] || { echo "usage: $0 COPY_ROOT STAGING_DIR RUN_ROOT CODE_COMMIT OUT_DIR" >&2; exit 64; }
if [ "$(hostname -s)" != "deepthought" ]; then
  echo "STOP: finish_B.sh must run on deepthought, not $(hostname -s)" >&2
  exit 2
fi
B="$1"
S="$2"
A="$3"
EXPECT="$4"
OUT="$5"
PY=/home/dwong/anaconda3/bin/python3
mkdir -p "$OUT"
rm -rf "$B/src" "$B/data_cache_20261127T134927Z"
cp -a "$S/src" "$B/src"
cp -a "$S/data_cache_20261127T134927Z" "$B/data_cache_20261127T134927Z"
git -C "$B/src" checkout -- .
chmod 755 "$B/a4_job.py" "$B/a4_start_check.py" "$B/lease_runner.py" "$B/launch_wrapper.py" "$B"/scripts/*.sh "$B"/scripts/*.py
test "$(git -C "$B/src" rev-parse HEAD)" = "$EXPECT"
test -z "$(git -C "$B/src" status --porcelain --untracked-files=all)"
if [ -e "$A" ] || [ -L "$A" ]; then
  echo "STOP: $A already exists; refusing to replace it" >&2
  exit 2
fi
ln -s "$B" "$A"
readlink "$A"
"$PY" -B "$B/launch_wrapper.py" verify > "$OUT/wrapper_verify_b.json" 2> "$OUT/wrapper_verify_b.err"
sha256sum "$B/a4_job.py" "$B/launch_wrapper.py" "$B/pins-full.json" "$B/pins-first-pair.json" > "$OUT/b_sha256.txt"
echo B_PREP_DONE
