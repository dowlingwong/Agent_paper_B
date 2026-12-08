#!/usr/bin/env bash
# compute/20261208-01 (8 Dec 2026): A5 pinned dev replay measurement and the
# three-arm kernel capture, under review P4_A5_KERNEL_PINS_CLAUDE_REVIEW_20261208
# (ACCEPTED WITH MINORS @ bd7c2189).  Dev rows only; clean checkout bd7c2189;
# one process at a time on Ada card 0; every PID must appear on the leased UUID
# only.  No production run id, no test proposal, label, ledger or table is read.
set -uo pipefail

BASE=/data1/zli538/paperb_d3b_dev_replay_20261208
RUN=$BASE/pinned-20261208a
CODE=$BASE/code-bd7c2189
PHASE2=/data1/zli538/paperb_p4_phase2_20261206
ASSETS=$PHASE2/assets
HARNESS=/data1/zli538/paperb_p4_20261127/harness
PY=/data1/zli538/paperb_p4_20261127/venv/bin/python
COMMIT=bd7c2189d03dcbbe6fa444c22097fb77e5066747
HARNESS_PIN=897d83c8efa364ec2fdd37288241cc42e01d7274
ENTRY="$CODE/r1/scripts/htcondor/trackp_p4/p4_predict_only.py"
C0=GPU-9be33fd1-8eeb-497d-772a-87362d6720be
PINNED_RUN=trackp-p4-p2-a5-dev-replay-20261208-pinned
CAPTURE_RUN=trackp-p4-p2-a5-dev-replay-20261208-kernel-capture

declare -A DEVP=(
  [A5]=19deafd5535a5fafd365861ae44a85657c811c0aa746101cece72b66248c4dfc
  [A5-kev-0.8b]=f1ed96656895e93f79b892a193a0d5bfec0dac75f37057d70e702b23be90a07d
  [A5-qwen3.5-0.8b-base]=298e893e90324623f747b7f7c4dc3c2fbbcb97cbcec2a76f1dbe50a4404b51bd
  [A5-qwen3.5-4b-base]=11d8a2086e6ac692c3fe8116a9be4dc6022994a607b1bcea66a7b3f8c7fbc6e2
)

mkdir -p "$RUN/logs" "$RUN/legs"
exec > >(tee -a "$RUN/logs/driver.log") 2>&1
status() { printf '%s\n' "$*" > "$RUN/status"; }
status "RUNNING $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "A5PIN_START $(date -u +%Y-%m-%dT%H:%M:%SZ) host=$(hostname) user=$(id -un) run=$RUN"

export PATH=/home/zli538/.local/bin:$PATH
unset PYTORCH_CUDA_ALLOC_CONF FLA_CACHE_MODE FLA_CONFIG_DIR
export AR_HARNESS_ROOT="$HARNESS"
export HF_HOME="$ASSETS/hf"
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export TRITON_PRINT_AUTOTUNING=1

fail=0
# ---- preflight -------------------------------------------------------------
head=$(git -C "$CODE" rev-parse HEAD 2>/dev/null) || head=""
[[ "$head" == "$COMMIT" ]] || { echo "A5PIN_FAIL HEAD=$head"; fail=1; }
[[ -z "$(git -C "$CODE" status --porcelain --untracked-files=no 2>/dev/null)" ]] || { echo "A5PIN_FAIL code dirty"; fail=1; }
[[ "$(git -C "$HARNESS" rev-parse HEAD 2>/dev/null)" == "$HARNESS_PIN" ]] || { echo "A5PIN_FAIL harness pin"; fail=1; }
[[ -z "$(git -C "$HARNESS" status --porcelain --untracked-files=no 2>/dev/null)" ]] || { echo "A5PIN_FAIL harness dirty"; fail=1; }
used=$(nvidia-smi -i "$C0" --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null)
apps=$(nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader 2>/dev/null | grep -c "$C0" || true)
echo "PREFLIGHT card0 uuid=$C0 mem_used_mib=${used:-?} apps=$apps head=$head harness=$HARNESS_PIN"
{ [[ "${used:-99999}" -le 200 ]] && [[ "$apps" -eq 0 ]]; } || { echo "A5PIN_FAIL card busy"; fail=1; }
for root in "$PHASE2/$PINNED_RUN" "$PHASE2/$CAPTURE_RUN"; do
  if [[ -e "$root" ]]; then echo "A5PIN_FAIL stale output root $root"; fail=1; fi
done
for arm in A5 A5-kev-0.8b A5-qwen3.5-0.8b-base A5-qwen3.5-4b-base; do
  p="$PHASE2/trackp-p4-p2-a5-dev-replay-20261208/prompts/$arm.json"
  [[ -s "$p" ]] || { echo "A5PIN_FAIL missing projection $arm"; fail=1; }
done
if [[ $fail -ne 0 ]]; then
  status "EXIT=3 PREFLIGHT $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "A5PIN_EXIT=3"
  exit 3
fi
echo "PREFLIGHT_OK $(date -u +%Y-%m-%dT%H:%M:%SZ)"

# ---- run one process, verify its PID is on the leased card only ------------
run_one() {
  local name=$1 arm=$2; shift 2
  local dir="$RUN/legs/$name"
  mkdir -p "$dir"
  nvidia-smi --query-compute-apps=gpu_uuid,pid,process_name,used_memory --format=csv,noheader \
    > "$dir/card-apps-start.txt" 2>&1 || true
  echo "STEP_START $name $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  ( CUDA_VISIBLE_DEVICES="$C0" exec "$PY" -IB "$ENTRY" predict --arm "$arm" --attempt 1 \
      --assets "$ASSETS" --harness "$HARNESS" --dev-replay-only \
      --dev-prompts-sha256 "${DEVP[$arm]}" "$@" ) \
      >"$dir/stdout.txt" 2>"$dir/stderr.txt" &
  local pid=$!
  local seen=0 foreign=""
  while kill -0 "$pid" 2>/dev/null; do
    while IFS=, read -r apid auuid _rest; do
      apid=${apid// /}; auuid=${auuid// /}
      if [[ "$apid" == "$pid" ]]; then
        if [[ "$auuid" == "$C0" ]]; then seen=1; else foreign="$auuid"; fi
      fi
    done < <(nvidia-smi --query-compute-apps=pid,gpu_uuid --format=csv,noheader 2>/dev/null)
    sleep 0.3
  done
  wait "$pid"; local rc=$?
  nvidia-smi --query-compute-apps=gpu_uuid,pid,process_name,used_memory --format=csv,noheader \
    > "$dir/card-apps-end.txt" 2>&1 || true
  sha256sum "$dir/stdout.txt" "$dir/stderr.txt" > "$dir/SHA256SUMS"
  echo "$rc" > "$dir/rc"
  echo "STEP_END $name rc=$rc gpu_seen=$seen foreign_uuid=${foreign:-none} out_sha=$(sha256sum "$dir/stdout.txt" | cut -d' ' -f1) err_sha=$(sha256sum "$dir/stderr.txt" | cut -d' ' -f1) $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  if [[ -n "$foreign" ]]; then echo "A5PIN_FAIL $name PID on foreign card $foreign"; fail=1; fi
  if [[ "$rc" -eq 0 && "$seen" -ne 1 ]]; then echo "A5PIN_FAIL $name no PID observed on leased card"; fail=1; fi
  [[ $rc -eq 0 ]] || fail=1
  return $rc
}

# (a) A5 pinned measurement: kernel_settings.A5 = L1 match.json 8c982ea8...
run_one a5-pinned A5

# (b) capture the other three full arms (writes kernel-settings.json only on a
# bit-exact 371/371 reproduction against each arm's sealed logits)
if [[ $fail -eq 0 ]]; then run_one kev08-capture A5-kev-0.8b --capture-kernel-pins; fi
if [[ $fail -eq 0 ]]; then run_one qwen08-capture A5-qwen3.5-0.8b-base --capture-kernel-pins; fi
if [[ $fail -eq 0 ]]; then run_one qwen4-capture A5-qwen3.5-4b-base --capture-kernel-pins; fi

# ---- receipts --------------------------------------------------------------
python3 - "$RUN" "$PHASE2" "$PINNED_RUN" "$CAPTURE_RUN" <<'PY'
import hashlib, json, sys
from pathlib import Path

run, phase2, pinned_run, capture_run = map(Path, sys.argv[1:5])
out = {"schema": "compute_a5_pinned_dev_measurement_20261208/v1", "arms": {}}
ok = True

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

a5 = phase2 / pinned_run / "A5" / "attempt-01"
try:
    c = json.loads((a5 / "complete.json").read_bytes())
    out["arms"]["A5"] = {
        "complete_sha256": sha(a5 / "complete.json"),
        "within_ceiling": c.get("within_ceiling"),
        "n_compared": c.get("dev_replay", {}).get("n_compared"),
        "max_abs_error": c.get("dev_replay", {}).get("max_abs_error"),
        "bit_identical_rows": c.get("kernel_replay", {}).get("bit_identical_rows"),
        "max_abs_logit_error": c.get("kernel_replay", {}).get("max_abs_logit_error"),
        "autotune_lines": c.get("kernel_replay", {}).get("autotune_lines"),
        "settings_sha256": c.get("kernel_replay", {}).get("settings_sha256"),
        "gpu_isolation": c.get("kernel_replay", {}).get("gpu_isolation"),
    }
    r = out["arms"]["A5"]
    if not (r["within_ceiling"] is True and r["n_compared"] == 371
            and r["max_abs_error"] == 0 and r["bit_identical_rows"] == 371
            and r["max_abs_logit_error"] == 0 and r["autotune_lines"] == 0):
        ok = False
except Exception as exc:  # noqa: BLE001
    out["arms"]["A5"] = {"error": repr(exc)}
    ok = False

for arm in ("A5-kev-0.8b", "A5-qwen3.5-0.8b-base", "A5-qwen3.5-4b-base"):
    root = phase2 / capture_run / arm / "attempt-01"
    try:
        k = json.loads((root / "kernel-settings.json").read_bytes())
        c = json.loads((root / "complete.json").read_bytes())
        out["arms"][arm] = {
            "kernel_settings_sha256": sha(root / "kernel-settings.json"),
            "complete_sha256": sha(root / "complete.json"),
            "n_rows": k.get("n_rows"), "bit_identical_rows": k.get("bit_identical_rows"),
            "autotune_lines": k.get("autotune_lines"), "settings": k.get("settings"),
            "max_abs_error": c.get("dev_replay", {}).get("max_abs_error"),
            "max_abs_logit_error": c.get("kernel_replay", {}).get("max_abs_logit_error"),
        }
        r = out["arms"][arm]
        if not (r["n_rows"] == 371 and r["bit_identical_rows"] == 371
                and r["max_abs_error"] == 0 and r["max_abs_logit_error"] == 0
                and all(r["settings"].values())):
            ok = False
    except Exception as exc:  # noqa: BLE001
        out["arms"][arm] = {"error": repr(exc)}
        ok = False

out["verdict"] = "PASS" if ok else "FAIL"
(run / "summary.json").write_text(json.dumps(out, sort_keys=True, indent=2) + "\n")
print("SUMMARY " + json.dumps(out, sort_keys=True))
raise SystemExit(0 if ok else 2)
PY
summary_rc=$?
cp -a "$PHASE2/$PINNED_RUN" "$RUN/captures-pinned" 2>/dev/null || true
cp -a "$PHASE2/$CAPTURE_RUN" "$RUN/captures-kernel-settings" 2>/dev/null || true
(cd "$RUN" && find . -type f ! -name SHA256SUMS.PINNED -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS.PINNED)

if [[ $fail -ne 0 || $summary_rc -ne 0 ]]; then
  status "EXIT=2 $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "A5PIN_EXIT=2"
  exit 2
fi
status "EXIT=0 DONE $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "A5PIN_EXIT=0"
