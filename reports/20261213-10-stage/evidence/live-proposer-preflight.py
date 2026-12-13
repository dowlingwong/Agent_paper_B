import hashlib, json, sys
from pathlib import Path
PAPER = Path("/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-r2/paper")
RT = Path("/home/dowling/r1_tracks/d3c_smoke_20261213a/runtime")
sys.path.insert(0, str(PAPER))
from r1.c3 import d3c_smoke as S
from r1.c3 import d3c_runner as R
launch_raw = (RT / "launch.json").read_bytes()
spec = R.LaunchSpec.from_launch(json.loads(launch_raw))
runtime = json.loads((RT / "runtime.json").read_bytes())
assert spec.notes["smoke_runtime_sha256"] == hashlib.sha256((RT / "runtime.json").read_bytes()).hexdigest()
result = S._validate_live_proposer(runtime, spec)
print("PASS _validate_live_proposer")
print(json.dumps(result, indent=1, sort_keys=True))
