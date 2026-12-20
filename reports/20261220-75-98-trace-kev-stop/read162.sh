set -u
cd /data1/zli538/paperbc_ada_20261219/b4f/pbc-20261220-75-r162-rt-50238e5a || exit 4
echo "== read $(date -u +%FT%TZ)"
tmux has-session -t "=pbc-20261220-75-r162-rt-50238e5a" 2>/dev/null && echo session_alive || echo session_gone
echo "== events"; cat events.log 2>&1
echo "== status"; cat status 2>&1
echo "== du"; du -sh /data1/zli538/paperbc_ada_20261219/b4f/runtime/trackp-gpu-50238e5a /data1/zli538/paperbc_ada_20261219/b4f/runtime/uv-cache-50238e5a 2>&1
echo "== BEGIN_TGZ"
tar czf - --ignore-failed-read status events.log rt.log python.txt sp_before.txt probe_nvidia.txt install-cu124.log install-cu124-torch.log install-cu124-rest-pypi.log install-pypi.log \
  freeze.txt list.json check.txt pyvenv.cfg.copy sp_ls.txt s2a_before.json s2a_before.err s2a_after.json \
  s2a_after.err svc_ls.txt trace.json trace.out trace.err pycache_after_trace.txt static_grep.txt 2>/dev/null | base64
echo "== END_TGZ"
