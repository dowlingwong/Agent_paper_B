"""r170: one Ada CPU-only job (one contact): store the proof code archive read-only, import checks, render
the eight proof templates. Job pbc-20261220-75-r170-render-be3470c1a."""
import base64, hashlib, io, tarfile
from pathlib import Path

W = Path("/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-r169")
KEY = "pbc-20261220-75-r170-render-be3470c1a"
FILES = {"render.sh": W / "r170/render.sh", "check_imports.py": W / "r170/check_imports.py",
         "code.tgz": W / "bundle2/code.tgz", "code.manifest": W / "bundle2/code.manifest",
         "code.json": W / "bundle2/code.json"}


def sha(b): return hashlib.sha256(b).hexdigest()


items = [(n, p.read_bytes()) for n, p in FILES.items()]
manifest = "".join(f"{sha(d)}  {n}\n" for n, d in items).encode()
buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode="w:gz", format=tarfile.PAX_FORMAT) as tf:
    for name, data in items + [("manifest", manifest)]:
        ti = tarfile.TarInfo(name)
        ti.size, ti.mode, ti.mtime = len(data), 0o600, 0
        tf.addfile(ti, io.BytesIO(data))
bundle = buf.getvalue()
(W / "r170/deploy.tgz").write_bytes(bundle)
(W / "r170/manifest").write_bytes(manifest)
b64 = base64.encodebytes(bundle).decode()
launch = f"""set -eu
umask 077
echo "== launch {KEY}"
cd /data1/zli538/paperbc_ada_20261219/b4f
test ! -e "{KEY}"
tmux has-session -t "={KEY}" 2>/dev/null && {{ echo "session exists"; exit 3; }}
df -B1 . | tail -n 1
df -i . | tail -n 1
ls -d proof-code proofs 2>&1 || true
mkdir "{KEY}"
cd "{KEY}"
base64 -d > deploy.tgz <<'B64'
{b64}B64
echo '{sha(bundle)}  deploy.tgz' | sha256sum --quiet -c -
tar tzf deploy.tgz | grep -E '(^/|(^|/)\\.\\.(/|$))' && {{ echo "unsafe member"; exit 4; }}
tar xzf deploy.tgz --no-same-owner
sha256sum --quiet -c manifest
tmux new-session -d -P -F "#{{session_name}} #{{pane_pid}}" -s "{KEY}" -c "$PWD" "if bash render.sh >run.log 2>&1; then echo status pass; else echo status fail; fi >status"
date -u +%FT%TZ
"""
(W / "launch170.sh").write_text(launch)
print("deploy.tgz", sha(bundle), len(bundle))
print(manifest.decode(), end="")
print("launch170.sh", sha(launch.encode()), len(launch))
