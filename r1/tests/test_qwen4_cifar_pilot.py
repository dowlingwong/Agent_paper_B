import ast
import json
import os
from pathlib import Path
import subprocess

import pytest

from r1.scripts import qwen4_cifar_pilot as P


def spec():
    return json.loads(P.SPEC.read_bytes())


def test_seed_spec_and_duplicate_namespace():
    data = spec()
    assert P.check_namespaces(data) == 729
    data["roots"][0]["audit_seeds"][0] = data["roots"][0]["start"]
    with pytest.raises(ValueError, match="collides"):
        P.check_namespaces(data)


def test_validation_patch_mount_calls_match_libc_signature(tmp_path):
    data = spec()
    patch = P.SPEC.with_name("validation_only.patch")
    assert P.sha(patch) == data["patch_sha256"]
    harness = Path(os.environ.get("AR_HARNESS_ROOT", P.ROOT.parent / "autoresearch_harness"))
    pinned_base = data["harness_base"]
    git = ["git", "-C", str(harness)]
    if subprocess.run([*git, "cat-file", "-e", f"{pinned_base}^{{commit}}"], capture_output=True).returncode:
        pytest.skip("set AR_HARNESS_ROOT to a repository with the pinned G.4b harness commit")

    for path in data["patched_files"]:
        target = tmp_path / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(subprocess.check_output([*git, "show", f"{pinned_base}:{path}"]))
    subprocess.run(["git", "apply", "--unidiff-zero", str(patch)], cwd=tmp_path, check=True)

    sandbox = tmp_path / "nodes/mlab_cifar10/ar_isolated.py"
    master = tmp_path / "src/autoresearch/trackg/node_lib/ar_isolated.py"
    assert sandbox.read_bytes() == master.read_bytes()
    mount_calls = [
        call for call in ast.walk(ast.parse(sandbox.read_text()))
        if isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute)
        and isinstance(call.func.value, ast.Name) and call.func.value.id == "libc" and call.func.attr == "mount"
    ]
    assert mount_calls
    assert all(len(call.args) == 5 and not call.keywords for call in mount_calls)
    for path, digest in data["patched_files"].items():
        assert P.sha(tmp_path / path) == digest


def test_online_worker_cap_and_infrastructure_stop():
    cap = P.CampaignBudget(2)
    cap.observe({"run_id": "s000_baseline", "outcome": {"kind": "ok"}})
    cap.before_call()
    cap.observe({"run_id": "s003", "outcome": {"kind": "ok"}})
    cap.before_call()
    cap.observe({"run_id": "s006", "outcome": {"kind": "divergent"}})
    with pytest.raises(P._RunCap):
        cap.before_call()
    cap.observe({"run_id": "s007", "outcome": {"kind": "infrastructure_failure"}})
    with pytest.raises(P._InfrastructureLoss):
        cap.before_call()


def test_training_only_mount_rebuild(tmp_path_factory):
    source = tmp_path_factory.mktemp("cifar-source")
    data_files = {}
    for name in P.DATA:
        (source / name).write_bytes(b"synthetic train array")
        data_files[name] = {"sha256": P.sha(source / name), "bytes": (source / name).stat().st_size}
    # A missing original test file would fail a reader that tried to hash or open it.
    manifest = source / "data_manifest.json"
    P.save(manifest, {"schema": "trackg_node_data/v1", "source": {}, "files": data_files | {
        "test_y.npy": {"sha256": "0" * 64, "bytes": 1},
    }})
    data = spec() | {"baseline_data_manifest_sha256": P.sha(manifest)}
    out = tmp_path_factory.mktemp("cifar-stage") / "train_arrays"
    try:
        assert P.prepare_data(data, source, out) == P.sha(out / manifest.name)
        assert {file.name for file in out.iterdir()} == {*P.DATA, manifest.name}
        assert set(json.loads((out / manifest.name).read_bytes())["files"]) == set(P.DATA)
    finally:
        if out.exists():
            out.chmod(0o755)


def test_readout_pairs_actual_audit_seeds_and_records_missing_arms():
    data = spec()
    a, b = data["roots"][:2]
    arms = tuple(data["arms"])

    def entry(root, arm, gain, stop=None):
        return {"arm": arm, "start": root["start"], "spec_sha256": "fixture",
                "data_manifest_sha256": "train-only", "stop": stop, "seconds": 1.0,
                "runtime": {"binary_sha256": "server", "worker_environment_sha256": "worker"},
                "search": {"calls": 45, "executed": 20},
                "audits": [{"seed": seed, "start": 0.60, "final": 0.60 + gain} for seed in root["audit_seeds"]]}
    report = P.readout(data, [entry(a, arms[0], 0.01), entry(a, arms[1], 0.02),
                              entry(b, arms[0], 0), entry(b, arms[1], 0, "transport loss")], "fixture")
    assert report["mean_paired_difference"] == pytest.approx(0.01)
    assert report["ci95"] is None
    assert report["missing"][str(b["start"])][arms[1]] == "transport loss"
    bad = entry(a, arms[0], 0.01)
    bad["audits"][0]["seed"] += 1
    with pytest.raises(ValueError, match="seed mismatch"):
        P.readout(data, [bad, entry(a, arms[1], 0.02)], "fixture")


def test_attempt_two_requires_matching_infrastructure_stop(tmp_path_factory):
    from argparse import Namespace

    root = tmp_path_factory.mktemp("cifar-retry")
    args = Namespace(arm="gemma4_31b", start=spec()["roots"][0]["start"], attempt=2, spec_sha256="fixture",
                     prior_attempt=None)
    with pytest.raises(ValueError, match="only attempt 2 must bind"):
        P.retry_record(args, "dataset")
    prior = root / "attempt.json"
    P.save(prior, {"schema": "qwen4-cifar10-attempt/1", "arm": args.arm, "start": args.start, "attempt": 1,
                   "spec_sha256": args.spec_sha256, "data_manifest_sha256": "dataset",
                   "stop_kind": "infrastructure", "stop": "transport failed"})
    args.prior_attempt = (prior, P.sha(prior))
    assert P.retry_record(args, "dataset") == P.sha(prior)
    with pytest.raises(ValueError, match="not the matching"):
        P.retry_record(args, "other dataset")



def test_stop_kind_uses_baseline_outcome_without_a_proposer_call():
    class TransportStop(Exception):
        pass

    counter = P.CampaignBudget(20)
    error = RuntimeError("baseline setup failed")
    counter.observe({"run_id": "s000_baseline", "outcome": {"kind": "infrastructure_failure"}})
    assert counter.runs == 0
    assert P._stop_kind(error, counter, TransportStop) == "infrastructure"
    counter.observe({"run_id": "s000_baseline", "outcome": {"kind": "invalid"}})
    assert P._stop_kind(error, counter, TransportStop) == "review"
    assert P._stop_kind(TransportStop(), counter, TransportStop) == "infrastructure"


@pytest.mark.parametrize(
    ("defect", "match"),
    [
        (None, None),
        ("call", "not the matching"),
        ("execution", "not the matching"),
        ("audit", "not the matching"),
        ("non_infrastructure", "not the matching"),
        ("extra_row", "Extra data"),
        ("changed_baseline", "artifact SHA-256 mismatch"),
        ("different_prior", "not the matching"),
    ],
)
def test_retry_of_legacy_baseline_stop_requires_its_pinned_evidence(tmp_path_factory, monkeypatch, defect, match):
    from argparse import Namespace

    root = tmp_path_factory.mktemp("gemma-legacy-retry")
    baseline_path = root / "search/s000_baseline/run_record.json"
    baseline_path.parent.mkdir(parents=True)
    prior_path = root / "attempt.json"
    ledger_path = root / "search/campaign_ledger.jsonl"
    counts = {"calls": int(defect == "call"), "executed": int(defect == "execution")}
    audit_runs = int(defect == "audit")
    prior = {"schema": "qwen4-cifar10-attempt/1", "arm": "gemma4_31b", "start": 33210101, "attempt": 1,
             "spec_sha256": "fixture", "data_manifest_sha256": "dataset", "label_status": "development",
             "stop_kind": "review", "stop": "baseline failed", "search": counts, "audits": [],
             "audit_runs": audit_runs, "setup_runs": 1}
    outcome = {"kind": "invalid" if defect == "non_infrastructure" else "infrastructure_failure"}
    baseline = {"schema": "trackg_run/v1", "run_id": "s000_baseline", "outcome": outcome}
    entry = {"schema": "trackg_v2_diff_campaign_ledger/v1", "step": 0, "decision": "baseline_failed",
             "final_outcome": outcome, "runs": [baseline]}
    P.save(prior_path, prior)
    P.save(baseline_path, baseline)
    line = json.dumps(entry) + "\n"
    ledger_path.write_text(line * (2 if defect == "extra_row" else 1))
    digests = {str(path.relative_to(root)): P.sha(path) for path in (prior_path, ledger_path, baseline_path)}
    if defect == "changed_baseline":
        baseline_path.write_text("{}")
    if defect == "different_prior":
        digests["attempt.json"] = "0" * 64
    monkeypatch.setattr(P, "_LEGACY_BASELINE_RETRY", digests)
    args = Namespace(arm=prior["arm"], start=prior["start"], attempt=2, spec_sha256=prior["spec_sha256"],
                     prior_attempt=(prior_path, P.sha(prior_path)))
    if match is None:
        assert P.retry_record(args, "dataset") == P.sha(prior_path)
    else:
        with pytest.raises(ValueError, match=match):
            P.retry_record(args, "dataset")


def test_readout_rejects_mismatched_runtime():
    data = spec()
    first = data["roots"][0]
    rows = [{"arm": arm, "start": first["start"], "spec_sha256": "fixture",
             "data_manifest_sha256": "common", "stop": None,
             "runtime": {"binary_sha256": arm, "worker_environment_sha256": "same env"}}
            for arm in data["arms"]]
    with pytest.raises(ValueError, match="different server builds"):
        P.readout(data, rows, "fixture")
