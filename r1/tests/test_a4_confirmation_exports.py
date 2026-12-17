"""Synthetic tests for the §4A confirmation exports (local/20261217-43)."""
from __future__ import annotations

import copy
import hashlib
import json
import subprocess
from pathlib import Path

import pytest

from r1.c3 import a4_campaign_runner as R
from r1.c3 import a4_confirmation_exports as EX
from r1.c3 import a4_confirmation_roster as CR
from r1.c3 import a4_exposure_map as EM
from r1.c3 import features
from r1.c3 import p3_split
from r1.c3.d3.snapshots import config_sha256

PLAN_TEXT = (
    "## 10. Open decisions\n\n"
    "### 17 December 2026 — synthetic confirmation export check\n\n"
    "| ID | Decision |\n"
    "|---|---|\n"
    "| R1-B-4A-CONFIRMATION | Synthetic test row; no authority. |\n"
)


def _roster():
    return CR.build_confirmation_roster(112)


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _jsonl(rows):
    return "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows)


def _manifest_doc(start, arm):
    return {
        "schema": R.SCHEMA,
        "d3": {"verify_seed_base": 20000, "verify_split_policy": "vary"},
        "a4": {
            "arm": arm,
            "code_commit": "c" * 40,
            "start": {"campaign_id": start["campaign_id"], "task": start["task"],
                      "start_seed": start["start_seed"], "repetition": 0},
            "arm_order": list(start["arm_order"]),
            "audit_seeds": list(start["audit_seeds"]),
            "max_attempts": 2,
        },
    }


def _a4_row(trial, epoch, action="continue", *, arm="F"):
    return {
        "seq": (trial - 1) * 3 + ("E0", "E1", "E2").index(epoch),
        "prev": "0" * 64, "hash": "0" * 64,
        "record": {
            "prefix_sha256": _sha(f"h-{trial}-{epoch}".encode()),
            "proposal_sha256": _sha(f"p-{trial}-{epoch}".encode()),
            "charges": {"worker_runs_used": trial - 1, "llm_calls_used": 0},
            "randomization": {"action_selected": action, "epoch": epoch,
                              "request_index": trial, "arm": arm},
        },
    }


def _ledger_row(trial, decision, *, seed=11100001, failure_category=None,
                worker_mode="config_metric_worker", structured_edit=None,
                skip_reason=None, verify=None, execution="success", validity="valid",
                metrics=None):
    extra = {
        "manager": {"scripted": {"seed": seed, "repetition": 0}},
        "worker": {"training_seed": seed, "split_seed": seed},
    }
    if structured_edit is not None:
        extra["manager"]["structured_edit"] = dict(structured_edit)
    control = {}
    if skip_reason is not None:
        control["skip_reason"] = skip_reason
    if verify is not None:
        control["verify"] = dict(verify)
    if control:
        extra["control"] = control
    return {
        "budget_index": trial, "campaign_id": "cid", "decision": decision,
        "parsed_metrics": ({"val_score": 0.5} if metrics is None else metrics),
        "execution_status": execution, "validity_status": validity,
        "failure_category": failure_category, "training_seed": seed,
        "worker_mode": worker_mode, "extra": extra,
    }


def _write_attempt(tmp: Path, roster, start, arm, *, attempt=1, ledger_rows,
                   a4_rows=None, action_rows=None, status="COMPLETE",
                   ended_on="stop", stop_class=None, error=None,
                   final_config=None, terminal_spending=None,
                   events=None, write_ledger=True, write_events=True,
                   write_a4=True, manifest_override=None):
    cid = start["campaign_id"]
    task = start["task"]
    adir = tmp / "batch" / "attempts" / cid / arm / f"attempt-{attempt:02d}"
    cdir = adir / "chunk" / "campaigns" / cid
    (cdir / "snapshots").mkdir(parents=True, exist_ok=True)
    adir.mkdir(parents=True, exist_ok=True)
    mdoc = manifest_override if manifest_override is not None else _manifest_doc(start, arm)
    mpath = tmp / "manifests" / f"{cid}-{arm}-{attempt}.json"
    mpath.parent.mkdir(parents=True, exist_ok=True)
    mraw = (json.dumps(mdoc, indent=1, sort_keys=True) + "\n").encode()
    mpath.write_bytes(mraw)
    start_config = {"train.py": "MAX_ITER = 40\nALPHA = 1e-4\n"}
    final_files = final_config or start_config
    snapshot = {"schema": "r1_d3_snapshot/v1", "stage": "4a", "arm": arm,
                "node": task, "instance_id": cid, "w": len(ledger_rows),
                "start_config": start_config, "incumbent_config": final_files,
                "final": True, "config_sha256": config_sha256(final_files)}
    if ended_on is not None:
        snapshot["ended_on"] = ended_on
    (cdir / "snapshots" / "final.json").write_text(json.dumps(snapshot, sort_keys=True) + "\n")
    if write_ledger:
        (cdir / "ledger.jsonl").write_text(_jsonl(ledger_rows))
    if a4_rows is None:
        a4_rows = [_a4_row(t, e, arm=arm) for t in range(1, len(ledger_rows) + 1)
                   for e in ("E0", "E1", "E2")]
    if action_rows is not None:
        a4_rows = action_rows
    if write_a4:
        (cdir / "a4_ledger.jsonl").write_text(_jsonl(a4_rows))
    if events is None:
        events = [{"campaign_type": "campaign_started", "event_type": "campaign_started",
                   "payload": {}, "trial_id": None}]
    if write_events:
        (cdir / "events.jsonl").write_text(_jsonl(events))
    if terminal_spending is None:
        runs = sum(_charged(r) for r in ledger_rows)
        terminal_spending = {"worker_runs": runs, "manager_requests": 0, "reconciled": True}
    terminal = {
        "schema": R.TERMINAL_SCHEMA, "status": status,
        "retry_allowed": status == "INFRASTRUCTURE_STOP",
        "stop_class": stop_class, "error": error,
        "out_dir": str(adir), "manifest_path": str(mpath), "manifest_sha256": _sha(mraw),
        "attempt": attempt, "stage": "4a", "arm": arm, "campaign_id": cid,
        "task": task, "start_seed": int(start["start_seed"]), "repetition": 0,
        "job_id": f"job-{cid}-{arm}-{attempt}", "W": 20, "llm_cap": 80,
        "spending_reconciled": bool(terminal_spending.get("reconciled")),
        "spending": dict(terminal_spending),
        "campaign_dir": str(cdir), "start_files_sha256": config_sha256(start_config),
    }
    (adir / "terminal.json").write_text(json.dumps(terminal, sort_keys=True) + "\n")
    return adir, terminal


def _charged(row):
    from r1.c3 import a4_pair_check as PC
    return PC._charged_runs_of(row)


def _set_terminal_runs(root: Path, start, arm: str, runs: int, *, attempt: int = 1) -> None:
    adir = root / "batch" / "attempts" / start["campaign_id"] / arm / f"attempt-{attempt:02d}"
    path = adir / "terminal.json"
    term = json.loads(path.read_text())
    term["spending"]["worker_runs"] = int(runs)
    path.write_text(json.dumps(term, sort_keys=True) + "\n")


# --------------------------------------------------------------------------- plan guard / writing

def _git_repo_without_row(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    (repo / "docs" / "r1").mkdir(parents=True)
    (repo / "docs" / "r1" / "PLAN.md").write_text("## 10. Open decisions\n\n| ID | Decision |\n|---|---|\n")
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=repo, check=True)
    subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, check=True)
    subprocess.run(["git", "add", "."], cwd=repo, check=True)
    subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=repo, check=True)
    return repo


def test_plan_guard_exclusive_write_and_no_value_in_error(tmp_path, capsys):
    roster = _roster()
    start = roster["starts"][0]
    adir, _ = _write_attempt(tmp_path, roster, start, "F", ledger_rows=[
        _ledger_row(1, "kept", seed=start["start_seed"])])
    repo = _git_repo_without_row(tmp_path)
    out = tmp_path / "accounting.json"
    rc = EX.main(["accounting", "--roster", str(tmp_path / "roster.json"),
                  "--attempts", str(tmp_path / "batch"), "--repo-root", str(repo),
                  "--out", str(out)])
    # roster file does not exist yet -> fixed input reason, never a path/value
    assert rc == 2 and not out.exists()
    text = capsys.readouterr()
    assert "STOP:" in text.out and str(tmp_path) not in text.out

    roster_path = tmp_path / "roster.json"
    roster_path.write_text(json.dumps(roster, sort_keys=True) + "\n")
    rc = EX.main(["accounting", "--roster", str(roster_path),
                  "--attempts", str(tmp_path / "batch"), "--repo-root", str(repo),
                  "--out", str(out)])
    assert rc == 2 and not out.exists()
    assert "STOP: plan_row_exactly_one_required" in capsys.readouterr().out

    # Library guard accepts a synthetic PLAN row; each export writes one file exclusively.
    doc = EX.accounting_summary(roster, [tmp_path / "batch"], plan_text=PLAN_TEXT)
    assert doc["schema"] == EX.ACCOUNTING_SCHEMA
    raw = json.dumps(doc, indent=1, sort_keys=True).encode()
    sha = EX._write_json_exclusive(out, doc)
    assert out.read_bytes() == raw + b"\n" and sha == _sha(out.read_bytes())
    before = out.read_bytes()
    rc = EX.main(["accounting", "--roster", str(roster_path),
                  "--attempts", str(tmp_path / "batch"), "--repo-root", str(repo),
                  "--out", str(out)])
    assert rc == 2 and out.read_bytes() == before
    assert "STOP: plan_row_exactly_one_required" in capsys.readouterr().out

    # Add the one PLAN row, commit, and check the CLI refuses overwrite only.
    plan = repo / "docs" / "r1" / "PLAN.md"
    plan.write_text("## 10. Open decisions\n\n| ID | Decision |\n|---|---|\n"
                    "| R1-B-4A-CONFIRMATION | Synthetic test row; no authority. |\n")
    subprocess.run(["git", "add", "."], cwd=repo, check=True)
    subprocess.run(["git", "commit", "-q", "-m", "row"], cwd=repo, check=True)
    rc = EX.main(["accounting", "--roster", str(roster_path),
                  "--attempts", str(tmp_path / "batch"), "--repo-root", str(repo),
                  "--out", str(out)])
    assert rc == 2 and out.read_bytes() == before
    assert "STOP: output_exists" in capsys.readouterr().out
    out2 = tmp_path / "accounting-2.json"
    rc = EX.main(["accounting", "--roster", str(roster_path),
                  "--attempts", str(tmp_path / "batch"), "--repo-root", str(repo),
                  "--out", str(out2)])
    assert rc == 0 and out2.is_file()
    printed = json.loads(capsys.readouterr().out)
    assert printed["file_sha256"] == _sha(out2.read_bytes())


# --------------------------------------------------------------------------- accounting

def test_accounting_counts_reconcile_and_failed_attempts_apart(tmp_path):
    roster = _roster()
    start = roster["starts"][0]
    seed = start["start_seed"]
    edit = {"symbol": "MAX_ITER", "old": "40", "new": "100", "path": "train.py"}
    verify_meta = {"r": 2, "seeds": [20020, 20021], "candidate_metrics": [0.5, 0.51],
                   "incumbent_metrics": [0.49, 0.5]}
    rows = [
        _ledger_row(1, "failed_invalid", seed=seed, failure_category="proposal_precondition_failed",
                    worker_mode="local_worker_precheck", structured_edit=edit,
                    execution="failed", validity="invalid", metrics={}),
        _ledger_row(2, "failed_invalid", seed=seed, failure_category="proposal_precondition_failed",
                    worker_mode="local_worker_precheck", execution="failed",
                    validity="invalid", metrics={}),
        _ledger_row(3, "skipped", seed=seed, worker_mode="control_plane",
                    skip_reason="rule_noop", execution="failed", validity="invalid", metrics={}),
        _ledger_row(4, "skipped", seed=seed, worker_mode="control_plane",
                    skip_reason="prior_no_gain", execution="failed", validity="invalid", metrics={}),
        _ledger_row(5, "failed_invalid", seed=seed, failure_category="runtime_error",
                    execution="failed", validity="invalid", metrics={}),
        _ledger_row(6, "kept", seed=seed, structured_edit=edit, verify=verify_meta),
        _ledger_row(7, "discarded", seed=seed, failure_category="degraded_metric",
                    structured_edit=edit),
    ]
    # Failed attempt counted apart: an earlier infrastructure STOP with 2 sends and no trials.
    failed_events = [
        {"event_type": "llm_call_failed", "payload": {"seed": 1}},
        {"event_type": "llm_call_failed", "payload": {"seed": 2}},
    ]
    _write_attempt(tmp_path, roster, start, "L", attempt=1, ledger_rows=[],
                   a4_rows=[{"record": {"charges": {"llm_calls_used": 0}}}],
                   events=failed_events, status="INFRASTRUCTURE_STOP",
                   ended_on="stop", stop_class="service_lost", error="SidecarLost",
                   terminal_spending={"worker_runs": 0, "manager_requests": 2, "reconciled": True},
                   write_ledger=False)
    for arm in ("F", "X"):
        _write_attempt(tmp_path, roster, start, arm, ledger_rows=rows,
                       status="COMPLETE", ended_on="stop",
                       terminal_spending={"worker_runs": 7, "manager_requests": 0,
                                          "reconciled": True})
    _write_attempt(tmp_path, roster, start, "L", attempt=2, ledger_rows=rows,
                   status="COMPLETE", ended_on="stop",
                   terminal_spending={"worker_runs": 7, "manager_requests": 0,
                                      "reconciled": True})
    doc = EX.accounting_summary(roster, [tmp_path / "batch"], plan_text=PLAN_TEXT)
    row = next(r for r in doc["rows"] if r["task"] == "digits_mlp" and r["arm"] == "F")
    assert row["starts"] == 16 and row["present"] == 1 and row["early_ends"] == 1
    assert row["failures"] == 15 and row["failure_causes"] == {"campaign_absent": 15}
    assert row["trials"] == 7
    assert row["invalid_proposals"] == 1
    assert row["unparseable_proposals"] == 1
    assert row["rule_skips"] == 1 and row["value_skips"] == 1 and row["other_skips"] == 0
    assert row["training_failures"] == 1
    assert row["verify_runs"] == 4 and row["executed_runs"] == 3
    assert row["worker_runs"] == 7 and row["keeps"] == 1
    assert row["unused_budget"] == 13 and row["unused_manager_requests"] == 80
    assert row["ended_on"] == {"stop": 1}
    assert doc["totals"]["starts"] == 336 and doc["totals"]["present"] == 3
    assert doc["failed_attempts"]["totals"] == {
        "attempts": 1, "trials": 0, "worker_runs": 0, "manager_requests": 2,
        "verify_runs": 0, "keeps": 0}
    assert doc["failed_attempts"]["rows"][0]["task"] == "digits_mlp"
    assert doc["failed_attempts"]["rows"][0]["arm"] == "L"
    assert doc["stage_plan_row"]["id"] == "R1-B-4A-CONFIRMATION"

    # Planted reconciliation refusals: terminal spending vs ledger/events.
    def fresh(name):
        root = tmp_path / name
        for arm in ("F", "X"):
            _write_attempt(root, roster, start, arm, ledger_rows=rows,
                           status="COMPLETE", ended_on="stop",
                           terminal_spending={"worker_runs": 7, "manager_requests": 0,
                                              "reconciled": True})
        _write_attempt(root, roster, start, "L", ledger_rows=rows,
                       status="COMPLETE", ended_on="stop",
                       terminal_spending={"worker_runs": 7, "manager_requests": 0,
                                          "reconciled": True})
        return root / "batch"

    path = fresh("bad-runs")
    term_path = next(path.rglob("terminal.json"))
    term = json.loads(term_path.read_text())
    term["spending"]["worker_runs"] = 8
    term_path.write_text(json.dumps(term, sort_keys=True) + "\n")
    with pytest.raises(EX.ConfirmationExportError) as ei:
        EX.accounting_summary(roster, [path], plan_text=PLAN_TEXT)
    assert ei.value.code in ("worker_runs_mismatch", "worker_run_components_mismatch")

    path = fresh("bad-requests")
    term_path = next(path.rglob("terminal.json"))
    term = json.loads(term_path.read_text())
    term["spending"]["manager_requests"] = 1
    term_path.write_text(json.dumps(term, sort_keys=True) + "\n")
    with pytest.raises(EX.ConfirmationExportError) as ei:
        EX.accounting_summary(roster, [path], plan_text=PLAN_TEXT)
    assert ei.value.code == "manager_requests_mismatch"

    path = fresh("unreconciled")
    term_path = next(path.rglob("terminal.json"))
    term = json.loads(term_path.read_text())
    term["spending"]["reconciled"] = False
    term_path.write_text(json.dumps(term, sort_keys=True) + "\n")
    with pytest.raises(EX.ConfirmationExportError) as ei:
        EX.accounting_summary(roster, [path], plan_text=PLAN_TEXT)
    assert ei.value.code == "terminal_spending_unreconciled"


def test_accounting_cap_ends_and_complete_limits(tmp_path):
    roster = _roster()
    start = roster["starts"][0]
    # Complete at W=20 with 2 rule skips and 18 kept runs.
    rows = [_ledger_row(t, "skipped", skip_reason="rule_noop", worker_mode="control_plane",
                        execution="failed", validity="invalid", metrics={}) for t in range(1, 3)]
    rows += [_ledger_row(t, "kept", structured_edit={"symbol": "MAX_ITER", "old": "40",
                                                     "new": "100", "path": "train.py"})
             for t in range(3, 21)]
    _write_attempt(tmp_path, roster, start, "F", ledger_rows=rows, ended_on="worker_runs",
                   status="COMPLETE",
                   terminal_spending={"worker_runs": 18, "manager_requests": 20,
                                      "reconciled": True})
    # fix manager_requests source: two events with one send per event are not needed if a4 says 20
    path = tmp_path / "batch"
    term_path = next(path.rglob("terminal.json"))
    term = json.loads(term_path.read_text())
    # Deterministic scripted manager rows imply zero charged requests; set 0.
    term["spending"]["manager_requests"] = 0
    term_path.write_text(json.dumps(term, sort_keys=True) + "\n")
    # Reconcile fails: worker_runs 18 != W=20 for ended_on worker_runs.
    with pytest.raises(EX.ConfirmationExportError) as ei:
        EX.accounting_summary(roster, [path], plan_text=PLAN_TEXT)
    assert ei.value.code == "complete_budget_mismatch"
    # Add 2 executed rows to reach W=20 with 16 worker runs? W is runs, not trials.
    rows2 = rows + [_ledger_row(t, "kept") for t in range(21, 23)]
    _write_attempt(tmp_path, roster, start, "F", ledger_rows=rows2, ended_on="worker_runs",
                   status="COMPLETE",
                   terminal_spending={"worker_runs": 20, "manager_requests": 0,
                                      "reconciled": True})
    doc = EX.accounting_summary(roster, [path], plan_text=PLAN_TEXT)
    row = next(r for r in doc["rows"] if r["task"] == "digits_mlp" and r["arm"] == "F")
    assert row["complete"] == 1 and row["rule_skips"] == 2 and row["unused_budget"] == 0


# --------------------------------------------------------------------------- switches

def _switch_attempt(tmp_path, roster, start, arm, *, actions=None, decisions=None,
                    n_trials=3):
    seed = int(start["start_seed"])
    actions = actions or {}
    decisions = decisions or {}
    ledger = []
    a4 = []
    for t in range(1, n_trials + 1):
        d = decisions.get(t, "kept")
        ledger.append(_ledger_row(t, d, seed=seed,
                                  structured_edit={"symbol": "MAX_ITER", "old": "40",
                                                   "new": "100", "path": "train.py"}))
        for epoch in ("E0", "E1", "E2"):
            a4.append(_a4_row(t, epoch, actions.get((t, epoch), "continue"), arm=arm))
    return _write_attempt(tmp_path, roster, start, arm, ledger_rows=ledger, a4_rows=a4,
                          ended_on="no_fundable_candidate", status="COMPLETE",
                          terminal_spending={"worker_runs": n_trials,
                                             "manager_requests": 0, "reconciled": True})


def test_switch_summary_directions_shadow_and_pair_check(tmp_path):
    roster = _roster()
    starts = roster["starts"]
    # 1: F runs, X skips at trial 2 E1, then a later decision difference.
    s1 = starts[0]
    _switch_attempt(tmp_path, roster, s1, "F")
    _switch_attempt(tmp_path, roster, s1, "X",
                    actions={(2, "E1"): "skip"},
                    decisions={2: "discarded", 3: "skipped"})
    _set_terminal_runs(tmp_path, s1, "X", 2)
    # 2: reverse action direction.
    s2 = starts[1]
    _switch_attempt(tmp_path, roster, s2, "F")
    _switch_attempt(tmp_path, roster, s2, "X")
    # rewrite the pair via full custom actions: F skips, X runs at trial 2 E1
    for arm, act in (("F", "skip"), ("X", "continue")):
        adir = tmp_path / "batch" / "attempts" / s2["campaign_id"] / arm / "attempt-01"
        cdir = adir / "chunk" / "campaigns" / s2["campaign_id"]
        a4 = [json.loads(l) for l in (cdir / "a4_ledger.jsonl").read_text().splitlines() if l.strip()]
        for row in a4:
            if row["record"]["randomization"]["request_index"] == 2 and row["record"]["randomization"]["epoch"] == "E1":
                row["record"]["randomization"]["action_selected"] = act
        (cdir / "a4_ledger.jsonl").write_text(_jsonl(a4))
    # rewrite decisions so F trial2 skipped, X kept for the action divergence to be clean
    for arm, dec in (("F", "skipped"), ("X", "kept")):
        adir = tmp_path / "batch" / "attempts" / s2["campaign_id"] / arm / "attempt-01"
        cdir = adir / "chunk" / "campaigns" / s2["campaign_id"]
        rows = [json.loads(l) for l in (cdir / "ledger.jsonl").read_text().splitlines() if l.strip()]
        for row in rows:
            if row["budget_index"] == 2:
                row["decision"] = dec
                if dec == "skipped":
                    row["worker_mode"] = "control_plane"
        (cdir / "ledger.jsonl").write_text(_jsonl(rows))
    _set_terminal_runs(tmp_path, s2, "F", 2)
    # 3: keep-vs-discard direction with equal actions.
    s3 = starts[2]
    _switch_attempt(tmp_path, roster, s3, "F")
    _switch_attempt(tmp_path, roster, s3, "X", decisions={2: "discarded"})
    # 4: discard-vs-keep reverse.
    s4 = starts[3]
    _switch_attempt(tmp_path, roster, s4, "F", decisions={2: "discarded"})
    _switch_attempt(tmp_path, roster, s4, "X")
    # 5: agree throughout.
    s5 = starts[4]
    _switch_attempt(tmp_path, roster, s5, "F")
    _switch_attempt(tmp_path, roster, s5, "X")
    doc = EX.switch_summary(roster, [tmp_path / "batch"], plan_text=PLAN_TEXT)
    ov = doc["overall"]
    assert ov["roster_starts"] == 112 and ov["denominator"] == 5
    assert ov["incomplete_starts"] == 0 and ov["unpaired_starts"] == 107
    assert ov["denominator"] + ov["incomplete_starts"] + ov["unpaired_starts"] == ov["roster_starts"]
    assert ov["agree_throughout"] == 1
    assert ov["first_difference"]["F_runs_X_skips"] == 1
    assert ov["first_difference"]["F_skips_X_runs"] == 1
    assert ov["first_difference"]["F_keeps_X_discards"] == 1
    assert ov["first_difference"]["F_discards_X_keeps"] == 1
    assert sum(ov["first_difference"].values()) + ov["agree_throughout"] == 5
    # s1's first difference is trial2 E1: the same trial's necessary decision difference
    # is not a later trial; only trial3 has a later difference, counted once.
    assert ov["later_differences"] == 1 and ov["starts_with_later_differences"] == 1
    assert doc["by_task"]["digits_mlp"]["denominator"] == 5
    assert "incomplete_starts" in doc["definitions"]
    assert "histories differ from the first difference onward" in doc["definitions"]["later_differences"]

    # Planted pair-check mismatch refuses the switch export with the pair-check code.
    bad = tmp_path / "badpair"
    sbad = starts[5]
    _switch_attempt(bad, roster, sbad, "F")
    _switch_attempt(bad, roster, sbad, "X")
    cdir = bad / "batch" / "attempts" / sbad["campaign_id"] / "X" / "attempt-01" / "chunk" / "campaigns" / sbad["campaign_id"]
    a4 = [json.loads(l) for l in (cdir / "a4_ledger.jsonl").read_text().splitlines() if l.strip()]
    a4[0]["record"]["prefix_sha256"] = "e" * 64
    (cdir / "a4_ledger.jsonl").write_text(_jsonl(a4))
    with pytest.raises(EX.ConfirmationExportError) as ei:
        EX.switch_summary(roster, [bad / "batch"], plan_text=PLAN_TEXT)
    assert ei.value.code == "switch_history_mismatch"


def test_switch_later_differences_counts_later_trials_once(tmp_path):
    roster = _roster()
    start = roster["starts"][0]
    seed = int(start["start_seed"])
    edit = {"symbol": "MAX_ITER", "old": "40", "new": "100", "path": "train.py"}
    f_rows = [_ledger_row(t, "kept", seed=seed, structured_edit=edit) for t in range(1, 5)]
    x_rows = [_ledger_row(1, "kept", seed=seed, structured_edit=edit)]
    x_rows += [_ledger_row(t, "skipped", seed=seed, worker_mode="control_plane",
                           skip_reason="rule_noop", execution="failed", validity="invalid",
                           metrics={}) for t in range(2, 5)]
    # F runs all trials; X skips E1 from trial2 on.  Trial3 and trial4 each have both
    # an action difference and a decision difference, and must each count once.
    a4_f = [_a4_row(t, e, "continue", arm="F") for t in range(1, 5)
            for e in ("E0", "E1", "E2")]
    a4_x = []
    for t in range(1, 5):
        for e in ("E0", "E1", "E2"):
            a4_x.append(_a4_row(t, e, "skip" if (t >= 2 and e == "E1") else "continue", arm="X"))
    _write_attempt(tmp_path, roster, start, "F", ledger_rows=f_rows, a4_rows=a4_f,
                   ended_on="no_fundable_candidate", status="COMPLETE")
    _write_attempt(tmp_path, roster, start, "X", ledger_rows=x_rows, a4_rows=a4_x,
                   ended_on="no_fundable_candidate", status="COMPLETE")
    doc = EX.switch_summary(roster, [tmp_path / "batch"], plan_text=PLAN_TEXT)
    ov = doc["overall"]
    assert ov["denominator"] == 1 and ov["agree_throughout"] == 0
    assert ov["first_difference"]["F_runs_X_skips"] == 1
    assert ov["later_differences"] == 2
    assert ov["starts_with_later_differences"] == 1


def test_switch_incomplete_start_outside_denominator(tmp_path):
    roster = _roster()
    starts = roster["starts"]
    edit = {"symbol": "MAX_ITER", "old": "40", "new": "100", "path": "train.py"}
    # Complete pair at start 0.
    for arm in ("F", "X"):
        _write_attempt(tmp_path, roster, starts[0], arm,
                       ledger_rows=[_ledger_row(1, "kept", seed=starts[0]["start_seed"],
                                                structured_edit=edit)],
                       ended_on="no_fundable_candidate", status="COMPLETE")
    # Start 1: F ended as a documented STOP (not COMPLETE); X is complete.  The pair check
    # passes, but the start belongs to incomplete_starts, not the denominator.
    rows = [_ledger_row(1, "kept", seed=starts[1]["start_seed"], structured_edit=edit)]
    _write_attempt(tmp_path, roster, starts[1], "F", ledger_rows=rows, ended_on="stop",
                   status="STOP", stop_class="limit_hit", error="WorkerLimitHit")
    _write_attempt(tmp_path, roster, starts[1], "X", ledger_rows=rows,
                   ended_on="no_fundable_candidate", status="COMPLETE")
    doc = EX.switch_summary(roster, [tmp_path / "batch"], plan_text=PLAN_TEXT)
    ov = doc["overall"]
    assert ov["denominator"] == 1 and ov["incomplete_starts"] == 1
    assert ov["unpaired_starts"] == 110
    assert ov["denominator"] + ov["incomplete_starts"] + ov["unpaired_starts"] == ov["roster_starts"]
    task = starts[0]["task"]
    slot = doc["by_task"][task]
    assert slot["denominator"] == 1 and slot["incomplete_starts"] == 1
    assert slot["agree_throughout"] == 1
    assert ov["agree_throughout"] + sum(ov["first_difference"].values()) == ov["denominator"]


# --------------------------------------------------------------------------- exposure

def test_extract_opportunities_and_exposure_summary(tmp_path):
    roster = _roster()
    start = roster["starts"][0]  # digits_mlp
    seed = start["start_seed"]
    edit1 = {"symbol": "MAX_ITER", "old": "40", "new": "100", "path": "train.py"}
    edit2 = {"symbol": "ALPHA", "old": "1e-4", "new": "1e-5", "path": "train.py"}
    edit3 = {"symbol": "BATCH_SIZE", "old": "64", "new": "32", "path": "train.py"}
    rows = [
        _ledger_row(1, "kept", seed=seed, structured_edit=edit1),
        _ledger_row(2, "discarded", seed=seed, structured_edit=edit2),
        _ledger_row(3, "skipped", seed=seed, worker_mode="control_plane",
                    skip_reason="prior_no_gain", structured_edit=edit3,
                    execution="failed", validity="invalid", metrics={}),
    ]
    final_cfg = features.apply_edit({"train.py": "MAX_ITER = 40\nALPHA = 1e-4\n"}, edit1)
    for arm in ("F", "X"):
        _write_attempt(tmp_path, roster, start, arm, ledger_rows=rows,
                       ended_on="stop", status="COMPLETE", final_config=final_cfg,
                       terminal_spending={"worker_runs": 2, "manager_requests": 0,
                                          "reconciled": True})
    opportunities = EX.extract_opportunities(roster, [tmp_path / "batch"], arms=("F", "X"),
                                             plan_text=PLAN_TEXT)
    assert len(opportunities) == 6
    assert set(opportunities[0]) == {"proposal_id", "arm", "node", "prompt", "decision",
                                     "skipped", "root_id"}
    # Active configuration replay: t2 sees MAX_ITER=100, t3 sees the same incumbent.
    by_id = {r["proposal_id"]: r for r in opportunities}
    t1 = by_id[f"{start['campaign_id']}:F:t1"]["prompt"]["state"]
    t2 = by_id[f"{start['campaign_id']}:F:t2"]["prompt"]["state"]
    assert "ALPHA=0.0001, MAX_ITER=40" in t1
    assert "ALPHA=0.0001, MAX_ITER=100" in t2
    assert "Edit: MAX_ITER: 40 -> 100 (file train.py)" in \
        by_id[f"{start['campaign_id']}:F:t1"]["prompt"]["proposal"]

    # Build a keys-only map with: t1 exact; t2's edit under another config (same_task_edit_other_config);
    # t3 neither.
    train_inst = p3_split.load(p3_split.V2_PATH)["t0"]["nodes"]["digits_mlp"]["train"][0]
    dev_inst = p3_split.load(p3_split.V2_PATH)["t0"]["nodes"]["digits_mlp"]["dev"][0]
    r1 = {"proposal_id": "syn:t1", "instance": train_inst, "node": "digits_mlp",
          "prompt": by_id[f"{start['campaign_id']}:F:t1"]["prompt"]}
    p2 = copy.deepcopy(by_id[f"{start['campaign_id']}:F:t2"]["prompt"])
    p2["state"] = p2["state"].replace("ALPHA=0.0001, MAX_ITER=100", "ALPHA=0.0001, MAX_ITER=40")
    r2 = {"proposal_id": "syn:t2", "instance": dev_inst, "node": "digits_mlp", "prompt": p2}
    ipath = tmp_path / "inputs.jsonl"
    raw = _jsonl([r1, r2]).encode()
    ipath.write_bytes(raw)
    map_doc = EM.build_map([("synthetic", str(ipath), _sha(raw))])
    summary = EX.exposure_summary(roster, [tmp_path / "batch"], map_doc=map_doc,
                                  arms=("F", "X"), plan_text=PLAN_TEXT)
    for arm in ("F", "X"):
        tot = summary["totals"][arm]
        assert tot["exact"] == {"offers": 1, "skips": 0, "runs": 1, "keeps": 1}
        assert tot["same_task_edit_other_config"] == {"offers": 1, "skips": 0, "runs": 1, "keeps": 0}
        assert tot["neither"] == {"offers": 1, "skips": 1, "runs": 0, "keeps": 0}
    assert summary["reconciliation"]["offers"] == 6
    assert summary["reconciliation"]["a4_exposure_map_classify_checked"] is True

    # Extractor output is accepted by a4_exposure_map classify and matches the summary offers.
    opp_path = tmp_path / "opportunities.jsonl"
    map_path = tmp_path / "map.json"
    map_raw = json.dumps(map_doc, indent=1, sort_keys=True).encode() + b"\n"
    map_path.write_bytes(map_raw)
    from r1.c3 import a4_confirmation_exports as EX2
    opp_sha = EX2._write_jsonl_exclusive(opp_path, opportunities)
    classified = tmp_path / "classified.json"
    rc = EM.main(["classify", "--map", str(map_path),
                  "--expected-map-sha256", _sha(map_raw), "--opportunities", str(opp_path),
                  "--expected-sha256", opp_sha, "--out", str(classified)])
    assert rc == 0
    out = json.loads(classified.read_text())
    for arm in ("F", "X"):
        for cls in EM.CLASSES:
            assert out["arms"][arm]["totals"][cls] == summary["totals"][arm][cls]["offers"]

    # A map file digest mismatch refuses with the existing fixed code.
    bad_map = tmp_path / "badmap.json"
    bad_map.write_bytes(map_raw)
    bad_out = tmp_path / "bad-classified.json"
    rc = EM.main(["classify", "--map", str(bad_map), "--expected-map-sha256", "0" * 64,
                  "--opportunities", str(opp_path), "--expected-sha256", opp_sha,
                  "--out", str(bad_out)])
    assert rc == 2 and not bad_out.exists()


def test_exposure_replays_kept_edits_and_refuses_mismatch(tmp_path):
    roster = _roster()
    start = roster["starts"][0]
    seed = int(start["start_seed"])
    edit1 = {"symbol": "MAX_ITER", "old": "40", "new": "100", "path": "train.py"}
    start_cfg = {"train.py": "MAX_ITER = 40\nALPHA = 1e-4\n"}
    final_cfg = features.apply_edit(start_cfg, edit1)

    def fresh(name):
        root = tmp_path / name
        rows = [_ledger_row(1, "kept", seed=seed, structured_edit=edit1)]
        for arm in ("F", "X"):
            _write_attempt(root, roster, start, arm, ledger_rows=rows,
                           ended_on="stop", status="COMPLETE", final_config=final_cfg)
        return root

    def map_doc_for(root):
        opps = EX.extract_opportunities(roster, [root / "batch"], arms=("F", "X"),
                                       plan_text=PLAN_TEXT)
        inst = p3_split.load(p3_split.V2_PATH)["t0"]["nodes"]["digits_mlp"]["train"][0]
        raw = (json.dumps({"proposal_id": "replay:t", "instance": inst,
                           "node": start["task"], "prompt": opps[0]["prompt"]},
                          sort_keys=True, separators=(",", ":")) + "\n").encode()
        ipath = root / "inputs.jsonl"
        ipath.write_bytes(raw)
        return EM.build_map([("replay_train", str(ipath), _sha(raw))])

    root = fresh("valid")
    map_doc = map_doc_for(root)
    summary = EX.exposure_summary(roster, [root / "batch"], map_doc=map_doc,
                                  arms=("F", "X"), plan_text=PLAN_TEXT)
    assert summary["reconciliation"]["offers"] == 2

    def ledger_path(where, arm="F"):
        return (where / "batch" / "attempts" / start["campaign_id"] / arm / "attempt-01"
                / "chunk" / "campaigns" / start["campaign_id"] / "ledger.jsonl")

    # Plant 1: one kept edit dropped (decision no longer kept, so replay skips it).
    dropped = fresh("dropped")
    doc = map_doc_for(dropped)
    path = ledger_path(dropped)
    rows = [json.loads(x) for x in path.read_text().splitlines() if x.strip()]
    assert rows[0]["decision"] == "kept"
    rows[0]["decision"] = "discarded"
    path.write_text(_jsonl(rows))
    with pytest.raises(EX.ConfirmationExportError) as ei:
        EX.exposure_summary(roster, [dropped / "batch"], map_doc=doc,
                            arms=("F", "X"), plan_text=PLAN_TEXT)
    assert ei.value.code == "exposure_replay_mismatch"

    # Plant 2: one kept edit changed (new value differs from the final snapshot).
    changed = fresh("changed")
    doc = map_doc_for(changed)
    path = ledger_path(changed)
    rows = [json.loads(x) for x in path.read_text().splitlines() if x.strip()]
    rows[0]["extra"]["manager"]["structured_edit"]["new"] = "101"
    path.write_text(_jsonl(rows))
    with pytest.raises(EX.ConfirmationExportError) as ei:
        EX.exposure_summary(roster, [changed / "batch"], map_doc=doc,
                            arms=("F", "X"), plan_text=PLAN_TEXT)
    assert ei.value.code == "exposure_replay_mismatch"


def test_load_accepted_sorts_attempts_before_gap_check(tmp_path, monkeypatch):
    roster = _roster()
    start = roster["starts"][0]
    seed = int(start["start_seed"])
    edit = {"symbol": "MAX_ITER", "old": "40", "new": "100", "path": "train.py"}
    failed_dir, _ = _write_attempt(
        tmp_path, roster, start, "F", attempt=1, ledger_rows=[], write_ledger=False,
        ended_on="stop", status="INFRASTRUCTURE_STOP", stop_class="service_lost",
        error="SidecarLost", terminal_spending={"worker_runs": 0, "manager_requests": 0,
                                                "reconciled": True})
    final_cfg = features.apply_edit({"train.py": "MAX_ITER = 40\nALPHA = 1e-4\n"}, edit)
    ok_dir, _ = _write_attempt(
        tmp_path, roster, start, "F", attempt=2,
        ledger_rows=[_ledger_row(1, "kept", seed=seed, structured_edit=edit)],
        ended_on="stop", status="COMPLETE", final_config=final_cfg)
    t1 = failed_dir / "terminal.json"
    t2 = ok_dir / "terminal.json"
    monkeypatch.setattr(EX, "_discover_terminals", lambda paths: [t2, t1])
    loaded = EX._load_accepted([tmp_path / "batch"], roster)
    key = (start["campaign_id"], "F")
    assert loaded["accepted"][key]["attempt"] == 2
    assert len(loaded["failed_attempts"]) == 1
    assert loaded["failed_attempts"][0]["attempt"] == 1
