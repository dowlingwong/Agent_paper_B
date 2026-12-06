import json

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


def test_readout_rejects_mismatched_runtime():
    data = spec()
    first = data["roots"][0]
    rows = [{"arm": arm, "start": first["start"], "spec_sha256": "fixture",
             "data_manifest_sha256": "common", "stop": None,
             "runtime": {"binary_sha256": arm, "worker_environment_sha256": "same env"}}
            for arm in data["arms"]]
    with pytest.raises(ValueError, match="different server builds"):
        P.readout(data, rows, "fixture")
