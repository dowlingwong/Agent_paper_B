#!/usr/bin/env bash
# compute/20261208-01 (8 Dec 2026): three-arm pinned dev measurement on the
# already-captured A5 control settings, completing the four-arm pinned set with
# the A5 receipt at bd7c2189.  Admission: coordinator card b0bf6e26 (review
# P4_A5_CAPTURE_BIND_CLAUDE_REVIEW @ a4cac9d8, ACCEPTED @ 12789891).
# Dev rows only; clean checkout 12789891; one process at a time on Ada card 0;
# every PID must appear on the leased UUID only.  No test proposal, table,
# ledger, G.5 row or label is read; no predictions are written.
set -uo pipefail

BASE=/data1/zli538/paperb_d3b_dev_replay_20261208
RUN=$BASE/four-arm-20261208a
CODE=$BASE/code-12789891
PHASE2=/data1/zli538/paperb_p4_phase2_20261206
ASSETS=$PHASE2/assets
HARNESS=/data1/zli538/paperb_p4_20261127/harness
PY=/data1/zli538/paperb_p4_20261127/venv/bin/python
COMMIT=127898913820e203cf84acbc692bcd4817238ba7
HARNESS_PIN=897d83c8efa364ec2fdd37288241cc42e01d7274
ENTRY="$CODE/r1/scripts/htcondor/trackp_p4/p4_predict_only.py"
C0=GPU-9be33fd1-8eeb-497d-772a-87362d6720be
PINNED_RUN=trackp-p4-p2-a5-dev-replay-20261208-pinned
A5_COMPLETE_SHA=ed8233df68b7d54aa864d8c362940d21619ebf2dc6ba6d3a0838b34240877c58
INPUTS="$CODE/docs/r1/proposals/trackp_p4_predict_only_20261208/INPUTS.json"

declare -A DEVP=(
  [A5-kev-0.8b]=f1ed96656895e93f79b892a193a0d5bfec0dac75f37057d70e702b23be90a07d
  [A5-qwen3.5-0.8b-base]=298e893e90324623f747b7f7c4dc3c2fbbcb97cbcec2a76f1dbe50a4404b51bd
  [A5-qwen3.5-4b-base]=11d8a2086e6ac692c3fe8116a9be4dc6022994a607b1bcea66a7b3f8c7fbc6e2
)

mkdir -p "$RUN/logs" "$RUN/legs"
exec > >(tee -a "$RUN/logs/driver.log") 2>&1
status() { printf '%s\n' "$*" > "$RUN/status"; }
status "RUNNING $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "A5FOUR_START $(date -u +%Y-%m-%dT%H:%M:%SZ) host=$(hostname) user=$(id -un) run=$RUN"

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
[[ "$head" == "$COMMIT" ]] || { echo "A5FOUR_FAIL HEAD=$head"; fail=1; }
[[ -z "$(git -C "$CODE" status --porcelain --untracked-files=no 2>/dev/null)" ]] || { echo "A5FOUR_FAIL code dirty"; fail=1; }
[[ "$(git -C "$HARNESS" rev-parse HEAD 2>/dev/null)" == "$HARNESS_PIN" ]] || { echo "A5FOUR_FAIL harness pin"; fail=1; }
[[ -z "$(git -C "$HARNESS" status --porcelain --untracked-files=no 2>/dev/null)" ]] || { echo "A5FOUR_FAIL harness dirty"; fail=1; }
used=$(nvidia-smi -i "$C0" --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null)
apps=$(nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader 2>/dev/null | grep -c "$C0" || true)
echo "PREFLIGHT card0 uuid=$C0 mem_used_mib=${used:-?} apps=$apps head=$head harness=$HARNESS_PIN"
{ [[ "${used:-99999}" -le 200 ]] && [[ "$apps" -eq 0 ]]; } || { echo "A5FOUR_FAIL card busy"; fail=1; }
[[ -s "$INPUTS" ]] || { echo "A5FOUR_FAIL missing INPUTS"; fail=1; }
a5="$PHASE2/$PINNED_RUN/A5/attempt-01/complete.json"
[[ -s "$a5" ]] || { echo "A5FOUR_FAIL missing A5 pinned receipt"; fail=1; }
if [[ -s "$a5" ]]; then
  got=$(sha256sum "$a5" | cut -d' ' -f1)
  [[ "$got" == "$A5_COMPLETE_SHA" ]] || { echo "A5FOUR_FAIL A5 receipt sha=$got"; fail=1; }
fi
for arm in A5-kev-0.8b A5-qwen3.5-0.8b-base A5-qwen3.5-4b-base; do
  [[ ! -e "$PHASE2/$PINNED_RUN/$arm/attempt-01" ]] || { echo "A5FOUR_FAIL stale attempt $arm"; fail=1; }
  p="$PHASE2/trackp-p4-p2-a5-dev-replay-20261208/prompts/$arm.json"
  [[ -s "$p" ]] || { echo "A5FOUR_FAIL missing projection $arm"; fail=1; }
done
if [[ $fail -ne 0 ]]; then
  status "EXIT=3 PREFLIGHT $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "A5FOUR_EXIT=3"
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
  if [[ -n "$foreign" ]]; then echo "A5FOUR_FAIL $name PID on foreign card $foreign"; fail=1; fi
  if [[ "$rc" -eq 0 && "$seen" -ne 1 ]]; then echo "A5FOUR_FAIL $name no PID observed on leased card"; fail=1; fi
  [[ $rc -eq 0 ]] || fail=1
  return $rc
}

# (a) three pinned arms from the capture-bind INPUTS.json; A5 already measured.
run_one kev08-pinned A5-kev-0.8b
if [[ $fail -eq 0 ]]; then run_one qwen08-pinned A5-qwen3.5-0.8b-base; fi
if [[ $fail -eq 0 ]]; then run_one qwen4-pinned A5-qwen3.5-4b-base; fi

# ---- receipts --------------------------------------------------------------
python3 - "$RUN" "$PHASE2" "$PINNED_RUN" "$CODE" "$A5_COMPLETE_SHA" <<'PY'
import hashlib, json, sys
from pathlib import Path

run, phase2, pinned_run, code, a5_sha = map(Path, sys.argv[1:6])
run, phase2, code = Path(run), Path(phase2), Path(code)
out = {
    "schema": "compute_a5_four_arm_pinned_dev_measurement_20261208/v1",
    "code_commit": "127898913820e203cf84acbc692bcd4817238ba7",
    "a5_receipt_commit": "bd7c2189d03dcbbe6fa444c22097fb77e5066747",
    "arms": {},
}
ok = True

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

inputs = json.loads((code / "docs/r1/proposals/trackp_p4_predict_only_20261208/INPUTS.json").read_bytes())
expected_settings = {k: v["sha256"] for k, v in inputs["kernel_settings"].items()}
expected_ref = inputs["kernel_reference_logits"]

# A5 pinned receipt from the earlier admitted run.
a5 = phase2 / pinned_run / "A5" / "attempt-01"
try:
    c = json.loads((a5 / "complete.json").read_bytes())
    r = out["arms"]["A5"] = {
        "complete_sha256": sha(a5 / "complete.json"),
        "run_id": c.get("authority", {}).get("run_id"),
        "code_commit": c.get("authority", {}).get("code_commit"),
        "inputs_sha256": c.get("authority", {}).get("inputs_sha256"),
        "n_compared": c.get("dev_replay", {}).get("n_compared"),
        "max_abs_error": c.get("dev_replay", {}).get("max_abs_error"),
        "dev_prompt_sha256": c.get("dev_replay", {}).get("dev_prompt_sha256"),
        "bit_identical_rows": c.get("kernel_replay", {}).get("bit_identical_rows"),
        "max_abs_logit_error": c.get("kernel_replay", {}).get("max_abs_logit_error"),
        "autotune_lines": c.get("kernel_replay", {}).get("autotune_lines"),
        "settings_sha256": c.get("kernel_replay", {}).get("settings_sha256"),
        "reference_logits_sha256": c.get("kernel_replay", {}).get("reference_logits_sha256"),
        "within_ceiling": c.get("within_ceiling"),
        "held_device_hours": c.get("lease", {}).get("held_device_hours"),
        "gpu_isolation": c.get("kernel_replay", {}).get("gpu_isolation"),
    }
    if not (r["complete_sha256"] == str(a5_sha) and r["within_ceiling"] is True
            and r["n_compared"] == 371 and r["max_abs_error"] == 0
            and r["bit_identical_rows"] == 371 and r["max_abs_logit_error"] == 0
            and r["autotune_lines"] == 0
            and r["settings_sha256"] == expected_settings["A5"]
            and r["reference_logits_sha256"] == expected_ref["A5"]):
        ok = False
except Exception as exc:  # noqa: BLE001
    out["arms"]["A5"] = {"error": repr(exc)}
    ok = False

for arm in ("A5-kev-0.8b", "A5-qwen3.5-0.8b-base", "A5-qwen3.5-4b-base"):
    root = phase2 / pinned_run / arm / "attempt-01"
    try:
        c = json.loads((root / "complete.json").read_bytes())
        r = out["arms"][arm] = {
            "complete_sha256": sha(root / "complete.json"),
            "run_id": c.get("authority", {}).get("run_id"),
            "code_commit": c.get("authority", {}).get("code_commit"),
            "inputs_sha256": c.get("authority", {}).get("inputs_sha256"),
            "n_compared": c.get("dev_replay", {}).get("n_compared"),
            "max_abs_error": c.get("dev_replay", {}).get("max_abs_error"),
            "dev_prompt_sha256": c.get("dev_replay", {}).get("dev_prompt_sha256"),
            "bit_identical_rows": c.get("kernel_replay", {}).get("bit_identical_rows"),
            "max_abs_logit_error": c.get("kernel_replay", {}).get("max_abs_logit_error"),
            "autotune_lines": c.get("kernel_replay", {}).get("autotune_lines"),
            "settings_sha256": c.get("kernel_replay", {}).get("settings_sha256"),
            "reference_logits_sha256": c.get("kernel_replay", {}).get("reference_logits_sha256"),
            "within_ceiling": c.get("within_ceiling"),
            "held_device_hours": c.get("lease", {}).get("held_device_hours"),
            "gpu_isolation": c.get("kernel_replay", {}).get("gpu_isolation"),
        }
        if not (r["within_ceiling"] is True and r["n_compared"] == 371
                and r["max_abs_error"] == 0 and r["bit_identical_rows"] == 371
                and r["max_abs_logit_error"] == 0 and r["autotune_lines"] == 0
                and r["settings_sha256"] == expected_settings[arm]
                and r["reference_logits_sha256"] == expected_ref[arm]
                and r["code_commit"] == out["code_commit"]):
            ok = False
    except Exception as exc:  # noqa: BLE001
        out["arms"][arm] = {"error": repr(exc)}
        ok = False

out["verdict"] = "PASS" if ok else "FAIL"
(run / "measurement-manifest.json").write_text(json.dumps(out, sort_keys=True, indent=2) + "\n")
print("SUMMARY " + json.dumps(out, sort_keys=True))
raise SystemExit(0 if ok else 2)
PY
summary_rc=$?

# Copy the four attempt receipts into the delivery run root (sources untouched).
for arm in A5 A5-kev-0.8b A5-qwen3.5-0.8b-base A5-qwen3.5-4b-base; do
  mkdir -p "$RUN/captures/$arm"
  cp -a "$PHASE2/$PINNED_RUN/$arm/attempt-01/." "$RUN/captures/$arm/" 2>/dev/null || true
done
(cd "$RUN" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS)

if [[ $fail -ne 0 || $summary_rc -ne 0 ]]; then
  status "EXIT=2 $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "A5FOUR_EXIT=2"
  exit 2
fi
status "EXIT=0 DONE $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "A5FOUR_EXIT=0"
