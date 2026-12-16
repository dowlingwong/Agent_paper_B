"""Synthetic tests for the §4A confirmation roster and frozen analysis (local/20261216-19)."""
from __future__ import annotations

import copy
import json
import subprocess

import pytest

from r1.c3 import a4_confirmation_analysis as CA
from r1.c3 import a4_confirmation_roster as CR
from r1.c3 import a4_seed_roster as RS


def _sha(path):
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_confirmation_roster_n_range_balance_blocks_digest_and_cli(tmp_path):
    roster = CR.build_confirmation_roster(112)
    assert roster["schema"] == CR.SCHEMA and roster["n"] == 112
    assert roster["starts_per_task"] == 16
    assert roster["start_block"] == [11_100_001, 11_100_112]
    assert roster["audit_block"] == [11_200_561, 11_200_561 + 112 * 10 - 1]
    assert roster["reserved_start_block"] == [11_100_001, 11_100_427]
    assert roster["reserved_audit_block"] == [11_200_561, 11_204_830]
    report = CR.check_confirmation_roster(roster)
    assert report["verdict"] == "PASS" and report["n"] == 112
    assert report["audit_k"] == 10 and report["starts"] == 112 and report["audits"] == 1120
    by_task = {}
    for row in roster["starts"]:
        assert sorted(row["arm_order"]) == ["F", "L", "X"]
        assert len(row["audit_seeds"]) == 10
        by_task.setdefault(row["task"], []).append(row)
    assert list(by_task) == list(CR.TASKS)
    assert all(len(rows) == 16 for rows in by_task.values())
    for rows in by_task.values():
        orders = [tuple(row["arm_order"]) for row in rows]
        counts = {p: orders.count(p) for p in CR.PERMUTATION_CYCLE}
        assert max(counts.values()) - min(counts.values()) <= 1
        first = {arm: sum(1 for row in rows if row["arm_order"][0] == arm) for arm in CR.ARMS}
        assert max(first.values()) - min(first.values()) <= 1
    assert CR.build_confirmation_roster(112)["roster_sha256"] == roster["roster_sha256"]
    # Upper bound uses the whole reserved range.
    full = CR.build_confirmation_roster(427)
    assert full["starts_per_task"] == 61
    assert full["start_block"] == [11_100_001, 11_100_427]
    assert full["audit_block"] == [11_200_561, 11_204_830]
    assert CR.check_confirmation_roster(full)["verdict"] == "PASS"
    # N must be an allowed balanced count.
    for bad in (111, 113, 428, 0, True, "112"):
        with pytest.raises(CR.ConfirmationRosterError):
            CR.build_confirmation_roster(bad)
    with pytest.raises(CR.ConfirmationRosterError):
        CR.build_confirmation_roster(112, seed=True)
    # Pilot roster remains valid and disjoint.
    pilot = RS.build_roster()
    assert RS.check_roster(pilot)["verdict"] == "PASS"
    assert set(r["start_seed"] for r in pilot["starts"]).isdisjoint(
        r["start_seed"] for r in roster["starts"])
    # Tampering with a recomputed digest still fails the layout/balance checks.
    tampered = copy.deepcopy(roster)
    tampered["starts"][0]["arm_order"] = ["F", "F", "F"]
    tampered["roster_sha256"] = CR._digest_body(tampered)
    with pytest.raises(CR.ConfirmationRosterError):
        CR.check_confirmation_roster(tampered)
    tampered = copy.deepcopy(roster)
    tampered["starts"][0]["audit_seeds"] = list(reversed(tampered["starts"][0]["audit_seeds"]))
    tampered["roster_sha256"] = CR._digest_body(tampered)
    with pytest.raises(CR.ConfirmationRosterError):
        CR.check_confirmation_roster(tampered)
    out = tmp_path / "confirmation-roster.json"
    assert CR.main(["--n", "112", "--out", str(out)]) == 0
    loaded = json.loads(out.read_text())
    assert loaded["roster_sha256"] == roster["roster_sha256"]
    assert CR.main(["--n", "112", "--out", str(out)]) == 2
    assert CR.main(["--n", "113", "--out", str(tmp_path / "bad.json")]) == 2


def _git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout.strip()


def test_plan_row_guard_refuses_missing_and_dirty_plan_and_accepts_row(tmp_path):
    row_text = (
        "## 10. Open decisions\n\n"
        "### 16 December 2026 — confirmation (author)\n\n"
        "| ID | Decision |\n"
        "|---|---|\n"
        f"| {CA.PLAN_ROW_ID} | Frozen confirmation stage row. |\n"
    )
    present = CA.check_stage_plan_row_text(row_text)
    assert present["present"] is True and present["id"] == CA.PLAN_ROW_ID
    with pytest.raises(CA.ConfirmationAnalysisError, match="exactly one"):
        CA.check_stage_plan_row_text("## 10. Open decisions\n\nno rows\n")
    with pytest.raises(CA.ConfirmationAnalysisError, match="exactly one"):
        CA.check_stage_plan_row_text(row_text + "\n" + f"| {CA.PLAN_ROW_ID} | duplicate |\n")
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init")
    _git(repo, "config", "user.email", "test@example.invalid")
    _git(repo, "config", "user.name", "test")
    (repo / "docs" / "r1").mkdir(parents=True)
    (repo / "docs" / "r1" / "PLAN.md").write_text("## 10. Open decisions\n\nno row yet\n")
    _git(repo, "add", "docs/r1/PLAN.md")
    _git(repo, "commit", "-m", "no confirmation row")
    with pytest.raises(CA.ConfirmationAnalysisError, match="exactly one"):
        CA.require_stage_plan_row(repo)
    (repo / "docs" / "r1" / "PLAN.md").write_text(row_text)
    _git(repo, "add", "docs/r1/PLAN.md")
    _git(repo, "commit", "-m", "add confirmation row")
    got = CA.require_stage_plan_row(repo)
    assert got["present"] is True and got["id"] == CA.PLAN_ROW_ID
    # An uncommitted PLAN edit is refused instead of silently trusted.
    (repo / "docs" / "r1" / "PLAN.md").write_text(row_text + "\nuncommitted\n")
    with pytest.raises(CA.ConfirmationAnalysisError, match="differs from committed"):
        CA.require_stage_plan_row(repo)


def test_analysis_rejects_pilot_roster_and_writes_nothing_without_plan_row(tmp_path):
    roster = CR.build_confirmation_roster(112)
    audits = CA._synthetic_audits(roster, effect=0.5, variance=0.02)
    config = {
        "schema": CA.CONFIG_SCHEMA, "bootstrap_seed": 7, "bootstrap_replicates": 20,
        "practical_margin": 0.20,
    }
    pilot = RS.build_roster()
    with pytest.raises(CR.ConfirmationRosterError):
        CA.analyze(audits, pilot, config)
    with pytest.raises(CA.ConfirmationAnalysisError, match="practical_margin"):
        CA.analyze(audits, roster, dict(config, practical_margin=0.10))
    with pytest.raises(CA.ConfirmationAnalysisError, match="metric_bounds"):
        CA.analyze(audits, roster, dict(config, metric_bounds={CR.TASKS[0]: [0, 1]}))
    # CLI refuses without a confirmation PLAN row and creates no output file.
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init")
    _git(repo, "config", "user.email", "test@example.invalid")
    _git(repo, "config", "user.name", "test")
    (repo / "docs" / "r1").mkdir(parents=True)
    (repo / "docs" / "r1" / "PLAN.md").write_text("## 10. Open decisions\n\nno row\n")
    _git(repo, "add", "docs/r1/PLAN.md")
    _git(repo, "commit", "-m", "no row")
    roster_path = tmp_path / "roster.json"
    audits_path = tmp_path / "audits.json"
    config_path = tmp_path / "config.json"
    out = tmp_path / "out.json"
    roster_path.write_text(json.dumps(roster, indent=1, sort_keys=True) + "\n")
    audits_path.write_text(json.dumps(audits, indent=1, sort_keys=True) + "\n")
    config_path.write_text(json.dumps(config, indent=1, sort_keys=True) + "\n")
    assert CA.main(["--audits", str(audits_path), "--roster", str(roster_path),
                    "--config", str(config_path), "--out", str(out),
                    "--repo-root", str(repo)]) == 2
    assert not out.exists()


def test_analysis_known_effect_bootstrap_sensitivity_raw_and_missing_secondary():
    roster = CR.build_confirmation_roster(112)
    plan_text = CA._synthetic_plan_text()
    config = {
        "schema": CA.CONFIG_SCHEMA, "bootstrap_seed": 20261216, "bootstrap_replicates": 50,
        "practical_margin": 0.20,
        "metric_bounds": {task: [0.0, 1.0] for task in CR.TASKS},
        "metric_bounds_source": "test",
    }
    audits = CA._synthetic_audits(roster, effect=0.5, variance=0.02)
    out = CA.run_confirmation_analysis(audits, roster, config, plan_text=plan_text)
    assert out["status"] == "OK" and out["confirmatory_verdict"] == "POSITIVE"
    assert out["primary"]["arms"] == "F_minus_X"
    assert out["primary"]["ci95"][0] > 0
    assert out["primary"]["df"] > 0 and out["primary"]["se"] > 0
    assert len(out["primary"]["tasks"]) == 7
    assert out["primary"]["raw_task_units"]["overall"]["theta"] == pytest.approx(0.5, abs=0.05)
    assert out["bootstrap"]["computed"] is True
    assert out["bootstrap"]["primary_F_minus_X"]["replicates"] == 50
    assert out["bootstrap"]["secondary_F_minus_L"]["computed"] is True
    assert out["sensitivity"]["estimable"] is True
    assert out["sensitivity"]["leave_one_task_out"]["verdict_changing_tasks"] == []
    assert out["sensitivity"]["leave_one_start_out"]["estimable_leaves"] == 112
    assert "influential_losses" in out["sensitivity"]
    assert out["secondary"]["test"]["tested"] is True
    assert out["secondary"]["test"]["holm_adjusted_p"] is not None
    assert out["missingness_bounds_sensitivity"]["computed"] is False

    # Missing L only: primary remains complete, secondary is descriptive/withheld.
    missing_l = copy.deepcopy(audits)
    first = roster["starts"][0]
    missing_l["campaigns"] = [r for r in missing_l["campaigns"]
                              if not (r["campaign_id"] == first["campaign_id"] and r["arm"] == "L")]
    out_l = CA.run_confirmation_analysis(missing_l, roster, config, plan_text=plan_text)
    assert out_l["status"] == "OK_PRIMARY_SECONDARY_MISSING"
    assert out_l["missingness"]["secondary_missing_arms"] == 1
    assert out_l["flags"]["primary_missing"] is False
    assert out_l["flags"]["secondary_missing"] is True
    assert out_l["secondary"]["test"]["tested"] is False
    assert out_l["secondary"]["test"]["descriptive_only"] is True
    assert out_l["bootstrap"]["computed"] is False

    # Missing F with no metric bounds: verdict withheld and no worst/best invented.
    missing_f = copy.deepcopy(audits)
    missing_f["campaigns"] = [r for r in missing_f["campaigns"]
                              if not (r["campaign_id"] == first["campaign_id"] and r["arm"] == "F")]
    no_bounds = dict(config)
    no_bounds.pop("metric_bounds")
    out_f = CA.run_confirmation_analysis(missing_f, roster, no_bounds, plan_text=plan_text)
    assert out_f["status"] == "MISSING_PRIMARY" and out_f["confirmatory_verdict"] == "WITHHELD"
    assert out_f["missingness"]["by_task_arm_cause"][first["task"]]["F"] == {"campaign_absent": 1}
    assert out_f["missingness_bounds_sensitivity"]["computed"] is False


def test_analysis_adverse_and_degenerate_and_synthetic_cli(capsys):
    roster = CR.build_confirmation_roster(112)
    plan_text = CA._synthetic_plan_text()
    config = {
        "schema": CA.CONFIG_SCHEMA, "bootstrap_seed": 11, "bootstrap_replicates": 20,
        "practical_margin": 0.20,
    }
    adverse = CA._synthetic_audits(roster, effect=-0.5, variance=0.02)
    out = CA.run_confirmation_analysis(adverse, roster, config, plan_text=plan_text)
    assert out["status"] == "OK" and out["confirmatory_verdict"] == "ADVERSE"
    assert out["primary"]["ci95"][1] < 0
    deg = CA._synthetic_audits(
        roster, effect=0.5, variance=0.02,
        task_override={"tabular_mlp": {"constant_pair": True, "X": 0.0, "pair_effect": 0.5}})
    out_deg = CA.run_confirmation_analysis(deg, roster, config, plan_text=plan_text)
    assert out_deg["status"] == "DEGENERATE_PRIMARY"
    assert out_deg["confirmatory_verdict"] == "WITHHELD"
    assert "tabular_mlp" in out_deg["flags"]["degenerate_tasks"]
    assert out_deg["primary"]["ci95"] is None
    assert CA.main(["--synthetic-check"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["pass"] is True
    assert set(payload["cases"]) == {"known_effect", "no_effect", "one_arm_missing",
                                     "one_task_degenerate"}
