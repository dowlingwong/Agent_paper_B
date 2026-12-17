"""Released §4A confirmation exports (local/20261217-43, tier 2).

Three aggregate exports of the accepted §4A confirmation attempts, written before
any outcome exists: accounting by task/arm/cause, F versus X switch counts over the
common prefix, and training-exposure strata by task/arm and frozen map class.  The
opportunity extractor writes the JSONL input for ``r1.c3.a4_exposure_map classify``.

Every export reads campaign records only after the frozen confirmation analysis's
PLAN-row guard passes (``a4_confirmation_analysis.require_stage_plan_row`` /
``check_stage_plan_row_text``); each writes one file exclusively.  Public refusals
carry fixed codes only; no campaign outcome value appears in a message or log.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
from typing import Any, Mapping, Sequence

from r1.c3 import a4_campaign_runner as R
from r1.c3 import a4_confirmation_analysis as CA
from r1.c3 import a4_confirmation_roster as CR
from r1.c3 import a4_exposure_map as EM
from r1.c3 import a4_pair_check as PC
from r1.c3 import features
from r1.c3.d3 import adapter as A
from r1.c3.d3.snapshots import config_sha256
from r1.c3.train import serialize as S
from r1.c3.train.types import BIN_OPTIONS, QUESTION

ACCOUNTING_SCHEMA = "paperb_a4_confirmation_accounting/v1"
SWITCH_SCHEMA = "paperb_a4_confirmation_switches/v1"
EXPOSURE_SCHEMA = "paperb_a4_confirmation_exposure/v1"

TASKS = tuple(CA.TASKS)
ARMS = tuple(CA.ARMS)
PRIMARY_ARMS = ("F", "X")
CLASSES = tuple(EM.CLASSES)
SWITCH_DIRECTIONS = (
    "F_runs_X_skips",
    "F_skips_X_runs",
    "F_keeps_X_discards",
    "F_discards_X_keeps",
    "other_action_difference",
    "other_decision_difference",
)
RULE_SKIP_REASONS = ("rule_noop", "rule_duplicate")
VALUE_SKIP_REASONS = ("prior_no_gain",)
W = int(A.W)
LLM_CAP = int(A.LLM_CAP)

REFUSAL_CODES = frozenset({
    "accounting_row_reconciliation_failed",
    "attempt_identity_invalid",
    "attempt_records_missing",
    "attempt_history_incomplete",
    "attempt_outside_roster",
    "a4_ledger_unreadable",
    "budget_limit_mismatch",
    "complete_budget_mismatch",
    "duplicate_attempt_number",
    "duplicate_terminal",
    "events_unreadable",
    "exposure_classify_mismatch",
    "exposure_offer_reconciliation_failed",
    "exposure_replay_mismatch",
    "final_snapshot_invalid",
    "input_unavailable",
    "ledger_index_invalid",
    "ledger_unreadable",
    "manifest_identity_mismatch",
    "manifest_unavailable",
    "manager_requests_mismatch",
    "opportunity_edit_invalid",
    "opportunity_kept_edit_invalid",
    "opportunity_kept_edit_missing",
    "opportunity_prompt_invalid",
    "output_exists",
    "output_write_failed",
    "roster_invalid",
    "superseded_attempt_complete",
    "superseded_attempt_not_retryable",
    "switch_pair_check_failed",
    "terminal_identity_mismatch",
    "terminal_invalid",
    "terminal_spending_unreconciled",
    "worker_run_components_mismatch",
    "worker_runs_mismatch",
})


REFUSAL_CODES = frozenset(REFUSAL_CODES) | frozenset(
    {"switch_" + code for code in PC.PUBLIC_FAILURE_CODES}) | frozenset({"switch_pair_check_failed"})


class ConfirmationExportError(ValueError):
    """A fixed-code refusal of an export or its input records."""

    def __init__(self, code: str):
        self.code = str(code) if str(code) in REFUSAL_CODES else "input_unavailable"
        super().__init__(self.code)


def _err(code: str) -> ConfirmationExportError:
    return ConfirmationExportError(code)


# --------------------------------------------------------------------------- plan guard / writing

def _stage_plan_row(*, plan_text: str | None = None, repo_root: Path | str | None = None) -> dict[str, Any]:
    """The same PLAN §10 guard as the frozen confirmation analysis."""
    if plan_text is not None:
        row = CA.check_stage_plan_row_text(plan_text)
        row["source"] = "supplied_text"
        return row
    row = CA.require_stage_plan_row(repo_root)
    row["source"] = "committed_HEAD"
    return row


def _write_exclusive(path: Path | str, raw: bytes) -> str:
    out = Path(path)
    try:
        out.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        fd = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError as exc:
        raise _err("output_exists") from exc
    except OSError as exc:
        raise _err("output_write_failed") from exc
    try:
        view = memoryview(raw)
        while view:
            try:
                n = os.write(fd, view)
            except OSError as exc:
                raise _err("output_write_failed") from exc
            if n <= 0:
                raise _err("output_write_failed")
            view = view[n:]
        try:
            os.fsync(fd)
        except OSError as exc:
            raise _err("output_write_failed") from exc
    finally:
        os.close(fd)
    return hashlib.sha256(raw).hexdigest()


def _write_json_exclusive(path: Path | str, doc: Mapping[str, Any]) -> str:
    raw = (json.dumps(doc, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    return _write_exclusive(path, raw)


def _write_jsonl_exclusive(path: Path | str, rows: Sequence[Mapping[str, Any]]) -> str:
    raw = b"".join((json.dumps(r, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()
                   for r in rows)
    return _write_exclusive(path, raw)


# --------------------------------------------------------------------------- accepted attempts

def _strict_json(path: Path, what: str) -> dict[str, Any]:
    try:
        return PC._read_json(path, what)
    except (PC.PairCheckError, OSError) as exc:
        raise _err("input_unavailable") from exc


def _sha256_file(path: Path) -> str:
    try:
        h = hashlib.sha256()
        with path.open("rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()
    except OSError as exc:
        raise _err("input_unavailable") from exc


def _discover_terminals(paths: Sequence[Path | str]) -> list[Path]:
    found: list[Path] = []
    for item in paths:
        p = Path(item)
        if not p.exists():
            raise _err("input_unavailable")
        if (p / "terminal.json").is_file():
            found.append(p / "terminal.json")
        elif (p / "attempts").is_dir():
            found.extend(sorted((p / "attempts").rglob("terminal.json")))
        elif p.is_dir():
            found.extend(sorted(p.rglob("terminal.json")))
        else:
            raise _err("attempt_records_missing")
    unique = sorted({str(x.resolve()): x.resolve() for x in found}.values())
    if not unique:
        raise _err("attempt_records_missing")
    return unique


def _manifest_doc(terminal: Mapping[str, Any], *, arm: str, campaign_id: str,
                  task: str, start_seed: int) -> dict[str, Any]:
    mpath = terminal.get("manifest_path")
    msha = terminal.get("manifest_sha256")
    if not isinstance(mpath, str) or not mpath or not isinstance(msha, str) or len(msha) != 64 \
            or any(c not in "0123456789abcdef" for c in msha):
        raise _err("manifest_unavailable")
    path = Path(mpath)
    if not path.is_file() or _sha256_file(path) != msha:
        raise _err("manifest_identity_mismatch")
    doc = _strict_json(path, "manifest")
    a4 = doc.get("a4") if isinstance(doc, Mapping) else None
    start = a4.get("start") if isinstance(a4, Mapping) else None
    if not isinstance(a4, Mapping) or not isinstance(start, Mapping) or a4.get("arm") != arm \
            or start.get("campaign_id") != campaign_id or start.get("task") != task \
            or start.get("start_seed") != start_seed:
        raise _err("manifest_identity_mismatch")
    if not isinstance(doc.get("d3"), Mapping):
        raise _err("manifest_identity_mismatch")
    return doc


def _campaign_dir(attempt_dir: Path, terminal: Mapping[str, Any], campaign_id: str) -> Path:
    cdir = terminal.get("campaign_dir")
    path = Path(cdir) if isinstance(cdir, str) and cdir else \
        attempt_dir / "chunk" / "campaigns" / campaign_id
    if not path.is_dir():
        raise _err("attempt_records_missing")
    return path


def _final_snapshot(cdir: Path) -> dict[str, Any]:
    path = cdir / "snapshots" / "final.json"
    if not path.is_file():
        raise _err("final_snapshot_invalid")
    doc = _strict_json(path, "final snapshot")
    if not isinstance(doc, Mapping) or not isinstance(doc.get("start_config"), Mapping):
        raise _err("final_snapshot_invalid")
    return doc


def _reconcile_attempt(attempt_dir: Path, terminal: Mapping[str, Any], *,
                       roster_start: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """Validate one attempt and reconcile its counts against terminal spending."""
    if terminal.get("schema") != R.TERMINAL_SCHEMA:
        raise _err("terminal_invalid")
    attempt = terminal.get("attempt")
    campaign_id = terminal.get("campaign_id")
    arm = terminal.get("arm")
    task = terminal.get("task")
    start_seed = terminal.get("start_seed")
    if type(attempt) is not int or attempt < 1 or not isinstance(campaign_id, str) or not campaign_id \
            or arm not in ARMS or task not in TASKS or type(start_seed) is not int:
        raise _err("attempt_identity_invalid")
    if roster_start is not None:
        if roster_start.get("campaign_id") != campaign_id or roster_start.get("task") != task \
                or roster_start.get("start_seed") != start_seed \
                or arm not in (roster_start.get("arm_order") or []):
            raise _err("terminal_identity_mismatch")
    manifest = _manifest_doc(terminal, arm=arm, campaign_id=campaign_id,
                             task=task, start_seed=start_seed)
    cdir = _campaign_dir(attempt_dir, terminal, campaign_id)
    spending = terminal.get("spending")
    if not isinstance(spending, Mapping) or spending.get("reconciled") is not True \
            or terminal.get("spending_reconciled") is not True:
        raise _err("terminal_spending_unreconciled")
    term_runs = spending.get("worker_runs")
    term_req = spending.get("manager_requests")
    if type(term_runs) is not int or term_runs < 0 or type(term_req) is not int or term_req < 0:
        raise _err("terminal_spending_unreconciled")

    # Records.  Missing files are refused: the export reconciles against all three streams.
    ledger_path = cdir / "ledger.jsonl"
    a4_path = cdir / "a4_ledger.jsonl"
    events_path = cdir / "events.jsonl"
    status_value = terminal.get("status")
    zero_failed = status_value != "COMPLETE" and term_runs == 0 and term_req == 0
    if ledger_path.is_file():
        try:
            raw_ledger = PC._jsonl(ledger_path, "campaign ledger")
        except PC.PairCheckError as exc:
            raise _err("ledger_unreadable") from exc
    elif status_value != "COMPLETE" and term_runs == 0:
        raw_ledger = []
    else:
        raise _err("attempt_records_missing")
    if a4_path.is_file():
        try:
            a4_rows = PC._jsonl(a4_path, "a4 ledger")
        except PC.PairCheckError as exc:
            raise _err("a4_ledger_unreadable") from exc
    elif zero_failed:
        a4_rows = []
    else:
        raise _err("attempt_records_missing")
    if events_path.is_file():
        try:
            events = PC._jsonl(events_path, "campaign events")
        except PC.PairCheckError as exc:
            raise _err("events_unreadable") from exc
    elif zero_failed:
        events = []
    else:
        raise _err("attempt_records_missing")

    ledger: list[dict[str, Any]] = []
    seen: set[int] = set()
    for row in raw_ledger:
        if not isinstance(row, Mapping):
            raise _err("ledger_index_invalid")
        b = row.get("budget_index")
        if type(b) is not int or b < 1 or b in seen:
            raise _err("ledger_index_invalid")
        seen.add(b)
        ledger.append(dict(row))
    ledger.sort(key=lambda r: int(r["budget_index"]))
    if [int(r["budget_index"]) for r in ledger] != list(range(1, len(ledger) + 1)):
        raise _err("ledger_index_invalid")

    for row in ledger:
        if "decision" not in row or not isinstance(row.get("decision"), str):
            raise _err("ledger_unreadable")
    if any(not isinstance(row, Mapping) for row in a4_rows):
        raise _err("a4_ledger_unreadable")

    ledger_runs = sum(PC._charged_runs_of(row) for row in ledger)
    if term_runs != ledger_runs:
        raise _err("worker_runs_mismatch")
    worker_event_types = ("worker_finished", "decision_made", "control_decision")
    if any(ev.get("event_type") in worker_event_types for ev in events):
        event_runs = PC._event_worker_runs(events)
        if term_runs != event_runs:
            raise _err("worker_runs_mismatch")
    event_req = PC._event_sends(events)
    a4_req = PC._a4_request_source(a4_rows, events)
    if term_req != event_req:
        raise _err("manager_requests_mismatch")
    if a4_req is not None:
        if a4_req != term_req:
            raise _err("manager_requests_mismatch")
    elif term_req != 0:
        raise _err("manager_requests_mismatch")

    w_limit = terminal.get("W", W)
    l_limit = terminal.get("llm_cap", LLM_CAP)
    if type(w_limit) is not int or w_limit != W or type(l_limit) is not int or l_limit != LLM_CAP:
        raise _err("budget_limit_mismatch")
    if term_runs > W or term_req > LLM_CAP:
        raise _err("budget_limit_mismatch")

    status = terminal.get("status")
    final = None
    if (cdir / "snapshots" / "final.json").is_file():
        final = _final_snapshot(cdir)
    ended_on = final.get("ended_on") if isinstance(final, Mapping) else None
    if status == "COMPLETE":
        if not isinstance(final, Mapping):
            raise _err("final_snapshot_invalid")
        if ended_on == "worker_runs":
            if term_runs != W:
                raise _err("complete_budget_mismatch")
            outcome = "complete"
        elif ended_on == "llm_call_cap":
            if term_req != LLM_CAP or term_runs >= W:
                raise _err("complete_budget_mismatch")
            outcome = "cap_ends"
        elif ended_on in ("stop", "no_fundable_candidate"):
            outcome = "early_ends"
        else:
            raise _err("complete_budget_mismatch")
    else:
        if final is not None and ended_on == "worker_runs":
            raise _err("terminal_spending_unreconciled")
        outcome = "failures"

    executed_runs = sum(1 for row in ledger if PC._executed_row(row))
    verify_runs = sum(PC._charged_runs_of(row) - (1 if PC._executed_row(row) else 0)
                      for row in ledger)
    if verify_runs < 0 or verify_runs % 2 != 0 or term_runs != executed_runs + verify_runs:
        raise _err("worker_run_components_mismatch")

    invalid_proposals = unparseable_proposals = training_failures = 0
    rule_skips = value_skips = other_skips = keeps = 0
    for row in ledger:
        decision = PC._norm_decision(row.get("decision"))
        extra = row.get("extra") if isinstance(row.get("extra"), Mapping) else {}
        manager = extra.get("manager") if isinstance(extra.get("manager"), Mapping) else {}
        control = extra.get("control") if isinstance(extra.get("control"), Mapping) else {}
        if decision == "keep":
            keeps += 1
        elif decision == "skipped":
            reason = control.get("skip_reason")
            if reason in RULE_SKIP_REASONS:
                rule_skips += 1
            elif reason in VALUE_SKIP_REASONS:
                value_skips += 1
            else:
                other_skips += 1
        elif decision == "invalid":
            failure_category = row.get("failure_category")
            structured = manager.get("structured_edit")
            if failure_category == "proposal_precondition_failed" and structured is None:
                unparseable_proposals += 1
            elif failure_category in ("proposal_precondition_failed", "edit_failed"):
                invalid_proposals += 1
            elif not PC._executed_row(row):
                invalid_proposals += 1
            else:
                training_failures += 1

    unused_worker_runs = W - term_runs
    unused_manager_requests = LLM_CAP - term_req
    return {
        "attempt_dir": str(attempt_dir),
        "campaign_dir": str(cdir),
        "attempt": attempt,
        "campaign_id": campaign_id,
        "task": task,
        "arm": arm,
        "start_seed": start_seed,
        "manifest": manifest,
        "terminal": dict(terminal),
        "ledger": ledger,
        "a4_rows": a4_rows,
        "events": events,
        "final": final,
        "status": str(status),
        "outcome": outcome,
        "ended_on": ended_on,
        "stop_class": terminal.get("stop_class"),
        "trials": len(ledger),
        "executed_runs": executed_runs,
        "verify_runs": verify_runs,
        "invalid_proposals": invalid_proposals,
        "unparseable_proposals": unparseable_proposals,
        "training_failures": training_failures,
        "rule_skips": rule_skips,
        "value_skips": value_skips,
        "other_skips": other_skips,
        "keeps": keeps,
        "worker_runs": term_runs,
        "manager_requests": term_req,
        "unused_worker_runs": unused_worker_runs,
        "unused_manager_requests": unused_manager_requests,
        "trials_ledger": ledger,
    }


def _load_accepted(paths: Sequence[Path | str], roster: Mapping[str, Any]) -> dict[str, Any]:
    """Discover attempts, group by campaign/arm and reconcile every accepted/failed attempt."""
    roster_report = CR.check_confirmation_roster(roster)
    starts = {str(s["campaign_id"]): s for s in roster["starts"]}
    attempts_by_key: dict[tuple[str, str], list[tuple[int, Path, Mapping[str, Any]]]] = {}
    for terminal_path in _discover_terminals(paths):
        terminal = _strict_json(terminal_path, "terminal")
        cid = terminal.get("campaign_id")
        arm = terminal.get("arm")
        attempt = terminal.get("attempt")
        if not isinstance(cid, str) or cid not in starts or arm not in ARMS \
                or type(attempt) is not int or attempt < 1:
            raise _err("attempt_outside_roster")
        start = starts[cid]
        if terminal.get("task") != start["task"] or terminal.get("start_seed") != start["start_seed"] \
                or arm not in (start.get("arm_order") or []):
            raise _err("attempt_identity_invalid")
        key = (cid, arm)
        attempts_by_key.setdefault(key, []).append((attempt, terminal_path.parent, terminal))

    accepted: dict[tuple[str, str], dict[str, Any]] = {}
    failed: list[dict[str, Any]] = []
    for key, entries in attempts_by_key.items():
        entries.sort(key=lambda x: x[0])
        nums = [e[0] for e in entries]
        if len(nums) != len(set(nums)):
            raise _err("duplicate_attempt_number")
        if nums != list(range(1, nums[-1] + 1)):
            raise _err("attempt_history_incomplete")
        cid, arm = key
        start = starts[cid]
        for num, adir, term in entries:
            rec = _reconcile_attempt(adir, term, roster_start=start)
            if num < nums[-1]:
                if term.get("status") == "COMPLETE":
                    raise _err("superseded_attempt_complete")
                if term.get("status") != "INFRASTRUCTURE_STOP":
                    raise _err("superseded_attempt_not_retryable")
                rec["superseded_by"] = nums[-1]
                failed.append(rec)
            else:
                accepted[key] = rec
    if not accepted:
        raise _err("attempt_records_missing")
    # Every accepted attempt must belong to the roster; missing assigned campaigns are
    # represented by the roster denominator and counted as failures by accounting.
    expected_keys = {(cid, arm) for cid, start in starts.items()
                     for arm in (start.get("arm_order") or [])}
    extra_keys = set(accepted) - expected_keys
    if extra_keys:
        raise _err("attempt_outside_roster")
    return {
        "roster": roster,
        "roster_report": roster_report,
        "starts": starts,
        "accepted": accepted,
        "failed_attempts": failed,
    }


# --------------------------------------------------------------------------- accounting

ACCOUNTING_COLUMNS = (
    "starts", "present", "complete", "early_ends", "cap_ends", "failures",
    "trials", "invalid_proposals", "unparseable_proposals", "rule_skips",
    "value_skips", "other_skips", "training_failures", "verify_runs", "keeps",
    "executed_runs", "worker_runs", "manager_requests",
    "unused_budget", "unused_worker_runs", "unused_manager_requests",
)

ACCOUNTING_DEFINITIONS = {
    "starts": "roster start x arm assignments for the task (N/7 starts per task for each of the three arms)",
    "present": "accepted campaign attempts found for the task and arm",
    "complete": "accepted campaign COMPLETE and final snapshot ended_on=worker_runs at W=20",
    "early_ends": "accepted campaign COMPLETE with a documented early end (ended_on=stop/no_fundable_candidate)",
    "cap_ends": "accepted campaign COMPLETE at the manager request cap (ended_on=llm_call_cap, 80 sends)",
    "failures": "accepted campaign STOP/INFRASTRUCTURE_STOP/BUDGET_STOP, other non-complete terminal, or absent campaign",
    "trials": "ledger trial rows of accepted attempts",
    "invalid_proposals": "invalid/failed_invalid trials with a structured edit rejected before or at edit application (proposal_precondition_failed/edit_failed)",
    "unparseable_proposals": "invalid/failed_invalid trials without a structured edit (unparseable proposal)",
    "rule_skips": "skipped trials with control.skip_reason in rule_noop/rule_duplicate",
    "value_skips": "skipped trials with control.skip_reason prior_no_gain",
    "other_skips": "skipped trials with another recorded reason (e.g. inactive_key)",
    "training_failures": "executed worker trials ending invalid with a failure other than proposal_precondition_failed or edit_failed",
    "verify_runs": "extra charged worker runs from verify actions (2*r per verify record)",
    "keeps": "ledger decisions kept (first valid trial included)",
    "executed_runs": "ledger trials whose worker ran once (base runs, exclusive of verify runs)",
    "worker_runs": "terminal spending worker_runs summed over accepted attempts; equals executed_runs + verify_runs",
    "manager_requests": "terminal spending manager_requests (sends) summed over accepted attempts",
    "unused_budget": "unused worker-run budget W - worker_runs over accepted attempts (same as unused_worker_runs)",
    "unused_worker_runs": "unused worker-run budget W - worker_runs over accepted attempts",
    "unused_manager_requests": "unused manager request budget 80 - manager_requests over accepted attempts",
}


def _empty_accounting_row(task: str, arm: str) -> dict[str, Any]:
    row: dict[str, Any] = {k: 0 for k in ACCOUNTING_COLUMNS}
    row.update({"task": task, "arm": arm, "failure_causes": {}, "ended_on": {}})
    return row


def accounting_summary(roster: Mapping[str, Any], attempt_paths: Sequence[Path | str], *,
                       plan_text: str | None = None, repo_root: Path | str | None = None) -> dict[str, Any]:
    plan_row = _stage_plan_row(plan_text=plan_text, repo_root=repo_root)
    loaded = _load_accepted(attempt_paths, roster)
    roster_report = loaded["roster_report"]
    starts = loaded["starts"]
    accepted = loaded["accepted"]
    failed_attempts = loaded["failed_attempts"]

    rows: dict[tuple[str, str], dict[str, Any]] = {
        (task, arm): _empty_accounting_row(task, arm)
        for task in TASKS for arm in ARMS
    }
    # Roster denominator: every assigned (task, arm) counts as one start.
    for cid, start in starts.items():
        for arm in start.get("arm_order") or []:
            row = rows[(str(start["task"]), str(arm))]
            row["starts"] += 1

    def add_attempt(row: dict[str, Any], rec: Mapping[str, Any], *, accepted_attempt: bool) -> None:
        if accepted_attempt:
            row["present"] += 1
            row[rec["outcome"]] += 1
            for key in ("trials", "invalid_proposals", "unparseable_proposals", "rule_skips",
                        "value_skips", "other_skips", "training_failures", "verify_runs",
                        "keeps", "executed_runs", "worker_runs", "manager_requests",
                        "unused_worker_runs", "unused_manager_requests"):
                row[key] += int(rec[key])
            row["unused_budget"] = row["unused_worker_runs"]
            if rec["outcome"] == "failures":
                cause = f"status:{rec['status']}"
                if rec.get("stop_class"):
                    cause += f":{rec['stop_class']}"
                row["failure_causes"][cause] = row["failure_causes"].get(cause, 0) + 1
            if rec.get("ended_on") is not None:
                eo = str(rec["ended_on"])
                row["ended_on"][eo] = row["ended_on"].get(eo, 0) + 1
        else:
            # Failed (superseded) attempts are counted apart, never in the accepted row.
            pass

    for (cid, arm), rec in accepted.items():
        row = rows[(str(rec["task"]), str(arm))]
        add_attempt(row, rec, accepted_attempt=True)
    # Missing assigned campaigns are failures by cause campaign_absent.
    for cid, start in starts.items():
        for arm in start.get("arm_order") or []:
            if (cid, arm) not in accepted:
                row = rows[(str(start["task"]), str(arm))]
                row["failures"] += 1
                row["failure_causes"]["campaign_absent"] = \
                    row["failure_causes"].get("campaign_absent", 0) + 1

    # Reconcile each row against terminal spending and ledger/event components.
    for (task, arm), row in rows.items():
        if row["starts"] != row["complete"] + row["early_ends"] + row["cap_ends"] + row["failures"]:
            raise _err("accounting_row_reconciliation_failed")
        if row["present"] != row["complete"] + row["early_ends"] + row["cap_ends"] + \
                (row["failures"] - row["failure_causes"].get("campaign_absent", 0)):
            raise _err("accounting_row_reconciliation_failed")
        if row["worker_runs"] != row["executed_runs"] + row["verify_runs"]:
            raise _err("worker_run_components_mismatch")
        if row["unused_worker_runs"] != W * row["present"] - row["worker_runs"]:
            raise _err("accounting_row_reconciliation_failed")
        if row["unused_manager_requests"] != LLM_CAP * row["present"] - row["manager_requests"]:
            raise _err("accounting_row_reconciliation_failed")
        if row["unused_budget"] != row["unused_worker_runs"]:
            raise _err("accounting_row_reconciliation_failed")
        if row["keeps"] > row["executed_runs"] or row["verify_runs"] % 2 != 0:
            raise _err("accounting_row_reconciliation_failed")
        # Independent sum over the accepted attempts of this row (terminal spending).
        row_attempts = [rec for rec in accepted.values()
                        if str(rec["task"]) == task and str(rec["arm"]) == arm]
        if row["worker_runs"] != sum(int(rec["terminal"]["spending"]["worker_runs"]) for rec in row_attempts):
            raise _err("worker_runs_mismatch")
        if row["manager_requests"] != sum(int(rec["terminal"]["spending"]["manager_requests"])
                                          for rec in row_attempts):
            raise _err("manager_requests_mismatch")

    ordered_rows = [rows[(task, arm)] for task in TASKS for arm in ARMS]
    totals = {k: int(sum(int(r[k]) for r in ordered_rows)) for k in ACCOUNTING_COLUMNS}
    totals["failure_causes"] = {}
    totals["ended_on"] = {}
    for r in ordered_rows:
        for k, v in r["failure_causes"].items():
            totals["failure_causes"][k] = totals["failure_causes"].get(k, 0) + int(v)
        for k, v in r["ended_on"].items():
            totals["ended_on"][k] = totals["ended_on"].get(k, 0) + int(v)
    if totals["starts"] != totals["complete"] + totals["early_ends"] + totals["cap_ends"] + totals["failures"]:
        raise _err("accounting_row_reconciliation_failed")

    # Failed attempts counted apart, reconciled as well.
    failed_rows: dict[tuple[str, str, str, str], dict[str, Any]] = {}
    for rec in failed_attempts:
        cause = f"status:{rec['status']}"
        if rec.get("stop_class"):
            cause += f":{rec['stop_class']}"
        key = (str(rec["task"]), str(rec["arm"]), str(rec["status"]), cause)
        slot = failed_rows.setdefault(key, {
            "task": str(rec["task"]), "arm": str(rec["arm"]), "status": str(rec["status"]),
            "cause": cause, "attempts": 0, "trials": 0, "worker_runs": 0,
            "manager_requests": 0, "verify_runs": 0, "keeps": 0,
        })
        slot["attempts"] += 1
        slot["trials"] += int(rec["trials"])
        slot["worker_runs"] += int(rec["worker_runs"])
        slot["manager_requests"] += int(rec["manager_requests"])
        slot["verify_runs"] += int(rec["verify_runs"])
        slot["keeps"] += int(rec["keeps"])
    failed_list = [failed_rows[k] for k in sorted(failed_rows)]
    failed_totals = {
        "attempts": int(sum(r["attempts"] for r in failed_list)),
        "trials": int(sum(r["trials"] for r in failed_list)),
        "worker_runs": int(sum(r["worker_runs"] for r in failed_list)),
        "manager_requests": int(sum(r["manager_requests"] for r in failed_list)),
        "verify_runs": int(sum(r["verify_runs"] for r in failed_list)),
        "keeps": int(sum(r["keeps"] for r in failed_list)),
    }
    for rec in failed_attempts:
        if rec["worker_runs"] != rec["executed_runs"] + rec["verify_runs"]:
            raise _err("worker_run_components_mismatch")

    return {
        "schema": ACCOUNTING_SCHEMA,
        "stage_plan_row": plan_row,
        "roster_sha256": roster_report["roster_sha256"],
        "n": roster_report["n"],
        "starts_per_task": roster_report["starts_per_task"],
        "arms": list(ARMS),
        "columns": list(ACCOUNTING_COLUMNS),
        "column_definitions": dict(ACCOUNTING_DEFINITIONS),
        "rows": ordered_rows,
        "totals": totals,
        "failed_attempts": {"rows": failed_list, "totals": failed_totals,
                            "definition": "superseded attempts counted apart from accepted attempts"},
    }


# --------------------------------------------------------------------------- switches

SWITCH_DEFINITIONS = {
    "roster_starts": "roster starts for the task (N/7 at roster N)",
    "denominator": "starts with both F and X accepted COMPLETE attempts and a passing F/X pair check",
    "incomplete_starts": "starts with both F and X accepted attempts but at least one arm not COMPLETE (a documented STOP/BUDGET_STOP/INFRASTRUCTURE_STOP); outside the denominator",
    "unpaired_starts": "roster starts without both F and X accepted attempts",
    "agree_throughout": "denominator starts whose F and X common prefix has no differing action or keep decision",
    "first_difference": "one count per denominator start at its first differing action/decision, by direction",
    "later_differences": "shadow count of later trials (trials after the first differing trial, each trial once) with at least one differing action or keep decision in the common prefix; the histories differ from the first difference onward, so this count describes and does not compare",
    "starts_with_later_differences": "denominator starts with at least one later trial that has a differing action or keep decision",
}


def _action_direction(epoch: str, a_f: str, a_x: str) -> str:
    if epoch == "E1":
        f_skip = a_f == "skip"
        x_skip = a_x == "skip"
        if not f_skip and x_skip:
            return "F_runs_X_skips"
        if f_skip and not x_skip:
            return "F_skips_X_runs"
    return "other_action_difference"


def _decision_direction(d_f: str, d_x: str) -> str:
    if d_f == "keep" and d_x == "discard":
        return "F_keeps_X_discards"
    if d_f == "discard" and d_x == "keep":
        return "F_discards_X_keeps"
    return "other_decision_difference"


def switch_summary(roster: Mapping[str, Any], attempt_paths: Sequence[Path | str], *,
                   plan_text: str | None = None, repo_root: Path | str | None = None) -> dict[str, Any]:
    plan_row = _stage_plan_row(plan_text=plan_text, repo_root=repo_root)
    loaded = _load_accepted(attempt_paths, roster)
    roster_report = loaded["roster_report"]
    starts = loaded["starts"]
    accepted = loaded["accepted"]

    by_task: dict[str, dict[str, Any]] = {}
    for task in TASKS:
        by_task[task] = {
            "roster_starts": int(sum(1 for s in starts.values() if s["task"] == task)),
            "denominator": 0, "incomplete_starts": 0, "unpaired_starts": 0,
            "agree_throughout": 0,
            "first_difference": {d: 0 for d in SWITCH_DIRECTIONS},
            "later_differences": 0, "starts_with_later_differences": 0,
        }

    for cid, start in starts.items():
        task = str(start["task"])
        slot = by_task[task]
        rec_f = accepted.get((cid, "F"))
        rec_x = accepted.get((cid, "X"))
        if rec_f is None or rec_x is None:
            slot["unpaired_starts"] += 1
            continue
        try:
            arm_f = PC._load_arm("F", Path(rec_f["campaign_dir"]), rec_f["manifest"], start,
                                 rec_f["terminal"])
            arm_x = PC._load_arm("X", Path(rec_x["campaign_dir"]), rec_x["manifest"], start,
                                 rec_x["terminal"])
        except PC.PairCheckError as exc:
            code = f"switch_{exc.code}" if exc.code in PC.PUBLIC_FAILURE_CODES else "switch_pair_check_failed"
            raise _err(code) from exc
        status, private = PC._compare_arm_pair(arm_f, arm_x)
        if status != "pass":
            code = f"switch_{status}" if status in PC.PUBLIC_FAILURE_CODES else "switch_pair_check_failed"
            raise _err(code)
        if not arm_f.get("complete") or not arm_x.get("complete") \
                or rec_f.get("status") != "COMPLETE" or rec_x.get("status") != "COMPLETE":
            slot["incomplete_starts"] += 1
            continue
        slot["denominator"] += 1
        kind = private.get("kind")
        first_trial: int | None = None
        if kind is None:
            slot["agree_throughout"] += 1
        elif kind == "execute_action":
            idx = int(private["row"])
            row_f = next(r for r in arm_f["a4_rows"] if int(r["index"]) == idx)
            trial, epoch = int(row_f["trial"]), str(row_f["epoch"])
            first_trial = trial
            row_x = next(r for r in arm_x["a4_rows"]
                         if int(r["trial"]) == trial and str(r["epoch"]) == epoch)
            direction = _action_direction(epoch, str(row_f["action"]), str(row_x["action"]))
            slot["first_difference"][direction] += 1
        elif kind == "keep_decision":
            trial = int(private["row"])
            first_trial = trial
            d_f = str(arm_f["ledger"][trial]["decision"])
            d_x = str(arm_x["ledger"][trial]["decision"])
            slot["first_difference"][_decision_direction(d_f, d_x)] += 1
        else:
            slot["first_difference"]["other_action_difference"] += 1

        # Shadow count: later trials (after the first differing trial, each trial once)
        # with at least one differing action or keep decision in the common prefix.
        later = 0
        if first_trial is not None:
            f_actions = {(int(r["trial"]), str(r["epoch"])): str(r["action"]) for r in arm_f["a4_rows"]}
            x_actions = {(int(r["trial"]), str(r["epoch"])): str(r["action"]) for r in arm_x["a4_rows"]}
            diff_trials: set[int] = set()
            for t, e in set(f_actions) & set(x_actions):
                if int(t) > first_trial and f_actions[(t, e)] != x_actions[(t, e)]:
                    diff_trials.add(int(t))
            for t in set(arm_f["ledger"]) & set(arm_x["ledger"]):
                if int(t) > first_trial and \
                        arm_f["ledger"][t]["decision"] != arm_x["ledger"][t]["decision"]:
                    diff_trials.add(int(t))
            later = len(diff_trials)
        slot["later_differences"] += later
        if later > 0:
            slot["starts_with_later_differences"] += 1

    overall = {
        "roster_starts": int(roster_report["n"]),
        "denominator": int(sum(s["denominator"] for s in by_task.values())),
        "incomplete_starts": int(sum(s["incomplete_starts"] for s in by_task.values())),
        "unpaired_starts": int(sum(s["unpaired_starts"] for s in by_task.values())),
        "agree_throughout": int(sum(s["agree_throughout"] for s in by_task.values())),
        "first_difference": {d: int(sum(s["first_difference"][d] for s in by_task.values()))
                             for d in SWITCH_DIRECTIONS},
        "later_differences": int(sum(s["later_differences"] for s in by_task.values())),
        "starts_with_later_differences": int(sum(s["starts_with_later_differences"]
                                                  for s in by_task.values())),
    }
    if overall["denominator"] + overall["incomplete_starts"] + overall["unpaired_starts"] != overall["roster_starts"]:
        raise _err("switch_pair_check_failed")
    if overall["agree_throughout"] + sum(overall["first_difference"].values()) != overall["denominator"]:
        raise _err("switch_pair_check_failed")
    for slot in by_task.values():
        if slot["denominator"] + slot["incomplete_starts"] + slot["unpaired_starts"] != slot["roster_starts"]:
            raise _err("switch_pair_check_failed")
        if slot["agree_throughout"] + sum(slot["first_difference"].values()) != slot["denominator"]:
            raise _err("switch_pair_check_failed")
    return {
        "schema": SWITCH_SCHEMA,
        "stage_plan_row": plan_row,
        "roster_sha256": roster_report["roster_sha256"],
        "n": roster_report["n"],
        "arms": list(PRIMARY_ARMS),
        "directions": list(SWITCH_DIRECTIONS),
        "definitions": dict(SWITCH_DEFINITIONS),
        "by_task": by_task,
        "overall": overall,
    }


# --------------------------------------------------------------------------- opportunities / exposure

def _config_line_from_files(files: Mapping[str, str], node: str) -> str:
    try:
        cfg = features.configuration(features.normalise_files(dict(files)))
        projected = json.loads(features.active_projection(cfg, node))
    except Exception as exc:  # noqa: BLE001 - fixed refusal
        raise _err("opportunity_prompt_invalid") from exc
    return S.incumbent_lines(projected, None, None, 1.0)[0]


def _sigma_of(a4_rows: Sequence[Mapping[str, Any]]) -> float:
    for obj in a4_rows:
        record = obj.get("record") if isinstance(obj, Mapping) else None
        noise = record.get("noise") if isinstance(record, Mapping) else None
        value = noise.get("sigma_node") if isinstance(noise, Mapping) else None
        if isinstance(value, (int, float)) and not isinstance(value, bool) and value > 0:
            return float(value)
    return 1.0


def _extract_rows(loaded: Mapping[str, Any], arms: Sequence[str]) -> tuple[list[dict[str, Any]], list[dict[str, Any]], int]:
    rows: list[dict[str, Any]] = []
    parsed_rows: list[dict[str, Any]] = []
    expected_offers = 0
    for (cid, arm), rec in sorted(loaded["accepted"].items(), key=lambda kv: (kv[0][0], kv[0][1])):
        if arm not in arms:
            continue
        node = str(rec["task"])
        cdir = Path(rec["campaign_dir"])
        final = rec.get("final")
        if not isinstance(final, Mapping) or not isinstance(final.get("start_config"), Mapping):
            raise _err("final_snapshot_invalid")
        current_files = features.normalise_files(dict(final["start_config"]))
        sigma = _sigma_of(rec["a4_rows"])
        ledger = rec["ledger"]
        memory_mode = "none"
        if ledger and isinstance(ledger[0].get("memory_mode"), str):
            memory_mode = ledger[0]["memory_mode"]
        used_before = 0
        for row in ledger:
            trial = int(row["budget_index"])
            decision = PC._norm_decision(row.get("decision"))
            executed = PC._executed_row(row)
            extra = row.get("extra") if isinstance(row.get("extra"), Mapping) else {}
            manager = extra.get("manager") if isinstance(extra.get("manager"), Mapping) else {}
            edit = manager.get("structured_edit")
            if edit is not None:
                if not isinstance(edit, Mapping) or not all(k in edit for k in ("symbol", "old", "new", "path")):
                    raise _err("opportunity_edit_invalid")
                edit = {k: edit[k] for k in ("symbol", "old", "new", "path", "type")
                        if k in edit}
            try:
                config_line = _config_line_from_files(current_files, node)
                state = S.state_text(
                    S.node_lines(node, sigma, memory_mode)
                    + [S.budget_line(trial, W, used_before), config_line,
                       "Incumbent metric: n/a; recorded gain since the first valid trial: z = n/a"],
                    [])
                proposal = "Edit: " + S.edit_text(edit)
                prompt = {"state": state, "proposal": proposal, "question": QUESTION,
                          "options": list(BIN_OPTIONS)}
                parsed = EM.parse_prompt_opportunity(node, prompt)
                parsed = {**parsed, "arm": arm, "proposal_id": f"{cid}:{arm}:t{trial}"}
            except ConfirmationExportError:
                raise
            except Exception as exc:  # noqa: BLE001 - fixed refusal
                raise _err("opportunity_prompt_invalid") from exc
            out_row = {
                "proposal_id": f"{cid}:{arm}:t{trial}",
                "arm": arm,
                "node": node,
                "prompt": prompt,
                "decision": decision,
                "skipped": bool(not executed),
                "root_id": cid,
            }
            rows.append(out_row)
            parsed_rows.append(parsed)
            expected_offers += 1
            if decision == "keep":
                if edit is None:
                    raise _err("opportunity_kept_edit_missing")
                try:
                    current_files = features.apply_edit(current_files, dict(edit))
                except Exception as exc:  # noqa: BLE001 - fixed refusal
                    raise _err("opportunity_kept_edit_invalid") from exc
            used_before += PC._charged_runs_of(row)
        if rec.get("status") == "COMPLETE":
            incumbent = final.get("incumbent_config")
            recorded_sha = final.get("config_sha256")
            if not isinstance(incumbent, Mapping) or not isinstance(recorded_sha, str) \
                    or len(recorded_sha) != 64 \
                    or any(c not in "0123456789abcdef" for c in recorded_sha):
                raise _err("final_snapshot_invalid")
            try:
                snapshot_sha = config_sha256(dict(incumbent))
                replay_sha = config_sha256(current_files)
            except Exception as exc:  # noqa: BLE001 - fixed refusal
                raise _err("final_snapshot_invalid") from exc
            if snapshot_sha != recorded_sha:
                raise _err("final_snapshot_invalid")
            if replay_sha != snapshot_sha:
                raise _err("exposure_replay_mismatch")
    return rows, parsed_rows, expected_offers


def extract_opportunities(roster: Mapping[str, Any], attempt_paths: Sequence[Path | str], *,
                          arms: Sequence[str] | None = None,
                          plan_text: str | None = None,
                          repo_root: Path | str | None = None) -> list[dict[str, Any]]:
    """Opportunity JSONL rows compatible with ``a4_exposure_map classify`` (default F and X)."""
    _stage_plan_row(plan_text=plan_text, repo_root=repo_root)
    selected = tuple(arms) if arms is not None else PRIMARY_ARMS
    for arm in selected:
        if arm not in ARMS:
            raise _err("attempt_identity_invalid")
    loaded = _load_accepted(attempt_paths, roster)
    rows, _parsed, _expected = _extract_rows(loaded, selected)
    return rows


def exposure_summary(roster: Mapping[str, Any], attempt_paths: Sequence[Path | str], *,
                     map_doc: Mapping[str, Any], arms: Sequence[str] | None = None,
                     plan_text: str | None = None,
                     repo_root: Path | str | None = None) -> dict[str, Any]:
    plan_row = _stage_plan_row(plan_text=plan_text, repo_root=repo_root)
    loaded = _load_accepted(attempt_paths, roster)
    selected = tuple(arms) if arms is not None else tuple(roster.get("arms") or ARMS)
    for arm in selected:
        if arm not in ARMS:
            raise _err("attempt_identity_invalid")
    try:
        exact, task_edit, map_sha = EM._map_sets(map_doc)
    except EM.ExposureMapError as exc:
        raise _err("exposure_classify_mismatch") from exc
    rows, parsed_rows, expected_offers = _extract_rows(loaded, selected)
    if len(rows) != expected_offers:
        raise _err("exposure_offer_reconciliation_failed")

    by_task: dict[str, dict[str, dict[str, Any]]] = {
        task: {arm: {cls: {"offers": 0, "skips": 0, "runs": 0, "keeps": 0} for cls in CLASSES}
               for arm in selected}
        for task in TASKS
    }
    totals: dict[str, dict[str, Any]] = {
        arm: {cls: {"offers": 0, "skips": 0, "runs": 0, "keeps": 0} for cls in CLASSES}
        for arm in selected
    }
    for row, parsed in zip(rows, parsed_rows):
        node = str(row["node"])
        arm = str(row["arm"])
        if node not in by_task or arm not in by_task[node]:
            raise _err("exposure_offer_reconciliation_failed")
        if parsed["exact_key"] in exact:
            cls = "exact"
        elif parsed["task_edit_key"] in task_edit:
            cls = "same_task_edit_other_config"
        else:
            cls = "neither"
        decision = str(row.get("decision") or "")
        executed = not bool(row.get("skipped"))
        for target in (by_task[node][arm][cls], totals[arm][cls]):
            target["offers"] += 1
            target["skips"] += int(decision == "skipped")
            target["runs"] += int(executed)
            target["keeps"] += int(decision == "keep")
    # Cross-check the official a4_exposure_map classify output on its F/X scope.
    checked_classify = False
    if any(a in PRIMARY_ARMS for a in selected):
        fx_rows = [(r, p) for r, p in zip(rows, parsed_rows) if r["arm"] in PRIMARY_ARMS]
        try:
            official = EM.classify_opportunities(map_doc, [p for _r, p in fx_rows])
        except EM.ExposureMapError as exc:
            raise _err("exposure_classify_mismatch") from exc
        for arm in PRIMARY_ARMS:
            if arm not in selected:
                continue
            for task in TASKS:
                for cls in CLASSES:
                    official_count = int(official["arms"][arm]["tasks"].get(task, {}).get(cls, 0))
                    if official_count != by_task[task][arm][cls]["offers"]:
                        raise _err("exposure_classify_mismatch")
        checked_classify = True
    # Offers/runs/keeps reconcile to the accepted ledger rows and decisions.
    for task in TASKS:
        for arm in selected:
            offer_total = sum(by_task[task][arm][c]["offers"] for c in CLASSES)
            run_total = sum(by_task[task][arm][c]["runs"] for c in CLASSES)
            keep_total = sum(by_task[task][arm][c]["keeps"] for c in CLASSES)
            recs = [rec for rec in loaded["accepted"].values()
                    if rec["task"] == task and rec["arm"] == arm]
            ledger = [row for rec in recs for row in rec["ledger"]]
            exp_offers = len(ledger)
            exp_runs = sum(1 for row in ledger if PC._executed_row(row))
            exp_keeps = sum(1 for row in ledger if PC._norm_decision(row.get("decision")) == "keep")
            if (offer_total, run_total, keep_total) != (exp_offers, exp_runs, exp_keeps):
                raise _err("exposure_offer_reconciliation_failed")
    return {
        "schema": EXPOSURE_SCHEMA,
        "stage_plan_row": plan_row,
        "roster_sha256": loaded["roster_report"]["roster_sha256"],
        "n": loaded["roster_report"]["n"],
        "arms": list(selected),
        "classes": list(CLASSES),
        "map_sha256": map_sha,
        "by_task": by_task,
        "totals": totals,
        "reconciliation": {
            "offers": int(len(rows)),
            "offers_match_extracted": True,
            "a4_exposure_map_classify_checked": bool(checked_classify),
        },
        "column_definitions": {
            "exact": "task, active configuration and edit all match a cleared train/dev training row",
            "same_task_edit_other_config": "same task and edit, but another active configuration",
            "neither": "neither an exact nor a same-task-edit match",
            "offers": "every ledger trial of the accepted attempts, skips and invalid proposals included",
            "skips": "offers whose normalized ledger decision is skipped",
            "runs": "offers whose worker ran once (base worker run)",
            "keeps": "offers whose ledger decision is kept",
        },
    }


# --------------------------------------------------------------------------- CLI

def _read_map_file(path: Path | str, expected_sha256: str) -> dict[str, Any]:
    p = Path(path)
    if not isinstance(expected_sha256, str) or len(expected_sha256) != 64 \
            or any(c not in "0123456789abcdef" for c in expected_sha256):
        raise _err("exposure_classify_mismatch")
    actual = _sha256_file(p)
    if actual != expected_sha256:
        raise _err("exposure_classify_mismatch")
    try:
        return EM._strict_json(p.read_bytes(), "map")
    except EM.ExposureMapError as exc:
        raise _err("exposure_classify_mismatch") from exc


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("accounting", "switch", "exposure", "extract-opportunities"):
        sp = sub.add_parser(name)
        sp.add_argument("--roster", required=True, type=Path)
        sp.add_argument("--attempts", nargs="+", required=True, type=Path)
        sp.add_argument("--repo-root", type=Path)
        sp.add_argument("--out", required=True, type=Path)
        if name in ("exposure", "extract-opportunities"):
            sp.add_argument("--arms", default=None)
        if name == "exposure":
            sp.add_argument("--map", required=True, type=Path)
            sp.add_argument("--expected-map-sha256", required=True)
    args = ap.parse_args(list(argv) if argv is not None else None)
    try:
        roster = _strict_json(args.roster, "roster")
        try:
            CR.check_confirmation_roster(roster)
        except CR.ConfirmationRosterError as exc:
            raise _err("roster_invalid") from exc
        arms = None
        if getattr(args, "arms", None):
            arms = tuple(x.strip() for x in args.arms.split(",") if x.strip())
        if args.cmd == "accounting":
            doc = accounting_summary(roster, args.attempts, repo_root=args.repo_root)
            digest = _write_json_exclusive(args.out, doc)
        elif args.cmd == "switch":
            doc = switch_summary(roster, args.attempts, repo_root=args.repo_root)
            digest = _write_json_exclusive(args.out, doc)
        elif args.cmd == "exposure":
            map_doc = _read_map_file(args.map, args.expected_map_sha256)
            doc = exposure_summary(roster, args.attempts, map_doc=map_doc, arms=arms,
                                   repo_root=args.repo_root)
            digest = _write_json_exclusive(args.out, doc)
        else:
            rows = extract_opportunities(roster, args.attempts,
                                         arms=arms if arms is not None else PRIMARY_ARMS,
                                         repo_root=args.repo_root)
            digest = _write_jsonl_exclusive(args.out, rows)
        print(json.dumps({"out": str(args.out), "file_sha256": digest}, sort_keys=True))
        return 0
    except CA.ConfirmationAnalysisError as exc:
        print(f"STOP: {exc.code}")
        return 2
    except ConfirmationExportError as exc:
        print(f"STOP: {exc.code}")
        return 2
    except EM.ExposureMapError as exc:
        print(f"STOP: {exc.code}")
        return 2
    except OSError:
        print("STOP: input_unavailable")
        return 2
    except (KeyError, TypeError, ValueError):
        print("STOP: input_unavailable")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
