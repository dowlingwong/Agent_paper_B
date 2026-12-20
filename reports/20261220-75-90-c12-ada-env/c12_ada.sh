#!/bin/bash
# C12 (compute/20261219-75 add. 90): read-only Ada environment check. No writes, no GPU context, no job.
set -u
B=/data1/zli538/paperbc_ada_20261219/b4f/runtime
L=$B/pbc-20261219-75-ada51-build/build/bin/llama-server
echo "== host"; hostname; date -u +%FT%TZ
echo "== login env LD_* (informational)"; env | grep -E '^LD_' || echo "(none)"
echo "== runtime dir"; ls -la "$B"
echo "== llama-server"; ls -la "$L"; sha256sum "$L"
echo "== readelf RPATH/RUNPATH"; readelf -d "$L" 2>/dev/null | grep -Ei 'rpath|runpath|needed' || echo "(readelf unavailable)"
echo "== ldd (env -u LD_LIBRARY_PATH -u LD_PRELOAD)"
env -u LD_LIBRARY_PATH -u LD_PRELOAD -u LD_AUDIT ldd "$L"; echo "ldd_rc=$?"
echo "== ldd not found count"; env -u LD_LIBRARY_PATH -u LD_PRELOAD -u LD_AUDIT ldd "$L" | grep -c 'not found'
echo "== python candidates under b4f/runtime"
find "$B" -maxdepth 4 -path '*/bin/python3*' \( -type f -o -type l \) 2>/dev/null | sort
for P in $(find "$B" -maxdepth 4 -path '*/bin/python3' \( -type f -o -type l \) 2>/dev/null | sort); do
  echo "== torch check: $P"
  env -u LD_LIBRARY_PATH -u LD_PRELOAD -u LD_AUDIT PYTORCH_NVML_BASED_CUDA_CHECK=1 timeout 180 "$P" -B -c 'import importlib.util as u, sys
s = u.find_spec("torch")
if s is None:
    print("torch: not installed"); sys.exit(0)
import torch
print("torch", torch.__version__, "cuda_build", torch.version.cuda, "file", torch.__file__)
print("cuda.is_available", torch.cuda.is_available())
print("cuda_initialized", torch.cuda.is_initialized())'
  echo "rc=$?"
done
echo "== done"; date -u +%FT%TZ
