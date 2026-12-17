"""Ruling on §4A pilot v8: an audit fault stops the audit and keeps the charge of its fit."""
from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import pytest

from r1.c3 import a4_audit_runner as AR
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


def _only_parent(fault, real):
    me = os.getpid()
    return lambda *a, **k: fault(*a, **k) if os.getpid() == me else real(*a, **k)


def _incomplete_scans(patch):
    patch.setattr(AR, "_group_cpu_seconds", lambda _pid: None)


def _monitor_oserror(patch):
    patch.setattr(AR, "_group_cpu_seconds", _raise(OSError("planted")))


def _monitor_other(patch):
    patch.setattr(AR, "_group_cpu_seconds", _raise(KeyError("planted")))


def _no_fork(patch):
    patch.setattr(AR.os, "fork", _raise(OSError("planted")))


def _no_handshake(patch):
    patch.setattr(AR.select, "select", _raise(OSError("planted")))


def _no_result_file(patch):
    patch.setattr(AR.tempfile, "mkstemp", _raise(OSError("planted")))


def _bad_payload(patch):
    patch.setattr(AR.pickle, "loads", _raise(ValueError("planted")))


@pytest.mark.parametrize("fault", [_incomplete_scans, _monitor_oserror, _monitor_other, _no_fork,
                                   _no_handshake, _no_result_file, _bad_payload],
                         ids=lambda f: f.__name__.strip("_"))
def test_process_and_accounting_faults_stop_the_audit_and_charge_the_fit(tmp_path, monkeypatch, fault):
    def slow(node, files, seeds):
        time.sleep(0.1)  # longer than three scans
        return PT._fake_audit_runner([])(node, files, seeds)

    seen = _in_fit(monkeypatch, tmp_path, fault)
    records = _audit(tmp_path, slow)
    assert seen["n"] == AT
    assert records["status"] == "INCOMPLETE" and records["halted"]
    assert records["audit_fits"]["used"] == AT == _state(tmp_path)["fits_started"]
    assert len(records["failures"]) == 1
    assert {row["status"] for row in records["campaigns"]} == {"FAILED"}
    charged = records["audit_cpu"]["used_child_cpu_seconds"]
    assert AR.AUDIT_FIT_BOUND_CPU_S <= charged < AR.AUDIT_FIT_BOUND_CPU_S + AT
    assert _state(tmp_path)["charged_cpu_seconds"] == pytest.approx(charged, abs=1e-6)
    assert (tmp_path / "audit" / "private_errors.jsonl").is_file()


def test_unconfirmed_end_charges_all_that_is_left_so_no_repeat_is_admitted(tmp_path, monkeypatch):
    def alive_for_ever(patch):
        patch.setattr(AR, "GROUP_END_WAIT_S", 0.2)
        patch.setattr(AR, "_group_alive", lambda _pid: True)

    seen = _in_fit(monkeypatch, tmp_path, alive_for_ever)
    plan = PT._synthetic_plan(tmp_path)
    records = _audit(tmp_path, audit_fits_limit=60)
    assert seen["n"] == AT and records["halted"]
    assert records["audit_cpu"]["used_child_cpu_seconds"] == pytest.approx(
        records["audit_cpu"]["limit_hours"] * 3600.0)
    with pytest.raises((AR.AuditRunError, AR.AuditBudgetStop)):
        AR.check_audit_admission(
            plan, audit_fits_limit=60, audit_fits_started=_state(tmp_path)["fits_started"],
            audit_cpu_hours_limit=records["audit_cpu"]["limit_hours"],
            audit_cpu_seconds_used=_state(tmp_path)["charged_cpu_seconds"],
            repeat_cpu_seconds_bound=240.0)


def test_monitor_fault_whose_child_will_not_end_is_uncertain_too(tmp_path, monkeypatch):
    def fault(patch):
        _monitor_oserror(patch)
        patch.setattr(AR, "_end_unconfirmed_fit", _ended_but_unconfirmed(AR._end_unconfirmed_fit))

    _in_fit(monkeypatch, tmp_path, fault)
    records = _audit(tmp_path)
    assert records["halted"] and records["audit_cpu"]["used_child_cpu_seconds"] == pytest.approx(
        records["audit_cpu"]["limit_hours"] * 3600.0)


def _ended_but_unconfirmed(real):
    def end(*args, **kwargs):
        real(*args, **kwargs)
        return False
    return end


def _nth(runner, path, change):
    """``change`` replaces the AT-th call of the worker."""
    def run(node, files, seeds):
        with path.open("a") as fh:
            fh.write("x")
        if path.stat().st_size == AT:
            return change(node, files, seeds)
        return runner(node, files, seeds)
    return run


def _wrong_seed(node, files, seeds):
    return [AR.G6.Run(seed=int(seeds[0]) + 1, metric=1.0, run_sha256="a" * 64)]


def _changed_files(node, files, seeds):
    raise AR.G6.AuditStop("audit run changed editable files at seed 1")


def _foreign_error(node, files, seeds):
    raise RuntimeError("worker identity differs")


def _dies(node, files, seeds):
    os._exit(0)


@pytest.mark.parametrize("change", [_wrong_seed, _changed_files, _foreign_error, _dies],
                         ids=lambda f: f.__name__.strip("_"))
def test_identity_faults_of_the_worker_stop_the_audit(tmp_path, change):
    calls = tmp_path / "calls"
    records = _audit(tmp_path, _nth(PT._fake_audit_runner([]), calls, change))
    assert calls.stat().st_size == AT == records["audit_fits"]["used"]
    assert records["status"] == "INCOMPLETE" and records["halted"]


@pytest.mark.parametrize("name", ["run_receipts.jsonl", "cache.jsonl"])
@pytest.mark.parametrize("damage", ["double", "garbage", "other_metric"])
def test_receipt_or_cache_faults_stop_the_audit_at_the_same_fit(tmp_path, monkeypatch, name, damage):
    real = AR._run_fit_in_group
    seen = {"n": 0}

    def run(*args, **kwargs):
        outcome = real(*args, **kwargs)
        seen["n"] += 1
        if seen["n"] == AT:
            path = tmp_path / "audit" / name
            lines = path.read_text().splitlines()
            row = json.loads(lines[-1])
            key = next(k for k in row if "metric" in k)
            if damage == "double":
                lines.append(lines[-1] if name.startswith("run") else
                             json.dumps({**row, "run_sha256": "b" * 64}))
            elif damage == "garbage":
                lines.append("{")
            else:
                lines[-1] = json.dumps({**row, key: row[key] + 1.0})
            path.write_text("\n".join(lines) + "\n")
        return outcome

    monkeypatch.setattr(AR, "_run_fit_in_group", run)
    if name == "cache.jsonl" and damage == "other_metric":
        # the value comes back from the fit itself here; take it from the cache as a later hit does
        plan = PT._synthetic_plan(tmp_path)
        for row in plan["campaigns"]:
            row["configs"][1] = dict(row["configs"][0], **{
                k: v for k, v in row["configs"][1].items() if k not in ("config", "config_sha256")})
        records = PT._run_audit(plan, tmp_path / "audit", sigma_by_task={"digits_mlp": 0.5},
                                runner=PT._fake_audit_runner([]))
        assert records["halted"] and seen["n"] < 30
        assert records["status"] == "INCOMPLETE"
        return
    records = _audit(tmp_path)
    assert seen["n"] == AT and records["halted"] and records["status"] == "INCOMPLETE"


def test_state_that_cannot_be_written_keeps_the_reservation(tmp_path, monkeypatch):
    real = AR._write_fit_state
    seen = {"n": 0}

    def write(out, **kwargs):
        seen["n"] += 1
        if seen["n"] == 2 * AT + 1:  # one write at the start, two per fit
            raise OSError("planted")
        real(out, **kwargs)

    monkeypatch.setattr(AR, "_write_fit_state", write)
    records = _audit(tmp_path)
    assert records["halted"] and records["audit_fits"]["used"] == AT
    assert _state(tmp_path)["fits_started"] == AT
    assert _state(tmp_path)["charged_cpu_seconds"] >= AR.AUDIT_FIT_BOUND_CPU_S


def test_private_error_that_cannot_be_written_ends_the_audit(tmp_path, monkeypatch):
    monkeypatch.setattr(AR, "_private_error", _raise(OSError("planted")))
    calls = tmp_path / "calls"
    with pytest.raises(OSError):
        _audit(tmp_path, _nth(PT._fake_audit_runner([]), calls, _wrong_seed))
    assert calls.stat().st_size == AT == _state(tmp_path)["fits_started"]


def test_training_failure_reported_by_the_worker_stays_one_missing_audit(tmp_path):
    def failed(node, files, seeds):
        raise AR.G6.AuditFitFailed(f"{node}: audit run failed at seed {seeds[0]}: 'diverged'")

    calls = tmp_path / "calls"

    def runner(node, files, seeds):
        with calls.open("a") as fh:
            fh.write("x")
        if files["train.py"] == "X = 2\n":
            return failed(node, files, seeds)
        return PT._fake_audit_runner([])(node, files, seeds)

    records = _audit(tmp_path, runner)
    assert records["status"] == "INCOMPLETE" and records["halted"] is None
    by_arm = {row["arm"]: row for row in records["campaigns"]}
    assert by_arm["F"]["status"] == "FAILED" and by_arm["X"]["status"] == "COMPLETE"
    assert calls.stat().st_size == 21
    assert records["failures"][0]["error"] == "AuditStop"


def test_released_runner_marks_only_failed_training(monkeypatch, tmp_path):
    import r1.c3.audit as base
    row = {"seed": 5, "success": False, "failure": "x", "metric": None, "changed_files": False}
    monkeypatch.setattr(base, "run_config", lambda *a, **k: [dict(row)])
    with pytest.raises(AR.G6.AuditFitFailed):
        AR.G6.harness_runner(tmp_path)("digits_mlp", {}, [5])
    for success, metric in ((True, 0.5), (False, None)):  # a failure must not hide the change
        row.update(success=success, metric=metric, changed_files=True)
        with pytest.raises(AR.G6.AuditStop) as err:
            AR.G6.harness_runner(tmp_path)("digits_mlp", {}, [5])
        assert not isinstance(err.value, AR.G6.AuditFitFailed)


KILLED = """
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


def test_result_of_a_killed_fit_stays_in_the_sealed_folder(tmp_path):
    other = tmp_path / "tmp"
    other.mkdir()
    proc = subprocess.Popen([sys.executable, "-B", "-c", KILLED, str(tmp_path)],
                            env={**os.environ, "TMPDIR": str(other)}, start_new_session=True)
    until = time.monotonic() + 60
    while not (tmp_path / "written").exists() and time.monotonic() < until:
        time.sleep(0.02)
    proc.send_signal(signal.SIGKILL)
    proc.wait()
    left = list((tmp_path / "audit-scratch").glob("a4-audit-*"))
    assert len(left) == 1 and left[0].stat().st_mode & 0o777 == 0o600
    assert left[0].parent.stat().st_mode & 0o777 == 0o700
    assert not list(other.rglob("a4-audit-*"))
    assert not list(Path(tempfile.gettempdir()).glob(left[0].name))
    state = _state(tmp_path)
    assert state["fits_started"] == 1
    assert state["charged_cpu_seconds"] == AR.AUDIT_FIT_BOUND_CPU_S
