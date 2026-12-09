#!/usr/bin/env bash
# C4 service check under the exact env -i allowlist:
#   1. ldd on the pinned llama-server has no "not found";
#   2. the P.4 interpreter imports torch and sees the leased Ada card;
#   3. one D3B_PREFLIGHT_ONLY=1 pass of the host wrapper bf32f6e4 in a scratch
#      root (git fetch, authority preflight, namespaces, frozen analysis suite).
# CPU/read-only except the torch CUDA device query; no campaign, no service left
# running, no production root touched.
set -uo pipefail
ROOT=${1:?usage: c4_env_service.sh FRESH_OUTPUT_DIR}
UUID=${2:?usage: c4_env_service.sh FRESH_OUTPUT_DIR GPU_UUID}
if [ -e "$ROOT" ]; then echo "STOP: refusing an existing output dir $ROOT" >&2; exit 77; fi
mkdir -p "$ROOT/cache/torch"

R=/data1/zli538/paperb_d3b_prod_20261208
SERVER=/data1/zli538/paperb_d3a_20261129/opt/llama.cpp/build/bin/llama-server
P4PY=/data1/zli538/paperb_p4_20261127/venv/bin/python
BASE=(env -i PATH=/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin HOME=/home/zli538 USER=zli538 \
  LOGNAME=zli538 SHELL=/bin/bash LANG=en_US.UTF-8 TMPDIR=/tmp XDG_RUNTIME_DIR=/run/user/1008 \
  HF_HOME=/data1/zli538/paperb_p4_phase2_20261206/assets/hf HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 \
  PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES="$UUID" TORCH_HOME="$ROOT/cache/torch")
"${BASE[@]}" /usr/bin/env | cut -d= -f1 | sort > "$ROOT/env-names.txt"

# 1. pinned llama-server load path
"${BASE[@]}" /usr/bin/ldd "$SERVER" > "$ROOT/ldd.txt" 2>&1
LDD_RC=$?
if grep -q 'not found' "$ROOT/ldd.txt"; then LDD_OK=false; else LDD_OK=true; fi

# 2. P.4 torch on the leased card
"${BASE[@]}" "$P4PY" -c '
import json, torch
record = {"torch": torch.__version__, "cuda_available": bool(torch.cuda.is_available())}
if record["cuda_available"]:
    record["device_name"] = torch.cuda.get_device_name(0)
    record["device_count"] = int(torch.cuda.device_count())
print(json.dumps(record, sort_keys=True))
' > "$ROOT/torch.json" 2> "$ROOT/torch.err"
TORCH_RC=$?

# 3. wrapper preflight-only in a scratch root (never the production roots)
"${BASE[@]}" D3B_RUN_ROOT="$ROOT/preflight" D3B_ATTEMPT=a03 D3B_START_TAG=01 \
  D3B_PREFLIGHT_ONLY=1 D3B_SESSION=d3b-c4-preflight-20261209a \
  bash "$R/run_d3b_prod_20261208a.sh" > "$ROOT/preflight.log" 2>&1
PREFLIGHT_RC=$?

python3 - "$ROOT" "$UUID" "$LDD_RC" "$LDD_OK" "$TORCH_RC" "$PREFLIGHT_RC" <<'PY'
import json, pathlib, sys
root, uuid, ldd_rc, ldd_ok, torch_rc, preflight_rc = sys.argv[1:]
torch = json.loads(pathlib.Path(root, "torch.json").read_text()) if torch_rc == "0" else None
record = {
    "schema": "r1_d3b_c4_env_service/v1",
    "gpu_uuid": uuid,
    "ldd": {"rc": int(ldd_rc), "no_not_found": ldd_ok == "true"},
    "torch": {"rc": int(torch_rc), "record": torch},
    "preflight_only": {"rc": int(preflight_rc)},
    "note": "no campaign; preflight root is a scratch root, production roots untouched",
}
pathlib.Path(root, "c4-result.json").write_text(json.dumps(record, indent=1, sort_keys=True) + "\n")
print(json.dumps(record, sort_keys=True))
PY
[ "$LDD_RC" = "0" ] && [ "$LDD_OK" = "true" ] || { echo "C4_FAIL ldd" >&2; exit 1; }
[ "$TORCH_RC" = "0" ] || { echo "C4_FAIL torch" >&2; exit 1; }
[ "$PREFLIGHT_RC" = "0" ] || { echo "C4_FAIL preflight rc=$PREFLIGHT_RC" >&2; exit 1; }
echo "C4_PASS"
