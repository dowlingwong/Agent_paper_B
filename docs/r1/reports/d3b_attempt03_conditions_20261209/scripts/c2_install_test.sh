#!/usr/bin/env bash
# C2 install and unit checks on the host tool.  Installs the reviewed
# make_launch.py and the two a02 ledgers, then checks the positive cases with the
# signed validator and the refusal cases with the host tool.  No campaign.
set -uo pipefail
RECORD=${1:?usage: c2_install_test.sh RECORD_DIR FRESH_OUTPUT_DIR}
OUT=${2:?usage: c2_install_test.sh RECORD_DIR FRESH_OUTPUT_DIR}
if [ -e "$OUT" ]; then echo "STOP: refusing an existing output dir $OUT" >&2; exit 77; fi
mkdir -p "$OUT"
R=/data1/zli538/paperb_d3b_prod_20261208
PY=/data1/zli538/paperb_d3a_20261129/venv/bin/python
MANIFEST=$R/code/docs/r1/proposals/d3b_launch_prep_20261208/campaign_manifest.draft.json
ROSTER=$R/auth/chunk_roster.20261208.json
LEASE=/data1/zli538/r1_locks/gpu5.lock
UUID=GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d

install -m 644 "$RECORD/make_launch.py" "$R/make_launch.py"
install -m 644 "$RECORD/ledgers/retry-ledger-01-A3-digits_mlp.json" "$R/auth/retry-ledger-01.json"
install -m 644 "$RECORD/ledgers/retry-ledger-02-A5-digits_mlp.json" "$R/auth/retry-ledger-02.json"
sha256sum "$R/make_launch.py" "$R/auth/retry-ledger-01.json" "$R/auth/retry-ledger-02.json" > "$OUT/installed.sha256"
cat "$OUT/installed.sha256"

gen() { # arm node ledger out
  local arm=$1 node=$2 ledger=${3:-} out=$4
  local args=(--manifest "$MANIFEST" --roster "$ROSTER" --arm "$arm" --node "$node"
    --lease "$LEASE" --gpu-uuid "$UUID" --attempt a03
    --observed "$OUT/observed-$arm.json" --out "$out")
  [ -n "$ledger" ] && args+=(--retry-ledger "$ledger")
  "$PY" -B "$R/make_launch.py" "${args[@]}"
}

# Positive cases: the signed validator re-checks each prior loss receipt.
gen A3 digits_mlp "$R/auth/retry-ledger-01.json" "$OUT/launch-01.json" > "$OUT/gen-01.txt" 2>&1 \
  || { echo "C2_FAIL generate-01" >&2; exit 1; }
gen A5 digits_mlp "$R/auth/retry-ledger-02.json" "$OUT/launch-02.json" > "$OUT/gen-02.txt" 2>&1 \
  || { echo "C2_FAIL generate-02" >&2; exit 1; }
PYTHONPATH="$R/code" "$PY" -B - "$OUT/launch-01.json" "$OUT/launch-02.json" <<'PY' > "$OUT/validator.txt" 2>&1
import json, sys
from r1.c3.d3.evidence_accounting import check_retry_ledger
for path in sys.argv[1:]:
    launch = json.load(open(path))
    ledger = check_retry_ledger(launch)
    print(path, "attempts", [(a["attempt_id"], a["state"]) for a in ledger["attempts"]])
PY
[ "$?" = "0" ] || { echo "C2_FAIL signed-validator" >&2; exit 1; }

# Negative cases: wrong chunk identity and a non-current last attempt.
if gen A3 digits_mlp "$R/auth/retry-ledger-02.json" "$OUT/bad-chunk.json" > "$OUT/bad-chunk.txt" 2>&1; then
  echo "C2_FAIL wrong-chunk was accepted" >&2; exit 1
fi
python3 - "$R/auth/retry-ledger-01.json" "$OUT/tampered.json" <<'PY'
import json, sys
ledger = json.load(open(sys.argv[1]))
ledger["attempts"][-1] = {"attempt_id": "a99", "state": "current"}
open(sys.argv[2], "w").write(json.dumps(ledger, indent=1, sort_keys=True) + "\n")
PY
if gen A3 digits_mlp "$OUT/tampered.json" "$OUT/bad-current.json" > "$OUT/bad-current.txt" 2>&1; then
  echo "C2_FAIL non-current last attempt was accepted" >&2; exit 1
fi
# Negative case: a current-ledger with a forged prior receipt must fail the signed validator.
python3 - "$OUT/launch-01.json" "$OUT/forged-launch.json" <<'PY'
import json, sys
launch = json.load(open(sys.argv[1]))
launch["retry_ledger"]["attempts"][0]["job_record_sha256"] = "0" * 64
json.dump(launch, open(sys.argv[2], "w"), indent=1, sort_keys=True)
PY
if PYTHONPATH="$R/code" "$PY" -B - "$OUT/forged-launch.json" <<'PY' > "$OUT/forged.txt" 2>&1
import json, sys
from r1.c3.d3.evidence_accounting import check_retry_ledger, AccountingStop
try:
    check_retry_ledger(json.load(open(sys.argv[1])))
except AccountingStop as exc:
    print("refused:", exc)
    raise SystemExit(3)
raise SystemExit(0)
PY
then
  echo "C2_FAIL forged receipt was accepted" >&2; exit 1
fi

{
  echo "C2_PASS"
  echo "positive: launch-01 and launch-02 pass the signed validator"
  echo "negative: wrong chunk identity refused; a02 last entry refused; forged receipt refused"
} | tee "$OUT/result.txt"
