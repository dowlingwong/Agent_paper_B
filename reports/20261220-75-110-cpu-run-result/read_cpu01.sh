set -u
# compute -75 add. 110: read-only read of the scratch-root Ada CPU run (no write anywhere).
B=/data1/zli538/paperbc_ada_20261219/b4f
K=pbc-20261220-75-proofcpu01-1efe727b
J=$B/$K
P=scratch-b4f/proofs/proof-cpu-01-t95-injob
cd "$J" || exit 9
echo "== now"; date -u +%FT%TZ; date -u +%s
tmux has-session -t "=$K" 2>/dev/null && echo session_live || echo session_gone
echo "== status"; cat status 2>&1
for f in started run_started run_finished finished run.rc roots_cmp.txt derived_ok.txt stub_check.txt template_sha256.txt; do
  echo "== $f"; cat "$f" 2>&1
done
echo "== run.log tail"; tail -n 30 run.log 2>&1
echo "== run.out tail"; tail -n 60 run.out 2>&1
echo "== scopes_after"; cat scopes_after.txt 2>&1
echo "== scopes now"; systemctl --user list-units --all --no-legend "$K.scope" 'b4f-*' 2>&1 | head -20
echo "== leftover_cmdlines"; cat leftover_cmdlines.txt 2>&1
echo "== gpu"; cat gpu_apps_before.txt gpu_apps_after.txt gpu_after.txt 2>&1
echo "== receipt verdict"
python3 -c 'import json,sys; r=json.load(open(sys.argv[1])); print(json.dumps(r.get("verdict"), indent=1)); print("pass", r.get("pass"))' "$P/receipt.json" 2>&1
echo "== sizes"; du -sk scratch-b4f run.out run.log 2>&1
echo "== TAR"
tar -czf - status started run_started run_finished finished run.rc run.log run.out manifest template.json template.sha \
  template_sha256.txt derived.diff derived_files.txt derived_ok.txt stub_check.txt stub_venv_tree.txt \
  roots_before.txt roots_after.txt roots_cmp.txt gpu_apps_before.txt gpu_apps_after.txt gpu_after.txt \
  scratch_tree.txt leftover_cmdlines.txt scopes_after.txt scratch-b4f 2>/dev/null | base64 -w0
echo
echo "== END"
