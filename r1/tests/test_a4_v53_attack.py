"""local/20261217-53: independent attack on the §4A audit stop behaviour (tier 2).

Each test plants one fault between admission of a fit and the next admission, counts
admissions after it, and checks the charge and the records.  Synthetic fits and test
seeds only; no runner source is changed.
"""
from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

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


def _raise(exc):
    def fail(*_a, **_k):
        raise exc
    return fail


def _slow(node, files, seeds):
    time.sleep(0.1)
    return PT._fake_audit_runner([])(node, files, seeds)


def _nth(runner, path, change):
    """``change`` replaces the AT-th call of the worker."""
    def run(node, files, seeds):
        with path.open("a") as fh:
            fh.write("x")
        if path.stat().st_size == AT:
            return change(node, files, seeds)
        return runner(node, files, seeds)
    return run


def test_guard_fork_fault_stops_and_charges_the_fit(tmp_path, monkeypatch):
    real_fork = os.fork
    calls = {"n": 0}

    def fork():
        calls["n"] += 1
        if calls["n"] == 2 * AT:  # fit fork odd, guard fork even
            raise OSError("planted guard fork")
        return real_fork()

    monkeypatch.setattr(AR.os, "fork", fork)
    records = _audit(tmp_path, _slow)
    assert calls["n"] == 2 * AT
    assert records["status"] == "INCOMPLETE" and records["halted"] == "AuditRunError"
    assert records["audit_fits"]["used"] == AT == _state(tmp_path)["fits_started"]
    assert records["audit_cpu"]["used_child_cpu_seconds"] >= AR.AUDIT_FIT_BOUND_CPU_S
    assert len(records["failures"]) == 1
    assert (tmp_path / "audit" / "private_errors.jsonl").is_file()


def test_guard_handshake_fault_stops_and_charges_the_fit(tmp_path, monkeypatch):
    real_select = AR.select.select
    calls = {"n": 0}

    def select(*args, **kwargs):
        calls["n"] += 1
        if calls["n"] == 2 * AT:  # fit handshake odd, guard handshake even
            raise OSError("planted guard handshake")
        return real_select(*args, **kwargs)

    monkeypatch.setattr(AR.select, "select", select)
    records = _audit(tmp_path, _slow)
    assert calls["n"] == 2 * AT
    assert records["status"] == "INCOMPLETE" and records["halted"] == "AuditRunError"
    assert records["audit_fits"]["used"] == AT == _state(tmp_path)["fits_started"]
    assert records["audit_cpu"]["used_child_cpu_seconds"] >= AR.AUDIT_FIT_BOUND_CPU_S


def test_reap_fault_stops_and_charges_the_remaining_allowance(tmp_path, monkeypatch):
    def fault(patch):
        patch.setattr(AR, "GROUP_END_WAIT_S", 0.1)
        patch.setattr(AR.os, "wait4", _raise(OSError("planted wait4")))

    seen = _in_fit(monkeypatch, tmp_path, fault)
    records = _audit(tmp_path, _slow)
    assert seen["n"] == AT
    assert records["status"] == "INCOMPLETE" and records["halted"] == "AuditRunError"
    assert records["audit_fits"]["used"] == AT == _state(tmp_path)["fits_started"]
    assert records["audit_cpu"]["used_child_cpu_seconds"] == pytest.approx(
        records["audit_cpu"]["limit_hours"] * 3600.0)
    assert _state(tmp_path)["charged_cpu_seconds"] == records["audit_cpu"]["used_child_cpu_seconds"]


def test_group_state_fault_stops_and_charges_the_remaining_allowance(tmp_path, monkeypatch):
    def fault(patch):
        real = AR._group_alive
        me = os.getpid()

        def alive(pid):
            if os.getpid() == me:
                raise AR.AuditRunError("planted group check")
            return real(pid)

        patch.setattr(AR, "_group_alive", alive)

    _in_fit(monkeypatch, tmp_path, fault)
    records = _audit(tmp_path, _slow)
    assert records["status"] == "INCOMPLETE" and records["halted"] == "AuditRunError"
    assert records["audit_fits"]["used"] == AT == _state(tmp_path)["fits_started"]
    assert records["audit_cpu"]["used_child_cpu_seconds"] == pytest.approx(
        records["audit_cpu"]["limit_hours"] * 3600.0)


def test_receipt_write_fault_stops_and_charges_the_fit(tmp_path, monkeypatch):
    receipts = tmp_path / "audit" / AR.RUN_RECEIPTS

    def fault(patch):
        real_open = os.open

        def open_(path, *args, **kwargs):
            if Path(path) == receipts:
                raise OSError("planted receipt write")
            return real_open(path, *args, **kwargs)

        patch.setattr(AR.os, "open", open_)

    _in_fit(monkeypatch, tmp_path, fault)
    records = _audit(tmp_path, _slow)
    assert records["status"] == "INCOMPLETE" and records["halted"] == "AuditError"
    assert records["audit_fits"]["used"] == AT == _state(tmp_path)["fits_started"]
    assert records["audit_cpu"]["used_child_cpu_seconds"] > 0
    assert _state(tmp_path)["charged_cpu_seconds"] == records["audit_cpu"]["used_child_cpu_seconds"]
    assert len(receipts.read_text().splitlines()) == AT - 1


def test_cache_write_fault_stops_and_charges_the_fit(tmp_path, monkeypatch):
    def fault(patch):
        patch.setattr(G6.Cache, "put", _raise(OSError("planted cache write")))

    _in_fit(monkeypatch, tmp_path, fault)
    records = _audit(tmp_path, _slow)
    assert records["status"] == "INCOMPLETE" and records["halted"] == "AuditError"
    assert records["audit_fits"]["used"] == AT == _state(tmp_path)["fits_started"]
    assert records["audit_cpu"]["used_child_cpu_seconds"] > 0
    assert _state(tmp_path)["charged_cpu_seconds"] == records["audit_cpu"]["used_child_cpu_seconds"]
    assert len((tmp_path / "audit" / AR.RUN_RECEIPTS).read_text().splitlines()) == AT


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
    assert records["audit_fits"]["used"] == AT
    # No fit AT started; the durable state must agree with the consumed fit count.
    assert _state(tmp_path)["fits_started"] == records["audit_fits"]["used"]


def test_private_error_fault_on_a_training_failure_keeps_raw_records(tmp_path, monkeypatch):
    def failed(node, files, seeds):
        raise G6.AuditFitFailed(f"{node}: audit run failed at seed {seeds[0]}")

    calls = tmp_path / "calls"
    runner = _nth(PT._fake_audit_runner([]), calls, failed)
    monkeypatch.setattr(AR, "_private_error", _raise(OSError("planted private error")))
    with pytest.raises(OSError):
        _audit(tmp_path, runner)
    assert calls.stat().st_size == AT == _state(tmp_path)["fits_started"]
    assert (tmp_path / "audit" / AR.RUN_RECEIPTS).is_file()
    assert (tmp_path / "audit" / "cache.jsonl").is_file()
    assert not (tmp_path / "audit" / "audit_records.json").exists()


def test_training_failure_on_the_released_runner_stays_a_missing_audit(monkeypatch, tmp_path):
    import r1.c3.audit as base

    def run_config(node, files, seeds, tmp, stop_on_failure=False, journal=None,
                   journal_identity=None, *, preserve_node_outputs=False, stop_on_invalid=False,
                   continue_on_divergence=False, prepare_cache=None):
        # the released run_config ends a failed seed with stop_on_invalid=True
        if stop_on_invalid:
            raise RuntimeError(f"STOP: invalid B1 audit result at seed {seeds[0]}")
        return [{"seed": int(seeds[0]), "success": False, "failure": "x", "metric": None,
                 "changed_files": False}]

    monkeypatch.setattr(base, "run_config", run_config)
    with pytest.raises(G6.AuditFitFailed):
        G6.harness_runner(tmp_path)("digits_mlp", {}, [5])


def test_failed_worker_row_with_changed_files_is_not_a_training_failure(monkeypatch, tmp_path):
    import r1.c3.audit as base

    def run_config(node, files, seeds, tmp, stop_on_failure=False, journal=None,
                   journal_identity=None, *, preserve_node_outputs=False, stop_on_invalid=False,
                   continue_on_divergence=False, prepare_cache=None):
        return [{"seed": int(seeds[0]), "success": False, "failure": "x", "metric": None,
                 "changed_files": True}]

    monkeypatch.setattr(base, "run_config", run_config)
    with pytest.raises(G6.AuditStop) as err:
        G6.harness_runner(tmp_path)("digits_mlp", {}, [5])
    assert not isinstance(err.value, G6.AuditFitFailed)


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


def test_result_file_stays_out_of_the_default_temporary_directory(tmp_path):
    other = tmp_path / "tmp"
    other.mkdir()
    script = """
import os, sys, time
from pathlib import Path
from r1.c3 import a4_audit_runner as AR
from r1.tests import test_a4_pilot_batch as PT
root = Path(sys.argv[1])
real = AR.pickle.dump
def dump(*a, **k):
    real(*a, **k); a[1].flush(); (root / "written").write_text("x"); time.sleep(60)
AR.pickle.dump = dump
PT._run_audit(PT._synthetic_plan(root), root / "audit", sigma_by_task={"digits_mlp": 0.5},
              runner=PT._fake_audit_runner([]))
"""
    proc = subprocess.Popen([sys.executable, "-B", "-c", script, str(tmp_path)],
                            env={**os.environ, "TMPDIR": str(other)}, start_new_session=True)
    until = time.monotonic() + 60
    while not (tmp_path / "written").exists() and time.monotonic() < until:
        time.sleep(0.02)
    proc.send_signal(signal.SIGKILL)
    proc.wait()
    assert not list(other.rglob("a4-audit-*"))
    assert list((tmp_path / "audit-scratch").glob("a4-audit-*"))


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
    assert records["audit_fits"]["stop"] is True
    assert state["charged_cpu_seconds"] == pytest.approx(
        records["audit_cpu"]["used_child_cpu_seconds"], abs=1e-6)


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


def test_missing_result_payload_stops_and_charges_the_fit(tmp_path, monkeypatch):
    def fault(patch):
        real = Path.read_bytes

        def read_bytes(self):
            if self.name.startswith("a4-audit-"):
                return b""
            return real(self)

        patch.setattr(AR.Path, "read_bytes", read_bytes)

    seen = _in_fit(monkeypatch, tmp_path, fault)
    records = _audit(tmp_path, _slow)
    assert seen["n"] == AT
    assert records["status"] == "INCOMPLETE" and records["halted"] == "AuditRunError"
    assert records["audit_fits"]["used"] == AT == _state(tmp_path)["fits_started"]
    assert records["audit_cpu"]["used_child_cpu_seconds"] >= AR.AUDIT_FIT_BOUND_CPU_S
    assert _state(tmp_path)["charged_cpu_seconds"] == records["audit_cpu"]["used_child_cpu_seconds"]
