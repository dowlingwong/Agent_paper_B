#!/usr/bin/env bash
# Verify the relaunch record after the MINOR-B PREP.md erratum.
# The launch-time MANIFEST.sha256 must match every file except ./PREP.md, whose launch bytes
# are intentionally superseded; MANIFEST.post-erratum.sha256 must match all of its entries.
set -euo pipefail
cd "$(dirname "$0")"

out=$(sha256sum -c MANIFEST.sha256 2>&1) && {
  echo "UNEXPECTED: the launch manifest fully passes; the documented PREP.md erratum was expected" >&2
  exit 1
}
bad=$(printf '%s\n' "$out" | grep -E ': FAILED$' | grep -v '^\./PREP.md: FAILED$' || true)
if [ -n "$bad" ]; then
  printf '%s\n' "$bad" >&2
  echo "FAIL: a file other than ./PREP.md differs from the launch manifest" >&2
  exit 1
fi
printf '%s\n' "$out" | grep -q '^\./PREP.md: FAILED$' || {
  echo "FAIL: the expected launch-time PREP.md mismatch was not reported" >&2
  exit 1
}
sha256sum -c MANIFEST.post-erratum.sha256
echo "PASS: launch manifest matches except the documented PREP.md erratum; post-erratum manifest 1/1"
