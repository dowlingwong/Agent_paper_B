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


DEFAULT_SCIENCE_CASES = {
    "20261219-b-d3c-144-stage": "REVISE",
    "20261219-b-d3c-144-stage-r2": "REVISE",
    "20261219-d3c-144-stage-r3": "REVISE",
    "20261219-c-sgddl-pilot-stage-r5": "REVISE",
}


def _write_case(queue_dir: Path, cid: str, decision: str, *, kind="stage",
                verdict=True) -> Path:
    d = queue_dir / cid
    d.mkdir(parents=True, exist_ok=True)
    card = {"digest": "0" * 64, "request": {
        "id": cid, "kind": kind, "question": "synthetic", "operation": "synthetic",
        "inputs": [{"commit": "0" * 40, "path": "docs/r1/PLAN.md"}]}}
    (d / "card.json").write_text(json.dumps(card, sort_keys=True, separators=(",", ":")))
    if verdict:
        doc = {"digest": "0" * 64, "model": "gpt-6.3-astra", "effort": "xhigh",
               "sandbox": "read-only", "response": {
                   "decision": decision, "support": "n/a", "rationale": "synthetic",
                   "limits": "synthetic", "handoff": "synthetic"}}
        (d / "verdict.json").write_text(
            json.dumps(doc, sort_keys=True, separators=(",", ":")))
    return d


def _make_queue(tmp_path: Path, name="science", cases=None) -> Path:
    q = tmp_path / name
    q.mkdir()
    for cid, decision in (cases or DEFAULT_SCIENCE_CASES).items():
        _write_case(q, cid, decision)
    return q


def _queue_manifest(queue_dir: Path):
    entries = []
    d3c = []
    for child in sorted(queue_dir.iterdir(), key=lambda x: x.name):
        if not child.is_dir():
            continue
        card_raw = (child / "card.json").read_bytes()
        vp = child / "verdict.json"
        vraw = vp.read_bytes() if vp.is_file() else None
        vsha = hashlib.sha256(vraw).hexdigest() if vraw is not None else "missing"
        entries.append(
            f"{child.name}\0{hashlib.sha256(card_raw).hexdigest()}\0{vsha}\n")
        if "d3c" in child.name.lower() and vraw is not None:
            vdoc = json.loads(vraw)
            d3c.append({"science_case": child.name,
                        "science_decision": vdoc["response"]["decision"],
                        "science_verdict_sha256": vsha})
    manifest = hashlib.sha256("".join(entries).encode("utf-8")).hexdigest()
    return manifest, d3c


def _d3c_state(tmp_path: Path, *, accept=False, plan=False, name="d3c.json",
               checked_utc=None, plan_commit=None, plan_sha256=None,
               queue_dir=None, d3c_cases=None, manifest_sha256=None,
               decision=None, science_case=None, verdict_sha=None) -> Path:
    cur_plan_commit, cur_plan_sha = _plan_binding()
    if queue_dir is None:
        queue_dir = _make_queue(tmp_path)
    cur_manifest, cases = _queue_manifest(queue_dir)
    if d3c_cases is None:
        d3c_cases = [dict(x) for x in cases]
        if decision is not None or science_case is not None or verdict_sha is not None:
            target = d3c_cases[0]
            if science_case is not None:
                target = next(x for x in d3c_cases
                              if x["science_case"] == science_case)
            if decision is not None:
                target["science_decision"] = decision
            if verdict_sha is not None:
                target["science_verdict_sha256"] = verdict_sha
    if checked_utc is None:
        checked_utc = _iso(_now_utc())
    if plan_commit is None:
        plan_commit = cur_plan_commit
    if plan_sha256 is None:
        plan_sha256 = cur_plan_sha
    if manifest_sha256 is None:
        manifest_sha256 = cur_manifest
    path = tmp_path / name
    path.write_text(json.dumps({
        "schema": W.SCHEMA_ADMISSION,
        "d3c_stage_accept": accept,
        "d3c_plan_row": plan,
        "checked_utc": checked_utc,
        "plan_commit": plan_commit,
        "plan_sha256": plan_sha256,
        "science_queue_manifest_sha256": manifest_sha256,
        "d3c_cases": d3c_cases,
        "source": "synthetic CPU fixture",
    }))
    return path


def test_wrapper_d3c_admission_gate(tmp_path):
    q = _make_queue(tmp_path)
    ok, reason, state = W.check_d3c_state(
        _d3c_state(tmp_path, queue_dir=q), repo=REPO, science_queue_dir=q)
    assert ok and reason == "ok" and state["d3c_stage_accept"] is False
    assert len(state["d3c_cases"]) == 3
    ok, reason, _ = W.check_d3c_state(
        _d3c_state(tmp_path, accept=True, name="a.json", queue_dir=q),
        repo=REPO, science_queue_dir=q)
    assert not ok and "accept=True" in reason
    ok, reason, _ = W.check_d3c_state(
        _d3c_state(tmp_path, plan=True, name="p.json", queue_dir=q),
        repo=REPO, science_queue_dir=q)
    assert not ok and "plan_row=True" in reason
    bad = tmp_path / "bad.json"
    bad.write_text("{not json")
    ok, _, _ = W.check_d3c_state(bad, repo=REPO, science_queue_dir=q)
    assert not ok
    missing = tmp_path / "missing.json"
    ok, _, _ = W.check_d3c_state(missing, repo=REPO, science_queue_dir=q)
    assert not ok
    wrong_schema = tmp_path / "wrong.json"
    wrong_schema.write_text(json.dumps({
        "schema": "other", "d3c_stage_accept": False, "d3c_plan_row": False,
        "checked_utc": "2026-12-19T05:00:00Z"}))
    ok, reason, _ = W.check_d3c_state(wrong_schema, repo=REPO, science_queue_dir=q)
    assert not ok and "schema" in reason
    old_schema = _d3c_state(tmp_path, name="oldv2.json", queue_dir=q)
    doc = json.loads(old_schema.read_text())
    doc["schema"] = "sgd_dl_pilot_d3c_admission/v2"
    old_schema.write_text(json.dumps(doc))
    ok, reason, _ = W.check_d3c_state(old_schema, repo=REPO, science_queue_dir=q)
    assert not ok and "schema" in reason


def test_wrapper_d3c_admission_freshness_and_binding(tmp_path):
    now = _now_utc()
    cur_plan_commit, cur_plan_sha = _plan_binding()
    q = _make_queue(tmp_path)

    def state(name, **kw):
        kw.setdefault("checked_utc", _iso(now))
        return _d3c_state(tmp_path, name=name, queue_dir=q, **kw)

    # 0 <= age <= 600 s; any future timestamp is rejected (no skew tolerance).
    for name, delta in (("now", 0.0), ("age599", 599.0), ("age600", 600.0)):
        ok, reason, _ = W.check_d3c_state(
            state(f"{name}.json", checked_utc=_iso(now - datetime.timedelta(seconds=delta))),
            repo=REPO, science_queue_dir=q, now=now)
        assert ok and reason == "ok", (name, reason)
    stale_path = state("stale.json", checked_utc=_iso(now - datetime.timedelta(seconds=600.001)))
    ok, reason, _ = W.check_d3c_state(
        stale_path, repo=REPO, science_queue_dir=q, now=now)
    assert not ok and "stale" in reason
    for name, delta in (("future1_5", 1.5), ("future0_001", 0.001), ("future2_5", 2.5)):
        future_path = state(f"{name}.json",
                            checked_utc=_iso(now + datetime.timedelta(seconds=delta)))
        ok, reason, _ = W.check_d3c_state(
            future_path, repo=REPO, science_queue_dir=q, now=now)
        assert not ok and "future" in reason, (name, reason)
    for i, bad_ts in enumerate(("", "not-a-time", "2026-12-19T05:00:00",
                                "2026-12-19T05:00:00+02:00",
                                "2026-02-30T05:00:00Z", 123)):
        bad_state = state(f"badts{i}.json", checked_utc=bad_ts)
        ok, reason, _ = W.check_d3c_state(
            bad_state, repo=REPO, science_queue_dir=q, now=now)
        assert not ok and "checked_utc" in reason, (bad_ts, reason)

    # Plan commit and bytes bind to the repo's current origin/main PLAN.md commit.
    ok, reason, _ = W.check_d3c_state(
        state("wrongplan.json", plan_commit="0" * 40),
        repo=REPO, science_queue_dir=q, now=now)
    assert not ok and "plan_commit" in reason
    ok, reason, _ = W.check_d3c_state(
        state("wrongplansha.json", plan_sha256="0" * 64),
        repo=REPO, science_queue_dir=q, now=now)
    assert not ok and "plan_sha256" in reason
    ok, reason, _ = W.check_d3c_state(
        state("noplan.json", plan_commit="not-a-sha"),
        repo=REPO, science_queue_dir=q, now=now)
    assert not ok and "plan_commit" in reason
    ok, reason, _ = W.check_d3c_state(
        state("no_origin.json"), repo=tmp_path,
        science_queue_dir=q, now=now)
    assert not ok and "plan_binding_unavailable" in reason

    # Queue binding: manifest must match the staged authoritative inbox.
    ok, reason, _ = W.check_d3c_state(
        state("badmanifest.json", manifest_sha256="0" * 64),
        repo=REPO, science_queue_dir=q, now=now)
    assert not ok and "manifest_mismatch" in reason
    ok, reason, _ = W.check_d3c_state(
        state("shortmanifest.json", manifest_sha256="short"),
        repo=REPO, science_queue_dir=q, now=now)
    assert not ok and "manifest_sha256_invalid" in reason
    ok, reason, _ = W.check_d3c_state(
        state("missingqueue.json"), repo=REPO,
        science_queue_dir=tmp_path / "absent", now=now)
    assert not ok and "science_queue_invalid" in reason


def test_wrapper_d3c_admission_every_case_and_verdict_evidence(tmp_path):
    now = _now_utc()
    q = _make_queue(tmp_path, name="science-ok")
    ok, reason, _ = W.check_d3c_state(
        _d3c_state(tmp_path, name="ok.json", queue_dir=q, checked_utc=_iso(now)),
        repo=REPO, science_queue_dir=q, now=now)
    assert ok and reason == "ok"

    # A timestamp 1.5 s in the future is refused.
    ok, reason, _ = W.check_d3c_state(
        _d3c_state(tmp_path, name="future.json", queue_dir=q,
                   checked_utc=_iso(now + datetime.timedelta(seconds=1.5))),
        repo=REPO, science_queue_dir=q, now=now)
    assert not ok and "future" in reason

    # An uncovered ACCEPT alongside a REVISE refuses admission.
    q_accept = _make_queue(tmp_path, name="science-uncovered-accept", cases={
        "20261219-b-d3c-144-stage": "REVISE",
        "20261219-d3c-144-stage-r3": "ACCEPT",
    })
    manifest, cases = _queue_manifest(q_accept)
    only_revise = [x for x in cases if x["science_case"] == "20261219-b-d3c-144-stage"]
    ok, reason, _ = W.check_d3c_state(
        _d3c_state(tmp_path, name="uncovered_accept.json", queue_dir=q_accept,
                   d3c_cases=only_revise, checked_utc=_iso(now)),
        repo=REPO, science_queue_dir=q_accept, now=now)
    assert not ok and "uncovered" in reason and "ACCEPT" in reason
    ok, reason, _ = W.check_d3c_state(
        _d3c_state(tmp_path, name="covered_accept.json", queue_dir=q_accept,
                   checked_utc=_iso(now)),
        repo=REPO, science_queue_dir=q_accept, now=now)
    assert not ok and "accept" in reason.lower()

    # State lists only a subset of current D.3c cases (even all REVISE) -> refuse.
    ok, reason, _ = W.check_d3c_state(
        _d3c_state(tmp_path, name="subset.json", queue_dir=q,
                   d3c_cases=[x for x in _queue_manifest(q)[1]
                              if x["science_case"] == "20261219-d3c-144-stage-r3"],
                   checked_utc=_iso(now)),
        repo=REPO, science_queue_dir=q, now=now)
    assert not ok and "uncovered" in reason
    # State lists a case absent from the authoritative queue -> refuse.
    extra = _queue_manifest(q)[1] + [{
        "science_case": "20261219-d3c-extra-case",
        "science_decision": "REVISE",
        "science_verdict_sha256": "c" * 64,
    }]
    ok, reason, _ = W.check_d3c_state(
        _d3c_state(tmp_path, name="extra.json", queue_dir=q, d3c_cases=extra,
                   checked_utc=_iso(now)),
        repo=REPO, science_queue_dir=q, now=now)
    assert not ok and "not_in_queue" in reason

    # Missing verdict evidence refuses.
    q_missing = _make_queue(tmp_path, name="science-missing-verdict",
                            cases={"20261219-d3c-144-stage-r3": "REVISE"})
    (q_missing / "20261219-d3c-144-stage-r3" / "verdict.json").unlink()
    ok, reason, _ = W.check_d3c_state(
        _d3c_state(tmp_path, name="missing_verdict.json", queue_dir=q_missing,
                   d3c_cases=[{"science_case": "20261219-d3c-144-stage-r3",
                               "science_decision": "REVISE",
                               "science_verdict_sha256": "d" * 64}],
                   checked_utc=_iso(now)),
        repo=REPO, science_queue_dir=q_missing, now=now)
    assert not ok and "verdict_missing" in reason

    # Verdict digest mismatch refuses.
    ok, reason, _ = W.check_d3c_state(
        _d3c_state(tmp_path, name="digest_mismatch.json", queue_dir=q,
                   science_case="20261219-d3c-144-stage-r3",
                   verdict_sha="0" * 64, checked_utc=_iso(now)),
        repo=REPO, science_queue_dir=q, now=now)
    assert not ok and "verdict_sha256_mismatch" in reason

    # Decision mismatch refuses (state says REVISE, verdict says REJECT).
    q_reject = _make_queue(tmp_path, name="science-reject", cases={
        "20261219-b-d3c-144-stage": "REVISE",
        "20261219-d3c-144-stage-r3": "REJECT",
    })
    ok, reason, _ = W.check_d3c_state(
        _d3c_state(tmp_path, name="decision_mismatch.json", queue_dir=q_reject,
                   science_case="20261219-d3c-144-stage-r3",
                   decision="REVISE", checked_utc=_iso(now)),
        repo=REPO, science_queue_dir=q_reject, now=now)
    assert not ok and "decision_mismatch" in reason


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
    q = _make_queue(tmp_path, name="science-subprocess")
    head = subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True).strip()
    base = [sys.executable, "-B", str(REPO / "r1" / "c3" / "sgd_dl_pilot_wrapper.py"),
            "--repo", str(REPO), "--out", str(out), "--roots", "2",
            "--train-dir", str(train), "--device", "cpu", "--commit", head,
            "--science-queue-dir", str(q)]
    state_a = _d3c_state(tmp_path, accept=True, name="accept.json", queue_dir=q)
    rc = subprocess.run(base + ["--d3c-state", str(state_a)], capture_output=True, text=True)
    assert rc.returncode == 3 and "REFUSED" in rc.stdout and not out.exists()
    state_badplan = _d3c_state(tmp_path, name="badplan.json", plan_commit="0" * 40,
                               queue_dir=q)
    rc_bp = subprocess.run(base + ["--d3c-state", str(state_badplan)],
                           capture_output=True, text=True)
    assert rc_bp.returncode == 3 and "plan_commit" in rc_bp.stdout and not out.exists()
    stale_ts = _iso(_now_utc() - datetime.timedelta(seconds=601))
    state_stale = _d3c_state(tmp_path, name="stale.json", checked_utc=stale_ts,
                             queue_dir=q)
    rc_st = subprocess.run(base + ["--d3c-state", str(state_stale)],
                           capture_output=True, text=True)
    assert rc_st.returncode == 3 and "stale" in rc_st.stdout and not out.exists()
    state_future = _d3c_state(
        tmp_path, name="future.json", queue_dir=q,
        checked_utc=_iso(_now_utc() + datetime.timedelta(seconds=1.5)))
    rc_fu = subprocess.run(base + ["--d3c-state", str(state_future)],
                           capture_output=True, text=True)
    assert rc_fu.returncode == 3 and "future" in rc_fu.stdout and not out.exists()
    state_ok = _d3c_state(tmp_path, name="ok.json", queue_dir=q)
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
    q = _make_queue(tmp_path, name="science-stop")
    head = subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True).strip()
    state = _d3c_state(tmp_path, name="ok2.json", queue_dir=q)
    cmd = [sys.executable, "-c",
           f"import pathlib, time; pathlib.Path({str(out)!r}).mkdir(); time.sleep(30)"]
    args = [sys.executable, "-B", str(REPO / "r1" / "c3" / "sgd_dl_pilot_wrapper.py"),
            "--repo", str(REPO), "--out", str(out), "--roots", "2",
            "--train-dir", str(train), "--device", "cpu", "--commit", head,
            "--science-queue-dir", str(q),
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
