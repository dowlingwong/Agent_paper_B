#!/usr/bin/env bash
# D.3b production driver for the signed Ada direct route (ENGINEERING wrapper).
#
# It does not re-implement the campaign: it supplies the live card lease, the signed
# environment, the proposer/sidecar lifetimes and the 20 GiB scope around the reviewed
# `r1.c3.d3.campaign_chunk` entry.  Authority, roster, deployment and receipt checks are
# the reviewed `d3b_launch` gate inside the chunk; this wrapper runs a no-GPU preflight
# of the same gate before any service starts.
#
# The run is one of the 14 signed chunks at a time, on one RTX 6000 Ada.  An
# empty card is taken first; under R1-D3B-SHARED-ADMISSION a card with at least
# 34 GiB free may be shared with a foreign process, which is never touched.  A
# failed chunk preserves its scene and stops the driver; the next attempt uses
# fresh paths.
set -uo pipefail

R=/data1/zli538/paperb_d3b_prod_20261208
CODE=$R/code
# Attempt 03 fix (review R3): require explicit fresh paths and refuse a sealed root.
: "${D3B_RUN_ROOT:?D3B_RUN_ROOT must name a fresh attempt directory}"
: "${D3B_ATTEMPT:?D3B_ATTEMPT must name a fresh attempt id (e.g. a03)}"
RUN=$D3B_RUN_ROOT
ATTEMPT=$D3B_ATTEMPT
if [ -e "$RUN/STOP.json" ] || [ -e "$RUN/SHA256SUMS" ] || [ -e "$RUN/DONE" ] || [ -e "$RUN/PREFLIGHT_ONLY_DONE" ]; then
  echo "STOP: refusing an existing or sealed run root $RUN" >&2
  exit 77
fi
AUTH=$R/auth
CHUNKS=$RUN/chunks
LOGS=$RUN/logs
STATUS=$RUN/status
JOB_PID=$$
# The leased card UUID is fixed at exec: /proc/<job_pid>/environ must show it.
GPU_ENV=${CUDA_VISIBLE_DEVICES:-}
PY=/data1/zli538/paperb_d3a_20261129/venv/bin/python
P4PY=/data1/zli538/paperb_p4_20261127/venv/bin/python
# W2 fix: the campaign venv must resolve `python3` (D.3a runtime driver did this):
# the worker runs `python3 train.py`, and the inherited PATH resolved /usr/bin/python3 (3.10).
export PATH="$(dirname "$PY"):$PATH"
SHIM=/data1/zli538/paperb_d3a_20261129/pydeps_audit_ada
OVL=/data1/zli538/paperb_d3a_20261129/pydeps_d3b_overlay_20261208
HARNESS=/data1/zli538/paperb_d3a_20261129/repo/harness
ART=/data1/zli538/paperb_arms_frozen_20261208/artefacts
STAGING=/data1/zli538/paperb_arms_frozen_20261208/staging-20261208a
BASE=/data1/zli538/paperb_p4_phase2_20261206/assets/models/qwen3.5-4b-base
HFA=/data1/zli538/paperb_p4_phase2_20261206/assets/hf
HOSTCONFIG=$CODE/r1/scripts/configs/trackp_ada_v1.json
MANIFEST=$CODE/docs/r1/proposals/d3b_launch_prep_20261208/campaign_manifest.draft.json
RECORD=$CODE/docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md
NOTE=docs/r1/authorizations/d3b_20261208.md
DEPLOY=$AUTH/deployment.20261208.draft.json
ROSTER=$AUTH/chunk_roster.20261208.json
CPU_LEASE=/data1/zli538/r1_locks/cpus-64-79.lock
CPU_AFFINITY=64-79
REC_SHA=4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178
CODE_PIN=ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3
RUN_ID=d3b-prod-20261208-a
SESSION_NAME=${D3B_SESSION:-$RUN_ID}
# W1 fix: start at an explicit roster tag; tags are the roster positions and never renumbered.
START_TAG=${D3B_START_TAG:-01}
case "$START_TAG" in 0[1-9]|1[0-4]) ;; *) echo "STOP: D3B_START_TAG must be 01..14" >&2; exit 76 ;; esac
CHUNK_ROOTS=$RUN/chunk_roots.json
# Attempt 05 resume guards: accepted earlier-chunk seals and a bounded card wait.
EXPECTED_SEALS=${D3B_EXPECTED_SEALS:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/expected_seals.json}
CARD_WAIT=${D3B_CARD_WAIT_SECONDS:-60}
# R1-D3B-SHARED-ADMISSION: an empty card is preferred; otherwise a card with at
# least this much free memory may be shared.  D.3b needs ≈31 GiB for the
# proposer and the A5 sidecar; the signed floor is 34 GiB (34816 MiB).
MIN_FREE_MIB=34816
# The prior roots are searched in order for already-sealed chunks.  The latest
# root carries the cumulative held-device total.
PRIOR_ROOTS=${D3B_PRIOR_ROOTS:-${D3B_PRIOR_ROOT:-}}
PRIOR_ROOT=${D3B_PRIOR_ROOT:-}
if [ -z "$PRIOR_ROOT" ] && [ -n "$PRIOR_ROOTS" ]; then PRIOR_ROOT=${PRIOR_ROOTS##*:}; fi
PRIOR_ROOT_ARRAY=()
if [ -n "$PRIOR_ROOTS" ]; then
  IFS=':' read -r -a PRIOR_ROOT_ARRAY <<< "$PRIOR_ROOTS"
fi

mkdir -p "$CHUNKS" "$LOGS" "$STATUS" "$AUTH"
exec >>"$RUN/driver.log" 2>&1
status() { echo "$(date -u +%FT%TZ) $*"; }

# The signed route is the contiguous 64-79 CPU set under the canonical lease.
if ! python3 -c 'import os,sys; sys.exit(0 if os.sched_getaffinity(0)==set(range(64,80)) else 1)' 2>/dev/null; then
  exec taskset -c "$CPU_AFFINITY" "$0" "$@"
fi

exec 8>"$CPU_LEASE"
flock -n 8 || { status "STOP: cpu lease busy $CPU_LEASE"; exit 75; }
export PYTHONPATH="$SHIM:$OVL"
# Attempt 03 fix: the six tokenizer snapshots live in the P.4 HF cache; the
# campaign workers' pool_tokenizers(local_files_only=True) reads HF_HOME.
export HF_HOME="$HFA"
# W3 fix: do not let a caller inject another user cache location.
unset HF_HUB_CACHE HUGGINGFACE_HUB_CACHE TRANSFORMERS_CACHE
export AR_HARNESS_ROOT="$HARNESS"
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1
unset OMP_NUM_THREADS MKL_NUM_THREADS OPENBLAS_NUM_THREADS NUMEXPR_NUM_THREADS
unset PYTORCH_CUDA_ALLOC_CONF FLA_CACHE_MODE FLA_CONFIG_DIR

SPID=""
SCID=""
CARD=""
CARD_ADMIT_MODE=""
UUID=""
LEASE=""

seal_dir() {
  local dir=$1
  [ -d "$dir" ] || return 0
  ( cd "$dir" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS ) \
    || { status "seal failed $dir"; return 1; }
  status "sealed $dir sha256=$(sha256sum "$dir/SHA256SUMS" | cut -d' ' -f1)"
}

record_chunk_root() {
  # W1: one durable map from roster tag to the exact chunk run root and seal.
  # Attempt 04 adds the provenance of each skipped chunk: whether its bytes came
  # from the current root or from the named prior attempt root.
  local tag=$1 arm=$2 node=$3 root=$4 state=$5 seal=$6 source=${7:-current_root} prior=${8:-}
  python3 - "$CHUNK_ROOTS" "$tag" "$arm" "$node" "$root" "$state" "$seal" "$source" "$prior" <<'PY'
import json, sys
path, tag, arm, node, root, state, seal, source, prior = sys.argv[1:10]
try:
    data = json.load(open(path))
except FileNotFoundError:
    data = {}
entry = {"arm": arm, "node": node, "run_root": root, "state": state,
         "seal_sha256": seal, "source": source}
if prior:
    entry["prior_root"] = prior
data[tag] = entry
with open(path, "w") as handle:
    json.dump(data, handle, indent=1, sort_keys=True)
    handle.write("\n")
PY
}

expected_seal() {
  # Explicit accepted-seal allowlist for earlier chunks; exit 3 (missing file),
  # 4 (tag not accepted) or 5 (invalid entry) is reported as STOP 84 by caller.
  local tag=$1
  python3 - "$EXPECTED_SEALS" "$tag" <<'PY'
import json, sys
path, tag = sys.argv[1:3]
try:
    data = json.load(open(path))
except FileNotFoundError:
    sys.exit(3)
except (OSError, ValueError):
    sys.exit(5)
seals = data.get("seals") if isinstance(data, dict) else None
if not isinstance(seals, dict) or tag not in seals:
    sys.exit(4)
value = seals[tag]
if not isinstance(value, str) or len(value) != 64 or any(c not in "0123456789abcdef" for c in value):
    sys.exit(5)
print(value)
PY
}

stop() {
  local code=$1 detail=$2
  status "STOP code=$code detail=$detail"
  printf '{"schema":"r1_d3b_prod_stop/v1","utc":"%s","run_id":"%s","code":%s,"detail":%s,"card":%s,"gpu_uuid":%s,"lease":%s}\n' \
    "$(date -u +%FT%TZ)" "$RUN_ID" "$code" \
    "$(python3 -c 'import json,sys; print(json.dumps(sys.argv[1]))' "$detail")" \
    "$(python3 -c 'import json,sys; print(json.dumps(sys.argv[1]))' "$CARD")" \
    "$(python3 -c 'import json,sys; print(json.dumps(sys.argv[1]))' "$UUID")" \
    "$(python3 -c 'import json,sys; print(json.dumps(sys.argv[1]))' "$LEASE")" > "$RUN/STOP.json"
  seal_dir "$RUN"
  exit "$code"
}

teardown() {
  if [ -n "$SCID" ] && kill -0 "$SCID" 2>/dev/null; then
    kill -INT "$SCID" 2>/dev/null || true
    for _ in $(seq 1 60); do kill -0 "$SCID" 2>/dev/null || break; sleep 1; done
    kill -KILL "$SCID" 2>/dev/null || true
  fi
  wait "$SCID" 2>/dev/null || true
  if [ -n "$SPID" ] && kill -0 "$SPID" 2>/dev/null; then
    kill -TERM "$SPID" 2>/dev/null || true
    for _ in $(seq 1 60); do kill -0 "$SPID" 2>/dev/null || break; sleep 1; done
    kill -KILL "$SPID" 2>/dev/null || true
  fi
  wait "$SPID" 2>/dev/null || true
  SCID=""; SPID=""
}
trap teardown EXIT
trap 'teardown; exit 143' TERM INT HUP

# ---------------------------------------------------------------- preflight
status "preflight_start host=$(hostname) user=$(id -un) job_pid=$JOB_PID gpu_env=${GPU_ENV:-unset}"
[ -n "$GPU_ENV" ] || stop 70 "the job supervisor was not exec'd with a leased GPU UUID"
[ "$(hostname)" = "ucrtasl" ] || stop 70 "not on ucrtasl"
[ "$(id -un)" = "zli538" ] || stop 70 "not the signed account"
cd "$CODE" || stop 70 "missing code checkout"

git fetch --quiet origin main || stop 71 "git fetch origin main failed"
[ "$(git rev-parse HEAD)" = "$CODE_PIN" ] || stop 71 "checkout is not $CODE_PIN"
MAIN=$(git rev-parse refs/remotes/origin/main)
git merge-base --is-ancestor "$CODE_PIN" "$MAIN" || stop 71 "launch commit is not an ancestor of main"
[ -z "$(git status --porcelain --untracked-files=all -- r1)" ] || stop 71 "r1 checkout is dirty"
[ -z "$(git ls-files --others --ignored --exclude-standard -- r1 | grep -E '\.(py|so|pyd|dylib)$')" ] \
  || stop 71 "ignored executable under r1"
status "checkout_pass head=$(git rev-parse HEAD) main=$MAIN"

[ "$(sha256sum "$DEPLOY" | cut -d' ' -f1)" = "22e20cc9a646648827da65a1a9728c3709cee3dc6da4bfc89c538333d0c6bc10" ] \
  || stop 72 "deployment digest differs"
[ "$(sha256sum "$ROSTER" | cut -d' ' -f1)" = "a56276f0458553daad9c98020da6c368a56e1c6c2d280f83c0395b62ece8d0b6" ] \
  || stop 72 "roster digest differs"
[ "$(sha256sum "$RECORD" | cut -d' ' -f1)" = "$REC_SHA" ] || stop 72 "frozen record differs"
status "authority_files_pass"

# Rehash the staged frozen tree against the published manifests.
( cd "$ART" && sha256sum -c --strict "$STAGING/STATIC.sha256" ) > "$LOGS/rehash-static.txt" 2>&1 \
  || stop 72 "STATIC rehash failed"
( cd "$ART" && sha256sum -c --strict "$STAGING/STAGE_SHA256SUMS" ) > "$LOGS/rehash-stage.txt" 2>&1 \
  || stop 72 "staged-tree rehash failed"
status "staged_tree_rehash_pass static=40 stage=203"

# Reviewed authority gate on published main, then the pinned environment.  No GPU work.
rm -f "$RUN/preflight-launch.json" "$RUN/preflight-observed.json"
PRE_INDEX=""
for _i in 0 1 2 3 4 5 6 7; do
  _u=$(nvidia-smi -i "$_i" --query-gpu=uuid --format=csv,noheader,nounits 2>/dev/null | head -1 | tr -d '[:space:]')
  if [ "$_u" = "$GPU_ENV" ]; then PRE_INDEX=$_i; break; fi
done
[ -n "$PRE_INDEX" ] || stop 70 "the environment GPU UUID is not an Ada card"
PRE_UUID=$GPU_ENV
PRE_LEASE=/data1/zli538/r1_locks/gpu${PRE_INDEX}.lock
"$PY" -B "$R/make_launch.py" --manifest "$MANIFEST" --roster "$ROSTER" --arm A3 --node digits_mlp \
  --lease "$PRE_LEASE" --gpu-uuid "$PRE_UUID" --attempt "$ATTEMPT" \
  --observed "$RUN/preflight-observed.json" --out "$RUN/preflight-launch.json" \
  > "$LOGS/preflight-launch.txt" 2>&1 || stop 70 "preflight launch record failed"
"$PY" -B "$R/preflight_authority.py" \
  --manifest "$MANIFEST" --launch "$RUN/preflight-launch.json" --note "$NOTE" \
  --deployment "$DEPLOY" --roster "$ROSTER" --record "$RECORD" --artifacts "$ART" \
  --base "$BASE" --host-config "$HOSTCONFIG" --repo-root "$CODE" \
  --out "$RUN/preflight-authority.json" > "$LOGS/preflight-authority.txt" 2>&1 \
  || stop 73 "authority/environment preflight failed"
status "authority_preflight_pass"

"$PY" -B -m r1.c3.d3_verify_namespaces > "$LOGS/verify-namespaces.txt" 2>&1 \
  || stop 74 "verify-namespaces failed"
status "verify_namespaces_pass"

{ "$P4PY" --version; env -u PYTHONPATH "$P4PY" -B -m pytest -q -p no:cacheprovider r1/tests/test_d3_analysis.py; } \
  > "$LOGS/test-d3-analysis.txt" 2>&1 || stop 75 "frozen synthetic analysis suite failed"
status "frozen_analysis_suite_pass"
if [ "${D3B_PREFLIGHT_ONLY:-0}" = "1" ]; then
  status "preflight_only_done"
  echo "PREFLIGHT_ONLY_DONE" > "$RUN/PREFLIGHT_ONLY_DONE"
  exit 0
fi

# ---------------------------------------------------------------- card helpers
card_memory() {
  # Print "<total> <used>" in MiB for an Ada index, or return 1 on a bad read.
  local index=$1 total used
  total=$(nvidia-smi -i "$index" --query-gpu=memory.total --format=csv,noheader,nounits 2>/dev/null | tr -d ' ')
  used=$(nvidia-smi -i "$index" --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null | tr -d ' ')
  [[ "$total" =~ ^[0-9]+$ ]] && [[ "$used" =~ ^[0-9]+$ ]] || return 1
  printf '%s %s\n' "$total" "$used"
}

card_pids() {
  local index=$1
  nvidia-smi -i "$index" --query-compute-apps=pid --format=csv,noheader 2>/dev/null | tr -d '[:space:]'
}

card_free() {
  # Completely empty: no compute PIDs and no more than 256 MiB used.
  local index=$1 mem used pids
  mem=$(card_memory "$index") || return 1
  used=${mem#* }
  pids=$(card_pids "$index")
  [ -z "$pids" ] && [ "$used" -le 256 ]
}

card_mode() {
  # Print the admission mode for an Ada index: "empty", "shared" or "wait".
  # "shared" is the R1-D3B-SHARED-ADMISSION case: a foreign process is present
  # but at least MIN_FREE_MIB (34 GiB) of card memory is free.
  local index=$1 mem total used free pids
  mem=$(card_memory "$index") || { echo wait; return 1; }
  total=${mem% *}; used=${mem#* }; free=$((total-used))
  pids=$(card_pids "$index")
  if [ -z "$pids" ] && [ "$used" -le 256 ]; then
    echo empty; return 0
  fi
  if [ "$free" -ge "$MIN_FREE_MIB" ]; then
    echo shared; return 0
  fi
  echo wait; return 1
}

card_co_tenants() {
  # Print "<count> <sum_mib>" for the foreign compute processes on the card.
  # Count and memory only; no user or process name is recorded.
  local index=$1 out count sum
  out=$(nvidia-smi -i "$index" --query-compute-apps=pid,used_memory --format=csv,noheader,nounits 2>/dev/null) || true
  count=$(printf '%s\n' "$out" | grep -c '[0-9]' || true)
  sum=$(printf '%s\n' "$out" | awk -F, '{gsub(/ /,"",$2); if ($2 ~ /^[0-9]+$/) s+=$2} END{print s+0}')
  printf '%s %s\n' "${count:-0}" "${sum:-0}"
}

acquire_card() {
  # R1-D3B-SHARED-ADMISSION: prefer an empty pinned card; otherwise wait for
  # at least MIN_FREE_MIB free and share it without touching the co-tenant.
  # The UUID stays fixed for the whole job: the signed protocol binds the
  # supervisor's exec environment to one leased CUDA UUID, and job_gpu re-checks
  # /proc/<pid>/environ for every PID in the job tree.
  local want=$GPU_ENV index="" uuid lock mode mode2 mem used free pids co
  [ -n "$want" ] || return 2
  for index in 0 1 2 3 4 5 6 7; do
    uuid=$(nvidia-smi -i "$index" --query-gpu=uuid --format=csv,noheader,nounits 2>/dev/null | head -1 | tr -d '[:space:]')
    [ "$uuid" = "$want" ] && break
    index=""
  done
  [ -n "$index" ] || return 3
  lock="/data1/zli538/r1_locks/gpu${index}.lock"
  [ -f "$lock" ] && [ -w "$lock" ] || return 4
  while :; do
    mode=$(card_mode "$index") || mode=wait
    if [ "$mode" != "wait" ]; then
      exec 9>"$lock"
      if flock -n 9; then
        # Re-check after taking the lock: memory or co-tenants may have changed.
        mode2=$(card_mode "$index") || mode2=wait
        if [ "$mode2" != "wait" ]; then
          mem=$(card_memory "$index") || mem="0 0"
          used=${mem#* }; free=$(( ${mem% *} - used ))
          co=$(card_co_tenants "$index")
          CARD=$index; UUID=$want; LEASE=$lock; CARD_ADMIT_MODE=$mode2
          status "card_admitted index=$index uuid=$UUID lease=$lock mode=$mode2 free_mib=$free used_mib=$used co_tenants=${co% *} co_tenant_mib=${co#* }"
          return 0
        fi
      fi
      exec 9>&- || true
    fi
    mem=$(card_memory "$index") || mem="0 0"
    used=${mem#* }; free=$(( ${mem% *} - used ))
    pids=$(card_pids "$index")
    status "card_wait index=$index uuid=$want used=${used:-?} free=${free:-?} pids=${pids:-none} need_free_mib=$MIN_FREE_MIB sleep=${CARD_WAIT}s"
    sleep "$CARD_WAIT"
  done
}

release_card() {
  exec 9>&-
  status "card_released index=$CARD uuid=$UUID"
  CARD=""; UUID=""; LEASE=""; CARD_ADMIT_MODE=""
}

ports_free() {
  ! ss -ltnH 2>/dev/null | awk '{print $4}' | grep -Eq ':(18087|18088)$'
}

# ---------------------------------------------------------------- chunk loop
printf '%s\n' "$RUN_ID" > "$RUN/RUN_ID"
printf 'tmux:%s\n' "$SESSION_NAME" > "$RUN/SESSION"
status "run_start run_id=$RUN_ID gpu_uuid=$GPU_ENV"
mapfile -t ROWS < <("$PY" - "$ROSTER" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
for row in d["rows"]:
    print(row["arm"], row["node"])
PY
)
[ "${#ROWS[@]}" -eq 14 ] || stop 76 "roster does not have 14 rows"

N=0
# Every held lease of this run counts (signed note): attempt 01 0.0203 h +
# attempt 02 usage.json 0.595772 h, attempt 03 7.368906 h and attempt 04
# 8.719179 h.  Attempt 05 must pass 8.719179 as D3B_PRIOR_HELD (checked below
# against the latest prior root's usage.json).
TOTAL_HELD=${D3B_PRIOR_HELD:-0.616072}
if [ -n "${PRIOR_ROOT:-}" ] && [ -f "$PRIOR_ROOT/usage.json" ]; then
  PRIOR_TOTAL=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["held_device_hours_total"])' "$PRIOR_ROOT/usage.json" 2>/dev/null) \
    || stop 84 "cannot read prior attempt usage.json: $PRIOR_ROOT/usage.json"
  python3 -c 'import sys; sys.exit(0 if abs(float(sys.argv[1])-float(sys.argv[2])) <= 1e-9 else 1)' "$TOTAL_HELD" "$PRIOR_TOTAL" \
    || stop 84 "D3B_PRIOR_HELD $TOTAL_HELD differs from prior usage.json $PRIOR_TOTAL"
fi
status "resume_provenance prior_roots=${PRIOR_ROOTS:-none} prior_root=${PRIOR_ROOT:-none} prior_held=$TOTAL_HELD start_tag=$START_TAG"
printf '{}\n' > "$CHUNK_ROOTS"
for row in "${ROWS[@]}"; do
  N=$((N+1))
  TAG=$(printf '%02d' "$N")
  ARM=${row%% *}
  NODE=${row#* }
  # Engineering dry-run hook (no campaign, no card lease): process and verify
  # only the earlier chunks, then exit before the first live chunk.
  if [ "${D3B_SKIP_ONLY:-0}" = "1" ] && [ "$((10#$TAG))" -ge "$((10#$START_TAG))" ]; then
    status "skip_only_done start_tag=$START_TAG"
    echo "SKIP_ONLY_DONE" > "$RUN/SKIP_ONLY_DONE"
    exit 0
  fi
  OUT="$CHUNKS/${TAG}-${ARM}-${NODE}"
  LAUNCH="$STATUS/${TAG}-${ARM}-${NODE}-launch.json"
  OBSERVED="$STATUS/${TAG}-${ARM}-${NODE}-observed.json"
  CLOG="$LOGS/${TAG}-${ARM}-${NODE}.log"
  if [ "$((10#$TAG))" -lt "$((10#$START_TAG))" ]; then
    # W1: earlier roster tags are read-only evidence; verify their seal, never write or resume.
    # A fresh root may start at tag > 01; the earlier sealed chunks may live in a
    # prior attempt root named by D3B_PRIOR_ROOT (verified there, never copied).
    SKIP_OUT="$OUT"
    SKIP_SOURCE=current_root
    SKIP_PRIOR=""
    if [ ! -f "$SKIP_OUT/SHA256SUMS" ]; then
      for _pr in "${PRIOR_ROOT_ARRAY[@]}"; do
        [ -n "$_pr" ] || continue
        CAND="$_pr/chunks/${TAG}-${ARM}-${NODE}"
        if [ -f "$CAND/SHA256SUMS" ]; then
          SKIP_OUT="$CAND"; SKIP_SOURCE=prior_root; SKIP_PRIOR=$_pr; break
        fi
      done
    fi
    [ -f "$SKIP_OUT/SHA256SUMS" ] || stop 84 "earlier chunk $TAG is not sealed at $SKIP_OUT"
    ( cd "$SKIP_OUT" && sha256sum -c --strict SHA256SUMS ) > "$LOGS/${TAG}-verify.txt" 2>&1 \
      || stop 84 "earlier chunk $TAG seal verification failed"
    SEAL=$(sha256sum "$SKIP_OUT/SHA256SUMS" | cut -d' ' -f1)
    if [ "$((10#$START_TAG))" -gt 1 ]; then
      # Attempt 04: a start tag > 01 must present the accepted seal, not merely
      # an internally consistent one (closes the W1 gap; rejects the void a02
      # chunks and any other root).
      EXPECTED=$(expected_seal "$TAG"); ESRC=$?
      case "$ESRC" in
        0) ;;
        3) stop 84 "accepted-seal allowlist is missing: $EXPECTED_SEALS" ;;
        4) stop 84 "earlier chunk $TAG has no accepted-seal allowlist entry in $EXPECTED_SEALS" ;;
        *) stop 84 "accepted-seal allowlist is invalid: $EXPECTED_SEALS" ;;
      esac
      [ "$SEAL" = "$EXPECTED" ] || stop 84 "earlier chunk $TAG seal $SEAL differs from accepted $EXPECTED"
    fi
    record_chunk_root "$TAG" "$ARM" "$NODE" "$SKIP_OUT" "sealed" "$SEAL" "$SKIP_SOURCE" "${SKIP_PRIOR:-}"
    status "chunk_skip_sealed tag=$TAG arm=$ARM node=$NODE source=$SKIP_SOURCE root=$SKIP_OUT seal=$SEAL"
    continue
  fi
  [ ! -e "$OUT" ] || stop 77 "chunk output already exists $OUT"
  ports_free || stop 78 "a fixed proposer/sidecar port is already in use"
  ( cd "$CODE" && git fetch --quiet origin main ) || stop 71 "git fetch before chunk $TAG failed"

  ACQ_RC=0
  acquire_card || ACQ_RC=$?
  case "$ACQ_RC" in
    0) ;;
    2) stop 79 "the job supervisor was not exec'd with a leased GPU UUID" ;;
    3) stop 79 "the pinned GPU UUID is not an Ada card" ;;
    4) stop 79 "the pinned GPU card lease file is missing" ;;
    *) stop 79 "card admission failed rc=$ACQ_RC" ;;
  esac
  CHUNK_START_NS=$(python3 -c 'import time; print(time.time_ns())')
  status "chunk_start tag=$TAG arm=$ARM node=$NODE card=$CARD uuid=$UUID admit_mode=${CARD_ADMIT_MODE:-unknown}"

  # C2: tags 01 and 02 reached a02; install its reviewed infrastructure-loss
  # ledger for exactly those chunks.  Every other tag uses the generated
  # single-current-attempt ledger.  The signed campaign code revalidates the
  # prior loss receipts inside the chunk.
  LEDGER_ARGS=()
  case "$TAG" in
    01|02)
      LEDGER="$R/auth/retry-ledger-${TAG}.json"
      [ -f "$LEDGER" ] || stop 80 "reviewed retry ledger missing for tag $TAG: $LEDGER"
      LEDGER_ARGS=(--retry-ledger "$LEDGER")
      status "retry_ledger_install tag=$TAG path=$LEDGER sha256=$(sha256sum "$LEDGER" | cut -d' ' -f1)"
      ;;
  esac
  "$PY" -B "$R/make_launch.py" --manifest "$MANIFEST" --roster "$ROSTER" \
    --arm "$ARM" --node "$NODE" --lease "$LEASE" --gpu-uuid "$UUID" --attempt "$ATTEMPT" \
    --observed "$OBSERVED" --out "$LAUNCH" "${LEDGER_ARGS[@]}" > "$LOGS/${TAG}-launch.txt" 2>&1 \
    || stop 80 "launch record generation failed"

  taskset -c "$CPU_AFFINITY" "$PY" -B -m r1.c3.d3.probe \
    --launch "$LAUNCH" --manifest "$MANIFEST" --out "$OBSERVED" --lease-path "$LEASE" \
    > "$LOGS/${TAG}-probe.txt" 2>&1 \
    || stop 81 "reservation probe failed"

  mapfile -t SERVER_ARGV < <("$PY" -c 'import json,sys; print("\n".join(json.load(open(sys.argv[1]))["route"]["server_argv"]))' "$MANIFEST")
  [ "${#SERVER_ARGV[@]}" -gt 0 ] || stop 80 "server argv missing"

  GUARD=("$PY" -B -m r1.c3.d3.job_gpu --manifest "$MANIFEST" --lease "$LEASE" --gpu-uuid "$UUID")
  "${GUARD[@]}" exec -- "${SERVER_ARGV[@]}" > "$LOGS/${TAG}-proposer.log" 2>&1 &
  SPID=$!
  READY=0
  for _ in $(seq 1 2400); do
    kill -0 "$SPID" 2>/dev/null || break
    if curl -sf --max-time 1 http://127.0.0.1:18087/props > "$LOGS/${TAG}-props.json" 2>/dev/null; then READY=1; break; fi
    sleep 0.5
  done
  [ "$READY" = "1" ] || stop 82 "proposer did not answer /props"
  status "proposer_ready tag=$TAG pid=$SPID"

  if [ "$ARM" = "A5" ]; then
    "${GUARD[@]}" exec -- env "PYTHONPATH=$CODE" "$P4PY" -B -m r1.c3.d3.learned \
      --manifest "$MANIFEST" --manifest-sha256 "$(sha256sum "$MANIFEST" | cut -d' ' -f1)" \
      --record "$RECORD" --record-sha256 "$REC_SHA" --artifacts "$ART" --base "$BASE" \
      --host-config "$HOSTCONFIG" --lease "$LEASE" --gpu-uuid "$UUID" \
      > "$LOGS/${TAG}-sidecar.log" 2>&1 &
    SCID=$!
    SREADY=0
    for _ in $(seq 1 2400); do
      kill -0 "$SCID" 2>/dev/null || break
      if grep -q '"digest":' "$LOGS/${TAG}-sidecar.log" 2>/dev/null \
         && curl -sf --max-time 1 http://127.0.0.1:18088/health > "$LOGS/${TAG}-health.json" 2>/dev/null; then
        SREADY=1; break
      fi
      sleep 0.5
    done
    [ "$SREADY" = "1" ] || stop 83 "A5 sidecar did not become healthy"
    status "sidecar_ready tag=$TAG pid=$SCID digest=$(python3 -c 'import json,sys
for line in open(sys.argv[1]):
    line=line.strip()
    if line.startswith("{\"digest\":"):
        print(json.loads(line)["digest"]); break' "$LOGS/${TAG}-sidecar.log")"
  fi

  CHUNK_ARGS=(--launch "$LAUNCH" --out "$OUT" --manifest "$MANIFEST" --observed "$OBSERVED"
    --d3b-note "$NOTE" --d3b-deployment "$DEPLOY" --d3b-roster "$ROSTER" --d3b-record "$RECORD"
    --d3b-artifacts "$ART" --job-pid "$JOB_PID" --proposer-pid "$SPID")
  if [ "$ARM" = "A5" ]; then
    CHUNK_ARGS+=(--d3b-base "$BASE" --d3b-host-config "$HOSTCONFIG" --sidecar-pid "$SCID")
  fi

  START_NS=$CHUNK_START_NS
  systemd-run --user --scope -p Delegate=yes -p MemoryMax=20G -p MemorySwapMax=0 \
    taskset -c "$CPU_AFFINITY" "$PY" -B -m r1.c3.d3.campaign_chunk "${CHUNK_ARGS[@]}" \
    > "$CLOG" 2>&1
  RC=$?
  END_NS=$(python3 -c 'import time; print(time.time_ns())')
  HELD=$(python3 -c "print(round(($END_NS-$START_NS)/1e9/3600,6))")
  TOTAL_HELD=$(python3 -c "print(round(float('${TOTAL_HELD:-0}') + float('$HELD'), 6))")
  CHUNK_END_UTC=$(date -u +%FT%TZ)
  printf '{"run_id":"%s","chunks_done":%s,"held_device_hours_total":%s,"utc":"%s"}\n' \
    "$RUN_ID" "$N" "$TOTAL_HELD" "$CHUNK_END_UTC" > "$RUN/usage.json"
  if python3 -c "import sys; sys.exit(0 if float('$TOTAL_HELD') >= 45 else 1)"; then
    printf 'held_device_hours_total=%s reached at %s\n' "$TOTAL_HELD" "$CHUNK_END_UTC" > "$RUN/THRESHOLD_45"
    status "reporting_threshold_45 reached total_held_device_hours=$TOTAL_HELD"
  fi
  status "chunk_end tag=$TAG arm=$ARM node=$NODE rc=$RC held_device_hours=$HELD total_held_device_hours=$TOTAL_HELD"

  # Seal the chunk before teardown so service logs cannot change after the seal.
  seal_dir "$OUT"
  SEAL=$(sha256sum "$OUT/SHA256SUMS" | cut -d' ' -f1)
  if [ "$RC" = "0" ]; then CHUNK_STATE=sealed; else CHUNK_STATE=failed; fi
  record_chunk_root "$TAG" "$ARM" "$NODE" "$OUT" "$CHUNK_STATE" "$SEAL"
  teardown

  WALL=$(python3 -c "print(round(($END_NS-$START_NS)/1e9,3))")
  printf '{"tag":"%s","arm":"%s","node":"%s","card":%s,"gpu_uuid":"%s","rc":%s,"held_device_hours":%s,"wall_seconds":%s,"chunk_start_utc":"%s","chunk_end_utc":"%s"}\n' \
    "$TAG" "$ARM" "$NODE" "$CARD" "$UUID" "$RC" "$HELD" "$WALL" \
    "$(python3 -c "import datetime; print(datetime.datetime.fromtimestamp($START_NS/1e9, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'))")" \
    "$CHUNK_END_UTC" > "$STATUS/${TAG}-status.json"
  [ "$RC" = "0" ] || stop 90 "chunk $TAG ($ARM/$NODE) failed rc=$RC"
  release_card
done

status "run_done run_id=$RUN_ID chunks=$N held_device_hours_total=$TOTAL_HELD"
release_card
echo "DONE" > "$RUN/DONE"
