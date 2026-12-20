"""r175 (compute/20261219-75 add. 112): one Ada CPU-only job, one contact. Store the 1efe727b8 proof code archive
read-only (proof-code/4f163556f3cd6c9b), import checks, render the six short-proof templates 1b-6b.
Job pbc-20261220-75-r175-render-1efe727b."""
import base64, hashlib, io, json, tarfile
from pathlib import Path

W = Path("/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-r175")
R172 = Path("/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-r172")
KEY = "pbc-20261220-75-r175-render-1efe727b"
B = "/data1/zli538/paperbc_ada_20261219/b4f"


def sha(b): return hashlib.sha256(b).hexdigest()


meta = json.loads((R172 / "bundle/code.json").read_text())
assert meta["commit"] == "1efe727b82b3366eb6df3a1fd2e83624a8431195"
assert sha((R172 / "bundle/code.tgz").read_bytes()) == meta["archive_sha256"]
assert sha((R172 / "bundle/code.manifest").read_bytes()) == meta["manifest_sha256"]
FILES = {"render.sh": W / "render.sh", "check_imports.py": W / "check_imports.py",
         "code.tgz": R172 / "bundle/code.tgz", "code.manifest": R172 / "bundle/code.manifest",
         "code.json": R172 / "bundle/code.json"}
items = sorted((n, p.read_bytes()) for n, p in FILES.items())
manifest = "".join(f"{sha(d)}  {n}\n" for n, d in items).encode()
buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode="w:gz", format=tarfile.PAX_FORMAT) as tf:
    for name, data in items + [("manifest", manifest)]:
        ti = tarfile.TarInfo(name)
        ti.size, ti.mode, ti.mtime = len(data), 0o600, 0
        tf.addfile(ti, io.BytesIO(data))
bundle = buf.getvalue()
(W / "deploy.tgz").write_bytes(bundle)
(W / "manifest").write_bytes(manifest)
b64 = base64.encodebytes(bundle).decode()
launch = f"""set -eu
umask 077
echo "== launch {KEY}"
cd {B}
test ! -e "{KEY}"
tmux has-session -t "={KEY}" 2>/dev/null && {{ echo "session exists"; exit 3; }}
df -B1 . | tail -n 1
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
(W / "launch175.sh").write_text(launch)
print(json.dumps({"key": KEY, "deploy_sha256": sha(bundle), "deploy_bytes": len(bundle),
                  "launch_sha256": sha(launch.encode()), "manifest": manifest.decode()}, indent=1))
