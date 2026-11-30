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
        P.build_data(tmp_path, {"paper_commit": "a" * 40}, "b" * 64, "pooled", "full",
                     tmp_path / "out", tmp_path / "preflight.json")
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
    pytest.importorskip("torch")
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


def test_final_preflight_receipt_binds_exact_checkout_before_source_read(tmp_path, monkeypatch):
    note_path = "docs/r1/authorizations/trackp_p4_phase2_20261130.md"
    authority = {
        "published_main": "e" * 40, "paper_commit": "a" * 40, "pinned_plan_sha256": "b" * 64,
        "t1_release_published": True, "t1_release_committed": True,
        "protected_sha256": {release.G5_TAILS_AMENDMENT_PATH: "c" * 64},
    }
    spec_sha = "d" * 64
    spec = {"sources": {name: {"receipt_sha256": "f" * 64} for name in P.SOURCES}}
    receipt = {
        "schema": P.PREFLIGHT_SCHEMA, "label": "ENGINEERING_ONLY", "spec_sha256": spec_sha,
        "opened_label_files": 0, **authority,
        "metadata_receipt_probes": {name: {"receipt_sha256": "f" * 64, "partition_sha256": "a" * 64}
                                    for name in P.SOURCES},
    }
    path = tmp_path / "preflight.json"
    note = b""

    def write_note(preflight_sha):
        return (f"# Fixture\n\n```text\napproved: true\nphase: 2\npaper_commit: {authority['paper_commit']}\n"
                f"data_spec_sha256: {spec_sha}\nT1_train_dev_receipt_sha256: {'f' * 64}\n"
                f"phase2_second_guard_preflight_sha256: {preflight_sha}\nsigned_by: fixture\n```\n").encode()

    def fake_git(_root, *args):
        if args[:2] == ("remote", "get-url"):
            return b"https://github.com/dowlingwong/Agent_paper_B.git\n"
        if args[-1].endswith(note_path):
            return note
        if args[-1].endswith(release.G5_TAILS_AMENDMENT_PATH):
            return b"tail amendment"
        return b"synthetic plan"

    monkeypatch.setattr(P, "_git", fake_git)
    monkeypatch.setattr(release, "author_rows", lambda _: [
        (P.LAUNCH_ROW, f"Use the signed P.4 phase-2 authorization `{note_path}` (sha256 `{digest(note)}`).")])
    monkeypatch.setattr(release, "_committed", lambda *_: b"tail amendment")
    verified = []
    monkeypatch.setattr(release, "release_row", lambda *a, **kw: verified.append(a))
    monkeypatch.setattr(release, "split_v2_amendment", lambda *_: None)

    note = write_note(write_json(path, {**receipt, "paper_commit": "0" * 40}))
    with pytest.raises(P.Phase2Error, match="matching final-commit"):
        P._authorize(tmp_path, authority, spec_sha, spec, path)
    assert verified == []
    note = write_note(write_json(path, receipt))
    P._authorize(tmp_path, authority, spec_sha, spec, path)
    assert verified == [("T1", "traindev")]


from r1.tests.test_t1_g5_seal import world  # noqa: E402,F401


@pytest.fixture
def portable_tar(monkeypatch):
    monkeypatch.setenv("COPYFILE_DISABLE", "1")


def test_formal_builder_end_to_end_with_synthetic_released_rows(portable_tar, world, tmp_path, monkeypatch):
    from r1.c3 import dataset as D
    from r1.c3.arms import is_duplicate, is_noop
    from r1.c3.train import serialize
    from r1.tests import test_trackp_t1_prompt as fixture

    g5 = fixture.g5_table(world)
    node = fixture.NODE
    split_sha = P.SPLIT["sha256"]
    assign = p3_split.assignment(p3_split.load_pinned(p3_split.pin_of_sha(split_sha)))
    instances = [key for key, entry in assign.items() if entry["node"] == fixture.T0_NODE and entry["split"] != "test"][:8]
    if not any(assign[inst]["split"] == "dev" for inst in instances):
        instances.append(next(k for k, v in assign.items() if v["node"] == fixture.T0_NODE and v["split"] == "dev"))
    releases = tmp_path / "released-fixture"
    spec = {"paper_commit": "a" * 40, "sources": {}}
    monkeypatch.setattr(D, "noise_table", lambda *_: fixture.T0_NOISE)
    monkeypatch.setattr(D, "evidence_classification", lambda *a, **kw: None)
    monkeypatch.setattr(serialize, "pool_tokenizers", lambda **kw: fixture.TOKS)
    # Only publication and the immutable sweep-1 FEAT-ONE attestation are
    # substituted. Replay, receipt reading, table joins and prompts are real.
    monkeypatch.setattr(P, "_authority", lambda *_: {"paper_commit": "a" * 40, "pinned_plan_sha256": "b" * 64,
                                                     "protected_sha256": {}})
    monkeypatch.setattr(P, "_authorize", lambda *_: None)
    monkeypatch.setattr(P.P1, "check_receipt_table", lambda *a, **kw: {})
    common = {"split_sha256": split_sha}
    t1_row = {**common, "g1b_summaries": {node: {}}, "g5_tail_amendment_sha256": "c" * 64}
    monkeypatch.setattr(release, "release_row", lambda tier, stage, **kw: t1_row if tier == "T1" else common)

    def label(row):
        pid = row["proposal_id"]
        if is_noop(row):
            return {"proposal_id": pid, "node": row["node"], "label_kind": "rule_noop", "seeds": []}
        delta = 0.03
        return {"proposal_id": pid, "node": row["node"], "label_kind": "audit", "seeds": list(SD.LABEL_SEEDS),
                "delta_label": delta, "soft_parameters": {"sigma_node": row["sigma_node"], "delta_label": delta,
                                                         "k_label": len(SD.LABEL_SEEDS)}}

    def synthetic_index(directory, stamp):
        sweeps = []
        for mode in P.B.T0_MODES:
            batch = directory / mode
            for instance in instances:
                led = batch / "ledgers" / instance / "root_trials.jsonl"
                led.parent.mkdir(parents=True)
                led.write_text("".join(json.dumps(r) + "\n" for r in fixture._t0_ledger(instance)))
                write_json(batch / "roots" / f"{instance}.json", {"start_files": fixture.T0_START})
            manifest = batch / "manifest.json"
            write_json(manifest, {"nodes": [fixture.T0_NODE], "runs": 20,
                                  "instances": len(instances), "memory_mode": mode})
            sweeps.append({"memory_mode": mode, "out": str(batch), "manifest": str(manifest),
                           "ledgers": str(batch / "ledgers")})
        index = directory / "index.json"
        pin = write_json(index, {"schema": D.SWEEP_INDEX_SCHEMA, "written_utc": stamp, "runs": 20,
                                 "instances": len(instances), "sweeps": sweeps})
        return index, pin

    for name in P.SOURCES:
        if name == "g5":
            table, rows = g5["table"], g5["rows"]
            labels = [lab for lab in g5["labels"] if assign[lab["proposal_id"].split(":")[1]]["split"] != "test"]
            tail = t1_row
        else:
            index, index_sha = synthetic_index(tmp_path / name, "synth1" if name == "sweep1" else "synth2")
            table = tmp_path / f"{name}-table"
            D.build_from_sweep(index, table, paper_root=tmp_path)
            rows = D.load_table(table)
            labels = [label(r) for r in rows if not is_duplicate(r) and assign[r["instance"]]["split"] != "test"]
            tail = common
            if name == "sweep1":
                monkeypatch.setattr(P, "SWEEP1_INDEX_PATH", str(index))
                monkeypatch.setattr(P, "SWEEP1_INDEX_SHA", index_sha)
        names = ("proposals.jsonl", "build.json") if name == "g5" else ("proposals.jsonl", "build.json", "configs.json")
        pins = {file: SD.sha256_file(table / file) for file in names}
        partition = releases / name / "traindev" / SD.PARTITION_NAME
        partition.parent.mkdir(parents=True)
        partition.write_text("".join(json.dumps(lab) + "\n" for lab in labels))
        receipt = {"schema": release.RECEIPT_SCHEMA, "source": name, "tier": release.SOURCES[name],
                   "stage": "traindev", **tail, "counts": {"evaluation_rows": 0, "released_label_rows": len(labels)},
                   "inputs": {"proposals_sha256": pins["proposals.jsonl"],
                              "label_block_sha256": P.P1.SOURCE_BLOCK_SHA256},
                   "outputs": {SD.PARTITION_NAME: SD.sha256_file(partition)},
                   "integrity": {"completion": {"build_sha256": pins["build.json"]}}}
        spec["sources"][name] = {
            "table": str(table), "table_sha256": pins, "release_root": str(releases),
            "receipt_sha256": write_json(partition.parent / "RECEIPT.json", receipt),
        }
        if name == "sweep2":
            spec["sources"][name].update(index=str(index), index_sha256=index_sha)

    out = tmp_path / "phase2-out"
    result = P.build_data(tmp_path, spec, "d" * 64, "pooled", "full", out, tmp_path / "preflight.json")
    manifest, sha = P._json(out / "sft_data.json")
    rows = P._data_rows(out, manifest)
    assert result["manifest_sha256"] == sha
    assert not out.with_name(out.name + ".partial").exists()
    assert manifest["t1"]["diff_shown"] and set(row["corpus"] for row in rows) == set(P.SOURCES)
    assert {row["memory_mode"] for row in rows if row["tier"] == "T0"} == set(P.B.T0_MODES)
    assert any(row.get("train_weight") == 0.5 for row in rows)


def test_cli_reports_phase1_identity_refusal_as_stop(monkeypatch, tmp_path, capsys):
    def fail(*_args, **_kwargs):
        raise P.P1.P4Stop("FEAT-ONE mismatch")

    monkeypatch.setattr(P, "_spec", fail)
    with pytest.raises(SystemExit) as exc:
        P.main(["sft-data", "--spec", str(tmp_path / "spec.json"), "--preflight"])
    assert exc.value.code == 2
    assert "STOP: FEAT-ONE mismatch" in capsys.readouterr().err
