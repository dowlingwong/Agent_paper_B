set -u
umask 077
# compute/20261219-75 add. 129 item 1: ONE Ada CPU-only measurement run of the ladder bounds A, S and delta.
# No GPU (CUDA_VISIBLE_DEVICES empty, no nvidia-smi), no lease, no card, no lane; scratch job dir only;
# nothing is written under the real b4f roots (lanes, leases, lane-markers, proofs), which are listed
# read-only before and after. Loopback only. No network fetch: OpenML caches only from files already here.
# Session key = job dir name. Every part runs even if an earlier part fails; failures are recorded.
B=/data1/zli538/paperbc_ada_20261219/b4f
J=$PWD
key=$(basename "$J")
export CUDA_VISIBLE_DEVICES="" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export HOME="$J" TMPDIR="$J/tmp" LANG=C.UTF-8 TZ=UTC
mkdir -p "$TMPDIR" out
stamp() { echo "$1 $(date -u +%FT%T.%NZ) $(date +%s.%N)" >> out/stamps.txt; }
stamp started
sha256sum --quiet -c manifest || { echo "payload manifest mismatch"; exit 4; }
{ uname -a; nproc; cat /proc/loadavg; df -B1 "$J"; df -i "$J"; findmnt -T "$J" -o TARGET,SOURCE,FSTYPE,OPTIONS; } > out/host.txt 2>&1
cat /proc/self/cgroup > out/outer_cgroup.txt 2>&1

roots() {  # the real b4f roots, read-only listing
  for d in lanes leases lane-markers proofs; do
    echo "== $d"
    (cd "$B" && find "$d" -printf '%M %s %T@ %p\n' 2>&1 | sort -k4)
  done
}
roots > out/roots_before.txt

# ---- staging (timed): code archive and the harness (shallow git, pinned commit), both digest-checked
stamp staging_begin
if tar tzf code.tgz | grep -E '(^/|(^|/)\.\.(/|$))'; then echo "unsafe member"; exit 4; fi
mkdir code && tar xzf code.tgz -C code --no-same-owner
(cd code && sha256sum --quiet -c ../code.manifest) && echo ok > out/code_manifest_ok.txt
if tar tzf harness-git.tgz | grep -E '(^/|(^|/)\.\.(/|$))'; then echo "unsafe member"; exit 4; fi
mkdir harness && tar xzf harness-git.tgz -C harness --no-same-owner
git -C harness reset -q --hard 2>> out/harness_checkout.err
git -C harness rev-parse HEAD > out/harness_head.txt 2>&1
stamp staging_end

# ---- interpreter: the first runtime that imports the measurement and audit stack
PY=""
for cand in "$B/runtime/venv-9bb4168/bin/python" "$B/runtime/trackp-gpu-50238e5a/bin/python"; do
  if [ -x "$cand" ] && env -u LD_PRELOAD PYTHONPATH="$J/code" AR_HARNESS_ROOT="$J/harness" "$cand" -B -c \
      'import sklearn, numpy, scipy, pandas, yaml; from r1.c3 import b4f_executor, b4f_controller' \
      >> out/runtime_probe.txt 2>&1; then
    PY=$cand; break
  fi
  echo "runtime refused: $cand" >> out/runtime_probe.txt
done
echo "$PY" > out/runtime.txt
[ -n "$PY" ] || { echo "no runtime"; roots > out/roots_after.txt; exit 5; }
"$PY" -B -c 'import sys,sklearn,numpy; print(sys.version); print(sys.prefix, sys.base_prefix); print(sklearn.__version__, numpy.__version__)' >> out/runtime.txt 2>&1

# ---- OpenML caches already on Ada (read-only search of our own tree; no fetch)
stamp caches_begin
env -u LD_PRELOAD "$PY" -I -B stage_caches.py "$J/harness" "$J/out/cache_map.json" /data1/zli538 > out/stage_caches.txt 2>&1
stamp caches_end
OML=$(cat out/cache_map.json.tasks 2>/dev/null || true)
TASKS="digits_mlp,tabular_mlp${OML:+,$OML}"
echo "$TASKS" > out/tasks.txt

run() {  # one part inside its own delegated user scope (as the proof runs), rc recorded
  local part=$1; shift
  stamp "${part}_begin"
  env -u LD_PRELOAD PYTHONPATH="$J/code" AR_HARNESS_ROOT="$J/harness" \
    XDG_RUNTIME_DIR="/run/user/$(id -u)" DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/$(id -u)/bus" \
    /usr/bin/systemd-run --user --scope -p Delegate=yes --quiet --unit="${key}-${part}" \
    "$PY" -B "$J/code/tools/b4f_ladder_measure.py" "$@" > "out/${part}.log" 2>&1
  echo $? > "out/${part}.rc"
  stamp "${part}_end"
}
run settle settle "$J/out/m" --n 100 --units 5
run delta delta "$J/out/m" --n 10 --child 5
run audit audit "$J/out/m" --harness "$J/harness" --tasks "$TASKS" --reps 5 --cache-map "$J/out/cache_map.json"
run summary summarize "$J/out/m"

# ---- after: real roots unchanged, no leftover process of this job, no GPU touched by this job
roots > out/roots_after.txt
cmp out/roots_before.txt out/roots_after.txt && echo "real roots unchanged" > out/roots_cmp.txt || echo "REAL ROOTS CHANGED" > out/roots_cmp.txt
{ pgrep -a -f -- "$key" || true; } > out/leftover_cmdlines.txt  # pgrep never lists itself (grep on /proc did); the job's own tmux/shell may appear and is recorded as is
systemctl --user list-units --all --no-legend "${key}-*" > out/scopes_after.txt 2>&1 || true
du -sb "$J" > out/job_bytes.txt 2>&1
stamp finished
