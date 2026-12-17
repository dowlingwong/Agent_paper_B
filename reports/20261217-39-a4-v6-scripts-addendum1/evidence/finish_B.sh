#!/bin/bash
set -euo pipefail
# Host guard first: this script deletes/replaces files under the two §4A roots.
if [ "$(hostname -s)" != "deepthought" ]; then
  echo "STOP: finish_B.sh must run on deepthought, not $(hostname -s)" >&2
  exit 2
fi
B=/work/dwong/pbc-20261216-19-a4/campaign-copy
S=/dev/shm/pbc-20261217-30-staging-local
A=/var/tmp/pbc-20261217-30-a4
PY=/home/dwong/anaconda3/bin/python3
rm -rf "$B/src" "$B/data_cache_20261127T134927Z"
cp -a "$S/src" "$B/src"
cp -a "$S/data_cache_20261127T134927Z" "$B/data_cache_20261127T134927Z"
git -C "$B/src" checkout -- .
chmod 755 "$B/a4_job.py" "$B/a4_start_check.py" "$B/lease_runner.py" "$B/launch_wrapper.py" "$B"/scripts/*.sh "$B"/scripts/*.py
test "$(git -C "$B/src" rev-parse HEAD)" = 3c7628f38f496c9a232c00dc7ded72be15a2a25e
test -z "$(git -C "$B/src" status --porcelain --untracked-files=all)"
if [ -e "$A" ] || [ -L "$A" ]; then
  echo "STOP: $A already exists; refusing to replace it" >&2
  exit 2
fi
ln -s "$B" "$A"
readlink "$A"
"$PY" -B "$B/launch_wrapper.py" verify > /tmp/pbc-20261217-30-local-deploy/wrapper_verify_b.json 2> /tmp/pbc-20261217-30-local-deploy/wrapper_verify_b.err
sha256sum "$B/a4_job.py" "$B/launch_wrapper.py" "$B/pins-full.json" "$B/pins-first-pair.json" > /tmp/pbc-20261217-30-local-deploy/b_sha256.txt
echo B_PREP_DONE
