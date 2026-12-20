set -u
# compute -75 add. 114: read-only read of proof 2b (no write anywhere on Ada).
B=/data1/zli538/paperbc_ada_20261219/b4f
K=pbc-20261220-75-proof02b-4ad82f05
J=$B/$K
P=$B/proofs/proof-02b-t95-external
echo "== host $(hostname) now $(date -u +%FT%TZ) $(date -u +%s)"
tmux has-session -t "=$K" 2>/dev/null && echo session_live || echo session_gone
cd "$J" || exit 9
echo "== job ls"; ls -la
for f in status rc started template_sha256.txt; do echo "== $f"; cat "$f" 2>&1; done
echo "== run.log tail"; tail -n 80 run.log 2>&1
echo "== scope now"; systemctl --user list-units --all --no-legend "$K.scope" 'b4f-*' 2>&1 | head -20
echo "== proof ls"; ls -laR "$P" 2>&1 | head -80
echo "== receipt verdict"
python3 -c 'import json,sys; r=json.load(open(sys.argv[1])); print(json.dumps(r.get("verdict"), indent=1, sort_keys=True)); print("pass", r.get("pass")); print("billing", json.dumps(r.get("billing"), sort_keys=True))' "$P/receipt.json" 2>&1
echo "== sizes"; du -sk "$J" "$P" 2>&1
echo "== TAR"
tar -czf - -C "$B" --exclude="$K/tmp" "$K" proofs/proof-02b-t95-external 2>/dev/null | head -c 8000000 | base64 -w0
echo
echo "== END"
