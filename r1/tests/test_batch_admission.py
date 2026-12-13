"""Manifest, admission, receipt, retry and GPU-probe rules (no host needed)."""
from __future__ import annotations

import tempfile
from pathlib import Path

import pytest

from r1.batch import gpu, manifest, receipts
from r1.batch.util import sha256_file

_RUN_ROOT = Path(tempfile.mkdtemp(prefix="batch-admission-"))
(_RUN_ROOT / "unit.py").write_text("print('unit')\n")
(_RUN_ROOT / "unit2.py").write_text("print('unit2')\n")


def pin(doc):
    for root in doc["roots"]:
        root["script_sha256"] = sha256_file(Path(root["command"][1]))
        if "/" in root["command"][0]:
            root["executable_sha256"] = sha256_file(Path(root["command"][0]))
    return doc


def base_manifest(**over):
    doc = {
        "schema": manifest.SCHEMA,
        "stage_id": "batch-adapter-test",
        "stage_digest": "a" * 64,
        "authorization": {"authorized": True, "scope": "engineering"},
        "host": {"kind": "synthetic", "run_root": str(_RUN_ROOT)},
        "roots": [{"root_id": "r1", "command": ["python3", str(_RUN_ROOT / "unit.py")], "peak_bytes": 1, "reserved_bytes": 2}],
        "batch": {"size": 1, "concurrency": 1},
        "caps": {"max_units": 1, "gpu_hours": 1.0, "cpu_hours": 1.0, "money_cny": 0.0},
        "retry": {"allowlist": [], "max_per_unit": 1, "streak_limit": 2},
        "stop": {"max_consecutive_failures": 2},
    }
    doc.update(over)
    return pin(doc)


def test_valid_manifest_parses():
    m = manifest.validate(base_manifest())
    assert m.stage_id == "batch-adapter-test" and m.roots[0].root_id == "r1"
    assert m.concurrency == 1


@pytest.mark.parametrize(
    "command",
    [
        ["python3", "-m", "r1.c3.release"],
        ["python3", "r1/c3/release.py"],
        ["python3", "-m", "r1.batch.demo", "--gate_read"],
        ["python3", "-m", "r1.c1.c1_rates"],
        ["bash", "-lc", "cat sealed/test/labels.json"],
    ],
)
def test_manifest_refuses_release_gate_c1_scoring_and_sealed_paths(command):
    doc = base_manifest()
    doc["roots"][0]["command"] = command
    with pytest.raises(manifest.ManifestError):
        manifest.validate(doc)


def test_manifest_refuses_unauthorised_and_three_lane_concurrency():
    doc = base_manifest()
    doc["authorization"]["authorized"] = False
    with pytest.raises(manifest.ManifestError):
        manifest.validate(doc)
    doc = base_manifest()
    doc["batch"]["concurrency"] = 3
    with pytest.raises(manifest.ManifestError):
        manifest.validate(doc)
    doc = base_manifest()
    doc["retry"]["max_per_unit"] = 2
    with pytest.raises(manifest.ManifestError):
        manifest.validate(doc)


def test_disk_admission_uses_reserved_plus_peak_plus_5gib():
    assert receipts.disk_admission(10 * receipts.GIB, 1 * receipts.GIB, 2 * receipts.GIB).ok
    bad = receipts.disk_admission(7 * receipts.GIB, 1 * receipts.GIB, 2 * receipts.GIB)
    assert not bad.ok and "shortfall" in bad.problems[0]


def test_cap_admission_blocks_each_unit():
    ok = receipts.cap_admission(
        counters_units=0, max_units=2, unit_gpu_hours=0.5, used_gpu_hours=0.0, cap_gpu_hours=1.0,
        unit_cpu_hours=0.5, used_cpu_hours=0.0, cap_cpu_hours=1.0, unit_money=0.0, used_money=0.0, cap_money=0.0,
    )
    assert ok.ok
    bad = receipts.cap_admission(
        counters_units=0, max_units=1, unit_gpu_hours=1.5, used_gpu_hours=0.0, cap_gpu_hours=1.0,
        unit_cpu_hours=0.0, used_cpu_hours=0.0, cap_cpu_hours=1.0, unit_money=0.0, used_money=0.0, cap_money=0.0,
    )
    assert not bad.ok and any("GPU-hour" in p for p in bad.problems)


def test_charge_reconciliation_matches_on_all_three_fields():
    charge = {"gpu_hours": 0.1, "cpu_hours": 0.2, "money_cny": 0.0}
    assert receipts.reconcile_charge(charge, dict(charge)).ok
    bad = receipts.reconcile_charge(charge, {**charge, "gpu_hours": 0.2})
    assert not bad.ok and "gpu_hours" in bad.problems[0]
    assert not receipts.reconcile_charge(None, charge).ok


def test_retry_requires_allowlist_first_failure_and_one_distinct_root():
    kwargs = dict(allowlist=["infrastructure_node"], per_unit_failures=1, max_per_unit=1, consecutive_infra_roots=[], root_id="r1")
    assert receipts.assess_retry(reason="infrastructure_node", **kwargs).ok
    assert not receipts.assess_retry(reason="outcome_bad", **kwargs).ok
    second = receipts.assess_retry(reason="infrastructure_node", **{**kwargs, "per_unit_failures": 2})
    assert not second.ok and "retry" in second.problems[0]
    streak = receipts.assess_retry(reason="infrastructure_node", **{**kwargs, "consecutive_infra_roots": ["r1", "r2"], "root_id": "r2"})
    assert not streak.ok and "two distinct roots" in streak.problems[0]


def test_infra_streak_resets_on_a_non_infrastructure_result():
    assert receipts.update_infra_streak([], "r1", infrastructure=True) == ["r1"]
    assert receipts.update_infra_streak(["r1"], "r1", infrastructure=True) == ["r1"]
    assert receipts.update_infra_streak(["r1"], "r2", infrastructure=True) == ["r1", "r2"]
    assert receipts.update_infra_streak(["r1", "r2"], "r2", infrastructure=False) == []


def test_receipt_verification_checks_state_exit_token_unit_and_pins():
    good = receipts.verify_unit_terminal(
        state="done", exit_code=0, token="t", expected_token="t", unit_key="u", expected_unit_key="u",
        artifacts={"a.txt": "0" * 64}, required_artifacts=("a.txt",), pins={"code": "c1"}, expected_pins={"code": "c1"},
    )
    assert good.ok
    bad = receipts.verify_unit_terminal(
        state="failed", exit_code=1, token="x", expected_token="t", unit_key="v", expected_unit_key="u",
        artifacts={}, required_artifacts=("a.txt",), pins={}, expected_pins={"code": "c1"},
    )
    assert not bad.ok and len(bad.problems) >= 5


def test_gpu_snapshot_parses_and_detects_sibling_spill(monkeypatch):
    gpu_out = "\n".join(
        [
            "0, GPU-aaa, NVIDIA L40S, 46068, 10, 0",
            "1, GPU-bbb, NVIDIA L40S, 46068, 10, 0",
        ]
    )
    app_out = "GPU-aaa, 111, 80"
    calls = []

    def fake_run(argv):
        calls.append(argv)
        return gpu_out if "memory.total" in argv[1] else app_out

    monkeypatch.setattr(gpu, "_run", fake_run)
    before = gpu.snapshot()
    assert before.by_uuid("GPU-aaa")["name"] == "NVIDIA L40S"
    assert before.used_mib("GPU-bbb") == 10
    assert len(calls) == 2

    peak_out = "\n".join(
        [
            "0, GPU-aaa, NVIDIA L40S, 46068, 200, 12",
            "1, GPU-bbb, NVIDIA L40S, 46068, 400, 12",
        ]
    )

    def fake_peak(argv):
        return peak_out if "memory.total" in argv[1] else "GPU-aaa, 111, 164"

    monkeypatch.setattr(gpu, "_run", fake_peak)
    peak = gpu.snapshot()
    with pytest.raises(gpu.ProbeError):
        gpu.assert_visible(before, peak, "GPU-aaa", min_increase_mib=32)

@pytest.mark.parametrize(
    "command",
    [
        ["python3", "-c", "from r1.c3 import release; release.main()"],
        ["python3", "-c", "from r1.gate import read; read()"],
        ["python3", "-m", "r1.scoring"],
        ["cat", "/work/data/sealed"],
        ["python3", "-c", "import r1.c3 as c; c.release()"],
        ["python3", "-c", "import importlib; importlib.import_module('r1.c'+'3')"],
        ["bash", "-lc", "python3 -m r1.c1.c1_rates"],
    ],
)
def test_manifest_refuses_normalised_exclusion_probes(command):
    doc = base_manifest()
    doc["roots"][0]["command"] = command
    with pytest.raises(manifest.ManifestError):
        manifest.validate(doc)


def test_manifest_refuses_excluded_task_host_and_alias_fields():
    doc = base_manifest()
    doc["roots"][0]["task"] = "release-gate"
    with pytest.raises(manifest.ManifestError):
        manifest.validate(doc)
    doc = base_manifest()
    doc["host"]["run_root"] = "/work/sealed/run"
    with pytest.raises(manifest.ManifestError):
        manifest.validate(doc)
    doc = base_manifest()
    doc["host"] = {"kind": "tmux-ssh", "alias": "r1.c3", "run_root": "/tmp/run"}
    with pytest.raises(manifest.ManifestError):
        manifest.validate(doc)


def test_accounting_defaults_to_requiring_an_independent_charge():
    strict = manifest.validate(base_manifest())
    assert strict.accounting["require_independent_charge"] is True
    doc = base_manifest()
    doc["accounting"] = {"require_independent_charge": False}
    assert manifest.validate(doc).accounting["require_independent_charge"] is False


def test_body_digest_binds_the_roster_while_stage_digest_stays_the_same():
    first = manifest.validate(base_manifest())
    doc = base_manifest()
    doc["roots"].append(pin({"roots": [{"root_id": "r2", "command": ["python3", str(_RUN_ROOT / "unit2.py")]}]})["roots"][0])
    doc["batch"] = {"size": 2, "concurrency": 1}
    doc["caps"] = {"max_units": 2, "gpu_hours": 1.0, "cpu_hours": 1.0, "money_cny": 0.0}
    second = manifest.validate(doc)
    assert first.stage_digest == second.stage_digest
    assert first.body_digest != second.body_digest

