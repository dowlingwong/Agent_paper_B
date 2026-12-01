#!/bin/bash
# Paper C measurement (b) — infrastructure re-attempt after the 2026-12-01T04:23:40Z lost forward.
# Signed note: docs/r1/authorizations/paperc_measure_b_20261127.md (sha256 e4a3e2b6...); spec 355758cc....
# The failed root's out/scratch leaves and seal are preserved under _infra/20261201T0423Z/.
# The canonical seal name is kept for roots that have no prior seal; root 1 uses a .reattempt- suffix.
set -euo pipefail

B=/ceph/dwong/paperc_measure_b_20261201
PAPER="$B/paper"
SPEC="$B/SIGNED_SPEC.json"
HARNESS=/work/dwong/paperb/src/autoresearch_harness
PY=/ceph/dwong/r1_prepare_20261025/venv/bin/python3
LOCK=/tmp/paperc_measure_b.roots.lock
ATTEMPT=20261130T1235Z-a02
SUFFIX=.reattempt-20261201T0423Z
OUTROOT=/ceph/dwong/paperc_measure_b/$ATTEMPT/out
SCRATCHROOT=/tmp/paperc_measure_b_$ATTEMPT
SEALROOT=/ceph/srv/dwong/paperb/paperc_measure_b/$ATTEMPT
PAPER_PIN=9f8edcc12a313fba89b58c31ead4b6b34982ff72
HARNESS_PIN=a3fedbbd44309b3fdf99d853ad841b9ec2c299e2
SPEC_SHA=355758cc57de8fa7f353caa2302a8f977a43c39ebaed7890600cf1fc112a490f
CPUSET=0-15

export PATH="/ceph/dwong/r1_prepare_20261025/venv/bin:$PATH"
export AR_HARNESS_ROOT="$HARNESS"
export LLAMACPP_BASE_URL=http://127.0.0.1:18095/v1
export PYTHONPATH="$PAPER/paperC/src"
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1

test "$(command -v python3)" = "$PY" || { echo "STOP: python3 is not the signed venv"; exit 3; }
test "$(sha256sum "$SPEC" | cut -d' ' -f1)" = "$SPEC_SHA" || { echo "STOP: spec digest mismatch"; exit 3; }
test "$(git -C "$PAPER" rev-parse HEAD)" = "$PAPER_PIN" || { echo "STOP: paper pin mismatch"; exit 3; }
test -z "$(git -C "$PAPER" status --porcelain)" || { echo "STOP: paper checkout is dirty"; exit 3; }
test "$(git -C "$HARNESS" rev-parse HEAD)" = "$HARNESS_PIN" || { echo "STOP: harness pin mismatch"; exit 3; }
test -z "$(git -C "$HARNESS" status --porcelain --untracked-files=no)" || { echo "STOP: harness checkout is dirty"; exit 3; }
curl -sS -m 5 "$LLAMACPP_BASE_URL/models" >/dev/null || { echo "STOP: forward endpoint unreachable"; exit 6; }

mkdir -p "$OUTROOT" "$SCRATCHROOT" "$SEALROOT"
exec 9>"$LOCK"
flock -n 9 || { echo "STOP: roster lock $LOCK is held"; exit 4; }

cd "$PAPER"
echo "REATTEMPT_START utc=$(date -u +%FT%TZ) attempt=$ATTEMPT cause=lost_forward base_url=$LLAMACPP_BASE_URL cpuset=$CPUSET"
echo "ROSTER_START utc=$(date -u +%FT%TZ) paper=$(git rev-parse HEAD) spec=$(sha256sum "$SPEC" | cut -d' ' -f1) harness=$(git -C "$HARNESS" rev-parse HEAD) base_url=$LLAMACPP_BASE_URL cpuset=$CPUSET"

seal_root() {
  local node=$1 seed=$2
  local slug="${node}__s${seed}"
  local name="$slug"
  [ -e "$SEALROOT/$slug.tar" ] && name="${slug}${SUFFIX}"
  tar -C "$OUTROOT" -cf "$SEALROOT/${name}.tar" "$slug"
  sha256sum "$SEALROOT/${name}.tar" >> "$SEALROOT/SHA256SUMS.txt"
  if [ -s "$OUTROOT/$slug/STOP.json" ]; then
    cp "$OUTROOT/$slug/STOP.json" "$SEALROOT/${name}.STOP.json"
    sha256sum "$SEALROOT/${name}.STOP.json" >> "$SEALROOT/SHA256SUMS.txt"
  fi
}

ROOTS=(
  digits_mlp:62000 digits_mlp:62001 digits_mlp:62002 digits_mlp:62003 digits_mlp:62004 digits_mlp:62005
  tabular_mlp:62006 tabular_mlp:62007 tabular_mlp:62008 tabular_mlp:62009 tabular_mlp:62010 tabular_mlp:62011
)

for pair in "${ROOTS[@]}"; do
  node=${pair%%:*}
  seed=${pair##*:}
  out="$OUTROOT/${node}__s${seed}"
  scratch="$SCRATCHROOT/${node}__s${seed}"
  git fetch -q origin
  test "$(git rev-parse HEAD)" = "$PAPER_PIN" || { echo "STOP: paper pin moved"; exit 3; }
  git merge-base --is-ancestor HEAD origin/main || { echo "STOP: paper pin is not an ancestor of published main"; exit 3; }
  if [ -e "$out" ] || [ -e "$scratch" ]; then
    echo "STOP: existing path out=$out scratch=$scratch"
    exit 5
  fi
  echo "ROOT_START node=$node seed=$seed utc=$(date -u +%FT%TZ)"
  set +e
  taskset -c "$CPUSET" "$PY" -m paperc.guarded_first_accept \
    --paper "$PAPER" --spec "$SPEC" --node "$node" --seed "$seed" \
    --out "$out" --scratch "$scratch"
  rc=$?
  set -e
  echo "ROOT_DONE node=$node seed=$seed rc=$rc utc=$(date -u +%FT%TZ)"
  if [ -d "$out" ]; then
    seal_root "$node" "$seed" || echo "SEAL_FAILED node=$node seed=$seed"
  fi
  if [ "$rc" -ne 0 ]; then
    echo "ROSTER_ABORT node=$node seed=$seed rc=$rc utc=$(date -u +%FT%TZ)"
    exit "$rc"
  fi
done

echo "ROSTER_DONE utc=$(date -u +%FT%TZ)"
