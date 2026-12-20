set -eu
umask 077
B=/data1/zli538/paperbc_ada_20261219/b4f
SHA=acf19556caab6169bfd7bbd54011280fea22ec44eea798c341c832ee08b3114c
CODE=$B/proof-code/${SHA:0:16}
PYW=$B/runtime/venv-9bb4168/bin/python
VENV=$B/runtime/trackp-gpu-50238e5a
S2A=53354e84b613821a57a361841adcff4e5d0aaa7845e66d9eb5fa3bf7e2cdc0da
base=$PWD
export CUDA_VISIBLE_DEVICES="" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1
date -u +%FT%TZ > started
sha256sum --quiet -c manifest
# 1. store the code archive once, read-only, keyed by its digest (owner canon f9c235462)
echo "$SHA  code.tgz" | sha256sum --quiet -c -
test ! -e "$CODE"
if tar tzf code.tgz | grep -E '(^/|(^|/)\.\.(/|$))'; then echo "unsafe member"; exit 4; fi
mkdir -p "$B/proof-code"
mkdir "$CODE.tmp"
tar xzf code.tgz -C "$CODE.tmp" --no-same-owner
(cd "$CODE.tmp" && sha256sum --quiet -c "$base/code.manifest")
cp code.manifest code.json "$CODE.tmp/"
chmod -R a-w "$CODE.tmp"
mv "$CODE.tmp" "$CODE"
find "$CODE" -type l | wc -l > code_links.txt
(cd "$CODE" && sha256sum --quiet -c code.manifest) && echo "code store ok $CODE" > code_store.txt
# 2. imports (wrapper runtime) and torch CPU import (hold runtime), no GPU context
env -u LD_LIBRARY_PATH -u LD_PRELOAD "$PYW" -B check_imports.py "$CODE" > imports.json
env -u LD_LIBRARY_PATH -u LD_PRELOAD "$VENV/bin/python" -B -c 'import sys, torch; print(sys.version.split()[0], torch.__version__, torch.version.cuda)' > torch_cpu.txt 2>&1
# 3. production lane roots (read-only view)
{ ls -la "$B/lanes" "$B/leases"; ls -la "$B/lane-markers" 2>&1 || true; ls -la "$B/proofs" 2>&1 || true; } > lane_roots.txt
# 4. render the eight templates (CPU only; no card, lease or GPU)
mkdir out
n=0
for row in "control_120 in_job t95" "control_120 external t95" "short_364 in_job t339" "short_364 external t339" \
           "short_526 in_job t501" "short_526 external t501" "row_30604 in_job t30579" "row_30604 external t30579"; do
  set -- $row
  n=$((n + 1))
  tag=$(printf 'proof-%02d-%s-%s' "$n" "$3" "$(echo "$2" | tr -d _)")
  env -u LD_LIBRARY_PATH -u LD_PRELOAD "$PYW" -B "$CODE/tools/b4f_proof_launch.py" render --proof "$n" --span "$1" \
    --alone "$2" --lane-id "$tag" --unit-id "$tag" --proof-root "$B/proofs/$tag" --code-root "$CODE" \
    --wrapper-python "$PYW" --venv "$VENV" --expect-site-sha256 "$S2A" --out "out/$tag.json" > "out/$tag.sha"
  echo "$tag $(cat "out/$tag.sha")" >> out/templates.txt
done
(cd out && sha256sum -- *.json) > out/SHA256SUMS
date -u +%FT%TZ > finished
