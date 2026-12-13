import hashlib, json, os, sys, tempfile
from pathlib import Path
RT = Path("/home/dowling/r1_tracks/d3c_smoke_20261213a/runtime")
RUNTIME, LAUNCH = RT / "runtime.json", RT / "launch.json"
ATTEST, IDENT = RT / "proposer_attestation.json", RT / "proposer_identity.json"
EXPECTED_RUNTIME = "b14450376dfab6f6e1439240f0889993a3182eca815ed68e36b6d5aff1ee149a"
BASE = "http://100.106.74.50:8096/v1"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(path, value, indent):
    with tempfile.NamedTemporaryFile("w", dir=Path(path).parent, delete=False) as s:
        json.dump(value, s, indent=indent, sort_keys=True); s.write("\n"); s.flush(); os.fsync(s.fileno()); tmp = Path(s.name)
    os.replace(tmp, path); os.chmod(path, 0o644)
if sha(RUNTIME) != EXPECTED_RUNTIME: sys.exit("STOP: runtime changed")
r = json.loads(RUNTIME.read_text()); att = json.loads(ATTEST.read_text()); ident = json.loads(IDENT.read_text())
assert att["schema"] == "d3c_proposer_attestation/v1" and att["host"] == "TASL-7"
assert att["base_url"] == ident["base_url"] == BASE, (att["base_url"], ident["base_url"])
assert att["lease_held"] is True and att["pid"] > 0
r["proposer"]["base_url"] = BASE
r["proposer_attestation_sha256"] = sha(ATTEST)
r["proposer_identity_sha256"] = sha(IDENT)
write(RUNTIME, r, 2)
runtime_sha = sha(RUNTIME)
l = json.loads(LAUNCH.read_text())
assert l["notes"]["smoke_runtime_sha256"] == EXPECTED_RUNTIME
l["notes"]["smoke_runtime_sha256"] = runtime_sha
write(LAUNCH, l, 1)
print("ATTESTATION_SHA256", r["proposer_attestation_sha256"])
print("IDENTITY_SHA256", r["proposer_identity_sha256"])
print("BASE_URL", r["proposer"]["base_url"])
print("RUNTIME_SHA256", runtime_sha)
print("LAUNCH_SHA256", sha(LAUNCH))
