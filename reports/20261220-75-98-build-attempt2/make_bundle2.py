"""r161: one Ada CPU-only bundle and launch script (one contact): runtime build + attempted-import trace."""
import base64
import hashlib
import io
import json
import subprocess
import tarfile
from pathlib import Path

W = Path("/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-r161")
REPO = "/Users/wongdowling/Documents/agent_paper_B-workers/compute"
COMMIT = "e7bb7cf880b65a6f56f7fd3c613fa34ca5b333d8"
KEY = "pbc-20261220-75-r162-rt-50238e5a"
B = W / "bundle"


def sha(b): return hashlib.sha256(b).hexdigest()


items = []
# r1 package at e7bb7cf88 -> svc/r1 (the dedicated cwd holds only the package)
arch = subprocess.run(["git", "-C", REPO, "archive", "--format=tar", COMMIT, "r1"], capture_output=True, check=True).stdout
with tarfile.open(fileobj=io.BytesIO(arch)) as tf:
    for m in tf.getmembers():
        if m.isfile():
            items.append(("svc/" + m.name, tf.extractfile(m).read(), 0o600))
        elif not m.isdir():
            raise SystemExit(f"unexpected member {m.name} type {m.type}")
# stand-in kev pin: files are placeholders; the kev import precedes every tokenizer, base and checkpoint read
note = b"STAND-IN for the import trace (compute -75 add. 98); not a checkpoint\n"
pin_files = {"adapter": "adapter.standin", "head": "head.standin", "manifest": "manifest.standin"}
for k, n in pin_files.items():
    items.append((f"pin/{n}", note, 0o600))
pin = {"name": "K-standin", "base": "standin",
       "files": {k: {"path": n, "sha256": sha(note)} for k, n in pin_files.items()},
       "model": {"family": "kev", "base_path": "STANDIN-kev-base-not-accessed", "head_form": "softmax12"}}
items.append(("pin/pin.json", (json.dumps(pin, indent=1) + "\n").encode(), 0o600))
for n in ("rt2.sh", "trace_imports.py", "lock-pypi.txt", "lock-cu124.txt", "lock-cu124-torch.txt", "lock-cu124-rest.txt"):
    items.append((n, (B / n).read_bytes(), 0o600))
manifest = "".join(f"{sha(d)}  {n}\n" for n, d, _ in sorted(items)).encode()
(W / "manifest2").write_bytes(manifest)
buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode="w:gz", format=tarfile.PAX_FORMAT) as tf:
    for n, d, mode in sorted(items) + [("manifest", manifest, 0o600)]:
        ti = tarfile.TarInfo(n)
        ti.size, ti.mode, ti.mtime = len(d), mode, 0
        tf.addfile(ti, io.BytesIO(d))
tgz = buf.getvalue()
(W / "deploy2.tgz").write_bytes(tgz)
b64 = base64.encodebytes(tgz).decode()
launch = f"""set -eu
umask 077
echo "== launch {KEY}"; date -u +%FT%TZ
cd /data1/zli538/paperbc_ada_20261219/b4f
test ! -e "{KEY}"
tmux has-session -t "=pbc-20261220-75-r161-rt-50238e5a" 2>/dev/null && {{ echo "attempt 1 session alive"; exit 3; }}
grep -qx 'status fail_install_cu124' pbc-20261220-75-r161-rt-50238e5a/status
test -x runtime/trackp-gpu-50238e5a/bin/python
test -d runtime/uv-cache-50238e5a
tmux has-session -t "={KEY}" 2>/dev/null && {{ echo "session exists"; exit 3; }}
mkdir "{KEY}"
cd "{KEY}"
base64 -d > deploy.tgz <<'B64'
{b64}B64
echo '{sha(tgz)}  deploy.tgz' | sha256sum --quiet -c -
tar xzf deploy.tgz
sha256sum --quiet -c manifest
tmux new-session -d -P -F "#{{session_name}} #{{pane_pid}}" -s "{KEY}" -c "$PWD" "bash rt2.sh > rt.log 2>&1"
date -u +%FT%TZ
"""
(W / "launch162.sh").write_text(launch)
print("deploy.tgz", sha(tgz), len(tgz), "files", len(items))
print("manifest", sha(manifest))
print("pin.json", sha([d for n, d, _ in items if n == "pin/pin.json"][0]))
for n in ("rt2.sh", "trace_imports.py", "lock-pypi.txt", "lock-cu124.txt", "lock-cu124-torch.txt", "lock-cu124-rest.txt"):
    print(n, sha((B / n).read_bytes()))
print("launch162.sh", sha(launch.encode()), len(launch))
