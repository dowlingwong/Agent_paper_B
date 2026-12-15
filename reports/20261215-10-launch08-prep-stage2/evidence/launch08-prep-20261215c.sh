#!/usr/bin/env bash
# compute/20261213-10 launch-08 preparation stage 2: build prior-v8/runtime-08/launch-08/
# addendum I draft/wrapper with EXIT+signal release trap/watchdog binding; run Gate A
# (static + dry walk + fork/join probe + full 4-arm stub rehearsal + tamper refusal +
# wrapper trap check + watchdog binding). Engineering only: no lease, proposer, watchdog,
# GPU worker, model call, campaign or protected read.
# Stable remote name: d3c-launch08-prep-20261215c.
set -euo pipefail
ROOT=/home/dowling/r1_tracks/d3c_launch08_prep_20261215c
R=/home/dowling/r1_tracks/d3c_smoke_20261213a
C=$R/launch-binding/launch08
PREP1=/home/dowling/r1_tracks/d3c_launch08_prep_20261215a
INPUT=/home/dowling/r1_tracks/d3c_launch08_prep_inputs
PY=/home/dowling/r1_tracks/d3c_smoke_20261213b/envs/torch312-np244/bin/python
LOG=$ROOT/driver.log
fail() { echo "STOP: $*" >&2; exit 2; }
note() { echo "[$(date -u +%FT%TZ)] PASS: $*"; }
test ! -e "$ROOT" || fail "prep2 root already exists: $ROOT"
test ! -e "$C" || fail "launch08 binding dir already exists: $C"
test -d "$R/launch-08/paper" && test -d "$R/launch-08/harness" || fail "launch-08 checkouts missing"
test -x "$PY" || fail "interpreter missing: $PY"
test "$("$PY" -c 'import numpy; print(numpy.__version__)')" = "2.4.4" || fail "numpy is not 2.4.4"
test -f "$INPUT/build_launch08.py" || fail "build_launch08.py missing"
test -f "$INPUT/d3c_proposer_release_watchdog.py" || fail "watchdog script missing"
[ "$(sha256sum "$INPUT/d3c_proposer_release_watchdog.py" | cut -d' ' -f1)" = "747f7cc8cbf7b488233fefc71f95d654445cd09ba03580e616eb8d6fcea38209" ] || fail "watchdog hash mismatch"
test "$(sha256sum "$PREP1/final-fixture/receipt.json" | cut -d' ' -f1)" = "b99e3a30af4c7a783be8fd898e92a71e29d20fe6f8fa005408b8caee577f412c" || fail "stage1 final-fixture hash mismatch"
test "$(sha256sum "$PREP1/matched-suite.json" | cut -d' ' -f1)" = "8d269e1462e6a20b817542eb7db49f924a8f3023b73a6b603a065c63a8bd0e3b" || fail "stage1 matched-suite hash mismatch"
test -f "$R/runtime/launch08-scope/worker_cgroup.txt" || fail "launch08 worker scope file missing"
test -f "$R/runtime/launch08-scope/driver_cgroup.txt" || fail "launch08 driver scope file missing"
test -f "$R/runtime/launch08-scope/driver_pane_pid.txt" || fail "launch08 pane pid file missing"
free_kb=$(df -Pk /home/dowling | awk 'NR==2 {print $4}')
test "$free_kb" -ge 5242880 || fail "less than 5 GiB free on the staging volume"
mkdir -p "$ROOT/logs" "$ROOT/evidence"
exec > >(tee -a "$LOG") 2>&1
echo "[$(date -u +%FT%TZ)] remote-name=d3c-launch08-prep-20261215c task=compute/20261213-10 host=$(hostname)"
echo "[$(date -u +%FT%TZ)] interpreter=$PY ($("$PY" -V 2>&1), numpy $("$PY" -c 'import numpy; print(numpy.__version__)'))"
note "input hashes verified; checkouts and receipts present"

# ----- build launch-08 binding, addendum I draft, wrapper and Gate A scripts -----
"$PY" "$INPUT/build_launch08.py" --root "$R" --prep-root "$ROOT" \
  --final-fixture "$PREP1/final-fixture/receipt.json" \
  --matched-suite "$PREP1/matched-suite.json" \
  --note "$R/launch-binding/from-main-D3C_SMOKE_AUTHORIZATION_20261213.md" \
  --watchdog "$INPUT/d3c_proposer_release_watchdog.py" \
  > "$ROOT/build-summary.stdout" 2>&1 || { cat "$ROOT/build-summary.stdout" >&2; fail "build_launch08 failed"; }
chmod 755 "$C/run-gate-a-08.sh" "$C/run-launch-08.sh" "$C/rehearse_arms_08.py" "$C/static_walk_08.py" "$C/gate_a_dry_08.py" "$C/probe_join_08.py" "$C/wrapper_trap_check_08.py" "$C/watchdog_check_08.py"
note "built launch-08 bindings; addendum I draft $(sha256sum "$C/ADDENDUM_D3C_20261215I.md" | cut -d' ' -f1)"

# ----- Gate A on the draft bytes (inside launch-08 driver scope) -----
set +e
D3C_GATE_A_LIVE=0 bash "$C/run-gate-a-08.sh"
GATE_RC=$?
set -e
echo "[$(date -u +%FT%TZ)] Gate A draft rc=$GATE_RC"
tail -80 "$C/gate-a-08.txt" || true

# ----- collect deliverables into prep2 root and seal -----
cp "$C/BUILD_SUMMARY.json" "$ROOT/BUILD_SUMMARY.json"
cp "$C/ADDENDUM_D3C_20261215I.md" "$ROOT/ADDENDUM_D3C_20261215I.md"
cp "$C/runtime-08.json" "$ROOT/runtime-08.json"
cp "$C/launch-08.json" "$ROOT/launch-08.json"
cp "$C/prior-attempts-v8.json" "$ROOT/prior-attempts-v8.json"
cp "$C/run-launch-08.sh" "$ROOT/run-launch-08.sh"
cp "$C/static_walk_08.py" "$ROOT/static_walk_08.py"
cp "$C/gate_a_dry_08.py" "$ROOT/gate_a_dry_08.py"
cp "$C/run-gate-a-08.sh" "$ROOT/run-gate-a-08.sh"
cp "$C/probe_join_08.py" "$ROOT/probe_join_08.py"
cp "$C/wrapper_trap_check_08.py" "$ROOT/wrapper_trap_check_08.py"
cp "$C/watchdog_check_08.py" "$ROOT/watchdog_check_08.py"
cp "$C/rehearse_arms_08.py" "$ROOT/rehearse_arms_08.py"
cp "$C/rehearsal-env.json" "$ROOT/rehearsal-env.json"
cp "$C/launch-fixture-receipt.json" "$ROOT/launch-fixture-receipt.json"
cp "$C/final-fixture-receipt.json" "$ROOT/final-fixture-receipt.json"
cp "$C/matched-suite.json" "$ROOT/matched-suite.json"
cp "$C/snapshot-policy.json" "$ROOT/snapshot-policy.json"
cp "$C/d3c_sidecar_launcher.py" "$ROOT/d3c_sidecar_launcher.py"
cp "$C/d3c_proposer_release_watchdog.py" "$ROOT/d3c_proposer_release_watchdog.py"
cp "$C/gate-a-08.txt" "$ROOT/gate-a-08.txt" 2>/dev/null || true
cp "$C/gate-a-08.exit" "$ROOT/gate-a-08.exit" 2>/dev/null || true
cp "$C/gate-a-dry-08.json" "$ROOT/gate-a-dry-08.json" 2>/dev/null || true
cp "$C/gate-a-wrapper-trap-08.json" "$ROOT/gate-a-wrapper-trap-08.json" 2>/dev/null || true
cp "$C/gate-a-watchdog-08.json" "$ROOT/gate-a-watchdog-08.json" 2>/dev/null || true
cp "$C/rehearsal/rehearsal-summary.json" "$ROOT/rehearsal-summary.json" 2>/dev/null || true
cp "$C/rehearsal/SHA256SUMS" "$ROOT/rehearsal-SHA256SUMS" 2>/dev/null || true
cp "$R/runtime/launch08-scope/scope-record.txt" "$ROOT/scope-record.txt"
( cd "$ROOT" && find . -maxdepth 2 -type f ! -name prep-SHA256SUMS ! -name driver.log -print0 | sort -z | xargs -0 sha256sum > prep-SHA256SUMS )
( cd "$ROOT" && sha256sum -c prep-SHA256SUMS --quiet )
{
  echo "task compute/20261213-10 launch-08 preparation stage 2"
  echo "host $(hostname)"
  echo "paper_tip 4e023faf137e3ca1904e14f2b6714bc34e4a4b20"
  echo "paper_tip_tree 4661f1794054883892e3ae458dbd5d5f8e077c9a"
  echo "paper_base 8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4"
  echo "harness_tip 51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09"
  echo "harness_tip_tree 932aabe52a243091b8e284d0622c6fb8e632e849"
  echo "harness_base 100dd560a3819853aebe2d366eca581e0bd3014a"
  echo "harness_static 0af0a49c4bee598231ab6f2193d3e25a93838a9b"
  echo "gate_rc $GATE_RC"
  echo "finished_utc $(date -u +%FT%TZ)"
} > "$ROOT/run-record.txt"
echo "D3C_LAUNCH08_PREP_DONE $(date -u +%FT%TZ) gate_rc=$GATE_RC" | tee "$ROOT/DONE"
