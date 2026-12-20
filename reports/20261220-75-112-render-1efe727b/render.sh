set -eu
umask 077
# r175 (compute/20261219-75 add. 112): CPU only. Store the 1efe727b8 proof code archive read-only once (owner canon
# f9c235462), import checks, render the six short-proof templates 1b-6b. No card, lease, lane, marker or GPU.
B=/data1/zli538/paperbc_ada_20261219/b4f
SHA=4f163556f3cd6c9b06893f34f3d67a9c786253eadc582ee68a7db418c1001603
CODE=$B/proof-code/${SHA:0:16}
PYW=$B/runtime/venv-9bb4168/bin/python
VENV=$B/runtime/trackp-gpu-50238e5a
S2A=53354e84b613821a57a361841adcff4e5d0aaa7845e66d9eb5fa3bf7e2cdc0da
base=$PWD
export CUDA_VISIBLE_DEVICES="" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1
date -u +%FT%TZ > started
sha256sum --quiet -c manifest
# 0. real roots before (read-only view)
{ ls -la "$B/lanes" "$B/leases"; ls -la "$B/lane-markers" 2>&1 || true; ls -la "$B/proofs" 2>&1 || true;
  ls -la "$B/proof-code" 2>&1 || true; } > roots_before.txt
# 1. code store, keyed by the archive digest; never overwritten
echo "$SHA  code.tgz" | sha256sum --quiet -c -
if [ -e "$CODE" ]; then
  echo "code store existed $CODE" > code_store.txt
else
  if tar tzf code.tgz | grep -E '(^/|(^|/)\.\.(/|$))'; then echo "unsafe member"; exit 4; fi
  mkdir -p "$B/proof-code"
  mkdir "$CODE.tmp"
  tar xzf code.tgz -C "$CODE.tmp" --no-same-owner
  (cd "$CODE.tmp" && sha256sum --quiet -c "$base/code.manifest")
  cp code.manifest code.json "$CODE.tmp/"
  chmod -R a-w "$CODE.tmp"
  mv "$CODE.tmp" "$CODE"
  echo "code store created $CODE" > code_store.txt
fi
cmp code.manifest "$CODE/code.manifest"
(cd "$CODE" && sha256sum --quiet -c code.manifest) && echo "code store verified $CODE" >> code_store.txt
find "$CODE" -type l | wc -l > code_links.txt
find "$CODE" -perm /222 | wc -l > code_writable.txt
# 2. imports (wrapper runtime) and torch CPU import (hold runtime), no GPU context
env -u LD_LIBRARY_PATH -u LD_PRELOAD "$PYW" -B check_imports.py "$CODE" > imports.json
env -u LD_LIBRARY_PATH -u LD_PRELOAD "$VENV/bin/python" -B -c 'import sys, torch; print(sys.version.split()[0], torch.__version__, torch.version.cuda)' > torch_cpu.txt 2>&1
# 3. render the six short-proof templates 1b-6b (new tags; old proof roots stay as evidence)
mkdir out
n=0
for row in "control_120 in_job t95" "control_120 external t95" "short_364 in_job t339" "short_364 external t339" \
           "short_526 in_job t501" "short_526 external t501"; do
  set -- $row
  n=$((n + 1))
  tag=$(printf 'proof-%02db-%s-%s' "$n" "$3" "$(echo "$2" | tr -d _)")
  if ls -1A "$B/lanes" | grep -F -- "$tag" >/dev/null; then echo "lanes entry matches $tag"; exit 5; fi
  env -u LD_LIBRARY_PATH -u LD_PRELOAD "$PYW" -B "$CODE/tools/b4f_proof_launch.py" render --proof "$n" --span "$1" \
    --alone "$2" --lane-id "$tag" --unit-id "$tag" --proof-root "$B/proofs/$tag" --code-root "$CODE" \
    --wrapper-python "$PYW" --venv "$VENV" --expect-site-sha256 "$S2A" --out "out/$tag.json" > "out/$tag.sha"
  echo "$tag $(cat "out/$tag.sha")" >> out/templates.txt
done
(cd out && sha256sum -- *.json) > out/SHA256SUMS
# 4. real roots after (must equal before except proof-code)
{ ls -la "$B/lanes" "$B/leases"; ls -la "$B/lane-markers" 2>&1 || true; ls -la "$B/proofs" 2>&1 || true;
  ls -la "$B/proof-code" 2>&1 || true; } > roots_after.txt
date -u +%FT%TZ > finished
