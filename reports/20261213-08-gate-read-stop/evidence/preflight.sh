#!/usr/bin/env bash
# compute/20261213-08 step 0 preflight (values-free). Run on deepthought.
set -euo pipefail
ROOT=/work/dwong/c3_gate_read_20261212
CO="$ROOT/checkout-40f1ad9f"
MAIN=40f1ad9fd09cafe1d0770b0b5506615672780b75
WRAP=bb4998f1323ebfc23016875c2cdcd5c85ee8025ebb0f5b484d5a5a834472ecc6
PY=/work/dwong/arms_t0_20261123/venv/bin/python

fail() { echo "STOP: $*" >&2; exit 1; }
note() { echo "PASS: $*"; }

echo "== gate preflight $(date -u +%FT%TZ) =="
test ! -e "$CO" || fail "checkout already exists: $CO"
git clone --no-tags https://github.com/dowlingwong/Agent_paper_B.git "$CO" || fail "clone"
cd "$CO"
git config remote.origin.pushurl git@github.com:dowlingwong/Agent_paper_B.git
git fetch origin || fail "fetch origin"
git checkout --detach "$MAIN" || fail "checkout main"
git fetch origin c1-chain-checkout-20261210 || fail "fetch c1 chain branch"
note "checkout created"
test -z "$(git status --porcelain)" || fail "checkout dirty"
test "$(git rev-parse HEAD)" = "$MAIN" || fail "HEAD mismatch"
test "$(git rev-parse refs/remotes/origin/main)" = "$MAIN" || fail "origin/main mismatch"
note "HEAD == origin/main == $MAIN"
test "$(sha256sum r1/c3/d3_gate_output.py | cut -d' ' -f1)" = "$WRAP" || fail "wrapper hash"
test "$(sha256sum r1/c3/c1_rates.py | cut -d' ' -f1)" = b74551a42d6d86629a9bd148827b123ce83ab6951965a49c814868e5780f58d3 || fail "c1_rates hash"
note "wrapper + c1_rates pins"

while read -r want path; do
  got=$(sha256sum "$path" | cut -d' ' -f1)
  test "$got" = "$want" || fail "supersession pin $path got $got"
done <<'PINS'
a3f7d002b54829c1fa40b7b18a1e2f4c5327749f20ae3ab7e0751b68c009cf23 r1/c3/gate.py
0feed789e5e98b005995b4e0e933f3ef33ef1efcede02591e4f2df29bbf62c6e r1/c3/gate_input_builder.py
8f2d55696a92e3c0c0df3f192e134530bf48ee07b3f7c23dd8c5fa86d1398792 r1/c3/labels.py
2676cff80a52f727d9a30576124956010d22836e08663ef76cadeb1b12c18ecd r1/c3/arms_freeze.py
ec0c8aa5b180ef6d878361ac1f9caad0560674c67fdf3c7429b048ee6251f7ef r1/c3/arms_constants.py
148d4ab37f8d8c6aa688a59a4c02cce6f1ce37c1c7b4767a008f44965ff1816f r1/c3/train/sft_data.py
954799103727bfcf384ac7896f59808dbbf1a80d9a2875a8327c7eb124d0b995 r1/c3/fold_analysis.py
df803881ab972989aa22b0742e9c9cf8e0464af65fefb4bdc4bb2014ee1235fc r1/c3/release.py
8eebc6e83e28f28b9748796e79ea419fa0e3a183ec67077b5961e5c7a4070287 r1/c3/a4_contract.py
c9bee210fc101a47ab00a8af769a690d7d3a1255599b81271ccb8e7b087cadc8 r1/c3/a4_freeze.py
0d80b93237700a993d331f6d52254132abfdcb6e0f603302f19f0541b7a403b7 r1/c3/release_prerequisites.py
PINS
note "11 supersession pins"

test "$(git rev-parse 70ba7fcee49eb864c6e2a22463c60bade2f50821)" = 70ba7fcee49eb864c6e2a22463c60bade2f50821 || fail "70ba7fce absent"
git diff --quiet 70ba7fcee49eb864c6e2a22463c60bade2f50821..HEAD -- \
  r1/c3/c1_rates.py r1/c3/audit.py r1/c3/dataset.py r1/c3/features.py r1/c3/release.py \
  r1/c3/sweep1_compat.py r1/c3/sweep2_batch.py r1/c3/gate.py r1/c3/arms.py r1/c3/p3_split.py \
  || fail "ten C1 chain dependencies changed since 70ba7fce"
note "ten C1 chain dependencies unchanged from 70ba7fce"

"$PY" - <<'PY' || fail "python pins"
import numpy, scipy, sys
assert numpy.__version__ == "2.4.4", numpy.__version__
print("PASS: python", sys.version.split()[0], "numpy", numpy.__version__, "scipy", scipy.__version__)
PY

GIT_SSH_COMMAND="ssh -o BatchMode=yes" git push --dry-run origin HEAD:refs/heads/gate-20261213-step5 >/dev/null 2>&1 || fail "push dry-run origin"
note "push dry-run origin HEAD:refs/heads/gate-20261213-step5"

test ! -e results/r1/evidence/d8_gate_step5 || fail "d8_gate_step5 exists"
test ! -e results/r1/evidence/d8_gate_step6 || fail "d8_gate_step6 exists"
test ! -e "$ROOT/ATTEMPT.json" || fail "ATTEMPT.json exists"
for run in primary dup_secondary wdbc_sensitivity; do
  test ! -e "results/r1/evidence/d8_gate_step6/$run" || fail "capture $run exists"
done
note "no step-5 / step-6 / attempt record / captures"

check_sha() {
  test -e "$1" || fail "missing $1"
  test "$(sha256sum "$1" | cut -d' ' -f1)" = "$2" || fail "hash mismatch $1"
}
check_sha /work/dwong/s2_release_20261123/release_sweep1_traindev/sweep1/traindev/RECEIPT.json f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1
check_sha /work/dwong/s2_release_20261123/release_sweep1_traindev/sweep1/test/RECEIPT.json 5cdc19898aef648ca741ab8d0490cdeb707b5d40a8f341868481a11705c26248
check_sha /work/dwong/s2_release_20261122/release_sweep2_traindev_v2/sweep2/traindev/RECEIPT.json de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c
check_sha /work/dwong/s2_release_20261122/release_sweep2_traindev_v2/sweep2/test/RECEIPT.json ac08fce035839c5d7a42e3798db76e8559f388cd44c119824d9c5adf0ed956be
check_sha /ceph/dwong/paperb_t1_release_20261206/release/g5/traindev/RECEIPT.json aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604
test ! -e /ceph/dwong/paperb_t1_release_20261206/release/g5/test || fail "g5/test already exists before copy"
note "five host receipt pins; g5/test absent"

check_sha /ceph/dwong/paperb_t1_release_20261206/table/proposals.jsonl e00dcaaa8590fad716cee165f1cd579dd9efb7f33219e253e705794f4f334e88
check_sha /ceph/dwong/paperb_t1_release_20261206/table/build.json 9ca92436aaaebe45ae896bdd0888428c1cd29cd3d3410b775bfae291902d94f4
check_sha /ceph/dwong/paperb_arms_frozen_20261208/artefacts/arms_t1_20261206/a3/A3/predictions.json ba72b524af72835f7c1014b35c8ab0101959717ae59d24c2a1857b000258e14b
check_sha /ceph/dwong/paperb_arms_frozen_20261208/artefacts/a5-predict-only/A5/predictions.json 662991fa1ee027a20b268f5e0527b510e957417ab22d033645f268caa6bad701
check_sha results/r1/noise/D28_REPAIR_20261027/summary.json 3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310
note "G.5 table, prediction files and noise source pins"

test -d /work/dwong/s2_release_20261123/release_sweep1_traindev || fail "sweep1 release root"
test -d /work/dwong/s2_release_20261122/release_sweep2_traindev_v2 || fail "sweep2 release root"
test -d /ceph/dwong/paperb_t1_release_20261206/release/g5/traindev || fail "g5 release root"
note "three release roots present"

echo "PREFLIGHT_PASS $(date -u +%FT%TZ)"
