"""Phase-2 guard, primary-dev population and report fixtures. All labels are synthetic."""
import hashlib
import json
from pathlib import Path
import subprocess

import pytest

from r1.c3 import p3_split, release
from r1.c3.train import p4_phase2 as P, sft_data as SD
from r1.c3.train.types import DecisionPrompt, PROMPT_VERSION, T1_PROMPT_VERSION


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, sort_keys=True))
    return digest(path.read_bytes())


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.DEVNULL).decode().strip()


def test_preflight_checks_live_main_while_tracking_ref_is_stale(tmp_path, monkeypatch):
    source = tmp_path / "source"
    source.mkdir()
    git(source, "init", "-b", "main")
    git(source, "config", "user.name", "P4 test")
    git(source, "config", "user.email", "p4@example.invalid")
    paths = {
        "docs/r1/PLAN.md": "# plan\nprotected rule\n",
        "authority.json": "{}\n",
        "fixture-source.jsonl": '{"synthetic":true}\n',
    }
    for name, content in paths.items():
        path = source / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
    git(source, "add", ".")
    git(source, "commit", "-m", "pin fixtures")
    pin = git(source, "rev-parse", "HEAD")
    clone = tmp_path / "job"
    git(tmp_path, "clone", str(source), str(clone))
    monkeypatch.setattr(P, "AUTHORITY", ("docs/r1/PLAN.md", "authority.json"))
    monkeypatch.setattr(P.D, "P4_SOURCE_LABEL_BLOCK", "fixture-source.jsonl")
    monkeypatch.setattr(P.D, "P4_SOURCE_LABEL_BLOB", git(source, "rev-parse", "HEAD:fixture-source.jsonl"))
    monkeypatch.setattr(P, "require_d8_confirmation", lambda: None)
    (source / "docs/r1/PLAN.md").write_text(paths["docs/r1/PLAN.md"] + "allowed append\n")
    git(source, "commit", "-am", "append")
    receipt = P.preflight(clone, {"paper_commit": pin, "sources": {}}, "0" * 64)
    assert receipt["tracking_main"] == pin
    assert receipt["published_main"] == git(source, "rev-parse", "HEAD") != pin
    assert receipt["opened_label_files"] == 0 and not receipt["t1_release_published"]
    (source / "authority.json").write_text('{"changed":true}\n')
    git(source, "commit", "-am", "change authority")
    with pytest.raises(ValueError, match="differs from evidence authority"):
        P.preflight(clone, {"paper_commit": pin, "sources": {}}, "0" * 64)
    (source / "authority.json").write_text(paths["authority.json"])
    (source / "docs/r1/PLAN.md").write_text("# plan\nchanged rule\n")
    git(source, "commit", "-am", "remove pinned line")
    with pytest.raises(ValueError, match="removed or changed"):
        P.preflight(clone, {"paper_commit": pin, "sources": {}}, "0" * 64)
    with pytest.raises(P.Phase2Error, match="checkout differs"):
        P.preflight(clone, {"paper_commit": "0" * 40, "sources": {}}, "0" * 64)
    git(clone, "remote", "set-url", "origin", str(tmp_path / "absent"))
    with pytest.raises(ValueError, match="could not fetch"):
        P.preflight(clone, {"paper_commit": pin, "sources": {}}, "0" * 64)


def test_absent_release_stops_evidence_before_any_data(monkeypatch, tmp_path):
    monkeypatch.setattr(P, "_authority", lambda *_: {"t1_release_published": False})
    monkeypatch.setattr(P, "_table_and_receipt", lambda *_: pytest.fail("source opened before release"))
    with pytest.raises(P.Phase2Error, match="R1-T1-LABELS-UNSEAL"):
        P.build_data(tmp_path, {"paper_commit": "a" * 40}, "b" * 64, "pooled", "full", tmp_path / "out")
    assert not (tmp_path / "out").exists()


def test_receipt_probe_verifies_pin_and_never_opens_partition(tmp_path):
    metadata = {"schema": release.RECEIPT_SCHEMA, "source": "g5", "tier": "T1", "stage": "traindev",
                "outputs": {SD.PARTITION_NAME: "a" * 64}, "counts": {"evaluation_rows": 0}}
    path = tmp_path / "g5/traindev/RECEIPT.json"
    pin = write_json(path, metadata)
    part = {"release_root": str(tmp_path), "receipt_sha256": pin}
    assert P._receipt("g5", part) == metadata
    assert not (path.parent / SD.PARTITION_NAME).exists()
    write_json(path, {**metadata, "stage": "test"})
    with pytest.raises(P.Phase2Error, match="altered or out-of-scope"):
        P._receipt("g5", part)


@pytest.fixture
def combined(tmp_path):
    assign = p3_split.assignment(p3_split.load_pinned(p3_split.pin_of_sha(P.SPLIT["sha256"])))
    rows, labels, fits, prompts = {}, {}, {}, {}
    for name, node in (("sweep1", "digits_mlp"), ("sweep2", "digits_mlp"), ("g5", "mlab_ogbn_arxiv")):
        rows[name], fits[name], records = [], [], []
        for split in ("train", "dev"):
            inst = next(k for k, v in assign.items() if v["node"] == node and v["split"] == split)
            for case in ("unique", "repeat") if split == "dev" else ("repeat",):
                candidate = case + ("sweep1" if name == "sweep1" and case == "unique" else "")
                row = {"proposal_id": f"{name}:{inst}:{candidate}", "node": node, "instance": inst,
                       "instance_seed": int(inst.split("__s")[1]), "source": name, "sigma_node": 0.2,
                       "memory_mode": "history" if name == "g5" else "none", "incumbent_hash": "start",
                       "candidate_hash": candidate, "features": {"x": 1.0}, "edit": {"x": 2}}
                pid = row["proposal_id"]
                meta = {"prompt_version": PROMPT_VERSION}
                tails = {}
                if name == "g5":
                    row.update(proposal_diff="+x", proposal_diff_sha256=digest(b"+x"))
                    meta = {"prompt_version": T1_PROMPT_VERSION, "diff": {"sha256": row["proposal_diff_sha256"]}}
                    tails = {"tails": "student_t", "nu": 5}
                label = {"proposal_id": pid, "node": node, "label_kind": "audit",
                         "delta_label": 0.1 if split == "train" else 0.3, "sigma_node": 0.2, "k_label": 5, **tails}
                rows[name].append(row)
                records.append(label)
                fits[name].append({**row, "split": split, "key": SD.dup_key(row), "weight": 1.0,
                                   "soft": SD.soft_target(label, row)})
                prompts[pid] = (DecisionPrompt(state="synthetic", proposal="edit", meta=meta), row["features"])
        labels[name] = P._Labels(records, {"kind": "g5_traindev_partition" if name == "g5" else "traindev_partition",
                                           "label_seeds": list(SD.LABEL_SEEDS)})
    spec = {"sources": {name: {"table_sha256": {}, "receipt_sha256": "a" * 64} for name in P.SOURCES}}
    authority = {"paper_commit": "a" * 40, "pinned_plan_sha256": "b" * 64, "protected_sha256": {}}

    def build(variant, fold="full"):
        out = tmp_path / f"{variant}-{fold.replace(':', '-')}"
        P._assemble(spec, "c" * 64, fold, variant, out, authority, rows, labels, fits, prompts)
        manifest, data_sha = P._json(out / "sft_data.json")
        return out, manifest, data_sha, P._data_rows(out, manifest)

    return build


def test_combined_variants_keep_the_same_predup_dev(combined):
    out, pooled, digest1, rows = combined("pooled")
    _, only, _, rows2 = combined("sweep2_only")
    assert pooled["phase2"]["predup_primary_sha256"] == only["phase2"]["predup_primary_sha256"]
    assert {r["corpus"] for r in rows2} == {"sweep2", "g5"}
    assert {r["corpus"] for r in rows} == set(P.SOURCES)
    assert [r["train_weight"] for r in rows if r["split"] == "train" and r["tier"] == "T0"] == [0.5, 0.5]
    assert all(r["prompt"]["meta"]["diff"] for r in rows if r["tier"] == "T1")
    assert all(r["split"] == "val_seen" for r in rows if r["split"] != "train" and r["corpus"] == "sweep1")
    assert [r for r in rows if r["tier"] == "T1"] == [r for r in rows2 if r["tier"] == "T1"]
    train, _, _ = P.load_training_data(out, digest1)
    assert sum(r["loss_weight"] for r in train) == pytest.approx(len(train))
    _, fold, _, fold_rows = combined("pooled", "suite:MLAgentBench")
    assert fold["phase2"]["held_out"] == ["mlab_ogbn_arxiv"]
    assert {r["tier"] for r in fold_rows} == {"T0"}


def test_suite_metrics_and_refusals(combined, tmp_path):
    out, _, data_sha, rows = combined("pooled")
    p = {r["proposal_id"]: r["y"] for r in rows if r["split"] == "val"}
    scores = {"data_sha256": data_sha, "arm": "kev-0.8b", "variant": "pooled", "fold": "full",
              "lr": 1e-5, "seed": 0, "checkpoint_sha256": "a" * 64, "selection_sha256": None,
              "calibration_sha256": None, "probabilities": p}
    path = tmp_path / "scores.json"

    def report(record):
        return P.suite_report(out, data_sha, path, write_json(path, record))

    result = report(scores)
    assert result["aggregate"]["n_train"] == 3 and result["aggregate"]["n_dev"] == 2
    assert result["aggregate"]["rps_skill"] == pytest.approx(1.0)
    assert set(result["suites"]) == {"MLAgentBench", "T0"}
    assert result["suites"]["MLAgentBench"]["interval_width_ratio"] == pytest.approx(1.0)
    assert result["suites"]["T0"]["ece_all_bins"] == pytest.approx(0.0)
    assert result["provenance"]["seed"] == 0 and result["dev_reporting"] == "uncalibrated"
    with pytest.raises(P.Phase2Error, match="omit primary dev"):
        report({**scores, "probabilities": {}})
    with pytest.raises(P.Phase2Error, match="prior selection"):
        report({**scores, "calibration_sha256": "b" * 64})
    with pytest.raises(P.Phase2Error, match="normalized"):
        report({**scores, "probabilities": {**p, next(iter(p)): [1] * 12}})
    with pytest.raises(P.Phase2Error, match="bind this run"):
        report({**scores, "fold": "node:digits_mlp"})
