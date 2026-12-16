#!/bin/bash
set -u
BASE=/tmp/pbc-20261216-23b-check
SRCROOT=/work/dwong/pbc-20261216-19-a4/src
rm -rf "$BASE"
mkdir -p "$BASE"
cp -a /tmp/pbc-20261216-23-check/root "$BASE/root"
cp /tmp/a4_job_new.py "$BASE/root/a4_job.py"
rm -rf "$BASE/root/src"
# preserve pretest old digest already captured
sha256sum "$BASE/root/a4_job.py" > "$BASE/new_a4_job_sha.txt"
# Build a local bare publication remote
git init --bare -q "$BASE/publication.git"
git init -q "$BASE/publisher"
cd "$BASE/publisher"
git config user.email test@example.com
git config user.name test
mkdir -p reports/20261216-4a-pilot-stage-v3
cp "$BASE/root/forecast-digests.json" reports/20261216-4a-pilot-stage-v3/forecast-digests.json
git add reports/20261216-4a-pilot-stage-v3/forecast-digests.json
git commit -q -m "publish forecast digests"
ACCEPTED=$(git rev-parse HEAD)
git branch -M coordinator
git push -q "$BASE/publication.git" coordinator:refs/heads/coord/coordinator
# An unmerged branch commit (object exists remotely and locally after fetch, not on coordinator)
sed 's/"job_id": "test-23-fd"/"job_id": "test-23b-other-branch"/' reports/20261216-4a-pilot-stage-v3/forecast-digests.json > /tmp/fd_other.json
cp /tmp/fd_other.json reports/20261216-4a-pilot-stage-v3/forecast-digests.json
git commit -q -am "other branch change"
OTHER=$(git rev-parse HEAD)
git push -q "$BASE/publication.git" coordinator:refs/heads/other
# Initialize test root src clone
cd "$BASE/root"
git init -q src
git -C src remote add origin "$BASE/publication.git"
git -C src fetch -q origin refs/heads/coord/coordinator:refs/remotes/origin/coord/coordinator refs/heads/other:refs/remotes/origin/other
git -C src config user.email test@example.com
git -C src config user.name test
TREE=$(git -C src rev-parse "$ACCEPTED^{tree}")
LOCALONLY=$(git -C src commit-tree "$TREE" -p "$ACCEPTED" -m "local only" <<< "local only")
REL=reports/20261216-4a-pilot-stage-v3/forecast-digests.json
mkdir -p audit/test-23b-ok
PYBIN=/home/dwong/anaconda3/bin/python3
run_case() {
  name=$1; shift
  out="$BASE/$name.out"; err="$BASE/$name.err"
  ( cd "$BASE/root" && PYTHONPATH="$SRCROOT" "$PYBIN" -B a4_job.py "$@" ) >"$out" 2>"$err"; rc=$?
  echo "=== $name rc=$rc ==="
  echo "stdout:"; head -8 "$out"
  echo "stderr:"; head -8 "$err"
}
run_case missing_colon audit test-23b-missing --forecast-digests-commit "$ACCEPTED"
run_case bad_path audit test-23b-badpath --forecast-digests-commit "$ACCEPTED:../forecast-digests.json"
run_case local_only audit test-23b-local --forecast-digests-commit "$LOCALONLY:$REL"
run_case other_branch audit test-23b-other --forecast-digests-commit "$OTHER:$REL"
run_case missing_path audit test-23b-missingpath --forecast-digests-commit "$ACCEPTED:reports/20261216-4a-pilot-stage-v3/missing.json"
run_case directory_path audit test-23b-dir --forecast-digests-commit "$ACCEPTED:reports/20261216-4a-pilot-stage-v3"
run_case valid_accept audit test-23b-ok --forecast-digests-commit "$ACCEPTED:$REL"
# Direct function check for return values and published content
PYTHONPATH="$SRCROOT" "$PYBIN" -B - "$BASE/root/a4_job.py" "$BASE/root" "$ACCEPTED" "$REL" <<'PY' > "$BASE/function_check.out" 2> "$BASE/function_check.err"
import hashlib, importlib.util, json, sys
from pathlib import Path
script, root, commit, rel = sys.argv[1:5]
spec = importlib.util.spec_from_file_location("a4_job_test", script)
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
pub, sha, got_commit, got_rel = m._read_published_forecast_digests(commit + ":" + rel)
raw = (Path(root) / "forecast-digests.json").read_bytes()
expected = hashlib.sha256(raw).hexdigest()
doc = json.loads(raw)
assert got_commit == commit, (got_commit, commit)
assert got_rel == rel, (got_rel, rel)
assert sha == expected, (sha, expected)
assert len(pub) == int(doc["entry_count"]) == 5, (len(pub), doc["entry_count"])
print(json.dumps({"commit": got_commit, "path": got_rel, "sha256": sha, "entries": len(pub)}, sort_keys=True))
PY
echo "=== function_check rc=$? ==="; cat "$BASE/function_check.out"; cat "$BASE/function_check.err"
echo "ACCEPTED=$ACCEPTED"
echo "OTHER=$OTHER"
echo "LOCALONLY=$LOCALONLY"
