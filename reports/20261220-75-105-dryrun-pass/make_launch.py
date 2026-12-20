"""r169: one Ada CPU-only bundle and launch script (one contact) for the add. 105 dry run.

Job pbc-20261220-75-r169-dr-d46890f54 : b4f_cgroup_dryrun.py --suite add105 (control_120: R 120 s, T 95 s)
in a delegated user scope; production modules byte-identical to 59629ee80 (Local ACCEPT).
"""
import base64, hashlib, io, subprocess, tarfile
from pathlib import Path

W = Path("/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-r169")
REPO = "/Users/wongdowling/Documents/agent_paper_B-workers/compute"
COMMIT = "d46890f54d41895fd44a0cdb941400248fd3987c"
ACCEPTED = "59629ee80aaca5dd718facf761c6a8393206adf9"
KEY = "pbc-20261220-75-r169-dr-d46890f54"
FILES = ["r1/__init__.py", "r1/c3/__init__.py", "r1/c3/b4f_containment.py", "tools/b4f_containment_watchdog.py",
         "tools/b4f_injob_sentinel.py", "tools/b4f_cgroup_dryrun.py", "tools/b4f_contained_launch.py"]
CPU = """set -eu
umask 077
export CUDA_VISIBLE_DEVICES="" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
base=$PWD
key=$(basename "$base")
export HOME=$base TMPDIR=$base/tmp
mkdir "$TMPDIR"
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
export DBUS_SESSION_BUS_ADDRESS="${DBUS_SESSION_BUS_ADDRESS:-unix:path=$XDG_RUNTIME_DIR/bus}"
py=$base/../runtime/cpu311/bin/python
sha256sum --quiet -c manifest
date -u +%FT%TZ > started
{ df -B1 "$base"; df -i "$base"; } > storage.txt 2>&1 || true
cat /proc/self/cgroup > outer_cgroup.txt
env -u LD_LIBRARY_PATH -u LD_PRELOAD /usr/bin/systemd-run --user --scope -p Delegate=yes --quiet \\
  --unit="$key" "$py" -B src/tools/b4f_cgroup_dryrun.py "$base/out" --suite add105 --span control_120
"""


def git_show(rev, f):
    return subprocess.run(["git", "-C", REPO, "show", f"{rev}:{f}"], capture_output=True, check=True).stdout


def tgz(items):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz", format=tarfile.PAX_FORMAT) as tf:
        for name, data in items:
            ti = tarfile.TarInfo(name)
            ti.size, ti.mode, ti.mtime = len(data), 0o600, 0
            tf.addfile(ti, io.BytesIO(data))
    return buf.getvalue()


def sha(b): return hashlib.sha256(b).hexdigest()


S = W / "dr"
S.mkdir(exist_ok=True)
items, man, same = [], [], {}
for f in FILES:
    data = git_show(COMMIT, f)
    items.append((f"src/{f}", data))
    man.append(f"{sha(data)}  src/{f}\n")
    same[f] = data == git_show(ACCEPTED, f)
manifest = "".join(man).encode()
(S / "manifest").write_bytes(manifest)
(S / "cpu.sh").write_text(CPU)
bundle = tgz(items + [("cpu.sh", CPU.encode()), ("manifest", manifest)])
(S / "deploy.tgz").write_bytes(bundle)

b64 = base64.encodebytes(bundle).decode()
launch = f"""set -eu
umask 077
echo "== launch {KEY}"
cd /data1/zli538/paperbc_ada_20261219/b4f
test ! -e "{KEY}"
tmux has-session -t "={KEY}" 2>/dev/null && {{ echo "session exists"; exit 3; }}
df -B1 . | tail -n 1
df -i . | tail -n 1
mkdir "{KEY}"
cd "{KEY}"
base64 -d > deploy.tgz <<'B64'
{b64}B64
echo '{sha(bundle)}  deploy.tgz' | sha256sum --quiet -c -
tar tzf deploy.tgz | grep -E '(^/|(^|/)\\.\\.(/|$))' && {{ echo "unsafe member"; exit 4; }}
tar xzf deploy.tgz --no-same-owner
sha256sum --quiet -c manifest
tmux new-session -d -P -F "#{{session_name}} #{{pane_pid}}" -s "{KEY}" -c "$PWD" "if bash cpu.sh >run.log 2>&1; then echo status pass; else echo status fail; fi >status"
date -u +%FT%TZ
"""
(W / "launch169.sh").write_text(launch)
print("deploy.tgz", sha(bundle), len(bundle))
print(manifest.decode(), end="")
print("identical to 59629ee80:", same)
print("launch169.sh", sha(launch.encode()), len(launch))
