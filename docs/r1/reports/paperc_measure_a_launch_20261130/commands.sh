#!/bin/sh
# Exact commands for compute/20261130-10 — Paper C measurement (a) launch.
# Read-only checks precede the signed-note launch. Nothing here changes a pin.
set -eu

BASE=/ceph/dwong/paperc_measure_a_20261130
PAPER=$BASE/paper
PUB=$BASE/published
PLAN=$BASE/plan.json
RUNTIME=$BASE/runtime.json
V=/ceph/dwong/r1_prepare_20261025/venv
H=/ceph/dwong/r1_prepare_20261025/r1_c3_sweep_ENGINEERING_ONLY_20261027_2YSBbw/autoresearch_harness
ATTEMPT=20261130T0925Z-a01
SCRATCH=/tmp/paperc_measure_a_${ATTEMPT}
OUT=/ceph/dwong/paperc_measure_a/${ATTEMPT}/out
SEAL=/ceph/srv/dwong/paperb/paperc_measure_a/${ATTEMPT}

# 1. Clean checkouts: published main at the launch commit, code at the signed pin.
git clone --branch main git@github.com:dowlingwong/Agent_paper_B.git "$PUB"
git -C "$PUB" fetch origin main
git -C "$PUB" checkout cf4ed93bd8f88d50734a1b7564c22ec45c8a9e47
git clone --branch main git@github.com:dowlingwong/Agent_paper_B.git "$PAPER"
git -C "$PAPER" checkout --detach 9f8edcc12a313fba89b58c31ead4b6b34982ff72
git -C "$PUB" show cf4ed93bd8f88d50734a1b7564c22ec45c8a9e47:docs/r1/reports/paperc_measure_a_runtime_20261130/RUNTIME.json > "$RUNTIME"
sha256sum "$RUNTIME"   # fdf2fbf33f68af9ddb8eda3af01bf62154168e2c7cf42f6a1ba4de3a4f0e624f

# 2. Reproduce the signed plan from the pinned code and published inputs.
cd "$PAPER"
PATH="$V/bin:$PATH" AR_HARNESS_ROOT="$H" PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=paperC/src \
  python3 -m paperc.incumbent_audits prepare --paper "$PUB" --out "$PLAN"
sha256sum "$PLAN"   # 3638543c5a3b9fdb83bee947625d6778e40d3387bedf741d12327bdb25ec74db

# 3. Bindings, input hashes, worker runtime, CPU/space, attempt paths (captures/).
git show "$PUB"/docs/r1/authorizations/paperc_measure_a_20261127.md | sha256sum   # f812aa61…
sha256sum "$PUB"/results/r1/pilot/C3_sweep_index_20261028T033315Z.json \
          "$PUB"/results/r1/evidence/C3_sweep_classification_20261028.json \
          "$PUB"/results/r1/noise/D28_REPAIR_20261027/summary.json \
          "$PUB"/paperC/seeds/registry_v1.json
git -C "$H" rev-parse HEAD                       # 6adf3859…
git -C "$H" status --porcelain --untracked-files=no

# 4. Launch detached (wrapper captures the host record, runs the note command, seals on exit).
mkdir -p "$(dirname "$OUT")"
tmux new-session -d -s paperc-measure-a-20261130 \
  "bash $BASE/run_measure_a.sh; echo NODE_EXIT=\$?; exec sleep 900"

# 5. After exit: verify the seal.
# cat "$SEAL/SEAL_STATUS.json"
# sha256sum -c "$SEAL/SHA256SUMS.txt"
# cat "$SEAL/out/summary.json"   (or STOP.json)
