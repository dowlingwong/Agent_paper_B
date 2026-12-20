"""Build launch_cpu01.sh (one Ada contact) for the add. 110 scratch-root CPU run.
Payload: code.tgz (1efe727b8 bundle), code.manifest, derived.manifest, b4f_lane_launch.derived.py,
expected.diff, stub_torch_init.py, cpu.sh, manifest (sha256 of all of them)."""
import base64, hashlib, io, json, subprocess, tarfile
from pathlib import Path

W = Path("/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-r172")
KEY = "pbc-20261220-75-proofcpu01-1efe727b"
B = "/data1/zli538/paperbc_ada_20261219/b4f"
J = f"{B}/{KEY}"
OLD = 'ADA_ROOT = Path("/data1/zli538/paperbc_ada_20261219/b4f")\n'
NEW = f'ADA_ROOT = Path("{J}/scratch-b4f")  # add. 110 DERIVED COPY: scratch root (only change)\n'

sha = lambda b: hashlib.sha256(b).hexdigest()  # noqa: E731
orig = subprocess.run(["git", "-C", "/Users/wongdowling/Documents/agent_paper_B-workers/compute", "show",
                       "1efe727b82b3366eb6df3a1fd2e83624a8431195:r1/c3/b4f_lane_launch.py"],
                      capture_output=True, check=True).stdout.decode()
lines = orig.splitlines(keepends=True)
idx = [i for i, l in enumerate(lines) if l == OLD]
assert len(idx) == 1 and idx[0] == 38, idx
derived = "".join(lines[:38] + [NEW] + lines[39:])
assert sum(a != b for a, b in zip(orig.splitlines(), derived.splitlines())) == 1
(W / "b4f_lane_launch.derived.py").write_text(derived)
expected = f"39c39\n< {OLD}---\n> {NEW}"
(W / "expected.diff").write_text(expected)

man = (W / "bundle" / "code.manifest").read_text().splitlines()
assert hashlib.sha256((W / "bundle" / "code.manifest").read_bytes()).hexdigest() == \
    json.loads((W / "bundle" / "code.json").read_text())["manifest_sha256"]
dman = []
for line in man:
    h, p = line.split("  ", 1)
    if p == "r1/c3/b4f_lane_launch.py":
        assert h == sha(orig.encode())
        h = sha(derived.encode())
    dman.append(f"{h}  {p}\n")
(W / "derived.manifest").write_text("".join(dman))

files = {"code.tgz": (W / "bundle" / "code.tgz").read_bytes(),
         "code.manifest": (W / "bundle" / "code.manifest").read_bytes(),
         "derived.manifest": (W / "derived.manifest").read_bytes(),
         "b4f_lane_launch.derived.py": derived.encode(),
         "expected.diff": expected.encode(),
         "stub_torch_init.py": (W / "stub_torch" / "__init__.py").read_bytes(),
         "cpu.sh": (W / "cpu.sh").read_bytes()}
manifest = "".join(f"{sha(v)}  {k}\n" for k, v in sorted(files.items())).encode()
files["manifest"] = manifest
buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode="w:gz", format=tarfile.PAX_FORMAT) as tf:
    for name in sorted(files):
        ti = tarfile.TarInfo(name)
        ti.size, ti.mode, ti.mtime = len(files[name]), 0o600, 0
        tf.addfile(ti, io.BytesIO(files[name]))
payload = buf.getvalue()
psha = sha(payload)
(W / "payload.tgz").write_bytes(payload)
b64 = base64.encodebytes(payload).decode()
launch = f"""set -eu
umask 077
echo "== launch {KEY}"
cd {B}
test ! -e "{KEY}"
tmux has-session -t "={KEY}" 2>/dev/null && {{ echo "session exists"; exit 3; }}
mkdir "{KEY}"
cd "{KEY}"
base64 -d > payload.tgz <<'B64'
{b64}B64
echo '{psha}  payload.tgz' | sha256sum --quiet -c -
tar xzf payload.tgz --no-same-owner
sha256sum --quiet -c manifest
tmux new-session -d -P -F "#{{session_name}} #{{pane_pid}}" -s "{KEY}" -c "$PWD" "if bash cpu.sh >run.log 2>&1; then echo status pass; else echo status fail; fi >status"
date -u +%FT%TZ
date -u +%s
"""
(W / "launch_cpu01.sh").write_text(launch)
print(json.dumps({"key": KEY, "payload_sha256": psha, "payload_bytes": len(payload),
                  "launch_sha256": sha(launch.encode()), "derived_sha256": sha(derived.encode()),
                  "cpu_sh_sha256": sha(files["cpu.sh"]), "stub_sha256": sha(files["stub_torch_init.py"]),
                  "manifest": manifest.decode()}, indent=1))
