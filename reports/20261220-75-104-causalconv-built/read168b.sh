set -u
# r168b read-only: status of pbc-20261220-75-r168-cc1d-50238e5a; prints the small records (no writes).
D=/data1/zli538/paperbc_ada_20261219/b4f/pbc-20261220-75-r168-cc1d-50238e5a
echo "== r168b $(date -u +%FT%TZ)"
tmux has-session -t "=pbc-20261220-75-r168-cc1d-50238e5a" 2>/dev/null && echo "session alive" || echo "session gone"
cd "$D" || exit 2
ls -la
for f in status events.log svc_manifest.txt s2a_pre.json hold_before.txt hold_after.txt sdist_check.txt setup_patch.txt build_env.txt build_log_sha256.txt effective_flags.txt wheel_sha256.txt wheel_files.txt wheelhouse_copy_sha256.txt wheelhouse_ls.txt lock-causal-conv1d.txt install.log freeze_diff.txt check.txt installed_tree.txt arch_list.txt cuobjdump_elf.txt cuobjdump_ptx.txt abi_check.txt ldd.txt import_check.txt s2a_after.json s2a_after.err rt.log; do
  [ -f "$f" ] && { echo "=== $f"; head -c 6000 "$f"; echo; }
done
echo "=== compile_lines.txt (first line, 3000 chars)"; head -1 compile_lines.txt 2>/dev/null | cut -c1-3000
echo "=== build log tail"; tail -15 causal_conv1d_build.log 2>/dev/null | cut -c1-400
echo "=== done $(date -u +%FT%TZ)"
