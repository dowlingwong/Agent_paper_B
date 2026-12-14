#!/usr/bin/env bash
# compute/20261213-10 route 1: corrected paper-tip matched-suite rerun (same tree, c1 remote ref present).
# Engineering only: no lease, GPU, model, campaign or protected partition.
set -euo pipefail

ROOT=/home/dowling/r1_tracks/d3c_route1_paper_tip_b_20261214a
ORIG=/home/dowling/r1_tracks/d3c_route1_suites_20261214a
PAPER_SRC=/home/dowling/r1_tracks/d3c_smoke_20261213a/paper
PY=/home/dowling/r1_tracks/d3c_smoke_20261213b/envs/torch312-np244/bin/python
PAPER_TIP=6cfa88bf8e66f50972851a72717f9cf3fb72c59f
PAPER_TIP_TREE=1beb3af7d18bdd8ac9fd8fd4febce5cadda02417
HARNESS_TIP=fe04114254b839a9160ea8b80d9803b6cad10814
HARNESS_TIP_TREE=82ca6b20276a4eae28ba4fbac78b71cfbe06bc5a
PAPER_URL=https://github.com/dowlingwong/Agent_paper_B.git

fail() { echo "STOP: $*" >&2; exit 2; }
note() { echo "[$(date -u +%FT%TZ)] PASS: $*"; }

test ! -e "$ROOT" || fail "output root already exists: $ROOT"
test -d "$PAPER_SRC/.git" || fail "paper source clone missing"
test -x "$PY" || fail "interpreter missing: $PY"
test "$("$PY" -c 'import numpy; print(numpy.__version__)')" = "2.4.4" || fail "numpy is not 2.4.4"
test -f "$ORIG/suite/paper-base.log" || fail "original paper base log missing"
test "$(git -C "$ORIG/harness_tip" rev-parse HEAD)" = "$HARNESS_TIP" || fail "orig harness tip mismatch"
test "$(git -C "$ORIG/harness_tip" rev-parse HEAD^{tree})" = "$HARNESS_TIP_TREE" || fail "orig harness tree mismatch"
test -z "$(git -C "$ORIG/harness_tip" status --porcelain)" || fail "orig harness tip dirty"
mkdir -p "$ROOT/suite"
exec > >(tee -a "$ROOT/run.log") 2>&1
echo "[$(date -u +%FT%TZ)] remote-name=d3c-route1-paper-tip-b-20261214a task=compute/20261213-10 host=$(hostname)"
echo "[$(date -u +%FT%TZ)] interpreter=$PY ($("$PY" -V 2>&1), numpy $("$PY" -c 'import numpy; print(numpy.__version__)'))"

git clone --quiet --no-hardlinks "$PAPER_SRC" "$ROOT/paper_tip"
git -C "$ROOT/paper_tip" fetch --quiet --no-tags "$PAPER_URL" \
  refs/heads/compute-20261214-10-data-link:refs/remotes/origin/compute-20261214-10-data-link \
  refs/heads/c1-chain-checkout-20261210:refs/remotes/origin/c1-chain-checkout-20261210
git -C "$ROOT/paper_tip" checkout --quiet --detach "$PAPER_TIP"
test "$(git -C "$ROOT/paper_tip" rev-parse HEAD)" = "$PAPER_TIP" || fail "paper tip mismatch"
test "$(git -C "$ROOT/paper_tip" rev-parse HEAD^{tree})" = "$PAPER_TIP_TREE" || fail "paper tip tree mismatch"
test -z "$(git -C "$ROOT/paper_tip" status --porcelain)" || fail "paper tip dirty"
test "$(git -C "$ROOT/paper_tip" rev-parse refs/remotes/origin/c1-chain-checkout-20261210)" = "3c5d359779cd903bf1a280ca828fec8743137e49" \
  || fail "c1-chain-checkout ref mismatch"
note "paper_tip $PAPER_TIP tree $(git -C "$ROOT/paper_tip" rev-parse HEAD^{tree}) with c1-chain-checkout-20261210=3c5d359779cd903bf1a280ca828fec8743137e49"

cp "$ORIG/suite/paper-base.log" "$ROOT/suite/paper-base.log"
cp "$ORIG/suite/progress.log" "$ROOT/suite/progress-original.log"
export PATH="$(dirname "$PY"):$PATH"
export PYTHONDONTWRITEBYTECODE=1 COPYFILE_DISABLE=1
cd "$ROOT/paper_tip"
AR_HARNESS_ROOT="$ORIG/harness_tip" PYTHONPATH="$ROOT/paper_tip" TMPDIR="$(mktemp -d /tmp/d3c-paper-tip-b-XXXXXX)" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests \
  > "$ROOT/suite/paper-tip.log" 2>&1 || true
echo "$(date -u +%FT%TZ) paper tip corrected suite finished" >> "$ROOT/suite/progress.log"

python3 - "$ROOT" "$PAPER_TIP" "$PAPER_TIP_TREE" "$HARNESS_TIP" <<'PY'
import json, re, sys
from pathlib import Path
root = Path(sys.argv[1]); paper_tip, paper_tree, harness_tip = sys.argv[2:5]
def ids(path):
    rows = []
    for line in Path(path).read_text(errors="replace").splitlines():
        m = re.match(r"^(FAILED|ERROR)\s+(\S+)", line)
        if m: rows.append(m.group(2))
    return sorted(set(rows))
def counts(path):
    text = Path(path).read_text(errors="replace")
    tail = [line for line in text.splitlines()
            if re.search(r"\b(?:passed|failed|error|errors|skipped|warning|warnings)\b.* in [0-9.]+s", line)]
    line = tail[-1] if tail else ""
    out = {"failed": 0, "passed": 0, "skipped": 0, "warnings": 0, "errors": 0, "summary": line}
    for name, key in (("failed", "failed"), ("passed", "passed"), ("skipped", "skipped"),
                      ("error", "errors"), ("errors", "errors"), ("warning", "warnings"),
                      ("warnings", "warnings")):
        m = re.search(r"(\d+) " + name + r"\b", line)
        if m: out[key] = int(m.group(1))
    return out
base_ids, tip_ids = ids(root / "suite/paper-base.log"), ids(root / "suite/paper-tip.log")
result = {
  "label": "paper-corrected-tip",
  "base_commit": "8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4",
  "tip_commit": paper_tip,
  "tip_tree": paper_tree,
  "harness_commit": harness_tip,
  "command": "python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests",
  "base": counts(root / "suite/paper-base.log"),
  "tip": counts(root / "suite/paper-tip.log"),
  "base_failure_error_ids": base_ids,
  "tip_failure_error_ids": tip_ids,
  "new_failure_error_ids": sorted(set(tip_ids) - set(base_ids)),
  "missing_failure_error_ids": sorted(set(base_ids) - set(tip_ids)),
  "zero_new_failures": set(tip_ids) <= set(base_ids),
  "note": "paper-tip rerun with origin/c1-chain-checkout-20261210 ref fetched; paper-base log reused byte-identically from d3c-route1-suites-20261214a",
  "interpreter": sys.executable,
}
(root / "suite/paper-compare.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
print("PAPER_SUITE_CORRECTED", json.dumps({"base": result["base"], "tip": result["tip"],
      "new": result["new_failure_error_ids"], "missing": result["missing_failure_error_ids"]}, sort_keys=True))
PY

{
  echo "task compute/20261213-10 route 1 corrected paper-tip suite"
  echo "host $(hostname)"
  echo "paper_tip $PAPER_TIP"
  echo "paper_tip_tree $PAPER_TIP_TREE"
  echo "harness_tip $HARNESS_TIP"
  echo "c1_ref 3c5d359779cd903bf1a280ca828fec8743137e49"
  echo "finished_utc $(date -u +%FT%TZ)"
} > "$ROOT/run-record.txt"
(cd "$ROOT/suite" && sha256sum paper-base.log paper-tip.log paper-compare.json progress.log > SHA256SUMS)
sha256sum "$ROOT/run.log" > "$ROOT/run-log.sha256"
echo "D3C_ROUTE1_PAPER_TIP_B_DONE $(date -u +%FT%TZ)" | tee "$ROOT/DONE"
