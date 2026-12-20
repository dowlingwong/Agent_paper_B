"""Read-only: collect every published OpenML cache tree digest (E1, D.3b preflight, D.3a preflight, §4A pins)
and compare with the E1 post-run record. Reads git objects only (no host contact)."""
import hashlib
import json
import subprocess
import sys

REPO = "/Users/wongdowling/Documents/agent_paper_B-workers/compute"
E1 = {"openml_breast_w": "88f68825a3d93e4724b453346c6bc7c360e9e7594658a13b3761589ec359f487",
      "openml_climate": "73c5af1187710d75c717db532b74c287238d97c91d603351c2d865608c6b1f5d",
      "openml_credit_approval": "05cf63a22a3c4e3a391fac7eb78fe6a36ba6c5b9e9071bee1e05760aef97dcb3",
      "openml_ionosphere": "1079cb09c620388b48062855a8849337cd132fcd8cf1c31c4cece6a578cb0c4e",
      "openml_sonar": "ccca8605802002e6df8fef3080a6169c32a91ad8b4c401ad0cf173f16137020c",
      "openml_wdbc": "075915dc1fa10dc7a3f736a5d297765dd057e767becb38ee59b97bace868ebf3"}


def show(spec):
    return subprocess.run(["git", "-C", REPO, "show", spec], capture_output=True, check=True).stdout


def find(obj, path=""):
    """Yield (path, mapping) for every dict whose keys are OpenML node names with 64-hex values."""
    if isinstance(obj, dict):
        keys = [k for k in obj if isinstance(k, str) and k.startswith("openml_")]
        if keys and all(isinstance(obj[k], str) and len(obj[k]) == 64 for k in keys):
            yield path, {k: obj[k] for k in keys}
        for k, v in obj.items():
            yield from find(v, f"{path}/{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from find(v, f"{path}[{i}]")


out = []
for spec in sys.argv[1:]:
    raw = show(spec)
    try:
        doc = json.loads(raw)
    except ValueError:
        out.append({"source": spec, "error": "not JSON"})
        continue
    for path, m in find(doc):
        out.append({"source": spec, "source_sha256": hashlib.sha256(raw).hexdigest(), "json_path": path,
                    "nodes": sorted(m), "equal_to_e1": {k: m[k] == E1.get(k) for k in m}})
print(json.dumps(out, indent=1))
