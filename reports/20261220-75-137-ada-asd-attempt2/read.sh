set -u
# compute -75 add. 137: read-only collection of Ada CPU-only A/S/delta attempt 2. No writes on Ada.
J=/data1/zli538/paperbc_ada_20261219/b4f/pbc-20261220-75-r178-ladder-a2-01e23e4cc
K=pbc-20261220-75-r178-ladder-a2-01e23e4cc
echo "== host $(hostname) now $(date -u +%FT%TZ)"
echo "== tmux"; tmux has-session -t "=$K" 2>/dev/null && echo "session present" || echo "session absent"
echo "== procs"; pgrep -a -f -- "$K" | grep -v pgrep | head -10; echo "(end)"
cd "$J" || exit 9
echo "== ls out"; ls -la out
echo "== stamps"; cat out/stamps.txt
echo "== code_manifest_ok"; cat out/code_manifest_ok.txt 2>&1
echo "== harness_head"; cat out/harness_head.txt 2>&1
echo "== runtime_probe"; head -c 3000 out/runtime_probe.txt 2>&1
echo "== runtime"; cat out/runtime.txt 2>&1
echo "== tasks"; cat out/tasks.txt 2>&1
echo "== stage_caches"; tail -c 3000 out/stage_caches.txt 2>&1
for p in settle delta audit summary; do
  echo "== rc $p: $(cat out/$p.rc 2>&1)"
  echo "== log $p (tail)"; tail -c 6000 out/$p.log 2>&1
done
echo "== m dir"; find out/m -maxdepth 2 -printf '%M %s %p\n' 2>&1 | sort -k3 | head -60
for f in out/m/summary.json out/m/summary.md out/m/SUMMARY.md; do
  [ -f "$f" ] && { echo "== $f"; head -c 20000 "$f"; echo; }
done
echo "== roots_cmp"; cat out/roots_cmp.txt 2>&1
echo "== leftover_cmdlines"; cat out/leftover_cmdlines.txt 2>&1
echo "== scopes_after"; cat out/scopes_after.txt 2>&1
echo "== job_bytes"; cat out/job_bytes.txt 2>&1
echo "== host.txt"; head -c 2500 out/host.txt 2>&1
echo "== end"
