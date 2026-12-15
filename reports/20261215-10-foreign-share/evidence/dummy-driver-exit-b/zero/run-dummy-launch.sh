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
