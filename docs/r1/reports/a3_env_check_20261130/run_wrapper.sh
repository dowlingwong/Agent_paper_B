set -u
ROOT=/work/dwong/a3_env_check_20261130
cd "$ROOT/repo"
{
  date -u
  hostname
  id -un
  nproc
  uptime
  free -g
  df -h /work /ceph | tail -2
  echo "HEAD=$(git rev-parse HEAD)"
  echo "tracked_dirty=$(git status --porcelain --untracked-files=no | wc -l)"
  echo "A3_TEST_SUPPORT=$ROOT/support"
  echo "A3_CHECK_ROOT=$ROOT/receipt"
} > "$ROOT/logs/host.txt" 2>&1
env A3_CHECK_ROOT="$ROOT/receipt" A3_TEST_SUPPORT="$ROOT/support" bash "$ROOT/run_check.sh" > "$ROOT/logs/check.out" 2> "$ROOT/logs/check.err"
RC=$?
echo "$RC" > "$ROOT/logs/check.rc"
echo "CHECK_RC=$RC"
exit 0
