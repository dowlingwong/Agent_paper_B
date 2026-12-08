import collections, glob, hashlib, json, sys
seal = {}
for line in open(sys.argv[1]).read().splitlines():
    sha, path = line.split(None, 1); seal[path] = sha
out = {}
for arm in ("kev-4b", "kev-0.8b", "qwen3.5-4b-base", "qwen3.5-0.8b-base"):
    classes, rows = collections.defaultdict(list), {}
    skipped_unsealed = 0
    missing_step0 = []
    for p in sorted(glob.glob(f"out/trackp-p4-p2-a5-20261206-a/full/*/{arm}-lr*-s*/attempt-0*/stage_s/metrics.jsonl")):
        if p not in seal:
            skipped_unsealed += 1
            continue                      # unsealed / STOP-era trees are skipped
        raw = open(p, "rb").read()
        assert hashlib.sha256(raw).hexdigest() == seal[p], p
        ev = [d for d in map(json.loads, raw.decode().splitlines()) if d.get("kind") == "eval" and d.get("step") == 0]
        if not ev:
            missing_step0.append(p)
            continue
        r = ev[0]
        key = tuple(sorted((k, repr(v)) for k, v in r.items() if k.startswith("val_") and k != "val_rps_skill"))
        classes[key].append(p.split("/")[3] + "/" + p.split("/")[4] + "/" + p.split("/")[5]); rows[p] = r
    if not rows:
        out[arm] = {"n_cells": 0, "n_distinct_step0": 0, "classes": [], "max_minus_min": {},
                    "skipped_unsealed": skipped_unsealed, "missing_step0": missing_step0}
        continue
    fields = [k for k in next(iter(rows.values())) if k.startswith("val_") and isinstance(next(iter(rows.values()))[k], float) and k != "val_rps_skill"]
    spread = {k: max(r[k] for r in rows.values()) - min(r[k] for r in rows.values()) for k in fields}
    out[arm] = {"n_cells": len(rows), "n_distinct_step0": len(classes),
                "classes": sorted(classes.values(), key=len, reverse=True), "max_minus_min": spread,
                "skipped_unsealed": skipped_unsealed, "missing_step0": missing_step0}
print(json.dumps(out, indent=1))
