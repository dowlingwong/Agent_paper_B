"""Read-only: decompressed-content SHA-256 of local climate/sonar cache files vs the 27 Nov rebuild manifest."""
import gzip
import hashlib
import json
import subprocess
from pathlib import Path

REPO = "/Users/wongdowling/Documents/agent_paper_B-workers/compute"
LOCAL = Path("/Users/wongdowling/Documents/autoresearch_harness/nodes")
man = json.loads(subprocess.run(["git", "-C", REPO, "show", "origin/main:docs/r1/reports/screen_cache_rebuild_20261127/captures/cache_MANIFEST.json"], capture_output=True, check=True).stdout)
out = {}
for node in ("openml_climate", "openml_sonar"):
    cache = LOCAL / node / "data_cache"
    for rel, rec in man["nodes"][node]["files"].items():
        raw = (cache / rel).read_bytes()
        out[f"{node}/{rel}"] = {"file_equal": hashlib.sha256(raw).hexdigest() == rec["sha256"],
                                "content_equal": hashlib.sha256(gzip.decompress(raw)).hexdigest() == rec["content_sha256"],
                                "gzip_mtime_local": int.from_bytes(raw[4:8], "little")}
print(json.dumps(out, indent=1))
