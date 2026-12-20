set -u
umask 077
export CUDA_VISIBLE_DEVICES="" PYTHONDONTWRITEBYTECODE=1
base=$PWD
export HOME=$base TMPDIR=$base/tmp
mkdir "$TMPDIR"
sha256sum --quiet -c manifest || exit 3
date -u +%FT%TZ > started
{
  echo "== host"; hostname; uname -r; ldd --version 2>&1 | head -1
  echo "== python3.12 candidates (read-only listing)"
  command -v python3.12 python3 uv
  python3 -V 2>&1
  ls -d "$base"/../runtime/* 2>&1
  ls -d /home/zli538/.local/share/uv/python/* 2>&1
  ls -d /usr/bin/python3* 2>&1
} > env_probe.txt 2>&1
env -u LD_LIBRARY_PATH -u LD_PRELOAD "$base/../runtime/cpu311/bin/python" -I -B make_lock.py "$base/out" "$base/pip_freeze_trackp-gpu.txt" > lock.log 2>&1
echo "lock_rc $?" >> lock.log
date -u +%FT%TZ > finished
