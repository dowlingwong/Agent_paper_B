#!/bin/bash
# Read-only capture of the Step5 infer/freeze receipts. Never copies the
# private prediction vectors or attempt payloads; only hashes, counts and the
# hash-only FREEZE.json/RUN.json receipts.
set -euo pipefail
RUN=${1:?usage: capture_remote.sh RUN_DIR OUT_DIR}
D=$(dirname "$RUN")
OUT=$2
mkdir -p "$OUT"
cp "$RUN/RUN.json" "$OUT/RUN.json"
cp "$RUN/FREEZE.json" "$OUT/FREEZE.json"
cp "$RUN/READY_FOR_FREEZE.json" "$OUT/READY_FOR_FREEZE.json" 2>/dev/null || true
cp "$D/freeze-20261210a.stdout.log" "$OUT/freeze.stdout.log" 2>/dev/null || true
cp "$D/freeze-20261210a.stderr.log" "$OUT/freeze.stderr.log" 2>/dev/null || true
cp "$D/step5-infer-freeze-20261210a.log" "$OUT/infer-freeze.log" 2>/dev/null || true
cp "$D/step5-infer-freeze-20261210a.exit" "$OUT/infer-freeze.exit" 2>/dev/null || true
(
cd "$RUN"
sha256sum RUN.json FREEZE.json predictions.jsonl failures.jsonl attempts.jsonl 2>&1
sha256sum "$D/step5-smoke-1.json" 2>&1
) > "$OUT/run-files.sha256"
python3 - "$RUN" "$D/step5-smoke-1.json" > "$OUT/summary.json" <<'PY'
import json, sys
from collections import Counter
run_dir, smoke_path = sys.argv[1:3]
freeze = json.load(open(run_dir + "/FREEZE.json"))
attempts = [json.loads(line) for line in open(run_dir + "/attempts.jsonl") if line.strip()]
outcomes = Counter(str(row.get("outcome")) for row in attempts)
summary = {
    "freeze": freeze,
    "attempt_outcomes": dict(outcomes),
    "attempt_rows": len(attempts),
    "unique_proposal_ids": len({row.get("proposal_id") for row in attempts}),
    "smoke_receipt_sha256": __import__("hashlib").sha256(open(smoke_path, "rb").read()).hexdigest(),
}
print(json.dumps(summary, indent=1, sort_keys=True))
PY
{
  echo "captured_utc $(date -u +%FT%TZ)"
  echo "run_dir $RUN"
  echo "freeze_sha256 $(sha256sum "$RUN/FREEZE.json" | cut -d' ' -f1)"
  echo "run_sha256 $(sha256sum "$RUN/RUN.json" | cut -d' ' -f1)"
  echo "predictions_sha256 $(sha256sum "$RUN/predictions.jsonl" | cut -d' ' -f1)"
  echo "failures_sha256 $(sha256sum "$RUN/failures.jsonl" | cut -d' ' -f1)"
  echo "attempts_sha256 $(sha256sum "$RUN/attempts.jsonl" | cut -d' ' -f1)"
  echo "smoke_receipt_sha256 $(sha256sum "$D/step5-smoke-1.json" | cut -d' ' -f1)"
} > "$OUT/remote-paths.txt"
(cd "$OUT" && sha256sum * > SHA256SUMS)
cat "$OUT/remote-paths.txt"
