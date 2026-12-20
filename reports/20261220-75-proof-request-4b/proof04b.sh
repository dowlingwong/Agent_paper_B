set -eu
umask 077
# §4F GPU containment proof 4b (compute/20261219-75 add. 112). Runs only after the Coordinator receipt
# reports/20261220-proof-receipts/proof-4b.txt. The tmux session key is the job directory name.
B=/data1/zli538/paperbc_ada_20261219/b4f
CODE=$B/proof-code/4f163556f3cd6c9b
PYW=$B/runtime/venv-9bb4168/bin/python
T=$B/pbc-20261220-75-r175-render-1efe727b/out/proof-04b-t339-external.json
X=92626681db2fbf20c9482c88eb05ff8ad2f359f3b7af4f08d4fd31e8e49cf2e0
base=$PWD
key=$(basename "$base")
mkdir "$base/tmp"
(cd "$CODE" && sha256sum --quiet -c code.manifest)
echo "$X" > template_sha256.txt
date -u +%FT%TZ > started
uid=$(id -u)
env -i HOME="$base" PATH=/usr/local/bin:/usr/bin:/bin LANG=C.UTF-8 TZ=UTC TMPDIR="$base/tmp" \
  PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 XDG_RUNTIME_DIR="/run/user/$uid" \
  DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/$uid/bus" \
  /usr/bin/systemd-run --user --scope -p Delegate=yes --quiet --unit="$key" \
  "$PYW" -B "$CODE/tools/b4f_proof_launch.py" run --template "$T" --template-sha256 "$X"
