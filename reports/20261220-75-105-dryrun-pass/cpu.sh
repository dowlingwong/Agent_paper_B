set -eu
umask 077
export CUDA_VISIBLE_DEVICES="" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
base=$PWD
key=$(basename "$base")
export HOME=$base TMPDIR=$base/tmp
mkdir "$TMPDIR"
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
export DBUS_SESSION_BUS_ADDRESS="${DBUS_SESSION_BUS_ADDRESS:-unix:path=$XDG_RUNTIME_DIR/bus}"
py=$base/../runtime/cpu311/bin/python
sha256sum --quiet -c manifest
date -u +%FT%TZ > started
{ df -B1 "$base"; df -i "$base"; } > storage.txt 2>&1 || true
cat /proc/self/cgroup > outer_cgroup.txt
env -u LD_LIBRARY_PATH -u LD_PRELOAD /usr/bin/systemd-run --user --scope -p Delegate=yes --quiet \
  --unit="$key" "$py" -B src/tools/b4f_cgroup_dryrun.py "$base/out" --suite add105 --span control_120
