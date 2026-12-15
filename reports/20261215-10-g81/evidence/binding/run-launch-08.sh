#!/usr/bin/env bash
# compute/20261213-10 phase 8 - D.3c engineering smoke attempt 8 (launch-08), after "D.3c launch-08 go".
# Stable remote name: d3c-smoke-launch-08-20261215a. One invocation, no retry.
# On ANY driver exit or termination signal the EXIT/signal trap POSTs /release to the bound
# TASL-7 proposer watchdog (X-D3C-Release-Token), preserving the driver exit code.
set -uo pipefail
R=/home/dowling/r1_tracks/d3c_smoke_20261213a
PAPER=$R/launch-08/paper
HARNESS=$R/launch-08/harness
PY=/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3
C=$R/launch-binding/launch08
ATT=$R/attempts/d3c-smoke-20261213b
OUT=$ATT/launch-08
LOG=$ATT/launch-08.driver.log
NOTE=$R/launch-binding/from-main-D3C_SMOKE_AUTHORIZATION_20261213.md
ADD=${ADD:-$C/ADDENDUM_D3C_20261215I.md}
NOTE_SHA=519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440
LAUNCH=$C/launch-08.json
RUNTIME=$C/runtime-08.json
LAUNCH_SHA=8833c8849e21d92e21913c79d101100e972ee9f3096e29086bcaa7e7eaeacdf2
RUNTIME_SHA=7d41d8b7e4fa49981f5cdc45b4144f87c3de470f4abe84755c9b486c3f6abecd
WATCHDOG_SHA=747f7cc8cbf7b488233fefc71f95d654445cd09ba03580e616eb8d6fcea38209
RELEASE_URL=http://100.106.74.50:8097/release
TOKEN_FILE=/home/dowling/r1_tracks/d3c_smoke_20261213a/runtime/d3c-proposer-release-token.launch08.txt
release_proposer() {
  mkdir -p "$ATT" || true
  python3 - "$RELEASE_URL" "$TOKEN_FILE" "$ATT/launch-08.release-response.json" "$ATT/launch-08.release.log" <<'PY' || true
import json, sys, time, urllib.request
url, token_file, out, log = sys.argv[1:5]
def record(payload, line):
    open(out, "w").write(json.dumps(payload, sort_keys=True) + "\n")
    with open(log, "a") as fh:
        fh.write(line + "\n")
try:
    token = open(token_file, encoding="utf-8").read().strip()
except OSError as exc:
    record({"status": "FAILED", "error": f"token_file: {type(exc).__name__}: {exc}"},
           f"release error=token_file {type(exc).__name__} ts={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}")
    raise SystemExit(1)
if not token:
    record({"status": "FAILED", "error": "empty release token"},
           f"release error=empty_token ts={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}")
    raise SystemExit(1)
req = urllib.request.Request(url, data=b"{}", method="POST",
                             headers={"Content-Type": "application/json",
                                      "X-D3C-Release-Token": token})
try:
    with urllib.request.urlopen(req, timeout=40) as response:
        payload = response.read().decode("utf-8")
        code = response.status
    parsed = json.loads(payload)
except Exception as exc:
    record({"status": "FAILED", "error": f"{type(exc).__name__}: {exc}"},
           f"release error={type(exc).__name__} ts={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}")
    raise SystemExit(1)
record(parsed, f"release http={code} status={parsed.get('status')} ts={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}")
raise SystemExit(0 if code == 200 and parsed.get("status") == "RELEASED" else 1)
PY
}
on_exit() {
  local rc=$?
  trap - EXIT INT TERM HUP
  echo "[$(date -u +%FT%TZ)] wrapper exit rc=$rc; POST /release to proposer watchdog"
  release_proposer
  echo "[$(date -u +%FT%TZ)] release call finished; preserving driver rc=$rc"
  exit "$rc"
}
trap on_exit EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
trap 'exit 129' HUP
: "${ADD_SHA:?set ADD_SHA to the published addendum I sha256}"
mkdir -p "$ATT"
exec > >(tee -a "$LOG") 2>&1
echo "[$(date -u +%FT%TZ)] remote-name=d3c-smoke-launch-08-20261215a task=compute/20261213-10 phase=8 host=TASL-2 attempt=launch-08"
echo "[$(date -u +%FT%TZ)] interpreter=$PY"
sha256sum "$NOTE" "$ADD" "$LAUNCH" "$RUNTIME" || exit 2
[ "$(sha256sum "$NOTE" | cut -d' ' -f1)" = "$NOTE_SHA" ] || { echo "STOP: note hash" >&2; exit 2; }
[ "$(sha256sum "$ADD" | cut -d' ' -f1)" = "$ADD_SHA" ] || { echo "STOP: addendum hash" >&2; exit 2; }
[ "$(sha256sum "$LAUNCH" | cut -d' ' -f1)" = "$LAUNCH_SHA" ] || { echo "STOP: launch-08 hash" >&2; exit 2; }
[ "$(sha256sum "$RUNTIME" | cut -d' ' -f1)" = "$RUNTIME_SHA" ] || { echo "STOP: runtime-08 hash" >&2; exit 2; }
if [ -e "$OUT" ] || [ -L "$OUT" ]; then echo "[$(date -u +%FT%TZ)] STOP: attempt root exists" >&2; exit 2; fi
cd "$PAPER" || exit 2
AR_HARNESS_ROOT="$HARNESS" PYTHONPATH="$PAPER" PYTHONDONTWRITEBYTECODE=1 COPYFILE_DISABLE=1 \
  "$PY" -m r1.c3.d3c_smoke \
    --note "$NOTE" --note-sha256 "$NOTE_SHA" \
    --binding "$ADD" --binding-sha256 "$ADD_SHA" \
    --launch "$LAUNCH" --runtime "$RUNTIME" \
    --out-root "$OUT"
RC=$?
echo "$RC" > "$ATT/launch-08.exit"
echo "[$(date -u +%FT%TZ)] driver rc=$RC"
exit $RC
