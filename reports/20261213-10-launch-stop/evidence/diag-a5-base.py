import json, hashlib, yaml
from pathlib import Path
R=Path("/home/dowling/r1_tracks/d3c_smoke_20261213a"); P=R/"launch-r2/paper"
runtime=json.loads((R/"runtime/runtime.json").read_text())
spec_launch=json.loads((R/"runtime/launch.json").read_text())
from r1.c3 import d3c_smoke as S
from r1.c3 import d3c_runner as Rr
from r1.c3.d3 import learned
spec=Rr.LaunchSpec.from_launch(spec_launch)
entry=learned._record(Path(runtime["arms_record_path"]), spec.pins["arms_frozen_record"])["A5"]
p4=json.loads(learned._file(Path(runtime["a5_artifacts"]),entry["p4_arm_pin"]).read_bytes())
host=json.loads(Path(runtime["a5_host_config"]).read_text())
selected=host["bases"][p4["arm"]]
registry=yaml.safe_load((P/"r1/c3/train/registry.yaml").read_text())["models"]
matches=[(k,v) for k,v in registry.items() if (v["repo"],v["revision"])==(selected["base_repo"],selected["base_revision"])]
key,item=matches[0]
base_pins={n:pin["sha256"] for n,pin in item["files"].items()}
staged={n[len(key)+1:]:d for n,d in p4["staged_weights_sha256"].items() if n.startswith(key+"/")}
base=Path(runtime["a5_base"])
actual={p.name for p in base.iterdir()}
print("p4_arm",p4["arm"],"registry_key",key)
print("expected_count",len(base_pins),"actual_count",len(actual))
print("extra_actual",sorted(actual-set(base_pins)))
print("missing_actual",sorted(set(base_pins)-actual))
print("base_pins_eq_staged",base_pins==staged)
print("staged_count",len(staged),"staged_extra_vs_base",sorted(set(staged)-set(base_pins)))
mism=[]
for n,h in base_pins.items():
    f=base/n
    if not f.is_file(): mism.append((n,"missing")); continue
    a=hashlib.sha256(f.read_bytes()).hexdigest()
    if a!=h: mism.append((n,"hash"))
print("hash_or_missing_mismatches",mism)
