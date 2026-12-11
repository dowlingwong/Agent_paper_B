#!/bin/bash
# A4 step (1) build-inputs, attempt l: rebuild the immutable input bundle at the
# reviewed authority/execution-root fix 265d16162, with review-only 0ea2bc483
# (carrying the structured accepted binding) as code_review_commit.
# Values-free: reads the bound feature tables and the receipted train/dev label
# blocks only; no GPU, no model call, no test/evaluation value.
# Two roots: HEAD of the execution checkout is the signed code commit; a separate
# full checkout of current origin/main is the authority root (note/PLAN/record).
set -uo pipefail
root=/data1/zli538/a4_build_inputs_20261211l
code_commit=265d16162c1e1738d5677dcf0b1894fb7d18cb64
review_commit=0ea2bc48317156956ac015093f90efaac908065d
a4_run_expect=8e9345fe252f9a2ee0cf3ac919eccc89776cce38abb7b91021029ac4855f4332
a4_freeze_expect=c9bee210fc101a47ab00a8af769a690d7d3a1255599b81271ccb8e7b087cadc8
amendment_expect=139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9
run_expect=a3cba915dfdce818937ef36a91dcbae7b10dd87e04fc4ded12d8b127dd6c5a99
roster=9ebc6139ad95c4caec847c5feeabef1ecb800e8d93e639fb102ff4439391e010
venv=/data1/zli538/paperb_p4_20261127/venv/bin/python
if [ -e "$root" ]; then echo "ROOT_EXISTS $root"; exit 3; fi
mkdir -p "$root" || exit 3
exec > "$root/build-inputs-20261211l.log" 2>&1
echo "utc_start=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "host=$(hostname) user=$(id -un)"
echo "root=$root code_commit=$code_commit review_commit=$review_commit"
echo "artifact_root=$root/inputs-20261211l"
cd "$root" || { echo MISSING_ROOT; echo "DONE rc=3" > "$root/DONE"; exit 3; }

# --- execution checkout: exact signed code commit ---
git clone --no-hardlinks /data1/zli538/a4_build_inputs_20261211k/code "$root/code" > "$root/clone-code.log" 2>&1 || \
  { echo CODE_CLONE_FAILED; echo "DONE rc=4" > "$root/DONE"; exit 4; }
# --- authority checkout: current origin/main (note/PLAN/amendment/record) ---
git clone --no-hardlinks /data1/zli538/a4_build_inputs_20261211k/code "$root/authority" > "$root/clone-authority.log" 2>&1 || \
  { echo AUTHORITY_CLONE_FAILED; echo "DONE rc=4" > "$root/DONE"; exit 4; }

for repo in code authority; do
  git -C "$root/$repo" remote set-url origin https://github.com/dowlingwong/Agent_paper_B.git
  git -C "$root/$repo" fetch -q origin +refs/heads/main:refs/remotes/origin/main >> "$root/fetch.log" 2>&1 || \
    { echo "FETCH_FAILED $repo"; echo "DONE rc=4" > "$root/DONE"; exit 4; }
done
git -C "$root/code" checkout --detach -f "$code_commit" >> "$root/clone-code.log" 2>&1 || \
  { echo CODE_CHECKOUT_FAILED; echo "DONE rc=5" > "$root/DONE"; exit 5; }
git -C "$root/authority" checkout --detach -f refs/remotes/origin/main >> "$root/clone-authority.log" 2>&1 || \
  { echo AUTHORITY_CHECKOUT_FAILED; echo "DONE rc=5" > "$root/DONE"; exit 5; }

code_head=$(git -C "$root/code" rev-parse HEAD)
main_head=$(git -C "$root/authority" rev-parse refs/remotes/origin/main)
echo "code_head=$code_head authority_head=$(git -C "$root/authority" rev-parse HEAD) main_ref=$main_head"
echo "code_status_after=$(git -C "$root/code" status --porcelain | wc -l) authority_status_after=$(git -C "$root/authority" status --porcelain | wc -l)"
[ "$code_head" = "$code_commit" ] || { echo HEAD_MISMATCH; echo "DONE rc=2" > "$root/DONE"; exit 2; }
[ "$(git -C "$root/authority" rev-parse HEAD)" = "$main_head" ] || { echo AUTHORITY_HEAD_MISMATCH; echo "DONE rc=2" > "$root/DONE"; exit 2; }
[ "$(git -C "$root/code" status --porcelain | wc -l)" = "0" ] || { echo DIRTY_CODE_CHECKOUT; echo "DONE rc=2" > "$root/DONE"; exit 2; }
[ "$(git -C "$root/authority" status --porcelain | wc -l)" = "0" ] || { echo DIRTY_AUTHORITY_CHECKOUT; echo "DONE rc=2" > "$root/DONE"; exit 2; }

# --- both commits must be published on origin/main; review is a docs-only descendant ---
git -C "$root/authority" merge-base --is-ancestor "$code_commit" refs/remotes/origin/main || { echo CODE_NOT_ON_MAIN; echo "DONE rc=2" > "$root/DONE"; exit 2; }
git -C "$root/authority" merge-base --is-ancestor "$review_commit" refs/remotes/origin/main || { echo REVIEW_NOT_ON_MAIN; echo "DONE rc=2" > "$root/DONE"; exit 2; }
git -C "$root/authority" merge-base --is-ancestor "$code_commit" "$review_commit" || { echo REVIEW_NOT_DESCENDANT; echo "DONE rc=2" > "$root/DONE"; exit 2; }
review_scope=$(git -C "$root/authority" diff --name-only "$code_commit" "$review_commit" | tr '\n' ' ')
echo "review_scope=$review_scope"
bad_scope=0
for path in $review_scope; do
  case "$path" in docs/r1/reviews/*.md) ;; *) bad_scope=1 ;; esac
done
[ "$bad_scope" = "0" ] || { echo REVIEW_SCOPE_NOT_DOCS_ONLY; echo "DONE rc=2" > "$root/DONE"; exit 2; }

a4_run_hash=$(sha256sum "$root/code/r1/c3/a4_run.py" | awk '{print $1}')
a4_freeze_hash=$(sha256sum "$root/code/r1/c3/a4_freeze.py" | awk '{print $1}')
amendment_hash=$(sha256sum "$root/code/docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_A4_STAGED_20261210.md" | awk '{print $1}')
echo "a4_run=$a4_run_hash a4_freeze=$a4_freeze_hash amendment=$amendment_hash"
[ "$a4_run_hash" = "$a4_run_expect" ] || { echo A4_RUN_HASH_MISMATCH; echo "DONE rc=2" > "$root/DONE"; exit 2; }
[ "$a4_freeze_hash" = "$a4_freeze_expect" ] || { echo A4_FREEZE_HASH_MISMATCH; echo "DONE rc=2" > "$root/DONE"; exit 2; }
[ "$amendment_hash" = "$amendment_expect" ] || { echo AMENDMENT_HASH_MISMATCH; echo "DONE rc=2" > "$root/DONE"; exit 2; }

# --- authority root must carry the one accepted structured binding ---
PYTHONPATH="$root/code" PYTHONDONTWRITEBYTECODE=1 "$venv" - "$root/code" "$root/authority" "$code_commit" "$review_commit" > "$root/two-root-check.txt" 2>&1 <<'PY'
import sys
from r1.c3 import a4_freeze as F
from r1.c3 import a4_run as A

code, authority, code_commit, review_commit = sys.argv[1:5]
F.verify_code_review_commits(authority, code_commit, review_commit)
A._verify_code_commits(authority, code_commit, review_commit, execution_root=code)
print("authority_review_binding=PASS")
print("two_root_commit_check=PASS")
PY
two_root_rc=$?
echo "two_root_rc=$two_root_rc"
cat "$root/two-root-check.txt"
[ "$two_root_rc" = "0" ] || { echo TWO_ROOT_CHECK_FAILED; echo "DONE rc=2" > "$root/DONE"; exit 2; }

cp /data1/zli538/a4_preflight_20261211i/runtime.json "$root/runtime.json"
runtime_hash=$(sha256sum "$root/runtime.json" | awk '{print $1}')
echo "runtime=$runtime_hash"
[ "$runtime_hash" = "$run_expect" ] || { echo RUNTIME_HASH_MISMATCH; echo "DONE rc=2" > "$root/DONE"; exit 2; }

set +e
PYTHONPATH="$root/code" PYTHONDONTWRITEBYTECODE=1 \
  "$venv" -m r1.c3.a4_run build-inputs \
  --repo-root "$root/code" \
  --artifact-root "$root/inputs-20261211l" \
  --sweep2-table /data1/zli538/paperb_p4_phase2_20261206/inputs/tables/sweep2/proposals.jsonl \
  --g5-table /data1/zli538/paperb_p4_phase2_20261206/inputs/tables/g5/proposals.jsonl \
  --sweep1-repeat-keys /data1/zli538/paperb_d3b_smoke_20261208/env-lock-20261208b/a3_tables/sweep1/proposals.jsonl \
  --receipt sweep2=/data1/zli538/paperb_p4_phase2_20261206/inputs/release/sweep2/traindev/RECEIPT.json \
  --receipt g5=/data1/zli538/paperb_p4_phase2_20261206/inputs/release/g5/traindev/RECEIPT.json \
  --release-root /data1/zli538/paperb_p4_phase2_20261206/inputs/release \
  --runtime "$root/runtime.json" \
  --code-commit "$code_commit" \
  --code-review-commit "$review_commit" \
  --roster-sha256 "$roster" \
  > "$root/build-inputs-20261211l.json" 2> "$root/build-inputs-20261211l.err"
rc=$?
set -e
echo "rc=$rc"
echo "utc_end=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
if [ -f "$root/inputs-20261211l/inputs_manifest.json" ]; then
  echo "manifest_sha256=$(sha256sum "$root/inputs-20261211l/inputs_manifest.json")"
  ls -l "$root/inputs-20261211l" >> "$root/build-inputs-20261211l.log" 2>&1
  "$venv" - "$root/inputs-20261211l/inputs_manifest.json" <<'PY'
import json, sys
m = json.load(open(sys.argv[1]))
print("manifest_code_commit=" + str(m.get("code_commit")))
print("manifest_code_review_commit=" + str(m.get("code_review_commit")))
print("dropped_forbidden_fields=" + json.dumps(m.get("dropped_forbidden_fields"), sort_keys=True))
print("n_predictions=" + str(m.get("n_predictions")))
print("proposal_ids_sha256=" + str(m.get("proposal_ids_sha256")))
print("development=" + str(m.get("development")))
PY
fi
if [ -s "$root/build-inputs-20261211l.err" ]; then echo "--- stderr ---"; tail -40 "$root/build-inputs-20261211l.err"; fi
if [ -s "$root/build-inputs-20261211l.json" ]; then echo "--- stdout tail ---"; tail -20 "$root/build-inputs-20261211l.json"; fi
echo "DONE rc=$rc" > "$root/DONE"
echo "DONE rc=$rc"
exit "$rc"
