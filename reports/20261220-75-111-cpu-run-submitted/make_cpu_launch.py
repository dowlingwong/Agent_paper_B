"""Build launch_cpu02.sh (one Ada contact) for the add. 111 scratch-root CPU end-to-end run.

Derived copy of the 1efe727b8 bundle, two disclosed changes, nothing else:
  1. r1/c3/b4f_lane_launch.py:39  ADA_ROOT -> <job dir>/scratch-b4f            (as add. 110)
  2. r1/c3/b4f_busy.py            FROZEN_INVENTORY -> one synthetic idle card;
                                  run_local -> returns that card in the pinned script's output format
                                  (the pinned script's digest is still checked by PinnedProbe; the script
                                  is not executed), LEASES listed from the scratch registry.
The real parser b4f_busy.parse and the PinnedProbe / LaneBinder path are unchanged.
Payload: code.tgz, code.manifest, derived.manifest, the two derived files, expected.diff, stub_torch_init.py,
cpu.sh, manifest."""
import base64, hashlib, io, json, subprocess, tarfile
from pathlib import Path

W = Path("/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-r174")
R172 = Path("/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-r172")
SHA = "1efe727b82b3366eb6df3a1fd2e83624a8431195"
KEY = "pbc-20261220-75-proofcpu02-1efe727b"
B = "/data1/zli538/paperbc_ada_20261219/b4f"
J = f"{B}/{KEY}"
SCR = f"{J}/scratch-b4f"
# add. 111 asked for "GPU-scratch-00000000"; that string fails the real parser's UUID pattern
# (b4f_lane._UUID), so the real parser would refuse it. Closest form that passes it unchanged:
SYN_UUID = "GPU-00000000-0000-0000-0000-000000000000"
SYN_INDEX = 99                  # Ada has indices 0-7
SYN_BUS = "00000000:FF:00.0"

sha = lambda b: hashlib.sha256(b).hexdigest()  # noqa: E731


def show(path):
    return subprocess.run(["git", "-C", "/Users/wongdowling/Documents/agent_paper_B-workers/compute", "show",
                           f"{SHA}:{path}"], capture_output=True, check=True).stdout.decode()


# 1. ADA_ROOT
OLD1 = 'ADA_ROOT = Path("/data1/zli538/paperbc_ada_20261219/b4f")\n'
NEW1 = f'ADA_ROOT = Path("{SCR}")  # add. 111 DERIVED COPY: scratch root (change 1 of 2)\n'
orig1 = show("r1/c3/b4f_lane_launch.py")
l1 = orig1.splitlines(keepends=True)
assert [i for i, l in enumerate(l1) if l == OLD1] == [38]
der1 = "".join(l1[:38] + [NEW1] + l1[39:])

# 2. b4f_busy.py: inventory (lines 31-36) and run_local (lines 159-168)
orig2 = show("r1/c3/b4f_busy.py")
l2 = orig2.splitlines(keepends=True)
assert len(l2) == 168 and l2[30] == "FROZEN_INVENTORY = {\n" and l2[35] == "}\n"
assert l2[158].startswith("def run_local(") and l2[167] == "    return proc.stdout\n"
INV = (
    "# add. 111 DERIVED COPY (change 2 of 2, scratch CPU run only): one synthetic idle card, not a real card.\n"
    f'_SYN_UUID, _SYN_INDEX, _SYN_BUS = "{SYN_UUID}", {SYN_INDEX}, "{SYN_BUS}"\n'
    f'_SCRATCH_REGISTRY = "{SCR}/leases"\n'
    "FROZEN_INVENTORY = {_SYN_UUID: (_SYN_INDEX, _SYN_BUS)}\n"
)
RUN = (
    "def run_local(script_bytes: bytes, *, timeout_s: float = L.MAX_PROBE_DURATION_S - 5.0) -> bytes:\n"
    '    """add. 111 DERIVED COPY (change 2 of 2): the pinned script (digest already checked by PinnedProbe)\n'
    "    is NOT executed. Returns the synthetic idle card in the script's output format, with the LEASES\n"
    '    section listed from the scratch registry like `ls -1A`; parse() reads it unchanged."""\n'
    "    import os\n"
    "    if not os.path.isdir(_SCRATCH_REGISTRY):\n"
    '        _refuse("scratch registry missing")\n'
    "    names = sorted(os.listdir(_SCRATCH_REGISTRY))\n"
    '    lines = ["BEGIN_GPUS", f"{_SYN_INDEX}, {_SYN_UUID}, {_SYN_BUS}, 0, 0", "END_GPUS",\n'
    '             "BEGIN_APPS", "END_APPS",\n'
    '             "BEGIN_PIDS", "", "==============NVSMI LOG==============", "",\n'
    '             "Attached GPUs                             : 1", f"GPU {_SYN_BUS}",\n'
    '             "    Processes                             : None", "", "END_PIDS",\n'
    '             "BEGIN_LEASES", *names, "END_LEASES", "END_PROBE"]\n'
    '    return ("\\n".join(lines) + "\\n").encode("ascii")\n'
)
der2 = "".join(l2[:30]) + INV + "".join(l2[36:158]) + RUN

(W / "b4f_lane_launch.derived.py").write_text(der1)
(W / "b4f_busy.derived.py").write_text(der2)
(W / "orig_b4f_lane_launch.py").write_text(orig1)
(W / "orig_b4f_busy.py").write_text(orig2)


def fdiff(*args):
    r = subprocess.run(["diff", *args], capture_output=True)
    assert r.returncode == 1 and r.stdout, (args, r.returncode, r.stderr)
    return r.stdout


d1 = fdiff("-u", str(W / "orig_b4f_lane_launch.py"), str(W / "b4f_lane_launch.derived.py"))
d2 = fdiff("-u", str(W / "orig_b4f_busy.py"), str(W / "b4f_busy.derived.py"))
(W / "derived.diff.local").write_bytes(d1 + d2)
# expected diffs: plain `diff` per file, as cpu.sh produces on Ada
e1 = fdiff(str(W / "orig_b4f_lane_launch.py"), str(W / "b4f_lane_launch.derived.py"))
e2 = fdiff(str(W / "orig_b4f_busy.py"), str(W / "b4f_busy.derived.py"))
(W / "expected1.diff").write_bytes(e1)
(W / "expected2.diff").write_bytes(e2)

man = (R172 / "bundle" / "code.manifest").read_text().splitlines()
assert sha((R172 / "bundle" / "code.manifest").read_bytes()) == \
    json.loads((R172 / "bundle" / "code.json").read_text())["manifest_sha256"]
dman, hit = [], set()
for line in man:
    h, p = line.split("  ", 1)
    if p == "r1/c3/b4f_lane_launch.py":
        assert h == sha(orig1.encode()); h = sha(der1.encode()); hit.add(p)
    if p == "r1/c3/b4f_busy.py":
        assert h == sha(orig2.encode()); h = sha(der2.encode()); hit.add(p)
    dman.append(f"{h}  {p}\n")
assert len(hit) == 2
(W / "derived.manifest").write_text("".join(dman))

files = {"code.tgz": (R172 / "bundle" / "code.tgz").read_bytes(),
         "code.manifest": (R172 / "bundle" / "code.manifest").read_bytes(),
         "derived.manifest": (W / "derived.manifest").read_bytes(),
         "b4f_lane_launch.derived.py": der1.encode(),
         "b4f_busy.derived.py": der2.encode(),
         "expected1.diff": e1, "expected2.diff": e2,
         "stub_torch_init.py": (R172 / "stub_torch" / "__init__.py").read_bytes(),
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
(W / "launch_cpu02.sh").write_text(launch)
print(json.dumps({"key": KEY, "payload_sha256": psha, "payload_bytes": len(payload),
                  "launch_sha256": sha(launch.encode()), "lane_launch_derived_sha256": sha(der1.encode()),
                  "busy_derived_sha256": sha(der2.encode()), "cpu_sh_sha256": sha(files["cpu.sh"]),
                  "derived_manifest_sha256": sha(files["derived.manifest"]),
                  "manifest": manifest.decode()}, indent=1))
