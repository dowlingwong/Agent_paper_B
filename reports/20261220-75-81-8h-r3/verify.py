"""8h r3: recompute every code digest from git objects and the extract digests from this directory.

usage: python3 -B verify.py RESEARCH_GIT_DIR   (prints JSON; exit 1 on any mismatch with 8h-r3.json)
Reads git objects only. No network, no host contact.
"""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GIT = sys.argv[1] if len(sys.argv) > 1 else "."
TIP = "232e8b6f4120ab8c354eb37fffdbbae4701656c1"


def git(*args, text=False):
    return subprocess.run(["git", "-C", GIT, *args], capture_output=True, check=True, text=text).stdout


paths = sorted(p for p in git("ls-tree", "-r", "--name-only", TIP, "--", "r1/c3", "tools", text=True).split()
               if re.search(r"(^|/)b4f_[^/]*\.(py|sh)$", p))
code = {p: hashlib.sha256(git("show", f"{TIP}:{p}")).hexdigest() for p in paths}
limit_lines = {}
for p in ("r1/c3/b4f_proposals.py",):
    for i, line in enumerate(git("show", f"{TIP}:{p}").decode().splitlines(), 1):
        if re.search(r"\b(1024|1_024|128|LIMIT|CONFORMANCE_LIMIT)\b", line) and not line.lstrip().startswith("#"):
            limit_lines[f"{p}:{i}"] = line.strip()[:160]
doc = {"tip": TIP, "tree": git("rev-parse", f"{TIP}^{{tree}}", text=True).strip(), "code_sha256": code,
       "option_b_limit_lines": limit_lines,
       "extracts_sha256": {f.name: hashlib.sha256(f.read_bytes()).hexdigest()
                           for f in sorted(HERE.iterdir())
                           if f.is_file() and f.name not in ("8h-r3.json", "SHA256SUMS", "verify-out.json")}}
print(json.dumps(doc, indent=1, sort_keys=True))
bound = HERE / "8h-r3.json"
if bound.is_file():
    want = json.loads(bound.read_text())
    bad = [k for k, v in want.get("code_sha256", {}).items() if code.get(k) != v]
    bad += [k for k, v in want.get("extracts_sha256", {}).items() if doc["extracts_sha256"].get(k) != v]
    if want.get("tree") != doc["tree"]:
        bad.append("tree")
    print("MISMATCH " + ", ".join(bad) if bad else "OK all bound digests equal", file=sys.stderr)
    sys.exit(1 if bad else 0)
