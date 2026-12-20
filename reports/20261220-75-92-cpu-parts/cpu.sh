set -eu
umask 077
export CUDA_VISIBLE_DEVICES="" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
base=$PWD
export HOME=$base TMPDIR=$base/tmp
mkdir "$TMPDIR"
py=$base/../runtime/cpu311/bin/python
sha256sum --quiet -c manifest
env -u LD_LIBRARY_PATH -u LD_PRELOAD "$py" -B rehearse.py "$base/src" "$base/out"
