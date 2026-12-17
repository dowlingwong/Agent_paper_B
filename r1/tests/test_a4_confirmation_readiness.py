"""§4A confirmation readiness: N as a parameter, three-arm audit, bound result, missing evidence.

Synthetic test roster and scripted models/runner only (local/20261217-56, tier 2).
"""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

import pytest

from r1.c3 import a4_audit_runner as AR
from r1.c3 import a4_confirmation_analysis as CA
from r1.c3 import a4_confirmation_exports as EX
from r1.c3 import a4_confirmation_roster as CR
from r1.c3 import a4_pilot_batch as PB
from r1.c3.d3 import audit as G6
from r1.c3.d3.snapshots import config_sha256
from r1.tests import test_a4_confirmation as CAT
from r1.tests import test_a4_confirmation_exports as EXT
from r1.tests import test_a4_pilot_batch as PT

N_VALUES = (112, 168, 238, 252, 427)
PLAN_TEXT = EXT.PLAN_TEXT


def test_confirmation_n_parameter_roster_analysis_and_planned_fits():
    for n in N_VALUES:
        roster = CR.build_confirmation_roster(n)
        report = CR.check_confirmation_roster(roster)
        assert report["verdict"] == "PASS" and report["n"] == n
        assert roster["starts_per_task"] == n // 7
        assert len(roster["starts"]) == n
        assert sum(len(s["arm_order"]) for s in roster["starts"]) == 3 * n
        audits = CA._synthetic_audits(roster, effect=0.5, variance=0.02)
        plan = CA._synthetic_plan(roster, audits)
        # One shared start audit (10 fits) plus one final audit per arm (10 fits each).
        assert AR.planned_audit_fits(plan) == 40 * n
        config = {
            "schema": CA.CONFIG_SCHEMA, "bootstrap_seed": 3, "bootstrap_replicates": 2,
            "practical_margin": 0.20,
            "metric_bounds": {task: [0.0, 1.0] for task in CA.TASKS},
            "metric_bounds_source": "synthetic readiness",
        }
        kwargs = CA._synthetic_binding(roster, audits)
        out = CA.run_confirmation_analysis(
            audits, roster, config, plan_text=CA._synthetic_plan_text(), **kwargs)
        assert out["n"] == n and out["status"] == "OK"
        assert out["confirmatory_verdict"] == "POSITIVE"
        assert out["primary"]["n_complete_pairs_total"] == n
        assert out["primary"]["arms"] == "F_minus_X" and out["secondary"]["arms"] == "F_minus_L"
    assert "N=112" not in json.dumps(EX.ACCOUNTING_DEFINITIONS)
    assert "N=112" not in json.dumps(EX.SWITCH_DEFINITIONS)


def test_confirmation_exports_follow_roster_n(tmp_path):
    roster = CR.build_confirmation_roster(168)
    start = roster["starts"][0]
    EXT._switch_attempt(tmp_path, roster, start, "F")
    EXT._switch_attempt(tmp_path, roster, start, "X")
    accounting = EX.accounting_summary(roster, [tmp_path / "batch"], plan_text=PLAN_TEXT)
    assert accounting["n"] == 168 and accounting["starts_per_task"] == 24
    assert accounting["totals"]["starts"] == 3 * 168
    assert accounting["totals"]["present"] == 2
    switches = EX.switch_summary(roster, [tmp_path / "batch"], plan_text=PLAN_TEXT)
    ov = switches["overall"]
    assert ov["roster_starts"] == 168 and ov["denominator"] == 1
    assert ov["denominator"] + ov["incomplete_starts"] + ov["unpaired_starts"] == 168


def _three_arm_plan(tmp_path):
    plan = PT._synthetic_plan(tmp_path)
    row = copy.deepcopy(next(r for r in plan["campaigns"] if r["arm"] == "X"))
    ldir = tmp_path / "synthetic" / "L"
    ldir.mkdir(parents=True, exist_ok=True)
    ledger = ldir / "a4_ledger.jsonl"
    shadow = ldir / "shadow.jsonl"
    ledger.write_text('{"arm": "L", "seq": 1}\n')
    shadow.write_text('{"arm": "L", "seq": 1}\n')
    final_l = {"train.py": "X = 4\n"}
    row.update({
        "campaign_dir": str(ldir), "attempt_dir": str(ldir / "attempt-01"),
        "arm": "L", "configs": [
            row["configs"][0],
            {"role": "final", "config_sha256": config_sha256(final_l),
             "seeds": row["audit_seeds"], "config": final_l},
        ],
        "prediction_ledger_sha256": hashlib.sha256(ledger.read_bytes()).hexdigest(),
        "shadow_sha256": hashlib.sha256(shadow.read_bytes()).hexdigest(),
    })
    plan["campaigns"].append(row)
    plan["campaign_count"] = len(plan["campaigns"])
    return plan, final_l


def test_confirmation_three_arm_audit_fault_stops_and_worker_failure_stays_missing(tmp_path):
    plan, final_l = _three_arm_plan(tmp_path)
    assert AR.planned_audit_fits(plan) == 40
    l_digest = config_sha256(final_l)
    calls_path = tmp_path / "calls.jsonl"

    def runner(node, files, seeds):
        with calls_path.open("a") as fh:
            fh.write(json.dumps([node, config_sha256(files), list(seeds)]) + "\n")
        if config_sha256(files) == l_digest:
            raise G6.AuditFitFailed("planted training failure")
        return PT._fake_audit_runner([])(node, files, seeds)

    records = PT._run_audit(plan, tmp_path / "audit-tf", sigma_by_task={"digits_mlp": 0.5}, runner=runner)
    assert records["status"] == "INCOMPLETE" and records["halted"] is None
    by_arm = {row["arm"]: row for row in records["campaigns"]}
    assert by_arm["F"]["status"] == "COMPLETE"
    assert by_arm["X"]["status"] == "COMPLETE"
    assert by_arm["L"]["status"] == "FAILED"
    assert len(records["failures"]) == 1 and records["failures"][0]["arm"] == "L"
    rows = [json.loads(line) for line in calls_path.read_text().splitlines() if line.strip()]
    start_sha = plan["campaigns"][0]["configs"][0]["config_sha256"]
    assert sum(1 for row in rows if row[1] == start_sha) == 10  # one shared start audit

    # Any other fault halts the confirmation audit and charges its fit.
    def fail_monitor(patch):
        patch.setattr(AR, "_group_cpu_seconds", lambda _pid: (_ for _ in ()).throw(OSError("boom")))

    real = AR._run_fit_in_group
    counter = {"n": 0}

    def run_fit(fn, args, kwargs, limit, threads=None):
        counter["n"] += 1
        if counter["n"] == 4:
            with pytest.MonkeyPatch.context() as patch:
                fail_monitor(patch)
                return real(fn, args, kwargs, limit, threads)
        return real(fn, args, kwargs, limit, threads)

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(AR, "_run_fit_in_group", run_fit)
        failed = PT._run_audit(plan, tmp_path / "audit-fault", sigma_by_task={"digits_mlp": 0.5},
                               runner=PT._fake_audit_runner([]))
    assert failed["status"] == "INCOMPLETE" and failed["halted"]
    assert failed["audit_fits"]["used"] == 4
    state = json.loads((tmp_path / "audit-fault" / "audit_fits_state.json").read_text())
    assert state["fits_started"] == 4
    assert AR.AUDIT_FIT_BOUND_CPU_S <= failed["audit_cpu"]["used_child_cpu_seconds"]


def test_confirmation_audit_runner_uses_pins_limits_and_explicit_override(tmp_path):
    plan = PT._synthetic_plan(tmp_path)
    args = PT._audit_args(plan, tmp_path / "unused")
    pins = {
        "limits": {"audit_fits": 45, "audit_cpu_hours": 2.5},
        "audit_worker": args["audit_worker"],
        "audit_data_caches": args["audit_data_caches"],
        "audit_thread_vars": args["audit_thread_vars"],
        "d3": {"route": {"environment": args["route_environment"]},
               "data_cache_root": args["audit_data_caches"]["root"]},
    }
    records = AR.run_audit_plan(
        plan, tmp_path / "audit-pins", sigma_by_task={"digits_mlp": 0.5},
        runner=PT._fake_audit_runner([]), pins=pins)
    assert records["audit_fits"]["limit"] == 45
    assert records["audit_cpu"]["limit_hours"] == 2.5
    over = AR.run_audit_plan(
        plan, tmp_path / "audit-explicit", sigma_by_task={"digits_mlp": 0.5},
        runner=PT._fake_audit_runner([]), pins=pins,
        audit_fits_limit=31, audit_cpu_hours_limit=1.25)
    assert over["audit_fits"]["limit"] == 31
    assert over["audit_cpu"]["limit_hours"] == 1.25


def test_confirmation_bound_receipt_and_missing_primary_withholds(tmp_path, capsys):
    roster = CR.build_confirmation_roster(112)
    audits = CA._synthetic_audits(roster, effect=0.5, variance=0.02)
    config = {
        "schema": CA.CONFIG_SCHEMA, "bootstrap_seed": 17, "bootstrap_replicates": 4,
        "practical_margin": 0.20,
        "metric_bounds": {task: [0.0, 1.0] for task in CA.TASKS},
        "metric_bounds_source": "synthetic receipt",
    }
    folder, kw = CAT._write_bound_files(tmp_path, roster, audits, config, name="receipt-case")
    row_text = (
        "## 10. Open decisions\n\n"
        "### 17 December 2026 — confirmation (author)\n\n"
        "| ID | Decision |\n"
        "|---|---|\n"
        f"| {CA.PLAN_ROW_ID} | Synthetic bound receipt row. |\n"
    )
    repo = CAT._plan_row_repo(tmp_path, row_text)
    out = tmp_path / "result.json"
    receipt = tmp_path / "receipt.json"
    args = CAT._cli_args(folder, kw, out, repo=repo)
    args.extend(["--receipt", str(receipt)])
    assert CA.main(args) == 0
    printed = json.loads(capsys.readouterr().out)
    assert printed["result_sha256"] == hashlib.sha256(out.read_bytes()).hexdigest()
    verified = CA.verify_bound_analysis(out, receipt, root=tmp_path)
    assert verified["result_sha256"] == printed["result_sha256"]
    assert verified["roster_sha256"] == roster["roster_sha256"]

    # Only the bound file is accepted: a changed byte, a copy, a link or a missing receipt is refused.
    keep = out.read_bytes()
    out.write_bytes(keep[:-1] + b" ")
    with pytest.raises(CA.ConfirmationAnalysisError) as ei:
        CA.verify_bound_analysis(out, receipt, root=tmp_path)
    assert ei.value.code == "receipt_invalid"
    out.write_bytes(keep)
    copy_path = tmp_path / "copy-result.json"
    copy_path.write_bytes(keep)
    with pytest.raises(CA.ConfirmationAnalysisError):
        CA.verify_bound_analysis(copy_path, receipt, root=tmp_path)
    link = tmp_path / "link-result.json"
    link.symlink_to(out)
    with pytest.raises(CA.ConfirmationAnalysisError):
        CA.verify_bound_analysis(link, receipt, root=tmp_path)
    with pytest.raises(CA.ConfirmationAnalysisError):
        CA.verify_bound_analysis(out, tmp_path / "missing-receipt.json", root=tmp_path)
    # A second analysis with the same output or receipt makes no overwrite.
    assert CA.main(args) == 2
    assert out.read_bytes() == keep

    # Missing primary evidence gives no confirmatory verdict.
    missing = copy.deepcopy(audits)
    first = roster["starts"][0]
    missing["campaigns"] = [r for r in missing["campaigns"]
                            if not (r["campaign_id"] == first["campaign_id"] and r["arm"] == "F")]
    out_missing = CA.run_confirmation_analysis(
        missing, roster, config, plan_text=CA._synthetic_plan_text(), **kw)
    assert out_missing["status"] == "MISSING_PRIMARY"
    assert out_missing["confirmatory_verdict"] == "WITHHELD"
    assert out_missing["primary"]["descriptive_only"] is True
