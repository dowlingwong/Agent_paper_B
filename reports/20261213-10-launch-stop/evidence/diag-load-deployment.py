import json
from pathlib import Path
from r1.c3 import d3c_smoke as S
from r1.c3 import d3c_runner as R
R0=Path("/home/dowling/r1_tracks/d3c_smoke_20261213a")
spec=R.LaunchSpec.from_launch(json.loads((R0/"runtime/launch.json").read_text()))
runtime=json.loads((R0/"runtime/runtime.json").read_text())
dep,extra=S.load_deployment(spec,runtime)
print("PASS load_deployment with trackp-gpu")
print("digest",dep.digest)
print("version",getattr(dep,"version",None))
print("a3_loaded",bool(getattr(dep,"a3",None)))
