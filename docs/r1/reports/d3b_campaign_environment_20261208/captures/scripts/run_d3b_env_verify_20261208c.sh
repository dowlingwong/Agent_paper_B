#!/usr/bin/env bash
# compute/20261208-01 (8 Dec 2026): R1-D3B-ENV post-install verification receipt.
# The overlay was installed in attempt b (d3b-env-install-20261208b); this attempt
# verifies it and writes r1_d3b_campaign_environment/v1 without reinstalling.
set -uo pipefail

BASE=/data1/zli538/paperb_d3b_dev_replay_20261208
RUN=$BASE/d3b-env-install-20261208c
B=$BASE/d3b-env-install-20261208b
CODE=$BASE/code-12789891
SHIM=/data1/zli538/paperb_d3a_20261129/pydeps_audit_ada
VENV=/data1/zli538/paperb_d3a_20261129/venv
PY=$VENV/bin/python
UV=/home/zli538/.local/bin/uv
OVERLAY=/data1/zli538/paperb_d3a_20261129/pydeps_d3b_overlay_20261208
LOCK_SHA=d0c167878bebf28b80979f18657f1c6d5ebdec22c944a4cc08560f137fc1ba06
IN_SHA=6a6a69e5e74676f005acdec4d714c53e80cff18dee698fc00ab71d8c4184c805
FREEZE_SHA=4dea727f9797d727a09f59cec07f199a0c2324afad9c25de76a0a8871c9930f6
INTERP_SHA=89b2f5166fb529c259aedd43e5f718c60e35d58e630cb40ae6accb48fc4f961a
SHIM_TREE_SHA=b69a44d009d204c44f6c066b630c11a7e7ec96364f421d236fd7be76ec6c0804
HARNESS=/data1/zli538/paperb_p4_20261127/harness
ASSETS=/data1/zli538/paperb_p4_phase2_20261206/assets
A3=/data1/zli538/paperb_d3b_smoke_20261208/env-lock-20261208b/a3_repro/arms_t1_20261206/a3/A3
A3_RECEIPT_SHA=7a97751e2c82c61e177e20b764cb79f302b31350fb1595d734e46bcfe192b3dc

mkdir -p "$RUN"
exec > >(tee -a "$RUN/driver.log") 2>&1
status() { printf '%s\n' "$*" > "$RUN/status"; }
status "RUNNING $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "D3BENVVERIFY_START $(date -u +%Y-%m-%dT%H:%M:%SZ) host=$(hostname) user=$(id -un) run=$RUN"

fail=0
[[ -d "$OVERLAY" ]] || { echo "D3BENVVERIFY_FAIL missing overlay"; fail=1; }
[[ -d "$B" ]] || { echo "D3BENVVERIFY_FAIL missing install attempt b"; fail=1; }
[[ "$(sha256sum "$B/requirements.lock" | cut -d' ' -f1)" == "$LOCK_SHA" ]] || { echo "D3BENVVERIFY_FAIL lock sha"; fail=1; }
[[ "$(sha256sum "$B/requirements.in" | cut -d' ' -f1)" == "$IN_SHA" ]] || { echo "D3BENVVERIFY_FAIL requirements.in sha"; fail=1; }
[[ "$(sha256sum "$PY" | cut -d' ' -f1)" == "$INTERP_SHA" ]] || { echo "D3BENVVERIFY_FAIL interpreter sha"; fail=1; }
[[ "$(sha256sum "$B/a3_reproduction_traindev.json" | cut -d' ' -f1)" == "$A3_RECEIPT_SHA" ]] || { echo "D3BENVVERIFY_FAIL A3 receipt sha"; fail=1; }
if [[ $fail -ne 0 ]]; then status "EXIT=3 PREFLIGHT $(date -u +%Y-%m-%dT%H:%M:%SZ)"; echo "D3BENVVERIFY_EXIT=3"; exit 3; fi

"$UV" pip freeze --python "$PY" > "$RUN/freeze.txt" 2> "$RUN/freeze.err"
freeze=$(sha256sum "$RUN/freeze.txt" | cut -d' ' -f1)
echo "FREEZE=$freeze"
[[ "$freeze" == "$FREEZE_SHA" ]] || { echo "D3BENVVERIFY_FAIL freeze differs"; fail=1; }
( cd "$SHIM" && find . -type f ! -path '*/__pycache__/*' -print0 | sort -z | xargs -0 sha256sum | sha256sum ) > "$RUN/shim-tree.txt"
shimgot=$(cut -d' ' -f1 "$RUN/shim-tree.txt")
echo "SHIM_TREE_SHA=$shimgot"
[[ "$shimgot" == "$SHIM_TREE_SHA" ]] || { echo "D3BENVVERIFY_FAIL shim tree"; fail=1; }
if [[ $fail -ne 0 ]]; then status "EXIT=3 PREFLIGHT_STATE $(date -u +%Y-%m-%dT%H:%M:%SZ)"; echo "D3BENVVERIFY_EXIT=3"; exit 3; fi

# Exact campaign PYTHONPATH: shim first, overlay second. Run the verifier from
# stdin so sys.path[0] is the checkout cwd, not the verifier's directory.
export PYTHONPATH="$SHIM:$OVERLAY"
export AR_HARNESS_ROOT="$HARNESS"
export HF_HOME="$ASSETS/hf"
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
( cd "$CODE" && "$PY" -B - --overlay "$OVERLAY" --a3 "$A3" --out "$RUN/env-receipt.json" \
    --a3-receipt "$B/a3_reproduction_traindev.json" < "$RUN/verify_env.py" )
verify_rc=$?
echo "VERIFY_RC=$verify_rc"
[[ $verify_rc -eq 0 ]] || { echo "D3BENVVERIFY_FAIL verify rc=$verify_rc"; fail=1; }

# Evidence of the install attempt and its byte-identical environment checks.
python3 - "$RUN" "$B" "$OVERLAY" "$LOCK_SHA" "$IN_SHA" "$FREEZE_SHA" "$SHIM_TREE_SHA" "$A3_RECEIPT_SHA" > "$RUN/install-evidence.json" <<'PY'
import hashlib, json, sys
from pathlib import Path
run, b, overlay, lock, req, freeze, shim, a3 = sys.argv[1:9]
run, b, overlay = Path(run), Path(b), Path(overlay)
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
out = {
    "schema": "r1_d3b_campaign_environment_install/v1",
    "install_run": str(b),
    "verify_run": str(run),
    "overlay_path": str(overlay),
    "requirements_lock_sha256": lock,
    "requirements_in_sha256": req,
    "campaign_venv_freeze_sha256": freeze,
    "audit_shim_tree_sha256": shim,
    "a3_reproduction_receipt_sha256": a3,
    "install_stdout_sha256": sha(b / "install.out") if (b / "install.out").is_file() else None,
    "install_stderr_sha256": sha(b / "install.err") if (b / "install.err").is_file() else None,
    "freeze_before_sha256": sha(b / "freeze-before.txt") if (b / "freeze-before.txt").is_file() else None,
    "freeze_after_sha256": sha(b / "freeze-after.txt") if (b / "freeze-after.txt").is_file() else None,
    "shim_tree_before_sha256": sha(b / "shim-tree-before.txt") if (b / "shim-tree-before.txt").is_file() else None,
    "shim_tree_after_sha256": sha(b / "shim-tree-after.txt") if (b / "shim-tree-after.txt").is_file() else None,
}
print(json.dumps(out, sort_keys=True, indent=2))
PY
[[ $? -eq 0 ]] || { echo "D3BENVVERIFY_FAIL install evidence"; fail=1; }

# Require the receipt itself to carry the binding fields.
python3 - "$RUN/env-receipt.json" <<'PY'
import json, sys
r = json.load(open(sys.argv[1]))
assert r["schema"] == "r1_d3b_campaign_environment/v1"
assert r["overlay"]["tree_sha256"]
assert len(r["overlay"]["distributions"]) == 8
assert len(r["tokenizers"]) == 6
assert r["a3"]["finite"] is True and r["a3"]["prediction_shape"] == [2, 12]
assert r["a3"].get("reproduction_receipt_sha256") == "7a97751e2c82c61e177e20b764cb79f302b31350fb1595d734e46bcfe192b3dc"
assert r["executable_sha256"] == "89b2f5166fb529c259aedd43e5f718c60e35d58e630cb40ae6accb48fc4f961a"
print("RECEIPT_FIELDS_OK")
PY
[[ $? -eq 0 ]] || { echo "D3BENVVERIFY_FAIL receipt fields"; fail=1; }

( cd "$RUN" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS )
if [[ $fail -ne 0 ]]; then status "EXIT=2 $(date -u +%Y-%m-%dT%H:%M:%SZ)"; echo "D3BENVVERIFY_EXIT=2"; exit 2; fi
status "EXIT=0 DONE $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "D3BENVVERIFY_EXIT=0"
