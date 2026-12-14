#!/usr/bin/env bash
# compute/20261213-10 route 1 RT-1 (launcher harness from spec) + RT-2
# supersession chains (paper d50ef40e1, harness 51c4a169). Engineering only:
# no lease, GPU, model, campaign or protected read.
set -euo pipefail

ROOT=/home/dowling/r1_tracks/d3c_route1_rt_20261214a
PAPER_SRC=/home/dowling/r1_tracks/d3c_smoke_20261213a/paper
HARNESS_SRC=/home/dowling/r1_tracks/d3c_smoke_20261213a/harness
PY=/home/dowling/r1_tracks/d3c_smoke_20261213b/envs/torch312-np244/bin/python
PAPER_TIP=d50ef40e1d9d2dd39d7559a68fbf8d7e24f3059e
PAPER_TIP_TREE=1cdc577b64c7ecdadcd6057d56a55f4dd874581c
PAPER_BASE=8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4
HARNESS_TIP=51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09
HARNESS_TIP_TREE=932aabe52a243091b8e284d0622c6fb8e632e849
HARNESS_BASE=100dd560a3819853aebe2d366eca581e0bd3014a
HARNESS_STATIC=0af0a49c4bee598231ab6f2193d3e25a93838a9b
PAPER_URL=https://github.com/dowlingwong/Agent_paper_B.git
HARNESS_URL=https://github.com/dowlingwong/autoresearch_harness.git
LOG=$ROOT/run.log

fail() { echo "STOP: $*" >&2; exit 2; }
note() { echo "[$(date -u +%FT%TZ)] PASS: $*"; }

test ! -e "$ROOT" || fail "output root already exists: $ROOT"
test -d "$PAPER_SRC/.git" || fail "paper source clone missing"
test -d "$HARNESS_SRC/.git" || fail "harness source clone missing"
test -x "$PY" || fail "interpreter missing: $PY"
test "$("$PY" -c 'import numpy; print(numpy.__version__)')" = "2.4.4" || fail "numpy is not 2.4.4"
free_kb=$(df -Pk /home/dowling | awk 'NR==2 {print $4}')
test "$free_kb" -ge 5242880 || fail "less than 5 GiB free on the staging volume"
mkdir -p "$ROOT"
exec > >(tee -a "$LOG") 2>&1
echo "[$(date -u +%FT%TZ)] remote-name=d3c-route1-rt-20261214a task=compute/20261213-10 host=$(hostname)"
echo "[$(date -u +%FT%TZ)] interpreter=$PY ($("$PY" -V 2>&1), numpy $("$PY" -c 'import numpy; print(numpy.__version__)'))"

# ---------- fresh checkouts ----------
git clone --quiet --no-hardlinks "$PAPER_SRC" "$ROOT/paper_tip"
git -C "$ROOT/paper_tip" fetch --quiet --no-tags "$PAPER_URL" \
  refs/heads/compute-20261214-10-route1-rt:refs/remotes/origin/compute-20261214-10-route1-rt \
  refs/heads/c1-chain-checkout-20261210:refs/remotes/origin/c1-chain-checkout-20261210
git -C "$ROOT/paper_tip" checkout --quiet --detach "$PAPER_TIP"
test "$(git -C "$ROOT/paper_tip" rev-parse HEAD)" = "$PAPER_TIP" || fail "paper tip mismatch"
test "$(git -C "$ROOT/paper_tip" rev-parse HEAD^{tree})" = "$PAPER_TIP_TREE" || fail "paper tip tree mismatch"
test -z "$(git -C "$ROOT/paper_tip" status --porcelain)" || fail "paper tip dirty"

git clone --quiet --no-hardlinks "$PAPER_SRC" "$ROOT/paper_base"
git -C "$ROOT/paper_base" fetch --quiet --no-tags "$PAPER_URL" \
  refs/heads/c1-chain-checkout-20261210:refs/remotes/origin/c1-chain-checkout-20261210
git -C "$ROOT/paper_base" checkout --quiet --detach "$PAPER_BASE"
test "$(git -C "$ROOT/paper_base" rev-parse HEAD)" = "$PAPER_BASE" || fail "paper base mismatch"
test -z "$(git -C "$ROOT/paper_base" status --porcelain)" || fail "paper base dirty"

git clone --quiet --no-hardlinks "$HARNESS_SRC" "$ROOT/harness_tip"
git -C "$ROOT/harness_tip" fetch --quiet --no-tags "$HARNESS_URL" \
  refs/heads/compute-20261214-d3c-data-link:refs/remotes/origin/compute-20261214-d3c-data-link
git -C "$ROOT/harness_tip" checkout --quiet --detach "$HARNESS_TIP"
test "$(git -C "$ROOT/harness_tip" rev-parse HEAD)" = "$HARNESS_TIP" || fail "harness tip mismatch"
test "$(git -C "$ROOT/harness_tip" rev-parse HEAD^{tree})" = "$HARNESS_TIP_TREE" || fail "harness tip tree mismatch"
test -z "$(git -C "$ROOT/harness_tip" status --porcelain)" || fail "harness tip dirty"

git clone --quiet --no-hardlinks "$HARNESS_SRC" "$ROOT/harness_base"
git -C "$ROOT/harness_base" checkout --quiet --detach "$HARNESS_BASE"
test "$(git -C "$ROOT/harness_base" rev-parse HEAD)" = "$HARNESS_BASE" || fail "harness base mismatch"
test -z "$(git -C "$ROOT/harness_base" status --porcelain)" || fail "harness base dirty"

git clone --quiet --no-hardlinks "$HARNESS_SRC" "$ROOT/harness_static"
git -C "$ROOT/harness_static" checkout --quiet --detach "$HARNESS_STATIC"
test "$(git -C "$ROOT/harness_static" rev-parse HEAD)" = "$HARNESS_STATIC" || fail "static harness mismatch"
test -z "$(git -C "$ROOT/harness_static" status --porcelain)" || fail "static harness dirty"

mkdir -p "$ROOT/focused" "$ROOT/suite" "$ROOT/tool-inputs"
export PATH="$(dirname "$PY"):$PATH"
export PYTHONDONTWRITEBYTECODE=1 COPYFILE_DISABLE=1
note "checkouts: paper_tip $PAPER_TIP tree $PAPER_TIP_TREE; paper_base $PAPER_BASE; harness_tip $HARNESS_TIP tree $HARNESS_TIP_TREE; harness_base $HARNESS_BASE; static $HARNESS_STATIC"

# ---------- final-fixture tool: synthetic note/addendum exercise ----------
cp "$ROOT/paper_tip/r1/tests/fixtures/d3c_smoke_note_d9adc780_signed.md" "$ROOT/tool-inputs/note.md"
cat > "$ROOT/tool-inputs/addendum.json" <<'JSON'
{"pin_supersessions": {"harness_commit": [{"from_sha256": "100dd560a3819853aebe2d366eca581e0bd3014a", "to_sha256": "51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09", "plan_row": "R1-D3C-HARNESS-SUPERSESSION"}]}}
JSON
cat > "$ROOT/tool-inputs/launch-spec.json" <<'JSON'
{"schema": "r1_d3c_launch/v1", "harness_commit": "51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09"}
JSON
cat > "$ROOT/tool-inputs/launch-spec-wrong.json" <<'JSON'
{"schema": "r1_d3c_launch/v1", "harness_commit": "0af0a49c4bee598231ab6f2193d3e25a93838a9b"}
JSON
cd "$ROOT/paper_tip"
"$PY" tools/d3c_final_fixture_receipt.py --harness "$ROOT/harness_tip" --output "$ROOT/final-fixture-tool" \
  --note "$ROOT/tool-inputs/note.md" --addendum "$ROOT/tool-inputs/addendum.json" \
  --launch-spec "$ROOT/tool-inputs/launch-spec.json" > "$ROOT/focused/final-fixture-tool.log" 2>&1 \
  || fail "final-fixture tool positive run failed"
note "final-fixture tool positive receipt $(sha256sum "$ROOT/final-fixture-tool/receipt.json" | awk '{print $1}')"
if "$PY" tools/d3c_final_fixture_receipt.py --harness "$ROOT/harness_tip" --output "$ROOT/final-fixture-tool-negative" \
  --note "$ROOT/tool-inputs/note.md" --addendum "$ROOT/tool-inputs/addendum.json" \
  --launch-spec "$ROOT/tool-inputs/launch-spec-wrong.json" > "$ROOT/focused/final-fixture-tool-negative.log" 2>&1; then
  fail "final-fixture tool accepted a mismatched launch spec"
fi
note "final-fixture tool negative launch-spec mismatch refused as expected"
test ! -e "$ROOT/final-fixture-tool-negative" || fail "negative tool run created an output root"

# ---------- focused checks ----------
run_focused() {
  local label=$1 cwd=$2 harness=$3 log=$4; shift 4
  ( cd "$cwd" && AR_HARNESS_ROOT="$harness" D3C_LAUNCH_HARNESS="$harness" "$@" ) > "$log" 2>&1 || true
  echo "[$(date -u +%FT%TZ)] focused $label: $(tail -1 "$log")"
}

run_focused fixture-static "$ROOT/paper_tip" "$ROOT/harness_static" "$ROOT/focused/fixture-static.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_fixed_smoke_fixture.py
run_focused fixture-launch-new "$ROOT/paper_tip" "$ROOT/harness_tip" "$ROOT/focused/fixture-launch-new.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_per_call_integration.py
run_focused fixture-launch-old "$ROOT/paper_tip" "$ROOT/harness_base" "$ROOT/focused/fixture-launch-old.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_per_call_integration.py
run_focused final-fixture-new "$ROOT/paper_tip" "$ROOT/harness_tip" "$ROOT/focused/final-fixture-new.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_final_fixture_receipt.py r1/tests/test_d3c_smoke_harness.py
run_focused final-fixture-old "$ROOT/paper_tip" "$ROOT/harness_base" "$ROOT/focused/final-fixture-old.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_final_fixture_receipt.py r1/tests/test_d3c_smoke_harness.py
run_focused feature-bytes "$ROOT/paper_tip" "$ROOT/harness_tip" "$ROOT/focused/feature-bytes.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_c4_features.py
run_focused audit-readiness "$ROOT/paper_tip" "$ROOT/harness_tip" "$ROOT/focused/audit-readiness.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_audit.py
run_focused smoke-driver "$ROOT/paper_tip" "$ROOT/harness_tip" "$ROOT/focused/smoke-driver.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_smoke.py
run_focused smoke-runner "$ROOT/paper_tip" "$ROOT/harness_tip" "$ROOT/focused/smoke-runner.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_runner.py
run_focused launcher "$ROOT/paper_tip" "$ROOT/harness_tip" "$ROOT/focused/launcher.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_sidecar_launcher.py
run_focused harness-c1 "$ROOT/harness_tip" "$ROOT/harness_tip" "$ROOT/focused/harness-c1.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE tests/trackg/test_trackg_d3c_c1.py
run_focused harness-integration "$ROOT/harness_tip" "$ROOT/harness_tip" "$ROOT/focused/harness-integration.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE tests/trackg/test_trackg_d3c_c123_integration.py tests/trackg/test_trackg_d3c_verify_seed_provider.py
run_focused noise-floor "$ROOT/harness_tip" "$ROOT/harness_tip" "$ROOT/focused/noise-floor.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE \
  tests/trackg/test_trackg_noise_floor.py::test_load_node_checks_the_pins \
  tests/trackg/test_trackg_noise_floor.py::test_data_link_is_left_out_of_the_pin_and_the_data_manifest_is_checked
run_focused t0-identity "$ROOT/harness_tip" "$ROOT/harness_tip" "$ROOT/focused/t0-identity.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE \
  tests/trackg/test_trackg_t0_identity.py::test_no_base_file_differs_and_no_t0_module_imports_trackg \
  tests/trackg/test_trackg_t0_identity.py::test_normalisation_touches_only_the_documented_fields

# ---------- matched full suite: paper base then tip ----------
cd "$ROOT/paper_base"
AR_HARNESS_ROOT="$ROOT/harness_tip" PYTHONPATH="$ROOT/paper_base" TMPDIR="$(mktemp -d /tmp/d3c-rt-paper-base-XXXXXX)" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests \
  > "$ROOT/suite/paper-base.log" 2>&1 || true
echo "$(date -u +%FT%TZ) paper base suite finished" >> "$ROOT/suite/progress.log"
cd "$ROOT/paper_tip"
AR_HARNESS_ROOT="$ROOT/harness_tip" PYTHONPATH="$ROOT/paper_tip" TMPDIR="$(mktemp -d /tmp/d3c-rt-paper-tip-XXXXXX)" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests \
  > "$ROOT/suite/paper-tip.log" 2>&1 || true
echo "$(date -u +%FT%TZ) paper tip suite finished" >> "$ROOT/suite/progress.log"

# ---------- matched full suite: harness base then tip ----------
cd "$ROOT/harness_base"
PYTHONPATH="$ROOT/harness_base/src" TMPDIR="$(mktemp -d /tmp/d3c-rt-harness-base-XXXXXX)" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors tests \
  > "$ROOT/suite/harness-base.log" 2>&1 || true
echo "$(date -u +%FT%TZ) harness base suite finished" >> "$ROOT/suite/progress.log"
cd "$ROOT/harness_tip"
PYTHONPATH="$ROOT/harness_tip/src" TMPDIR="$(mktemp -d /tmp/d3c-rt-harness-tip-XXXXXX)" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors tests \
  > "$ROOT/suite/harness-tip.log" 2>&1 || true
echo "$(date -u +%FT%TZ) harness tip suite finished" >> "$ROOT/suite/progress.log"

python3 - "$ROOT" "$PAPER_TIP" "$PAPER_BASE" "$PAPER_TIP_TREE" "$HARNESS_TIP" "$HARNESS_BASE" "$HARNESS_TIP_TREE" <<'PY'
import json, re, sys
from pathlib import Path
root = Path(sys.argv[1])
paper_tip, paper_base, paper_tree, harness_tip, harness_base, harness_tree = sys.argv[2:8]

def ids(path):
    rows = []
    for line in Path(path).read_text(errors="replace").splitlines():
        m = re.match(r"^(FAILED|ERROR)\s+(\S+)", line)
        if m:
            rows.append(m.group(2))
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
        if m:
            out[key] = int(m.group(1))
    return out

focused = {}
for log in sorted((root / "focused").glob("*.log")):
    text = log.read_text(errors="replace")
    tail = [line for line in text.splitlines() if re.search(r"\b(?:passed|failed|error|errors|skipped)\b.* in [0-9.]+s", line)]
    line = tail[-1] if tail else ""
    focused[log.stem] = {
        "summary": line,
        "skipped": bool(re.search(r"\b[1-9]\d* skipped\b", line)),
        "failed_or_error": bool(re.search(r"\b[1-9]\d* (?:failed|error|errors)\b", line)),
    }

def suite(label, base_path, tip_path, base_commit, tip_commit, command):
    base_ids, tip_ids = ids(base_path), ids(tip_path)
    return {
        "label": label, "base_commit": base_commit, "tip_commit": tip_commit,
        "command": command, "base": counts(base_path), "tip": counts(tip_path),
        "base_failure_error_ids": base_ids, "tip_failure_error_ids": tip_ids,
        "new_failure_error_ids": sorted(set(tip_ids) - set(base_ids)),
        "missing_failure_error_ids": sorted(set(base_ids) - set(tip_ids)),
        "zero_new_failures": set(tip_ids) <= set(base_ids),
    }

paper_suite = suite("paper", root / "suite/paper-base.log", root / "suite/paper-tip.log",
                    paper_base, paper_tip,
                    "python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests")
harness_suite = suite("harness", root / "suite/harness-base.log", root / "suite/harness-tip.log",
                      harness_base, harness_tip,
                      "python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors tests")
result = {
    "paper": {**paper_suite, "tip_tree": paper_tree, "harness_commit": harness_tip},
    "harness": {**harness_suite, "tip_tree": harness_tree},
    "focused": focused,
    "interpreter": sys.executable,
}
(root / "suite/compare.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
print("PAPER_SUITE", json.dumps({"base": paper_suite["base"], "tip": paper_suite["tip"],
                                 "new": paper_suite["new_failure_error_ids"],
                                 "missing": paper_suite["missing_failure_error_ids"]}, sort_keys=True))
print("HARNESS_SUITE", json.dumps({"base": harness_suite["base"], "tip": harness_suite["tip"],
                                   "new": harness_suite["new_failure_error_ids"],
                                   "missing": harness_suite["missing_failure_error_ids"]}, sort_keys=True))
print("FOCUSED_COUNTS", json.dumps(focused, sort_keys=True))
PY

{
  echo "task compute/20261213-10 route 1 RT-1 RT-2"
  echo "host $(hostname)"
  echo "paper_tip $PAPER_TIP"
  echo "paper_tip_tree $PAPER_TIP_TREE"
  echo "paper_base $PAPER_BASE"
  echo "harness_tip $HARNESS_TIP"
  echo "harness_tip_tree $HARNESS_TIP_TREE"
  echo "harness_base $HARNESS_BASE"
  echo "harness_static $HARNESS_STATIC"
  echo "finished_utc $(date -u +%FT%TZ)"
} > "$ROOT/run-record.txt"
(cd "$ROOT" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS)
echo "D3C_ROUTE1_RT_SUITES_DONE $(date -u +%FT%TZ)" | tee "$ROOT/DONE"
