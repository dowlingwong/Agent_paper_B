#!/bin/bash
# compute -75 add. 99 items 1-3 (partial) + N22. Ada, CPU only; no GPU, lease, model weights or section-4A path.
#  N22 read-only: loginctl Linger for uid 1008, logind KillUserProcesses (property + config lines).
#  1. kev from the pinned commit only: git fetch of jaredpalmer/kev@2074cc44... (the only network use), PEP 517 build
#     with the runtime's own hash-locked setuptools 84.2.1 / wheel 0.48.0 (no build isolation, no index), inside
#     `unshare -rn` (no network) when available; wheel into runtime/wheelhouse-50238e5a; sha256, file list, commit, backend.
#  2. install kev hash-locked (--require-hashes --no-deps --no-build --no-index --find-links wheelhouse); S2a re-bind.
#  3. PARTIAL trace with kev present: stand-in pin/base, HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1, so it records every
#     import attempt up to the base/tokenizer load (kev.* import time); model construction needs the real base (next).
set -u
umask 077
base=$PWD
R=/data1/zli538/paperbc_ada_20261219/b4f/runtime
V=$R/trackp-gpu-50238e5a
WH=$R/wheelhouse-50238e5a
C=$R/uv-cache-50238e5a
PY311=$R/cpu311/bin/python
UV=/home/zli538/.local/bin/uv
SP=$V/lib/python3.12/site-packages
KEVC=2074cc44256200bb37540103fa4572901faa10f3
export HOME=$base TMPDIR=$base/tmp UV_CACHE_DIR=$C UV_NO_CONFIG=1 UV_PYTHON_DOWNLOADS=never
export PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
unset LD_LIBRARY_PATH LD_PRELOAD
ev() { echo "$(date -u +%FT%TZ) $*" >> events.log; }
fin() { ev "status $1"; echo "status $1" > status; exit 0; }
mkdir "$TMPDIR"
sha256sum --quiet -c manifest || fin fail_manifest
ev start
# N22 (read-only)
{ echo "== id"; id -u; echo "== loginctl show-user 1008 -p Linger"; loginctl show-user 1008 -p Linger 2>&1
  echo "== logind KillUserProcesses property"
  busctl get-property org.freedesktop.login1 /org/freedesktop/login1 org.freedesktop.login1.Manager KillUserProcesses 2>&1
  echo "== logind.conf lines"; grep -n -H -E 'KillUserProcesses|KillOnlyUsers|KillExcludeUsers' /etc/systemd/logind.conf /etc/systemd/logind.conf.d/*.conf 2>&1
} > n22.txt
ev n22_done
digest() { "$PY311" -I -B -c 'import sys,json; sys.path.insert(0, sys.argv[1]); from r1.c3 import b4f_lane_services as LS; print(json.dumps({"path": sys.argv[2], "b4f_tree_sha256_v1": LS.tree_sha256(sys.argv[2])}))' "$base/svc" "$SP"; }
digest > s2a_pre.json 2>&1
grep -q d44dac371194c7dfde011e4575a1edd62b4e3969970e284eb34b7709d771d77e s2a_pre.json || fin fail_runtime_changed
[ -e "$WH" ] && fin fail_wheelhouse_exists
"$V/bin/python" -c 'import importlib.metadata as m; import sys; sys.exit(0 if not any(d.metadata["Name"].lower()=="kev" for d in m.distributions()) else 1)' || fin fail_kev_already_installed
# 1 fetch the pinned commit only
git init -q kev-src
git -C kev-src fetch -q --depth 1 https://github.com/jaredpalmer/kev "$KEVC" > fetch.log 2>&1 || fin fail_fetch
git -C kev-src checkout -q --detach FETCH_HEAD
[ "$(git -C kev-src rev-parse HEAD)" = "$KEVC" ] || fin fail_commit_mismatch
{ echo "commit $(git -C kev-src rev-parse HEAD)"; echo "tree $(git -C kev-src rev-parse 'HEAD^{tree}')"; git --version; } > kev_commit.txt
git -C kev-src ls-files -s > kev_src_files.txt
ev fetched
mkdir -m 700 "$WH"
netns=none
if unshare -rn true 2>/dev/null; then netns="unshare -rn"; fi
echo "netns $netns" > build_env.txt
( cd kev-src && env -i PATH=/usr/bin:/bin HOME="$base" TMPDIR="$base/tmp" PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 \
    $netns "$V/bin/python" -B -c 'import sys, setuptools, wheel; print("setuptools", setuptools.__version__, "wheel", wheel.__version__, "python", sys.version.split()[0]); import setuptools.build_meta as b; print("built", b.build_wheel(sys.argv[1]))' "$WH" ) > build.log 2>&1
rc=$?; ev "build rc $rc ($netns)"; [ $rc -eq 0 ] || fin fail_build
ls -la "$WH" > wheelhouse_ls.txt
whl=$(ls "$WH"/kev-0.1.0-*.whl 2>/dev/null | head -1)
[ -n "$whl" ] || fin fail_no_wheel
sha256sum "$whl" > wheel_sha256.txt
"$V/bin/python" -B -m zipfile -l "$whl" > wheel_files.txt 2>&1
h=$(cut -d' ' -f1 wheel_sha256.txt)
printf 'kev==0.1.0 \\\n    --hash=sha256:%s\n' "$h" > lock-kev.txt
# 2 install hash-locked, offline
"$UV" pip install --python "$V/bin/python" --require-hashes --no-deps --no-build --no-index --find-links "$WH" \
    --link-mode copy -r lock-kev.txt > install-kev.log 2>&1
rc=$?; ev "install_kev rc $rc"; [ $rc -eq 0 ] || fin fail_install_kev
"$UV" pip freeze --python "$V/bin/python" > freeze.txt 2>&1
"$UV" pip check --python "$V/bin/python" > check.txt 2>&1; ev "pip_check rc $?"
digest > s2a_kev.json 2> s2a_kev.err; ev "s2a_kev rc $?"
# 3 partial trace
ev trace_start
( cd svc && env -i PATH=/usr/bin:/bin HOME="$base" TMPDIR="$base/tmp" CUDA_VISIBLE_DEVICES= \
    PYTHONPATH="$base/svc" PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 \
    HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 HF_HOME="$base/hf" \
    timeout 600 "$V/bin/python" -B "$base/trace_imports.py" "$base/trace.json" -- \
    --pin "$base/pin/pin.json" --torch --host 127.0.0.1 --port 0 ) > trace.out 2> trace.err
rc=$?; ev "trace rc $rc"
find svc -name __pycache__ > pycache_after_trace.txt
digest > s2a_kev_after.json 2> s2a_kev_after.err; ev "s2a_kev_after rc $?"
[ $rc -eq 0 ] && fin pass || fin fail_trace
