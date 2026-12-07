#!/bin/sh
# Reconstruct the standard two-space `sha256sum` format from the raw first-pass
# bytes in SEAL_MANIFEST.flat, and verify the result against the published hash.
#
# The first pipeline wrote "<64-hex><path>" because its `sed` stripped the two-space
# separator.  This script inserts the separator back; it does not change any hash and
# does not re-read the sealed tree.
set -eu
cd "$(dirname "$0")"
expected=e702c1a296452ce2f53c2f78a34dd85bbe7b4999a371642c886ef78291a565a3
sed -E 's/^([0-9a-f]{64})(.*)$/\1  \2/' SEAL_MANIFEST.flat > SEAL_MANIFEST.sha256.repaired
got=$(sha256sum SEAL_MANIFEST.sha256.repaired | cut -d' ' -f1)
if [ "$got" != "$expected" ]; then
  echo "REPAIR FAIL: got $got expected $expected" >&2
  exit 1
fi
mv SEAL_MANIFEST.sha256.repaired SEAL_MANIFEST.sha256
printf '%s  %s\n' "$got" SEAL_MANIFEST.sha256 > SEAL_MANIFEST.sha256.sha256
echo "PASS $got"
