set -eu
umask 077
# §4F GPU containment proof 6 (compute/20261219-75 add. 105). Runs only after the Coordinator receipt
# reports/20261220-proof-receipts/proof-6.txt. The tmux session key is the job directory name.
B=/data1/zli538/paperbc_ada_20261219/b4f
CODE=$B/proof-code/acf19556caab6169
PYW=$B/runtime/venv-9bb4168/bin/python
T=$B/pbc-20261220-75-r170-render-be3470c1a/out/proof-06-t501-external.json
X=9bb497977319ec5fe52e79b1a249069d354759f57f48fcfcebd3dd0a871c5f8a
base=$PWD
key=$(basename "$base")
mkdir "$base/tmp"
(cd "$CODE" && sha256sum --quiet -c code.manifest)
date -u +%FT%TZ > started
uid=$(id -u)
env -i HOME="$base" PATH=/usr/local/bin:/usr/bin:/bin LANG=C.UTF-8 TZ=UTC TMPDIR="$base/tmp" \
  PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 XDG_RUNTIME_DIR="/run/user/$uid" \
  DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/$uid/bus" \
  /usr/bin/systemd-run --user --scope -p Delegate=yes --quiet --unit="$key" \
  "$PYW" -B "$CODE/tools/b4f_proof_launch.py" run --template "$T" --template-sha256 "$X"
