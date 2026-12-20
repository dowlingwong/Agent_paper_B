"""Read-only: gzip header of the local (manifest byte-equal) climate/sonar ARFF files, for the STOP report."""
import gzip
import hashlib
import json
from pathlib import Path

LOCAL = Path("/Users/wongdowling/Documents/autoresearch_harness/nodes")
W = Path("/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-add81")
v = json.loads((W / "verify_ada.json").read_text())
out = {}
for node, rel in (("openml_climate", "openml/openml.org/data/v1/download/1586232/climate-model-simulation-crashes.arff.gz"),
                  ("openml_sonar", "openml/openml.org/data/v1/download/40/sonar.arff.gz")):
    raw = (LOCAL / node / "data_cache" / rel).read_bytes()
    ada = v["files"][f"nodes/{node}/data_cache/{rel}"]
    flg = raw[3]
    name = None
    if flg & 0x08:
        end = raw.index(b"\0", 10)
        name = raw[10:end].decode("latin-1")
    out[node] = {"local_sha256": hashlib.sha256(raw).hexdigest(), "local_bytes": len(raw),
                 "local_flags": flg, "local_mtime": int.from_bytes(raw[4:8], "little"), "local_xfl": raw[8],
                 "local_os": raw[9], "local_fname": name,
                 "local_content_sha256": hashlib.sha256(gzip.decompress(raw)).hexdigest(),
                 "ada_sha256": ada["sha256"], "ada_bytes": ada["bytes"], "ada_mtime": ada["gzip_mtime"],
                 "manifest_sha256": ada["manifest_sha256"], "content_equal_ada": ada["content_equal"]}
print(json.dumps(out, indent=1))
