#!/bin/bash
set -euo pipefail
umask 077
SCRATCH="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRATCH"
exec >> "$SCRATCH/pilot.log" 2>&1
echo "=== pilot launch $(date -u +%FT%TZ) ==="
test "$(hostname -s)" = "TASL-7"
test ! -e "$SCRATCH/out"
test ! -e "$SCRATCH/wrapper-receipt"
test ! -e "$SCRATCH/d3c_admission_state.json"

LEASE_START_NS=$(date +%s%N)
LEASE_START_UTC=$(date -u +%FT%TZ)
exec 8>>/home/dowling/r1_locks/cpus-4-7.lock
flock -n 8
exec 9>>/home/dowling/r1_locks/gpu0.lock
flock -n 9
printf '%s %s\n' "$$" "$LEASE_START_NS" > lease.start
finish() {
  local rc=$?
  set +e
  trap - EXIT
  flock -u 9 || true
  flock -u 8 || true
  local end_ns end_utc held_s
  end_ns=$(date +%s%N)
  end_utc=$(date -u +%FT%TZ)
  held_s=$(python3 -c "print(($end_ns-$LEASE_START_NS)/1e9)")
  printf '{"rc":%s,"start_ns":%s,"end_ns":%s,"held_s":%s,"start_utc":"%s","end_utc":"%s"}\n' \
    "$rc" "$LEASE_START_NS" "$end_ns" "$held_s" "$LEASE_START_UTC" "$end_utc" > lease.end
  exit "$rc"
}
trap finish EXIT

# --- deployment checks (deployed repo HEAD 395783f8d, wrapper/verifier e204815) ---
DEPLOY_START_NS=$(date +%s%N)
test "$(git -C repo rev-parse HEAD)" = "395783f8d43a9c5d87d6ddd41cc095f15c4a5abe"
test -z "$(git -C repo status --porcelain=v1)"
git -C repo fetch origin main
ORIGIN_MAIN=$(git -C repo rev-parse origin/main)
PLAN_COMMIT=$(git -C repo log -1 --format=%H origin/main -- docs/r1/PLAN.md)
test "$PLAN_COMMIT" = "3c2aeae8bccafa124b7fd19142f0010e8a2bc41a"
echo "$ORIGIN_MAIN" > origin_main.txt
echo "$PLAN_COMMIT" > plan_commit.txt
git -C repo show "$PLAN_COMMIT:docs/r1/PLAN.md" | sha256sum | cut -d' ' -f1 > plan_sha256.txt
test "$(cat plan_sha256.txt)" = "2038aa642434301ab47d0bfe10b792c3f5cb4a81ddd69a9890d94ba3a9803340"
echo "e442373d7c5b42c741759a862daa7499ea46c3073192c2db3bfe80f253539337  tools/sgd_dl_pilot_wrapper.py" | sha256sum -c -
echo "ab99002b98434d56b73b46acc7d9dcbdf1abb1fd4a4d5b6b503f0c86480d28be  tools/sgd_dl_pilot_verify.py" | sha256sum -c -
echo "7cb9b75711c8c64153f5971da2125677b75d8c0f2d6b46c826af5f0ba13c26d2  repo/r1/c3/sgd_dl_pilot.py" | sha256sum -c -
echo "9fa712b57048b175bf5e2fd2cd1d4a394b9ea70b7a20b3af297bcde603def61d  repo/r1/c3/sgd_dl_restore.py" | sha256sum -c -
DEPLOY_END_NS=$(date +%s%N)
python3 - "$SCRATCH" "$DEPLOY_START_NS" "$DEPLOY_END_NS" <<'PY'
import json, pathlib, sys
s = pathlib.Path(sys.argv[1])
doc = {
    "deployed_head": "395783f8d43a9c5d87d6ddd41cc095f15c4a5abe",
    "origin_main": (s / "origin_main.txt").read_text().strip(),
    "plan_commit": (s / "plan_commit.txt").read_text().strip(),
    "plan_sha256": (s / "plan_sha256.txt").read_text().strip(),
    "wrapper_sha256": "e442373d7c5b42c741759a862daa7499ea46c3073192c2db3bfe80f253539337",
    "verifier_sha256": "ab99002b98434d56b73b46acc7d9dcbdf1abb1fd4a4d5b6b503f0c86480d28be",
    "pilot_sha256": "7cb9b75711c8c64153f5971da2125677b75d8c0f2d6b46c826af5f0ba13c26d2",
    "restore_sha256": "9fa712b57048b175bf5e2fd2cd1d4a394b9ea70b7a20b3af297bcde603def61d",
    "deploy_verify_wall_s": (int(sys.argv[3]) - int(sys.argv[2])) / 1e9,
}
(s / "deployment.json").write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
PY

# --- training-only CIFAR staging inside the lease ---
SRC=/home/dowling/r1_tracks/t1_tasl/data/mlab_cifar10/torchvision_raw/cifar-10-batches-py
STAGE_START_NS=$(date +%s%N)
mkdir train
for i in 1 2 3 4 5; do
  test -f "$SRC/data_batch_$i"
  test ! -L "$SRC/data_batch_$i"
  cp "$SRC/data_batch_$i" "train/data_batch_$i"
  chmod 0444 "train/data_batch_$i"
done
cat > train.md5 <<'EOF'
c99cafc152244af753f735de768cd75f  train/data_batch_1
d4bba439e000b95fd0a9bffe97cbabec  train/data_batch_2
54ebc095f3ab1f0389bbae665268c751  train/data_batch_3
634d18415352ddfa80567beed471001a  train/data_batch_4
482c414d41f54cd18b22e5b47cb7c3cb  train/data_batch_5
EOF
cat > train.sha256 <<'EOF'
54636561a3ce25bd3e19253c6b0d8538147b0ae398331ac4a2d86c6d987368cd  train/data_batch_1
766b2cef9fbc745cf056b3152224f7cf77163b330ea9a15f9392beb8b89bc5a8  train/data_batch_2
0f00d98ebfb30b3ec0ad19f9756dc2630b89003e10525f5e148445e82aa6a1f9  train/data_batch_3
3f7bb240661948b8f4d53e36ec720d8306f5668bd0071dcb4e6c947f78e9682b  train/data_batch_4
d91802434d8376bbaeeadf58a737e3a1b12ac839077e931237e0dcd43adcb154  train/data_batch_5
EOF
md5sum -c train.md5
sha256sum -c train.sha256
test ! -e train/test_batch
test ! -e train/batches.meta
test "$(find train -maxdepth 1 -type f | wc -l)" -eq 5
for f in train/*; do test ! -L "$f"; done
STAGE_END_NS=$(date +%s%N)
python3 - "$SCRATCH" "$STAGE_START_NS" "$STAGE_END_NS" <<'PY'
import json, pathlib, sys, hashlib
s = pathlib.Path(sys.argv[1])
files = []
for i in range(1, 6):
    p = s / "train" / f"data_batch_{i}"
    raw = p.read_bytes()
    files.append({"name": p.name, "bytes": len(raw),
                  "md5": hashlib.md5(raw, usedforsecurity=False).hexdigest(),
                  "sha256": hashlib.sha256(raw).hexdigest()})
doc = {
    "source": "/home/dowling/r1_tracks/t1_tasl/data/mlab_cifar10/torchvision_raw/cifar-10-batches-py",
    "destination": str(s / "train"),
    "files": files,
    "test_batch_staged": False,
    "batches_meta_staged": False,
    "symlinks": False,
    "wall_s": (int(sys.argv[3]) - int(sys.argv[2])) / 1e9,
    "start_ns": int(sys.argv[2]),
    "end_ns": int(sys.argv[3]),
}
(s / "staging.json").write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
PY

# --- live resource / lease checks ---
export PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 PYTHONHASHSEED=0
unset PYTHONPATH PYTHONHOME CUDA_VISIBLE_DEVICES || true
export CUBLAS_WORKSPACE_CONFIG=:4096:8
export CUDA_VISIBLE_DEVICES="GPU-ab72fb4a-f3de-6e37-f03b-4b92654babb1"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
PY=/home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python
test -x "$PY"
timeout 5 nvidia-smi --query-gpu=uuid --format=csv,noheader > gpu.uuid
test "$(cat gpu.uuid)" = "$CUDA_VISIBLE_DEVICES"
timeout 5 nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits > gpu_free_mib.txt
test "$(cat gpu_free_mib.txt)" -ge 21000
timeout 5 nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader > gpu_before_apps.csv
test ! -s gpu_before_apps.csv
awk '/MemAvailable/ {print $2}' /proc/meminfo > memavailable_kb.txt
test "$(cat memavailable_kb.txt)" -ge 16777216
df -Pk "$SCRATCH" | awk 'NR==2{print $4}' > disk_free_kb.txt
test "$(cat disk_free_kb.txt)" -ge 5662310
python3 - "$SCRATCH" <<'PY'
import json, pathlib, sys
s = pathlib.Path(sys.argv[1])
doc = {
    "host": "TASL-7",
    "cpu_set": "4-7",
    "cpu_lock": "/home/dowling/r1_locks/cpus-4-7.lock",
    "gpu_lock": "/home/dowling/r1_locks/gpu0.lock",
    "gpu_uuid": (s / "gpu.uuid").read_text().strip(),
    "gpu_free_mib": int((s / "gpu_free_mib.txt").read_text().strip()),
    "foreign_compute_apps": 0,
    "mem_available_kb": int((s / "memavailable_kb.txt").read_text().strip()),
    "disk_free_kb": int((s / "disk_free_kb.txt").read_text().strip()),
    "cgroup_memory_max": "8G",
    "cgroup_memory_swap_max": "0",
    "gpu_memory_ceiling_mib": 2048,
    "task_timeout_s": 1800,
    "watchdog_timeout_s": 1830,
    "paid_or_external_calls": 0,
}
(s / "resources.json").write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
PY

# --- admission record v3 immediately before submission ---
python3 - "$SCRATCH" <<'PY'
import datetime, hashlib, importlib.util, json, os, pathlib, subprocess, sys
s = pathlib.Path(sys.argv[1])
spec = importlib.util.spec_from_file_location("wrapper_mod", s / "tools/sgd_dl_pilot_wrapper.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
plan_commit, plan_sha = mod._current_plan_binding(s / "repo")
authoritative, manifest = mod._science_queue_binding(s / "science-queue")
if any(v["science_decision"].strip().upper() == "ACCEPT" for v in authoritative.values()):
    raise SystemExit("D3C_ACCEPT_PRESENT")
if any("ACCEPT" == v["science_decision"].strip().upper() for v in authoritative.values()):
    raise SystemExit("D3C_ACCEPT_PRESENT")
plan_text = subprocess.check_output(
    ["git", "-C", str(s / "repo"), "show", f"{plan_commit}:docs/r1/PLAN.md"], text=True)
d3c_plan_row = any(("R1-D3C-144" in line or "R1-D3C-STAGE" in line) for line in plan_text.splitlines())
if d3c_plan_row:
    raise SystemExit("D3C_PLAN_ROW_PRESENT")
cases = [{"science_case": cid, "science_decision": v["science_decision"],
          "science_verdict_sha256": v["science_verdict_sha256"]}
         for cid, v in sorted(authoritative.items())]
state = {
    "schema": "sgd_dl_pilot_d3c_admission/v3",
    "checked_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "d3c_stage_accept": False,
    "d3c_plan_row": False,
    "plan_commit": plan_commit,
    "plan_sha256": plan_sha,
    "science_queue_manifest_sha256": manifest,
    "d3c_cases": cases,
    "source": "TASL-7 deployed repo origin/main and staged live Science inbox immediately before wrapper launch",
}
raw = json.dumps(state, sort_keys=True, indent=1, allow_nan=False) + "\n"
fd = os.open(s / "d3c_admission_state.json", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
with os.fdopen(fd, "w") as fh:
    fh.write(raw)
print(json.dumps({"generated_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                  "plan_commit": plan_commit, "plan_sha256": plan_sha,
                  "science_queue_manifest_sha256": manifest,
                  "d3c_cases": len(cases), "cases": cases}, sort_keys=True))
PY

# --- one wrapper invocation under 8 GiB cgroup scope, one 4090 lease ---
WRAP_START_UTC=$(date -u +%FT%TZ)
set +e
systemd-run --user --scope -p MemoryMax=8G -p MemorySwapMax=0 -- \
  taskset -c 4-7 "$PY" -B "$SCRATCH/tools/sgd_dl_pilot_wrapper.py" \
    --repo "$SCRATCH/repo" --out "$SCRATCH/out" --roots 64 \
    --train-dir "$SCRATCH/train" --device cuda \
    --commit 395783f8d43a9c5d87d6ddd41cc095f15c4a5abe \
    --d3c-state "$SCRATCH/d3c_admission_state.json" \
    --science-queue-dir "$SCRATCH/science-queue" \
    --receipt-dir "$SCRATCH/wrapper-receipt" \
    --python "$PY" \
    --task-timeout-s 1800 --watchdog-timeout-s 1830 --kill-grace-s 10 \
    > "$SCRATCH/wrapper.stdout" 2> "$SCRATCH/wrapper.stderr"
wrc=$?
set -e
echo "$wrc" > wrapper.rc
WRAP_END_UTC=$(date -u +%FT%TZ)
echo "$WRAP_START_UTC" > wrap_start_utc.txt
echo "$WRAP_END_UTC" > wrap_end_utc.txt

# --- post-run verification (no retry, no resubmission) ---
vrc=0
if [ -d "$SCRATCH/out" ] && [ -f "$SCRATCH/tools/sgd_dl_pilot_verify.py" ]; then
  if [ -f "$SCRATCH/wrapper-receipt/STOP_WRAPPER.json" ]; then EXPECT=yes; else EXPECT=no; fi
  set +e
  "$PY" -B "$SCRATCH/tools/sgd_dl_pilot_verify.py" \
    --out "$SCRATCH/out" --roots 64 \
    --json-out "$SCRATCH/classification.json" \
    --manifest-out "$SCRATCH/trace_manifest.json" \
    --expect-stop-wrapper "$EXPECT" \
    > "$SCRATCH/verify.stdout" 2> "$SCRATCH/verify.stderr"
  vrc=$?
  set -e
fi
echo "$vrc" > verify.rc
timeout 5 nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader > gpu_after_apps.csv || true
if [ "$wrc" -ne 0 ]; then finish_rc=$wrc; elif [ "$vrc" -ne 0 ]; then finish_rc=$vrc; else finish_rc=0; fi
echo "$finish_rc" > run.rc
echo "=== pilot done $(date -u +%FT%TZ) wrapper_rc=$wrc verify_rc=$vrc ==="
exit "$finish_rc"
