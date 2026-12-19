"""Tier-2 tests for the C SGD-DL pilot post-run verifier and launch wrapper.

Synthetic CPU fixtures only; no CIFAR-10, GPU, service or official test split.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

from r1.c3 import sgd_dl_pilot_verify as V
from r1.c3 import sgd_dl_pilot_wrapper as W
from r1.c3 import sgd_dl_pilot as P


REPO = Path(__file__).resolve().parents[2]


def _now_utc():
    return datetime.datetime.now(datetime.timezone.utc)


def _iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def _plan_binding(repo=REPO):
    origin = subprocess.check_output(
        ["git", "-C", str(repo), "rev-parse", "--verify", "origin/main^{commit}"],
        text=True).strip()
    plan_commit = subprocess.check_output(
        ["git", "-C", str(repo), "log", "-1", "--format=%H", origin, "--", "docs/r1/PLAN.md"],
        text=True).strip()
    raw = subprocess.check_output(
        ["git", "-C", str(repo), "show", f"{plan_commit}:docs/r1/PLAN.md"])
    return plan_commit, hashlib.sha256(raw).hexdigest()


def _d3c_state(tmp_path: Path, *, accept=False, plan=False, name="d3c.json",
               checked_utc=None, plan_commit=None, plan_sha256=None,
               science_case_ids=None, evidence=None, decision="REVISE",
               science_case="20261219-d3c-144-stage-r3",
               verdict_sha="a" * 64) -> Path:
    cur_plan_commit, cur_plan_sha = _plan_binding()
    if checked_utc is None:
        checked_utc = _iso(_now_utc())
    if plan_commit is None:
        plan_commit = cur_plan_commit
    if plan_sha256 is None:
        plan_sha256 = cur_plan_sha
    if science_case_ids is None:
        science_case_ids = [science_case]
    if evidence is None:
        evidence = {
            "science_case": science_case,
            "science_decision": decision,
            "science_verdict_sha256": verdict_sha,
            "note": "synthetic CPU fixture",
        }
    path = tmp_path / name
    path.write_text(json.dumps({
        "schema": W.SCHEMA_ADMISSION,
        "d3c_stage_accept": accept,
        "d3c_plan_row": plan,
        "checked_utc": checked_utc,
        "plan_commit": plan_commit,
        "plan_sha256": plan_sha256,
        "science_case_ids": science_case_ids,
        "evidence": evidence,
        "source": "synthetic CPU fixture",
    }))
    return path


def _torch():
    return pytest.importorskip("torch")


def _tiny():
    torch = _torch()
    return torch.nn.Sequential(torch.nn.Linear(4, 8), torch.nn.ReLU(), torch.nn.Linear(8, 3))


def _fixture():
    torch = _torch()
    x = torch.linspace(-1, 1, 129 * 4).reshape(129, 4)
    y = torch.arange(129) % 3
    return x, y, x[:9], y[:9]


def _make_complete_run(tmp_path: Path, roots: int = 2):
    torch = _torch()
    from r1.c3 import sgd_dl_restore as S
    S.configure("cpu")
    out = tmp_path / f"run-{roots}"
    summary = P.execute_pilot(out, roots, _fixture(), "cpu", "cfg", factory=_tiny)
    return out, summary


def test_wrapper_d3c_admission_gate(tmp_path):
    ok, reason, state = W.check_d3c_state(_d3c_state(tmp_path), repo=REPO)
    assert ok and reason == "ok" and state["d3c_stage_accept"] is False
    ok, reason, _ = W.check_d3c_state(_d3c_state(tmp_path, accept=True, name="a.json"), repo=REPO)
    assert not ok and "accept=True" in reason
    ok, reason, _ = W.check_d3c_state(_d3c_state(tmp_path, plan=True, name="p.json"), repo=REPO)
    assert not ok and "plan_row=True" in reason
    bad = tmp_path / "bad.json"
    bad.write_text("{not json")
    ok, _, _ = W.check_d3c_state(bad, repo=REPO)
    assert not ok
    missing = tmp_path / "missing.json"
    ok, _, _ = W.check_d3c_state(missing, repo=REPO)
    assert not ok
    wrong_schema = tmp_path / "wrong.json"
    wrong_schema.write_text(json.dumps({
        "schema": "other", "d3c_stage_accept": False, "d3c_plan_row": False,
        "checked_utc": "2026-12-19T05:00:00Z"}))
    ok, _, _ = W.check_d3c_state(wrong_schema, repo=REPO)
    assert not ok


def test_wrapper_d3c_admission_freshness_and_binding(tmp_path):
    now = _now_utc()
    cur_plan_commit, cur_plan_sha = _plan_binding()

    def state(name, **kw):
        kw.setdefault("checked_utc", _iso(now))
        kw.setdefault("science_case_ids", ["20261219-d3c-144-stage-r3"])
        kw.setdefault("science_case", "20261219-d3c-144-stage-r3")
        doc = {
            "schema": W.SCHEMA_ADMISSION,
            "d3c_stage_accept": False,
            "d3c_plan_row": False,
            "checked_utc": kw["checked_utc"],
            "plan_commit": kw.get("plan_commit", cur_plan_commit),
            "plan_sha256": kw.get("plan_sha256", cur_plan_sha),
            "science_case_ids": kw["science_case_ids"],
            "evidence": kw.get("evidence", {
                "science_case": kw["science_case"],
                "science_decision": kw.get("decision", "REVISE"),
                "science_verdict_sha256": kw.get("verdict_sha", "b" * 64),
            }),
        }
        path = tmp_path / name
        path.write_text(json.dumps(doc))
        return path

    # Age window: <= 600 s accepted; > 600 s stale; > 2 s future rejected;
    # <= 2 s future accepted.
    for name, delta in (("now", 0.0), ("age599", 599.0), ("future1_5", -1.5)):
        ok, reason, _ = W.check_d3c_state(
            state(f"{name}.json", checked_utc=_iso(now - datetime.timedelta(seconds=delta))),
            repo=REPO, now=now)
        assert ok and reason == "ok", (name, reason)
    stale_path = state("stale.json", checked_utc=_iso(now - datetime.timedelta(seconds=601.0)))
    ok, reason, _ = W.check_d3c_state(stale_path, repo=REPO, now=now)
    assert not ok and "stale" in reason
    future_path = state("future.json", checked_utc=_iso(now + datetime.timedelta(seconds=2.5)))
    ok, reason, _ = W.check_d3c_state(future_path, repo=REPO, now=now)
    assert not ok and "future" in reason
    for i, bad_ts in enumerate(("", "not-a-time", "2026-12-19T05:00:00",
                                "2026-12-19T05:00:00+02:00",
                                "2026-02-30T05:00:00Z", 123)):
        bad_state = state(f"badts{i}.json", checked_utc=bad_ts)
        ok, reason, _ = W.check_d3c_state(bad_state, repo=REPO, now=now)
        assert not ok and "checked_utc" in reason, (bad_ts, reason)

    # Plan commit and bytes bind to the repo's current origin/main PLAN.md commit.
    ok, reason, _ = W.check_d3c_state(
        state("wrongplan.json", plan_commit="0" * 40), repo=REPO, now=now)
    assert not ok and "plan_commit" in reason
    ok, reason, _ = W.check_d3c_state(
        state("wrongplansha.json", plan_sha256="0" * 64), repo=REPO, now=now)
    assert not ok and "plan_sha256" in reason
    ok, reason, _ = W.check_d3c_state(
        state("noplan.json", plan_commit="not-a-sha"), repo=REPO, now=now)
    assert not ok and "plan_commit" in reason
    ok, reason, _ = W.check_d3c_state(
        state("no_origin.json"), repo=tmp_path, now=now)
    assert not ok and "plan_binding_unavailable" in reason

    # Science case IDs and evidence: non-empty, unique, non-ACCEPT, bound.
    for bad_ids in ([], ["bad id"], ["a" * 3, "a" * 3], [123]):
        st = state("badcase.json", science_case_ids=bad_ids)
        ok, reason, _ = W.check_d3c_state(st, repo=REPO, now=now)
        assert not ok and "science_case" in reason, (bad_ids, reason)
    st = state("accept.json", decision="ACCEPT")
    ok, reason, _ = W.check_d3c_state(st, repo=REPO, now=now)
    assert not ok and "accept" in reason.lower()
    st = state("case_mismatch.json", science_case="20261219-other-case")
    ok, reason, _ = W.check_d3c_state(st, repo=REPO, now=now)
    assert not ok and "science_case_not_in" in reason
    st = state("bad_verdict.json", verdict_sha="short")
    ok, reason, _ = W.check_d3c_state(st, repo=REPO, now=now)
    assert not ok and "science_verdict_sha256" in reason


def test_verifier_classifies_complete_and_empty_and_interrupted(tmp_path, monkeypatch):
    _torch()
    from r1.c3 import sgd_dl_restore as S
    from r1.c3 import sgd_dl_pilot as pilot
    S.configure("cpu")
    # Root 0 fails its first prefix epoch (valid empty root); root 1 completes.
    real_epoch = pilot.scientific_epoch
    calls = {"n": 0}

    def injected(model, opt, data, order, device, number, rate):
        calls["n"] += 1
        if calls["n"] == 1:
            failure = {"trigger": "nonfinite_training_loss", "epoch": number, "rate": rate,
                       "batch_index": 0, "detail": "synthetic_empty_root"}
            trace = {"epoch": number, "rate": rate, "epoch_number": number, "failed": True,
                     "failure": failure, "train": None, "val": None, "val_sha": None,
                     "batches": [], "losses": []}
            return trace, failure
        return real_epoch(model, opt, data, order, device, number, rate)

    monkeypatch.setattr(pilot, "scientific_epoch", injected)
    out = tmp_path / "mixed"
    P.execute_pilot(out, 2, _fixture(), "cpu", "cfg", factory=_tiny)
    result = V.classify(out, 2)
    assert result["classification_ok"] and result["planned_roots"] == 2
    assert result["complete_eligible_roots"] == [1]
    assert result["complete_empty_roots"] == [0]
    assert result["interrupted_roots"] == [] and result["unstarted_roots"] == []
    assert result["trace_manifest_entries"] > 0
    # Tamper the eligible root: truncated root_record -> interrupted, unscored.
    copy = tmp_path / "truncated"
    shutil.copytree(out, copy)
    rec = copy / "root-1" / "root_record.json"
    raw = rec.read_bytes()
    rec.write_bytes(raw[: len(raw) // 3])
    res = V.classify(copy, 2)
    assert not res["complete_roots"] or res["complete_roots"] == [0]
    assert res["interrupted_roots"] == [1]
    detail = next(d for d in res["interrupted_details"] if d["root"] == 1)
    assert detail["scored"] is False and detail["status"] == "interrupted"
    assert any("root_record" in r for r in detail["reasons"])
    # No root directories -> all unstarted.
    copy2 = tmp_path / "unstarted"
    copy2.mkdir()
    res2 = V.classify(copy2, 2)
    assert res2["unstarted_roots"] == [0, 1] and res2["classification_ok"]
    # Two interrupted directories are flagged.
    copy3 = tmp_path / "two_interrupted"
    copy3.mkdir()
    for i in range(2):
        d = copy3 / f"root-{i}"
        d.mkdir()
        (d / "root_record.json").write_text("{truncated")
    res3 = V.classify(copy3, 2)
    assert res3["interrupted_roots"] == [0, 1]
    assert not res3["classification_ok"]
    assert any("more_than_one_interrupted" in e for e in res3["errors"])


def test_verifier_tamper_checkpoint_and_extra_files_and_stop_wrapper(tmp_path):
    _torch()
    out, _ = _make_complete_run(tmp_path, roots=2)
    # Valid complete run.
    res = V.classify(out, 2)
    assert res["classification_ok"] and res["complete_roots"] == [0, 1]
    assert res["interrupted_roots"] == [] and res["unstarted_roots"] == []
    assert res["trace_manifest_sha256"] == V.classify(out, 2)["trace_manifest_sha256"]
    # Tamper a listed trace's order fingerprint -> interrupted.
    c1 = tmp_path / "tamper_trace"
    shutil.copytree(out, c1)
    tf = c1 / "root-0" / "action-0" / "epoch-6.json"
    doc = json.loads(tf.read_text())
    doc["trace"]["order"] = "0" * 64
    tf.write_text(json.dumps(doc, sort_keys=True, separators=(",", ":")))
    r1 = V.classify(c1, 2)
    assert r1["interrupted_roots"] == [0]
    assert any("action_trace_order_not_suffix_fingerprint" in x
               for x in r1["interrupted_details"][0]["reasons"])
    # Tamper checkpoint blob -> SHA-256 mismatch.
    c2 = tmp_path / "tamper_checkpoint"
    shutil.copytree(out, c2)
    cp = c2 / "root-0" / "checkpoint.pt"
    cp.write_bytes(cp.read_bytes() + b"x")
    r2 = V.classify(c2, 2)
    assert r2["interrupted_roots"] == [0]
    assert any("checkpoint_blob_sha256_mismatch" in x for x in r2["interrupted_details"][0]["reasons"])
    # Extra epoch file -> interrupted.
    c3 = tmp_path / "extra_epoch"
    shutil.copytree(out, c3)
    (c3 / "root-0" / "action-0" / "epoch-11.json").write_text("{}")
    r3 = V.classify(c3, 2)
    assert r3["interrupted_roots"] == [0]
    assert any("action_unexpected_files" in x for x in r3["interrupted_details"][0]["reasons"])
    # STOP_WRAPPER.json validation and expected-stop-wrapper check.
    sw = out / "STOP_WRAPPER.json"
    sw.write_text(json.dumps({
        "schema": W.SCHEMA_STOP_WRAPPER, "status": "STOP_WRAPPER", "signal": "SIGKILL",
        "signal_number": 9, "time": "2026-12-19T05:00:00Z", "trigger": "watchdog_kill",
        "last_root_dir": str(out / "root-1"), "last_root": "root-1", "last_root_id": 1,
    }))
    r4 = V.classify(out, 2, expected_stop_wrapper=True)
    assert r4["classification_ok"] and r4["stop_wrapper"]["signal"] == "SIGKILL"
    assert r4["complete_roots"] == [0, 1]
    sw.write_text(json.dumps({"signal": "SIGKILL"}))
    r5 = V.classify(out, 2)
    assert not r5["classification_ok"]
    assert any("STOP_WRAPPER_time_missing" in e for e in r5["errors"])


def test_summary_paths_exclude_or_require_filtering_interrupted_root(tmp_path):
    _torch()
    out, _ = _make_complete_run(tmp_path, roots=2)
    # Simulate a kill during completion: valid root_record.json, complete.json missing.
    partial = tmp_path / "partial"
    shutil.copytree(out, partial)
    (partial / "root-1" / "complete.json").unlink()
    res = V.classify(partial, 2)
    assert res["complete_eligible_roots"] == [0]
    assert res["interrupted_roots"] == [1]
    assert res["interrupted_scored"] is False
    assert res["interrupted_details"][0]["scored"] is False
    assert any("complete_json" in r for r in res["interrupted_details"][0]["reasons"])
    # The pilot's own summarize_trace_directory on the raw partial tree would
    # count the interrupted root as eligible (complete.json is not checked):
    # Local owns the pilot-code fix. Feeding only verifier-complete roots
    # excludes the interrupted root from every summary denominator/support.
    raw_summary = P.summarize_trace_directory(partial, planned_roots=2)
    assert raw_summary["eligible_roots"] == 2
    view = tmp_path / "verified_view"
    view.mkdir()
    shutil.copytree(partial / "root-0", view / "root-0")
    filtered = P.summarize_trace_directory(view, planned_roots=2, split="fit", device="cpu")
    assert filtered["eligible_roots"] == 1
    assert filtered["returned_roots"] == 1
    assert 1 not in [int(i) for i in filtered["per_root_timings"]]
    assert filtered["support_per_action"]["0.01"]["support"] == 1
    assert 1 in filtered["missing_roots"]


def test_wrapper_refuses_on_admission_and_existing_out(tmp_path):
    _torch()
    out = tmp_path / "out"
    train = tmp_path / "train"
    train.mkdir()
    head = subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True).strip()
    base = [sys.executable, "-B", str(REPO / "r1" / "c3" / "sgd_dl_pilot_wrapper.py"),
            "--repo", str(REPO), "--out", str(out), "--roots", "2",
            "--train-dir", str(train), "--device", "cpu", "--commit", head]
    state_a = _d3c_state(tmp_path, accept=True, name="accept.json")
    rc = subprocess.run(base + ["--d3c-state", str(state_a)], capture_output=True, text=True)
    assert rc.returncode == 3 and "REFUSED" in rc.stdout and not out.exists()
    state_badplan = _d3c_state(tmp_path, name="badplan.json", plan_commit="0" * 40)
    rc_bp = subprocess.run(base + ["--d3c-state", str(state_badplan)],
                           capture_output=True, text=True)
    assert rc_bp.returncode == 3 and "plan_commit" in rc_bp.stdout and not out.exists()
    stale_ts = _iso(_now_utc() - datetime.timedelta(seconds=601))
    state_stale = _d3c_state(tmp_path, name="stale.json", checked_utc=stale_ts)
    rc_st = subprocess.run(base + ["--d3c-state", str(state_stale)],
                           capture_output=True, text=True)
    assert rc_st.returncode == 3 and "stale" in rc_st.stdout and not out.exists()
    state_ok = _d3c_state(tmp_path, name="ok.json")
    out.mkdir()
    rc2 = subprocess.run(base + ["--d3c-state", str(state_ok)], capture_output=True, text=True)
    assert rc2.returncode == 3 and "out_dir_exists" in rc2.stdout


def test_wrapper_writes_stop_wrapper_on_stop_request(tmp_path):
    _torch()
    out = tmp_path / "out"
    train = tmp_path / "train"
    train.mkdir()
    receipt = tmp_path / "receipt"
    stop_req = tmp_path / "stop.request"
    head = subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True).strip()
    state = _d3c_state(tmp_path, name="ok2.json")
    cmd = [sys.executable, "-c",
           f"import pathlib, time; pathlib.Path({str(out)!r}).mkdir(); time.sleep(30)"]
    args = [sys.executable, "-B", str(REPO / "r1" / "c3" / "sgd_dl_pilot_wrapper.py"),
            "--repo", str(REPO), "--out", str(out), "--roots", "2",
            "--train-dir", str(train), "--device", "cpu", "--commit", head,
            "--d3c-state", str(state), "--receipt-dir", str(receipt),
            "--stop-request-file", str(stop_req),
            "--command-json", json.dumps(cmd)]
    proc = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    child_file = receipt / "child.pid"
    for _ in range(200):
        if child_file.is_file():
            break
        time.sleep(0.02)
    assert child_file.is_file()
    stop_req.write_text("stop\n")
    stdout, stderr = proc.communicate(timeout=20)
    assert proc.returncode != 0
    sw = out / "STOP_WRAPPER.json"
    assert sw.is_file()
    doc = json.loads(sw.read_text())
    assert doc["schema"] == W.SCHEMA_STOP_WRAPPER and doc["signal"] == "SIGKILL"
    assert doc["time"] and "last_root_dir" in doc
    assert not (out / "STOP.json").exists()
    assert (receipt / "STOP_WRAPPER.json").is_file()
