#!/bin/bash
# compute/20261213-17 Part B -- gate step-5 ATTEMPT 2, one exclusive invocation.
# Authority: PLAN R1-GATE-STEP5-ATTEMPT-2; coordinator card 13 Dec ~15:45 GO at FINAL_MAIN.
set -euo pipefail

FINAL_MAIN=d6a30f30064c7ac4b35ab676164f95c9fe316410
BRANCH=gate-20261213-a2-step5
OPERATOR="dwong (Compute, DSH)"
AUTHORITY="compute/20261213-17 Part B; PLAN R1-GATE-STEP5-ATTEMPT-2; coordinator card 13 Dec ~15:45"
ROOT=/work/dwong/c3_gate_read_20261212
ATTEMPT_DIR="$ROOT/attempt-02"
CHECKOUT="$ATTEMPT_DIR/checkout"
PRIOR="$ROOT/ATTEMPT.json"
export FINAL_MAIN BRANCH OPERATOR AUTHORITY ATTEMPT_DIR CHECKOUT ROOT
export PY=/work/dwong/arms_t0_20261123/venv/bin/python
export PYTHONDONTWRITEBYTECODE=1 COPYFILE_DISABLE=1 CUDA_VISIBLE_DEVICES=''
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
unset PYTHONPATH || true

step() { echo "== $* == $(date -u +%FT%TZ)"; }

step "attempt-02 start host=$(hostname) FINAL_MAIN=$FINAL_MAIN"
uptime || true
nproc || true

# ---- q0: attempt-1 record must be byte-identical -------------------------
PRIOR_HASH=$("$PY" -c 'import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$PRIOR")
test "$PRIOR_HASH" = "7e7028f6bee2bf9e9ecceac50429a1bda9ae2c14fd26a78c200f1e3f09d42819"
echo "PRIOR_ATTEMPT_OK $PRIOR_HASH"

# ---- q1: exclusive attempt-02 record (receipts + Part A) ----------------
"$PY" - <<'PY'
from datetime import datetime, timezone
from pathlib import Path
import hashlib, json, os, socket

root = Path(os.environ["ROOT"])
directory = Path(os.environ["ATTEMPT_DIR"])
directory.mkdir(exist_ok=False)          # exclusive: any existing second attempt is a STOP

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

receipts = {
    "sweep1_traindev": "/work/dwong/s2_release_20261123/release_sweep1_traindev/sweep1/traindev/RECEIPT.json",
    "sweep1_test": "/work/dwong/s2_release_20261123/release_sweep1_traindev/sweep1/test/RECEIPT.json",
    "sweep2_traindev": "/work/dwong/s2_release_20261122/release_sweep2_traindev_v2/sweep2/traindev/RECEIPT.json",
    "sweep2_test": "/work/dwong/s2_release_20261122/release_sweep2_traindev_v2/sweep2/test/RECEIPT.json",
    "g5_traindev": "/ceph/dwong/paperb_t1_release_20261206/release/g5/traindev/RECEIPT.json",
    "g5_test": "/ceph/dwong/paperb_t1_release_20261206/release/g5/test/RECEIPT.json",
}
expected = {
    "sweep1_traindev": "f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1",
    "sweep1_test": "5cdc19898aef648ca741ab8d0490cdeb707b5d40a8f341868481a11705c26248",
    "sweep2_traindev": "de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c",
    "sweep2_test": "ac08fce035839c5d7a42e3798db76e8559f388cd44c119824d9c5adf0ed956be",
    "g5_traindev": "aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604",
    "g5_test": "18f2fb908b5de321a246ab29dda3b34bd1f78c394b90bb514ba702a6df022465",
}
actual = {key: sha(path) for key, path in receipts.items()}
if actual != expected:
    raise SystemExit(f"STOP: receipt hash mismatch: {actual}")
record = {
    "schema": "r1.c3.gate_read_attempt/v2",
    "attempt": 2,
    "attempt_1_sha256": hashlib.sha256((root / "ATTEMPT.json").read_bytes()).hexdigest(),
    "authority": os.environ["AUTHORITY"],
    "operator": os.environ["OPERATOR"],
    "host": socket.gethostname(),
    "checkout": os.environ["CHECKOUT"],
    "expected_main": os.environ["FINAL_MAIN"],
    "started_utc": datetime.now(timezone.utc).isoformat(),
    "status": "created",
    "runs": ["primary", "dup_secondary", "wdbc_sensitivity"],
    "release_receipts": actual,
    "part_a": {
        "result": "PASS",
        "report": "reports/20261213-17-gate-part-a.md",
        "branch": "compute-20261213-17-gate-part-a",
        "tip": "61d86dad314e5c32173a54bc672a1ae3285c8426",
        "paths_realpath_self": 16,
        "six_receipts_recorded": True,
        "attempt_02_checkout_absent": True,
        "attempt_1_record_preserved": True,
    },
    "stage5": {"status": "not_run"},
    "captures": {},
}
with (directory / "ATTEMPT.json").open("x", encoding="utf-8") as handle:
    json.dump(record, handle, sort_keys=True, indent=1)
    handle.write("\n")
    handle.flush()
    os.fsync(handle.fileno())
print("ATTEMPT02_RECORD", hashlib.sha256((directory / "ATTEMPT.json").read_bytes()).hexdigest())
PY

# ---- q2: fresh checkout at FINAL_MAIN ----------------------------------
step "clone"
TMPDIR=$(mktemp -d "$ATTEMPT_DIR/tmp.XXXXXXXX")
export TMPDIR
git clone --no-tags https://github.com/dowlingwong/Agent_paper_B.git "$CHECKOUT"
cd "$CHECKOUT"
git remote set-url --push origin git@github.com:dowlingwong/Agent_paper_B.git

step "checkout FINAL_MAIN"
git checkout --detach "$FINAL_MAIN"
git fetch origin main c1-chain-checkout-20261210 coord/compute
test "$(git rev-parse HEAD)" = "$FINAL_MAIN"
test "$(git rev-parse origin/main)" = "$FINAL_MAIN"
test -z "$(git status --porcelain)"
echo "HEAD=$(git rev-parse HEAD) origin/main=$(git rev-parse origin/main) clean"

# ---- q3: wrapper / pins / environment ----------------------------------
step "pins and environment"
echo 'f8ce6a4c11523c8cad8bb7143efe454fd3b4f8adf24d1a2580ce327866fe007d  r1/c3/d3_gate_output.py' | sha256sum -c -
echo 'b74551a42d6d86629a9bd148827b123ce83ab6951965a49c814868e5780f58d3  r1/c3/c1_rates.py' | sha256sum -c -
"$PY" -c 'from r1.c3.a4_freeze import check_supersession; r=check_supersession(); print("SUPERSESSION_OK", r["implementation_commit"])'
"$PY" -c 'import sys,numpy,scipy; assert sys.version_info[:2]==(3,13); assert numpy.__version__=="2.4.4"; assert scipy.__version__=="1.17.1"; print("ENV_OK", sys.version.split()[0], numpy.__version__, scipy.__version__)'

# ---- q4: no local or published gate outputs ----------------------------
step "outputs absent"
for name in d8_gate_step5 d8_gate_step6 d3_offline_online_utility; do
    rel="results/r1/evidence/$name"
    test ! -e "$rel"
    test ! -L "$rel"
    test -z "$(git ls-tree origin/main -- "$rel")"
done
echo "NO_GATE_OUTPUTS"

# ---- q5: push authorization -------------------------------------------
step "push dry-run"
git push --dry-run origin "HEAD:refs/heads/$BRANCH"
echo "PUSH_DRYRUN_OK"

# ---- q6: values-free host receipt / G.5 metadata checks ----------------
step "host receipts values-free"
"$PY" - <<'PY'
from pathlib import Path
from r1.c3 import d3_gate_output
release_roots = {
    "sweep1": "/work/dwong/s2_release_20261123/release_sweep1_traindev",
    "sweep2": "/work/dwong/s2_release_20261122/release_sweep2_traindev_v2",
    "g5": "/ceph/dwong/paperb_t1_release_20261206/release",
}
receipt_pins = {
    "sweep1": {"path": release_roots["sweep1"] + "/sweep1/test/RECEIPT.json",
               "sha256": "5cdc19898aef648ca741ab8d0490cdeb707b5d40a8f341868481a11705c26248"},
    "sweep2": {"path": release_roots["sweep2"] + "/sweep2/test/RECEIPT.json",
               "sha256": "ac08fce035839c5d7a42e3798db76e8559f388cd44c119824d9c5adf0ed956be"},
    "g5": {"path": release_roots["g5"] + "/g5/test/RECEIPT.json",
           "sha256": "18f2fb908b5de321a246ab29dda3b34bd1f78c394b90bb514ba702a6df022465"},
}
verified = d3_gate_output._verify_receipts(receipt_pins, release_roots)
print("RECEIPTS_OK", sorted(verified))
PY
G5=/ceph/dwong/paperb_t1_release_20261206/release/g5
echo "aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604  $G5/traindev/RECEIPT.json" | sha256sum -c -
echo "18f2fb908b5de321a246ab29dda3b34bd1f78c394b90bb514ba702a6df022465  $G5/test/RECEIPT.json" | sha256sum -c -
git show origin/coord/compute:reports/20261213-08-gate-read-stop/evidence/G5_DEST.sha256 > "$TMPDIR/G5_DEST.sha256"
echo "13ea1ea5ec3424038ba622e2a80a4ef9dc7a7ce8071ac98ecc83dca97bd6c897  $TMPDIR/G5_DEST.sha256" | sha256sum -c -
grep '  RECEIPT.json$' "$TMPDIR/G5_DEST.sha256" | (cd "$G5/test" && sha256sum -c -)
echo "G5_STAGED_METADATA_OK"

# ---- q7: the single stage_inputs invocation ---------------------------
step "stage_inputs"
set +e
"$PY" - <<'PY'
from pathlib import Path
from r1.c3 import arms_freeze, d3_gate_output

repo = Path.cwd()
artefacts = Path("/ceph/dwong/paperb_arms_frozen_20261208/artefacts")
record = arms_freeze.parse_record((repo / "docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md").read_text())
prediction_files = {
    name: str(artefacts / record["arms"][name]["predictions"]["path"]) for name in ("A3", "A5")
}
release_roots = {
    "sweep1": "/work/dwong/s2_release_20261123/release_sweep1_traindev",
    "sweep2": "/work/dwong/s2_release_20261122/release_sweep2_traindev_v2",
    "g5": "/ceph/dwong/paperb_t1_release_20261206/release",
}
receipt_pins = {
    "sweep1": {"path": release_roots["sweep1"] + "/sweep1/test/RECEIPT.json",
               "sha256": "5cdc19898aef648ca741ab8d0490cdeb707b5d40a8f341868481a11705c26248"},
    "sweep2": {"path": release_roots["sweep2"] + "/sweep2/test/RECEIPT.json",
               "sha256": "ac08fce035839c5d7a42e3798db76e8559f388cd44c119824d9c5adf0ed956be"},
    "g5": {"path": release_roots["g5"] + "/g5/test/RECEIPT.json",
           "sha256": "18f2fb908b5de321a246ab29dda3b34bd1f78c394b90bb514ba702a6df022465"},
}

table_dirs = {
    "sweep1": "/ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table",
    "sweep2": "/work/dwong/s2_audit_20261122/table",
    "g5": "/ceph/dwong/paperb_t1_release_20261206/table",
}
d3_gate_output.stage_inputs(
    table_dirs=table_dirs, receipt_pins=receipt_pins,
    prediction_files=prediction_files, release_roots=release_roots)
PY
rc=$?
set -e
if [ "$rc" -ne 0 ]; then
    step "stage5 REFUSED rc=$rc"
    "$PY" - "$rc" <<'PY' || true
from datetime import datetime, timezone
from pathlib import Path
import json, os, sys
p = Path(os.environ["ATTEMPT_DIR"]) / "ATTEMPT.json"
rec = json.loads(p.read_text())
rec["stage5"] = {"status": "refused", "rc": int(sys.argv[1]),
                 "stage5_dir_present": (Path.cwd() / "results/r1/evidence/d8_gate_step5").exists(),
                 "step6_dir_present": (Path.cwd() / "results/r1/evidence/d8_gate_step6").exists()}
rec["status"] = "stage5_refused"
rec["stop_utc"] = datetime.now(timezone.utc).isoformat()
p.write_text(json.dumps(rec, sort_keys=True, indent=1) + "\n")
print("ATTEMPT02_RECORD_UPDATED refused")
PY
    exit 1
fi

# ---- q8: hash-only inventory (no values) ------------------------------
step "stage5 inventory"
"$PY" - <<'PY'
import hashlib, json, os
from pathlib import Path
d = Path("results/r1/evidence/d8_gate_step5")
files = sorted(p for p in d.iterdir() if p.is_file())
names = {p.name for p in files}
assert names == {"primary.json", "dup_secondary.json", "wdbc_sensitivity.json", "build.json"}, names
hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
build = json.loads((d / "build.json").read_text())
for run in ("primary", "dup_secondary", "wdbc_sensitivity"):
    assert hashes[f"{run}.json"] == build["inputs"][run], run
out = Path(os.environ["ATTEMPT_DIR"]) / "step5-inventory.json"
out.write_text(json.dumps(hashes, sort_keys=True, indent=1) + "\n")
print("STEP5_HASHES", json.dumps(hashes, sort_keys=True))
print("STEP5_INVENTORY_OK")
PY

# ---- q9: publish to the named transfer branch -------------------------
step "publish step5"
git add -- results/r1/evidence/d8_gate_step5
git diff --cached --check
git -c user.name="Paper B Compute" -c user.email=compute@paperb.local \
    commit -m "gate: publish results/r1/evidence/d8_gate_step5 (attempt 2)"
PUB=$(git rev-parse HEAD)
git push origin "HEAD:refs/heads/$BRANCH"
echo "STEP5_PUBLISHED $PUB $BRANCH"

# ---- q10: finalise the attempt record --------------------------------
"$PY" - "$PUB" "$BRANCH" <<'PY'
from datetime import datetime, timezone
from pathlib import Path
import hashlib, json, os, sys
attempt = Path(os.environ["ATTEMPT_DIR"])
rec = json.loads((attempt / "ATTEMPT.json").read_text())
inv = json.loads((attempt / "step5-inventory.json").read_text())
rec["stage5"] = {"status": "published", "branch": sys.argv[2], "commit": sys.argv[1],
                 "files": inv,
                 "inventory_sha256": hashlib.sha256((attempt / "step5-inventory.json").read_bytes()).hexdigest()}
rec["status"] = "step5_published"
rec["step5_published_utc"] = datetime.now(timezone.utc).isoformat()
(attempt / "ATTEMPT.json").write_text(json.dumps(rec, sort_keys=True, indent=1) + "\n")
print("ATTEMPT02_RECORD_UPDATED published")
PY
step "attempt-02 DONE waiting for coordinator fast-forward"
