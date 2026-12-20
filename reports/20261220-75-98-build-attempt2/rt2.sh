#!/bin/bash
# compute -75 add. 98 items 1-2, build attempt 2 (attempt 1 r161: cu124 half failed downloading
# nvidia-cusparse-cu12 from pypi.nvidia.com, timeout; nothing installed). CPU only; no GPU, lease, weights or section-4A path.
#  1. reuse runtime/trackp-gpu-50238e5a only if it holds no installed distribution; reuse the private uv cache.
#     Probe pypi.nvidia.com once (recorded). cu124 half (15) from download.pytorch.org/whl/cu124 with a 300 s HTTP timeout.
#     If that fails: torch from the cu124 index only, and the 14 nvidia-*/triton entries from pypi.org/simple only --
#     the lock header's own install indexes; --require-hashes admits only the locked bytes.
#     Then the PyPI half (102). Then freeze/list/check and the S2a site-packages root digest.
#  2. attempted-import trace through `python -B -m r1.c3.serve --pin <stand-in kev pin> --torch` (dedicated cwd = r1 only).
#  3. S2a again; informational static grep. No C12 step (add. 98 rule 3).
set -u
umask 077
base=$PWD
R=/data1/zli538/paperbc_ada_20261219/b4f/runtime
V=$R/trackp-gpu-50238e5a
C=$R/uv-cache-50238e5a
PY312=/home/zli538/.local/share/uv/python/cpython-3.12.10-linux-x86_64-gnu/bin/python3.12
PY311=$R/cpu311/bin/python
UV=/home/zli538/.local/bin/uv
SP=$V/lib/python3.12/site-packages
export HOME=$base TMPDIR=$base/tmp UV_CACHE_DIR=$C UV_NO_CONFIG=1 UV_PYTHON_DOWNLOADS=never UV_HTTP_TIMEOUT=300
export PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
unset LD_LIBRARY_PATH LD_PRELOAD
ev() { echo "$(date -u +%FT%TZ) $*" >> events.log; }
fin() { ev "status $1"; echo "status $1" > status; exit 0; }
mkdir "$TMPDIR"
sha256sum --quiet -c manifest || fin fail_manifest
ev start
{ df -h /data1; "$PY312" -c 'import sys; print(sys.version)'; sha256sum "$PY312"; "$UV" --version; } > python.txt 2>&1
avail=$(df -Pk /data1 | awk 'NR==2 {print $4}')
[ "$avail" -gt 31457280 ] || { ev "disk avail_k $avail < 30 GiB"; fin fail_disk; }
# reuse only an empty venv (attempt 1 created it and installed nothing)
[ -x "$V/bin/python" ] || fin fail_no_venv
ls -A "$SP" > sp_before.txt 2>&1
extra=$(grep -v -x -E '_virtualenv\.(pth|py)' sp_before.txt | wc -l)
[ "$extra" -eq 0 ] || { ev "venv not empty ($extra entries)"; fin fail_venv_not_empty; }
cp "$V/pyvenv.cfg" pyvenv.cfg.copy
ev venv_reuse_empty
curl -sS -o /dev/null -I --max-time 30 -w '%{http_code} %{time_total}\n' \
  https://pypi.nvidia.com/nvidia-cusparse-cu12/nvidia_cusparse_cu12-12.3.1.170-py3-none-manylinux2014_x86_64.whl \
  > probe_nvidia.txt 2>&1; ev "probe_nvidia rc $?"
route=cu124
"$UV" pip install --python "$V/bin/python" --require-hashes --no-deps --no-build --link-mode copy \
    --index-url https://download.pytorch.org/whl/cu124 -r lock-cu124.txt > install-cu124.log 2>&1
rc=$?; ev "install_cu124 rc $rc"
if [ $rc -ne 0 ]; then
  route=split
  "$UV" pip install --python "$V/bin/python" --require-hashes --no-deps --no-build --link-mode copy \
      --index-url https://download.pytorch.org/whl/cu124 -r lock-cu124-torch.txt > install-cu124-torch.log 2>&1
  rc=$?; ev "install_cu124_torch rc $rc"; [ $rc -eq 0 ] || fin fail_install_cu124_torch
  "$UV" pip install --python "$V/bin/python" --require-hashes --no-deps --no-build --link-mode copy \
      --index-url https://pypi.org/simple -r lock-cu124-rest.txt > install-cu124-rest-pypi.log 2>&1
  rc=$?; ev "install_cu124_rest_from_pypi rc $rc"; [ $rc -eq 0 ] || fin fail_install_cu124_rest
fi
ev "route $route"
"$UV" pip install --python "$V/bin/python" --require-hashes --no-deps --no-build --link-mode copy \
    --index-url https://pypi.org/simple -r lock-pypi.txt > install-pypi.log 2>&1
rc=$?; ev "install_pypi rc $rc"; [ $rc -eq 0 ] || fin fail_install_pypi
"$UV" pip freeze --python "$V/bin/python" > freeze.txt 2>&1
"$UV" pip list --python "$V/bin/python" --format json > list.json 2>&1
"$UV" pip check --python "$V/bin/python" > check.txt 2>&1; ev "pip_check rc $?"
ls -la "$SP" > sp_ls.txt 2>&1
digest() { "$PY311" -I -B -c 'import sys,json; sys.path.insert(0, sys.argv[1]); from r1.c3 import b4f_lane_services as LS; print(json.dumps({"path": sys.argv[2], "b4f_tree_sha256_v1": LS.tree_sha256(sys.argv[2])}))' "$base/svc" "$SP"; }
digest > s2a_before.json 2> s2a_before.err; ev "s2a_before rc $?"
ls -A svc > svc_ls.txt
ev trace_start
( cd svc && env -i PATH=/usr/bin:/bin HOME="$base" TMPDIR="$base/tmp" CUDA_VISIBLE_DEVICES= \
    PYTHONPATH="$base/svc" PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 \
    timeout 600 "$V/bin/python" -B "$base/trace_imports.py" "$base/trace.json" -- \
    --pin "$base/pin/pin.json" --torch --host 127.0.0.1 --port 0 ) > trace.out 2> trace.err
rc=$?; ev "trace rc $rc"
find svc -name __pycache__ > pycache_after_trace.txt
digest > s2a_after.json 2> s2a_after.err; ev "s2a_after rc $?"
{ echo "== transformers qwen3 model dirs"; ls -d "$SP"/transformers/models/qwen3* 2>&1
  echo "== references to causal_conv1d / fla / mamba_ssm in installed transformers qwen3* models"
  grep -rn -E 'causal_conv1d|mamba_ssm|flash_linear_attention|from fla|import fla|fla\.' "$SP"/transformers/models/qwen3* 2>&1 | head -80
  echo "== transformers import_utils availability helpers"
  grep -n -E 'def is_(causal_conv1d|flash_linear_attention|mamba_ssm)' "$SP"/transformers/utils/import_utils.py 2>&1
} > static_grep.txt
[ $rc -eq 0 ] && fin pass || fin fail_trace
