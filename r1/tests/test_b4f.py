"""Tier-2 tests for the §4F four-policy preparation (local/20261219-74).

All fixtures are synthetic and cleared development-time records.  No campaign,
fit, model, server, read or reservation is run.
"""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

import pytest

from r1.c3 import b4f_analysis as A
from r1.c3 import b4f_pins as P
from r1.c3 import b4f_roster as R

REPO = Path(__file__).resolve().parents[2]
CONSTANTS_REL = "docs/r1/reports/d3_g2_20261127/d3_constants.json"


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _write_json(path: Path, doc) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(doc, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    path.write_bytes(raw)
    return _sha(raw)


def _refits():
    digest = "a" * 64
    config = lambda lr, name, selector, criterion: {
        "name": name, "selector": selector, "learning_rate": lr,
        "criterion": criterion, "base_model": "kev-4b-base-frozen",
        "recipe": {"family": "kev-4b-direct-sft", "frozen": "l1-m1-recipe"},
        "selection_record": {"path": "reports/20261217-l1-m1-reading/RECORD.md", "sha256": digest},
        "locked": True,
    }
    return {
        "schema": R.LOCKED_REFITS_SCHEMA,
        "configs": {
            "K": config(1e-4, "Kev-Decision", "Kev-Decision", "one_step_utility_at_price_0.1"),
            "P": config(3e-5, "Kev-Pred", "Kev-Pred", "mean_rps"),
        },
        "lineage": {
            "source_only": True,
            "source_groups": ["sweep2-dev-sft-roots", "sweep2-dev-calibration-roots"],
            "excluded_groups": ["4a-pilot-starts", "4a-confirmation-starts", "4f-starts-audits"],
            "evaluation_inputs_excluded": ["c1-test", "gate-test", "confirmation-audits"],
            "target_groups": ["4f-starts-audits"],
            "overlap_count": 0,
        },
    }


def _arm_pins(k_sha: str = "1" * 64, p_sha: str = "2" * 64,
              x_sha: str | None = None, l_sha: str | None = None):
    x_sha = x_sha or R.X_MODEL_SHA256
    l_sha = l_sha or R.LADDER_CONSTANTS_SHA256
    return {
        "K": {"name": "Kev-Decision", "selector": "Kev-Decision", "learning_rate": 1e-4,
              "model": {"path": "/tmp/kev_decision.json", "sha256": k_sha}},
        "P": {"name": "Kev-Pred", "selector": "Kev-Pred", "learning_rate": 3e-5,
              "model": {"path": "/tmp/kev_pred.json", "sha256": p_sha}},
        "L": {"name": "fitted LADDER", "selector": "fitted LADDER",
              "constants": {"path": CONSTANTS_REL, "sha256": l_sha},
              "rule": R.LADDER_RULE},
        "X": {"name": "History-only", "selector": "History-only",
              "model": {"path": "/tmp/x_model.json", "sha256": x_sha},
              "rule": R.X_RULE},
    }


def _scoring():
    return copy.deepcopy(P.FROZEN_SCORING_CONFIG)


def _stage_frozen():
    return {
        "n": R.FROZEN_N,
        "starts_per_task": R.FROZEN_STARTS_PER_TASK,
        "c_gpu_hours_per_campaign": R.FROZEN_QUALIFIED_C_GPU_HOURS,
        "campaigns": R.FROZEN_CAMPAIGNS,
        "audit_fits": R.FROZEN_AUDIT_FITS,
        "roster_sha256": R.FROZEN_ROSTER_SHA256,
        "roster_file_sha256": R.FROZEN_ROSTER_FILE_SHA256,
        "reserved_start_block": list(R.FROZEN_START_BLOCK),
        "reserved_audit_block": list(R.FROZEN_AUDIT_BLOCK),
        "start_block": list(R.FROZEN_START_BLOCK),
        "audit_block": list(R.FROZEN_AUDIT_BLOCK),
        "roster_seed": R.FROZEN_ROSTER_SEED,
    }


def test_final_stage_binding_n364_and_prelaunch_checks(tmp_path):
    stage = R.build_stage_roster()
    binding = R.check_stage_record_binding(stage, {"frozen": _stage_frozen()})
    assert binding["verdict"] == "PASS" and binding["n"] == 364
    assert binding["starts_per_task"] == 52 and binding["campaigns"] == 1456
    assert binding["audit_fits"] == 18200
    assert binding["roster_sha256"] == R.FROZEN_ROSTER_SHA256
    assert binding["roster_file_sha256"] == R.FROZEN_ROSTER_FILE_SHA256
    assert binding["roster_file_bytes"] == R.FROZEN_ROSTER_BYTES == 87741
    assert stage["start_block"] == [11_300_001, 11_300_364]
    assert stage["audit_block"] == [11_400_001, 11_403_640]
    assert len(stage["starts"]) == 364
    assert sum(len(row["audit_seeds"]) for row in stage["starts"]) == 3640
    assert all(len(row["audit_seeds"]) == 10 for row in stage["starts"])
    assert R.compute_n(R.FROZEN_QUALIFIED_C_GPU_HOURS)["n"] == 364
    assert R.compute_n(R.FROZEN_QUALIFIED_C_GPU_HOURS)["per_task"] == 52

    # The CLI defaults to the frozen stage roster and writes canonical bytes.
    rec_path = tmp_path / "stage_record.json"
    _write_json(rec_path, {"frozen": _stage_frozen()})
    out = tmp_path / "roster.json"
    assert R.main(["--stage-record", str(rec_path), "--out", str(out)]) == 0
    assert out.stat().st_size == R.FROZEN_ROSTER_BYTES
    assert _sha(out.read_bytes()) == R.FROZEN_ROSTER_FILE_SHA256
    assert json.loads(out.read_text())["roster_sha256"] == R.FROZEN_ROSTER_SHA256

    # Tampered stage record values are refused (closed binding).
    bad = {"frozen": _stage_frozen()}
    bad["frozen"]["n"] = 363
    with pytest.raises(R.RosterError):
        R.check_stage_record_binding(stage, bad)
    bad = {"frozen": _stage_frozen()}
    bad["frozen"]["roster_sha256"] = "0" * 64
    with pytest.raises(R.RosterError):
        R.check_stage_record_binding(stage, bad)
    bad_path = tmp_path / "bad_record.json"
    _write_json(bad_path, bad)
    out2 = tmp_path / "roster2.json"
    assert R.main(["--stage-record", str(bad_path), "--out", str(out2)]) == 2
    assert not out2.exists()

    # Pre-launch checks of Science design v2 at N = 364, each covered here.
    refits = _refits()
    pins = _arm_pins()
    scoring = _scoring()
    constants_path = REPO / CONSTANTS_REL
    configs = {
        row["campaign_id"]: _sha(("cfg:" + row["campaign_id"]).encode())
        for row in stage["starts"]
    }
    exposures = {
        row["campaign_id"]: ["exp:" + row["campaign_id"]] for row in stage["starts"]
    }
    report = R.preflight_checks(
        roster=stage, refits=refits, arm_pins=pins, scoring_config=scoring,
        constants_path=constants_path, start_configs=configs,
        excluded_config_hashes=[_sha(b"excluded")], exposures=exposures,
        excluded_exposures=["confirmation-exposure"])
    # 1. source-only refit lineage
    assert report["locked_refits"]["lineage"]["source_only"] is True
    assert report["locked_refits"]["lineage"]["overlap_count"] == 0
    assert report["locked_refits"]["lineage"]["evaluation_inputs_excluded"]
    assert R.validate_locked_refits(refits)["configs"]["K"]["learning_rate"] == 1e-4
    assert R.validate_locked_refits(refits)["configs"]["P"]["learning_rate"] == 3e-5
    # 2. frozen policy identities
    assert report["policy_identities"]["identical_policies"] is False
    assert len(report["policy_identities"]["identity_sha256"]) == 4
    assert len(set(report["policy_identities"]["identity_sha256"].values())) == 4
    # 3. task scales
    assert set(report["task_scales"]["sigma_node"]) == set(R.TASKS)
    assert set(report["task_scales"]["ladder_c"]) == set(R.TASKS)
    assert all(v > 0 for v in report["task_scales"]["sigma_node"].values())
    # 4. scoring rules
    assert report["scoring_rules"]["primary_contrast"] == ["K", "P"]
    assert report["scoring_rules"]["descriptive_only"] is True
    assert report["scoring_rules"]["equivalence_claim"] is False
    assert report["scoring_rules"]["practical_margin"] == 0.20
    # 5. roster collisions and configuration/exposure disjointness at N = 364
    assert report["roster"]["verdict"] == "PASS"
    assert report["roster"]["n"] == 364 and report["roster"]["starts_per_task"] == 52
    assert report["roster"]["collisions"] == []
    assert report["configuration_exposure"]["verdict"] == "PASS"
    assert report["configuration_exposure"]["unique_configurations"] == 364
    assert report["configuration_exposure"]["excluded_exposures_checked"] == 1

    # Duplicate configuration or excluded exposure is refused at N = 364.
    cid0, cid1 = [row["campaign_id"] for row in stage["starts"][:2]]
    dup = dict(configs)
    dup[cid1] = dup[cid0]
    with pytest.raises(R.RosterError):
        R.check_configuration_exposure_disjointness(stage, dup)
    with pytest.raises(R.RosterError):
        R.check_configuration_exposure_disjointness(
            stage, configs, excluded_config_hashes=[configs[cid0]])
    with pytest.raises(R.RosterError):
        R.check_configuration_exposure_disjointness(
            stage, configs, exposures={cid0: ["confirmation-exposure"]},
            excluded_exposures=["confirmation-exposure"])


def test_engineering_epoch_divergence_unreachable_from_b4f_and_nonfinite_audit_endpoint():
    # The C SGD-DL engineering epoch() raise is not reachable from §4F: no
    # §4F module imports sgd_dl_restore or defines an epoch/divergence loop.
    for name in ("b4f_roster.py", "b4f_pins.py", "b4f_analysis.py"):
        source = (REPO / "r1/c3" / name).read_text()
        assert "sgd_dl_restore" not in source
        assert "def epoch(" not in source
        assert "sgd_dl_pilot" not in source
    # On the §4F analysis path a non-finite audit gain is an invalid/missing
    # endpoint (no epoch raise): the planned complete-pair interpretation is blocked.
    roster = R.build_roster(14)
    scales = R.load_task_scales(REPO / CONSTANTS_REL)
    audits = _audits(roster, scales["sigma_node"], include_traces=False)
    seals = _settlements(audits)
    audits["starts"][0]["arms"]["K"]["audit_raw_gains"][0] = float("nan")
    out = A.analyze(audits, roster, _scoring(), scales, settlements=seals)
    assert out["status"] == "MISSING_PRIMARY"
    assert out["missingness"]["by_arm"]["K"] == 1
    assert out["primary_contrast"]["estimable"] is False


def test_compute_n_formula_and_redesign_stop():
    assert R.compute_n(0.1787)["n"] == 329
    assert R.compute_n(0.1787)["per_task"] == 47
    assert R.compute_n(0.15)["n"] == 364
    assert R.compute_n(0.16233766)["n"] == 364
    stop = R.compute_n(10.0)
    assert stop["needs_redesign"] is True and stop["n"] == 0 and stop["per_task"] == 0
    with pytest.raises(R.RosterError):
        R.compute_n(0)
    with pytest.raises(R.RosterError):
        R.build_roster(c=10.0)


def test_roster_layout_balance_collisions_and_tamper():
    roster = R.build_roster(14)
    report = R.check_roster(roster)
    assert roster["n"] == 14 and roster["starts_per_task"] == 2
    assert roster["start_block"] == [11_300_001, 11_300_014]
    assert roster["audit_block"] == [11_400_001, 11_400_140]
    assert report["verdict"] == "PASS" and len(roster["starts"]) == 14
    for task, balance in report["arm_balance_by_task"].items():
        assert max(balance["first_arm_counts"].values()) - min(balance["first_arm_counts"].values()) <= 1
        assert max(balance["permutation_counts"].values()) - min(balance["permutation_counts"].values()) <= 1
    # Different N is parameterised and remains equal per task.
    roster21 = R.build_roster(21)
    assert roster21["starts_per_task"] == 3 and len(roster21["starts"]) == 21
    # Published §4A pilot block and Paper C registry range are refused.
    with pytest.raises(R.RosterError):
        R.collision_check([11_000_001], [11_400_001])
    with pytest.raises(R.RosterError):
        R.collision_check([3_500_000], [11_400_001])
    with pytest.raises(R.RosterError):
        R.collision_check([11_300_001], [11_300_001])
    # Tampering with a seed breaks the canonical digest/layout.
    bad = copy.deepcopy(roster)
    bad["starts"][0]["audit_seeds"][0] += 1
    with pytest.raises(R.RosterError):
        R.check_roster(bad)


def test_locked_refits_and_policy_identity_checks():
    refits = _refits()
    report = R.validate_locked_refits(refits)
    assert report["configs"]["K"]["learning_rate"] == 1e-4
    assert report["configs"]["P"]["learning_rate"] == 3e-5
    assert report["lineage"]["overlap_count"] == 0
    bad = copy.deepcopy(refits)
    bad["configs"]["K"]["learning_rate"] = 3e-5
    with pytest.raises(R.PolicyIdentityError):
        R.validate_locked_refits(bad)
    bad = copy.deepcopy(refits)
    bad["lineage"]["source_groups"].append("4a-pilot-starts")
    with pytest.raises(R.RosterError):
        R.validate_locked_refits(bad)
    bad = copy.deepcopy(refits)
    bad["lineage"]["source_only"] = False
    with pytest.raises(R.RosterError):
        R.validate_locked_refits(bad)
    pins = R.check_policy_identities(_arm_pins())
    assert pins["identical_policies"] is False
    with pytest.raises(R.PolicyIdentityError):
        R.check_policy_identities(_arm_pins(k_sha="3" * 64, p_sha="3" * 64))
    with pytest.raises(R.PolicyIdentityError):
        R.check_policy_identities(_arm_pins(l_sha="4" * 64))


def test_task_scales_and_scoring_rules():
    scales = R.load_task_scales(REPO / CONSTANTS_REL)
    assert set(scales["sigma_node"]) == set(R.TASKS)
    assert all(v > 0 for v in scales["sigma_node"].values())
    assert set(scales["ladder_c"]) == set(R.TASKS)
    assert all(-3.0 <= v <= 3.0 for v in scales["ladder_c"].values())
    scoring = R.check_scoring_rules(_scoring())
    assert scoring["descriptive_only"] is True and scoring["equivalence_claim"] is False
    bad = _scoring()
    bad["descriptive_only"] = False
    with pytest.raises(R.RosterError):
        R.check_scoring_rules(bad)
    bad = _scoring()
    bad["practical_margin"] = 0.15
    with pytest.raises(R.RosterError):
        R.check_scoring_rules(bad)


def test_configuration_exposure_disjointness():
    roster = R.build_roster(14)
    configs = {}
    for row in roster["starts"]:
        configs[row["campaign_id"]] = _sha(row["campaign_id"].encode())
    exposures = {row["campaign_id"]: [row["campaign_id"]] for row in roster["starts"]}
    report = R.check_configuration_exposure_disjointness(
        roster, configs, excluded_config_hashes=[_sha(b"confirmation-start")],
        exposures=exposures, excluded_exposures=["confirmation-exposure"])
    assert report["verdict"] == "PASS" and report["unique_configurations"] == 14
    dup = dict(configs)
    cid0, cid1 = [row["campaign_id"] for row in roster["starts"][:2]]
    dup[cid1] = dup[cid0]
    with pytest.raises(R.RosterError):
        R.check_configuration_exposure_disjointness(roster, dup)
    with pytest.raises(R.RosterError):
        R.check_configuration_exposure_disjointness(
            roster, configs, excluded_config_hashes=[configs[cid0]])
    with pytest.raises(R.RosterError):
        R.check_configuration_exposure_disjointness(
            roster, configs, exposures={cid0: ["confirmation-exposure"]},
            excluded_exposures=["confirmation-exposure"])


def _pin_fixture(tmp_path, monkeypatch):
    durable = tmp_path / "durable"
    durable.mkdir()
    (durable / "models").mkdir()
    k_file = durable / "models" / "kev_decision.json"
    p_file = durable / "models" / "kev_pred.json"
    x_file = durable / "models" / "x_model.json"
    k_file.write_text('{"policy":"K"}\n')
    p_file.write_text('{"policy":"P"}\n')
    x_file.write_text('{"policy":"X"}\n')
    k_sha, p_sha, x_sha = _sha(k_file.read_bytes()), _sha(p_file.read_bytes()), _sha(x_file.read_bytes())
    monkeypatch.setattr(R, "X_MODEL_SHA256", x_sha)
    wrapper = durable / "launch_wrapper.py"
    lease = durable / "lease_runner.py"
    wrapper.write_text("# test wrapper\n")
    lease.write_text("# test lease runner\n")
    list_path = durable / "clientdeps.sha256"
    list_path.write_text("dep-one\n")
    (durable / "clientdeps").mkdir()
    roster = R.build_stage_roster()
    assert roster["n"] == R.FROZEN_N == 364
    roster_path = tmp_path / "roster.json"
    roster_path.write_bytes(R.canonical_roster_bytes(roster))
    assert _sha(roster_path.read_bytes()) == R.FROZEN_ROSTER_FILE_SHA256
    refits_path = tmp_path / "refits.json"
    _write_json(refits_path, _refits())
    env = {
        "schema": P.ENV_SCHEMA,
        "code_commit": "a" * 40,
        "runtime": {"proposer": "gemma4_31b", "sidecar": "kev"},
        "memory": {"poll_seconds": 10},
        "cpu_affinity": "0-3",
        "cpu_affinity_list": [0, 1, 2, 3],
        "lease_scope": "test single-card §4F",
        "arm_pins": {
            "K": {"name": "Kev-Decision", "selector": "Kev-Decision", "learning_rate": 1e-4,
                  "model": {"path": str(k_file), "sha256": k_sha}},
            "P": {"name": "Kev-Pred", "selector": "Kev-Pred", "learning_rate": 3e-5,
                  "model": {"path": str(p_file), "sha256": p_sha}},
            "L": {"name": "fitted LADDER", "selector": "fitted LADDER",
                  "constants": {"path": CONSTANTS_REL, "sha256": R.LADDER_CONSTANTS_SHA256},
                  "rule": R.LADDER_RULE},
            "X": {"name": "History-only", "selector": "History-only",
                  "model": {"path": str(x_file), "sha256": x_sha},
                  "rule": R.X_RULE},
        },
        "storage_rates": {
            "per_campaign": {"bytes": 853754, "entries": 127},
            "per_audit_fit_source": {"total_fits": 2240, "total_bytes": 19221276,
                                     "total_entries": 11972},
        },
    }
    env_path = tmp_path / "environment.json"
    _write_json(env_path, env)
    limits = {
        "gpu_hours_engineering": 1.0, "gpu_hours_refits": 1.0,
        "gpu_hours_campaigns": 20.0, "audit_cpu_hours": 2.0,
        "charged_runs": 20 * 4 * 364, "manager_requests": 80 * 4 * 364,
        "audit_fits": 50 * 364, "max_attempts": 2, "manager_request_timeout_s": 600.0,
    }
    limits_path = tmp_path / "limits.json"
    _write_json(limits_path, limits)
    roots = {
        "durable_root": str(durable),
        "batch_output_root": str(durable / "batch-output"),
        "repo_root": str(REPO),
        "harness_root": str(durable / "harness"),
        "observed_path": str(durable / "observed.json"),
        "lease_lock_dir": str(durable / "locks"),
        "lease_record_dir": str(durable / "leases"),
        "launch_wrapper_path": str(wrapper),
        "lease_runner_path": str(lease),
        "audit_data_cache_root": str(durable / "data_cache"),
        "clientdeps": {"path": str(durable / "clientdeps"), "list_path": str(list_path)},
        "storage": {"checked_utc": "2026-12-19T00:00:00Z", "free_bytes": 10**12,
                    "free_entries": 10**9, "filesystem": "test"},
    }
    roots_path = tmp_path / "roots.json"
    _write_json(roots_path, roots)
    return roster_path, env_path, refits_path, limits_path, roots_path, env, limits


def test_pin_builder_binds_four_arms_and_first_start(tmp_path, monkeypatch):
    roster_path, env_path, refits_path, limits_path, roots_path, env, limits = _pin_fixture(
        tmp_path, monkeypatch)
    full, first, summary = P.build_pins(roster_path, env_path, refits_path, limits_path, roots_path)
    assert full["schema"] == P.PIN_SCHEMA
    assert len(full["admissible_campaign_ids"]) == 4 * 364
    assert len(first["admissible_campaign_ids"]) == 4
    assert full["first_start_campaign_ids"] == first["admissible_campaign_ids"]
    assert full["limits"]["audit_fits"] == 18200
    assert first["limits"]["audit_fits"] == 50
    assert full["stage_record_binding"]["verdict"] == "PASS"
    assert full["stage_record_binding"]["n"] == 364
    assert full["stage_record_binding"]["roster_file_sha256"] == R.FROZEN_ROSTER_FILE_SHA256
    assert set(full["arms"]) == set(R.ARMS)
    assert full["locked_refits"]["K"]["learning_rate"] == 1e-4
    assert full["locked_refits"]["P"]["learning_rate"] == 3e-5
    assert full["policy_identities"] == P.R.check_policy_identities(env["arm_pins"])["identity_sha256"]
    assert full["scoring_rules"]["descriptive_only"] is True
    assert full["bindings"]["roster"]["roster_sha256"] == json.loads(roster_path.read_text())["roster_sha256"]
    assert summary["pins_full_sha256"] == P.A4P._sha256_bytes(
        (json.dumps(full, indent=1, sort_keys=True, allow_nan=False) + "\n").encode())
    # Deterministic output.
    full2, first2, _ = P.build_pins(roster_path, env_path, refits_path, limits_path, roots_path)
    assert full == full2 and first == first2
    # Bad limits are refused.
    bad_limits = copy.deepcopy(limits)
    bad_limits["audit_fits"] += 1
    bad_path = tmp_path / "bad_limits.json"
    _write_json(bad_path, bad_limits)
    with pytest.raises(P.PinBuildError):
        P.build_pins(roster_path, env_path, refits_path, bad_path, roots_path)
    # Identical K and P model files are refused before exposure.
    bad_env = copy.deepcopy(env)
    bad_env["arm_pins"]["P"]["model"] = dict(bad_env["arm_pins"]["K"]["model"])
    bad_env_path = tmp_path / "bad_env.json"
    _write_json(bad_env_path, bad_env)
    with pytest.raises(P.PinBuildError):
        P.build_pins(roster_path, bad_env_path, refits_path, limits_path, roots_path)
    # Insufficient storage is refused.
    bad_roots = json.loads(roots_path.read_text())
    bad_roots["storage"]["free_bytes"] = 1
    bad_roots_path = tmp_path / "bad_roots.json"
    _write_json(bad_roots_path, bad_roots)
    with pytest.raises(P.PinBuildError):
        P.build_pins(roster_path, env_path, refits_path, limits_path, bad_roots_path)
    # A non-stage roster (N != 364) is refused by the production pin builder.
    small_roster = R.build_roster(c=4.0)
    assert small_roster["n"] == 14
    small_path = tmp_path / "small_roster.json"
    small_path.write_bytes(R.canonical_roster_bytes(small_roster))
    with pytest.raises(P.PinBuildError):
        P.build_pins(small_path, env_path, refits_path, limits_path, roots_path)


def _audits(roster, sigma, *, missing_k=False, include_traces=True):
    starts = []
    for index, row in enumerate(roster["starts"]):
        task = row["task"]
        task_idx = R.TASKS.index(task)
        j = index % roster["starts_per_task"]
        arms = {}
        for arm, offset, slope in (("K", 0.5, 0.03), ("P", 0.0, 0.01),
                                   ("L", -0.2, 0.02), ("X", -0.3, 0.015)):
            if missing_k and arm == "K" and index == 0:
                arms[arm] = {"status": "FAILED", "failure": "endpoint_missing",
                             "audit_raw_gains": None}
                continue
            base = offset + 0.01 * task_idx + slope * j
            arms[arm] = {
                "status": "COMPLETE",
                "cap_stop": bool(arm == "X" and index == 0),
                "audit_raw_gains": [base + 0.001 * k for k in range(10)],
            }
        rec = {"campaign_id": row["campaign_id"], "task": task,
               "start_seed": row["start_seed"], "audit_seeds": row["audit_seeds"],
               "arms": arms}
        if include_traces and index == 0:
            trace_k = [
                {"pre_action_history_sha256": "h0", "proposal_sha256": "p0",
                 "remaining": {"runs": 20, "calls": 80}, "action": "keep"},
                {"pre_action_history_sha256": "h1", "proposal_sha256": "p1",
                 "remaining": {"runs": 19, "calls": 79}, "action": "keep"},
            ]
            trace_p = [
                {"pre_action_history_sha256": "h0", "proposal_sha256": "p0",
                 "remaining": {"runs": 20, "calls": 80}, "action": "keep"},
                {"pre_action_history_sha256": "h1", "proposal_sha256": "p1",
                 "remaining": {"runs": 19, "calls": 79}, "action": "discard"},
            ]
            rec["traces"] = {"K": trace_k, "P": trace_p}
        cid = rec["campaign_id"]
        rec["attempt_id"] = cid + "__a01"
        for arm, doc in arms.items():
            if doc["status"] != "COMPLETE":
                continue
            stopped = doc["cap_stop"]
            end = "llm_call_cap" if stopped else "worker_runs"
            term = dict(schema="paperb_b4f_arm_terminal/v1", unit_id=cid, arm=arm,
                        campaign_id=f"b4f:{arm}:{cid}", attempt_id=rec["attempt_id"],
                        final_snapshot_sha256="a"*64, cap_stop=True, ended_on=end,
                        status="STOP" if stopped else "COMPLETE", stop_class=end if stopped else None)
            doc.update(search_terminal=term, search_terminal_sha256=A.terminal_digest(term),
                       search_status=term["status"], final_snapshot_sha256="a"*64, cap_stop=True)
        starts.append(rec)
    return {"schema": A.AUDITS_SCHEMA, "starts": starts}


def _settlements(audits):
    return {s["campaign_id"]: dict(unit_id=s["campaign_id"], evidence=dict(
        attempt_id=s["attempt_id"], audit_start_sha256=A.terminal_digest(s),
        terminal_seals={a: d.get("search_terminal_sha256") for a, d in s["arms"].items()}))
        for s in audits["starts"]}


def test_analysis_primary_references_position_and_missingness():
    roster = R.build_roster(14)
    scales = R.load_task_scales(REPO / CONSTANTS_REL)
    audits = _audits(roster, scales["sigma_node"])
    seals = _settlements(audits)
    out = A.analyze(audits, roster, _scoring(), scales, settlements=seals)
    assert out["schema"] == A.SCHEMA
    assert out["descriptive_only"] is True and out["confirmatory_claim"] is False
    assert out["equivalence_claim"] is False
    primary = out["primary_contrast"]
    assert primary["role"] == "primary" and primary["arms"] == "K_minus_P"
    assert primary["status"] == "OK" and primary["estimable"] is True
    assert primary["theta"] > 0 and primary["ci95"][0] > 0
    assert primary["position"]["zero"]["above_zero"] is True
    assert primary["position"]["margin"]["margin"] == 0.20
    assert set(out["reference_contrasts"]) == {"K-L", "K-X", "P-L", "P-X", "L-X"}
    for doc in out["reference_contrasts"].values():
        assert doc["role"] == "reference" and doc["descriptive_only"] is True
        assert doc["equivalence_claim"] is False
    assert out["arm_summaries"]["K"]["complete_all_tasks"] is True
    assert out["arm_summaries"]["K"]["equal_task_mean_normalized"] is not None
    assert out["missingness"]["total_missing_endpoints"] == 0
    assert out["missingness"]["cap_stops_by_arm"]["X"] == len(roster["starts"])
    # Both legal endings are caps. Isolate the single X STOP for the original count check.
    one = copy.deepcopy(audits)
    for s in one["starts"][1:]:
        s["arms"]["X"] = {"status": "MISSING"}
    single = A.analyze(one, roster, _scoring(), scales, settlements=_settlements(one))
    assert single["missingness"]["cap_stops_by_arm"]["X"] == 1
    assert out["first_actionable_disagreements"][roster["starts"][0]["campaign_id"]]["found"] is True
    # A missing primary endpoint blocks the planned complete-pair interpretation.
    missing = _audits(roster, scales["sigma_node"], missing_k=True, include_traces=False)
    out_missing = A.analyze(missing, roster, _scoring(), scales, settlements=_settlements(missing))
    assert out_missing["status"] == "MISSING_PRIMARY"
    assert out_missing["missingness"]["primary_missing"] is True
    assert out_missing["missingness"]["by_arm"]["K"] == 1
    assert out_missing["primary_contrast"]["estimable"] is False
    assert out_missing["primary_contrast"]["theta"] is None
    assert out_missing["primary_contrast"]["planned_complete_pair_interpretation"] is False
    # A non-descriptive config is refused.
    bad = _scoring()
    bad["descriptive_only"] = False
    with pytest.raises(A.B4FAnalysisError):
        A.analyze(audits, roster, bad, scales)


def test_first_actionable_disagreement_matching_rules():
    a = [
        {"pre_action_history_sha256": "h0", "proposal_sha256": "p0",
         "remaining": {"runs": 20}, "action": "keep"},
        {"pre_action_history_sha256": "h1", "proposal_sha256": "p1",
         "remaining": {"runs": 19}, "action": "keep"},
    ]
    b = copy.deepcopy(a)
    b[1]["action"] = "discard"
    res = A.first_actionable_disagreement(a, b)
    assert res["found"] is True and res["step"] == 1
    assert res["pre_action_history_sha256"] == "h1"
    # A proposal divergence before any action difference is separate.
    c = copy.deepcopy(a)
    c[1]["proposal_sha256"] = "p2"
    assert A.first_actionable_disagreement(a, c)["reason"] == "proposal_divergence"
    # A mismatched/unavailable prefix is never matched by ordinal position.
    d = copy.deepcopy(a)
    d[1]["pre_action_history_sha256"] = "h-other"
    assert A.first_actionable_disagreement(a, d)["reason"] == "unavailable_prefix"
    assert A.first_actionable_disagreement(a, a[:1])["reason"] == "unavailable_prefix"
    assert A.first_actionable_disagreement(a, copy.deepcopy(a))["reason"] == "no_disagreement"


def test_analysis_requires_runner_seals_and_only_policy_endings():
    roster = R.build_roster(14)
    scales = R.load_task_scales(REPO / CONSTANTS_REL)
    audits = _audits(roster, scales["sigma_node"])
    seals = _settlements(audits)
    rec = audits["starts"][0]
    cid = rec["campaign_id"]
    doc = rec["arms"]["K"]
    term = doc["search_terminal"]
    for end in ("error", "no_fundable_candidate", "other", "", None):
        term.update(ended_on=end, cap_stop=False)
        doc.update(search_terminal_sha256=A.terminal_digest(term), cap_stop=False)
        fresh = _settlements(audits)
        assert not A.authenticated_endpoint(doc, cid, "K", rec["attempt_id"],
                                            start=rec, settlement=fresh[cid])
    term.update(ended_on="llm_call_cap", cap_stop=True)
    doc.update(search_terminal_sha256=A.terminal_digest(term), cap_stop=True)
    forged = _settlements(audits)
    for key in ("terminal_seals", "audit_start_sha256"):
        expected = copy.deepcopy(forged)
        expected[cid]["evidence"][key] = seals[cid]["evidence"][key]
        report = A.analyze(audits, roster, _scoring(), scales, settlements=expected)
        assert report["status"] == "MISSING_PRIMARY"
        assert report["missingness"]["by_arm"]["K"] == 1
    assert A.analyze(audits, roster, _scoring(), scales)["status"] == "MISSING_PRIMARY"
    doc["audit_raw_gains"][0] += 1
    assert not A.authenticated_endpoint(doc, cid, "K", rec["attempt_id"],
                                        start=rec, settlement=forged[cid])
