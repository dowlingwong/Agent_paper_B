set -u
cd /data1/zli538/paperbc_ada_20261219/b4f/pbc-20261220-75-r163-kev-50238e5a || exit 4
echo "== read $(date -u +%FT%TZ)"
tmux has-session -t "=pbc-20261220-75-r163-kev-50238e5a" 2>/dev/null && echo session_alive || echo session_gone
echo "== events"; cat events.log 2>&1
echo "== status"; cat status 2>&1
echo "== BEGIN_TGZ"
tar czf - --ignore-failed-read status events.log rt.log n22.txt s2a_pre.json fetch.log kev_commit.txt kev_src_files.txt \
  build_env.txt build.log wheelhouse_ls.txt wheel_sha256.txt wheel_files.txt lock-kev.txt install-kev.log freeze.txt \
  check.txt s2a_kev.json s2a_kev.err trace.json trace.out trace.err pycache_after_trace.txt s2a_kev_after.json \
  s2a_kev_after.err 2>/dev/null | base64
echo "== END_TGZ"
