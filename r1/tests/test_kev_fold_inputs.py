"""Synthetic leakage-first tests for §4F Kev fold inputs (local/20261216-03 A)."""
from __future__ import annotations

import copy
import hashlib
import json

import numpy as np
import pytest

from r1.c3 import kev_fold_inputs as K


def _folds_doc():
    roots, fold_of, by_fold = [], {}, {0: set(), 1: set(), 2: set()}
    for ti, task in enumerate(K.PRIMARY_TASKS):
        for k in range(9):
            root = f"{task}__s{100 + k}"
            fold = k % 3
            fold_of[root] = fold
            by_fold[fold].add(root)
            roots.append({"root_id": root, "task": task, "fold": fold, "seed": 100 + k})
    doc = {"schema": "paperb_grouped_dev_audit/v1", "fold_count": 3, "roots": roots,
           "folds": [{"fold": f, "roots": sorted(by_fold[f])} for f in (0, 1, 2)]}
    return doc, fold_of, by_fold


def _soft(task_idx, root_idx):
    v = np.array([0.05 + 0.01 * ((task_idx + k) % 5) for k in range(12)], float)
    v[root_idx % 12] += 0.5
    return (v / v.sum()).tolist()


def _rows(doc):
    rows = []
    for ti, task in enumerate(K.PRIMARY_TASKS):
        for k in range(9):
            root = f"{task}__s{100 + k}"
            feats = {"budget_frac_left": 0.75 - 0.02 * k,
                     "budget_index": 2.0 + k,
                     "keeps_so_far": float(k % 3),
                     "trials_since_keep": 1.0 + k,
                     "recorded_gain_z": 0.1 * ((k % 4) - 1),
                     "memory_on": float(k % 2),
                     "invalid_so_far": 0.0,
                     # current-edit features must never enter the history baseline
                     "key_code": float(100 + k), "old_num": float(k), "new_num": float(k + 1)}
            rows.append({
                "proposal_id": f"{task}:{root}:t{2 + k:03d}:s{1 + (k % 2)}",
                "root_id": root, "task": task,
                "source": "sweep1" if k % 2 else "sweep2",
                "memory_mode": "append_only_summary" if k % 2 else "none",
                "soft": _soft(ti, k), "noop": (k == 0), "duplicate": False,
                "features": feats, "prompt": {"state": f"state {root}", "proposal": "p",
                                               "question": "q", "options": ["0"] * 12},
                "delta_hat": 0.01 * k, "sigma_node": 0.005, "sigma_cmp": 0.005,
                "audit_measured": k != 0, "label_kind": "audit",
            })
    return rows


def _read_jsonl(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def test_role_plan_root_disjoint_and_counts():
    doc, fold_of, by_fold = _folds_doc()
    plans = K.role_plan(doc, fold_of, by_fold)
    for fold in (0, 1, 2):
        p = plans[fold]
        assert set(p["role_for_root"]) == set(fold_of)
        assert p["total_counts"] == {"heldout": 24, "sft": 32, "early_stop": 8, "calibration": 8}
        assert set(p["heldout_roots"]) == by_fold[fold]
        assert set(p["sft_roots"]) | set(p["early_stop_roots"]) | set(p["calibration_roots"]) == \
            set(fold_of) - by_fold[fold]
        assert not (set(p["sft_roots"]) & set(p["early_stop_roots"]))
        assert not (set(p["sft_roots"]) & set(p["calibration_roots"]))
        assert not (set(p["early_stop_roots"]) & set(p["calibration_roots"]))
        for task in K.PRIMARY_TASKS:
            assert p["counts_by_task"][task] == {"heldout": 3, "sft": 4, "early_stop": 1, "calibration": 1}
        # deterministic inner hash rule: first four sft, fifth early_stop, sixth calibration
        for task in K.PRIMARY_TASKS:
            fit = sorted([r for r, t in ((r, next(x["task"] for x in doc["roots"] if x["root_id"] == r))
                                         for r in fold_of) if t == task and fold_of[r] != fold],
                         key=lambda r: hashlib.sha256(f"paperb_kev_fold_inner/v1:{r}".encode()).hexdigest())
            assert set(p["sft_roots"]) & set(fit) == set(fit[:4])
            assert set(p["early_stop_roots"]) & set(fit) == {fit[4]}
            assert set(p["calibration_roots"]) & set(fit) == {fit[5]}


def test_build_inputs_27_configs_and_leakage_files(tmp_path):
    doc, fold_of, by_fold = _folds_doc()
    rows = _rows(doc)
    out = tmp_path / "inputs"
    summary = K.build_fold_inputs(rows, doc, fold_of, by_fold, out)
    assert summary["total_fits"] == K.TOTAL_FITS == 27
    cfgs = summary["fit_configurations"]
    assert len(cfgs) == 27
    assert {(c["fold"], c["lr"], c["seed"]) for c in cfgs} == \
        {(f, lr, s) for f in (0, 1, 2) for lr in (1e-5, 3e-5, 1e-4) for s in (0, 1, 2)}
    assert summary["kev_recipe"]["max_epochs"] == 5
    for fold in (0, 1, 2):
        folder = out / f"fold-{fold}"
        m = json.loads((folder / "manifest.json").read_text())
        assert m["total_counts"] == {"heldout": 24, "sft": 32, "early_stop": 8, "calibration": 8}
        assert m["row_counts"] == {"sft": 32, "early_stop": 8, "calibration": 8, "heldout": 24}
        assert m["soft_row_counts"]["sft"] == 32 and m["soft_row_counts"]["heldout"] == 24
        assert m["n_fits_this_fold"] == 9
        role_roots = {}
        for role, name in K.ROLE_FILES.items():
            rr = _read_jsonl(folder / name)
            role_roots[role] = {r["root_id"] for r in rr}
            assert len(rr) == m["row_counts"][role]
            assert all(r["soft"] is None or abs(sum(r["soft"]) - 1) < 1e-9 for r in rr)
        assert role_roots["heldout"] == set(m["roots"]["heldout"]) == by_fold[fold]
        assert role_roots["sft"] == set(m["roots"]["sft"])
        assert role_roots["early_stop"] == set(m["roots"]["early_stop"])
        assert role_roots["calibration"] == set(m["roots"]["calibration"])
        assert not (role_roots["heldout"] & (role_roots["sft"] | role_roots["early_stop"] | role_roots["calibration"]))
        assert not (role_roots["sft"] & role_roots["early_stop"] or role_roots["sft"] & role_roots["calibration"]
                    or role_roots["early_stop"] & role_roots["calibration"])
        # baselines cover exactly the soft held-out rows
        b = json.loads((folder / "baselines.json").read_text())
        held = _read_jsonl(folder / "heldout.jsonl")
        soft_pids = {r["proposal_id"] for r in held if r["soft"] is not None}
        assert set(b["training_prior"]["predictions"]) == soft_pids
        assert set(b["history_only"]["predictions"]) == soft_pids
        assert b["training_prior"]["task_priors"].keys() == set(K.PRIMARY_TASKS)
        for vec in b["training_prior"]["task_priors"].values():
            assert len(vec) == 12 and abs(sum(vec) - 1) < 1e-9
        # training prior equals normalized mean of SFT soft targets by task
        sft = _read_jsonl(folder / "sft.jsonl")
        for task in K.PRIMARY_TASKS:
            arr = np.array([r["soft"] for r in sft if r["task"] == task and r["soft"] is not None])
            want = arr.mean(axis=0)
            want = want / want.sum()
            assert np.allclose(b["training_prior"]["task_priors"][task], want, atol=1e-12)
        # holdout file retains scoring metadata and prompts
        assert all("prompt" in r and "sigma_node" in r and "delta_hat" in r for r in held)


def test_heldout_and_tuning_labels_never_change_training_or_baselines(tmp_path):
    doc, fold_of, by_fold = _folds_doc()
    rows = _rows(doc)
    base = tmp_path / "base"
    K.build_fold_inputs(rows, doc, fold_of, by_fold, base)
    fold0_held = sorted(by_fold[0])[:2]
    fold0_sft = sorted(set(fold_of) - by_fold[0])[:1]
    # change held-out soft labels and non-history edit features; sft/early/cal and baselines must not move
    altered = copy.deepcopy(rows)
    for r in altered:
        if r["root_id"] in fold0_held:
            r["soft"] = [1.0] + [0.0] * 11
            r["features"]["key_code"] = 9999.0
            r["features"]["old_num"] = -123.0
    alt = tmp_path / "altered_heldout"
    K.build_fold_inputs(altered, doc, fold_of, by_fold, alt)
    for rel in ("fold-0/sft.jsonl", "fold-0/early_stop.jsonl", "fold-0/calibration.jsonl",
                "fold-0/baselines.json"):
        assert (base / rel).read_bytes() == (alt / rel).read_bytes(), rel
    assert (base / "fold-0/heldout.jsonl").read_bytes() != (alt / "fold-0/heldout.jsonl").read_bytes()
    # changing early-stopping / calibration soft labels must not move SFT or baselines
    altered2 = copy.deepcopy(rows)
    for r in altered2:
        role = K.role_plan(doc, fold_of, by_fold)[0]["role_for_root"][r["root_id"]]
        if role in ("early_stop", "calibration"):
            r["soft"] = [0.0] * 11 + [1.0]
    alt2 = tmp_path / "altered_tuning"
    K.build_fold_inputs(altered2, doc, fold_of, by_fold, alt2)
    for rel in ("fold-0/sft.jsonl", "fold-0/baselines.json"):
        assert (base / rel).read_bytes() == (alt2 / rel).read_bytes(), rel
    # changing SFT labels does move both baselines
    altered3 = copy.deepcopy(rows)
    for r in altered3:
        if r["root_id"] in fold0_sft and r["soft"] is not None:
            r["soft"] = [0.5, 0.5] + [0.0] * 10
    alt3 = tmp_path / "altered_sft"
    K.build_fold_inputs(altered3, doc, fold_of, by_fold, alt3)
    assert (base / "fold-0/baselines.json").read_bytes() != (alt3 / "fold-0/baselines.json").read_bytes()


def test_history_baseline_uses_history_features_only(tmp_path):
    doc, fold_of, by_fold = _folds_doc()
    rows = _rows(doc)
    base = tmp_path / "base"
    K.build_fold_inputs(rows, doc, fold_of, by_fold, base)
    # Change only current-edit features on held-out rows; history baseline must stay identical.
    altered = copy.deepcopy(rows)
    for r in altered:
        if fold_of[r["root_id"]] == 0 and r["root_id"] in by_fold[0]:
            r["features"]["key_code"] = 12345.0
            r["features"]["structural"] = 1.0
            r["features"]["new_num"] = 98765.0
    alt = tmp_path / "alt"
    K.build_fold_inputs(altered, doc, fold_of, by_fold, alt)
    b1 = json.loads((base / "fold-0/baselines.json").read_text())
    b2 = json.loads((alt / "fold-0/baselines.json").read_text())
    assert b1["history_only"]["predictions"] == b2["history_only"]["predictions"]
    assert b1["training_prior"]["predictions"] == b2["training_prior"]["predictions"]
    # baseline uses only the seven declared history features and is normalized
    assert b1["history_only"]["features"] == list(K.HISTORY_FEATURES)
    for pid, vec in b1["history_only"]["predictions"].items():
        assert len(vec) == 12 and all(x >= 0 for x in vec) and abs(sum(vec) - 1) < 1e-9


def test_refusals(tmp_path):
    doc, fold_of, by_fold = _folds_doc()
    rows = _rows(doc)
    with pytest.raises(K.FoldInputError):
        K.load_folds(tmp_path / "nope.json")
    bad = tmp_path / "bad_folds.json"
    bad.write_text(json.dumps({"schema": "paperb_grouped_dev_audit/v1"}))
    with pytest.raises(K.FoldInputError):
        K.load_folds(bad)
    with pytest.raises(K.FoldInputError):
        K.inner_role_map({t: ["a", "b"] for t in K.PRIMARY_TASKS}, 0)
    bad_rows = copy.deepcopy(rows)
    bad_rows[0]["root_id"] = "unknown__s1"
    with pytest.raises(K.FoldInputError):
        K.build_fold_inputs(bad_rows, doc, fold_of, by_fold, tmp_path / "o1")
    dup = copy.deepcopy(rows + [rows[0]])
    with pytest.raises(K.FoldInputError):
        K.build_fold_inputs(dup, doc, fold_of, by_fold, tmp_path / "o2")
    bad_soft = copy.deepcopy(rows)
    bad_soft[0]["soft"] = [0.5] * 12
    with pytest.raises(K.FoldInputError):
        K.build_fold_inputs(bad_soft, doc, fold_of, by_fold, tmp_path / "o3")
    existing = tmp_path / "existing"
    existing.mkdir()
    (existing / "sentinel").write_text("x")
    with pytest.raises(K.FoldInputError):
        K.build_fold_inputs(rows, doc, fold_of, by_fold, existing)
    assert (existing / "sentinel").read_text() == "x"
