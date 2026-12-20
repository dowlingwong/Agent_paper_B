"""add. 88 item 3: freeze and scan a fresh 4 + 40 qualification/rehearsal block, exactly as scan44 does.

Rule (declared before the scan): starts 11,310,001-11,310,004; audits 11,410,001-11,410,040, ten per start in
start order (the production layout START_BASE/AUDIT_BASE shifted by +10,000, clear of the frozen production
blocks 11,300,001-11,300,364 and 11,400,001-11,403,640). One scan; no switch after a failure.

usage: python3 -I -B fresh44.py RESEARCH_ROOT
CPU only; reads the research checkout; writes nothing but stdout.
"""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

root = Path(sys.argv[1])
sys.path.insert(0, str(root))
sys.dont_write_bytecode = True

from r1.c3 import a4_seed_roster as RS  # noqa: E402
from r1.c3 import b4f_contracts as C  # noqa: E402
from r1.c3 import b4f_roster as R  # noqa: E402
from r1.c3 import d3_analysis as D3  # noqa: E402

starts = list(range(11_310_001, 11_310_005))
audits = list(range(11_410_001, 11_410_041))
pairing = {str(s): audits[10 * i:10 * (i + 1)] for i, s in enumerate(starts)}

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

d3_audits = set()
for inst in D3.INSTANCE_SEEDS:
    d3_audits.update(int(a) for a in D3.audit_seeds(inst))
d3_instance_hits = sorted(set(starts + audits) & {int(s) for s in D3.INSTANCE_SEEDS})
d3_audit_hits = sorted(set(starts + audits) & d3_audits)

try:
    chk = R.collision_check(starts, audits)
    rerun = {"verdict": chk["verdict"], "registries_checked": chk["registries_checked"],
             "a4_forbidden_blocks_checked": chk["a4_forbidden_blocks_checked"]}
except R.RosterError as exc:
    rerun = {"verdict": "FAIL", "error": str(exc)}

prod_starts = set(range(R.FROZEN_START_BLOCK[0], R.FROZEN_START_BLOCK[1] + 1))
prod_audits = set(range(R.FROZEN_AUDIT_BLOCK[0], R.FROZEN_AUDIT_BLOCK[1] + 1))
block = {"starts": starts, "audits": audits, "pairing": pairing}
block_sha = hashlib.sha256(json.dumps(block, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
out = {
    "schema": "b4f_fresh_qualification_block_scan/v1",
    "rule": "starts 11310001-11310004; audits 11410001-11410040, ten per start in start order",
    "block": block,
    "block_sha256": block_sha,
    "registry_entries_now": len(entries),
    "registry_inventory_now": {k: v for k, v in C.registry_inventory().items() if k != "names"},
    "registry_count_bound": C.PUBLISHED_REGISTRY_COUNT,
    "registry_inventory_sha256_bound": C.PUBLISHED_REGISTRY_INVENTORY_SHA256,
    "matches": len(hits),
    "by_registry": dict(Counter(f'{h["block"]}:{h["registry"]}' for h in hits)),
    "hits": hits,
    "a4_block_hits": a4_hits,
    "d3_instance_seed_hits": d3_instance_hits,
    "d3_audit_seed_hits": d3_audit_hits,
    "overlap_with_production_blocks": sorted(set(starts + audits) & (prod_starts | prod_audits)),
    "collision_check": rerun,
    "verdict": "PASS" if (not hits and not a4_hits and not d3_instance_hits and not d3_audit_hits
                          and rerun["verdict"] == "PASS"
                          and not (set(starts + audits) & (prod_starts | prod_audits))) else "FAIL",
}
print(json.dumps(out, indent=1, sort_keys=True))
