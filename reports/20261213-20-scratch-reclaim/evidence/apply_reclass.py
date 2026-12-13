#!/usr/bin/env python3
"""Apply the clearance's Reclassify column to the 296-row inventory (read-only inputs)."""
import csv

CLEARANCE = "SCRATCH_CLEARANCE.md"
V1 = "inventory-classified-v1.tsv"

reclass = {}
for line in open(CLEARANCE, encoding="utf-8"):
    if not line.startswith("| "):
        continue
    fields = [x.strip() for x in line.rstrip("\n").split("|")]
    if len(fields) < 8 or not fields[1].isdigit():
        continue
    host, path, decision, new = fields[2], fields[3].strip("`"), fields[5], fields[6]
    if new and new not in ("—", "-", ""):
        reclass[(host, path)] = (decision.strip("*"), new)

rows = list(csv.DictReader(open(V1, encoding="utf-8"), delimiter="\t"))
missing = [k for k in reclass if k not in {(r["host"], r["path"]) for r in rows}]
if missing:
    raise SystemExit(f"unmatched clearance rows: {missing}")

with open("inventory-classified-v2.tsv", "w", newline="", encoding="utf-8") as fh:
    writer = csv.DictWriter(fh, fieldnames=rows[0].keys(), delimiter="\t")
    writer.writeheader()
    for row in rows:
        key = (row["host"], row["path"])
        if key in reclass:
            row = dict(row, **{"class": reclass[key][1]})
        writer.writerow(row)

with open("reclassification-30.tsv", "w", newline="", encoding="utf-8") as fh:
    fh.write("host\tpath\tdecision\told_class\tnew_class\n")
    for key, (decision, new) in reclass.items():
        old = next(r["class"] for r in rows if (r["host"], r["path"]) == key)
        fh.write(f"{key[0]}\t{key[1]}\t{decision}\t{old}\t{new}\n")

print(f"{len(reclass)} rows reclassified")
