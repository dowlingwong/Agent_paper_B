#!/usr/bin/env bash
set -euo pipefail
echo "probe start $(date -u +%FT%TZ) host=$(hostname -f) user=$(id -un) label=${1:-}"
echo "CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-unset} NVIDIA_VISIBLE_DEVICES=${NVIDIA_VISIBLE_DEVICES:-unset}"
nvidia-smi -L
nvidia-smi --query-gpu=index,uuid,name,compute_cap,driver_version,memory.total,memory.free --format=csv,noheader
echo "=== compute apps"
nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader || true
echo "=== torch"
python3 - <<'PY'
import json, torch
print(json.dumps({"torch": torch.__version__, "cuda_available": torch.cuda.is_available(),
                  "device_count": torch.cuda.device_count(),
                  "device_name": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
                  "capability": list(torch.cuda.get_device_capability(0)) if torch.cuda.is_available() else None},
                 sort_keys=True))
PY
echo "probe end $(date -u +%FT%TZ)"
