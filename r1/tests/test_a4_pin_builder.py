"""Focused tests for the generic §4A pin builder (compute/20261217-57)."""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

import pytest

from r1.c3 import a4_pin_builder as B

REPO = Path(__file__).resolve().parents[2]
D3_INPUTS = {
    "campaign_model_source": "docs/r1/proposals/d3_design_20261126/D3_G1_G6_DESIGN_REV6_LAUNCHERS_20261126.md",
    "constants": "docs/r1/reports/d3_g2_20261127/d3_constants.json",
    "noise": "results/r1/noise/D28_REPAIR_20261027/summary.json",
    "predeclaration": "docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md",
    "split": "r1/c3/splits/c3_p3_split_v1.json",
}
DURABLE_ROOT = "/var/tmp/pbc-test-a4-root"
DURABLE_COPY = "/work/dwong/pbc-test-a4-root/campaign-copy"


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _d3_template(stage: str = "b") -> dict:
    arms = ["A3", "A5"] if stage == "b" else ["A0", "LADDER"]
    return {
        "schema": "r1_d3_campaign_manifest/v1",
        "stage": stage,
        "campaign_model": "NVIDIA L40S",
        "harness_commit": "9bb416805175149eb87b71f28d77530572aa4bce",
        "W": 20,
        "llm_cap": 80,
        "trial_budget": 80,
        "memory_mode": "append_only_summary",
        "verify_runs": 2,
        "verify_seed_base": 20000,
        "verify_split_policy": "vary",
        "nodes": ["digits_mlp", "openml_breast_w", "tabular_mlp"],
        "arms": arms,
        "proposer": {
            "model": "gemma4_31b", "alias": "gemma4_31b",
            "base_url": "http://127.0.0.1:18087/v1",
            "model_sha256": "a" * 64, "schema": "manager_proposal/v1",
            "temperature": 0.2, "thinking": False,
        },
        "route": {
            "account": "dwong", "host": "deepthought2", "driver": "570.211.01",
            "launcher": "direct", "cpu_affinity": "80-87", "cpu_lease_path": None,
            "llama_server_sha256": "b" * 64,
            "llama_server_upstream_sha256": "c" * 64,
            "llama_server_build": "test-build",
            "scope": "test scope",
            "server_argv": ["llama-server", "--port", "18087"],
            "sidecar_url": "http://127.0.0.1:18088",
            "environment": {
                "harness_commit": "9bb416805175149eb87b71f28d77530572aa4bce",
                "interpreter_sha256": "d" * 64,
                "note": "worker", "packages": {"numpy": "2.4.4", "pandas": "3.0.3",
                                              "scikit-learn": "1.8.0", "scipy": "1.17.1"},
                "prefix": "/opt/worker", "python": "/opt/worker/bin/python3",
                "python_real": "/opt/worker/bin/python3.13", "python_version": "3.13.15",
                "role": "worker", "site_packages_extra": "/ceph/pydeps",
                "package_list_sha256": "e" * 64,
            },
            "controller_environment": {
                "interpreter_sha256": "f" * 64, "note": "controller",
                "packages": {"numpy": "1.26.4", "pandas": "2.2.2", "scikit-learn": "1.5.1"},
                "prefix": "/opt/controller", "python": "/opt/controller/bin/python3",
                "python_real": "/opt/controller/bin/python3.12", "python_version": "3.12.2",
                "role": "controller", "site_packages_extra": "/ceph/pydeps",
            },
            "sidecar_runtime": {
                "interpreter_sha256": "f" * 64, "note": "sidecar",
                "packages": {"numpy": "1.26.4", "torch": "2.5.1+cu121"},
                "prefix": "/opt/controller", "python": "/opt/controller/bin/python3",
                "python_real": "/opt/controller/bin/python3.12", "python_version": "3.12.2",
                "role": "sidecar", "site_packages_extra": "/ceph/pydeps",
                "torch": "2.5.1+cu121", "transformers": "5.17.0",
            },
        },
    }


def _environment(include_l: bool = True) -> dict:
    d3 = _d3_template("b")
    for key, path in D3_INPUTS.items():
        d3[key] = {"path": path}
    env = {
        "schema": B.ENV_SCHEMA,
        "code_commit": "61499926743081aa83d500a1870dc566721a8db9",
        "cpu_affinity": "80-87",
        "cpu_affinity_list": list(range(80, 88)),
        "lease_scope": "test host cards; own-job flock lease",
        "memory": {
            "poll_seconds": 10, "proposer_gpu_uuid": "GPU-proposer",
            "sidecar_gpu_uuid": "GPU-sidecar", "proposer_min_free_mib": 23608,
            "sidecar_min_free_mib": 11390, "proposer_running_min_free_mib": 2048,
            "sidecar_running_min_free_mib": 2048,
        },
        "runtime": {
            "proposer_health_url": "http://127.0.0.1:18087/health",
            "proposer_model_path": "/ceph/model.gguf",
            "proposer_server_path": "/ceph/llama-server",
            "sidecar_health_url": "http://127.0.0.1:18088/health",
        },
        "a4_pins": {"sidecar": {"expected_digest": "9" * 64,
                                "url": "http://127.0.0.1:18088"}},
        "audit_worker": {
            "worker_python": "/opt/worker/bin/python3", "worker_prefix": "/opt/worker",
            "worker_versions": {"numpy": "2.4.4", "pandas": "3.0.3",
                                "scikit-learn": "1.8.0", "scipy": "1.17.1"},
            "package_list_sha256": "e" * 64,
        },
        "audit_data_caches": {"tree_sha256": {"openml_breast_w": "8" * 64}},
        "audit_thread_vars": {
            "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
            "OPENBLAS_NUM_THREADS": "1", "NUMEXPR_NUM_THREADS": "1",
        },
        "d3": d3,
        "storage_rates": {
            "per_campaign": {"bytes": 853754, "entries": 127},
            "per_audit_fit_source": {
                "total_fits": 2240, "total_bytes": 19221276, "total_entries": 11972,
            },
        },
        "audit_fit_accounting": {
            "per_start_fits": 10, "per_campaign_final_fits": 10,
            "per_campaign_ceiling": 20,
        },
    }
    if include_l:
        l_template = _d3_template("a")
        for key, path in D3_INPUTS.items():
            l_template[key] = {"path": path}
        env["d3_templates"] = {"L": l_template}
    return env


def _write_root_inputs(root: Path, roster: dict, *, wrapper_sha_text: str = "wrapper-v1") -> None:
    root.mkdir(parents=True, exist_ok=True)
    (root / "roster.json").write_text(json.dumps(roster, indent=1, sort_keys=True) + "\n")
    (root / "x_model.json").write_bytes(b'{"schema":"x","value":1}\n')
    (root / "donor_counts.json").write_bytes(b'{"donor":1}\n')
    (root / "folds.json").write_bytes(b'{"folds":1}\n')
    (root / "launch_wrapper.py").write_text(f"# {wrapper_sha_text}\nprint('wrapper')\n")
    (root / "lease_runner.py").write_text("print('lease')\n")
    (root / "clientdeps.sha256").write_text("a" * 64 + "  clientdeps/a.py\n" + "b" * 64 + "  clientdeps/b.py\n")
    for key in D3_INPUTS:
        pass


def _roots(root: Path, roster_sha: str, *, with_copy: bool = True) -> dict:
    roots = {
        "durable_root": DURABLE_ROOT,
        "batch_output_root": f"{DURABLE_ROOT}/batch-output",
        "repo_root": f"{DURABLE_ROOT}/src",
        "harness_root": "/ceph/harness",
        "observed_path": f"{DURABLE_ROOT}/observed.json",
        "lease_lock_dir": f"{DURABLE_ROOT}/r1_locks",
        "lease_record_dir": f"{DURABLE_ROOT}/lease-records",
        "x_model_path": f"{DURABLE_ROOT}/x_model.json",
        "roster_path": f"{DURABLE_ROOT}/roster.json",
        "donor_counts_path": f"{DURABLE_ROOT}/donor_counts.json",
        "folds_path": f"{DURABLE_ROOT}/folds.json",
        "launch_wrapper_path": f"{DURABLE_ROOT}/launch_wrapper.py",
        "lease_runner_path": f"{DURABLE_ROOT}/lease_runner.py",
        "audit_data_cache_root": f"{DURABLE_ROOT}/data_cache",
        "clientdeps": {"path": f"{DURABLE_ROOT}/clientdeps",
                       "list_path": f"{DURABLE_ROOT}/clientdeps.sha256"},
        "storage": {
            "checked_utc": "2026-12-17T15:20:29Z",
            "free_bytes": 592723562496,
            "free_entries": 491352182,
            "filesystem": "local disk",
        },
        "inspect_root": str(root),
        "inspect_repo": str(REPO),
    }
    if with_copy:
        roots["durable_copy_root"] = DURABLE_COPY
    return roots


def _limits(campaigns: int, *, ceiling: int = 20) -> dict:
    return {
        "pair_hours_first": 21.28,
        "pair_hours_retry": 2.128,
        "charged_runs_first": 20 * campaigns,
        "charged_runs_retry": 2 * campaigns,
        "manager_requests_first": 80 * campaigns,
        "manager_requests_retry": 8 * campaigns,
        "audit_fits": ceiling * campaigns,
        "audit_cpu_hours": 4.3,
        "max_attempts": 2,
        "manager_request_timeout_s": 600.0,
    }


def _write_json(path: Path, doc: dict) -> Path:
    path.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    return path


def _roster_doc(arms: list[str], starts: int = 2, schema: str = "paperb_a4_seed_roster/v1") -> dict:
    rows = []
    seed = 11000001
    for index in range(starts):
        rows.append({
            "order": index, "task": "digits_mlp" if index % 2 == 0 else "tabular_mlp",
            "start_seed": seed + index,
            "campaign_id": f"task__s{seed + index}",
            "arm_order": list(arms),
            "audit_seeds": list(range(11200001 + index * 10, 11200001 + index * 10 + 10)),
        })
    return {"schema": schema, "seed": 20261216, "starts": rows, "n": starts,
            "tasks": ["digits_mlp", "tabular_mlp"], "arms": list(arms)}


def _build(tmp_path: Path, roster: dict, env: dict, limits: dict, roots: dict,
           out_dir: Path | None = None):
    out_dir = out_dir or (tmp_path / "out")
    out_dir.mkdir(parents=True, exist_ok=True)
    roster_path = tmp_path / "input_roster.json"
    _write_json(roster_path, roster)
    env_path = _write_json(tmp_path / "env.json", env)
    limits_path = _write_json(tmp_path / "limits.json", limits)
    roots_path = _write_json(tmp_path / "roots.json", roots)
    full, first, summary = B.build_pins(roster_path, env_path, limits_path, roots_path)
    return full, first, summary, (roster_path, env_path, limits_path, roots_path), out_dir


def test_two_arm_outputs_are_deterministic_and_follow_roster(tmp_path):
    roster = _roster_doc(["F", "X"], starts=2)
    root = tmp_path / "root"
    _write_root_inputs(root, roster)
    hash_roster = _sha((root / "roster.json").read_bytes())
    env = _environment(include_l=False)
    limits = _limits(campaigns=4)
    roots = _roots(root, hash_roster, with_copy=False)
    full, first, summary, input_paths, out_dir = _build(tmp_path, roster, env, limits, roots)
    assert full["admissible_campaign_ids"] == [
        "task__s11000001:F", "task__s11000001:X",
        "task__s11000002:F", "task__s11000002:X",
    ]
    assert first["admissible_campaign_ids"] == ["task__s11000001:F", "task__s11000001:X"]
    assert first["first_pair_campaign_ids"] == first["admissible_campaign_ids"]
    assert full["limits"]["audit_fits"] == 80 and first["limits"]["audit_fits"] == 40
    assert full["bindings"]["seed_registry"] == {
        "path": f"{DURABLE_ROOT}/roster.json", "sha256": hash_roster}
    assert full["bindings"]["x_model"]["sha256"] == _sha((root / "x_model.json").read_bytes())
    assert full["launch_wrapper"]["sha256"] == _sha((root / "launch_wrapper.py").read_bytes())
    assert full["lease_runner"]["sha256"] == _sha((root / "lease_runner.py").read_bytes())
    assert full["clientdeps"]["file_count"] == 2
    assert full["clientdeps"]["sha256"] == _sha((root / "clientdeps.sha256").read_bytes())
    assert "durable_copy_root" not in full and "d3_templates" not in full
    assert full["d3"]["constants"]["sha256"] == _sha((REPO / D3_INPUTS["constants"]).read_bytes())
    assert full["storage"]["full_projection"]["campaigns"] == 4
    assert full["storage"]["first_pair_projection"]["campaigns"] == 2
    # A second build produces identical bytes; outputs are not overwritten.
    out1 = tmp_path / "out1"
    out1.mkdir()
    rc = B.main(["--roster", str(input_paths[0]), "--environment", str(input_paths[1]),
                 "--limits", str(input_paths[2]), "--roots", str(input_paths[3]),
                 "--out-full", str(out1 / "pins-full.json"),
                 "--out-first-pair", str(out1 / "pins-first-pair.json")])
    assert rc == 0
    assert B.main(["--roster", str(input_paths[0]), "--environment", str(input_paths[1]),
                   "--limits", str(input_paths[2]), "--roots", str(input_paths[3]),
                   "--out-full", str(out1 / "pins-full.json"),
                   "--out-first-pair", str(out1 / "pins-first-pair.json")]) == 2
    out2 = tmp_path / "out2"
    out2.mkdir()
    assert B.main(["--roster", str(input_paths[0]), "--environment", str(input_paths[1]),
                   "--limits", str(input_paths[2]), "--roots", str(input_paths[3]),
                   "--out-full", str(out2 / "pins-full.json"),
                   "--out-first-pair", str(out2 / "pins-first-pair.json")]) == 0
    assert (out1 / "pins-full.json").read_bytes() == (out2 / "pins-full.json").read_bytes()
    assert (out1 / "pins-first-pair.json").read_bytes() == (out2 / "pins-first-pair.json").read_bytes()


def test_three_arm_confirmation_pins_validate_with_released_checker(tmp_path):
    pytest.importorskip("r1.c3.a4_confirmation_roster")
    try:
        from r1.c3 import a4_confirmation_roster as CR
        from r1.c3 import a4_pilot_batch as PB
    except Exception as exc:  # pragma: no cover - environment without harness pin
        pytest.skip(f"released §4A modules unavailable: {exc}")
    try:
        roster = CR.build_confirmation_roster(112)
    except Exception as exc:  # pragma: no cover
        pytest.skip(f"confirmation roster builder unavailable: {exc}")
    root = tmp_path / "root"
    _write_root_inputs(root, roster)
    roster_sha = _sha((root / "roster.json").read_bytes())
    env = _environment(include_l=True)
    limits = _limits(campaigns=3 * 112)
    roots = _roots(root, roster_sha, with_copy=True)
    full, first, summary, input_paths, _ = _build(tmp_path, roster, env, limits, roots)
    assert len(full["admissible_campaign_ids"]) == 336
    first_row = roster["starts"][0]
    expected_first = [f"{first_row['campaign_id']}:{arm}" for arm in first_row["arm_order"]]
    assert full["first_pair_campaign_ids"] == expected_first == first["admissible_campaign_ids"]
    assert len(expected_first) == 3
    assert full["durable_root"] == DURABLE_ROOT
    assert full["durable_copy_root"] == DURABLE_COPY
    assert full["limits"]["audit_fits"] == 6720
    assert first["limits"]["audit_fits"] == 60
    assert full["storage"]["full_projection"]["audit_fits"] == 6720
    assert full["storage"]["first_pair_projection"]["campaigns"] == 3
    assert full["bindings"]["seed_registry"]["sha256"] == roster_sha
    assert "L" in full["d3_templates"]
    assert PB.validate_pins(full, roster=roster) == full
    assert PB.validate_pins(first, roster=roster) == first
    assert summary["pins_full_sha256"] == _sha(
        (json.dumps(full, indent=1, sort_keys=True, allow_nan=False) + "\n").encode())


def test_planned_audit_fits_accepted_for_three_arms_with_one_retry(tmp_path):
    pytest.importorskip("r1.c3.a4_confirmation_roster")
    try:
        from r1.c3 import a4_confirmation_roster as CR
        from r1.c3 import a4_pilot_batch as PB
    except Exception as exc:  # pragma: no cover - environment without harness pin
        pytest.skip(f"released §4A modules unavailable: {exc}")
    try:
        roster = CR.build_confirmation_roster(112)
    except Exception as exc:  # pragma: no cover
        pytest.skip(f"confirmation roster builder unavailable: {exc}")
    root = tmp_path / "root"
    _write_root_inputs(root, roster)
    roster_sha = _sha((root / "roster.json").read_bytes())
    env = _environment(include_l=True)
    limits = _limits(campaigns=3 * 112)
    limits["audit_fits"] = 10 * (112 + 336)  # one audit per root: starts + campaigns
    roots = _roots(root, roster_sha, with_copy=True)
    full, first, summary, input_paths, _ = _build(tmp_path, roster, env, limits, roots)
    assert full["limits"]["audit_fits"] == 4480
    assert first["limits"]["audit_fits"] == 40
    assert full["storage"]["full_projection"]["audit_fits"] == 4480
    assert full["storage"]["first_pair_projection"]["audit_fits"] == 40
    accounting = full["storage"]["per_audit_fit_source"]["accounting"]
    assert "plan 4480=10*(112+336) and 40=10*(1+3); ceiling 6720/60" in accounting
    assert PB.validate_pins(full, roster=roster) == full
    assert PB.validate_pins(first, roster=roster) == first

    # Walk the batch's own admission guard over all 336 campaigns, with one
    # campaign taking its single allowed infrastructure retry.
    usage = {"pair_hours_first": 0.0, "pair_hours_retry": 0.0,
             "charged_runs_first": 0, "charged_runs_retry": 0,
             "manager_requests_first": 0, "manager_requests_retry": 0,
             "audit_fits": 0}
    started: set[str] = set()
    retried = False
    for start in roster["starts"]:
        first_of_start = start["campaign_id"] not in started
        for index, _arm in enumerate(start["arm_order"]):
            increment = 20 if (first_of_start and index == 0) else 10
            assert PB._limit_stop_reason(
                usage, full["limits"], 1, next_audit_fits=increment) is None
            if not retried:
                assert PB._limit_stop_reason(
                    usage, full["limits"], 2, next_audit_fits=increment) is None
                retried = True
            usage["audit_fits"] += increment
            if first_of_start and index == 0:
                started.add(start["campaign_id"])
    assert retried and len(started) == 112
    assert usage["audit_fits"] == 4480
    assert PB._limit_stop_reason(
        usage, full["limits"], 1, next_audit_fits=10) is not None

    bad = _limits(campaigns=3 * 112)
    bad["audit_fits"] = 4480 - 10
    with pytest.raises(B.PinBuildError, match="planned audit fits"):
        _build(tmp_path, roster, env, bad, roots, out_dir=tmp_path / "out_bad_plan")


def test_builder_recomputes_digests_and_refuses_tampering(tmp_path):
    roster = _roster_doc(["F", "X"], starts=2)
    root = tmp_path / "root"
    _write_root_inputs(root, roster)
    roster_sha = _sha((root / "roster.json").read_bytes())
    env = _environment(include_l=False)
    limits = _limits(campaigns=4)
    roots = _roots(root, roster_sha, with_copy=False)
    full1, _, _, _, _ = _build(tmp_path, roster, copy.deepcopy(env), limits, roots)
    old_wrapper = full1["launch_wrapper"]["sha256"]
    (root / "launch_wrapper.py").write_text("# changed wrapper\n")
    full2, _, _, _, _ = _build(tmp_path, roster, copy.deepcopy(env), limits, roots,
                               out_dir=tmp_path / "out2")
    assert full2["launch_wrapper"]["sha256"] != old_wrapper
    assert full2["launch_wrapper"]["sha256"] == _sha((root / "launch_wrapper.py").read_bytes())
    bad_env = copy.deepcopy(env)
    bad_env["d3"]["constants"]["sha256"] = "0" * 64
    with pytest.raises(B.PinBuildError, match="differs from computed"):
        _build(tmp_path, roster, bad_env, limits, roots, out_dir=tmp_path / "out3")
    no_l_env = _environment(include_l=False)
    three_roster = _roster_doc(["F", "X", "L"], starts=2)
    three_root = tmp_path / "three_root"
    _write_root_inputs(three_root, three_roster)
    three_roots = _roots(three_root, _sha((three_root / "roster.json").read_bytes()),
                         with_copy=False)
    with pytest.raises(B.PinBuildError, match="lacks the released L template"):
        _build(tmp_path, three_roster, no_l_env, _limits(campaigns=6), three_roots,
               out_dir=tmp_path / "out4")


def test_builder_refuses_bad_limits_and_duplicate_ids(tmp_path):
    roster = _roster_doc(["F", "X"], starts=2)
    root = tmp_path / "root"
    _write_root_inputs(root, roster)
    roster_sha = _sha((root / "roster.json").read_bytes())
    env = _environment(include_l=False)
    roots = _roots(root, roster_sha, with_copy=False)
    bad_limits = _limits(campaigns=4)
    bad_limits["audit_fits"] = 40  # below the declared ceiling
    with pytest.raises(B.PinBuildError, match="audit-fit ceiling"):
        _build(tmp_path, roster, env, bad_limits, roots, out_dir=tmp_path / "out_bad")
    dup = _roster_doc(["F", "X"], starts=2)
    dup["starts"][1]["campaign_id"] = dup["starts"][0]["campaign_id"]
    with pytest.raises(B.PinBuildError, match="campaign_id repeated"):
        _build(tmp_path, dup, env, _limits(campaigns=4), roots, out_dir=tmp_path / "out_dup")
