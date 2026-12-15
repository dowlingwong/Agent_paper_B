#!/usr/bin/env bash
# compute/20261213-10: dummy-driver-exit test of the D.3c proposer auto-release
# watchdog + launch-wrapper EXIT trap. Engineering only: no GPU, model, lease,
# sidecar, campaign or protected read. Stable remote name:
# d3c-release-watchdog-test-20261215b.
set -euo pipefail

ROOT=/home/dowling/r1_tracks/d3c_release_watchdog_test_20261215b
WATCHDOG=/home/dowling/r1_tracks/d3c_release_watchdog_test_20261215b_watchdog.py
LOG=$ROOT/run.log

fail() { echo "STOP: $*" >&2; exit 2; }
note() { echo "[$(date -u +%FT%TZ)] PASS: $*"; }

test ! -e "$ROOT" || fail "root already exists: $ROOT"
test -f "$WATCHDOG" || fail "watchdog script missing: $WATCHDOG"
mkdir -p "$ROOT"
exec > >(tee -a "$LOG") 2>&1
echo "[$(date -u +%FT%TZ)] remote-name=d3c-release-watchdog-test-20261215b task=compute/20261213-10 host=$(hostname)"
echo "watchdog_sha256 $(sha256sum "$WATCHDOG" | awk '{print $1}')"

run_case() {
  local label=$1 driver_rc=$2 port=$3
  local case_root=$ROOT/$label
  local prop=$case_root/proposer
  local lease=$case_root/gpu0.lock
  local token=$case_root/token
  mkdir -p "$prop"
  head -c 32 /dev/urandom | od -An -tx1 | tr -d ' \n' > "$token"
  chmod 600 "$token"

  cat > "$case_root/dummy_proposer.sh" <<'SH'
#!/usr/bin/env bash
set -uo pipefail
OUT=$1
LEASE=$2
mkdir -p "$OUT"
exec 9>"$LEASE"
flock -n 9 || exit 3
python3 - "$OUT/gpu-lease.json" "$$" "$LEASE" <<'PY'
import datetime as dt, json, sys
path, pid, lease = sys.argv[1], int(sys.argv[2]), sys.argv[3]
json.dump({"schema": "d3c_gpu_lease/v1", "host": "TASL-2-dummy", "gpu_uuid": "GPU-dummy",
           "lease_path": lease, "pid": pid, "proposer_pid": None,
           "started_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "ended_utc": None, "held_seconds": None},
          open(path, "w"), sort_keys=True)
PY
setsid python3 -c "import time; time.sleep(300)" dummy_adapter > "$OUT/adapter.log" 2>&1 &
ADAPTER=$!
setsid python3 -c "import time; time.sleep(300)" dummy_llama_server > "$OUT/server.log" 2>&1 &
SERVER=$!
echo "$ADAPTER" > "$OUT/adapter.pid"
echo "$SERVER" > "$OUT/server.pid"
python3 - "$OUT/gpu-lease.json" "$SERVER" <<'PY'
import json, sys
path, pid = sys.argv[1], int(sys.argv[2]); r = json.load(open(path))
r["proposer_pid"] = pid
json.dump(r, open(path, "w"), sort_keys=True)
PY
echo "DUMMY_PROPOSER_READY $(date -u +%FT%TZ)" > "$OUT/READY"
wait "$SERVER" || RC=$?
python3 - "$OUT/gpu-lease.json" <<'PY'
import datetime as dt, json, sys
path = sys.argv[1]; r = json.load(open(path))
end = dt.datetime.now(dt.timezone.utc)
start = dt.datetime.strptime(r["started_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
r["ended_utc"] = end.strftime("%Y-%m-%dT%H:%M:%SZ")
r["held_seconds"] = (end - start).total_seconds()
json.dump(r, open(path, "w"), sort_keys=True)
PY
echo "DUMMY_PROPOSER_EXIT ${RC:-0}" > "$OUT/EXITED"
exit "${RC:-0}"
SH
  chmod +x "$case_root/dummy_proposer.sh"
  "$case_root/dummy_proposer.sh" "$prop" "$lease" > "$case_root/proposer.log" 2>&1 &
  local prop_pid=$!
  for _ in $(seq 1 100); do
    [ -f "$prop/READY" ] && [ -f "$prop/adapter.pid" ] && [ -f "$prop/server.pid" ] && break
    sleep 0.05
  done
  test -f "$prop/READY" || fail "$label dummy proposer did not become ready"
  local adapter_pid server_pid
  adapter_pid=$(cat "$prop/adapter.pid")
  server_pid=$(cat "$prop/server.pid")

  python3 "$WATCHDOG" --proposer-dir "$prop" --lease "$lease" --bind 127.0.0.1 \
    --port "$port" --token-file "$token" --adapter-marker dummy_adapter \
    --server-marker dummy_llama_server > "$case_root/watchdog.log" 2>&1 &
  local wd_pid=$!
  local ready=0
  for _ in $(seq 1 100); do
    if curl -fsS --max-time 2 "http://127.0.0.1:${port}/health" > "$case_root/health.json" 2>/dev/null; then
      ready=1; break
    fi
    sleep 0.05
  done
  test "$ready" = 1 || fail "$label watchdog health did not become ready"

  cat > "$case_root/run-dummy-launch.sh" <<'SH'
#!/usr/bin/env bash
# Dummy launch wrapper: same EXIT-trap release path as the real launch wrapper.
set -uo pipefail
DRIVER_RC=$1
WATCHDOG_URL=$2
TOKEN_FILE=$3
CASE_ROOT=$4
OUT=$CASE_ROOT/driver.exit
release_proposer() {
  local t0=$(date +%s%N)
  local rc=0
  python3 - "$WATCHDOG_URL" "$TOKEN_FILE" "$CASE_ROOT/release-response.json" "$CASE_ROOT/release-wrapper.log" <<'PY' || rc=$?
import json, sys, time, urllib.request
url, token_file, out, log = sys.argv[1:5]
token = open(token_file).read().strip()
body = b"{}"
req = urllib.request.Request(url + "/release", data=body, method="POST",
                             headers={"Content-Type": "application/json",
                                      "X-D3C-Release-Token": token})
try:
    with urllib.request.urlopen(req, timeout=40) as response:
        payload = response.read().decode()
        code = response.status
except Exception as exc:
    payload = json.dumps({"status": "FAILED", "error": f"{type(exc).__name__}: {exc}"}) + "\n"
    code = 599
open(out, "w").write(payload)
open(log, "a").write(f"release http={code} ts={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\n")
sys.exit(0 if code == 200 and json.loads(payload).get("status") == "RELEASED" else 1)
PY
  local t1=$(date +%s%N)
  echo "release_wrapper_rc=$rc elapsed_ms=$(( (t1 - t0) / 1000000 ))" >> "$CASE_ROOT/release-wrapper.log"
}
trap 'RC=$?; echo "$RC" > "$OUT"; release_proposer; exit $RC' EXIT
exit "$DRIVER_RC"
SH
  chmod +x "$case_root/run-dummy-launch.sh"
  local exit_epoch_ns
  exit_epoch_ns=$(date +%s%N)
  local wrc=0
  "$case_root/run-dummy-launch.sh" "$driver_rc" "http://127.0.0.1:${port}" "$token" "$case_root" || wrc=$?
  local after_epoch_ns
  after_epoch_ns=$(date +%s%N)
  local wrapper_elapsed_ms=$(( (after_epoch_ns - exit_epoch_ns) / 1000000 ))
  echo "wrapper_exit_rc=$wrc wrapper_elapsed_ms=$wrapper_elapsed_ms" > "$case_root/timing.txt"

  python3 - "$case_root" "$label" "$driver_rc" "$wrapper_elapsed_ms" "$adapter_pid" "$server_pid" "$prop_pid" <<'PY'
import json, os, sys, time
from pathlib import Path
case_root, label, driver_rc, wrapper_ms, adapter_pid, server_pid, prop_pid = sys.argv[1:]
case_root = Path(case_root)
adapter_pid, server_pid, prop_pid = int(adapter_pid), int(server_pid), int(prop_pid)
def alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    try:
        state = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0]
        return state != "Z"
    except Exception:
        return True
record = json.loads((case_root / "proposer/release-record.json").read_text())
response = json.loads((case_root / "release-response.json").read_text())
lease = json.loads((case_root / "proposer/gpu-lease.json").read_text())
driver_exit = int((case_root / "driver.exit").read_text().strip())
wrapper_log = (case_root / "release-wrapper.log").read_text()
assert driver_exit == int(driver_rc), (driver_exit, driver_rc)
assert response.get("status") == "RELEASED", response
assert record.get("status") == "RELEASED", record
assert record.get("lease_lock_free") is True, record
assert record.get("lease_fallback_written") is False, record
assert not alive(adapter_pid) and not alive(server_pid), (adapter_pid, server_pid)
assert lease.get("ended_utc"), lease
assert isinstance(lease.get("held_seconds"), (int, float)) and lease["held_seconds"] >= 0, lease
elapsed = record["release_elapsed_s"]
assert elapsed < 60, elapsed
assert int(wrapper_ms) < 60000, wrapper_ms
out = {"case": label, "driver_rc": int(driver_rc), "wrapper_exit_rc": driver_exit,
       "driver_rc_preserved": driver_exit == int(driver_rc),
       "wrapper_elapsed_ms": int(wrapper_ms), "release_elapsed_s": elapsed,
       "release_status": record["status"], "lease_lock_free": record["lease_lock_free"],
       "lease_fallback_written": record["lease_fallback_written"],
       "adapter_alive": alive(adapter_pid), "server_alive": alive(server_pid),
       "lease": lease, "record": record, "wrapper_log": wrapper_log.strip()}
(case_root / "RESULT.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
print("CASE_PASS", json.dumps({"case": label, "driver_rc": int(driver_rc),
                               "release_elapsed_s": elapsed, "wrapper_ms": int(wrapper_ms)},
                              sort_keys=True))
PY
  note "$label driver_rc=$driver_rc released in <60s"
}

run_case zero 0 18097
run_case nonzero 7 18098

{
  echo "task compute/20261213-10 proposer auto-release dummy-driver-exit test"
  echo "host $(hostname)"
  echo "finished_utc $(date -u +%FT%TZ)"
} > "$ROOT/run-record.txt"
(cd "$ROOT" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS)
echo "D3C_RELEASE_WATCHDOG_TEST_DONE $(date -u +%FT%TZ)" | tee "$ROOT/DONE"
