#!/usr/bin/env python3
"""Card -52 B: seed-only evidence over card -48 runs (no metric is printed or stored)."""
from __future__ import annotations
import json, re, sys, time
from pathlib import Path

HOST = sys.argv[1]
BASE = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("/var/tmp")
PAT = re.compile(r"(terminal.*\.json$|.*ledger.*\.jsonl?$|.*event.*\.jsonl?$|audit[_-]?plan.*\.json$|audit_records\.json$|run_receipts\.jsonl$|.*receipt.*\.json$|.*cache.*\.jsonl?$|audit_fits_state\.json$|intent.*\.json$)", re.I)
RANGES = [(11000001, 11000056), (11100001, 11100427), (11200001, 11204830)]

def seeds_from(obj, out):
    if isinstance(obj, dict):
        for k, v in obj.items():
            kl = str(k).lower()
            if "seed" in kl:
                vals = v if isinstance(v, list) else [v]
                for x in vals:
                    if isinstance(x, bool) : continue
                    if isinstance(x, int): out.append((kl, x))
                    elif isinstance(x, float) and x.is_integer(): out.append((kl, int(x)))
                    elif isinstance(x, str) and re.fullmatch(r"-?\d+", x): out.append((kl, int(x)))
            else:
                seeds_from(v, out)
    elif isinstance(obj, list):
        for v in obj: seeds_from(v, out)

def scan_dir(run: Path):
    files=[]; seeds=[]
    prune={"src","deploy","clientdeps",".git","__pycache__","models"}
    import os
    for dirpath, dirnames, filenames in os.walk(run, onerror=lambda e: None):
        dirnames[:] = sorted(d for d in dirnames if d not in prune and not d.startswith("data_cache"))
        for fn in sorted(filenames):
            p = Path(dirpath) / fn
            if not PAT.search(fn): continue
            files.append(str(p.relative_to(run)))
            try: txt=p.read_text(errors="replace")
            except OSError: continue
            objs=[]
            if p.suffix == ".jsonl":
                for line in txt.splitlines():
                    if line.strip():
                        try: objs.append(json.loads(line))
                        except Exception: pass
            else:
                try: objs=[json.loads(txt)]
                except Exception: pass
            for o in objs: seeds_from(o, seeds)
    start=[v for k,v in seeds if "start" in k]
    audit=[v for k,v in seeds if "audit" in k]
    allv=[v for k,v in seeds]
    def mm(xs): return [min(xs), max(xs)] if xs else [None, None]
    ranges=[sum(1 for v in allv if lo <= v <= hi) for lo,hi in RANGES]
    roster = "absent"
    for rp in [run/"result.json", run/"root/result.json"]:
        if rp.is_file():
            try:
                d=json.loads(rp.read_text())
                ck=(d.get("checks") or {}).get("test_roster_no_real_seed")
                if isinstance(ck,dict): roster=bool(ck.get("ok"))
                elif ck is not None: roster=bool(ck)
            except Exception: roster="unreadable"
            break
    return {"host":HOST,"run":str(run),"seed_entries":len(allv),
            "start_min_max":mm(start),"audit_min_max":mm(audit),
            "in_11_000_001_11_000_056":ranges[0],
            "in_11_100_001_11_100_427":ranges[1],
            "in_11_200_001_11_204_830":ranges[2],
            "test_roster_no_real_seed":roster,
            "files_scanned":len(files)}

def main():
    roots=sorted([p for g in ("pbc-20261217-48*","pbc-20261217-52*") for p in BASE.glob(g) if p.is_dir()])
    rows=[]
    for r in roots:
        # skip pure bundle/deploy copies without run records
        rows.append(scan_dir(r))
    out={"host":HOST,"base":str(BASE),"runs":rows}
    print(json.dumps(out,indent=1,sort_keys=True))
if __name__=="__main__": main()
