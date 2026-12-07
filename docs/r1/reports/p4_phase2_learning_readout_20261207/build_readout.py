#!/usr/bin/env python3
"""Build the sanitized P.4 phase-2 learning-curve readout from exported cell JSONs.

Input layout (created by stage_cells_20261207.sh):
  CELLS/<variant>/<arm>-lr<lr>-s<seed>-n<rows>/attempt-01/complete.json
  CELLS/<variant>/<arm>-lr<lr>-s<seed>-n<rows>/attempt-01/suites.json

Only aggregate dev scores and metadata are read.  No proposal-level value, no label
body and no evaluation value is opened.  Writes LEARNING_READOUT.json and .md.
"""
import argparse, hashlib, json, math, os, re, sys
from collections import defaultdict

ARMS = ["kev-0.8b", "kev-4b", "qwen3.5-0.8b-base", "qwen3.5-4b-base"]
VARIANTS = ["pooled", "sweep2_only"]
ROWS = [250, 500, 1000]
FULL_ROWS = {"pooled": 1904, "sweep2_only": 1311}
CELL = re.compile(r"^(?P<arm>.+)-lr(?P<lr>[0-9.eE+-]+)-s(?P<seed>[0-9]+)-n(?P<rows>[0-9]+)$")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_full_selection(path):
    raw = open(path, "rb").read()
    d = json.loads(raw)
    scores = {v: {} for v in VARIANTS}
    for key, cand in d["candidates"].items():
        arm, variant = key.split("/")
        scores[variant][arm] = float(cand["score"])
    return {
        "source": "p4_phase2_exports_20261207/selection/full/selection.json",
        "selection_sha256": hashlib.sha256(raw).hexdigest(),
        "n_dev": 371,
        "rows": FULL_ROWS,
        "scores": scores,
        "note": ("Full-training point from the exported full-fold selection; not one of the "
                 "250/500/1,000-row learning cells. Same metric, rates, seeds and 371-row dev "
                 "roster."),
    }


def mean(xs):
    return sum(xs) / len(xs) if xs else None

def sd(xs):
    if len(xs) < 2:
        return None
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))

def load(cells_root):
    cells = {}
    for variant in sorted(os.listdir(cells_root)):
        vdir = os.path.join(cells_root, variant)
        if not os.path.isdir(vdir):
            continue
        for name in sorted(os.listdir(vdir)):
            m = CELL.match(name)
            if not m:
                continue
            adir = os.path.join(vdir, name, "attempt-01")
            cpath = os.path.join(adir, "complete.json")
            spath = os.path.join(adir, "suites.json")
            if not (os.path.isfile(cpath) and os.path.isfile(spath)):
                continue
            comp = json.load(open(cpath))
            suites = json.load(open(spath))
            prov = suites["provenance"]
            key = (variant, m.group("arm"), int(m.group("rows")), int(m.group("seed")))
            assert key not in cells, key
            assert prov["variant"] == variant and prov["arm"] == m.group("arm")
            assert prov["seed"] == int(m.group("seed"))
            assert int(m.group("rows")) == int(comp["learning_rows"])
            agg = suites["aggregate"]
            cells[key] = {
                "variant": variant,
                "arm": m.group("arm"),
                "lr": float(m.group("lr")),
                "seed": int(m.group("seed")),
                "rows": int(m.group("rows")),
                "rps_skill": float(agg["rps_skill"]),
                "n_train": int(agg["n_train"]),
                "n_dev": int(agg["n_dev"]),
                "missing": agg["missing"],
                "step_gpu_hours": float(comp["step_gpu_hours"]),
                "held_device_hours": float(comp["lease"]["held_device_hours"]),
                "best_tree_sha256": comp["best_tree_sha256"],
                "prediction_sha256": comp.get("prediction_sha256"),
                "launch": comp["launch"],
            }
    return cells

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cells_root")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--full-selection", help="optional exported selection/full/selection.json")
    ap.add_argument("--allow-missing", action="store_true")
    args = ap.parse_args()
    cells = load(args.cells_root)
    full = load_full_selection(args.full_selection) if args.full_selection else None
    expected = [(v, a, n, s) for v in VARIANTS for a in ARMS for n in ROWS for s in (0, 1, 2)]
    missing = [list(k) for k in expected if k not in cells]
    extra = [list(k) for k in cells if k not in set(expected)]
    if (missing or extra) and not args.allow_missing:
        print(json.dumps({"missing": missing, "extra": extra}, indent=1))
        sys.exit("cell set is not the declared 72")

    # per-cell table
    rows = [cells[k] for k in sorted(cells)]
    # point means / sd across seeds
    point = []
    for v in VARIANTS:
        for a in ARMS:
            for n in ROWS:
                xs = [cells[(v, a, n, s)]["rps_skill"] for s in (0, 1, 2) if (v, a, n, s) in cells]
                point.append({"variant": v, "arm": a, "rows": n, "n_seeds": len(xs),
                              "mean_rps_skill": mean(xs), "sd_rps_skill": sd(xs),
                              "min": min(xs) if xs else None, "max": max(xs) if xs else None})
    # paired rows effect within arm/variant (1000 - 250), by seed
    rows_effect = []
    for v in VARIANTS:
        for a in ARMS:
            diffs = []
            for s in (0, 1, 2):
                if (v, a, 1000, s) in cells and (v, a, 250, s) in cells:
                    diffs.append(cells[(v, a, 1000, s)]["rps_skill"] - cells[(v, a, 250, s)]["rps_skill"])
            rows_effect.append({"variant": v, "arm": a, "contrast": "n1000 - n250",
                                "per_seed": diffs, "mean": mean(diffs)})
    # paired arm effect at each point vs kev-4b (same seed)
    arm_effect = []
    for v in VARIANTS:
        for n in ROWS:
            for a in ARMS:
                if a == "kev-4b":
                    continue
                diffs = []
                for s in (0, 1, 2):
                    if (v, a, n, s) in cells and (v, "kev-4b", n, s) in cells:
                        diffs.append(cells[(v, a, n, s)]["rps_skill"] - cells[(v, "kev-4b", n, s)]["rps_skill"])
                arm_effect.append({"variant": v, "rows": n, "contrast": f"{a} - kev-4b",
                                   "per_seed": diffs, "mean": mean(diffs)})

    total_step = sum(c["step_gpu_hours"] for c in cells.values())
    total_held = sum(c["held_device_hours"] for c in cells.values())
    out = {
        "task": "compute/20261207-06",
        "record": "p4_phase2_learning_readout_20261207",
        "scope": "P.4 phase-2 learning curves: 4 arms x 2 variants x 3 points x 3 seeds",
        "sanitized": "aggregate dev rps_skill and counts only; no proposal-level, label or evaluation value",
        "cell_count": len(cells),
        "expected_cell_count": 72,
        "missing": missing,
        "extra": extra,
        "n_dev_values": sorted({c["n_dev"] for c in cells.values()}),
        "total_step_gpu_hours": total_step,
        "total_held_device_hours": total_held,
        "cells": rows,
        "point_means": point,
        "paired_rows_effect": rows_effect,
        "paired_arm_effect": arm_effect,
    }
    if full is not None:
        out["full_training"] = full
    os.makedirs(args.out_dir, exist_ok=True)
    with open(os.path.join(args.out_dir, "LEARNING_READOUT.json"), "w") as f:
        json.dump(out, f, indent=1, sort_keys=True)
        f.write("\n")

    def fmt(x):
        return "—" if x is None else f"{x:+.4f}"
    lines = []
    lines.append("# P.4 phase-2 learning curves — sanitized readout")
    lines.append("")
    lines.append(f"Cells: **{len(cells)}/72**. Dev roster n_dev: {out['n_dev_values']}. "
                 f"Cost: **{total_step:.4f} step GPU-h / {total_held:.4f} held device-h**.")
    lines.append("")
    lines.append("Aggregate dev `rps_skill` (positive = better than the task-mean reference) at "
                 "250 / 500 / 1,000 training rows; mean over seeds 0–2 (sd in parentheses).")
    if full is not None:
        lines.append("")
        lines.append("The `full` column is the full-fold selection `score` from "
                     f"`{full['source']}` ({full['selection_sha256'][:8]}…), not one of the 72 "
                     "learning cells; the full counts are 1,904 rows (`pooled`) and 1,311 "
                     "(`sweep2_only`).")
    lines.append("")
    for v in VARIANTS:
        lines.append(f"## {v}")
        lines.append("")
        if full is not None:
            lines.append("| arm | 250 | 500 | 1000 | full | n1000−n250 (paired) |")
            lines.append("|---|---:|---:|---:|---:|---:|")
        else:
            lines.append("| arm | 250 | 500 | 1000 | n1000−n250 (paired) |")
            lines.append("|---|---:|---:|---:|---:|")
        for a in ARMS:
            d = {p["rows"]: p for p in point if p["variant"] == v and p["arm"] == a}
            def celltxt(n):
                p = d.get(n)
                if not p or p["mean_rps_skill"] is None:
                    return "—"
                s = f"{p['mean_rps_skill']:+.3f}"
                if p["sd_rps_skill"] is not None:
                    s += f" ({p['sd_rps_skill']:.3f})"
                return s
            e = next(x for x in rows_effect if x["variant"] == v and x["arm"] == a)
            if full is not None:
                fv = full["scores"].get(v, {}).get(a)
                ftxt = "—" if fv is None else f"{fv:+.3f}"
                lines.append(f"| {a} | {celltxt(250)} | {celltxt(500)} | {celltxt(1000)} | "
                             f"{ftxt} | {fmt(e['mean'])} |")
            else:
                lines.append(f"| {a} | {celltxt(250)} | {celltxt(500)} | {celltxt(1000)} | {fmt(e['mean'])} |")
        lines.append("")
    lines.append("## Paired arm contrasts vs kev-4b (same seed and point)")
    lines.append("")
    lines.append("| variant | point | contrast | mean paired difference | per-seed |")
    lines.append("|---|---:|---|---:|---|")
    for e in arm_effect:
        ps = ", ".join(f"{x:+.4f}" for x in e["per_seed"]) or "—"
        lines.append(f"| {e['variant']} | {e['rows']} | {e['contrast']} | {fmt(e['mean'])} | {ps} |")
    lines.append("")
    lines.append("Small n (3 seeds per point); this is a development diagnostic, not a "
                 "confirmatory test. No interval or verdict is claimed.")
    with open(os.path.join(args.out_dir, "LEARNING_READOUT.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"OK cells={len(cells)} step={total_step:.4f} held={total_held:.4f}")

if __name__ == "__main__":
    main()
