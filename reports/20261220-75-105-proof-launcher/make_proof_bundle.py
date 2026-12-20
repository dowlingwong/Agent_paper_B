"""Build the allowlisted proof code archive for one pinned revision (owner canon f9c235462).

Entry points: the proof chain's tools + the hold package. The archive holds exactly the static r1.*
import closure of those entry points (AST walk at COMMIT), r1/c3/b4f_busy_probe.sh, and the package
__init__ files. No Git metadata, outputs, caches or credentials. Deterministic tar (mtime 0, mode 0644,
sorted). Prints the archive sha256, the manifest and any non-stdlib top-level import seen.
usage: make_proof_bundle.py COMMIT OUTDIR
"""
import ast, hashlib, io, json, subprocess, sys, tarfile
from pathlib import Path

REPO = "/Users/wongdowling/Documents/agent_paper_B-workers/compute"
COMMIT, OUT = sys.argv[1], Path(sys.argv[2])
ENTRY = ["tools/b4f_job_wrapper.py", "tools/b4f_lane_settle.py", "tools/b4f_lane_services_stop.py",
         "tools/b4f_containment_watchdog.py", "tools/b4f_injob_sentinel.py", "tools/b4f_proof_launch.py",
         "tools/b4f_proof_hold/b4f_proof_hold/__init__.py", "tools/b4f_proof_hold/b4f_proof_hold/__main__.py"]
EXTRA = ["r1/c3/b4f_busy_probe.sh"]


def show(path):
    return subprocess.run(["git", "-C", REPO, "show", f"{COMMIT}:{path}"], capture_output=True, check=True).stdout


def exists(path):
    return subprocess.run(["git", "-C", REPO, "cat-file", "-e", f"{COMMIT}:{path}"], capture_output=True).returncode == 0


def mod_path(mod):
    base = mod.replace(".", "/")
    for cand in (base + ".py", base + "/__init__.py"):
        if exists(cand):
            return cand
    return None


stdlib = set(sys.stdlib_module_names)
seen, todo, third = set(), list(ENTRY), set()
while todo:
    p = todo.pop()
    if p in seen:
        continue
    seen.add(p)
    tree = ast.parse(show(p))
    mods = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            mods += [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            mods.append(node.module)
            mods += [f"{node.module}.{a.name}" for a in node.names]
    for m in mods:
        top = m.split(".")[0]
        if top == "r1":
            for i in range(1, len(m.split(".")) + 1):
                mp = mod_path(".".join(m.split(".")[:i]))
                if mp and mp not in seen:
                    todo.append(mp)
        elif top not in stdlib and top not in ("b4f_proof_hold", "torch", "__future__"):
            third.add(f"{top} <- {p}")
files = sorted(seen | set(EXTRA))
buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode="w:gz", format=tarfile.PAX_FORMAT) as tf:
    for f in files:
        data = show(f)
        ti = tarfile.TarInfo(f)
        ti.size, ti.mode, ti.mtime = len(data), 0o755 if f.endswith(".sh") else 0o644, 0
        tf.addfile(ti, io.BytesIO(data))
arc = buf.getvalue()
OUT.mkdir(parents=True, exist_ok=True)
manifest = "".join(f"{hashlib.sha256(show(f)).hexdigest()}  {f}\n" for f in files)
(OUT / "code.tgz").write_bytes(arc)
(OUT / "code.manifest").write_text(manifest)
meta = {"commit": COMMIT, "archive_sha256": hashlib.sha256(arc).hexdigest(), "bytes": len(arc),
        "files": len(files), "manifest_sha256": hashlib.sha256(manifest.encode()).hexdigest(),
        "third_party_imports": sorted(third)}
(OUT / "code.json").write_text(json.dumps(meta, indent=1, sort_keys=True))
print(json.dumps(meta, indent=1, sort_keys=True))
