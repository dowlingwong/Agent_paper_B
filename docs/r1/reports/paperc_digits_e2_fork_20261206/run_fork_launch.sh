#!/bin/bash
# compute/20261206-02 — Paper C digits E2 paired-fork production launch.
#
# Signed note docs/r1/authorizations/paperc_digits_e2_fork_20261205.md
#   (sha256 93142c61a98fe4e6d346e566a369e1eedec84fcdf125755ac46443d8ca8d86af),
# PLAN row R1-PAPERC-E2-FORK-LAUNCH, paper d5892031, harness a3fedbbd,
# spec ec2fb159, attempt 20261205T0000Z-fork01 on deepthought2.
#
# One detached tmux session, one L40S (card 0), CPU affinity 0-62. Paper B has
# priority: the route watcher revokes on a Paper B process, a lost lease, a
# changed identity or the load ceiling; SIGTERM (or touching "$RUN/YIELD") asks
# the runner to stop at its next admission check and preserve the charged
# partial attempt under its own STOP procedure.
set -euo pipefail

D=/ceph/dwong/paperc_fork_launch_20261206
RUN=${RUN:-$D/run}
P=$RUN
CAP=$P/captures
LOG=$P/logs
REC=$P/receipts
SRC=/ceph/dwong/paperc_fork_preflight_20261205
PAPER=$SRC/paper
HARNESS=$SRC/autoresearch_harness
ATTEMPT=20261205T0000Z-fork01
JOB=fork-launch-20261205T0000Z-fork01
GPU=GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa
SRVBIN=/ceph/dwong/paperc_a03_20261202/opt/llama.cpp/build/bin/llama-server
GGUF=/ceph/dwong/paperc_a03_20261202/models/google_gemma-4-31B-it-Q4_K_M.gguf
LEASE=/ceph/dwong/paperc_a03_20261202/r1_locks/gpu0.lock
VENV=/ceph/dwong/r1_prepare_20261025/venv
ADM=/ceph/dwong/paperc_digits_e2_fork/dispatch-$ATTEMPT/admission.json
U=http://127.0.0.1:18095
NOTE_SHA=93142c61a98fe4e6d346e566a369e1eedec84fcdf125755ac46443d8ca8d86af
SPEC_SHA=ec2fb159a5ce877e6c3c83be0636d6d65520b3ecb6e88eb2b15177826fe95026
REVIEW_SHA=a8e9ba63fb64be04e6cb9c1349066dda0ab6f6eb49919927f472f9280c97ee64
PREFLIGHT_SHA=7eba35287bd5d2fc090364fff237e57c80a757e7970a69bff08491f27d6e4031
PAPER_SHA=d5892031942b29b5b36e84011f6f3b2b29152466
HARNESS_SHA=a3fedbbd44309b3fdf99d853ad841b9ec2c299e2
SPEC=$D/fork_spec_ec2fb159.json
EXECUTION_ROOT=/ceph/dwong/paperc_digits_e2_fork/$ATTEMPT
SCRATCH=/tmp/paperc_digits_e2_fork_$ATTEMPT
SEALED=/ceph/srv/dwong/paperb/paperc_digits_e2_fork/$ATTEMPT
SRV=""
WATCH=""
MON=""
RUNNER=""

if [ -e "$RUN" ]; then
  echo "STOP run directory already exists: $RUN" >&2
  exit 9
fi
mkdir -p "$CAP" "$LOG" "$REC" "$(dirname "$ADM")" "$D" \
  /ceph/dwong/paperc_digits_e2_fork /ceph/srv/dwong/paperb/paperc_digits_e2_fork
: > "$P/STARTED"
exec >> "$LOG/driver.log" 2>&1
echo "FORK_LAUNCH_START $(date -u +%FT%TZ) attempt=$ATTEMPT job=$JOB host=$(hostname -s)"
START_EPOCH=$(date +%s)

cleanup() {
  rc=$?
  echo "--- cleanup rc=$rc $(date -u +%FT%TZ) ---"
  for pid in "$MON" "$WATCH" "$SRV"; do
    if [ -n "${pid:-}" ]; then kill -TERM "$pid" 2>/dev/null || true; fi
  done
  sleep 2
  for pid in "$MON" "$WATCH" "$SRV"; do
    if [ -n "${pid:-}" ]; then kill -KILL "$pid" 2>/dev/null || true; fi
  done
  if [ -n "${RUNNER:-}" ]; then
    kill -TERM "$RUNNER" 2>/dev/null || true
    sleep 2
    kill -KILL "$RUNNER" 2>/dev/null || true
  fi
  wait "$SRV" 2>/dev/null || true
  wait "$WATCH" 2>/dev/null || true
  { nvidia-smi --query-compute-apps=pid,gpu_uuid,used_memory --format=csv,noheader || true; } > "$CAP/gpu_apps_after.txt" 2>&1
  { nvidia-smi --query-gpu=index,uuid,memory.used,memory.total --format=csv,noheader || true; } > "$CAP/gpu_after.txt" 2>&1
  { ( exec 9>"$LEASE"; flock -n 9 ) && echo LEASE_FREE || echo LEASE_HELD; } > "$CAP/lease_after.txt" 2>&1
  { curl -sf --max-time 3 "$U/health" >/dev/null && echo PORT_OPEN || echo PORT_CLOSED; } > "$CAP/port_after.txt" 2>&1
  for p in "$EXECUTION_ROOT" "$SCRATCH" "$SEALED"; do
    if [ -e "$p" ] || [ -L "$p" ]; then echo "PRESENT $p"; else echo "ABSENT $p"; fi
  done > "$CAP/attempt_roots_after.txt" 2>&1
  { tmux has-session -t "$JOB" 2>/dev/null && echo SESSION_PRESENT || echo SESSION_ABSENT; } > "$CAP/tmux_after.txt" 2>&1
  END_EPOCH=$(date +%s)
  echo "FORK_LAUNCH_ELAPSED_S=$((END_EPOCH-START_EPOCH))"
  echo "FORK_LAUNCH_EXIT rc=$rc $(date -u +%FT%TZ)" | tee "$CAP/status.txt"
  exit $rc
}
trap cleanup EXIT

on_term() {
  echo "SIGTERM received $(date -u +%FT%TZ); asking the runner to yield"
  if [ -n "${RUNNER:-}" ]; then kill -TERM "$RUNNER" 2>/dev/null || true; fi
}
trap on_term TERM INT

sync_main() {
  local remote
  remote=$(timeout 120 git -C "$PAPER" ls-remote origin refs/heads/main | awk 'NR==1{print $1}')
  test -n "$remote" || return 1
  timeout 900 git -C "$PAPER" fetch --deepen 120 origin main >/dev/null 2>&1 || return 1
  git -C "$PAPER" update-ref refs/remotes/origin/main "$remote"
  test "$(git -C "$PAPER" rev-parse refs/remotes/origin/main)" = \
       "$(timeout 120 git -C "$PAPER" ls-remote origin refs/heads/main | awk 'NR==1{print $1}')"
}

echo "--- preconditions $(date -u +%FT%TZ) ---"
hostname | tee "$CAP/host.txt"
id -un | tee -a "$CAP/host.txt"
date -u +%FT%TZ | tee -a "$CAP/host.txt"
uptime | tee "$CAP/load_before.txt"
nvidia-smi --query-gpu=index,uuid,memory.used,memory.total --format=csv,noheader | tee "$CAP/gpu_before.txt"
nvidia-smi --query-compute-apps=pid,gpu_uuid,used_memory --format=csv,noheader | tee "$CAP/gpu_apps_before.txt"
free -g | tee "$CAP/mem_before.txt"
df -h /ceph /tmp | tail -3 | tee "$CAP/df_before.txt"
[ "$(hostname -s)" = "deepthought2" ] || { echo "STOP not deepthought2"; exit 2; }
[ "$(id -un)" = "dwong" ] || { echo "STOP not dwong"; exit 2; }
if pgrep -f "$SRVBIN" >/dev/null; then echo "STOP existing llama-server"; exit 2; fi
if pgrep -f 'e2_route_watch.py' >/dev/null; then echo "STOP existing watcher"; exit 2; fi
if pgrep -f 'paperc.e2_fork_run' >/dev/null; then echo "STOP existing fork runner"; exit 2; fi
if curl -sf --max-time 3 "$U/health" >/dev/null; then echo "STOP port 18095 already serving"; exit 3; fi
( exec 9>"$LEASE"; flock -n 9 ) || { echo "STOP lease held before start"; exit 4; }
for p in "$EXECUTION_ROOT" "$SCRATCH" "$SEALED"; do
  if [ -e "$p" ] || [ -L "$p" ]; then echo "STOP attempt path exists: $p"; exit 9; fi
done
if ! nvidia-smi --query-compute-apps=pid,gpu_uuid --format=csv,noheader | grep -q "$GPU"; then
  echo "GPU_CARD0_NO_COMPUTE_APPS"
else
  echo "STOP foreign compute process on card 0"; exit 2;
fi
pgrep -af 'g5_tasl.py|audit_g5|d3_analysis|paperb_|p4_' | tee "$CAP/paper_b_procs_before.txt" || true
echo "PRECONDITIONS_OK"

echo "--- authority $(date -u +%FT%TZ) ---"
cd "$PAPER"
test "$(git rev-parse HEAD)" = "$PAPER_SHA" || { echo "STOP paper checkout is not the bound commit"; exit 2; }
test -z "$(git status --porcelain)" || { echo "STOP paper checkout is not clean"; exit 2; }
sync_main || { echo "STOP published main is not reachable or stale"; exit 2; }
PUBLISHED=$(git rev-parse refs/remotes/origin/main)
echo "$PUBLISHED" | tee "$CAP/published_main.txt"
git merge-base --is-ancestor "$PAPER_SHA" "$PUBLISHED" || { echo "STOP executable is not an ancestor of published main"; exit 2; }
git show "$PUBLISHED:docs/r1/authorizations/paperc_digits_e2_fork_20261205.md" > "$CAP/published_note.md"
test "$(sha256sum "$CAP/published_note.md" | cut -d' ' -f1)" = "$NOTE_SHA" || { echo "STOP note bytes differ"; exit 2; }
git show "$PUBLISHED:docs/r1/reviews/PAPERC_DIGITS_E2_FORK_BINDING_REVIEW_20261205.md" > "$CAP/published_review.md"
test "$(sha256sum "$CAP/published_review.md" | cut -d' ' -f1)" = "$REVIEW_SHA" || { echo "STOP review bytes differ"; exit 2; }
git show "$PUBLISHED:docs/r1/reports/paperc_digits_e2_fork_20261205/PREFLIGHT.md" > "$CAP/published_preflight.md"
test "$(sha256sum "$CAP/published_preflight.md" | cut -d' ' -f1)" = "$PREFLIGHT_SHA" || { echo "STOP preflight bytes differ"; exit 2; }
git show "$PUBLISHED:docs/r1/proposals/PAPERC_DIGITS_E2_FORK_SPEC_20261205.json" > "$SPEC"
test "$(sha256sum "$SPEC" | cut -d' ' -f1)" = "$SPEC_SHA" || { echo "STOP published spec bytes differ"; exit 2; }
if [ -f "$SRC/fork_spec_ec2fb159.json" ]; then
  cmp "$SPEC" "$SRC/fork_spec_ec2fb159.json" || { echo "STOP external spec copy differs"; exit 2; }
fi
git show "$PUBLISHED:docs/r1/PLAN.md" > "$CAP/published_PLAN.md"
grep -q '^| R1-PAPERC-E2-FORK-A ' "$CAP/published_PLAN.md" || { echo "STOP preparation row absent"; exit 2; }
grep -q '^| R1-PAPERC-E2-FORK-LAUNCH ' "$CAP/published_PLAN.md" || { echo "STOP launch row absent"; exit 2; }
for h in "$NOTE_SHA" "$SPEC_SHA" "$REVIEW_SHA" "$PREFLIGHT_SHA"; do
  grep -q "$h" "$CAP/published_PLAN.md" || { echo "STOP PLAN row does not bind $h"; exit 2; }
done
grep -q '^Verdict: ACCEPTED$' "$CAP/published_review.md" || { echo "STOP review verdict"; exit 2; }
grep -q "^Code-Commit: $PAPER_SHA$" "$CAP/published_review.md" || { echo "STOP review code"; exit 2; }
grep -q "^Spec-SHA256: $SPEC_SHA$" "$CAP/published_review.md" || { echo "STOP review spec"; exit 2; }
for line in "^Verdict: ACCEPTED$" "^Code-Commit: $PAPER_SHA$" "^Spec-SHA256: $SPEC_SHA$" \
            "^Attempt-ID: $ATTEMPT$" '^Manager-Bound: 9600$' '^CPU-Bound: 4344$' \
            '^Dispatch: false$' '^Paper-B-Window: ACCEPTED$'; do
  grep -q "$line" "$CAP/published_preflight.md" || { echo "STOP preflight line: $line"; exit 2; }
done
echo "AUTHORITY_OK published=$PUBLISHED note=$NOTE_SHA spec=$SPEC_SHA"

cd "$HARNESS"
test "$(git rev-parse HEAD)" = "$HARNESS_SHA" || { echo "STOP harness is not the bound commit"; exit 2; }
test -z "$(git status --porcelain)" || { echo "STOP harness is not clean"; exit 2; }
test -z "$(git ls-files --others --ignored --exclude-standard -- src nodes/digits_mlp configs/nodes)" || {
  echo "STOP harness has ignored files in the bound paths"; exit 2; }
echo "HARNESS_OK $HARNESS_SHA"
if [ "${DRY_RUN:-0}" = "1" ]; then
  echo "DRY_RUN_OK $(date -u +%FT%TZ) published=$PUBLISHED paper=$PAPER_SHA harness=$HARNESS_SHA spec=$SPEC_SHA"
  exit 0
fi

echo "--- start server $(date -u +%FT%TZ) ---"
if [ -f "$ADM" ]; then
  cp "$ADM" "$CAP/admission_preexisting.json"
  sha256sum "$CAP/admission_preexisting.json" > "$CAP/admission_preexisting.sha256"
fi
rm -f "$ADM"
(
  exec 9>"$LEASE"
  flock -n 9
  exec taskset -c 0-62 env CUDA_VISIBLE_DEVICES="$GPU" "$SRVBIN" \
    -m "$GGUF" --host 127.0.0.1 --port 18095 -ngl 999 -c 32768 -np 1 --jinja \
    --chat-template-kwargs '{"enable_thinking":false}' \
    --cache-type-k q8_0 --cache-type-v q8_0 --alias gemma4_31b --no-webui
) >> "$LOG/server.log" 2>&1 &
SRV=$!
echo "SERVER_PID=$SRV"
READY_SERVER=0
for _ in $(seq 1 480); do
  if curl -sf --max-time 3 "$U/health" >/dev/null; then READY_SERVER=1; break; fi
  sleep 2
done
if [ "$READY_SERVER" != "1" ]; then echo "STOP server did not become healthy"; exit 5; fi
curl -sf --max-time 5 "$U/health" | tee "$CAP/health.json"; echo
kill -0 "$SRV"
echo "--- server ready $(date -u +%FT%TZ) pid=$SRV ---"
ps -p "$SRV" -o pid,ppid,etime,cmd --no-headers | tee "$CAP/server_ps.txt"
grep Cpus_allowed_list /proc/$SRV/status | tee "$CAP/server_cpus_allowed.txt"
curl -sf --max-time 10 "$U/v1/models" | tee "$CAP/models.json"; echo

python3 - "$SRV" "$ATTEMPT" "$JOB" "$REC/identity.json" <<'PY' | tee "$CAP/identity_build.txt"
import json, os, sys, time
pid = int(sys.argv[1]); attempt = sys.argv[2]; job = sys.argv[3]; out = sys.argv[4]
raw = open(f"/proc/{pid}/stat").read()
start = int(raw.rsplit(")", 1)[1].split()[19])
gguf = "/ceph/dwong/paperc_a03_20261202/models/google_gemma-4-31B-it-Q4_K_M.gguf"
srv = "/ceph/dwong/paperc_a03_20261202/opt/llama.cpp/build/bin/llama-server"
lease = "/ceph/dwong/paperc_a03_20261202/r1_locks/gpu0.lock"
def ident(p):
    st = os.stat(p)
    return {"size": st.st_size, "mtime_ns": st.st_mtime_ns, "inode": st.st_ino}
identity = {
 "attempt_id": attempt,
 "affinity": list(range(63)),
 "base_url": "http://127.0.0.1:18095/v1",
 "checked_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
 "compute_job_id": job,
 "cpu_host": os.uname().nodename,
 "gguf_identity": ident(gguf),
 "gguf_path": gguf,
 "gguf_sha256": "2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75",
 "gpu_uuid": "GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa",
 "lease_path": lease,
 "paper_b_clear": True,
 "proposer_account": "dwong",
 "proposer_host": "deepthought2",
 "remote_port": 18095,
 "route": "R1 deepthought2 local loopback",
 "server_host": "deepthought2",
 "server_identity": ident(srv),
 "server_libraries_sha256": "88cf04cd8ef12bbcb23736d7e53b2b55353a12d0d3cde658e1748a0bb0bfbff4",
 "server_path": srv,
 "server_pid": pid,
 "server_process_started": start,
 "server_settings": {"bind_host": "127.0.0.1", "cache_prompt": False,
   "cache_type_k": "q8_0", "cache_type_v": "q8_0", "context": 32768,
   "enable_thinking": False, "gpu_layers": 999, "jinja": True, "parallel": 1},
 "server_sha256": "1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609",
}
json.dump(identity, open(out, "w"), indent=1, sort_keys=True)
assert start > 0
print("IDENTITY_OK", pid, start)
PY

echo "--- start watcher $(date -u +%FT%TZ) ---"
taskset -c 0-62 env PYTHONPATH="$PAPER/paperC/src" PYTHONDONTWRITEBYTECODE=1 \
  "$VENV/bin/python3" "$PAPER/paperC/scripts/e2_route_watch.py" \
    --receipt "$ADM" \
    --identity "$REC/identity.json" \
    --base-url http://127.0.0.1:18095/v1 \
    --attempt-id "$ATTEMPT" --expected-model gemma4_31b \
    --load-ceiling 64 --affinity-size 63 --interval 3 >> "$LOG/watcher.log" 2>&1 &
WATCH=$!
echo "WATCHER_PID=$WATCH"
READY=0
for _ in $(seq 1 240); do
  if [ -s "$ADM" ] && python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); sys.exit(0 if d.get("route_state")=="ready" else 1)' "$ADM"; then
    READY=1; break
  fi
  sleep 0.5
done
if [ "$READY" != "1" ]; then echo "STOP watcher did not reach ready"; cat "$ADM" 2>/dev/null || true; exit 5; fi
cp "$ADM" "$CAP/admission_ready.json"
sha256sum "$CAP/admission_ready.json" | tee "$CAP/admission_ready.sha256"
echo "READY $(date -u +%FT%TZ)"
sleep 1
grep Cpus_allowed_list /proc/$WATCH/status | tee "$CAP/watcher_affinity.txt"
grep Cpus_allowed_list /proc/$SRV/status | tee "$CAP/server_cpus_allowed_at_ready.txt"
uptime | tee "$CAP/load_at_ready.txt"
nvidia-smi --query-gpu=index,uuid,memory.used,memory.total --format=csv,noheader | tee "$CAP/gpu_at_ready.txt"
nvidia-smi --query-compute-apps=pid,gpu_uuid,used_memory --format=csv,noheader | tee "$CAP/gpu_apps_at_ready.txt"
ps -p "$SRV","$WATCH" -o pid,etime,cmd --no-headers | tee "$CAP/procs_at_ready.txt"

run_runner() {
  local mode=$1 out=$2
  set +e
  cd "$PAPER"
  taskset -c 0-62 env \
    PATH="$VENV/bin:/usr/local/bin:/usr/bin:/bin" \
    OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
    LLAMACPP_BASE_URL=http://127.0.0.1:18095/v1 \
    LLAMACPP_CACHE_PROMPT=false \
    AR_HARNESS_ROOT="$HARNESS" \
    PYTHONPATH="$PAPER:$PAPER/paperC/src" \
    PYTHONDONTWRITEBYTECODE=1 \
    "$VENV/bin/python3" -B -m paperc.e2_fork_run \
      "$mode" "$SPEC" > "$out.out" 2> "$out.err" &
  RUNNER=$!
  echo "$RUNNER" > "$P/RUNNER_PID"
  if [ "$mode" = "--execute" ]; then
    (
      while [ ! -e "$RUN/YIELD" ]; do sleep 5; done
      echo "YIELD_REQUESTED $(date -u +%FT%TZ); sending SIGTERM to runner $RUNNER" >> "$LOG/driver.log"
      kill -TERM "$RUNNER" 2>/dev/null || true
    ) &
    MON=$!
  fi
  wait "$RUNNER"
  local rc=$?
  RUNNER=""
  set -e
  echo "$rc" > "$out.rc"
  echo "--- $mode rc=$rc stdout ---"; cat "$out.out"; echo
  echo "--- $mode stderr ---"; cat "$out.err"; echo
  return 0
}

echo "--- inert preflight under the fresh ready admission $(date -u +%FT%TZ) ---"
run_runner --preflight "$CAP/preflight"
PRC=$(cat "$CAP/preflight.rc")
[ "$PRC" = "0" ] || { echo "STOP preflight rc=$PRC"; exit 6; }
python3 - "$CAP/preflight.out" "$ATTEMPT" "$SPEC" "$PAPER" <<'PY'
import json, sys
out, attempt, spec, paper = sys.argv[1:5]
envelope = json.loads(open(out).read())
assert isinstance(envelope, dict) and set(envelope) == {"result"}, envelope
record = envelope["result"]
assert record.get("dispatch") is False, record
assert record.get("attempt_id") == attempt, record
assert record.get("paper_commit") == "d5892031942b29b5b36e84011f6f3b2b29152466", record
assert record.get("spec_sha256") == "ec2fb159a5ce877e6c3c83be0636d6d65520b3ecb6e88eb2b15177826fe95026", record
assert record.get("manifest_sha256") == "055a64c8f5498fb1298d0ef11809aa9fc947cf3a876754a43648623b455e2d5d", record
print("PREFLIGHT_OK dispatch=false")
PY

echo "--- final authority recheck before execute $(date -u +%FT%TZ) ---"
cd "$PAPER"
sync_main || { echo "STOP published main is not reachable or stale"; exit 6; }
PUBLISHED2=$(git rev-parse refs/remotes/origin/main)
echo "$PUBLISHED2" | tee "$CAP/published_main_at_execute.txt"
git merge-base --is-ancestor "$PAPER_SHA" "$PUBLISHED2" || { echo "STOP executable is not an ancestor of published main"; exit 6; }
test "$(git show "$PUBLISHED2:docs/r1/authorizations/paperc_digits_e2_fork_20261205.md" | sha256sum | cut -d' ' -f1)" = "$NOTE_SHA" || {
  echo "STOP note bytes changed on published main"; exit 6; }
test "$(git show "$PUBLISHED2:docs/r1/proposals/PAPERC_DIGITS_E2_FORK_SPEC_20261205.json" | sha256sum | cut -d' ' -f1)" = "$SPEC_SHA" || {
  echo "STOP spec bytes changed on published main"; exit 6; }
grep -q '^| R1-PAPERC-E2-FORK-LAUNCH ' <(git show "$PUBLISHED2:docs/r1/PLAN.md") || {
  echo "STOP launch row absent on published main"; exit 6; }
for p in "$EXECUTION_ROOT" "$SCRATCH" "$SEALED"; do
  if [ -e "$p" ] || [ -L "$p" ]; then echo "STOP attempt path appeared before execute: $p"; exit 9; fi
done

echo "--- signed execute $(date -u +%FT%TZ) ---"
run_runner --execute "$CAP/execute"
RUN_RC=$(cat "$CAP/execute.rc")
echo "EXECUTE_RC=$RUN_RC"

echo "--- post-run inventory $(date -u +%FT%TZ) ---"
for p in "$EXECUTION_ROOT" "$SEALED"; do
  echo "== $p"
  find "$p" -maxdepth 2 -type f 2>/dev/null | sort | head -120 || true
done | tee "$CAP/post_run_inventory.txt"
python3 - "$EXECUTION_ROOT" "$SEALED" "$RUN_RC" <<'PY' | tee "$CAP/post_run_check.txt" || echo "POST_RUN_CHECK_FAILED" | tee -a "$CAP/post_run_check.txt"
import hashlib, json, os, sys
root, sealed, rc = sys.argv[1], sys.argv[2], int(sys.argv[3])
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()
summary = os.path.join(root, "stage_summary.json")
stop = os.path.join(root, "STOP.json")
out = {"rc": rc, "execution_root_exists": os.path.isdir(root), "sealed_exists": os.path.isdir(sealed)}
if os.path.isfile(summary):
    out["stage_summary"] = json.load(open(summary))
    out["stage_summary_sha256"] = sha(summary)
if os.path.isfile(stop):
    out["stop"] = json.load(open(stop))
    out["stop_sha256"] = sha(stop)
print(json.dumps(out, indent=1, sort_keys=True))
if rc == 0:
    assert out.get("sealed_exists"), "rc=0 but the sealed root is absent"
    assert out.get("stage_summary", {}).get("status") in ("COMPLETE", "EMPTY_ROSTER"), out
else:
    assert out.get("stop") or out.get("execution_root_exists") is False, out
PY
sha256sum "$CAP/execute.out" "$CAP/execute.err" "$CAP/preflight.out" "$CAP/admission_ready.json" \
  "$REC/identity.json" > "$CAP/RESULT.sha256" 2>/dev/null || true
echo "FORK_LAUNCH_DONE $(date -u +%FT%TZ) rc=$RUN_RC"
exit "$RUN_RC"
