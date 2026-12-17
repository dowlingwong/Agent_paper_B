"""Synthetic tests for the §4A confirmation roster and frozen analysis (local/20261216-19)."""
from __future__ import annotations

import copy
import hashlib
import json
import math
import subprocess

import pytest

from r1.c3 import a4_confirmation_analysis as CA
from r1.c3 import a4_confirmation_roster as CR
from r1.c3 import a4_seed_roster as RS
from r1.c3 import a4_variance_summary as VS


def _sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_bound_files(tmp_path, roster, audits, config, name="bound"):
    kwargs, raws = CA._synthetic_bundle(roster, audits)
    folder = tmp_path / name
    folder.mkdir(parents=True, exist_ok=True)
    for key in ("plan", "constants", "pins", "roster"):
        (folder / f"{key}.json").write_bytes(raws[key])
    (folder / "audit_records.json").write_bytes(raws["audits"])
    (folder / "SHA256SUMS").write_text(
        f"{kwargs['audit_records_sha256']}  audit_records.json\n", encoding="utf-8")
    (folder / "config.json").write_text(
        json.dumps(config, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return folder, kwargs


def _cli_args(folder, kwargs, out, repo=None, private=None):
    args = [
        "--audits", str(folder / "audit_records.json"),
        "--audit-sums", str(folder / "SHA256SUMS"),
        "--roster", str(folder / "roster.json"),
        "--config", str(folder / "config.json"),
        "--plan", str(folder / "plan.json"),
        "--plan-sha256", kwargs["plan_sha256"],
        "--constants", str(folder / "constants.json"),
        "--constants-sha256", kwargs["constants_sha256"],
        "--pins", str(folder / "pins.json"),
        "--out", str(out),
    ]
    if repo is not None:
        args.extend(["--repo-root", str(repo)])
    if private is not None:
        args.extend(["--private-errors", str(private)])
    return args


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


def _plan_row_repo(tmp_path, row_text=None):
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init")
    _git(repo, "config", "user.email", "test@example.invalid")
    _git(repo, "config", "user.name", "test")
    (repo / "docs" / "r1").mkdir(parents=True)
    (repo / "docs" / "r1" / "PLAN.md").write_text(row_text or "## 10. Open decisions\n\nno row yet\n")
    _git(repo, "add", "docs/r1/PLAN.md")
    _git(repo, "commit", "-m", "plan state")
    return repo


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
    with pytest.raises(CA.ConfirmationAnalysisError, match="plan_row_exactly_one_required"):
        CA.check_stage_plan_row_text("## 10. Open decisions\n\nno rows\n")
    with pytest.raises(CA.ConfirmationAnalysisError, match="plan_row_exactly_one_required"):
        CA.check_stage_plan_row_text(row_text + "\n" + f"| {CA.PLAN_ROW_ID} | duplicate |\n")
    repo = _plan_row_repo(tmp_path)
    with pytest.raises(CA.ConfirmationAnalysisError, match="plan_row_exactly_one_required"):
        CA.require_stage_plan_row(repo)
    (repo / "docs" / "r1" / "PLAN.md").write_text(row_text)
    _git(repo, "add", "docs/r1/PLAN.md")
    _git(repo, "commit", "-m", "add confirmation row")
    got = CA.require_stage_plan_row(repo)
    assert got["present"] is True and got["id"] == CA.PLAN_ROW_ID
    # An uncommitted PLAN edit is refused instead of silently trusted.
    (repo / "docs" / "r1" / "PLAN.md").write_text(row_text + "\nuncommitted\n")
    with pytest.raises(CA.ConfirmationAnalysisError, match="plan_differs_from_committed_head"):
        CA.require_stage_plan_row(repo)


def test_analysis_rejects_pilot_roster_and_writes_nothing_without_plan_row(tmp_path):
    roster = CR.build_confirmation_roster(112)
    audits = CA._synthetic_audits(roster, effect=0.5, variance=0.02)
    kwargs = CA._synthetic_binding(roster, audits)
    config = {
        "schema": CA.CONFIG_SCHEMA, "bootstrap_seed": 7, "bootstrap_replicates": 20,
        "practical_margin": 0.20,
    }
    pilot = RS.build_roster()
    with pytest.raises(CR.ConfirmationRosterError):
        CA.analyze(audits, pilot, config, **kwargs)
    with pytest.raises(CA.ConfirmationAnalysisError, match="practical_margin"):
        CA.analyze(audits, roster, dict(config, practical_margin=0.10), **kwargs)
    with pytest.raises(CA.ConfirmationAnalysisError, match="metric_bounds"):
        CA.analyze(audits, roster, dict(config, metric_bounds={CR.TASKS[0]: [0, 1]}), **kwargs)
    # CLI refuses without a confirmation PLAN row and creates no output file.
    repo = _plan_row_repo(tmp_path, "## 10. Open decisions\n\nno row\n")
    folder, kw = _write_bound_files(tmp_path, roster,
                                    CA._synthetic_audits(roster, effect=0.5, variance=0.02),
                                    config, name="no-plan-row")
    out = tmp_path / "out.json"
    private = tmp_path / "out.private.jsonl"
    assert CA.main(_cli_args(folder, kw, out, repo=repo, private=private)) == 2
    assert not out.exists()
    assert private.is_file() and "exactly one" in private.read_text()


def test_card33_analysis_hand_checked_standard_error_bounds_and_raw_units():
    """Every corrected number is checked against an independent hand calculation."""
    tasks = list(CR.TASKS)
    # Small hand roster: 7 tasks, 3 starts each; no validator or program formula used.
    starts = []
    valid = {}
    y_diffs = (1.0, 2.0, 3.0)
    raw_diffs = (0.5, 1.0, 1.5)
    for ti, task in enumerate(tasks):
        for j in range(3):
            seed = 7000 + ti * 10 + j
            starts.append({
                "order": len(starts), "task": task, "start_seed": seed,
                "campaign_id": f"{task}__s{seed}", "arm_order": ["F", "X", "L"],
                "audit_seeds": [seed * 10 + k for k in range(10)],
            })
            key = (task, seed)
            valid[(*key, "F")] = {"Y": y_diffs[j], "y_raw": raw_diffs[j]}
            valid[(*key, "X")] = {"Y": 0.0, "y_raw": 0.0}
    small = {"starts": starts, "starts_per_task": 3, "n": len(starts),
             "tasks": tasks, "arms": ["F", "X", "L"]}

    rows = CA._task_rows(small, valid, "F", "X", "Y")
    assert len(rows) == 7
    for row in rows:
        assert row["n"] == 3
        assert row["mean"] == pytest.approx(2.0)
        assert row["sample_variance"] == pytest.approx(1.0)
        # Hand value: sample variance 1.0, n=3, standard error sqrt(1/3).
        assert row["standard_error"] == pytest.approx(math.sqrt(1.0 / 3.0), abs=1e-7)

    report = CA._contrast_report(small, valid, "F", "X")
    assert set(report["raw_task_units"]) == {"per_task"}
    assert "overall" not in report["raw_task_units"]
    assert "decision" not in report["raw_task_units"]
    for row in report["tasks"]:
        assert row["mean_difference"] == pytest.approx(2.0)
        assert row["sample_variance"] == pytest.approx(1.0)
        assert row["standard_error"] == pytest.approx(math.sqrt(1.0 / 3.0), abs=1e-7)
    for row in report["raw_task_units"]["per_task"]:
        assert row["mean_difference_raw"] == pytest.approx(1.0)
        assert row["sample_variance_raw"] == pytest.approx(0.25)
        assert row["standard_error_raw"] == pytest.approx(math.sqrt(0.25 / 3.0), abs=1e-7)

    # Metric-bounds sensitivity: 7 tasks, two starts per task, one observed pair and
    # one missing pair each.  Bounds [0, 1] (span 1) give +-1 for the missing pair.
    b_starts = []
    b_valid = {}
    observed = (0.5, -0.25, 1.0, 0.0, 0.5, -0.5, 0.25)
    sigmas = (1.0, 2.0, 1.0, 2.0, 1.0, 2.0, 1.0)
    for ti, task in enumerate(tasks):
        for j in range(2):
            seed = 8000 + ti * 10 + j
            b_starts.append({
                "order": len(b_starts), "task": task, "start_seed": seed,
                "campaign_id": f"{task}__s{seed}", "arm_order": ["F", "X", "L"],
                "audit_seeds": [seed * 10 + k for k in range(10)],
            })
            if j == 0:
                b_valid[(task, seed, "F")] = {"Y": observed[ti], "y_raw": observed[ti]}
                b_valid[(task, seed, "X")] = {"Y": 0.0, "y_raw": 0.0}
            else:
                # Only X is observed: this primary pair is missing.
                b_valid[(task, seed, "X")] = {"Y": 0.0, "y_raw": 0.0}
    b_roster = {"starts": b_starts, "starts_per_task": 2, "n": len(b_starts),
                "tasks": tasks, "arms": ["F", "X", "L"]}
    sigma = {task: sigmas[i] for i, task in enumerate(tasks)}
    config = {"metric_bounds": {task: [0.0, 1.0] for task in tasks},
              "metric_bounds_source": "hand check"}
    got = CA._metric_bounds_sensitivity(b_roster, b_valid, config, sigma)
    hand_worst_raw = sum((v - 1.0) / 2.0 for v in observed) / 7.0
    hand_best_raw = sum((v + 1.0) / 2.0 for v in observed) / 7.0
    hand_worst_norm = sum(((v - 1.0) / 2.0) / sigmas[i]
                          for i, v in enumerate(observed)) / 7.0
    hand_best_norm = sum(((v + 1.0) / 2.0) / sigmas[i]
                         for i, v in enumerate(observed)) / 7.0
    assert hand_worst_raw == pytest.approx(-2.75 / 7.0)
    assert hand_best_raw == pytest.approx(4.25 / 7.0)
    assert got["computed"] is True
    assert got["theta_worst_raw"] == pytest.approx(hand_worst_raw, abs=1e-7)
    assert got["theta_best_raw"] == pytest.approx(hand_best_raw, abs=1e-7)
    assert got["theta_worst_normalized"] == pytest.approx(hand_worst_norm, abs=1e-7)
    assert got["theta_best_normalized"] == pytest.approx(hand_best_norm, abs=1e-7)
    # Each task's missing-pair bound uses +-span once (factor 1), checked by hand.
    for i, task_row in enumerate(got["by_task"]):
        assert task_row["worst_raw_task_mean"] == pytest.approx(
            (observed[i] - 1.0) / 2.0, abs=1e-7)
        assert task_row["best_raw_task_mean"] == pytest.approx(
            (observed[i] + 1.0) / 2.0, abs=1e-7)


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
    kwargs = CA._synthetic_binding(roster, audits)
    out = CA.run_confirmation_analysis(audits, roster, config, plan_text=plan_text, **kwargs)
    assert out["status"] == "OK" and out["confirmatory_verdict"] == "POSITIVE"
    assert out["primary"]["arms"] == "F_minus_X"
    assert out["primary"]["ci95"][0] > 0
    assert out["primary"]["df"] > 0 and out["primary"]["se"] > 0
    assert len(out["primary"]["tasks"]) == 7
    assert "overall" not in out["primary"]["raw_task_units"]
    assert "decision" not in out["primary"]["raw_task_units"]
    assert len(out["primary"]["raw_task_units"]["per_task"]) == 7
    assert out["primary"]["raw_task_units"]["per_task"][0]["task"] == out["primary"]["tasks"][0]["task"]
    for row in out["primary"]["tasks"]:
        if row["standard_error"] is not None and row["sample_variance"] is not None \
                and row["n_complete_pairs"] >= 2:
            assert row["standard_error"] == pytest.approx(
                math.sqrt(row["sample_variance"] / row["n_complete_pairs"]), abs=1e-6)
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
    out_l = CA.run_confirmation_analysis(missing_l, roster, config,
                                         plan_text=plan_text, **kwargs)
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
    out_f = CA.run_confirmation_analysis(missing_f, roster, no_bounds,
                                         plan_text=plan_text, **kwargs)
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
    kwargs = CA._synthetic_binding(roster, adverse)
    out = CA.run_confirmation_analysis(adverse, roster, config, plan_text=plan_text, **kwargs)
    assert out["status"] == "OK" and out["confirmatory_verdict"] == "ADVERSE"
    assert out["primary"]["ci95"][1] < 0
    deg = CA._synthetic_audits(
        roster, effect=0.5, variance=0.02,
        task_override={"tabular_mlp": {"constant_pair": True, "X": 0.0, "pair_effect": 0.5}})
    deg_kwargs = CA._synthetic_binding(roster, deg)
    out_deg = CA.run_confirmation_analysis(deg, roster, config,
                                           plan_text=plan_text, **deg_kwargs)
    assert out_deg["status"] == "DEGENERATE_PRIMARY"
    assert out_deg["confirmatory_verdict"] == "WITHHELD"
    assert "tabular_mlp" in out_deg["flags"]["degenerate_tasks"]
    assert out_deg["primary"]["ci95"] is None
    assert CA.main(["--synthetic-check"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["pass"] is True
    assert set(payload["cases"]) == {"known_effect", "no_effect", "one_arm_missing",
                                     "one_task_degenerate"}


def _base_case(tmp_path):
    roster = CR.build_confirmation_roster(112)
    audits = CA._synthetic_audits(roster, effect=0.5, variance=0.02)
    kwargs = CA._synthetic_binding(roster, audits)
    config = {
        "schema": CA.CONFIG_SCHEMA, "bootstrap_seed": 13, "bootstrap_replicates": 20,
        "practical_margin": 0.20,
        "metric_bounds": {task: [0.0, 1.0] for task in CR.TASKS},
        "metric_bounds_source": "test",
    }
    return roster, audits, kwargs, config


def test_card27_confirmation_bound_inputs_cli_and_private_codes(tmp_path, capsys):
    roster, audits, kwargs, config = _base_case(tmp_path)
    plan_text = CA._synthetic_plan_text()

    # The function requires every bound input and refuses with fixed public codes.
    with pytest.raises(CA.ConfirmationAnalysisError) as ei:
        CA.run_confirmation_analysis(audits, roster, config, plan_text=plan_text)
    assert ei.value.code == "plan_required" and str(ei.value) == "plan_required"
    for field, bad, code in (
            ("audit_sums", None, "audit_sums_required"),
            ("audit_sums", {"audit_records.json": "0" * 64}, "audit_sums_mismatch"),
            ("audit_sums", {"audit_records.json": kwargs["audit_records_sha256"],
                            "../escape": "a" * 64}, "audit_sums_invalid"),
            ("plan_sha256", "0" * 64, "plan_digest_mismatch"),
            ("constants_pin_mismatch", None, "constants_pin_mismatch"),
            ("pins", None, "pins_required"),
            ("constants_sha256", "not-a-digest", "constants_digest_invalid")):
        probe = dict(kwargs)
        if field == "constants_pin_mismatch":
            probe["pins"] = {"d3": {"constants": {"sha256": "0" * 64}}}
        else:
            probe[field] = bad
        with pytest.raises(CA.ConfirmationAnalysisError) as ei:
            CA.run_confirmation_analysis(audits, roster, config,
                                         plan_text=plan_text, **probe)
        assert ei.value.code == code
    # A changed plan digest in the records is refused.
    bad_records = copy.deepcopy(audits)
    bad_records["plan_sha256"] = "0" * 64
    with pytest.raises(CA.ConfirmationAnalysisError) as ei:
        CA.run_confirmation_analysis(bad_records, roster, config,
                                     plan_text=plan_text, **kwargs)
    assert ei.value.code == "plan_digest_mismatch"

    # CLI success path on a committed PLAN row with bound files.
    row_text = (
        "## 10. Open decisions\n\n"
        "### 16 December 2026 — confirmation (author)\n\n"
        "| ID | Decision |\n"
        "|---|---|\n"
        f"| {CA.PLAN_ROW_ID} | Synthetic bound check row. |\n"
    )
    repo = _plan_row_repo(tmp_path, row_text)
    folder, kw = _write_bound_files(tmp_path, roster,
                                    CA._synthetic_audits(roster, effect=0.5, variance=0.02),
                                    config, name="cli-ok")
    out = tmp_path / "result.json"
    assert CA.main(_cli_args(folder, kw, out, repo=repo)) == 0
    printed = json.loads(capsys.readouterr().out)
    assert printed["status"] == "OK" and printed["confirmatory_verdict"] == "POSITIVE"
    assert out.is_file()

    # CLI refusals print fixed codes and keep detail in the private file.
    tampered_constants = folder / "constants.json"
    tampered_constants.write_text(tampered_constants.read_text() + " ", encoding="utf-8")
    out_bad = tmp_path / "bad-result.json"
    private = tmp_path / "bad.private.jsonl"
    assert CA.main(_cli_args(folder, kw, out_bad, repo=repo, private=private)) == 2
    assert capsys.readouterr().out.strip() == "STOP: constants_digest_mismatch"
    assert not out_bad.exists() and private.is_file()
    assert "constants file digest differs" in private.read_text()

    # Restore constants, tamper the audit records without updating SHA256SUMS.
    folder2, kw2 = _write_bound_files(tmp_path, roster,
                                      CA._synthetic_audits(roster, effect=0.5, variance=0.02),
                                      config, name="cli-bad-sums")
    audit_path = folder2 / "audit_records.json"
    audit_path.write_bytes(audit_path.read_bytes() + b" ")
    out_bad2 = tmp_path / "bad-sums.json"
    private2 = tmp_path / "bad-sums.private.jsonl"
    assert CA.main(_cli_args(folder2, kw2, out_bad2, repo=repo, private=private2)) == 2
    assert capsys.readouterr().out.strip() == "STOP: audit_sums_mismatch"
    assert not out_bad2.exists()

    # A divergent audit delta is refused with a fixed code and private detail.
    folder3, kw3 = _write_bound_files(tmp_path, roster,
                                      CA._synthetic_audits(roster, effect=0.5, variance=0.02),
                                      config, name="cli-divergent")
    mut = copy.deepcopy(json.loads((folder3 / "audit_records.json").read_text()))
    mut["campaigns"][0]["runs"][0]["delta"] += 1.0
    raw = CA._raw_json(mut)
    (folder3 / "audit_records.json").write_bytes(raw)
    (folder3 / "SHA256SUMS").write_text(
        f"{hashlib.sha256(raw).hexdigest()}  audit_records.json\n", encoding="utf-8")
    out_bad3 = tmp_path / "bad-divergent.json"
    private3 = tmp_path / "bad-divergent.private.jsonl"
    assert CA.main(_cli_args(folder3, kw3, out_bad3, repo=repo, private=private3)) == 2
    assert capsys.readouterr().out.strip() == "STOP: divergent_audit"
    assert not out_bad3.exists() and private3.is_file()
    assert "run delta differs" in private3.read_text()


def test_card27_confirmation_planted_cases_all_arms_and_pilot_refused(tmp_path):
    roster, audits, kwargs, config = _base_case(tmp_path)
    plan_text = CA._synthetic_plan_text()
    first = roster["starts"][0]
    task = first["task"]
    seed = int(first["start_seed"])

    def find(doc, arm):
        return next(r for r in doc["campaigns"]
                    if r["node"] == task and r["start_seed"] == seed and r["arm"] == arm)

    for arm in ("F", "X", "L"):
        expected_status = "OK_PRIMARY_SECONDARY_MISSING" if arm == "L" else "MISSING_PRIMARY"

        # 1. Substituted final digest.
        sub = copy.deepcopy(audits)
        find(sub, arm)["final_config_sha256"] = "e" * 64
        out = CA.run_confirmation_analysis(sub, roster, config,
                                           plan_text=plan_text, **kwargs)
        assert out["status"] == expected_status
        assert out["missingness"]["by_task_arm_cause"][task][arm] == {
            "final_config_plan_mismatch": 1}

        # 2. Sigma and Y consistently rescaled.
        res = copy.deepcopy(audits)
        victim = find(res, arm)
        victim["sigma_node"] = 2.0
        victim["Y"] = victim["Y"] / 2.0
        out = CA.run_confirmation_analysis(res, roster, config,
                                           plan_text=plan_text, **kwargs)
        assert out["status"] == expected_status
        assert out["missingness"]["by_task_arm_cause"][task][arm] == {
            "sigma_constant_mismatch": 1}

        # 3. Finite delta that does not follow from the two metrics.
        bad = copy.deepcopy(audits)
        find(bad, arm)["runs"][0]["delta"] += 1.0
        with pytest.raises(CA.ConfirmationAnalysisError) as ei:
            CA.run_confirmation_analysis(bad, roster, config,
                                         plan_text=plan_text, **kwargs)
        assert ei.value.code == "divergent_audit" and str(ei.value) == "divergent_audit"

        # 4. Absent final metric.
        miss = copy.deepcopy(audits)
        find(miss, arm)["runs"][0]["final"].pop("metric")
        out = CA.run_confirmation_analysis(miss, roster, config,
                                           plan_text=plan_text, **kwargs)
        assert out["status"] == expected_status
        assert out["missingness"]["by_task_arm_cause"][task][arm] == {
            "missing_final_metric": 1}

        # 5. Different start measurement: all valid arms of the start are refused.
        diff = copy.deepcopy(audits)
        for run in find(diff, arm)["runs"]:
            run["start"]["metric"] += 10.0
            run["final"]["metric"] += 10.0
        out = CA.run_confirmation_analysis(diff, roster, config,
                                           plan_text=plan_text, **kwargs)
        assert out["status"] == "MISSING_PRIMARY"
        for other in ("F", "X", "L"):
            assert out["missingness"]["by_task_arm_cause"][task][other] == {
                "start_measurement_mismatch": 1}

    # A pilot audit offered as confirmation is refused, and malformed identities
    # never reach public exception text or stored missingness codes.
    pilot = RS.build_roster()
    pilot_audits = CA._synthetic_audits(pilot, effect=0.5, variance=0.02)
    pilot_kwargs = CA._synthetic_binding(pilot, pilot_audits)
    with pytest.raises(CA.ConfirmationAnalysisError) as ei:
        CA.run_confirmation_analysis(pilot_audits, roster, config,
                                     plan_text=plan_text, **pilot_kwargs)
    assert ei.value.code in ("plan_outside_roster", "audit_start_not_in_roster")

    sentinel = "947261853"
    malformed = copy.deepcopy(audits)
    find(malformed, "F")["arm"] = f"BAD_{sentinel}"
    with pytest.raises(CA.ConfirmationAnalysisError) as ei:
        CA.run_confirmation_analysis(malformed, roster, config,
                                     plan_text=plan_text, **kwargs)
    assert ei.value.code == "audit_campaign_identity_invalid"
    assert sentinel not in str(ei.value)

    noisy = copy.deepcopy(audits)
    victim = find(noisy, "L")
    victim["status"] = f"WEIRD_STATUS_{sentinel}"
    victim["error"] = f"ValueError{sentinel}: {sentinel}"
    out = CA.run_confirmation_analysis(noisy, roster, config,
                                       plan_text=plan_text, **kwargs)
    assert sentinel not in CA._canonical(out).decode()
    codes = set()
    for arms in out["missingness"]["by_task_arm_cause"].values():
        for causes in arms.values():
            codes.update(causes)
    assert codes and codes <= VS.MISSINGNESS_CODES
    assert out["missingness"]["by_task_arm_cause"][task]["L"] == {"other": 1}
