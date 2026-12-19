#!/bin/bash
set -euo pipefail
BASE=/work/dwong/pbc-75-rehearsal-r4-20261219T0450Z
MODE="$1"   # normal or fault
RUN="$BASE/run-$MODE"
SRC=$BASE/rehearsal_assets
JOB=$BASE
QWEN=/work/dwong/paperb/work/trackp-p4-cluster-20261125/T4_stage_kev-4b/models/qwen3.5-4b-base
GEMMA=/ceph/dwong/paperc_a03_20261202/models/google_gemma-4-31B-it-Q4_K_M.gguf
rm -rf "$RUN"
mkdir -p "$RUN"
cp "$JOB/replay75.py" "$RUN/replay75.py"
cp "$SRC/stub_sidecar.py" "$RUN/sidecar_qual.py"
cp "$JOB/replay_fixture.json" "$RUN/replay_fixture.json"
cp "$JOB/replay75.sh" "$RUN/replay75.sh"
cp "$JOB/replay75.jdl" "$RUN/replay75.jdl"
chmod +x "$RUN/replay75.sh" "$RUN/sidecar_qual.py"
cp /tmp/pbc-75-check-WePzKD/bundle-v3/support.tar "$RUN/support.tar"
ln "$QWEN/model.safetensors-00001-of-00002.safetensors" "$RUN/model.safetensors-00001-of-00002.safetensors"
ln "$QWEN/model.safetensors-00002-of-00002.safetensors" "$RUN/model.safetensors-00002-of-00002.safetensors"
touch "$RUN/google_gemma-4-31B-it-Q4_K_M.gguf"
( cd "$RUN" && sha256sum replay75.py sidecar_qual.py replay_fixture.json replay75.sh > checks.sha256 && sha256sum replay75.py sidecar_qual.py replay_fixture.json replay75.sh replay75.jdl > files.sha256 )
NOW=$(date +%s)
sed -e "s/REPLACE_JOBSTARTDATE/$NOW/g" -e "s/REPLACE_QDATE/$NOW/g" "$SRC/job.ad" > "$RUN/job.ad"
cp "$SRC/machine.ad" "$RUN/machine.ad"
cat > "$RUN/env.sh" <<ENV
export _CONDOR_JOB_AD=$RUN/job.ad
export _CONDOR_MACHINE_AD=$RUN/machine.ad
export PBC_ASSIGNED=GPU-11111111-2222-3333-4444-555555555555
export _CONDOR_AssignedGPUs=GPU-11111111-2222-3333-4444-555555555555
export CUDA_VISIBLE_DEVICES=GPU-11111111-2222-3333-4444-555555555555
export PBC_REHEARSAL_GPU_UUID=GPU-11111111-2222-3333-4444-555555555555
export LD_LIBRARY_PATH=$BASE/harness
export PATH=$SRC/bin:\$PATH
ENV
if [ "$MODE" = fault ]; then echo "export PBC_REHEARSAL_FAULT_ONCE=$RUN/fault_injected.marker" >> "$RUN/env.sh"; fi
cat > "$RUN/run.sh" <<RSH
#!/bin/bash
set -euo pipefail
source "$RUN/env.sh"
unshare -r -m bash -c '
  set -euo pipefail
  mount --bind "$SRC/opt" /opt
  mount --bind "$GEMMA" "$RUN/google_gemma-4-31B-it-Q4_K_M.gguf"
  mount -o remount,bind,ro "$RUN/google_gemma-4-31B-it-Q4_K_M.gguf"
  cd "$RUN"
  exec bash replay75.sh
'
RSH
chmod +x "$RUN/run.sh"
echo "prepared $RUN"
