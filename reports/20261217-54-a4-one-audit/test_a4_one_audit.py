"""Ruling on §4A pilot v9: one audit per root, no start after a host restart, only the verified summary."""
import importlib.util, json, os, shutil, sys
from pathlib import Path
import pytest
DEP = Path(os.environ["DEP"])

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m); return m

@pytest.fixture
def job(tmp_path, monkeypatch):
    root = tmp_path.resolve() / "root"; (root / "scripts").mkdir(parents=True)
    shutil.copy(DEP / "a4_job.py", root); m = load(root / "a4_job.py", "job_t")
    monkeypatch.setattr(m, "_verify_copy_records", lambda: None)
    monkeypatch.setattr(m, "_start_check", lambda *a: None)
    return m, root

def audit(m, **k):
    return m.cmd_audit("test-job-2", k.get("prior"), [], "0" * 40 + ":x.json", k.get("bound"))

def stop(call, text):
    with pytest.raises(SystemExit) as e: call()
    assert text in str(e.value), e.value

@pytest.mark.parametrize("left", ["nothing else", "state", "failed_records", "broken", "link"])
def test_any_started_audit_refuses_a_second(job, left):
    m, root = job; first = root / "audit" / "test-job-1"
    if left == "link": first.mkdir(parents=True); (first / "out").symlink_to(root / "gone")
    else: (first / "out").mkdir(parents=True)
    if left == "state": (first / "out/audit_fits_state.json").write_text('{"fits_started": 12}')
    if left == "failed_records": (first / "out/audit_records.json").write_text('{"status": "INCOMPLETE"}')
    if left == "broken": (first / "out/audit_records.json").write_text("{")
    stop(lambda: audit(m), "already started")

def test_repeat_arguments_are_refused_and_a_first_audit_goes_on(job):
    m, root = job
    stop(lambda: audit(m, prior=root / "audit/test-job-1"), "no repeat"); stop(lambda: audit(m, bound=13440.0), "no repeat")
    (root / "audit" / "refused-before-fits").mkdir(parents=True)
    with pytest.raises(BaseException) as e: audit(m)
    assert "already started" not in str(e.value) and "no repeat" not in str(e.value)

@pytest.fixture
def summary(job, monkeypatch):
    from r1.c3 import a4_variance_summary as VS
    m, root = job; rec = root / "audit/j/out/audit_records.json"; rec.parent.mkdir(parents=True)
    rec.write_text(json.dumps({"schema": "x", "metric": 1})); (rec.parent / "SHA256SUMS").write_text("")
    plan = root / "plan.json"; plan.write_text("{}")
    monkeypatch.setattr(m, "_read_published_audit_seal", lambda s: ({"audit_records_sha256": "a" * 64}, "", "", ""))
    monkeypatch.setattr(m, "_read_published_forecast_digests", lambda s: ({}, "", "", ""))
    monkeypatch.setattr(m, "_validate_audit_seal_inputs", lambda **k: None)
    def main(argv):
        Path(argv[argv.index("--out") + 1]).write_text(json.dumps({"schema": VS.SCHEMA, "status": "MISSING"})); return 0
    monkeypatch.setattr(VS, "main", main)
    out = root / "summary.json"
    run = lambda: m.cmd_summary("test-job-3", rec, plan, "b" * 64, out, "s", forecast_digests_commit="f")
    return m, root, rec, out, run

def test_only_the_summary_of_this_root_is_listed(summary):
    m, root, rec, out, run = summary; lst = lambda f: m.cmd_publication_list("test-job-4", None, f); pub = root / "publication-list.json"
    out.write_text("{}"); stop(lambda: lst(out), "not the verified"); out.unlink()
    assert run() == 0 and (root / "summary-receipt.json").stat().st_mode & 0o777 == 0o600
    stop(run, "already exists")
    copy = root / "copy.json"; copy.write_bytes(out.read_bytes()); link = root / "link.json"; link.symlink_to(out)
    for bad in (rec, copy, link, root / "plan.json", root / "none.json"): stop(lambda: lst(bad), "not the verified")
    assert not pub.exists()
    keep = out.read_bytes(); out.write_bytes(rec.read_bytes()); stop(lambda: lst(out), "not the verified"); out.write_bytes(keep)
    assert lst(out) == 0
    rows = [e for e in json.loads(pub.read_text())["entries"] if e["category"] == "released-blinded-summary"]
    assert [r["relative"] for r in rows] == ["summary.json"] and "audit_records" not in pub.read_text()

@pytest.fixture
def scope(tmp_path, monkeypatch):
    s = load(DEP / "scripts/allocation_scope.py", "scope_t"); root = tmp_path.resolve() / "r"; root.mkdir()
    (root / "pins-full.json").write_text('{"limits": {"audit_cpu_hours": 4.3, "pair_hours_first": 25.1, "pair_hours_retry": 2.5}}')
    (root / "a4_job.py").write_text("def _used_pair_hours(): return 1.0\n")
    sh = root / "run.sh"; sh.write_text("#!/bin/sh\n"); sh.chmod(0o755)
    boot = tmp_path / "boot"; boot.write_text("one\n"); monkeypatch.setattr(s, "BOOT_ID", boot)
    ran = []; monkeypatch.setattr(s.shutil, "which", lambda n: "/usr/bin/" + n); monkeypatch.setattr(s.os, "execvpe", lambda p, c, e: ran.append(c))
    sys.modules.pop("a4_job", None)
    return s, root, boot, ran, lambda mode, *a: (ran.clear(), s.main(["--mode", mode, str(root), str(sh), *a]))[1:] + (len(ran),)

@pytest.mark.parametrize("mode", ["pair-hours", "audit"])
def test_no_start_after_a_restart_of_the_host(scope, mode, capsys):
    s, root, boot, ran, go = scope
    assert go("pair-hours")[1] == 1 and go(mode)[1] == 1
    n = len(list((root / "lease-records").iterdir())); boot.write_text("two\n")
    assert go(mode) == (2, 0) and "restarted" in capsys.readouterr().err
    assert len(list((root / "lease-records").iterdir())) == n
    boot.write_text("one\n"); bad = root / "lease-records/allocation-scope-x.json"; bad.write_text("{}"); assert go(mode) == (2, 0)

def test_audit_scope_once_with_the_whole_allowance(scope):
    s, root, boot, ran, go = scope
    assert go("audit", "--prior-audit-dir", "x") == (2, 0) and go("audit", "--prior-audit-dir=x") == (2, 0)
    assert go("audit", "--repeat-cpu-seconds-bound=9") == (2, 0) and go("audit")[1] == 1 and "RuntimeMaxSec=15480" in ran[0]
    (root / "audit/j/out").mkdir(parents=True); assert go("audit") == (2, 0) and go("pair-hours")[1] == 1
