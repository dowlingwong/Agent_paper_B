set -u
base=/home/dowling/r1_tracks/t1_tasl/release_driver_t1-traindev-release-20261206-neg-inf-a1
echo "## utc"; date -u +%FT%TZ
echo "## attempt2-test"; ls -la "$base/attempt2-test" 2>&1 | head -30
echo "## status"; cat "$base/attempt2-test/status-test.txt" 2>&1
echo "## driver tail"; tail -5 "$base/attempt2-test/driver-test.log" 2>&1
echo "## tmux"; tmux ls 2>&1
echo "## our procs"; pgrep -u "$(id -un)" -af '(r1\.c3|g5_tasl|run_g5|test_release)' 2>/dev/null | cut -c1-200
echo "## test root"; ls -d "$base"/attempt2-test/test "$base"/attempt2-test/test/RECEIPT.json 2>&1
