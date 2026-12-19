"""Toy tests for the Paper C CPU-limited launcher (local/20261219-73 add. 2)."""
from __future__ import annotations

import json
import os
import sys
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR
from pathlib import Path

import pytest

from r1.c3 import paperc_repro_launcher as L


TOY_MODULE = '''\
import argparse, json, os, signal, sys, time
from pathlib import Path
ap = argparse.ArgumentParser()
ap.add_argument("mode", choices=["input-check", "run"])
ap.add_argument("--root", default=".")
ap.add_argument("--out", default=None)
args, _unknown = ap.parse_known_args()
mode = os.environ.get("TOY_MODE", "ok")
if args.mode == "input-check":
    if mode == "cap_input":
        while True:
            pass
    if mode == "fail_input":
        sys.exit(3)
    print(json.dumps({"toy": "input-check", "mode": mode}))
    sys.exit(0)
if mode == "infra_once":
    state = Path(os.environ["TOY_STATE"])
    if not state.exists():
        x = 0
        for i in range(500000):
            x += i
        state.write_text("attempted")
        os.kill(os.getpid(), signal.SIGTERM)
out = Path(args.out)
if mode == "cap_run":
    while True:
        pass
if mode == "fail_run":
    sys.exit(2)
if mode == "missing_output":
    sys.exit(0)
if mode == "bad_time":
    sys.stderr.write("real 1.0\\nuser 0.1\\nsys 0.0\\n")
    sys.exit(0)
out.parent.mkdir(parents=True, exist_ok=True)
with out.open("x") as handle:
    handle.write(json.dumps({"toy": "ok"}))
print(out)
sys.exit(0)
'''


def _write_toy(tmp_path: Path) -> Path:
    path = tmp_path / "toy_repro.py"
    path.write_text(TOY_MODULE)
    return path


def _toy_env(tmp_path: Path, **extra: str) -> dict[str, str]:
    env = dict(os.environ)
    existing = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = str(tmp_path) + (os.pathsep + existing if existing else "")
    env.update(extra)
    return env


def test_time_parser_and_process_classification_units():
    parsed = L.parse_time_output("time: command terminated abnormally\nreal 1.01\nuser 0.99\nsys 0.00\n")
    assert parsed is not None and abs(parsed["cpu_s"] - 0.99) < 1e-12
    assert L.parse_time_output("real 1.0\nuser 0.1\n") is None
    assert L.parse_time_output("real 1.0\nuser 0.1\nsys 0.0\nreal 2.0\nuser 0.1\nsys 0.0\n") is None
    cap = L.classify_process_result(152, "Cputime limit exceeded: 24", parsed, False)
    assert cap["cap_stop"] is True and cap["infrastructure_death"] is False
    infra = L.classify_process_result(
        143, "time: command terminated abnormally\nreal 0.04\nuser 0.02\nsys 0.00\n", parsed, False)
    assert infra["cap_stop"] is False and infra["infrastructure_death"] is True
    assert L.classify_process_result(143, "", parsed, True)["infrastructure_death"] is False
    assert L.classify_process_result(2, "", parsed, False)["infrastructure_death"] is False


def test_cli_normal_run_receipt_and_fresh_output(tmp_path, monkeypatch, capsys):
    _write_toy(tmp_path)
    monkeypatch.setenv("PYTHONPATH", _toy_env(tmp_path)["PYTHONPATH"])
    pack = tmp_path / "pkg"
    pack.mkdir()
    work = tmp_path / "work"
    rc = L.main(["--root", str(tmp_path), "--work-dir", str(work),
                 "--python", sys.executable, "--module", "toy_repro"])
    assert rc == 0
    receipt = json.loads((work / "launcher_receipt.json").read_text())
    assert receipt["status"] == "OK" and receipt["reason"] is None
    assert receipt["retry_used"] is False and receipt["attempt_count"] == 1
    assert receipt["steps"][0]["step"] == "input-check"
    assert receipt["steps"][0]["ulimit_t_s"] == 900
    assert "toy_repro input-check" in receipt["steps"][0]["command"]
    u1 = Decimal(receipt["steps"][0]["cpu_s_decimal"])
    expected_step2 = 900 - int(u1.to_integral_value(rounding=ROUND_CEILING))
    assert receipt["steps"][1]["ulimit_t_s"] == expected_step2
    assert "toy_repro run" in receipt["steps"][1]["command"]
    out_path = Path(receipt["output_path"])
    assert out_path.is_file() and json.loads(out_path.read_text()) == {"toy": "ok"}
    assert receipt["output_sha256"] == L.sha256_file(out_path)
    assert len(receipt["fresh_storage_dirs"]) == 1
    assert "attempt-1" in receipt["fresh_storage_dirs"][0]
    assert receipt["steps"][1]["fresh_storage_dir"] == receipt["fresh_storage_dirs"][0]
    total = sum(Decimal(s["cpu_s_decimal"]) for s in receipt["steps"])
    assert abs(Decimal(str(receipt["cumulative_cpu_s"])) - total) < Decimal("1e-12")
    assert (work / "logs" / "input-check-0.stdout.log").is_file()
    assert (work / "logs" / "run-1.stdout.log").is_file()
    stdout = capsys.readouterr().out
    assert '"status": "OK"' in stdout


def test_infrastructure_death_retries_once_in_fresh_storage(tmp_path):
    _write_toy(tmp_path)
    state = tmp_path / "toy.state"
    env = _toy_env(tmp_path, TOY_MODE="infra_once", TOY_STATE=str(state))
    work = tmp_path / "work"
    receipt = L.run_launcher(
        tmp_path, work, python=sys.executable, module="toy_repro", env=env)
    assert receipt["status"] == "OK" and receipt["reason"] is None
    assert receipt["retry_used"] is True and receipt["attempt_count"] == 2
    assert len(receipt["steps"]) == 3
    first_run = receipt["steps"][1]
    retry_run = receipt["steps"][2]
    assert first_run["step"] == "run" and first_run["attempt"] == 1
    assert first_run["returncode"] != 0 and first_run["infrastructure_death"] is True
    assert first_run["cap_stop"] is False and first_run["output_exists"] is False
    assert Path(first_run["fresh_storage_dir"]) != Path(retry_run["fresh_storage_dir"])
    used = (Decimal(receipt["steps"][0]["cpu_s_decimal"])
            + Decimal(first_run["cpu_s_decimal"]))
    expected_retry = int((Decimal(900) - used).to_integral_value(rounding=ROUND_FLOOR))
    assert retry_run["ulimit_t_s"] == expected_retry
    assert retry_run["returncode"] == 0 and retry_run["output_exists"] is True
    assert Path(receipt["output_path"]).is_file()
    assert receipt["output_sha256"] == L.sha256_file(Path(receipt["output_path"]))
    total = sum(Decimal(s["cpu_s_decimal"]) for s in receipt["steps"])
    assert abs(Decimal(str(receipt["cumulative_cpu_s"])) - total) < Decimal("1e-12")


def test_cap_stop_is_never_retried(tmp_path):
    _write_toy(tmp_path)
    env = _toy_env(tmp_path, TOY_MODE="cap_run")
    work = tmp_path / "work"
    receipt = L.run_launcher(
        tmp_path, work, python=sys.executable, module="toy_repro",
        limit_s=2, min_remainder_s=0, env=env)
    assert receipt["status"] == "STOP" and receipt["reason"] == "run_cpu_limit_killed"
    assert receipt["retry_used"] is False and receipt["attempt_count"] == 1
    run_step = receipt["steps"][1]
    assert run_step["cap_stop"] is True and run_step["infrastructure_death"] is False
    assert receipt["output_sha256"] is None


def test_missing_measurement_output_and_nonzero_stops(tmp_path):
    _write_toy(tmp_path)
    cases = [
        ("bad_time", "run_measurement_missing_or_uncertain"),
        ("missing_output", "output_missing_after_exit_zero"),
        ("fail_run", "run_failed_nonzero_without_infrastructure_signal"),
    ]
    for mode, reason in cases:
        env = _toy_env(tmp_path, TOY_MODE=mode)
        work = tmp_path / f"work-{mode}"
        receipt = L.run_launcher(
            tmp_path, work, python=sys.executable, module="toy_repro", env=env)
        assert receipt["status"] == "STOP" and receipt["reason"] == reason
        assert receipt["retry_used"] is False and receipt["attempt_count"] == 1
        assert not (work / "attempt-2").exists()


def test_remainder_below_199_stops_before_run(tmp_path):
    _write_toy(tmp_path)
    env = _toy_env(tmp_path)
    work = tmp_path / "work"
    receipt = L.run_launcher(
        tmp_path, work, python=sys.executable, module="toy_repro",
        limit_s=198, min_remainder_s=199, env=env)
    assert receipt["status"] == "STOP"
    assert receipt["reason"] == "remainder_below_minimum_before_run"
    assert len(receipt["steps"]) == 1 and receipt["steps"][0]["step"] == "input-check"
    assert receipt["attempt_count"] == 0 and receipt["fresh_storage_dirs"] == []
    assert not (work / "attempt-1").exists()


def test_existing_work_dir_refused(tmp_path):
    work = tmp_path / "work"
    work.mkdir()
    with pytest.raises(FileExistsError):
        L.run_launcher(tmp_path, work, python=sys.executable, module="toy_repro",
                       env=_toy_env(tmp_path))


def test_ulimit_t_1_kills_cpu_bound_python_loop(tmp_path):
    result = L.run_limited_process(
        [sys.executable, "-c", "while True: pass"], limit_s=1, cwd=tmp_path)
    assert result["measurement"] is not None
    assert result["measurement"]["cpu_s"] >= 0.9
    classified = L.classify_process_result(
        result["returncode"], result["stderr"], result["measurement"], False)
    assert classified["cap_stop"] is True
    assert classified["infrastructure_death"] is False
    assert result["returncode"] in (137, 152) or result["returncode"] < 0 or result["returncode"] > 128
