"""local/20261217-53 advice for the §4A confirmation audit runner (tier 2).

Findings 1, 3, 4 and 5 of the v9 stop-behaviour attack: durable uncertain-end
charge, a foreign seed is not a worker training failure, the fit count agrees
when the pre-fit state write fails, and a CPU-limit stop keeps its class and
charge when the state write fails once.  A state write that fails twice keeps
the existing audit state file.  Synthetic fits and test seeds only.
"""
from __future__ import annotations

import json
import time

import pytest

from r1.c3 import a4_audit_runner as AR
from r1.c3.d3 import audit as G6
from r1.tests import test_a4_pilot_batch as PT

AT = 4  # the fault comes with this fit; the plan has 30


def _audit(tmp_path, runner=None, **kwargs):
    return PT._run_audit(PT._synthetic_plan(tmp_path), tmp_path / "audit",
                         sigma_by_task={"digits_mlp": 0.5},
                         runner=runner or PT._fake_audit_runner([]), **kwargs)


def _state(tmp_path):
    return json.loads((tmp_path / "audit" / "audit_fits_state.json").read_text())


def _in_fit(monkeypatch, tmp_path, inside):
    """Enter ``inside()`` (patches in the audit process) when fit AT starts."""
    real = AR._run_fit_in_group
    seen = {"n": 0}

    def run(fn, args, kwargs, limit, threads=None):
        seen["n"] += 1
        if seen["n"] != AT:
            return real(fn, args, kwargs, limit, threads)
        with pytest.MonkeyPatch.context() as patch:
            inside(patch)
            return real(fn, args, kwargs, limit, threads)

    monkeypatch.setattr(AR, "_run_fit_in_group", run)
    return seen


def test_state_write_fault_on_an_uncertain_fit_keeps_the_all_remaining_charge(tmp_path, monkeypatch):
    def fault(patch):
        patch.setattr(AR, "GROUP_END_WAIT_S", 0.2)
        patch.setattr(AR, "_group_alive", lambda _pid: True)

    _in_fit(monkeypatch, tmp_path, fault)
    real = AR._write_fit_state
    seen = {"n": 0}

    def write(out, **kwargs):
        seen["n"] += 1
        if seen["n"] == 2 * AT + 1:  # the post-fit write after an uncertain end
            raise OSError("planted uncertain state write")
        real(out, **kwargs)

    monkeypatch.setattr(AR, "_write_fit_state", write)
    records = _audit(tmp_path, audit_fits_limit=60)
    state = _state(tmp_path)
    assert records["audit_fits"]["used"] == AT
    # The fit may still run; the durable state must carry all remaining CPU so no repeat is admitted.
    assert state["charged_cpu_seconds"] == pytest.approx(
        records["audit_cpu"]["used_child_cpu_seconds"], abs=1e-6)
    assert state["charged_cpu_seconds"] == pytest.approx(
        records["audit_cpu"]["limit_hours"] * 3600.0)
    with pytest.raises((AR.AuditRunError, AR.AuditBudgetStop)):
        AR.check_audit_admission(
            PT._synthetic_plan(tmp_path), audit_fits_limit=60,
            audit_fits_started=state["fits_started"], audit_cpu_hours_limit=4.3,
            audit_cpu_seconds_used=state["charged_cpu_seconds"],
            repeat_cpu_seconds_bound=240.0)


def test_uncertain_fit_state_write_that_fails_twice_keeps_the_state_file(tmp_path, monkeypatch):
    def fault(patch):
        patch.setattr(AR, "GROUP_END_WAIT_S", 0.2)
        patch.setattr(AR, "_group_alive", lambda _pid: True)

    _in_fit(monkeypatch, tmp_path, fault)
    real = AR._write_fit_state
    seen = {"n": 0}

    def write(out, **kwargs):
        seen["n"] += 1
        if seen["n"] >= 2 * AT + 1:  # the post-fit write after an uncertain end, and its retry
            raise OSError("planted persistent uncertain state write")
        real(out, **kwargs)

    monkeypatch.setattr(AR, "_write_fit_state", write)
    records = _audit(tmp_path, audit_fits_limit=60)
    assert records["status"] == "INCOMPLETE" and records["halted"] == "AuditError"
    state_path = tmp_path / "audit" / "audit_fits_state.json"
    assert state_path.is_file()  # the record of the audit is never removed
    state = json.loads(state_path.read_text())
    assert state["fits_started"] == AT
    assert state["charged_cpu_seconds"] >= AR.AUDIT_FIT_BOUND_CPU_S


def test_failed_worker_row_for_a_foreign_seed_is_not_a_worker_failure(monkeypatch, tmp_path):
    import r1.c3.audit as base

    def run_config(node, files, seeds, tmp, stop_on_failure=False, journal=None,
                   journal_identity=None, *, preserve_node_outputs=False, stop_on_invalid=False,
                   continue_on_divergence=False, prepare_cache=None):
        return [{"seed": int(seeds[0]) + 1, "success": False, "failure": "x", "metric": None,
                 "changed_files": False}]

    monkeypatch.setattr(base, "run_config", run_config)
    with pytest.raises(G6.AuditStop) as err:
        G6.harness_runner(tmp_path)("digits_mlp", {}, [5])
    assert not isinstance(err.value, G6.AuditFitFailed)


def test_state_write_before_a_fit_keeps_state_and_records_consistent(tmp_path, monkeypatch):
    real = AR._write_fit_state
    seen = {"n": 0}

    def write(out, **kwargs):
        seen["n"] += 1
        if seen["n"] == 2 * AT:  # initial, then before/after each fit; 2*AT is before fit AT
            raise OSError("planted pre-fit state write")
        real(out, **kwargs)

    monkeypatch.setattr(AR, "_write_fit_state", write)
    records = _audit(tmp_path, _slow)
    assert records["status"] == "INCOMPLETE" and records["halted"] == "AuditError"
    # Fit AT never started or was counted; records and durable state agree.
    assert records["audit_fits"]["used"] == AT - 1
    assert _state(tmp_path)["fits_started"] == AT - 1
    assert _state(tmp_path)["charged_cpu_seconds"] == pytest.approx(
        records["audit_cpu"]["used_child_cpu_seconds"], abs=1e-6)


def test_state_write_fault_while_charging_a_cpu_limit_keeps_the_budget_stop(tmp_path, monkeypatch):
    monkeypatch.setattr(AR, "AUDIT_FIT_MIN_START_CPU_S", 0.0)
    real = AR._write_fit_state
    seen = {"n": 0}

    def write(out, **kwargs):
        seen["n"] += 1
        if seen["n"] == 3:  # initial, before fit, after limit
            raise OSError("planted limit state write")
        real(out, **kwargs)

    monkeypatch.setattr(AR, "_write_fit_state", write)
    plan = PT._synthetic_plan(tmp_path)
    records = PT._run_audit(plan, tmp_path / "audit", sigma_by_task={"digits_mlp": 0.5},
                            runner=PT._burning_audit_runner(seconds=0.6),
                            audit_cpu_hours_limit=0.2 / 3600.0)
    state = _state(tmp_path)
    assert records["status"] == "BUDGET_STOP" and records["audit_cpu"]["stop"] is True
    assert state["charged_cpu_seconds"] == pytest.approx(
        records["audit_cpu"]["used_child_cpu_seconds"], abs=1e-6)


def _slow(node, files, seeds):
    time.sleep(0.1)
    return PT._fake_audit_runner([])(node, files, seeds)
