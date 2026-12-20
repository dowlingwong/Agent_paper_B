#!/bin/bash
# compute -75 add. 104 items 1-2, choice (i): causal_conv1d 1.7.0 from the hash-verified sdist with exactly the
# R1-TRACKP-IMAGE-V22-B recipe, into runtime trackp-gpu-50238e5a. Ada, CPU only (nvcc compiles; no GPU, no lease,
# no model weights, no section-4A path). Choice (ii) was refused at r168 read: the P.4 wheel is sm_89 only.
#  0. guards: runtime S2a = 1988f855 (unchanged since r163); no causal_conv1d installed or in the wheelhouse.
#  1. sdist: COPY (read-only access) from the P.4 HOLD dir, sha256 = pinned 32027584...; the HOLD file's sha256,
#     size and mtime are recorded before and after (unchanged). No network: the build runs under `unshare -rn`.
#  2. V22-B recipe: the Dockerfile's exact setup.py patch (gencode list removed -> TORCH_CUDA_ARCH_LIST drives),
#     CAUSAL_CONV1D_FORCE_BUILD=TRUE CAUSAL_CONV1D_FORCE_CXX11_ABI=FALSE TORCH_CUDA_ARCH_LIST="8.0;8.9;9.0"
#     CXXFLAGS/TORCH_CXX_FLAGS=-D_GLIBCXX_USE_CXX11_ABI=0, `python setup.py bdist_wheel` with the runtime's torch
#     2.6.0+cu124 / setuptools 84.2.1 / wheel 0.48.0 / ninja 1.13.2, CUDA 12.4 toolkit. MAX_JOBS only sets
#     parallelism (no effect on the output); nice 10 on the shared host.
#  3. records: nvcc/gcc versions, effective compile lines, wheel sha256 + file list, cuobjdump arch list, nm
#     (no std::__cxx11), ldd, build-log sha256.
#  4. install hash-locked (--require-hashes --no-deps --no-build --no-index), the Dockerfile's import check
#     (CPU only), freeze diff (only + causal-conv1d==1.7.0), S2a re-bind.
set -u
umask 077
base=$PWD
B4F=/data1/zli538/paperbc_ada_20261219/b4f
R=$B4F/runtime
V=$R/trackp-gpu-50238e5a
WH=$R/wheelhouse-50238e5a
C=$R/uv-cache-50238e5a
PY311=$R/cpu311/bin/python
UV=/home/zli538/.local/bin/uv
SP=$V/lib/python3.12/site-packages
SVC=$B4F/pbc-20261220-75-r163-kev-50238e5a
HOLD_SDIST=/data1/zli538/paperb_p4_20261127/causal_conv1d-1.7.0.tar.gz
PIN=3202758494eaa7b597ce1c282dfa188889506bfcb92cad3c407d26736bfcd32b
S2A_PRE=1988f8558f51e677511a3c539ebd53e0edf7da824fa0c987d26a18d03bf8f21f
CUDA=/usr/local/cuda-12.4
export HOME=$base TMPDIR=$base/tmp UV_CACHE_DIR=$C UV_NO_CONFIG=1 UV_PYTHON_DOWNLOADS=never
export PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
unset LD_LIBRARY_PATH LD_PRELOAD
ev() { echo "$(date -u +%FT%TZ) $*" >> events.log; }
fin() { ev "status $1"; echo "status $1" > status; exit 0; }
mkdir "$TMPDIR"
ev start
# 0 guards
( cd "$SVC" && sha256sum --quiet -c manifest ) > svc_manifest.txt 2>&1 || fin fail_svc_manifest
digest() { "$PY311" -I -B -c 'import sys,json; sys.path.insert(0, sys.argv[1]); from r1.c3 import b4f_lane_services as LS; print(json.dumps({"path": sys.argv[2], "b4f_tree_sha256_v1": LS.tree_sha256(sys.argv[2])}))' "$SVC/svc" "$SP"; }
digest > s2a_pre.json 2>&1
grep -q "$S2A_PRE" s2a_pre.json || fin fail_runtime_changed
"$V/bin/python" -c 'import importlib.metadata as m, sys; sys.exit(1 if any(d.metadata["Name"].lower().replace("_","-")=="causal-conv1d" for d in m.distributions()) else 0)' || fin fail_already_installed
ls "$WH"/causal_conv1d* >/dev/null 2>&1 && fin fail_wheelhouse_has_causal
ev guards_ok
# 1 sdist copy from HOLD (read-only access), verified
{ sha256sum "$HOLD_SDIST"; stat -c '%s %Y %n' "$HOLD_SDIST"; } > hold_before.txt 2>&1
cp "$HOLD_SDIST" causal_conv1d-1.7.0.tar.gz || fin fail_copy
printf '%s  %s\n' "$PIN" causal_conv1d-1.7.0.tar.gz | sha256sum -c - > sdist_check.txt 2>&1 || fin fail_sdist_hash
{ sha256sum "$HOLD_SDIST"; stat -c '%s %Y %n' "$HOLD_SDIST"; } > hold_after.txt 2>&1
cmp -s hold_before.txt hold_after.txt || fin fail_hold_changed
mkdir src wheel
tar -xzf causal_conv1d-1.7.0.tar.gz -C src --strip-components=1 || fin fail_untar
cp src/setup.py setup.py.orig
"$V/bin/python" -c "import pathlib,re; p=pathlib.Path('src/setup.py'); s=p.read_text(); i=s.index('        cc_flag.append(\"-gencode\")'); j=s.index('    # HACK:', i); p.write_text(s[:i] + '        cc_flag = []\n' + s[j:])" || fin fail_patch
{ sha256sum setup.py.orig src/setup.py; diff -u setup.py.orig src/setup.py; } > setup_patch.txt
ev sdist_ok
# 2 build (V22-B recipe), no network
netns=none
if unshare -rn true 2>/dev/null; then netns="unshare -rn"; fi
{ echo "netns $netns"; echo "nproc $(nproc)"; "$CUDA/bin/nvcc" --version; gcc --version | head -1; g++ --version | head -1
  "$V/bin/python" -c 'import sys, torch, setuptools, wheel; print("python", sys.version.split()[0], "torch", torch.__version__, "cuda", torch.version.cuda, "cxx11abi", torch._C._GLIBCXX_USE_CXX11_ABI, "setuptools", setuptools.__version__, "wheel", wheel.__version__)'
  "$V/bin/ninja" --version; } > build_env.txt 2>&1
ev build_start
( cd src && env -i PATH="$V/bin:$CUDA/bin:/usr/bin:/bin" HOME="$base" TMPDIR="$base/tmp" CUDA_HOME="$CUDA" \
    CUDA_VISIBLE_DEVICES= PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 \
    CAUSAL_CONV1D_FORCE_BUILD=TRUE CAUSAL_CONV1D_FORCE_CXX11_ABI=FALSE \
    TORCH_CUDA_ARCH_LIST="8.0;8.9;9.0" MAX_JOBS=8 \
    CXXFLAGS="-D_GLIBCXX_USE_CXX11_ABI=0" TORCH_CXX_FLAGS="-D_GLIBCXX_USE_CXX11_ABI=0" \
    timeout 5400 nice -n 10 $netns "$V/bin/python" setup.py bdist_wheel -d "$base/wheel" ) > causal_conv1d_build.log 2>&1
rc=$?; ev "build rc $rc ($netns)"; [ $rc -eq 0 ] || fin fail_build
sha256sum causal_conv1d_build.log > build_log_sha256.txt
grep -E 'nvcc .*-c ' causal_conv1d_build.log | head -4 | cut -c1-4000 > compile_lines.txt
grep -oE -- '-gencode[= ][^ ]+|--generate-code=[^ ]+|-D_GLIBCXX_USE_CXX11_ABI=[01]' causal_conv1d_build.log | sort | uniq -c > effective_flags.txt
whl=$(ls wheel/causal_conv1d-1.7.0-*.whl 2>/dev/null | head -1)
[ -n "$whl" ] || fin fail_no_wheel
sha256sum "$whl" > wheel_sha256.txt
"$V/bin/python" -B -m zipfile -l "$whl" > wheel_files.txt 2>&1
ev built
# 3 wheel into the wheelhouse, install hash-locked, checks
cp "$whl" "$WH/" || fin fail_wheelhouse_copy
( cd "$WH" && sha256sum "$(basename "$whl")" ) > wheelhouse_copy_sha256.txt
[ "$(cut -d' ' -f1 wheelhouse_copy_sha256.txt)" = "$(cut -d' ' -f1 wheel_sha256.txt)" ] || fin fail_wheelhouse_copy_hash
ls -la "$WH" > wheelhouse_ls.txt
h=$(cut -d' ' -f1 wheel_sha256.txt)
printf 'causal-conv1d==1.7.0 \\\n    --hash=sha256:%s\n' "$h" > lock-causal-conv1d.txt
"$UV" pip freeze --python "$V/bin/python" > freeze_before.txt 2>&1
"$UV" pip install --python "$V/bin/python" --require-hashes --no-deps --no-build --no-index --find-links "$WH" \
    --link-mode copy -r lock-causal-conv1d.txt > install.log 2>&1
rc=$?; ev "install rc $rc"; [ $rc -eq 0 ] || fin fail_install
"$UV" pip freeze --python "$V/bin/python" > freeze_after.txt 2>&1
diff freeze_before.txt freeze_after.txt > freeze_diff.txt
"$UV" pip check --python "$V/bin/python" > check.txt 2>&1; ev "pip_check rc $?"
so=$(ls "$SP"/causal_conv1d_cuda*.so 2>/dev/null | head -1)
[ -n "$so" ] || fin fail_no_so
{ sha256sum "$so"; ls -la "$SP" | grep -i causal; cat "$SP"/causal_conv1d-1.7.0.dist-info/RECORD; } > installed_tree.txt 2>&1
"$CUDA/bin/cuobjdump" --list-elf "$so" > cuobjdump_elf.txt 2>&1
"$CUDA/bin/cuobjdump" --list-ptx "$so" > cuobjdump_ptx.txt 2>&1
sed -E 's/.*\.(sm_[0-9]+[a-z]?)\..*/\1/' cuobjdump_elf.txt | sort | uniq -c > arch_list.txt
nm -D -C "$so" > nm.txt 2>&1
if grep -q 'std::__cxx11' nm.txt; then echo "cxx11 symbols present" > abi_check.txt; fin fail_abi; else echo "no std::__cxx11 symbol (ABI=0)" > abi_check.txt; fi
ldd "$so" > ldd.txt 2>&1
( cd "$base/tmp" && env -i PATH=/usr/bin:/bin HOME="$base" CUDA_VISIBLE_DEVICES= PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 \
    "$V/bin/python" -B -c "import torch; import causal_conv1d_cuda, causal_conv1d; print('causal_conv1d import ok', causal_conv1d.__version__, causal_conv1d_cuda.__file__)" ) > import_check.txt 2>&1
rc=$?; ev "import rc $rc"; [ $rc -eq 0 ] || fin fail_import
for a in sm_80 sm_89 sm_90; do grep -q "$a" arch_list.txt || fin "fail_arch_$a"; done
digest > s2a_after.json 2> s2a_after.err; ev "s2a_after rc $?"
fin pass
