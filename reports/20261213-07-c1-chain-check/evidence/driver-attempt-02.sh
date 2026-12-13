#!/usr/bin/env bash
# compute/20261213-07 attempt 2 — C1 label-free chain check, per the revised COMPUTE_HANDOFF.
set -euo pipefail
BASE=/work/dwong/c1_chain_rebind_20261213
OLD=/work/dwong/s2_audit_20261122/paper
NEW="$BASE/paper-attempt-02"
PIN=63824c96380b4771e7bde3bff45a56aa063539bb
OUT="$BASE/attempt-02"
HARNESS=/work/dwong/paperb/src/autoresearch_harness
PY=/ceph/dwong/r1_prepare_20261025/venv/bin/python3

fail() { echo "STOP: $*" >&2; exit 1; }
note() { echo "PASS: $*"; }

echo "== C1 attempt-02 driver $(date -u +%FT%TZ) =="

# ---------- section 3: stage a new clean checkout ----------
mkdir -p "$BASE"
test ! -e "$NEW" || fail "NEW already exists: $NEW"
test ! -e "$OUT" || fail "OUT already exists: $OUT"
git --no-optional-locks -C "$OLD" status --porcelain > "$BASE/dirty-before.txt"
git clone --no-hardlinks https://github.com/dowlingwong/Agent_paper_B.git "$NEW"
git -C "$NEW" fetch origin local-20261213-03-c1-chain-rebind
git -C "$NEW" checkout --detach "$PIN"
test "$(git -C "$NEW" rev-parse HEAD)" = "$PIN" || fail "HEAD != pin"
test "$(sha256sum "$NEW/docs/r1/reports/c1_chain_check_20261210/binding-r9.json" | cut -d' ' -f1)" = \
  "d17f4d22d1ef57aa903f6d0617b04b6a29b94b4071a62b02a4a8eaefbaf5092f" || fail "binding hash"
test "$(sha256sum "$NEW/docs/r1/PLAN.md" | cut -d' ' -f1)" = \
  "99341e1b7452f4c892d303b18bebb2ed60093c60954206e6b793605c3373e945" || fail "PLAN hash"
git -C "$NEW" rev-parse origin/main > "$BASE/new-origin-main.txt"
test "$(git -C "$HARNESS" rev-parse HEAD)" = "a3fedbbd44309b3fdf99d853ad841b9ec2c299e2" || fail "harness HEAD"
test -z "$(git --no-optional-locks -C "$HARNESS" status --porcelain --untracked-files=no)" || fail "harness dirty"
note "clean checkout at pin; binding, PLAN, harness"

# ---------- section 4: copy and verify only the exact label-free inputs ----------
cd "$NEW"
PYTHONPATH="$PWD" "$PY" -B - <<'PY'
import hashlib, json, os, shutil, subprocess
from pathlib import Path
from r1.c3 import c1_rates as C
from r1.c3 import dataset as D

old = Path("/work/dwong/s2_audit_20261122/paper")
new = Path.cwd()
binding = C.load_binding(new / "docs/r1/reports/c1_chain_check_20261210/binding-r9.json")
receipt = json.loads((new / "docs/r1/reports/c1_chain_check_20261210/attempt-06/chain_check.json").read_text())

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def classification_row(text):
    rows = [line for line in text.splitlines() if line.startswith("| R1-SWEEP1-CLASSIFY ")]
    assert len(rows) == 1
    return rows[0]

old_plan = subprocess.check_output(
    ["git", "-C", str(new), "show", "136976010589d2005829c740a9dbfc9149bbd21e:docs/r1/PLAN.md"],
    text=True,
)
assert classification_row(old_plan) == classification_row((new / "docs/r1/PLAN.md").read_text())
D.evidence_classification(
    new / "results/r1/pilot/C3_sweep_index_20261028T033315Z.json",
    new,
    new / "results/r1/evidence/C3_sweep_classification_20261028.json",
)
assert sha(new / C.sweep2_batch.COLLECTION_COUNTS_PUBLISHED) == C.sweep2_batch.COLLECTION_COUNTS_SHA256
assert sha(new / C.sweep2_batch.AUTHORIZATION["path"]) == C.sweep2_batch.AUTHORIZATION["sha256"]

def copy_rel(relative):
    src, dst = old / relative, new / relative
    if src.is_dir():
        shutil.copytree(src, dst, dirs_exist_ok=True)
    else:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)

for relative in (
    "results/r1/pilot/C3_sweep_index_20261028T033315Z.json",
    "results/r1/evidence/C3_sweep_classification_20261028.json",
    "results/r1/noise/D28_REPAIR_20261027/summary.json",
    "results/r1/evidence/C3_sweep2_batch_s2ev-20261119-a",
):
    copy_rel(relative)

assert sha(new / "results/r1/pilot/C3_sweep_index_20261028T033315Z.json") == \
    receipt["input_bindings"]["sweep1"]["sweep_index_sha256"]
assert sha(new / "results/r1/evidence/C3_sweep_classification_20261028.json") == \
    receipt["input_bindings"]["sweep1"]["classification_sha256"]
assert sha(new / "results/r1/noise/D28_REPAIR_20261027/summary.json") == C.NOISE_SHA256
assert sha(new / "results/r1/evidence/C3_sweep2_batch_s2ev-20261119-a/C3_sweep2_index_s2ev-20261119-a.json") == \
    receipt["input_bindings"]["sweep2"]["sweep_index_sha256"]

expected_tables = {
    "sweep1": {
        "build.json": "c14a68aec5ce8e408923930b63ba057503f14bd82b6e1f077879c3deb03a48ee",
        "configs.json": "b585b72758668a17c65b842c204e3c08253ee6c7af92c34c9a8bc8b4a53882df",
        "proposals.jsonl": "b713c42338c42cea6991ee8ac8e598183fc79c22aeef6a2e8539c7f971dd57c4",
    },
    "sweep2": {
        "build.json": "bbb2a95cef1edfb1e3767eb66b841c54626235b1e3b719529e4b53f37d3dda92",
        "configs.json": "de6d63b5e06e541d97dcb2455f75c27649c6b3698e2a7ab4d7193868f1ab0f4d",
        "proposals.jsonl": "379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9",
    },
}
for source, files in expected_tables.items():
    table = Path(binding.sources[source]["table_dir"])
    for name, expected_hash in files.items():
        assert sha(table / name) == expected_hash, (source, name)

for source in C.SOURCES:
    spec = binding.sources[source]
    index = json.loads(Path(spec["index"]).read_text())
    if source == "sweep1":
        index = C._apply_sweep1_classification_remap(index, spec["classification"], binding.paper_root)
    paths = C._active_ledger_paths(source, index, binding.paper_root)
    expected = receipt["input_bindings"][source]["ledgers"]
    assert len(paths) == len(expected) == 288
    for (instance, mode), path in paths.items():
        campaign = C.campaign_id(source, instance, mode)
        assert sha(path) == expected[campaign], campaign
        relative = path.resolve().relative_to(old.resolve())
        destination = new / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, destination)
        assert sha(destination) == expected[campaign], campaign

for spec, expected in (
    (binding.receipts["sweep1"]["traindev"], "f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1"),
    (binding.receipts["sweep2"]["traindev"], "de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c"),
):
    assert sha(spec["path"]) == expected
print(json.dumps({"ledgers": 576, "sweep1_classification_verified": True,
                  "consumed_plan_row_identical": True, "sweep2_counts_verified": True,
                  "label_values_read": False, "evaluation_values_read": False}))
PY
test -z "$(git diff --name-only)"
test -z "$(git diff --cached --name-only)"
git --no-optional-locks -C "$OLD" status --porcelain > "$BASE/dirty-after-staging.txt"
cmp "$BASE/dirty-before.txt" "$BASE/dirty-after-staging.txt"
note "576 ledgers and named inputs staged; old tree byte-identical"

# ---------- section 5: run in a private read-only mount namespace ----------
export OLD NEW OUT
unshare --user --map-root-user --mount --propagation private bash -euo pipefail <<'SH'
mount --bind "$NEW" "$OLD"
mount -o remount,bind,ro "$OLD"
cd "$OLD"
test "$(git rev-parse HEAD)" = "63824c96380b4771e7bde3bff45a56aa063539bb"
test -z "$(git diff --name-only)"
test -z "$(git diff --cached --name-only)"
tmp=$(mktemp -d /tmp/c1rebind.XXXXXX)
TMPDIR="$tmp" PYTHONDONTWRITEBYTECODE=1 \
  OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  AR_HARNESS_ROOT=/work/dwong/paperb/src/autoresearch_harness \
  /ceph/dwong/r1_prepare_20261025/venv/bin/python3 -B -m r1.scripts.c1_chain_check_run \
  --binding /work/dwong/s2_audit_20261122/paper/docs/r1/reports/c1_chain_check_20261210/binding-r9.json \
  --out-dir /work/dwong/c1_chain_rebind_20261213/attempt-02
SH
git --no-optional-locks -C "$OLD" status --porcelain > "$BASE/dirty-after-run.txt"
cmp "$BASE/dirty-before.txt" "$BASE/dirty-after-run.txt"
note "namespace run finished; old tree byte-identical"

# ---------- section 6: values-free like-for-like comparison ----------
"$PY" - \
  "$NEW/docs/r1/reports/c1_chain_check_20261210/attempt-06/chain_check.json" \
  "$OUT/chain_check.json" "$OUT/run_record.json" <<'PY'
import copy, json, sys
from pathlib import Path

old = json.loads(Path(sys.argv[1]).read_text())
new = json.loads(Path(sys.argv[2]).read_text())
run = json.loads(Path(sys.argv[3]).read_text())
for key in ("schema", "campaigns", "counts", "pass", "mode", "label_values_read", "evaluation_values_read"):
    assert old[key] == new[key], key
assert new["counts"]["campaigns"] == 576
assert new["counts"]["proposals"] == 10011
assert new["counts"]["kept_proposals"] == 963
assert new["label_values_read"] is False and new["evaluation_values_read"] is False

old_inputs = copy.deepcopy(old["input_bindings"])
new_inputs = copy.deepcopy(new["input_bindings"])
for inputs, head in ((old_inputs, "3522e59bf52e738c92981a1ffde67527059f071b"),
                     (new_inputs, "63824c96380b4771e7bde3bff45a56aa063539bb")):
    bindings = inputs["sweep1"]["ledger_git_bindings"]
    assert len(bindings) == 288
    for row in bindings.values():
        assert row["commit"] == head
        row["commit"] = "paper_head"
assert old_inputs == new_inputs

expected_code = dict(old["code_bindings"])
expected_code["release"] = "df803881ab972989aa22b0742e9c9cf8e0464af65fefb4bdc4bb2014ee1235fc"
expected_code["audit"] = "efab80b206ad34329d6160f07d2a51df7beb880686e2794cbee2a3d53209e286"
assert new["code_bindings"] == expected_code
assert run["label_values_read"] is False and run["evaluation_values_read"] is False
print(json.dumps({"comparison": "PASS", "campaigns": 576, "proposals": 10011, "kept": 963}))
PY

echo "C1_CHAIN_CHECK_PASS $(date -u +%FT%TZ)"
