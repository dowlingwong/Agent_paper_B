"""Synthetic tests for the §4A pilot roster, batch driver, audit runner and blinded summary."""
from __future__ import annotations

import copy
import hashlib
import io
import json
import math
from pathlib import Path

import pytest
from scipy import stats

from r1.c3 import a4_audit_plan as AP
from r1.c3 import a4_audit_runner as AR
from r1.c3 import a4_campaign_runner as R
from r1.c3 import a4_pilot_batch as PB
from r1.c3 import a4_seed_roster as RS
from r1.c3 import a4_variance_summary as VS
from r1.c3.d3 import adapter as A
from r1.c3.d3 import audit as G6
from r1.c3.d3.snapshots import config_sha256

CONSTANTS = "docs/r1/reports/d3_g2_20261127/d3_constants.json"
NOISE = "results/r1/noise/D28_REPAIR_20261027/summary.json"
PREDECL = "docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261122.md"
SPLIT = "r1/c3/splits/c3_p3_split_v1.json"
REPO = Path(A.REPO)


def _sha(path: Path | str) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _write_roster(tmp_path: Path, roster: dict | None = None) -> tuple[Path, dict]:
    roster = roster or RS.build_roster()
    path = tmp_path / "roster.json"
    path.write_text(json.dumps(roster, indent=1, sort_keys=True) + "\n")
    return path, roster


def _pins_doc(tmp_path: Path, *, limits: dict | None = None) -> dict:
    x_model = tmp_path / "x_model.json"
    x_model.write_text("{}\n")
    model = tmp_path / "gemma.gguf"
    model.write_bytes(b"model-bytes")
    server = tmp_path / "llama-server"
    server.write_bytes(b"server-bytes")
    limit_doc = {
        "pair_hours_first": 25.1, "pair_hours_retry": 2.5,
        "manager_requests": 8960, "charged_runs": 2240, "audit_fits": 2240,
        "max_attempts": 2,
    }
    if limits:
        limit_doc.update(limits)
    d3 = {
        "schema": A.SCHEMA, "stage": "b", "campaign_model": "NVIDIA L40S",
        "campaign_model_source": {
            "path": "docs/r1/proposals/d3_design_20261126/D3_G1_G6_DESIGN_20261126.md",
            "sha256": "b" * 64},
        "proposer": {"model": "gemma4_31b", "alias": "gemma4_31b",
                     "base_url": "http://127.0.0.1:18087/v1", "model_sha256": _sha(model),
                     "schema": "manager_proposal/v1", "temperature": 0.2, "thinking": False},
        "harness_commit": A.HARNESS_PIN,
        "constants": {"path": CONSTANTS, "sha256": _sha(REPO / CONSTANTS)},
        "noise": {"path": NOISE, "sha256": _sha(REPO / NOISE)},
        "predeclaration": {"path": PREDECL, "sha256": _sha(REPO / PREDECL)},
        "split": {"path": SPLIT, "sha256": _sha(REPO / SPLIT)},
        "W": 20, "llm_cap": 80, "trial_budget": 80, "memory_mode": "append_only_summary",
        "verify_runs": 2, "verify_seed_base": 20000, "verify_split_policy": "vary",
        "nodes": list(A.D3_NODES), "arms": ["A3", "A5"],
        "route": {"llama_server_sha256": _sha(server)},
    }
    return {
        "schema": PB.PINS_SCHEMA,
        "code_commit": "c" * 40,
        "d3": d3,
        "a4_pins": {
            "sidecar": {"url": "http://127.0.0.1:18088", "expected_digest": "a" * 64},
            "x_model": {"path": str(x_model), "sha256": "b" * 64},
        },
        "runtime": {
            "proposer_model_path": str(model), "proposer_server_path": str(server),
            "sidecar_health_url": "http://127.0.0.1:18088/health",
        },
        "memory": {
            "proposer_gpu_uuid": "GPU-proposer", "sidecar_gpu_uuid": "GPU-sidecar",
            "proposer_min_free_mib": 23608, "sidecar_min_free_mib": 11390,
            "poll_seconds": 0.01,
        },
        "limits": limit_doc,
        "repo_root": str(REPO),
        "harness_root": str(tmp_path / "harness"),
        "observed_path": str(tmp_path / "observed.json"),
    }


def _write_pins(tmp_path: Path, *, limits: dict | None = None) -> tuple[Path, dict]:
    doc = _pins_doc(tmp_path, limits=limits)
    (tmp_path / "observed.json").write_text(json.dumps({"model": "NVIDIA L40S"}) + "\n")
    path = tmp_path / "pins.json"
    path.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    return path, doc


# --------------------------------------------------------------------------- roster

def test_roster_counts_blocks_balance_digest_and_collision_refusal(tmp_path):
    roster = RS.build_roster()
    assert len(roster["starts"]) == 56
    assert roster["start_block"] == [11_000_001, 11_000_056]
    assert roster["audit_block"] == [11_200_001, 11_200_560]
    assert roster["confirmation_block"] == [11_100_001, 11_100_427]
    assert roster["audit_reserved_block"] == [11_200_001, 11_204_830]
    by_task: dict[str, list] = {}
    for row in roster["starts"]:
        assert len(row["audit_seeds"]) == 10
        by_task.setdefault(row["task"], []).append(row)
    assert list(by_task) == list(RS.TASKS)
    assert all(len(rows) == 8 for rows in by_task.values())
    assert all(sum(r["arm_order"] == ["F", "X"] for r in rows) == 4 for rows in by_task.values())
    assert RS.check_roster(roster)["verdict"] == "PASS"
    assert roster["roster_sha256"] == RS.build_roster()["roster_sha256"]
    # The originally proposed block collides with Paper C's registry claim range.
    with pytest.raises(RS.RosterError, match="collision"):
        RS.build_roster(start_base=3_000_001, audit_base=3_200_001,
                        confirmation_block=(3_100_001, 3_100_427))
    # CLI writes a digest-bound roster and refuses an existing output.
    path = tmp_path / "roster.json"
    assert RS.main(["--out", str(path)]) == 0
    loaded = json.loads(path.read_text())
    assert loaded["roster_sha256"] == roster["roster_sha256"]
    assert RS.main(["--out", str(path)]) == 2
    tampered = copy.deepcopy(loaded)
    tampered["starts"][0]["arm_order"] = ["X", "F"] if loaded["starts"][0]["arm_order"] == ["F", "X"] else ["F", "X"]
    with pytest.raises(RS.RosterError, match="roster_sha256"):
        RS.check_roster(tampered)


# --------------------------------------------------------------------------- batch driver

def _fake_runner_factory(behaviour=None):
    calls: list[dict] = []
    counter = {"n": 0}

    def runner(manifest_path, attempt_dir, *, manifest_sha256, attempt, prior_terminal,
               observed, harness, repo_root):
        counter["n"] += 1
        doc = json.loads(Path(manifest_path).read_text())
        a4 = doc["a4"]
        campaign_id = a4["start"]["campaign_id"]
        arm = a4["arm"]
        calls.append({
            "manifest_path": str(manifest_path), "manifest_sha256": manifest_sha256,
            "attempt_dir": str(attempt_dir), "attempt": attempt,
            "prior_terminal": str(prior_terminal) if prior_terminal is not None else None,
            "campaign_id": campaign_id, "arm": arm, "arm_order": list(a4["arm_order"]),
            "observed": observed, "root_kind": str(repo_root),
        })
        if behaviour is None:
            status, error = "COMPLETE", None
        else:
            status, error = behaviour(call_index=counter["n"], campaign_id=campaign_id,
                                      arm=arm, attempt=attempt, prior_terminal=prior_terminal)
        adir = Path(attempt_dir)
        adir.mkdir(parents=True, exist_ok=False)
        intent = {"schema": R.INTENT_SCHEMA, "status": "RUNNING",
                  "started_utc": "2026-12-16T10:00:00Z",
                  "campaign_id": campaign_id, "arm": arm, "attempt": attempt}
        (adir / "intent.json").write_text(json.dumps(intent, indent=1, sort_keys=True) + "\n")
        chunk = adir / "chunk"
        chunk.mkdir()
        summary = {
            "schema": "r1_d3_chunk_summary/v1",
            "worker_runs": 20 if status == "COMPLETE" else 0,
            "llm_calls": 80 if status == "COMPLETE" else 0,
        }
        raw_summary = (json.dumps(summary, indent=1, sort_keys=True) + "\n").encode()
        (chunk / "summary.json").write_bytes(raw_summary)
        terminal = {
            "schema": R.TERMINAL_SCHEMA, "status": status,
            "retry_allowed": status == "INFRASTRUCTURE_STOP", "error": error,
            "manifest_sha256": manifest_sha256, "attempt": attempt,
            "arm": arm, "campaign_id": campaign_id,
            "completed_utc": "2026-12-16T10:00:01Z",
            "records_written": 20 if status == "COMPLETE" else 0,
            "chunk_summary_sha256": hashlib.sha256(raw_summary).hexdigest(),
        }
        (adir / "terminal.json").write_text(json.dumps(terminal, indent=1, sort_keys=True) + "\n")
        return terminal

    runner.calls = calls
    return runner


def _patch_preconditions(monkeypatch):
    seen = {"checkout": 0, "harness": 0, "digests": 0, "memory": 0}

    def checkout(root, commit):
        seen["checkout"] += 1

    def harness(root, commit):
        seen["harness"] += 1

    def digests(pins, *, sidecar_probe=None):
        seen["digests"] += 1
        return {}

    def memory(pins, **kwargs):
        seen["memory"] += 1
        return {"proposer_free_mib": 25000.0, "sidecar_free_mib": 15000.0, "waits": 0}

    monkeypatch.setattr(PB, "verify_checkout", checkout)
    monkeypatch.setattr(PB, "verify_harness", harness)
    monkeypatch.setattr(PB, "verify_runtime_digests", digests)
    monkeypatch.setattr(PB, "wait_for_memory", memory)
    return seen


def test_batch_dry_run_prints_plan_and_touches_nothing(tmp_path, monkeypatch):
    roster_path, roster = _write_roster(tmp_path)
    pins_path, _ = _write_pins(tmp_path)
    out = tmp_path / "batch-out"
    called = []
    monkeypatch.setattr(PB, "_load_observed", lambda *a, **k: called.append("observed"))
    plan = PB.run_batch(roster_path, pins_path, out, dry_run=True,
                        campaign_runner=lambda *a, **k: called.append("runner"))
    assert plan["dry_run"] is True and plan["campaigns"] == 112
    assert len(plan["manifests"]) == 112
    assert not out.exists() and not called
    # Both arms of a start run consecutively in the drawn order.
    for i in range(0, 112, 2):
        first, second = plan["manifests"][i], plan["manifests"][i + 1]
        assert first["campaign_id"] == second["campaign_id"]
        assert [first["arm"], second["arm"]] == first["arm_order"]
        assert second["arm_order"] == first["arm_order"]
        assert first["task"] == roster["starts"][i // 2]["task"]


def test_batch_cli_dry_run_touches_nothing(tmp_path, capsys):
    roster_path, _ = _write_roster(tmp_path)
    pins_path, _ = _write_pins(tmp_path)
    rc = PB.main(["--roster", str(roster_path), "--pins", str(pins_path), "--dry-run"])
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["dry_run"] is True and out["campaigns"] == 112
    assert not (tmp_path / "batch-out").exists()


def test_batch_runs_112_manifests_in_order_and_validates(tmp_path, monkeypatch):
    roster_path, roster = _write_roster(tmp_path)
    pins_path, _ = _write_pins(tmp_path)
    seen = _patch_preconditions(monkeypatch)
    runner = _fake_runner_factory()
    out = tmp_path / "batch"
    result = PB.run_batch(roster_path, pins_path, out, observed={"model": "NVIDIA L40S"},
                          campaign_runner=runner)
    assert result["status"] == "COMPLETE" and result["campaigns_completed"] == 112
    assert result["attempts_run"] == 112
    assert result["usage"]["charged_runs"] == 2240
    assert result["usage"]["manager_requests"] == 8960
    assert result["usage"]["audit_fits"] == 2240
    assert seen == {"checkout": 112, "harness": 112, "digests": 112, "memory": 112}
    assert len(runner.calls) == 112
    assert len(list((out / "manifests").glob("*.json"))) == 112
    for i in range(0, 112, 2):
        a, b = runner.calls[i], runner.calls[i + 1]
        assert a["campaign_id"] == b["campaign_id"] == roster["starts"][i // 2]["campaign_id"]
        assert [a["arm"], b["arm"]] == a["arm_order"] == b["arm_order"]
    # Every written manifest is a valid §4A v2 manifest bound to its own start/arm.
    for path in sorted((out / "manifests").glob("*.json")):
        doc = json.loads(path.read_text())
        info = R.validate_manifest(doc, base_dir=REPO, repo_root=REPO)
        assert info.arm in ("F", "X")
    assert len({c["manifest_sha256"] for c in runner.calls}) == 112


def test_batch_retry_only_after_infrastructure_stop_and_resume(tmp_path, monkeypatch):
    roster_path, roster = _write_roster(tmp_path)
    pins_path, _ = _write_pins(tmp_path, limits={"charged_runs": 20})
    _patch_preconditions(monkeypatch)

    def behaviour(*, call_index, campaign_id, arm, attempt, prior_terminal):
        if call_index == 1 and attempt == 1:
            return "INFRASTRUCTURE_STOP", "simulated proposer loss"
        return "COMPLETE", None

    runner1 = _fake_runner_factory(behaviour)
    out = tmp_path / "batch"
    result1 = PB.run_batch(roster_path, pins_path, out, observed={}, campaign_runner=runner1)
    assert result1["status"] == "LIMIT_STOP"
    assert result1["campaigns_completed"] == 1
    assert [(c["attempt"], c["campaign_id"], c["arm"]) for c in runner1.calls] == [
        (1, roster["starts"][0]["campaign_id"], roster["starts"][0]["arm_order"][0]),
        (2, roster["starts"][0]["campaign_id"], roster["starts"][0]["arm_order"][0]),
    ]
    first, retry = runner1.calls
    assert first["prior_terminal"] is None
    assert retry["prior_terminal"].endswith("attempt-01/terminal.json")
    assert retry["attempt_dir"] != first["attempt_dir"] and retry["attempt_dir"].endswith("attempt-02")
    assert retry["manifest_sha256"] == first["manifest_sha256"]
    # Normal pins (higher cap) resume from the terminal records without re-entering attempt-01.
    pins2_path, _ = _write_pins(tmp_path, limits={"charged_runs": 2240})
    runner2 = _fake_runner_factory()
    result2 = PB.run_batch(roster_path, pins2_path, out, observed={}, campaign_runner=runner2)
    assert result2["status"] == "COMPLETE" and result2["campaigns_completed"] == 112
    assert result2["attempts_run"] == 111  # first arm already complete via its retry; the rest run once
    assert all(c["attempt"] == 1 and c["prior_terminal"] is None for c in runner2.calls)
    assert runner2.calls[0]["campaign_id"] == roster["starts"][0]["campaign_id"]
    assert runner2.calls[0]["arm"] == roster["starts"][0]["arm_order"][1]


def test_batch_refuses_incomplete_attempt_before_rerun(tmp_path, monkeypatch):
    roster_path, roster = _write_roster(tmp_path)
    pins_path, _ = _write_pins(tmp_path)
    _patch_preconditions(monkeypatch)
    out = tmp_path / "batch"
    first = roster["starts"][0]
    incomplete = out / "attempts" / first["campaign_id"] / first["arm_order"][0] / "attempt-01"
    incomplete.mkdir(parents=True)
    (incomplete / "intent.json").write_text("{}\n")
    runner = _fake_runner_factory()
    result = PB.run_batch(roster_path, pins_path, out, observed={}, campaign_runner=runner)
    assert result["status"] == "STOPPED" and "incomplete" in result["stop_reason"]
    assert runner.calls == []


def test_batch_precondition_failure_prevents_runner(tmp_path, monkeypatch):
    roster_path, _ = _write_roster(tmp_path)
    pins_path, _ = _write_pins(tmp_path)
    _patch_preconditions(monkeypatch)
    monkeypatch.setattr(PB, "verify_checkout",
                        lambda root, commit: (_ for _ in ()).throw(PB.BatchError("tree dirty")))
    runner = _fake_runner_factory()
    result = PB.run_batch(roster_path, pins_path, tmp_path / "batch", observed={},
                          campaign_runner=runner)
    assert result["status"] == "STOPPED" and "tree dirty" in result["stop_reason"]
    assert runner.calls == []


def test_batch_waits_for_memory_before_start(tmp_path):
    doc = _pins_doc(tmp_path)
    readings = [
        {"GPU-proposer": 20000.0, "GPU-sidecar": 20000.0},
        {"GPU-proposer": 24000.0, "GPU-sidecar": 12000.0},
    ]
    sleeps: list[float] = []

    def probe():
        return readings[len(sleeps)]

    result = PB.wait_for_memory(doc, memory_probe=probe, sleep=sleeps.append)
    assert result["waits"] == 1 and sleeps == [0.01]
    assert result["proposer_free_mib"] == 24000.0 and result["sidecar_free_mib"] == 12000.0


def test_batch_does_not_start_while_memory_is_low(tmp_path, monkeypatch):
    roster_path, roster = _write_roster(tmp_path)
    pins_path, _ = _write_pins(tmp_path, limits={"charged_runs": 20})
    for name in ("verify_checkout", "verify_harness", "verify_runtime_digests"):
        monkeypatch.setattr(PB, name, lambda *a, **k: None)
    readings = [
        {"GPU-proposer": 20000.0, "GPU-sidecar": 20000.0},
        {"GPU-proposer": 24000.0, "GPU-sidecar": 12000.0},
    ]
    seen_probes: list[int] = []
    sleeps: list[float] = []

    def probe():
        seen_probes.append(1)
        return readings[min(len(seen_probes) - 1, len(readings) - 1)]

    runner = _fake_runner_factory()
    result = PB.run_batch(
        roster_path, pins_path, tmp_path / "batch", observed={}, campaign_runner=runner,
        memory_probe=probe, sleep=sleeps.append,
    )
    assert result["status"] == "LIMIT_STOP" and len(runner.calls) == 1
    assert sleeps == [0.01] and len(seen_probes) == 2
    assert runner.calls[0]["campaign_id"] == roster["starts"][0]["campaign_id"]


def test_runtime_digest_check_and_sidecar_health_probe(tmp_path):
    pins_path, _ = _write_pins(tmp_path)
    pins, _, _ = PB.load_pins(pins_path)
    expected = pins["a4_pins"]["sidecar"]["expected_digest"]
    got = PB.verify_runtime_digests(pins, sidecar_probe=lambda url: expected)
    assert got["sidecar_digest"] == expected
    with pytest.raises(PB.BatchError, match="sidecar digest"):
        PB.verify_runtime_digests(pins, sidecar_probe=lambda url: "0" * 64)
    Path(pins["runtime"]["proposer_model_path"]).write_bytes(b"changed")
    with pytest.raises(PB.BatchError, match="proposer model sha256"):
        PB.verify_runtime_digests(pins, sidecar_probe=lambda url: expected)


def test_git_checkout_and_harness_verification(tmp_path):
    import subprocess

    def git(repo, *args):
        return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout.strip()

    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init")
    git(repo, "config", "user.email", "test@example.invalid")
    git(repo, "config", "user.name", "test")
    (repo / "a.txt").write_text("a\n")
    git(repo, "add", "a.txt")
    git(repo, "commit", "-m", "one")
    head = git(repo, "rev-parse", "HEAD")
    PB.verify_checkout(repo, head)
    PB.verify_harness(repo, head)
    (repo / "a.txt").write_text("dirty\n")
    with pytest.raises(PB.BatchError, match="not clean"):
        PB.verify_checkout(repo, head)
    with pytest.raises(PB.BatchError, match="dirty"):
        PB.verify_harness(repo, head)
    with pytest.raises(PB.BatchError, match="differs"):
        PB.verify_checkout(repo, "0" * 40)


# --------------------------------------------------------------------------- audit runner

def _synthetic_plan() -> dict:
    start_cfg = {"train.py": "X = 1\n"}
    final_f = {"train.py": "X = 2\n"}
    final_x = {"train.py": "X = 3\n"}
    seeds = [11_200_001 + i for i in range(10)]
    rows = []
    for arm, final in (("F", final_f), ("X", final_x)):
        rows.append({
            "campaign_dir": f"/synthetic/{arm}",
            "attempt_dir": f"/synthetic/{arm}/attempt-01",
            "manifest_path": f"/synthetic/{arm}/manifest.json",
            "manifest_sha256": "f" * 64,
            "attempt": 1, "stage": R.STAGE, "arm": arm, "node": "digits_mlp",
            "start_seed": 11_000_001, "repetition": 0,
            "campaign_id": "digits_mlp__s11000001", "audit_seeds": seeds,
            "configs": [
                {"role": "start", "config_sha256": config_sha256(start_cfg),
                 "seeds": seeds, "config": start_cfg},
                {"role": "final", "config_sha256": config_sha256(final),
                 "seeds": seeds, "config": final},
            ],
        })
    return {"schema": AP.SCHEMA, "k": AP.K, "campaign_count": 2,
            "audit_seeds_source": "manifest a4.audit_seeds (verbatim)",
            "campaigns": rows}


def _fake_audit_runner(calls, *, fail_final_for=None):
    def runner(node, files, seeds):
        digest = config_sha256(files)
        calls.append((node, digest, tuple(seeds), files["train.py"]))
        if fail_final_for is not None and files["train.py"] == fail_final_for:
            raise G6.AuditStop("synthetic audit failure")
        base = {"X = 1\n": 1.0, "X = 2\n": 2.5, "X = 3\n": 3.0}.get(files["train.py"], 0.0)
        return [G6.Run(seed=int(s), metric=base + 0.001 * int(s),
                       run_sha256=hashlib.sha256(f"{digest}:{s}".encode()).hexdigest())
                for s in seeds]
    return runner


def test_audit_runner_shares_start_once_and_records_only(tmp_path):
    calls: list = []
    plan = _synthetic_plan()
    sigma = {"digits_mlp": 0.5}
    records = AR.run_audit_plan(plan, tmp_path / "audit", sigma_by_task=sigma,
                                runner=_fake_audit_runner(calls))
    assert records["status"] == "COMPLETE"
    assert len(records["starts"]) == 1 and len(records["campaigns"]) == 2
    start_calls = [c for c in calls if c[3] == "X = 1\n"]
    assert len(start_calls) == 1 and len(start_calls[0][2]) == 10
    assert [c[3] for c in calls] == ["X = 1\n", "X = 2\n", "X = 3\n"]
    for row in records["campaigns"]:
        assert row["status"] == "COMPLETE" and len(row["runs"]) == 10
        assert row["y_raw"] > 0 and row["Y"] == pytest.approx(row["y_raw"] / 0.5)
    out = tmp_path / "audit"
    assert (out / "audit_records.json").is_file() and (out / "SHA256SUMS").is_file()
    assert (out / "cache.jsonl").is_file()


def test_audit_runner_start_config_shared_and_unchanged_final_reuses_cache(tmp_path):
    calls: list = []
    plan = _synthetic_plan()
    start_cfg = plan["campaigns"][0]["configs"][0]["config"]
    for row in plan["campaigns"]:
        final = row["configs"][1]
        final["config"] = copy.deepcopy(start_cfg)
        final["config_sha256"] = config_sha256(start_cfg)
    records = AR.run_audit_plan(plan, tmp_path / "audit-eq", sigma_by_task={"digits_mlp": 0.5},
                                runner=_fake_audit_runner(calls))
    assert records["status"] == "COMPLETE"
    assert len(calls) == 1 and calls[0][3] == "X = 1\n"
    assert all(row["y_raw"] == 0.0 and row["Y"] == 0.0 for row in records["campaigns"])


def test_audit_runner_records_missing_campaign_and_refuses_existing_output(tmp_path):
    calls: list = []
    plan = _synthetic_plan()
    records = AR.run_audit_plan(plan, tmp_path / "audit-bad", sigma_by_task={"digits_mlp": 0.5},
                                runner=_fake_audit_runner(calls, fail_final_for="X = 3\n"))
    assert records["status"] == "INCOMPLETE"
    by_arm = {row["arm"]: row for row in records["campaigns"]}
    assert by_arm["F"]["status"] == "COMPLETE" and by_arm["X"]["status"] == "FAILED"
    assert records["failures"] and records["failures"][0]["arm"] == "X"
    with pytest.raises(AR.AuditRunError, match="existing audit output"):
        AR.run_audit_plan(plan, tmp_path / "audit-bad", sigma_by_task={"digits_mlp": 0.5},
                          runner=_fake_audit_runner([]))
    bad = _synthetic_plan()
    bad["campaigns"][1]["configs"][0]["config"] = {"train.py": "X = 9\n"}
    bad["campaigns"][1]["configs"][0]["config_sha256"] = config_sha256({"train.py": "X = 9\n"})
    with pytest.raises(AR.AuditRunError, match="differ in seeds or start config"):
        AR.validate_plan(bad)


def test_audit_runner_constants_sigma_and_cli_digest(tmp_path):
    constants = json.loads((REPO / CONSTANTS).read_text())
    sigma = AR.sigma_from_constants(constants, list(RS.TASKS))
    assert set(sigma) == set(RS.TASKS)
    assert all(v > 0 and math.isfinite(v) for v in sigma.values())
    plan = _synthetic_plan()
    plan_path = tmp_path / "plan.json"
    plan_path.write_text(json.dumps(plan, indent=1, sort_keys=True) + "\n")
    plan_sha = _sha(plan_path)
    loaded, actual = AR.load_plan(plan_path, plan_sha256=plan_sha)
    assert actual == plan_sha and loaded["schema"] == AP.SCHEMA
    with pytest.raises(AR.AuditRunError, match="plan sha256"):
        AR.load_plan(plan_path, plan_sha256="0" * 64)


# --------------------------------------------------------------------------- blinded variance summary

def _audit_records_for_variance() -> dict:
    seeds = [11_200_001 + i for i in range(10)]
    campaigns = []
    base = {
        "digits_mlp": ([5.0, 5.0, 5.0, 5.0, 5.0, 5.0, 5.0, 5.0], [1.0, -1.0, 2.0, -2.0, 0.5, -0.5, 1.5, -1.5]),
        "openml_breast_w": ([1.0] * 8, [0.5, -0.5, 0.25, -0.25, 0.1, -0.1, 0.2, -0.2]),
        "openml_climate": ([2.0] * 8, [1.0, 2.0, -1.0, -2.0, 0.5, 1.5, -0.5, -1.5]),
        "openml_credit_approval": ([3.0] *8, [0.2, -0.2, 0.4, -0.4, 0.6, -0.6, 0.8, -0.8]),
        "openml_ionosphere": ([4.0] * 8, [0.0, 0.5, -0.5, 1.0, -1.0, 1.5, -1.5, 0.25]),
        "openml_sonar": ([6.0] * 8, [-0.3, 0.3, -0.6, 0.6, -0.9, 0.9, 0.1, -0.1]),
        "tabular_mlp": ([7.0] * 8, [2.0, -2.0, 1.0, -1.0, 0.0, 0.5, -0.5, 1.5]),
    }
    for task, (xs, ds) in base.items():
        for i, (x, d) in enumerate(zip(xs, ds)):
            seed = 11_000_001 + list(RS.TASKS).index(task) * 8 + i
            runs = [{"seed": s, "delta": 0.01} for s in seeds]
            campaigns.append({
                "campaign_id": f"{task}__s{seed}", "arm": "F", "node": task,
                "start_seed": seed, "status": "COMPLETE", "Y": x + d, "runs": runs,
            })
            campaigns.append({
                "campaign_id": f"{task}__s{seed}", "arm": "X", "node": task,
                "start_seed": seed, "status": "COMPLETE", "Y": x, "runs": runs,
            })
    return {"schema": AR.SCHEMA, "status": "COMPLETE", "k": 10,
            "starts": [], "campaigns": campaigns, "failures": []}


def test_variance_summary_centred_fields_and_planted_shift_invariance(tmp_path):
    records = _audit_records_for_variance()
    summary = VS.summarize_audits(records)
    assert summary["support_count"] == 56 and summary["failure_count"] == 0
    assert summary["pooled_df"] == 49 and len(summary["tasks"]) == 7
    assert summary["min_starts_per_task"] == 16 and summary["starts_per_task"] >= 16
    assert summary["starts_total"] == 7 * summary["starts_per_task"]
    assert summary["planning_power"] >= 0.80
    # Check one task's centred sample variance directly.
    digits = next(row for row in summary["tasks"] if row["task"] == "digits_mlp")
    ds = [1.0, -1.0, 2.0, -2.0, 0.5, -0.5, 1.5, -1.5]
    mean = sum(ds) / len(ds)
    expected = sum((v - mean) ** 2 for v in ds) / (len(ds) - 1)
    assert digits["sample_variance"] == pytest.approx(round(expected, 10))
    assert digits["df"] == 7
    # No forbidden field/value names in the stored JSON.
    text = VS._canonical(summary).decode().lower()
    for word in ("mean", "sign", "interval", "arm", "raw", "difference"):
        assert word not in text, word
    # A planted additive shift of F changes no byte of the output file or stdout.
    shifted = copy.deepcopy(records)
    for row in shifted["campaigns"]:
        if row["arm"] == "F":
            row["Y"] += 5.0
    out1, out2 = tmp_path / "summary1.json", tmp_path / "summary2.json"
    p1 = tmp_path / "audits1.json"
    p2 = tmp_path / "audits2.json"
    p1.write_text(json.dumps(records, indent=1, sort_keys=True) + "\n")
    p2.write_text(json.dumps(shifted, indent=1, sort_keys=True) + "\n")
    captured1, captured2 = io.StringIO(), io.StringIO()
    import contextlib
    with contextlib.redirect_stdout(captured1):
        assert VS.main(["--audits", str(p1), "--out", str(out1)]) == 0
    with contextlib.redirect_stdout(captured2):
        assert VS.main(["--audits", str(p2), "--out", str(out2)]) == 0
    assert out1.read_bytes() == out2.read_bytes()
    assert captured1.getvalue() == captured2.getvalue()


def test_variance_summary_failure_support_and_degenerate_stop(tmp_path):
    records = _audit_records_for_variance()
    victim = next(r for r in records["campaigns"] if r["node"] == "digits_mlp" and r["arm"] == "X")
    victim["status"] = "FAILED"
    summary = VS.summarize_audits(records)
    assert summary["support_count"] == 55 and summary["failure_count"] == 1
    digits = next(row for row in summary["tasks"] if row["task"] == "digits_mlp")
    assert digits["support_count"] == 7 and digits["failure_count"] == 1
    # Degenerate (zero) variance stops the sizing rule.
    degenerate = _audit_records_for_variance()
    for row in degenerate["campaigns"]:
        if row["node"] == "digits_mlp":
            row["Y"] = 5.0 if row["arm"] == "X" else 6.0
    with pytest.raises(VS.VarianceSummaryError, match="degenerate"):
        VS.summarize_audits(degenerate)
