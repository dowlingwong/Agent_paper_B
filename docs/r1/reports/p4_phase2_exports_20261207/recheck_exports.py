#!/usr/bin/env python3
"""Engineering self-recheck of the exported P.4 selection/calibration bytes.

Not an independent review: the coordinator routes that.  Recomputes primary_kev,
best_by_arm and every selected rate from the exported bytes, re-derives each
calibration binding and matches every selected data_sha256 to a build receipt.
"""
import hashlib
import json
import sys
from pathlib import Path

TIE = 1e-9
KEV = ("kev-0.8b", "kev-4b")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def choose(cands: dict) -> str:
    best = max(c["score"] for c in cands.values())
    tied = [n for n, c in cands.items() if best - c["score"] <= TIE]
    return min(tied, key=lambda n: (cands[n]["pool"] != "sweep2_only",
                                    cands[n].get("base_params", 0.0), n))


def fold_of(rel: str) -> str:
    head = rel.split("/")[0]
    if head in ("full",) or head.startswith(("node-", "suite-")):
        return head.replace("node-", "node:", 1).replace("suite-", "suite:", 1)
    raise ValueError(f"cannot derive fold from {rel}")


def main(root: Path, expected_sel: dict, expected_cal: dict) -> int:
    failures, notes = [], []
    selections = {}
    # ---- selections ---------------------------------------------------------
    sel_paths = sorted((root / "selection").rglob("selection.json"))
    if len(sel_paths) != 10:
        failures.append(f"selection count {len(sel_paths)} != 10")
    for path in sel_paths:
        rel = path.relative_to(root / "selection").as_posix()
        fold = fold_of(rel)
        d = json.loads(path.read_text())
        if d.get("fold") != fold:
            failures.append(f"{fold}: selection fold field {d.get('fold')!r}")
        got = sha(path)
        if expected_sel.get(fold) != got:
            failures.append(f"{fold}: selection sha {got} != published {expected_sel.get(fold)}")
        groups = {}
        for name, cand in d["candidates"].items():
            arm, pool = name.split("/")
            groups.setdefault(arm, {})[name] = cand
            if pool != cand.get("pool"):
                failures.append(f"{fold}/{name}: pool {cand.get('pool')!r} != suffix {pool}")
            means = {float(k): v for k, v in cand["mean_seed_scores"].items()}
            lr = min(means, key=lambda k: (-means[k], k))
            if abs(means[cand["lr"]] - max(means.values())) > 1e-12:
                failures.append(f"{fold}/{name}: score is not the maximum seed mean")
            if float(lr) != float(cand["lr"]):
                failures.append(f"{fold}/{name}: lr {cand['lr']} != argmax {lr}")
            if abs(cand["score"] - means[cand["lr"]]) > 1e-12:
                failures.append(f"{fold}/{name}: score != mean_seed_scores[lr]")
            want_base = 4.0 if "4b" in arm else 0.8
            if float(cand.get("base_params", -1)) != want_base:
                failures.append(f"{fold}/{name}: base_params {cand.get('base_params')} != {want_base}")
        want_arms = {"kev-0.8b", "kev-4b"} if fold != "full" else set(groups)
        if set(groups) != want_arms:
            failures.append(f"{fold}: arms {sorted(groups)} != {sorted(want_arms)}")
        kev = {n: c for arm in KEV if arm in groups for n, c in groups[arm].items()}
        primary = choose(kev)
        by_arm = {arm: choose(g) for arm, g in groups.items()}
        by_arm[primary.split("/")[0]] = primary
        if d.get("primary_kev") != primary:
            failures.append(f"{fold}: primary_kev {d.get('primary_kev')} != recomputed {primary}")
        if d.get("best_by_arm") != by_arm:
            failures.append(f"{fold}: best_by_arm {d.get('best_by_arm')} != recomputed {by_arm}")
        rates = {name: d["candidates"][name]["lr"] for name in by_arm.values()}
        selections[fold] = {"path": path, "sha": got, "data": d,
                            "primary_kev": primary, "best_by_arm": by_arm,
                            "selected_rates": rates}
        notes.append(f"{fold}: primary_kev={primary}; best_by_arm={by_arm}; rates={rates}")

    # ---- calibrations -------------------------------------------------------
    cal_paths = sorted((root / "calibration").rglob("calibrated/complete.json"))
    if len(cal_paths) != 22:
        failures.append(f"calibration count {len(cal_paths)} != 22")
    for path in cal_paths:
        rel = path.relative_to(root / "calibration").as_posix()
        parts = rel.split("/")
        fold = fold_of(rel)
        variant, cell, attempt = parts[1], parts[2], parts[3]
        arm = cell.rsplit("-lr", 1)[0]
        if fold not in selections:
            failures.append(f"{rel}: no selection for fold {fold}")
            continue
        sel = selections[fold]
        d = json.loads(path.read_text())
        if d.get("selection_sha256") != sel["sha"]:
            failures.append(f"{rel}: selection_sha256 mismatch")
        name = sel["best_by_arm"].get(arm)
        if not name:
            failures.append(f"{rel}: arm {arm} not in best_by_arm")
            continue
        cand = sel["data"]["candidates"][name]
        if name.split("/")[1] != variant:
            failures.append(f"{rel}: variant {variant} != selected {name}")
        if cand["attempt"] != attempt:
            failures.append(f"{rel}: attempt {attempt} != selected {cand['attempt']}")
        want_cell = f"{arm}-lr{cand['lr']:g}-s{cand['seed']}"
        if want_cell != cell:
            failures.append(f"{rel}: cell {cell} != selected {want_cell}")
        if d.get("best_tree_sha256") != cand["best_tree_sha256"]:
            failures.append(f"{rel}: best_tree_sha256 mismatch")
        # complete.predictions_sha256 is the calibrated prediction hash, not the
        # uncalibrated source; temperature.source_predictions_sha256 binds the source.
        tmp = json.loads((path.parent / "temperature.json").read_text())
        if d.get("temperature_sha256") != sha(path.parent / "temperature.json"):
            failures.append(f"{rel}: temperature_sha256 != sha256(temperature.json)")
        for k, v in (("selection_sha256", sel["sha"]),
                     ("checkpoint_sha256", cand["checkpoint_sha256"]),
                     ("data_sha256", cand["data_sha256"]),
                     ("source_predictions_sha256", cand["prediction_sha256"])):
            if tmp.get(k) != v:
                failures.append(f"{rel}: temperature.{k} mismatch")
        got = sha(path)
        want = expected_cal.get(rel.replace("calibrated/complete.json", "calibrated/complete.json"))
        if want is None:
            # expected map keys are relative to the run root, without the leading calibration/
            want = expected_cal.get("/".join(parts))
        if want != got:
            failures.append(f"{rel}: complete.json sha {got} != published {want}")

    # ---- build receipts -----------------------------------------------------
    build = {}
    for path in sorted((root / "build/run").glob("build-*.json")):
        stem = path.stem  # build-<fold>-<variant>
        body = stem[len("build-"):]
        variant = "pooled" if body.endswith("-pooled") else "sweep2_only"
        fold = body[: -(len(variant) + 1)]
        fold = fold.replace("node-", "node:", 1).replace("suite-", "suite:", 1)
        build[(fold, variant)] = json.loads(path.read_text())
    if len(build) != 20:
        failures.append(f"build receipt count {len(build)} != 20")
    for fold, sel in selections.items():
        for name in sel["best_by_arm"].values():
            cand = sel["data"]["candidates"][name]
            variant = name.split("/")[1]
            receipt = build.get((fold, variant))
            if receipt is None:
                failures.append(f"{fold}/{variant}: no build receipt")
                continue
            if cand["data_sha256"] != receipt.get("manifest_sha256"):
                failures.append(f"{fold}/{variant}: candidate data_sha256 != build manifest_sha256")
            if receipt.get("guard", {}).get("paper_commit") != "a951e25c430c5626786829f87417dbf76c32fe60":
                failures.append(f"{fold}/{variant}: build guard paper_commit mismatch")
            counts = receipt.get("counts", {})
            if counts.get("labelled_test_proposals") != 0 or counts.get("test_rows_withheld") != 0:
                failures.append(f"{fold}/{variant}: build receipt test-access guard not clean")

    result = {
        "script": "recheck_exports.py",
        "scope": "engineering self-recheck of exported bytes; not the independent review",
        "selections": len(sel_paths),
        "calibrations": len(cal_paths),
        "build_receipts": len(build),
        "primary_kev": {f: s["primary_kev"] for f, s in selections.items()},
        "best_by_arm": {f: s["best_by_arm"] for f, s in selections.items()},
        "selected_rates": {f: s["selected_rates"] for f, s in selections.items()},
        "notes": notes,
        "failures": failures,
        "verdict": "PASS" if not failures else "FAIL",
    }
    (root / "RECHECK.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: result[k] for k in ("selections", "calibrations", "build_receipts", "verdict")}, indent=2))
    for f in failures:
        print("FAIL:", f)
    return 0 if not failures else 1


if __name__ == "__main__":
    root = Path(sys.argv[1])
    expected_sel = json.loads(Path(sys.argv[2]).read_text())
    expected_cal = json.loads(Path(sys.argv[3]).read_text())
    sys.exit(main(root, expected_sel, expected_cal))
