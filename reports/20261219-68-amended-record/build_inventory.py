#!/usr/bin/env python3
"""compute/20261219-68 addendum 4: build source inventory and Kev fit inventory.

Reads only metadata/hashes and published report/manifest fields; never opens
outcome, label, increment or prediction values.
"""
from __future__ import annotations
import hashlib
import json
import os
import subprocess
from pathlib import Path

STATE = Path(os.environ["PAPERB_COMPUTE_STATE"])
OUT = STATE / "work-rbc-68-add4"
REPO = Path("/Users/wongdowling/Documents/agent_paper_B-workers/compute")
WORKERS = Path("/Users/wongdowling/Documents/agent_paper_B-workers")
MAIN = "66f9a4c13ce53e0a57d1a4552a00bd1eab09eb91"
C_FOLD = "232ed42348800b224d38b79845a57d6c148b29b0"
C_KEVFIT = "3a8160d4c"  # full resolved below
C_SELECTOR = "62d73b3cf"
C_INC = "d4ff65ae1"


def rev(x: str) -> str:
    return subprocess.check_output(["git", "-C", str(REPO), "rev-parse", x]).decode().strip()


def git_blob(commit: str, path: str):
    b = subprocess.check_output(["git", "-C", str(REPO), "show", f"{commit}:{path}"])
    return b, hashlib.sha256(b).hexdigest(), len(b)


def local_blob(path: Path):
    b = path.read_bytes()
    return hashlib.sha256(b).hexdigest(), len(b)


def main():
    C_FOLD_FULL = rev(C_FOLD)
    C_KEVFIT_FULL = rev(C_KEVFIT)
    C_SELECTOR_FULL = rev(C_SELECTOR)
    C_INC_FULL = rev(C_INC)
    C_COMPUTE = rev("origin/coord/compute")

    attempt03 = json.loads((STATE / "work-rbc-68-add4-attempt03.json").read_text())
    loader = attempt03["loader"]
    fits = loader["fits"]

    # ---- Kev fit inventory ----
    kev_entries = []
    for key, meta in sorted(fits.items()):
        src_dir = meta["dir"]
        run_name = src_dir.rstrip("/").split("/")[-1]
        pred_sha = meta["predictions_sha256"]
        report_sha = meta["report_sha256"]
        committed = key == "fold=0,lr=1e-05,seed=0"
        kev_entries.append({
            "fit_key": key,
            "run_dir_name": run_name,
            "source_tasl7_dir": src_dir,
            "source_tasl7_predictions": src_dir + "/heldout_predictions.jsonl",
            "source_tasl7_report": src_dir + "/fit_report.json",
            "copy_deepthought_dir": "/work/dwong/kev-fold-fits-20261217/runs/" + run_name,
            "copy_deepthought_predictions": "/work/dwong/kev-fold-fits-20261217/runs/" + run_name + "/heldout_predictions.jsonl",
            "predictions_sha256": pred_sha,
            "report_sha256": report_sha,
            "predictions_rows": 1692 if "fold=0" in key else (1676 if "fold=1" in key else 1687),
            "committed_git_path": ("reports/20261216-12-kev-fit-f0/heldout_predictions.jsonl" if committed else None),
            "committed_git_commit": (C_KEVFIT_FULL if committed else None),
            "committed_fit_report_path": ("reports/20261216-12-kev-fit-f0/fit_report.json" if committed else None),
            "location_status": ("git_committed_and_hosts" if committed else "hosts_only_blocker"),
        })
    kev_inventory = {
        "schema": "paperb_phase_prior_kev_inventory/v1",
        "task": "compute/20261219-68 addendum 4",
        "fit_count": 27,
        "committed_fit_count": 1,
        "host_only_fit_count": 26,
        "source_host": "TASL-7",
        "source_root": "/home/dowling/r1_tracks/pbc-20261216-12-kev-fold-fit/runs",
        "copy_host": "deepthought",
        "copy_root": "/work/dwong/kev-fold-fits-20261217/runs",
        "copy_status": {
            "status": "copied",
            "detail": "27_runs_sha256_verified at 2026-12-17T04:12:48Z",
            "COPY_SUMMARY_sha256": "d5acf358724c712325df23479ee22f67c3cb58357f5a14cbcf835622aeea1184",
            "source_report": "coord/compute reports/20261217-30-a4-final-pass-and-root-correction.md",
        },
        "committed_fit": {
            "fit_key": "fold=0,lr=1e-05,seed=0",
            "commit": C_KEVFIT_FULL,
            "path": "reports/20261216-12-kev-fit-f0/heldout_predictions.jsonl",
            "sha256": "c79a84aacffc967c17a90a8cd4686a6d2358eabc72b9504c9bb65c3404162800",
            "fit_report_path": "reports/20261216-12-kev-fit-f0/fit_report.json",
            "fit_report_sha256": "5c26da4559c022711b812fcfb5a3ea92f77520941fdc2bc544e6be87912de5ae",
        },
        "selector_metadata": {
            "commit": C_SELECTOR_FULL,
            "path": "reports/20261217-27-part2-rehearsal-and-selector/evidence/selector-third/attempt-03.json",
            "sha256": "3d50bb077558ee129c5e1eac019f2c809385dea92282a2881159a7dda6800921",
            "selected": attempt03["selected"],
            "frozen_spec_schema": attempt03["ranking"]["frozen_spec"]["schema"],
        },
        "blockers": [
            "26 of 27 out-of-fold Kev heldout_predictions.jsonl files are only on TASL-7 and the verified deepthought copy; neither host may be queried under -68 addendum 4 (no host work authorised).",
            "The committed fit (fold 0 lr 1e-5 seed 0) is one row of the 3-seed x 3-fold grid; the frozen selector requires all 27 fits.",
        ],
        "fits": kev_entries,
    }
    (OUT / "kev_fit_inventory.json").write_text(json.dumps(kev_inventory, indent=1) + "\n")

    # ---- source manifest ----
    sources = []

    def add(**kw):
        sources.append(kw)

    def git_src(commit, path, role, status, needed=True, field_names=None, rows=None, notes=None, location=None):
        b, h, size = git_blob(commit, path)
        return add(
            path=path,
            location=location or f"Git object {commit}:{path} (Mac-readable via fetch), also coord/compute report tree",
            commit=commit,
            sha256=h,
            size_bytes=size,
            row_count=rows,
            field_names=field_names,
            role=role,
            status=status,
            needed_for_l1_projection=needed,
            notes=notes,
        )

    def local_src(path: Path, role, status, needed, rows=None, fields=None, notes=None):
        h, size = local_blob(path)
        add(
            path=str(path),
            location="Mac local file",
            commit=None,
            sha256=h,
            size_bytes=size,
            row_count=rows,
            field_names=fields,
            role=role,
            status=status,
            needed_for_l1_projection=needed,
            notes=notes,
        )

    def host_src(path, host, sha, role, rows=None, fields=None, notes=None, status="host_only_blocker"):
        add(
            path=path,
            location=f"{host} (no host access performed under -68 addendum 4)",
            commit=None,
            sha256=sha,
            size_bytes=None,
            row_count=rows,
            field_names=fields,
            role=role,
            status=status,
            needed_for_l1_projection=True,
            notes=notes,
        )

    # Git-readable fold metadata and baselines
    git_src(C_FOLD_FULL, "reports/20261216-05-l1-audit/evidence/attempt-01/folds.json",
            "L1 fold assignment and root roster (72 roots, 8 tasks, 3 folds)", "git_readable", True,
            field_names=["schema", "fold_count", "rule", "split_file_sha256", "roots[]={fold, p3_split, root_id, seed, task}", "folds[]={fold, root_count, by_task, p3_split_counts, roots}"],
            rows=72, notes="sha matches Mac cleared copy local/.scratch/m1-card15-data/folds.json")
    git_src(C_FOLD_FULL, "reports/20261216-05-l1-audit/evidence/attempt-01/manifest.json",
            "L1 root lineage/campaign/descendant-group metadata (no outcomes)", "git_readable", True,
            field_names=["schema", "root_id", "task", "fold", "campaigns[]", "descendants{linked_edit_groups[],linked_group_count,linked_group_sha256}", "action_support", "label_kinds"],
            rows=72, notes="72 roots, 5,055 edits, 2,003 linked descendant edit groups; lineage only")
    git_src(C_FOLD_FULL, "reports/20261216-05-l1-audit/evidence/attempt-01/counts.json",
            "L1 count/action-support metadata", "git_readable", True, rows=None)
    git_src(C_FOLD_FULL, "reports/20261216-05-l1-audit/evidence/attempt-01/overlap.json",
            "L1 overlap/leak provenance metadata", "git_readable", True, rows=None)
    git_src(C_FOLD_FULL, "reports/20261216-12-fold-bundle/remote/materialization_manifest.json",
            "materialized fold-row bundle manifest and source hashes", "git_readable", True,
            field_names=["schema", "status", "fields", "sources", "counts", "rows_file", "rows_sha256", "split_file_sha256", "folds_sha256", "no_overwrite"],
            notes="rows_file rows.jsonl is host-only; manifest binds rows_sha256 df74c4d3...")
    git_src(C_FOLD_FULL, "reports/20261216-12-fold-bundle/remote/fold_inputs_manifest.json",
            "fold-input manifest: 3 fold plans, roles, file hashes, 27 fit configs", "git_readable", True,
            field_names=["schema", "folds_sha256", "kev_base", "kev_recipe", "inner_rule", "fold_plans", "fit_configurations", "total_fits", "baseline_definitions"],
            notes="244b37ed...; 27 fits; fold plans list 24 heldout/32 SFT/8 early-stop/8 calibration roots per fold")
    git_src(C_FOLD_FULL, "reports/20261216-12-fold-bundle/counts/fold_inputs_counts.json",
            "fold-input counts by fold/task/role", "git_readable", True, rows=None)
    git_src(C_FOLD_FULL, "reports/20261216-12-fold-bundle/counts/fold_inputs_vs_l1_audit.json",
            "fold-input vs L1 audit count reconciliation", "git_readable", True, rows=None)
    git_src(C_FOLD_FULL, "reports/20261216-12-fold-bundle/counts/l1_counts.json",
            "L1 audit counts and action support", "git_readable", True, rows=None)
    for f in (0, 1, 2):
        git_src(C_FOLD_FULL, f"reports/20261216-12-fold-bundle/remote/folds/baselines_fold{f}.json",
                f"fold-{f} training_prior and history_only 12-bin forecast vectors",
                "git_readable", True,
                field_names=["schema", "fold", "training_prior{rule,task_priors,predictions,prediction_rows}", "history_only{rule,features,predictions,prediction_rows,unavailable_no_soft}"],
                rows=(733, 693, 715)[f],
                notes="prediction content not opened; keys/row counts/hashes only; bound by fold manifest")
        git_src(C_FOLD_FULL, f"reports/20261216-12-fold-bundle/remote/folds/manifest_fold{f}.json",
                f"fold-{f} roles/roots/file hashes manifest",
                "git_readable", True,
                field_names=["schema", "fold", "folds_sha256", "folds_rule", "inner_rule", "counts_by_task", "total_counts", "row_counts", "soft_row_counts", "roots", "files_sha256", "kev_base", "kev_recipe", "leakage_checks", "n_fits_this_fold"],
                rows=24, notes="heldout roots 24; manifests hash 594d2590/f2474515/ed2ce856")

    # Host-only fold roles + runtime copies of baselines/manifests + folds/rows/increments
    host_src("/work/dwong/paperb/grouped_dev_audit_v1/attempt-01/folds.json", "deepthought",
             "88c5253528367d5c40a2febd7426c4db1825d401f719db56339ce149ec90d984",
             "L1 fold assignment (host copy)", rows=72)
    host_src("/work/dwong/paperb/kev_fold_rows_v1/attempt-04/rows.jsonl", "deepthought",
             "df74c4d3180fddfedbe4b5b34bb253728e9a7cacc6410129013c8f3881875f5f",
             "materialized 5,055-row fold bundle (all fields incl. soft/prompt/features)",
             rows=5055,
             fields=loader.get("fields", ["proposal_id","root_id","task","source","memory_mode","soft","noop","duplicate","features","prompt","delta_hat","sigma_node","sigma_cmp","audit_measured","label_kind"]),
             notes="rows_sha256 from materialization manifest 3aecec1a...")
    host_src("/work/dwong/paperb/kev_fold_increments_v1/attempt-01/increments.jsonl", "deepthought",
             "ab772e7baf61b4becc32784cc5afe5a4742deb66bb79704955603d41bbc42770",
             "audited scalar increments (5,055 rows; 2,141 with_increment)",
             rows=5055, fields=["proposal_id","root_id","task","delta_label","label_kind"],
             notes="manifest committed coord/compute d4ff65ae1 path reports/20261216-18-increments-m1-evidence/increments_manifest.json")
    host_src("/home/dowling/r1_tracks/pbc-20261217-26-selector-third/inputs/kev_fold_increments_v1/attempt-01/increments.jsonl", "TASL-7",
             "ab772e7baf61b4becc32784cc5afe5a4742deb66bb79704955603d41bbc42770",
             "audited scalar increments (selector third run input copy)",
             rows=5055, fields=["proposal_id","root_id","task","delta_label","label_kind"],
             notes="path/hash from selector-third attempt-03 loader.increments")
    fold_file_hashes = loader["fold_files_sha256"]
    row_counts = {0: (2253, 547, 563, 1692), 1: (2255, 546, 578, 1676), 2: (2230, 560, 578, 1687)}
    soft_counts = {0: (941, 220, 247, 733), 1: (954, 250, 244, 693), 2: (946, 234, 246, 715)}
    for f in (0, 1, 2):
        base = f"/work/dwong/paperb/kev_fold_inputs_v1/attempt-04/fold-{f}"
        tbase = f"/home/dowling/r1_tracks/pbc-20261217-26-selector-third/inputs/kev_fold_inputs_v1/attempt-04/fold-{f}"
        for role, fname, rc, sc in zip(
            ("sft", "early_stop", "calibration", "heldout"),
            ("sft.jsonl", "early_stop.jsonl", "calibration.jsonl", "heldout.jsonl"),
            row_counts[f], soft_counts[f]):
            h = fold_file_hashes[str(f)][fname]
            host_src(base + "/" + fname, "deepthought", h,
                     f"fold-{f} {role} role rows (rows={rc}, soft={sc})",
                     rows=rc, fields=["proposal_id","root_id","task","source","memory_mode","soft","noop","duplicate","features","prompt","delta_hat","sigma_node","sigma_cmp","audit_measured","label_kind"],
                     notes=f"same hash in TASL-7 copy path {tbase}/{fname}; heldout rows/outcomes are host-only (no Mac/Git copy)")
        # committed/runtime baselines and manifest are the same hashes (baseline Git entry above)
    # committed heldout only (the 1 of 27) and its fit report
    git_src(C_KEVFIT_FULL, "reports/20261216-12-kev-fit-f0/heldout_predictions.jsonl",
            "Kev held-out predictions for fold0 lr=1e-5 seed=0 (1 of 27 fits)",
            "git_readable", True,
            field_names=["fold","has_soft","lr","probabilities","probabilities_raw","proposal_id","root_id","seed","task","temperature"],
            rows=1692, notes="content not opened; hash/row count/field names only")
    git_src(C_KEVFIT_FULL, "reports/20261216-12-kev-fit-f0/fit_report.json",
            "fit report for fold0 lr=1e-5 seed=0", "git_readable", True, rows=None)
    git_src(C_SELECTOR_FULL, "reports/20261217-27-part2-rehearsal-and-selector/evidence/selector-third/attempt-03.json",
            "frozen selector third run metadata/ranking (all 27 fit paths/hashes, selected settings)",
            "git_readable", True, rows=None,
            notes="ranking metadata only; prediction matrices not stored; selected Kev-Decision lr=0.0001, Kev-Pred lr=3e-05")
    git_src(C_INC_FULL, "reports/20261216-18-increments-m1-evidence/increments_manifest.json",
            "audited-increment manifest (counts, fields, source hashes)",
            "git_readable", True, rows=None,
            notes="manifest metadata only; increments rows host-only")

    # Add 27 Kev fit source files (heldout predictions + fit_report) as source entries
    for e in kev_entries:
        host_src(e["source_tasl7_predictions"], f"TASL-7 (and deepthought copy {e['copy_deepthought_predictions']})",
                 e["predictions_sha256"],
                 f"Kev OOF heldout_predictions.jsonl ({e['fit_key']})",
                 rows=e["predictions_rows"],
                 fields=["fold","has_soft","lr","probabilities","probabilities_raw","proposal_id","root_id","seed","task","temperature"],
                 notes=("also committed at coord/compute " + str(e["committed_git_commit"]) + " path " + str(e["committed_git_path"])) if e["committed_git_path"] else "host-only (both TASL-7 source and deepthought verified copy); not committed, not Mac")
        host_src(e["source_tasl7_report"], f"TASL-7 (and deepthought copy {e['copy_deepthought_dir']}/fit_report.json)",
                 e["report_sha256"],
                 f"Kev fit_report.json ({e['fit_key']})", rows=None,
                 notes=("also committed at coord/compute " + str(C_KEVFIT_FULL) + " path reports/20261216-12-kev-fit-f0/fit_report.json") if e["committed_git_path"] else "host-only (verified deepthought copy); not committed, not Mac")

    # Mac local cleared files (L1 folds copy + M1-only copies excluded from substitution)
    local_src(WORKERS / "local/.scratch/m1-card15-data/folds.json",
              "L1 fold assignment Mac cleared copy", "mac_local_available", True, rows=72,
              fields=["schema","fold_count","rule","split_file_sha256","roots[]","folds[]"],
              notes="same sha as committed folds.json; usable without host access")
    m1_local = [
        (WORKERS / "local/.scratch/m1-card15-data/dev.inputs.jsonl", 181, ["instance","node","prompt","proposal_id"]),
        (WORKERS / "local/.scratch/m1-card15-data/dev.targets.jsonl", 181, ["delta_hat","instance","node","proposal_id","sigma_cmp","sigma_node","y"]),
        (WORKERS / "local/.scratch/m1-card15-data/train.targets.jsonl", 757, ["instance","node","proposal_id","y"]),
        (WORKERS / "local/.scratch/m1-card15-data/pred-kev-4b-dev.jsonl", 181, ["probabilities","proposal_id"]),
        (WORKERS / "local/.scratch/m1-card15-data/m1_table_result.json", 1, ["schema","roster","inputs","models","table","contrasts_with_minus_without","price_units","tier"]),
        (WORKERS / ".compute-supervisor/m1-20261216/dev.inputs.jsonl", 181, ["instance","node","prompt","proposal_id"]),
        (WORKERS / ".compute-supervisor/m1-20261216/dev.targets.jsonl", 181, ["delta_hat","instance","node","proposal_id","sigma_cmp","sigma_node","y"]),
        (WORKERS / ".compute-supervisor/m1-20261216/folds.json", 72, ["schema","fold_count","rule","split_file_sha256","roots[]","folds[]"]),
        (WORKERS / "compute/.qwen4-exp1-20261206/dev.inputs.jsonl", 181, ["instance","node","prompt","proposal_id"]),
        (WORKERS / "compute/.qwen4-exp1-20261206/train.inputs.jsonl", 757, ["instance","node","prompt","proposal_id"]),
        (WORKERS / "compute/.qwen4-exp1-20261206/train.targets.jsonl", 757, ["instance","node","proposal_id","y"]),
        (WORKERS / "compute/.qwen4-exp1-20261206/preds/pred-kev-4b-dev.jsonl", 181, ["probabilities","proposal_id"]),
        (WORKERS / "compute/.qwen4-exp1-20261206/manifest.json", 1, ["schema","rows","files","exclusions","kev_phase1","release_receipt_sha256"]),
    ]
    for path, rows, fields in m1_local:
        if path.exists():
            local_src(path, "M1/dev cleared local copy (excluded from L1 projection; no M1 substitution)",
                      "mac_local_excluded_m1", False, rows=rows, fields=fields,
                      notes="inventoried for completeness; not used for L1 phase projection or imputation")

    # code pins on main
    code_paths = [
        "r1/c3/selector_ranking.py", "r1/c3/kev_fold_inputs.py",
        "r1/c3/kev_fold_materialize.py", "r1/c3/kev_fold_selector.py",
        "r1/c3/arms.py", "r1/c3/rules.py", "r1/c3/labels.py",
        "r1/c3/train/metrics.py", "r1/c3/features.py",
        "r1/c3/train/sft_data.py", "r1/c3/grouped_dev_audit.py",
        "r1/c3/a4_exposure_map.py", "docs/r1/reports/W2_STOP_RULE_20261114.md",
        "docs/r1/reports/W2_BUDGET_FIELDS_20261109.md",
    ]
    code_pins = []
    for p in code_paths:
        b, h, size = git_blob(MAIN, p)
        code_pins.append({"path": p, "commit": MAIN, "sha256": h, "size_bytes": size})

    blockers = [
        {"item": "fold role files (sft/early_stop/calibration/heldout.jsonl)", "location": "/work/dwong/paperb/kev_fold_inputs_v1/attempt-04/fold-{0,1,2}/ and TASL-7 selector-third inputs copy", "reason": "heldout.jsonl (soft outcome/features rows) is not committed and has no Mac copy; host-only, no host work authorised."},
        {"item": "audited increments rows (increments.jsonl)", "sha256": "ab772e7baf61b4becc32784cc5afe5a4742deb66bb79704955603d41bbc42770", "location": "/work/dwong/paperb/kev_fold_increments_v1/attempt-01/increments.jsonl and TASL-7 selector-third input copy", "reason": "rows not committed and no Mac copy; manifest committed only; utility/B/H/M/C and eligible-increment join need rows."},
        {"item": "26 of 27 Kev out-of-fold heldout_predictions.jsonl + fit_report.json", "location": "TASL-7 /home/dowling/r1_tracks/pbc-20261216-12-kev-fold-fit/runs/<run>/ and deepthought /work/dwong/kev-fold-fits-20261217/runs/<run>/ (27/27 copy verified)", "reason": "only fold0 lr=1e-5 seed=0 is committed; other 26 are host-only; frozen selector needs all 27 fit files for 3 lr x 3 seeds x 3 folds."},
        {"item": "row-level descendant linked-group mapping", "location": "L1 audit manifest has root-level linked_edit_groups counts/hashes only; fold rows carry proposal_id/root_id/task but not incumbent_hash/candidate_hash", "reason": "root/descendant lineage can be keyed by root_id/proposal_id and root-level groups; if row-level linked-group membership is required, a ledger replay or release of the mapping is needed (not done)."},
        {"item": "source-root families disjoint from phase scoring for w tuning", "location": "L1 fold bundle contains exactly 72 roots; all three held-out folds use all 72 roots", "reason": "current L1 bundle has no root outside the 72; proposed split uses fold-0 held-out roots as tuning family and folds 1+2 held-out roots as scoring families; if Science requires all 72 scored for mixtures, fresh separately authorised source roots are required."},
    ]

    manifest = {
        "schema": "paperb_phase_prior_source_manifest/v1",
        "task": "compute/20261219-68 addendum 4",
        "source_main": MAIN,
        "coord_compute_tip_at_inventory": C_COMPUTE,
        "coordinator_commit": "3a8cc9a5a61fe2e7b321455e8ebd7e625c9055dd",
        "hash_scope": "SHA-256 only; outcome, label, increment and prediction values were not opened. Field names/row counts from published manifests and schema metadata only.",
        "commits": {
            "fold_bundle_and_l1_audit": C_FOLD_FULL,
            "kev_fit_f0_committed": C_KEVFIT_FULL,
            "selector_attempt03": C_SELECTOR_FULL,
            "increments_manifest": C_INC_FULL,
        },
        "blockers": blockers,
        "counts_targets": {
            "roots": 72, "tasks": 8, "folds": 3,
            "heldout_roots_per_fold": 24,
            "edits_total_rows": 5055,
            "soft_or_increment_rows": 2141,
            "duplicate_or_unlabelled_rows": 2914,
            "fold_row_counts": {"0": {"heldout": 1692, "soft": 733}, "1": {"heldout": 1676, "soft": 693}, "2": {"heldout": 1687, "soft": 715}},
            "fit_count": 27, "committed_fit_count": 1,
        },
        "sources": sources,
        "code_pins": code_pins,
    }
    (OUT / "sources_manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    print(json.dumps({"sources": len(sources), "kev_fits": len(kev_entries),
                      "git_files": sum(1 for s in sources if s["status"] == "git_readable"),
                      "host_only": sum(1 for s in sources if s["status"] == "host_only_blocker"),
                      "mac_excluded": sum(1 for s in sources if s["status"] == "mac_local_excluded_m1")}, indent=1))


if __name__ == "__main__":
    main()
