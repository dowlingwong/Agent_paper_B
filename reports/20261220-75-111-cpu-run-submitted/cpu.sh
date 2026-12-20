set -eu
umask 077
# compute/20261219-75 add. 111: scratch-root Ada CPU end-to-end run of the §4F proof launcher at 1efe727b8
# (tag proof-cpu-02-t95-injob, control_120, in_job alone) with a disclosed synthetic idle card. No card, no CUDA,
# no lease/marker/lane under the real b4f roots. Derived code copy, two changes only:
#   1. b4f_lane_launch.ADA_ROOT -> $J/scratch-b4f (as add. 110);
#   2. b4f_busy: FROZEN_INVENTORY = one synthetic card GPU-00000000-0000-0000-0000-000000000000 (index 99,
#      bus 00000000:FF:00.0); run_local returns it in the pinned script's output format (script digest still
#      checked by PinnedProbe, script not executed), LEASES listed from the scratch registry. parse() unchanged.
# The hold runs in a stub-torch venv. nvidia-smi is read here only for before/after listings. Session key = dir name.
B=/data1/zli538/paperbc_ada_20261219/b4f
J=$PWD
key=$(basename "$J")
PYW=$B/runtime/venv-9bb4168/bin/python
S=$J/scratch-b4f
CODE0=$J/code-1efe727b8
CODE=$J/code-derived
TAG=proof-cpu-02-t95-injob
ASHA=4f163556f3cd6c9b06893f34f3d67a9c786253eadc582ee68a7db418c1001603
uid=$(id -u)
export PYTHONDONTWRITEBYTECODE=1
date -u +%FT%TZ > started
mkdir "$J/tmp"
test "$key" = "pbc-20261220-75-proofcpu02-1efe727b"
sha256sum --quiet -c manifest

roots() {  # the real b4f roots, read-only listing (no write under them in this run)
  for d in lanes leases lane-markers proofs; do
    echo "== $d"
    (cd "$B" && find "$d" -printf '%M %s %T@ %p\n' 2>&1 | sort -k4)
  done
}
roots > roots_before.txt
nvidia-smi --query-compute-apps=pid,gpu_uuid,used_memory --format=csv,noheader > gpu_apps_before.txt 2>&1 || true

# 1. the pinned code bundle, unpacked in the job dir, manifest-verified, read-only
echo "$ASHA  code.tgz" | sha256sum --quiet -c -
if tar tzf code.tgz | grep -E '(^/|(^|/)\.\.(/|$))'; then echo "unsafe member"; exit 4; fi
mkdir "$CODE0"
tar xzf code.tgz -C "$CODE0" --no-same-owner
(cd "$CODE0" && sha256sum --quiet -c "$J/code.manifest")
chmod -R a-w "$CODE0"

# 2. the derived copy: exactly the two disclosed changes
cp -a "$CODE0" "$CODE"
chmod -R u+w "$CODE"
cp b4f_lane_launch.derived.py "$CODE/r1/c3/b4f_lane_launch.py"
cp b4f_busy.derived.py "$CODE/r1/c3/b4f_busy.py"
chmod -R a-w "$CODE"
diff "$CODE0/r1/c3/b4f_lane_launch.py" "$CODE/r1/c3/b4f_lane_launch.py" > derived1.diff || true
diff "$CODE0/r1/c3/b4f_busy.py" "$CODE/r1/c3/b4f_busy.py" > derived2.diff || true
cmp derived1.diff expected1.diff
cmp derived2.diff expected2.diff
diff -rq "$CODE0" "$CODE" > derived_files.txt || true
test "$(wc -l < derived_files.txt)" -eq 2
grep -q "r1/c3/b4f_lane_launch.py" derived_files.txt
grep -q "r1/c3/b4f_busy.py" derived_files.txt
(cd "$CODE" && sha256sum --quiet -c "$J/derived.manifest")
echo "derived ok" > derived_ok.txt

# 3. the scratch root (lanes parent and registry exist, as frozen in 8h r3; markers are created on use)
mkdir -m 700 "$S" "$S/lanes" "$S/leases"

# 3b. the synthetic producer through the real parser and PinnedProbe, read-only, before the run
env -i HOME="$J" PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$CODE" "$PYW" -B -c '
import json
from r1.c3 import b4f_lane_launch as LL, b4f_lane as L
p = LL.production_probe()
print(json.dumps({"ada_root": str(LL.ADA_ROOT), "frozen_order": list(LL.B.FROZEN_ORDER),
                  "probe_sha256": p.producer_sha256, "rows": p(),
                  "frozen_ok": list(L._frozen(list(LL.B.FROZEN_ORDER)))}, indent=1, sort_keys=True))
' > synthetic_probe.json

# 4. the stub-torch venv for the hold (no CUDA library anywhere on its path)
env -i HOME="$J" PATH=/usr/local/bin:/usr/bin:/bin LANG=C.UTF-8 "$PYW" -B -m venv --without-pip "$J/stub-venv"
SP=$(ls -d "$J"/stub-venv/lib/python3.*/site-packages)
mkdir "$SP/torch"
cp stub_torch_init.py "$SP/torch/__init__.py"
env -i HOME="$J" PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONNOUSERSITE=1 "$J/stub-venv/bin/python" -B -c \
  'import sys, torch; assert torch.STUB is True; print(torch.__file__); print(sys.version.split()[0]); print(sorted(m for m in sys.modules if "cuda" in m.lower() or "nvidia" in m.lower()))' > stub_check.txt
find "$J/stub-venv" -printf '%M %s %p\n' | sort -k3 > stub_venv_tree.txt

# 5. render (CPU only)
env -i HOME="$J" PATH=/usr/local/bin:/usr/bin:/bin LANG=C.UTF-8 TZ=UTC TMPDIR="$J/tmp" PYTHONDONTWRITEBYTECODE=1 \
  OMP_NUM_THREADS=1 "$PYW" -B "$CODE/tools/b4f_proof_launch.py" render --proof 1 --span control_120 --alone in_job \
  --lane-id "$TAG" --unit-id "$TAG" --proof-root "$S/proofs/$TAG" --code-root "$CODE" --wrapper-python "$PYW" \
  --venv "$J/stub-venv" --out template.json > template.sha
X=$("$PYW" -B -c 'import json,sys; print(json.load(open(sys.argv[1]))["template_sha256"])' template.sha)
echo "$X" > template_sha256.txt

# 6. run, in its own delegated scope (as proof 1)
date -u +%FT%TZ > run_started
rc=0
env -i HOME="$J" PATH=/usr/local/bin:/usr/bin:/bin LANG=C.UTF-8 TZ=UTC TMPDIR="$J/tmp" \
  PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 XDG_RUNTIME_DIR="/run/user/$uid" \
  DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/$uid/bus" \
  /usr/bin/systemd-run --user --scope -p Delegate=yes --quiet --unit="$key" \
  "$PYW" -B "$CODE/tools/b4f_proof_launch.py" run --template "$J/template.json" --template-sha256 "$X" \
  > run.out 2>&1 || rc=$?
echo "$rc" > run.rc
date -u +%FT%TZ > run_finished

# 7. after: real roots unchanged, GPU apps, scratch tree, no hold process left
roots > roots_after.txt
cmp roots_before.txt roots_after.txt && echo "real roots unchanged" > roots_cmp.txt || echo "REAL ROOTS CHANGED" > roots_cmp.txt
nvidia-smi --query-compute-apps=pid,gpu_uuid,used_memory --format=csv,noheader > gpu_apps_after.txt 2>&1 || true
nvidia-smi --query-gpu=index,uuid,memory.used,utilization.gpu --format=csv,noheader > gpu_after.txt 2>&1 || true
find "$S" -printf '%M %s %p\n' | sort -k3 > scratch_tree.txt
{ grep -l -s -e "$TAG" /proc/[0-9]*/cmdline || true; } > leftover_cmdlines.txt
systemctl --user list-units --all --no-legend "$key.scope" 'b4f-*' > scopes_after.txt 2>&1 || true
date -u +%FT%TZ > finished
