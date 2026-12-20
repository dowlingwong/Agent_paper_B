set -u
# compute -75 add. 111: read-only collection of the proofcpu02 job evidence. No writes on Ada.
J=/data1/zli538/paperbc_ada_20261219/b4f/pbc-20261220-75-proofcpu02-1efe727b
echo "== host $(hostname) now $(date -u +%FT%TZ)"
echo "== tmux"
tmux has-session -t pbc-20261220-75-proofcpu02-1efe727b 2>&1 && echo "session present" || echo "session absent"
echo "== pane pid alive"
ps -o pid,etime,cmd -p 4108926 2>&1 || true
echo "== scope"
XDG_RUNTIME_DIR=/run/user/$(id -u) systemctl --user list-units --all --no-legend 'pbc-20261220-75-proofcpu02-1efe727b.scope' 2>&1 || true
cd "$J" || exit 9
echo "== ls"
ls -la
for f in started run_started run_finished finished run.rc roots_cmp.txt derived_ok.txt stub_check.txt template_sha256.txt leftover_cmdlines.txt scopes_after.txt gpu_apps_before.txt gpu_apps_after.txt; do
  echo "== $f"; cat "$f" 2>&1 | head -40
done
echo "== sizes"
du -sk . code-1efe727b8 code-derived stub-venv scratch-b4f tmp 2>&1
echo "== TARBEGIN"
tar czf - --exclude=./code-1efe727b8 --exclude=./code-derived --exclude=./stub-venv --exclude=./code.tgz . 2>/dev/null | head -c 6000000 | base64 -w 0
echo
echo "== TAREND"
