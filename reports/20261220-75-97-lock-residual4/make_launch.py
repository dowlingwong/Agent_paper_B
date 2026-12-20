"""r160: build two Ada CPU-only bundles and one launch script (one contact).

Job 1 pbc-20261220-75-r160-lock-50238e5a : make_lock.py (py3N tag fix) on the committed freeze 50238e5a.
Job 2 pbc-20261220-75-r160-sl-e7bb7cf88  : b4f_cgroup_dryrun.py --launch at e7bb7cf88 (recheck fix).
"""
import base64, hashlib, io, subprocess, tarfile
from pathlib import Path

W = Path("/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-r160")
REPO = "/Users/wongdowling/Documents/agent_paper_B-workers/compute"
COMMIT = "e7bb7cf880b65a6f56f7fd3c613fa34ca5b333d8"
FREEZE_SHA = "50238e5a07ca259c0dede08adfc42cc3473d29c222157994b6f284dabe0b9a08"
K_LOCK = "pbc-20261220-75-r160-lock-50238e5a"
K_SL = "pbc-20261220-75-r160-sl-e7bb7cf88"
SL_FILES = ["r1/__init__.py", "r1/c3/__init__.py", "r1/c3/b4f_containment.py", "tools/b4f_containment_watchdog.py",
            "tools/b4f_injob_sentinel.py", "tools/b4f_cgroup_dryrun.py", "tools/b4f_contained_launch.py"]
CPU = """set -eu
umask 077
export CUDA_VISIBLE_DEVICES="" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
base=$PWD
export HOME=$base TMPDIR=$base/tmp
mkdir "$TMPDIR"
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
export DBUS_SESSION_BUS_ADDRESS="${DBUS_SESSION_BUS_ADDRESS:-unix:path=$XDG_RUNTIME_DIR/bus}"
py=$base/../runtime/cpu311/bin/python
sha256sum --quiet -c manifest
date -u +%FT%TZ > started
cat /proc/self/cgroup > driver_cgroup.txt
env -u LD_LIBRARY_PATH -u LD_PRELOAD "$py" -B src/tools/b4f_cgroup_dryrun.py "$base/out" --launch
"""


def tgz(items):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz", format=tarfile.PAX_FORMAT) as tf:
        for name, data in items:
            ti = tarfile.TarInfo(name)
            ti.size, ti.mode, ti.mtime = len(data), 0o600, 0
            tf.addfile(ti, io.BytesIO(data))
    return buf.getvalue()


def sha(b): return hashlib.sha256(b).hexdigest()


# job 1
L = W / "lock"
freeze = (L / "pip_freeze_trackp-gpu.txt").read_bytes()
assert sha(freeze) == FREEZE_SHA
lock_items = [(n, (L / n).read_bytes()) for n in ("make_lock.py", "pip_freeze_trackp-gpu.txt")]
lock_manifest = "".join(f"{sha(d)}  {n}\n" for n, d in lock_items).encode()
(L / "manifest").write_bytes(lock_manifest)
lock_tgz = tgz(lock_items + [("manifest", lock_manifest), ("lock.sh", (L / "lock.sh").read_bytes())])
(L / "deploy.tgz").write_bytes(lock_tgz)

# job 2
S = W / "sl"
sl_items, man = [], []
for f in SL_FILES:
    data = subprocess.run(["git", "-C", REPO, "show", f"{COMMIT}:{f}"], capture_output=True, check=True).stdout
    sl_items.append((f"src/{f}", data))
    man.append(f"{sha(data)}  src/{f}\n")
sl_manifest = "".join(man).encode()
(S / "manifest").write_bytes(sl_manifest)
(S / "cpu.sh").write_text(CPU)
sl_tgz = tgz(sl_items + [("cpu.sh", CPU.encode()), ("manifest", sl_manifest)])
(S / "deploy.tgz").write_bytes(sl_tgz)


def block(key, data, runner):
    b64 = base64.encodebytes(data).decode()
    return f"""echo "== launch {key}"
cd /data1/zli538/paperbc_ada_20261219/b4f
test ! -e "{key}"
tmux has-session -t "={key}" 2>/dev/null && {{ echo "session exists"; exit 3; }}
mkdir "{key}"
cd "{key}"
base64 -d > deploy.tgz <<'B64'
{b64}B64
echo '{sha(data)}  deploy.tgz' | sha256sum --quiet -c -
tar xzf deploy.tgz
sha256sum --quiet -c manifest
tmux new-session -d -P -F "#{{session_name}} #{{pane_pid}}" -s "{key}" -c "$PWD" "{runner}"
date -u +%FT%TZ
"""


launch = "set -eu\numask 077\n" + block(K_LOCK, lock_tgz, "bash lock.sh") + \
    block(K_SL, sl_tgz, "if bash cpu.sh >run.log 2>&1; then echo status pass; else echo status fail; fi >status")
(W / "launch160.sh").write_text(launch)
print("lock deploy.tgz", sha(lock_tgz)); print(lock_manifest.decode(), end="")
print("lock.sh", sha((L / "lock.sh").read_bytes()))
print("sl deploy.tgz", sha(sl_tgz)); print(sl_manifest.decode(), end="")
print("launch160.sh", sha(launch.encode()), len(launch))
