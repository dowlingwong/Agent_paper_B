#!/bin/bash
# compute -75 add. 81 R6.3 Ada CPU job (tmux pbc-20261220-75-r81-openml-fetch).
# Fresh OpenML fetch (pinned harness 9bb4168 _load_frame) into a private staging dir, verify against the
# published cache_MANIFEST.json (main 83fabec22); only on PASS create the runtime harness root
# b4f/runtime/harness-9bb4168 (clean clone of 9bb4168 from the shipped bundle) and place the verified
# bytes there as declared paths, then self-check. No GPU, no §4A host/cache/ledger, no lease or lane.
set -u
R=/data1/zli538/paperbc_ada_20261219
RUN=$R/b4f/pbc-20261220-75-r81-openml-fetch
IN=$RUN/in
HR=$R/b4f/runtime/harness-9bb4168
PY=$R/b4f/runtime/venv-9bb4168/bin/python
PIN=9bb416805175149eb87b71f28d77530572aa4bce
export TZ=UTC PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=
unset PYTHONPYCACHEPREFIX PYTHONPATH PYTHONHOME
cd "$RUN" || exit 1
ev() { printf '{"t":"%s","step":"%s","rc":%s}\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$1" "$2" >> "$RUN/events.jsonl"; }
fin() {
  echo "$1" > "$RUN/status"
  ev end 0
  find . -type f ! -name outputs.sha256 -print0 | sort -z | xargs -0 sha256sum > "$RUN/outputs.sha256"
  exit 0
}
ev start 0
(cd "$IN" && sha256sum -c inputs.sha256) > "$RUN/inputs_check.txt" 2>&1; rc=$?; ev inputs $rc
[ $rc = 0 ] || fin FAIL_INPUTS
{ hostname; date -u; "$PY" -I -B -c 'import sys; print(sys.version)'; git --version; } > "$RUN/env.txt" 2>&1
mkdir "$RUN/staging" && tar -xf "$IN/nodes.tar" -C "$RUN/staging"; rc=$?; ev stage $rc
[ $rc = 0 ] || fin FAIL_STAGE
"$PY" -I -B "$IN/r81_fetch.py" "$RUN/staging/nodes" "$RUN/fetch.json" > "$RUN/fetch.log" 2>&1; rc=$?; ev fetch $rc
[ $rc = 0 ] || fin FAIL_FETCH
"$PY" -I -B "$IN/r81_verify.py" "$RUN/staging/nodes" "$IN/cache_MANIFEST.json" "$RUN/verify.json" > "$RUN/verify.log" 2>&1; rc=$?; ev verify $rc
[ $rc = 3 ] && fin STOP_MISMATCH
[ $rc = 0 ] || fin FAIL_VERIFY
if [ -e "$HR" ]; then ev harness_exists 1; fin FAIL_HARNESS_EXISTS; fi
git clone --quiet --no-checkout "$IN/harness-9bb4168.bundle" "$HR" > "$RUN/clone.log" 2>&1 \
  && git -C "$HR" -c advice.detachedHead=false checkout --quiet --detach "$PIN" >> "$RUN/clone.log" 2>&1; rc=$?; ev harness $rc
[ $rc = 0 ] || fin FAIL_HARNESS
"$PY" -I -B "$IN/r81_place.py" "$RUN/staging" "$HR" "$RUN/verify.json" "$RUN/place.json" > "$RUN/place.log" 2>&1; rc=$?; ev place $rc
[ $rc = 0 ] || fin FAIL_PLACE
fin PASS
