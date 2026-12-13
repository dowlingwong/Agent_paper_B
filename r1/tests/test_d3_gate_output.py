import json
from pathlib import Path
import re
import subprocess

import pytest

from r1.c3 import d3_gate_output as output, gate, p3_split, release
from r1.c3.d3_analysis import NODES, OFFLINE_ONLINE_ARMS, offline_online_agreement


def gate_input(run="primary", *, stop=False):
    names = gate.T0_NODES if run == "wdbc_sensitivity" else NODES
    nodes = []
    for index, name in enumerate(names):
        n_test = 8 if stop or index == 0 else 9
        a2 = 1 if run == "dup_secondary" else 2
        nodes.append({
            "node": name, "tier": "T0", "suite": None, "delta_n": 0.5,
            "train": {"instance_ids": ["train"], "oracle": [5], "A2": [2]},
            "dev": {"instance_ids": ["dev"], "oracle": [5], "A2": [2]},
            "test": {"instance_ids": [f"test{i}" for i in range(n_test)],
                     "oracle": [10] * n_test, "A2": [a2] * n_test,
                     "A3": [4] * n_test, "A5": [6] * n_test},
        })
    return {"schema": gate.INPUT_SCHEMA, "split": gate.SPLIT, "t0_nodes": list(names), "nodes": nodes}


def synthetic_release_plan(*, t0_split=None, t1_split=None):
    """Fabricated PLAN rows parsed by the production release-row grammar."""
    common = {
        "prereg": "1" * 64,
        "commit": "3" * 40,
        "arms_path": "docs/r1/arms_frozen/ARMS.md",
        "arms": "4" * 64,
    }
    t0 = release.row_text("T0", "test", split=t0_split or p3_split.P3_SPLIT_SHA256, **common)
    t1 = release.row_text("T1", "test", split=t1_split or p3_split.P3_SPLIT_V2_SHA256, **common)
    plan = (
        "## 10. Open decisions\n\n"
        "### 12 December 2026 (c) — First test release: T0 and T1 (author)\n\n"
        "| ID | Decision |\n|---|---|\n"
        f"| {release.ROWS[('T0', 'test')]} | {t0} |\n"
        f"| {release.ROWS[('T1', 'test')]} | {t1} |\n"
    )
    return plan, release.author_rows(plan)


def parsed_release_rows():
    _, rows = synthetic_release_plan()
    out = {}
    for tier in ("T0", "T1"):
        row_id = release.ROWS[(tier, "test")]
        text = next(text for key, text in rows if key == row_id)
        match = re.fullmatch(release.row_pattern(tier, "test"), text)
        assert match is not None
        out[tier] = {
            "row_id": row_id,
            "decision_sha256": output._sha(text.encode("utf-8")),
            "arms_frozen_path": match.group("arms_path"),
            "arms_frozen_sha256": match.group("arms"),
            "prereg_sha256": match.group("prereg"),
            "builder_sha256": "b" * 64,
            "gate_sha256": "c" * 64,
            "split_sha256": match.group("split"),
        }
    return out


def minimal_parser_repo(tmp_path: Path, plan: str) -> Path:
    (tmp_path / "docs/r1").mkdir(parents=True)
    (tmp_path / "docs/r1/PLAN.md").write_text(plan, encoding="utf-8")
    subprocess.run(["git", "-C", str(tmp_path), "init", "-q"], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "add", "docs/r1/PLAN.md"], check=True)
    subprocess.run(
        ["git", "-C", str(tmp_path), "-c", "user.name=synthetic", "-c",
         "user.email=synthetic@example.invalid", "commit", "-q", "-m", "synthetic PLAN"],
        check=True,
    )
    return tmp_path


@pytest.fixture
def checkout(monkeypatch, tmp_path):
    monkeypatch.setattr(output, "REPO", tmp_path)
    record = {"t0_nodes": list(NODES), "t1": {"suites": {}}, "split_file": p3_split.SPLIT_FILES[2]}
    row = dict.fromkeys(output.BUILD_PINS, "d" * 64)
    row.update(gate_sha256=gate.gate_file_sha256(), split_sha256=p3_split.P3_SPLIT_SHA256)
    monkeypatch.setattr(output, "_release_record", lambda: (record, row))
    monkeypatch.setattr(output.analysis_guard, "require_d8_confirmation", lambda: None)
    receipt_pins, release_roots = {}, {}
    for source in ("sweep1", "sweep2", "g5"):
        relative = f"receipts/{source}.json"
        committed = tmp_path / relative
        committed.parent.mkdir(parents=True, exist_ok=True)
        raw = (json.dumps({"source": source, "stage": "test"}) + "\n").encode("utf-8")
        committed.write_bytes(raw)
        release_root = tmp_path.parent / f"{tmp_path.name}-{source}-release"
        host = release_root / source / "test" / "RECEIPT.json"
        host.parent.mkdir(parents=True, exist_ok=True)
        host.write_bytes(raw)
        release_roots[source] = str(release_root)
        receipt_pins[source] = {"path": str(host), "sha256": output._sha(raw)}
    monkeypatch.setattr(output, "RECEIPT_PINS", {
        source: {"path": f"receipts/{source}.json", "sha256": pin["sha256"]}
        for source, pin in receipt_pins.items()
    })
    prediction_files = {}
    for arm in ("A3", "A5"):
        path = tmp_path / f"{arm}-predictions.json"
        payload = {"schema": "r1_c3_arm_predictions/v1", "predictions": {}}
        if arm == "A3":
            payload["arm"] = arm
        path.write_text(json.dumps(payload) + "\n", encoding="utf-8")
        prediction_files[arm] = str(path)
    monkeypatch.setattr(output, "PREDICTION_PINS", {
        arm: output._sha(Path(path).read_bytes()) for arm, path in prediction_files.items()
    })
    # The fixtures provide bytes standing in for the step-6 commit in utility tests.
    monkeypatch.setattr(release, "_committed", lambda relative: (tmp_path / relative).read_bytes())
    def published(command, ref, *args):
        if command == "fetch":
            return b""
        if command == "ls-tree":
            relative = args[-1]
            if relative == (output.CAPTURE_ROOT / "primary").as_posix() and (tmp_path / relative).exists():
                return b"primary"
            return b""
        return (tmp_path / ref.split(":", 1)[1]).read_bytes()

    monkeypatch.setattr(release, "_git", published)
    monkeypatch.setattr(output, "load_noise", lambda _: {n: {"sigma_node": 2, "delta_n": 0.5} for n in NODES})
    monkeypatch.setattr(output, "_preflight_tables", lambda *args: None)
    monkeypatch.setattr(release, "builder_source", lambda *args: None)
    monkeypatch.setattr(output, "_gate_noise", lambda record: {})
    return tmp_path


def release_root(root: Path, source: str) -> Path:
    return root.parent / f"{root.name}-{source}-release"


def host_receipt(root: Path, source: str) -> Path:
    return release_root(root, source) / source / "test" / "RECEIPT.json"


def supplied_pins(root: Path):
    receipts = {source: {"path": str(host_receipt(root, source)), "sha256": pin["sha256"]}
                for source, pin in output.RECEIPT_PINS.items()}
    prediction_files = {arm: str(root / f"{arm}-predictions.json") for arm in ("A3", "A5")}
    release_roots = {source: str(release_root(root, source)) for source in ("sweep1", "sweep2", "g5")}
    return receipts, prediction_files, release_roots


def write_prediction_files(root: Path, predictions: dict) -> dict:
    files = {}
    for arm in ("A3", "A5"):
        path = root / f"{arm}-predictions.json"
        payload = {"schema": "r1_c3_arm_predictions/v1", "predictions": predictions[arm]}
        if arm == "A3":
            payload["arm"] = arm
        path.write_text(json.dumps(payload) + "\n", encoding="utf-8")
        files[arm] = str(path)
        output.PREDICTION_PINS[arm] = output._sha(path.read_bytes())
    return files


def stage(root: Path, monkeypatch, *, primary_stop=False):
    def build(sources, predictions, noise, *, primary_t0, t1, split_path):
        assert primary_t0 == list(NODES)
        assert split_path == root / p3_split.V2_REL
        return {run: (gate_input(run, stop=primary_stop and run == "primary"), {}) for run in output.RUNS}

    monkeypatch.setattr(output.gate_input_builder, "runs", build)
    receipts, prediction_files, release_roots = supplied_pins(root)
    output.stage_inputs(table_dirs=release_roots, receipt_pins=receipts, prediction_files=prediction_files,
                        release_roots=release_roots)
    return root / output.STAGING_ROOT


def capture_all(root, monkeypatch, *, primary_stop=False):
    stage(root, monkeypatch, primary_stop=primary_stop)
    for run in output.RUNS:
        if primary_stop and run == "primary":
            with pytest.raises(gate.GateStop, match="no node is IQM-eligible"):
                output.capture(run)
        else:
            output.capture(run)


def test_release_record_accepts_real_t0_v1_t1_v2_rows():
    record, row = output._release_record()
    assert row["split_sha256"] == p3_split.P3_SPLIT_SHA256
    assert record["split_file"] == p3_split.SPLIT_FILES[2]


def test_release_parser_and_wrapper_accept_mixed_t0_v1_t1_v2_rows():
    rows = parsed_release_rows()
    output._validate_release_rows(rows["T0"], rows["T1"])


@pytest.mark.parametrize("tier,split", [
    ("T0", p3_split.P3_SPLIT_V2_SHA256),
    ("T1", p3_split.P3_SPLIT_SHA256),
    ("T0", "0" * 64),
    ("T1", "0" * 64),
])
def test_release_wrapper_refuses_wrong_tier_or_split_hash(tier, split):
    rows = parsed_release_rows()
    rows[tier]["split_sha256"] = split
    with pytest.raises(ValueError, match="must bind T0 P3 v1 and T1 P3 v2"):
        output._validate_release_rows(rows["T0"], rows["T1"])


@pytest.mark.parametrize("case,match", [
    ("missing", "absent"),
    ("duplicate", "not unique"),
    ("wrong_tier", "exact release text"),
])
def test_real_release_parser_refuses_missing_duplicate_and_wrong_tier(tmp_path, case, match):
    plan, _ = synthetic_release_plan()
    row = next(text for key, text in release.author_rows(plan) if key == release.ROWS[("T0", "test")])
    if case == "missing":
        plan = plan.replace(f"| {release.ROWS[('T0', 'test')]} | {row} |\n", "")
    elif case == "duplicate":
        plan = plan.replace(f"| {release.ROWS[('T0', 'test')]} | {row} |\n",
                            f"| {release.ROWS[('T0', 'test')]} | {row} |\n" * 2)
    else:
        wrong = next(text for key, text in release.author_rows(plan) if key == release.ROWS[("T1", "test")])
        plan = plan.replace(f"| {release.ROWS[('T0', 'test')]} | {row} |",
                            f"| {release.ROWS[('T0', 'test')]} | {wrong} |")
    root = minimal_parser_repo(tmp_path, plan)
    with pytest.raises(release.ReleaseStop, match=match):
        release.release_row("T0", "test", root=root)


def test_release_record_refuses_stale_published_row(monkeypatch):
    original = release._git

    def stale_published(*args, **kwargs):
        data = original(*args, **kwargs)
        if args == ("show", "refs/remotes/origin/main:docs/r1/PLAN.md"):
            return data.replace(b"the test label blocks", b"the test label blocks ", 1)
        return data

    monkeypatch.setattr(release, "_git", stale_published)
    with pytest.raises(ValueError, match="must match the unique author row"):
        output._release_record()


def test_plan_preflights_full_receipts_before_builder_source():
    plan = (Path(__file__).resolve().parents[2] /
            "docs/r1/proposals/C3_GATE_C1_READ_EXECUTION_PLAN_20261212.md").read_text(encoding="utf-8")
    template = plan.split("### 3.3")[1].split("```bash")[1].split("```")[0]
    assert "d3_gate_output.stage_inputs(" in template and "table_dirs=" in template
    assert "release.builder_source(" not in template and "load_noise(" not in template
    assert "de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c" in plan
    assert "aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604" in plan


def test_stage_refuses_wrong_receipt_bytes_before_builder(checkout, monkeypatch):
    def forbid(*args, **kwargs):
        pytest.fail("builder must not run before receipt verification")

    monkeypatch.setattr(output.gate_input_builder, "runs", forbid)
    receipts, prediction_files, release_roots = supplied_pins(checkout)
    host = host_receipt(checkout, "sweep1")
    host.write_text("{}\n", encoding="utf-8")
    with pytest.raises(ValueError, match="test RECEIPT.json differs from the plan pin"):
        output.stage_inputs(table_dirs=release_roots, receipt_pins=receipts, prediction_files=prediction_files,
                        release_roots=release_roots)
    assert not (checkout / output.STAGING_ROOT).exists()


def test_stage_refuses_committed_receipt_copy_mismatch_before_builder(checkout, monkeypatch):
    def forbid(*args, **kwargs):
        pytest.fail("builder must not run before the committed receipt comparison")

    monkeypatch.setattr(output.gate_input_builder, "runs", forbid)
    receipts, prediction_files, release_roots = supplied_pins(checkout)
    committed = checkout / output.RECEIPT_PINS["sweep1"]["path"]
    committed.write_text("{}\n", encoding="utf-8")
    with pytest.raises(ValueError, match="committed test receipt differs from the staged receipt"):
        output.stage_inputs(table_dirs=release_roots, receipt_pins=receipts, prediction_files=prediction_files,
                        release_roots=release_roots)
    assert not (checkout / output.STAGING_ROOT).exists()


def test_stage_refuses_wrong_prediction_pin_before_builder(checkout, monkeypatch):
    def forbid(*args, **kwargs):
        pytest.fail("builder must not run before prediction verification")

    monkeypatch.setattr(output.gate_input_builder, "runs", forbid)
    receipts, prediction_files, release_roots = supplied_pins(checkout)
    Path(prediction_files["A3"]).write_text("{}\n", encoding="utf-8")
    with pytest.raises(ValueError, match="prediction file differs from the frozen pin"):
        output.stage_inputs(table_dirs=release_roots, receipt_pins=receipts, prediction_files=prediction_files,
                        release_roots=release_roots)
    assert not (checkout / output.STAGING_ROOT).exists()


def test_stage_refuses_committed_receipt_as_host_path(checkout, monkeypatch):
    def forbid(*args, **kwargs):
        pytest.fail("builder must not run after a host-path refusal")

    monkeypatch.setattr(output.gate_input_builder, "runs", forbid)
    receipts, prediction_files, release_roots = supplied_pins(checkout)
    receipts["sweep1"]["path"] = str(checkout / output.RECEIPT_PINS["sweep1"]["path"])
    with pytest.raises(ValueError, match="committed receipt copy cannot serve"):
        output.stage_inputs(table_dirs=release_roots, receipt_pins=receipts, prediction_files=prediction_files,
                            release_roots=release_roots)
    assert not (checkout / output.STAGING_ROOT).exists()


def test_stage_refuses_host_receipt_outside_declared_root(checkout, monkeypatch):
    def forbid(*args, **kwargs):
        pytest.fail("builder must not run after a release-root refusal")

    monkeypatch.setattr(output.gate_input_builder, "runs", forbid)
    receipts, prediction_files, release_roots = supplied_pins(checkout)
    receipts["sweep2"]["path"] = str(host_receipt(checkout, "sweep1"))
    with pytest.raises(ValueError, match="host receipt path must be"):
        output.stage_inputs(table_dirs=release_roots, receipt_pins=receipts, prediction_files=prediction_files,
                            release_roots=release_roots)
    assert not (checkout / output.STAGING_ROOT).exists()


def test_prediction_files_accept_documented_a5_predict_only_shape(checkout):
    _receipts, prediction_files, _release_roots = supplied_pins(checkout)
    predictions, hashes = output._prediction_files(prediction_files)
    assert predictions == {"A3": {}, "A5": {}}
    assert hashes == output.PREDICTION_PINS


def test_stage_refuses_prediction_schema_even_with_matching_hash(checkout, monkeypatch):
    def forbid(*args, **kwargs):
        pytest.fail("builder must not run after a prediction-schema refusal")

    monkeypatch.setattr(output.gate_input_builder, "runs", forbid)
    receipts, prediction_files, release_roots = supplied_pins(checkout)
    path = Path(prediction_files["A3"])
    path.write_text(json.dumps({"schema": "wrong", "arm": "A3", "predictions": {}}) + "\n",
                    encoding="utf-8")
    output.PREDICTION_PINS["A3"] = output._sha(path.read_bytes())
    with pytest.raises(ValueError, match="wrong schema or arm"):
        output.stage_inputs(table_dirs=release_roots, receipt_pins=receipts, prediction_files=prediction_files,
                            release_roots=release_roots)
    assert not (checkout / output.STAGING_ROOT).exists()


def test_stage_refuses_already_published_step5_before_builder(checkout, monkeypatch):
    def forbid(*args, **kwargs):
        pytest.fail("builder must not run after a published-step5 refusal")

    monkeypatch.setattr(output.gate_input_builder, "runs", forbid)
    original = release._git
    def published(command, *args, **kwargs):
        if command == "ls-tree" and args[-1] == output.STAGING_ROOT.as_posix():
            return b"build.json"
        return original(command, *args, **kwargs)
    monkeypatch.setattr(release, "_git", published)
    receipts, prediction_files, release_roots = supplied_pins(checkout)
    with pytest.raises(FileExistsError, match="already exists on published main"):
        output.stage_inputs(table_dirs=release_roots, receipt_pins=receipts, prediction_files=prediction_files,
                            release_roots=release_roots)
    assert not (checkout / output.STAGING_ROOT).exists()


def test_stage_refuses_missing_receipt_pin_before_builder(checkout, monkeypatch):
    def forbid(*args, **kwargs):
        pytest.fail("builder must not run before receipt-set verification")

    monkeypatch.setattr(output.gate_input_builder, "runs", forbid)
    receipts, prediction_files, release_roots = supplied_pins(checkout)
    del receipts["g5"]
    with pytest.raises(ValueError, match="exactly sweep1, sweep2 and g5"):
        output.stage_inputs(table_dirs=release_roots, receipt_pins=receipts, prediction_files=prediction_files,
                        release_roots=release_roots)
    assert not (checkout / output.STAGING_ROOT).exists()


def test_stage_refuses_duplicate_receipt_key_before_builder(checkout, monkeypatch):
    def forbid(*args, **kwargs):
        pytest.fail("builder must not run before duplicate-key verification")

    monkeypatch.setattr(output.gate_input_builder, "runs", forbid)
    receipts, prediction_files, release_roots = supplied_pins(checkout)
    path = checkout / output.RECEIPT_PINS["sweep1"]["path"]
    raw = b'{"source":"sweep1","source":"sweep2","stage":"test"}\n'
    path.write_bytes(raw)
    host = host_receipt(checkout, "sweep1")
    host.write_bytes(raw)
    output.RECEIPT_PINS["sweep1"]["sha256"] = output._sha(raw)
    receipts["sweep1"]["sha256"] = output.RECEIPT_PINS["sweep1"]["sha256"]
    with pytest.raises(ValueError, match="duplicate"):
        output.stage_inputs(table_dirs=release_roots, receipt_pins=receipts, prediction_files=prediction_files,
                        release_roots=release_roots)
    assert not (checkout / output.STAGING_ROOT).exists()


def test_stage_refuses_wrong_receipt_tier_before_builder(checkout, monkeypatch):
    def forbid(*args, **kwargs):
        pytest.fail("builder must not run before receipt source/stage verification")

    monkeypatch.setattr(output.gate_input_builder, "runs", forbid)
    receipts, prediction_files, release_roots = supplied_pins(checkout)
    path = checkout / output.RECEIPT_PINS["g5"]["path"]
    raw = b'{"source":"sweep2","stage":"test"}\n'
    path.write_bytes(raw)
    host = host_receipt(checkout, "g5")
    host.write_bytes(raw)
    output.RECEIPT_PINS["g5"]["sha256"] = output._sha(raw)
    receipts["g5"]["sha256"] = output.RECEIPT_PINS["g5"]["sha256"]
    with pytest.raises(ValueError, match="g5: test receipt source/stage mismatch"):
        output.stage_inputs(table_dirs=release_roots, receipt_pins=receipts, prediction_files=prediction_files,
                        release_roots=release_roots)
    assert not (checkout / output.STAGING_ROOT).exists()


def test_stage_partial_write_is_preserved_and_second_invocation_refused(checkout, monkeypatch):
    receipts, prediction_files, release_roots = supplied_pins(checkout)

    def build(sources, predictions, noise, *, primary_t0, t1, split_path):
        return {run: (gate_input(run), {}) for run in output.RUNS}

    monkeypatch.setattr(output.gate_input_builder, "runs", build)
    original_open = Path.open

    def interrupted(path, *args, **kwargs):
        if path.name == output.BUILD_RECEIPT and path.parent == checkout / output.STAGING_ROOT:
            raise OSError("synthetic interruption before build receipt")
        return original_open(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", interrupted)
    with pytest.raises(OSError, match="synthetic interruption"):
        output.stage_inputs(table_dirs=release_roots, receipt_pins=receipts, prediction_files=prediction_files,
                        release_roots=release_roots)
    staged = checkout / output.STAGING_ROOT
    assert all((staged / f"{run}.json").exists() for run in output.RUNS)
    assert not (staged / output.BUILD_RECEIPT).exists()
    monkeypatch.setattr(Path, "open", original_open)
    with pytest.raises(FileExistsError, match="already exists"):
        output.stage_inputs(table_dirs=release_roots, receipt_pins=receipts, prediction_files=prediction_files,
                        release_roots=release_roots)


def test_capture_retains_exact_stdout_and_excludes_a_second_launch(checkout, monkeypatch, capsys):
    staged = stage(checkout, monkeypatch) / "primary.json"
    assert gate.main([str(staged)]) == 0
    expected = capsys.readouterr().out.encode("utf-8")
    actual_main = gate.main
    calls = []

    def record_main(args):
        calls.append(args)
        return actual_main(args)

    monkeypatch.setattr(gate, "main", record_main)
    output.capture("primary")
    saved = checkout / output.CAPTURE_ROOT / "primary"
    assert calls == [[str(saved / output.INPUT_NAME)]]
    assert (saved / output.REPORT_NAME).read_bytes() == expected
    assert (saved / output.MANIFEST_NAME).read_bytes() == output._manifest(
        {output.INPUT_NAME: staged.read_bytes(), output.REPORT_NAME: expected})
    assert capsys.readouterr().out == ""
    with pytest.raises(FileExistsError):
        output.capture("primary")
    assert len(calls) == 1


def test_capture_secondary_requires_published_primary(checkout, monkeypatch):
    stage(checkout, monkeypatch)
    def forbid(*args, **kwargs):
        pytest.fail("secondary capture must not run before primary is published")
    monkeypatch.setattr(gate, "main", forbid)
    with pytest.raises(ValueError, match="primary capture must be published"):
        output.capture("dup_secondary")
    assert not (checkout / output.CAPTURE_ROOT / "dup_secondary").exists()


def test_utility_uses_only_primary_test_means_in_sigma_units(checkout, monkeypatch):
    capture_all(checkout, monkeypatch)

    def forbid(*args):
        pytest.fail("utility must not run the gate, bootstrap or Holm again")

    for name in ("main", "_evaluate", "_bootstrap", "_holm_decision"):
        monkeypatch.setattr(gate, name, forbid)
    output.write_utility()
    path = checkout / output.UTILITY_PATH
    artifact = json.loads(path.read_bytes())
    utility = artifact[output.UTILITY_KEY]
    assert utility == {arm: dict.fromkeys(NODES, idx) for idx, arm in enumerate(OFFLINE_ONLINE_ARMS, start=1)}
    # The first node was below the test floor and its descriptive point still belongs in the table.
    assert offline_online_agreement(utility, utility)["mean_kendall_tau"] == 1.0
    assert artifact["unit"] == "sigma_node"
    assert artifact["gate_statistical_stop"] is False
    assert (path.parent / output.MANIFEST_NAME).read_bytes() == output._manifest({path.name: path.read_bytes()})
    with pytest.raises(FileExistsError):
        output.write_utility()


def test_statistical_stop_carries_point_rows_without_a_verdict(checkout, monkeypatch):
    capture_all(checkout, monkeypatch, primary_stop=True)
    saved = checkout / output.CAPTURE_ROOT / "primary"
    assert (saved / output.REPORT_NAME).read_bytes() == b""
    assert b"no node is IQM-eligible" in (saved / output.STOP_NAME).read_bytes()
    output.write_utility()
    artifact = json.loads((checkout / output.UTILITY_PATH).read_bytes())
    assert artifact["gate_statistical_stop"] is True
    assert "verdict" not in artifact
    assert artifact[output.UTILITY_KEY]["A2"] == dict.fromkeys(NODES, 1)


def test_utility_requires_all_step6_captures(checkout, monkeypatch):
    stage(checkout, monkeypatch)
    output.capture("primary")
    with pytest.raises(FileNotFoundError):
        output.write_utility()
    assert not (checkout / output.UTILITY_PATH).exists()


@pytest.mark.parametrize("rebuild_manifest", [False, True])
def test_utility_refuses_modified_primary_report(checkout, monkeypatch, rebuild_manifest):
    capture_all(checkout, monkeypatch)
    saved = checkout / output.CAPTURE_ROOT / "primary"
    input_bytes = (saved / output.INPUT_NAME).read_bytes()
    report = json.loads((saved / output.REPORT_NAME).read_bytes())
    report["nodes"][NODES[0]]["poi_A3"] = 0.7
    changed = json.dumps(report).encode("utf-8")
    (saved / output.REPORT_NAME).write_bytes(changed)
    if rebuild_manifest:
        (saved / output.MANIFEST_NAME).write_bytes(
            output._manifest({output.INPUT_NAME: input_bytes, output.REPORT_NAME: changed}))
    match = "differs from the input" if rebuild_manifest else "differ from SHA256SUMS"
    with pytest.raises(ValueError, match=match):
        output.write_utility()
    assert not (checkout / output.UTILITY_PATH).exists()


def test_invalid_stdout_is_preserved_without_a_manifest(checkout, monkeypatch):
    stage(checkout, monkeypatch)
    def invalid_report(_):
        print('{"schema": "r1_d8_gate_result/v3.1"}')
        return 0

    monkeypatch.setattr(gate, "main", invalid_report)
    with pytest.raises(ValueError, match="stdout does not have the v3.1 report fields"):
        output.capture("primary")
    saved = checkout / output.CAPTURE_ROOT / "primary"
    assert (saved / output.REPORT_NAME).exists()
    assert not (saved / output.MANIFEST_NAME).exists()


def test_capture_refuses_sealed_alias_before_opening(checkout, monkeypatch):
    staging = stage(checkout, monkeypatch)
    sealed = checkout / "r1_sealed" / "input.json"
    sealed.parent.mkdir()
    alias = staging / "primary.json"
    alias.rename(staging / "original.json")
    alias.symlink_to(sealed)
    with pytest.raises(RuntimeError, match="r1_sealed"):
        output.capture("primary")
    assert not (checkout / output.CAPTURE_ROOT).exists()


def test_capture_checks_releases_before_opening_the_input(tmp_path, monkeypatch):
    monkeypatch.setattr(output, "REPO", tmp_path)
    monkeypatch.setattr(output, "_fetch_origin", lambda: None)
    staged = tmp_path / output.STAGING_ROOT / "primary.json"
    read_bytes = Path.read_bytes

    def no_staged_read(path):
        assert path != staged
        return read_bytes(path)

    def missing_row(tier, stage_name):
        assert stage_name == "test"
        if tier == "T1":
            raise release.ReleaseStop("test release missing")
        return {}

    monkeypatch.setattr(Path, "read_bytes", no_staged_read)
    monkeypatch.setattr(release, "release_row", missing_row)
    with pytest.raises(release.ReleaseStop, match="test release missing"):
        output.capture("primary")
    assert not (tmp_path / output.CAPTURE_ROOT).exists()


def test_capture_refuses_valid_full_input_substituted_for_primary(checkout, monkeypatch):
    staged = stage(checkout, monkeypatch)
    (staged / "primary.json").write_bytes((staged / "dup_secondary.json").read_bytes())
    with pytest.raises(ValueError, match="differs from the named builder export hash"):
        output.capture("primary")
    assert not (checkout / output.CAPTURE_ROOT).exists()


def test_stage_serializes_named_outputs_of_the_real_builder(checkout, monkeypatch):
    from r1.tests.test_gate_input_builder import _first, _world

    sources, predictions, noise = _world()
    node = NODES[0]
    train = next(row for row in sources[0].rows if row["instance"] == _first(node, "train"))
    test = next(row for row in sources[0].rows
                if row["instance"] == _first(node, "test") and not row["noop"] and not row["duplicate"])
    for key in ("incumbent_hash", "candidate_hash"):
        test[key] = train[key]
    split = checkout / p3_split.V2_REL
    split.parent.mkdir(parents=True)
    split.write_bytes(p3_split.render(p3_split.build(version=2)))
    sources.append(output.gate_input_builder.Source("g5", []))
    expected = output.gate_input_builder.runs(sources, predictions, noise, primary_t0=NODES, split_path=split)
    assert expected["primary"][0] != expected["dup_secondary"][0]
    receipts, prediction_files, release_roots = supplied_pins(checkout)
    write_prediction_files(checkout, predictions)
    monkeypatch.setattr(output, "_gate_noise", lambda record: noise)
    by_name = {s.name: s for s in sources}
    monkeypatch.setattr(release, "builder_source", lambda root, name, table: by_name.get(
        name, output.gate_input_builder.Source(name, [])))
    output.stage_inputs(table_dirs=release_roots, receipt_pins=receipts, prediction_files=prediction_files,
                        release_roots=release_roots)
    root = checkout / output.STAGING_ROOT
    receipt = json.loads((root / output.BUILD_RECEIPT).read_bytes())
    assert receipt["pins"]["split_sha256"] == output.SPLIT_PINS
    assert receipt["receipts"] == output.RECEIPT_PINS
    assert receipt["predictions"] == output.PREDICTION_PINS
    for name, (gate_input, builder_report) in expected.items():
        raw = (root / f"{name}.json").read_bytes()
        assert json.loads(raw) == gate_input
        assert receipt["inputs"][name] == output._sha(raw)
        assert receipt["reports"][name] == json.loads(output._encode(builder_report))


def test_stage_real_builder_accepts_mixed_t0_v1_t1_v2_inputs(checkout, monkeypatch):
    from r1.c3 import gate_input_builder as builder
    from r1.tests.test_gate_input_builder import ASSIGN, _evaluation, _label, _row, _world

    sources, predictions, noise = _world()
    rows = []
    for instance, assignment in ASSIGN.items():
        if assignment["node"] != "mlab_cifar10":
            continue
        seed = int(instance.rsplit("__s", 1)[1])
        rows.extend(_row("mlab_cifar10", seed, "none", t, src="g5") for t in range(2, 6))
    labels = [_label(row, k=3, seeds=builder.D3_LABEL_SEEDS) for row in rows]
    evaluations = [_evaluation(row, seeds=builder.D3_EVALUATION_SEEDS) for row in rows]
    for row in rows:
        for arm in ("A3", "A5"):
            predictions[arm][row["proposal_id"]] = [1 / 12] * 12
    sources.append(builder.Source("g5", rows, labels, evaluations,
                                  split_sha256=p3_split.P3_SPLIT_V2_SHA256))
    noise["mlab_cifar10"] = {"sigma_node": 0.01, "delta_n": 0.003}
    record = {
        "t0_nodes": list(NODES),
        "t1": {"suites": {"mlab_cifar10": "MLAgentBench"}, "modes": ["none"], "d3_k6": True},
        "split_file": p3_split.SPLIT_FILES[2],
    }
    row = dict.fromkeys(output.BUILD_PINS, "d" * 64)
    row.update(gate_sha256=gate.gate_file_sha256(), split_sha256=p3_split.P3_SPLIT_SHA256)
    monkeypatch.setattr(output, "_release_record", lambda: (record, row))
    split = checkout / p3_split.V2_REL
    split.parent.mkdir(parents=True)
    split.write_bytes(p3_split.render(p3_split.build(version=2)))
    receipts, prediction_files, release_roots = supplied_pins(checkout)
    write_prediction_files(checkout, predictions)
    monkeypatch.setattr(output, "_gate_noise", lambda record: noise)
    by_name = {s.name: s for s in sources}
    monkeypatch.setattr(release, "builder_source", lambda root, name, table: by_name.get(
        name, output.gate_input_builder.Source(name, [])))
    output.stage_inputs(table_dirs=release_roots, receipt_pins=receipts, prediction_files=prediction_files,
                        release_roots=release_roots)
    primary = json.loads((checkout / output.STAGING_ROOT / "primary.json").read_bytes())
    nodes = {node["node"]: node for node in primary["nodes"]}
    assert set(NODES) <= set(nodes)
    assert nodes["mlab_cifar10"]["tier"] == "T1"
    assert nodes["mlab_cifar10"]["suite"] == "MLAgentBench"
    receipt = json.loads((checkout / output.STAGING_ROOT / output.BUILD_RECEIPT).read_bytes())
    assert receipt["pins"]["split_sha256"] == output.SPLIT_PINS


def test_capture_refuses_relaunch_from_checkout_before_published_capture(checkout, monkeypatch):
    stage(checkout, monkeypatch)
    commands = []
    def published(*args):
        commands.append(args)
        return b"published capture\n"

    monkeypatch.setattr(release, "_git", published)
    with pytest.raises(FileExistsError, match="exists on published main"):
        output.capture("primary")
    assert commands[0] == ("fetch", "origin")
    assert not (checkout / output.CAPTURE_ROOT).exists()


def test_capture_refuses_second_checkout_after_published_capture(checkout, monkeypatch):
    stage(checkout, monkeypatch)
    second = checkout / "second-checkout"
    second.mkdir()
    monkeypatch.setattr(output, "REPO", second)

    def published(*args):
        if args[0] == "fetch":
            return b""
        if args[0] == "ls-tree":
            return b"published capture\n"
        raise AssertionError(f"unexpected git command: {args}")

    monkeypatch.setattr(release, "_git", published)
    with pytest.raises(FileExistsError, match="exists on published main"):
        output.capture("primary")
    assert not (second / output.CAPTURE_ROOT).exists()


def test_capture_refuses_unpublished_stage_bytes(checkout, monkeypatch):
    stage(checkout, monkeypatch)
    publish = release._git
    monkeypatch.setattr(release, "_git", lambda *args: publish(*args) if args[0] != "show" else b"other bytes")
    with pytest.raises(ValueError, match="differ from published main"):
        output.capture("primary")
    assert not (checkout / output.CAPTURE_ROOT).exists()


def test_capture_refuses_utf8_bom_before_creating_attempt(checkout, monkeypatch):
    stage_root = stage(checkout, monkeypatch)
    path = stage_root / "primary.json"
    data = b"\xef\xbb\xbf" + path.read_bytes()
    path.write_bytes(data)
    receipt = stage_root / output.BUILD_RECEIPT
    index = json.loads(receipt.read_bytes())
    index["inputs"]["primary"] = output._sha(data)
    receipt.write_bytes(output._encode(index))
    with pytest.raises(ValueError, match="UTF-8 BOM"):
        output.capture("primary")
    assert not (checkout / output.CAPTURE_ROOT).exists()


@pytest.mark.parametrize("field", ["node_counts", "lower_iqm_gap_closed"])
def test_capture_refuses_malformed_nested_report(checkout, monkeypatch, field):
    stage(checkout, monkeypatch)
    load = gate.load_and_evaluate

    def malformed(path):
        report = load(path)
        if field == "node_counts":
            report[field] = "wrong type"
        else:
            del report["arms"]["A3"][field]
        return report

    monkeypatch.setattr(gate, "load_and_evaluate", malformed)
    with pytest.raises(ValueError, match="metadata differs|differs from the v3.1 report schema"):
        output.capture("primary")
    assert not (checkout / output.CAPTURE_ROOT / "primary" / output.MANIFEST_NAME).exists()

def test_real_gate_noise_published_roster():
    record, _ = output._release_record()
    noise = output._gate_noise(record)
    assert set(noise) == set(record["t0_nodes"]) | {"openml_wdbc"} | set(record["t1"]["suites"])
    assert len(noise) == 16
    assert all(v["delta_n"] > 0 and v["sigma_node"] > 0 for v in noise.values())
    assert output._sha(output._encode(noise)) == "babce9cedbc836fc57479545766cde269adb2ac7ed26a5f3aeabe1be38d0d9b8"


@pytest.mark.parametrize("defect", ["pin", "missing", "zero", "nan", "roster"])
def test_real_noise_refuses_before_any_source(monkeypatch, defect):
    from sweep2.t1_tasl import g5_noise

    record, row = output._release_record()
    pins = record["g1b_summaries"]
    node = next(iter(pins))
    if defect == "pin":
        pins[node]["sha256"] = "0" * 64
    elif defect == "roster":
        del pins[node]
    else:
        original = g5_noise.node_delta

        def damaged(*args):
            stats = original(*args)
            if defect == "missing":
                del stats["delta_n"]
            else:
                stats["delta_n"] = 0 if defect == "zero" else float("nan")
            return stats

        monkeypatch.setattr(g5_noise, "node_delta", damaged)
    monkeypatch.setattr(output, "_fetch_origin", lambda: None)
    monkeypatch.setattr(output, "_release_record", lambda: (record, row))
    monkeypatch.setattr(output, "_verify_receipts", lambda *args: {})
    monkeypatch.setattr(output, "_prediction_files", lambda *args: ({}, {}))
    monkeypatch.setattr(release, "builder_source", lambda *args: pytest.fail("opened source"))
    monkeypatch.setattr(release, "open_partition", lambda *args, **kw: pytest.fail("opened partition"))
    with pytest.raises((ValueError, g5_noise.Stop, KeyError), match="G.1b|delta_n|δ_n"):
        output.stage_inputs(table_dirs={}, receipt_pins={}, prediction_files={}, release_roots={})


def test_preflight_synthetic_tables_with_published_noise(tmp_path, monkeypatch):
    """Real frozen roster and noise. Only synthetic proposals, no partitions."""
    from r1.c3 import dataset
    from r1.tests.test_gate_input_builder import _row, _world

    record, _ = output._release_record()
    noise = output._gate_noise(record)
    layout = record["t1"]
    sources, predictions, _ = _world()
    tables = {src.name: src.rows for src in sources}
    tables["g5"] = []
    assign = p3_split.assignment(p3_split.load_pinned(record["split_file"]))
    for inst, info in assign.items():
        node = info["node"]
        if node in layout["suites"]:
            row = _row(node, int(inst.rsplit("__s", 1)[1]), "history", 2, src="g5")
            tables["g5"].append(row)
            for values in predictions.values():
                values[row["proposal_id"]] = [1 / 12] * 12
    paths = {}
    for name, rows in tables.items():
        for row in rows:
            row["sigma_node"] = noise[row["node"]]["sigma_node"]
        paths[name] = tmp_path / name
        paths[name].mkdir()
        (paths[name] / "proposals.jsonl").write_text("synthetic")

    def metadata(root, source, stage):
        return {"source": source, "stage": stage, "split_sha256": output.SPLIT_PINS["T1"],
                "inputs": {"proposals_sha256": output._sha(b"synthetic"), "label_block_sha256": "a" * 64}}

    monkeypatch.setattr(output, "_partition_metadata", metadata)
    monkeypatch.setattr(release, "g5_tail_laws", lambda *args: dict.fromkeys(layout["suites"]))
    monkeypatch.setattr(dataset, "load_table", lambda path: tables[path.name])
    monkeypatch.setattr(output.analysis_guard, "guard_table", lambda *args: None)
    split = output.REPO / record["split_file"]["path"]
    output._preflight_tables(paths, paths, layout, split, noise, predictions)
    monkeypatch.setattr(output, "_fetch_origin", lambda: None)
    monkeypatch.setattr(output, "_release_record", lambda: (record, {}))
    monkeypatch.setattr(output, "_verify_receipts", lambda *args: {})
    monkeypatch.setattr(output, "_prediction_files", lambda *args: (predictions, {}))
    monkeypatch.setattr(release, "builder_source", lambda *args: pytest.fail("opened source"))
    monkeypatch.setattr(release, "open_partition", lambda *args, **kw: pytest.fail("opened partition"))

    def refuses(message):
        with pytest.raises(ValueError, match=message):
            output.stage_inputs(table_dirs=paths, receipt_pins={}, prediction_files={}, release_roots=paths)

    with monkeypatch.context() as damage:
        damage.setitem(tables["g5"][-1], "sigma_node", -1)
        refuses("sigma mismatch")
    with monkeypatch.context() as damage:
        damage.setitem(tables, "sweep2", [r for r in tables["sweep2"] if assign[r["instance"]]["split"] != "dev"])
        refuses("empty T0 split")
    with monkeypatch.context() as damage:
        for row in tables["g5"]:
            if assign[row["instance"]]["split"] == "dev":
                damage.setitem(row, "noop", True)
        refuses("non-inert dev")
    with monkeypatch.context() as damage:
        old = next(r for r in tables["sweep1"] if assign[r["instance"]]["split"] == "train")
        for row in tables["sweep2"]:
            if row["node"] == old["node"] and assign[row["instance"]]["split"] == "test":
                for field in ("incumbent_hash", "candidate_hash"):
                    damage.setitem(row, field, old[field])
        refuses("PRE-DUP")


@pytest.mark.parametrize("source", ["sweep2", "g5"])
def test_real_test_receipt_metadata_only(tmp_path, source, monkeypatch):
    directory = tmp_path / source / "test"
    directory.mkdir(parents=True)
    raw = release._committed(output.RECEIPT_PINS[source]["path"])
    (directory / "RECEIPT.json").write_bytes(raw)
    # Exercise every proof check. Never create or read a block.
    with pytest.raises(ValueError, match="missing or redirected block"):
        output._partition_metadata(tmp_path, source, "test")


@pytest.mark.parametrize("defect", ["ancestor", "receipt", "prediction"])
def test_preflight_bad_paths_before_source(checkout, monkeypatch, defect):
    receipts, files, roots = supplied_pins(checkout)
    if defect == "ancestor":
        parent = (checkout / output.STAGING_ROOT).parent
        parent.parent.mkdir(parents=True, exist_ok=True)
        parent.write_bytes(b"occupied")
    else:
        path = Path(receipts["g5"]["path"] if defect == "receipt" else files["A5"])
        target = path.with_suffix(".original")
        path.rename(target)
        path.symlink_to(target)
    monkeypatch.setattr(release, "builder_source", lambda *args: pytest.fail("opened source"))
    with pytest.raises(ValueError, match="writable directory|redirected metadata"):
        output.stage_inputs(table_dirs=roots, receipt_pins=receipts, prediction_files=files, release_roots=roots)
