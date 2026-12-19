import json, os, sys, time
from pathlib import Path
from urllib.parse import urlparse
root = Path(sys.argv[1]).resolve()
src = root / "src"
harness = root / "harness"
pydeps = root / "pydeps"
for p in (str(pydeps), str(src), str(harness / "src")):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ["AR_HARNESS_ROOT"] = str(harness)
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
pins = json.loads((root / "pins-full.json").read_text())
url = pins["a4_pins"]["sidecar"]["url"]
port = urlparse(url).port
if not port:
    raise SystemExit("STOP: sidecar url lacks a port")
from r1.c3 import d3c_sidecar as C
dep = C.bind_d3c_a5(
    record_path=src / "docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md",
    record_sha256="4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178",
    artifacts=root / "artefacts",
    base=root / "qwen3.5-4b-base",
    host_config=src / "r1/scripts/configs/trackp_ada_v1.json",
    manifest_path=src / "docs/r1/proposals/d3c_sidecar_20261211/DEPLOYMENT_PINS.json",
)
assert dep.digest == pins["a4_pins"]["sidecar"]["expected_digest"]
if len(sys.argv)>2 and sys.argv[2]=="check":
    print(dep.digest,port,flush=True)
    sys.exit(0)
sidecar = C.serve(dep)
started = sidecar.start("127.0.0.1", port)
print(json.dumps({"url": started, "pid": os.getpid(), "digest": sidecar.digest,
                  "version": sidecar.version}, sort_keys=True), flush=True)
while True:
    time.sleep(3600)
