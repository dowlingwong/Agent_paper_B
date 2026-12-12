set -u
echo "## utc"; date -u +%FT%TZ
echo "## attempt2 dir"; ls -la /work/dwong/test_release_20261212/attempt2 2>&1 | head -30
echo "## status t0"; cat /work/dwong/test_release_20261212/attempt2/status.txt 2>&1
echo "## status sweep2"; cat /work/dwong/test_release_20261212/attempt2/status-sweep2.txt 2>&1
echo "## driver tail"; tail -5 /work/dwong/test_release_20261212/attempt2/driver.log 2>&1
echo "## sweep2 tail"; tail -5 /work/dwong/test_release_20261212/attempt2/driver-sweep2.log 2>&1
echo "## tmux"; tmux ls 2>&1
echo "## our procs"; pgrep -u "$(id -un)" -af '(r1\.c3|test_release|run_t0|run_sweep2)' 2>/dev/null | cut -c1-200
echo "## test roots"; for d in /work/dwong/s2_release_20261123/release_sweep1_traindev /work/dwong/s2_release_20261122/release_sweep2_traindev_v2; do echo "-- $d"; ls -d "$d"/test "$d"/test/RECEIPT.json 2>&1; done
