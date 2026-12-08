#!/usr/bin/env bash
# compute/20261208-01 (8 Dec 2026): R1-D3B-ENV overlay install + receipt.
# Authority: PLAN §10 8 Dec row R1-D3B-ENV (main 483a6f42), lock d0c16787.
# CPU only. The signed rev 7 campaign venv and audit shim stay byte-identical.
set -uo pipefail

BASE=/data1/zli538/paperb_d3b_dev_replay_20261208
RUN=$BASE/d3b-env-install-20261208b
CODE=$BASE/code-12789891
SHIM=/data1/zli538/paperb_d3a_20261129/pydeps_audit_ada
VENV=/data1/zli538/paperb_d3a_20261129/venv
PY=$VENV/bin/python
UV=/home/zli538/.local/bin/uv
OVERLAY=/data1/zli538/paperb_d3a_20261129/pydeps_d3b_overlay_20261208
LOCK=$RUN/requirements.lock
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
echo "D3BENV_START $(date -u +%Y-%m-%dT%H:%M:%SZ) host=$(hostname) user=$(id -un) run=$RUN"

fail=0
[[ -s "$LOCK" ]] || { echo "D3BENV_FAIL missing staged lock"; fail=1; }
[[ "$(sha256sum "$LOCK" | cut -d' ' -f1)" == "$LOCK_SHA" ]] || { echo "D3BENV_FAIL lock sha"; fail=1; }
[[ "$(sha256sum "$RUN/requirements.in" | cut -d' ' -f1)" == "$IN_SHA" ]] || { echo "D3BENV_FAIL requirements.in sha"; fail=1; }
[[ ! -e "$OVERLAY" ]] || { echo "D3BENV_FAIL overlay already exists"; fail=1; }
[[ "$(sha256sum "$PY" | cut -d' ' -f1)" == "$INTERP_SHA" ]] || { echo "D3BENV_FAIL interpreter sha"; fail=1; }
[[ -d "$SHIM" ]] || { echo "D3BENV_FAIL missing shim"; fail=1; }
[[ -d "$A3" ]] || { echo "D3BENV_FAIL missing A3 artifact"; fail=1; }
if [[ $fail -ne 0 ]]; then status "EXIT=3 PREFLIGHT $(date -u +%Y-%m-%dT%H:%M:%SZ)"; echo "D3BENV_EXIT=3"; exit 3; fi

# Pre-install state; the campaign venv must stay byte-identical.
"$UV" pip freeze --python "$PY" > "$RUN/freeze-before.txt" 2> "$RUN/freeze-before.err"
freeze_before=$(sha256sum "$RUN/freeze-before.txt" | cut -d' ' -f1)
echo "FREEZE_BEFORE=$freeze_before"
[[ "$freeze_before" == "$FREEZE_SHA" ]] || { echo "D3BENV_FAIL pre-freeze differs"; fail=1; }
( cd "$SHIM" && find . -type f ! -path '*/__pycache__/*' -print0 | sort -z | xargs -0 sha256sum | sha256sum ) > "$RUN/shim-tree-before.txt"
got=$(cut -d' ' -f1 "$RUN/shim-tree-before.txt")
echo "SHIM_TREE_SHA=$got"
[[ "$got" == "$SHIM_TREE_SHA" ]] || { echo "D3BENV_FAIL shim tree"; fail=1; }
if [[ $fail -ne 0 ]]; then status "EXIT=3 PREFLIGHT_STATE $(date -u +%Y-%m-%dT%H:%M:%SZ)"; echo "D3BENV_EXIT=3"; exit 3; fi

# Install the exact reviewed lock into the new overlay only.
echo "INSTALL_START $(date -u +%Y-%m-%dT%H:%M:%SZ) overlay=$OVERLAY"
"$UV" pip install --python "$PY" --target "$OVERLAY" --no-deps --require-hashes \
  --only-binary :all: -r "$LOCK" > "$RUN/install.out" 2> "$RUN/install.err"
install_rc=$?
echo "INSTALL_END rc=$install_rc $(date -u +%Y-%m-%dT%H:%M:%SZ)"
[[ $install_rc -eq 0 ]] || { echo "D3BENV_FAIL install rc=$install_rc"; fail=1; }
if [[ $fail -ne 0 ]]; then status "EXIT=2 INSTALL $(date -u +%Y-%m-%dT%H:%M:%SZ)"; echo "D3BENV_EXIT=2"; exit 2; fi

# Post-install: campaign venv unchanged, shim unchanged, overlay exact.
"$UV" pip freeze --python "$PY" > "$RUN/freeze-after.txt" 2> "$RUN/freeze-after.err"
freeze_after=$(sha256sum "$RUN/freeze-after.txt" | cut -d' ' -f1)
echo "FREEZE_AFTER=$freeze_after"
[[ "$freeze_after" == "$FREEZE_SHA" ]] || { echo "D3BENV_FAIL post-freeze differs"; fail=1; }
( cd "$SHIM" && find . -type f ! -path '*/__pycache__/*' -print0 | sort -z | xargs -0 sha256sum | sha256sum ) > "$RUN/shim-tree-after.txt"
got=$(cut -d' ' -f1 "$RUN/shim-tree-after.txt")
echo "SHIM_TREE_SHA_AFTER=$got"
[[ "$got" == "$SHIM_TREE_SHA" ]] || { echo "D3BENV_FAIL shim tree after"; fail=1; }

# The exact committed A3 train/dev receipt bytes are staged before verification.
if [[ -s "$RUN/a3_reproduction_traindev.json" ]]; then
  got=$(sha256sum "$RUN/a3_reproduction_traindev.json" | cut -d' ' -f1)
  echo "A3_RECEIPT_SHA=$got"
  [[ "$got" == "$A3_RECEIPT_SHA" ]] || { echo "D3BENV_FAIL A3 receipt sha"; fail=1; }
else
  echo "D3BENV_FAIL missing staged A3 receipt"; fail=1
fi

# Verify with the shim first, then the overlay, exactly as D.3b binds.
export PYTHONPATH="$SHIM:$OVERLAY"
export AR_HARNESS_ROOT="$HARNESS"
export HF_HOME="$ASSETS/hf"
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
( cd "$CODE" && "$PY" -IB "$RUN/verify_env.py" \
    --overlay "$OVERLAY" --a3 "$A3" --out "$RUN/env-receipt.json" )
verify_rc=$?
echo "VERIFY_RC=$verify_rc"
[[ $verify_rc -eq 0 ]] || { echo "D3BENV_FAIL verify rc=$verify_rc"; fail=1; }

libgomp=$(ldd "$OVERLAY/lightgbm/lib_lightgbm.so" 2>/dev/null | grep libgomp || true)
echo "LIBGOMP=$libgomp"
printf '%s\n' "$libgomp" > "$RUN/libgomp.txt"

( cd "$RUN" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS )
if [[ $fail -ne 0 ]]; then status "EXIT=2 $(date -u +%Y-%m-%dT%H:%M:%SZ)"; echo "D3BENV_EXIT=2"; exit 2; fi
status "EXIT=0 DONE $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "D3BENV_EXIT=0"
