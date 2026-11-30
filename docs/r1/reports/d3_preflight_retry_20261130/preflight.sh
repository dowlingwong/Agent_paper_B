#!/usr/bin/env bash
# D.3 HTCondor single-card preflight (compute/20261130-02), ENGINEERING_ONLY.
# Verifies the assigned single GPU inside the pinned container, the transferred
# input hashes, and the env3 torch/CUDA stack. It reads no sealed data.
set -euo pipefail
umask 077
mkdir -p handback
trap 'rc=$?; printf "%s\n" "$rc" > handback/exit_status.txt; exit "$rc"' EXIT
exec > >(tee handback/preflight.log) 2>&1
export GIT_TERMINAL_PROMPT=0 PYTHONDONTWRITEBYTECODE=1
EXPECTED_NAME="${2:-NVIDIA_A100-PCIE-40GB}"
EXPECTED_NAME="${EXPECTED_NAME/_/ }"
EXPECTED_CAP="${3:-8.0}"
HOST=$(hostname 2>/dev/null || echo unknown)
echo "D.3 HTCondor preflight start $(date -u +%FT%TZ) host=$HOST user=$(id -un) expected_gpu=$EXPECTED_NAME cap=$EXPECTED_CAP"
echo "=== os ==="
cat /etc/os-release
echo "=== image identity ==="
sha256sum /opt/r1/VERSIONS.txt | tee handback/VERSIONS.sha256
cat /opt/r1/VERSIONS.txt | tee handback/VERSIONS.txt
echo "=== job ad request/identity ==="
echo "condor_job_ad=${_CONDOR_JOB_AD:-<unset>}"
if [ -n "${_CONDOR_JOB_AD:-}" ] && [ -f "$_CONDOR_JOB_AD" ]; then
  grep -Ei '^(RequestGPUs|RequestCpus|RequestMemory|RequestDisk|RequestWalltime|Machine|AssignedGPUs|CUDA_VISIBLE_DEVICES|NVIDIA_VISIBLE_DEVICES) *=' "$_CONDOR_JOB_AD" | tee handback/job-ad.txt || true
  ASSIGNED=$(grep -Ei '^AssignedGPUs *=' "$_CONDOR_JOB_AD" | head -1 | sed -E 's/^[^=]*= *"?([^"]*)"?.*/\1/' || true)
else
  echo "WARNING: _CONDOR_JOB_AD is unset or unreadable; relying on the container-visible GPU" >&2
  ASSIGNED=""
fi
GPU_UUID="${CUDA_VISIBLE_DEVICES:-$ASSIGNED}"
GPU_UUID="${GPU_UUID%%,*}"
echo "assigned_gpu_from_ad=${ASSIGNED:-<none>} cuda_visible_devices=${CUDA_VISIBLE_DEVICES:-<unset>} nvidia_visible_devices=${NVIDIA_VISIBLE_DEVICES:-<unset>} selected_gpu=${GPU_UUID:-<none>}"
if [ -z "$GPU_UUID" ]; then
  mapfile -t VISIBLE_GPUS < <(nvidia-smi --query-gpu=uuid --format=csv,noheader 2>/dev/null | tr -d ' ')
  echo "visible_gpu_uuids=${VISIBLE_GPUS[*]:-<none>}"
  if [ "${#VISIBLE_GPUS[@]}" -eq 1 ]; then
    GPU_UUID="${VISIBLE_GPUS[0]}"
    echo "using the sole visible GPU $GPU_UUID"
  fi
fi
[ -n "$GPU_UUID" ] || { echo "STOP: no assigned GPU UUID and not exactly one visible GPU"; exit 2; }
echo "=== gpu (assigned card only) ==="
nvidia-smi -L
nvidia-smi -i "$GPU_UUID" --query-gpu=index,uuid,name,compute_cap,driver_version,memory.total,memory.free --format=csv,noheader | tee handback/gpu.csv
gpu_count=$(nvidia-smi -i "$GPU_UUID" --query-gpu=uuid --format=csv,noheader | wc -l | tr -d ' ')
echo "assigned_gpu_count=$gpu_count"
[ "$gpu_count" -eq 1 ] || { echo "STOP: expected exactly one assigned GPU, got $gpu_count"; exit 2; }
gpu_name=$(nvidia-smi -i "$GPU_UUID" --query-gpu=name --format=csv,noheader | head -1 | xargs)
gpu_cap=$(nvidia-smi -i "$GPU_UUID" --query-gpu=compute_cap --format=csv,noheader | head -1 | xargs)
[ "$gpu_name" = "$EXPECTED_NAME" ] || { echo "STOP: assigned GPU is $gpu_name, not $EXPECTED_NAME"; exit 2; }
[ "$gpu_cap" = "$EXPECTED_CAP" ] || { echo "STOP: compute capability $gpu_cap != $EXPECTED_CAP"; exit 2; }
echo "=== inputs (transferred; hashes checked in-container) ==="
sha256sum -c PREFLIGHT_INPUTS.sha256 | tee handback/input-hashes.txt
echo "=== env3 torch / CUDA ==="
PY=/opt/r1/envs/trackp/bin/python
EXPECTED_NAME="$EXPECTED_NAME" EXPECTED_CAP="$EXPECTED_CAP" "$PY" - <<'PY' | tee handback/torch.txt
import json, os, torch
out = {
    "torch": torch.__version__,
    "cuda_available": torch.cuda.is_available(),
    "device_count": torch.cuda.device_count(),
    "device_name": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
    "capability": list(torch.cuda.get_device_capability(0)) if torch.cuda.is_available() else None,
    "cudnn": torch.backends.cudnn.version() if torch.backends.cudnn.is_available() else None,
}
print(json.dumps(out, indent=1, sort_keys=True))
assert out["cuda_available"] and out["device_count"] == 1
assert out["device_name"] == os.environ["EXPECTED_NAME"], out["device_name"]
assert ".".join(str(x) for x in out["capability"]) == os.environ["EXPECTED_CAP"], out["capability"]
PY
echo "D.3 HTCondor preflight end $(date -u +%FT%TZ)"
