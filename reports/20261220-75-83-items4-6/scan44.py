"""add. 83 item 4: reproduce the 8g/8h r2 qualification seed scan at the research tip and list the exact
registry multiset each seed hits. CPU only; reads the research checkout; writes nothing but stdout.

usage: python3 -I -B scan44.py RESEARCH_ROOT EXPOSURE_JSON
"""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

root, exposure_path = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(root))
sys.dont_write_bytecode = True

from r1.c3 import a4_seed_roster as RS  # noqa: E402
from r1.c3 import b4f_contracts as C  # noqa: E402
from r1.c3 import b4f_roster as R  # noqa: E402
from r1.c3 import d3_analysis as D3  # noqa: E402

exposure_raw = exposure_path.read_bytes()
exposure = json.loads(exposure_raw)
inherited = exposure["published_registry_collisions"]
starts = sorted({c["seed"] for c in inherited if c["block"] == "starts"})
audits = sorted({c["seed"] for c in inherited if c["block"] == "audits"})

entries = RS._registry_entries()
hits = []
for block, seeds in (("starts", starts), ("audits", audits)):
    for seed in seeds:
        for e in entries:
            if RS._seed_hits(seed, e):
                hits.append({"block": block, "seed": seed, "registry": e["name"], "kind": e["kind"],
                             "summary": e["summary"]})
forbidden = R._a4_forbidden_blocks()
a4_hits = [{"block": b, "seed": s, "registry": n} for b, seeds in (("starts", starts), ("audits", audits))
           for s in seeds for n, (lo, hi) in forbidden.items() if lo <= s <= hi]

# D.3 lineage of each audit seed: which declared D.3 instance seed generated it
audit_parent = {}
for inst in sorted(D3.INSTANCE_SEEDS):
    for a in D3.audit_seeds(inst):
        audit_parent.setdefault(int(a), []).append(int(inst))

try:
    R.collision_check(starts, audits)
    rerun = {"verdict": "PASS"}
except R.RosterError as exc:
    rerun = {"verdict": "FAIL", "error": str(exc)}

prod = exposure["production_reserved"]
prod_starts = list(range(prod["start_block"][0], prod["start_block"][1] + 1))
prod_audits = list(range(prod["audit_block"][0], prod["audit_block"][1] + 1))
try:
    prod_check = R.collision_check(prod_starts, prod_audits)
    production_rerun = {"verdict": prod_check["verdict"], "registries_checked": prod_check["registries_checked"],
                        "starts": prod_check["starts"], "audits": prod_check["audits"],
                        "a4_forbidden_blocks_checked": prod_check["a4_forbidden_blocks_checked"]}
except R.RosterError as exc:
    production_rerun = {"verdict": "FAIL", "error": str(exc)}
qual = set(starts) | set(audits)
production_rerun["overlap_with_qualification_seeds"] = sorted(qual & (set(prod_starts) | set(prod_audits)))

inherited_multiset = Counter((c["block"], c["seed"], c["registry"]) for c in inherited)
now_multiset = Counter((h["block"], h["seed"], h["registry"]) for h in hits)
out = {
    "schema": "b4f_item4_seed_scan/v1",
    "exposure_json_sha256": hashlib.sha256(exposure_raw).hexdigest(),
    "registry_entries_now": len(entries),
    "registry_inventory_now": {k: v for k, v in C.registry_inventory().items() if k != "names"},
    "registry_count_bound": C.PUBLISHED_REGISTRY_COUNT,
    "registry_inventory_sha256_bound": C.PUBLISHED_REGISTRY_INVENTORY_SHA256,
    "starts": starts,
    "audits": audits,
    "unique_seeds": len(starts) + len(audits),
    "matches_now": len(hits),
    "matches_inherited": len(inherited),
    "multiset_equal_to_inherited": inherited_multiset == now_multiset,
    "by_registry_now": dict(Counter(f'{h["block"]}:{h["registry"]}' for h in hits)),
    "a4_block_hits": a4_hits,
    "production_reserved": exposure["production_reserved"],
    "rerun_collision_check": rerun,
    "production_blocks_rerun": production_rerun,
    "d3_instance_seeds": sorted(int(s) for s in D3.INSTANCE_SEEDS),
    "starts_are_d3_instance_seeds": [s for s in starts if s in set(D3.INSTANCE_SEEDS)],
    "audit_seed_d3_parent": {str(a): audit_parent.get(a, []) for a in audits},
    "hits": hits,
}
print(json.dumps(out, indent=1, sort_keys=True))
