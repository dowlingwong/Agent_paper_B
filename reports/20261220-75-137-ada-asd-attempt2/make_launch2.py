"""Build launch.sh (ONE Ada contact) for add. 137 attempt 2 of the Ada CPU-only A/S/delta measurement.

Derived from work-rbc-75-add129/ada/make_launch.py (attempt 1). Differences, and only these:
  - cpu.sh is the corrected one (sha256 fbe5d835...4ff84998, asserted);
  - new key/job dir pbc-20261220-75-r178-ladder-a2-<commit9>;
  - code is `git archive` of the pinned commit (the clone HEAD has moved on), asserted equal to 01e23e4cc, and
    code.manifest must equal attempt 1's (d58c5241...) byte for byte.
Payload: code.tgz, code.manifest, harness-git.tgz (.git of the depth-1 clone at 9bb41680), cpu.sh, stage_caches.py,
manifest. usage: python3 make_launch2.py 01e23e4ccfa5002f765b8bd9b762d991933b9725
"""
import base64
import hashlib
import io
import json
import subprocess
import sys
import tarfile
from pathlib import Path

W = Path("/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-add137")
W129 = Path("/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-add129")
FIX = Path("/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-r178-read/fix/cpu.sh")
SRC = "/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-add116"
HS = W129 / "harness-shallow"
COMMIT = sys.argv[1]
assert COMMIT == "01e23e4ccfa5002f765b8bd9b762d991933b9725"
KEY = f"pbc-20261220-75-r178-ladder-a2-{COMMIT[:9]}"
B = "/data1/zli538/paperbc_ada_20261219/b4f"
CPU_SHA = "fbe5d835d6345a104ca7bf9f06c9906034cf54325c1b61c15f4a634c3ff84998"
STAGE_SHA = "55406e5f2812794642e6be5ed143ff3065ec78e4aa914763c076fb0e8cc1643c"
MANIFEST1_SHA = "d58c52416c4f2f83eff76d7a8797074de140aba0fdca596ef2061c630a61bb1c"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def git(*a, cwd=SRC):
    return subprocess.run(["git", "-C", cwd, *a], capture_output=True, check=True).stdout


assert git("rev-parse", COMMIT + "^{commit}").decode().strip() == COMMIT
code_tar = git("archive", "--format=tar", COMMIT, "r1", "tools")
man = []
with tarfile.open(fileobj=io.BytesIO(code_tar)) as tf:
    for m in tf.getmembers():
        if m.isfile():
            man.append(f"{sha(tf.extractfile(m).read())}  {m.name}\n")
code_manifest = "".join(sorted(man, key=lambda l: l.split("  ", 1)[1])).encode()
assert sha(code_manifest) == MANIFEST1_SHA, sha(code_manifest)
buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode="w:gz", format=tarfile.PAX_FORMAT) as out, \
        tarfile.open(fileobj=io.BytesIO(code_tar)) as tf:
    for m in tf.getmembers():
        m.mtime = 0
        out.addfile(m, tf.extractfile(m) if m.isfile() else None)
code_tgz = buf.getvalue()

assert git("rev-parse", "HEAD", cwd=str(HS)).decode().strip() == "9bb416805175149eb87b71f28d77530572aa4bce"
buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode="w:gz", format=tarfile.PAX_FORMAT) as tf:
    tf.add(str(HS / ".git"), arcname=".git")
harness_tgz = buf.getvalue()

cpu = FIX.read_bytes()
assert sha(cpu) == CPU_SHA
stage = (W129 / "ada" / "stage_caches.py").read_bytes()
assert sha(stage) == STAGE_SHA
files = {"code.tgz": code_tgz, "code.manifest": code_manifest, "harness-git.tgz": harness_tgz,
         "cpu.sh": cpu, "stage_caches.py": stage}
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
(W / "ada").mkdir(exist_ok=True)
(W / "ada" / "payload.tgz").write_bytes(payload)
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
(W / "ada" / "launch.sh").write_text(launch)
info = {"key": KEY, "commit": COMMIT, "payload_sha256": psha, "payload_bytes": len(payload),
        "launch_sha256": sha(launch.encode()), "code_tgz_sha256": sha(code_tgz),
        "code_manifest_sha256": sha(code_manifest), "harness_git_tgz_sha256": sha(harness_tgz),
        "cpu_sh_sha256": sha(cpu), "stage_caches_sha256": sha(stage),
        "manifest": manifest.decode()}
(W / "ada" / "launch_info.json").write_text(json.dumps(info, indent=1))
print(json.dumps({k: v for k, v in info.items() if k != "manifest"}, indent=1))
