"""§4A F/X pair check for one start (local/20261217-24, tier 2).

After both arms of a start have ended, compare the sealed campaign records up to the
first policy divergence (a different execute action or a different keep decision).
Required equal up to there: the non-empty start-file digest, history digest, proposal
digest and the recorded proposer-request, worker-run and split seeds.

Public output is only ``pass`` or a fixed code.  Row, kind and field details go to a
private record.  No outcome value is read or emitted.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path
from typing import Any, Mapping

from r1.c3.d3.snapshots import config_sha256

SCHEMA = "paperb_a4_pair_check/v1"
PRIVATE_SCHEMA = "paperb_a4_pair_check_private/v1"
_HEX64 = re.compile(r"[0-9a-f]{64}")
_FORBIDDEN_START_DIGESTS = frozenset({
    "0" * 64,
    hashlib.sha256(b"null").hexdigest(),
    hashlib.sha256(b"{}").hexdigest(),
    hashlib.sha256(b"").hexdigest(),
})
PUBLIC_FAILURE_CODES = frozenset({
    "start_digest_missing",
    "start_digest_invalid",
    "start_digest_mismatch",
    "history_or_proposal_mismatch",
    "proposal_mismatch",
    "history_mismatch",
    "proposer_seed_missing",
    "proposer_seed_mismatch",
    "worker_seed_missing",
    "worker_seed_mismatch",
    "split_seed_missing",
    "split_seed_mismatch",
    "missing_field",
    "invalid_field",
    "ledger_unreadable",
    "row_alignment_mismatch",
    "measurement_mismatch",
    "duplicate_row",
    "pair_identity_mismatch",
    "incomplete_arm",
    "other",
})
MEASUREMENT_FIELDS = ("parsed_metrics", "execution_status", "validity_status",
                      "training_seed")
VERIFY_PAIRS = 2
_MISSING = object()


class PairCheckError(ValueError):
    """A malformed pair-check input; the message is a fixed code."""

    def __init__(self, code: str, detail: str = "", *, row: int | None = None,
                 field: str | None = None):
        self.code = code if code in PUBLIC_FAILURE_CODES else "other"
        self.detail = detail
        self.row = row
        self.field = field
        super().__init__(self.code)


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _strict_json(raw: bytes, what: str) -> dict:
    def pairs(items):
        out = {}
        for key, value in items:
            if key in out:
                raise PairCheckError("invalid_field", f"{what}: duplicate JSON key")
            out[key] = value
        return out

    def constant(value):
        raise PairCheckError("invalid_field", f"{what}: non-finite JSON constant")

    try:
        doc = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=constant)
    except (UnicodeDecodeError, ValueError) as exc:
        raise PairCheckError("ledger_unreadable", f"{what}: invalid JSON") from exc
    if not isinstance(doc, Mapping):
        raise PairCheckError("invalid_field", f"{what}: not a JSON object")
    return dict(doc)


def _read_json(path: Path, what: str) -> dict:
    try:
        raw = Path(path).read_bytes()
    except OSError as exc:
        raise PairCheckError("missing_field", f"{what}: unavailable") from exc
    return _strict_json(raw, what)


def _jsonl(path: Path, what: str) -> list[dict]:
    try:
        raw = Path(path).read_bytes()
    except OSError as exc:
        raise PairCheckError("ledger_unreadable", f"{what}: unavailable") from exc
    rows: list[dict] = []
    for line in raw.decode("utf-8", errors="strict").splitlines():
        if not line.strip():
            continue
        rows.append(_strict_json(line.encode("utf-8"), what))
    return rows


def _is_digest(value: Any) -> bool:
    return isinstance(value, str) and bool(_HEX64.fullmatch(value))


def _is_int(value: Any) -> bool:
    return type(value) is int


_VERIFY_RUNS = 2


def _executed_row(row: Mapping[str, Any]) -> bool:
    """Whether the released loop ran the worker for this trial row."""
    mode = str(row.get("worker_mode") or "")
    if mode == "control_plane" or mode.endswith("_precheck"):
        return False
    return _norm_decision(row.get("decision")) != "skipped"


def _charged_runs_of(row: Mapping[str, Any]) -> int:
    n = 1 if _executed_row(row) else 0
    extra = row.get("extra")
    control = extra.get("control") if isinstance(extra, Mapping) else None
    verify = control.get("verify") if isinstance(control, Mapping) else None
    if isinstance(verify, Mapping):
        pairs = verify.get("pairs")
        r = verify.get("r")
        if _is_int(r):
            count = int(r)
        elif isinstance(pairs, list):
            count = len(pairs)
        else:
            count = 0
        n += 2 * count
    return n


def _event_worker_runs(events: list[dict]) -> int:
    total = 0
    for event in events:
        payload = event.get("payload") if isinstance(event.get("payload"), Mapping) else {}
        etype = event.get("event_type")
        if etype == "worker_finished":
            total += 1
        elif etype == "decision_made":
            total -= payload.get("failure_category") == "proposal_precondition_failed"
        elif etype == "control_decision":
            if payload.get("epoch") == "E2" and payload.get("action") == "verify":
                total += 2 * _VERIFY_RUNS
    return total


def _event_sends(events: list[dict]) -> int:
    total = 0
    for event in events:
        etype = event.get("event_type")
        if etype not in ("llm_call", "llm_call_failed"):
            continue
        payload = event.get("payload") if isinstance(event.get("payload"), Mapping) else {}
        attempts = payload.get("transport_attempts")
        total += max(1, len(attempts)) if isinstance(attempts, list) and attempts else 1
    return total


def _a4_request_source(a4_rows: list[dict], events: list[dict] | None) -> int | None:
    """The action-ledger manager request count in sends, matching the runner."""
    max_used = None
    for obj in a4_rows:
        record = obj.get("record", obj)
        if not isinstance(record, Mapping):
            return None
        charges = record.get("charges")
        if isinstance(charges, Mapping):
            value = charges.get("llm_calls_used")
            if _is_int(value) and value >= 0:
                max_used = value if max_used is None else max(max_used, value)
    if max_used is None:
        return None
    if events is None:
        return max_used
    last = max((i for i, e in enumerate(events)
                if e.get("event_type") == "control_decision"), default=-1)
    extra_before = 0
    for event in events[:last + 1]:
        if event.get("event_type") != "llm_call":
            continue
        payload = event.get("payload") if isinstance(event.get("payload"), Mapping) else {}
        attempts = payload.get("transport_attempts")
        if isinstance(attempts, list) and attempts:
            extra_before += max(0, len(attempts) - 1)
    tail = 0
    for event in events[last + 1:]:
        if event.get("event_type") not in ("llm_call", "llm_call_failed"):
            continue
        payload = event.get("payload") if isinstance(event.get("payload"), Mapping) else {}
        attempts = payload.get("transport_attempts")
        tail += max(1, len(attempts)) if isinstance(attempts, list) and attempts else 1
    return max_used + extra_before + tail


def _snapshot_ended_on_stop(cdir: Path) -> bool:
    final_path = cdir / "snapshots" / "final.json"
    if not final_path.is_file():
        return False
    try:
        snap = _read_json(final_path, "final snapshot")
    except PairCheckError:
        return False
    return isinstance(snap, Mapping) and snap.get("final") is True \
        and snap.get("ended_on") == "stop"


def _documented_end(terminal: Mapping[str, Any] | None, cdir: Path) -> bool:
    if not isinstance(terminal, Mapping):
        return False
    status = terminal.get("status")
    named = status in ("STOP", "BUDGET_STOP", "INFRASTRUCTURE_STOP")
    stop_meta = any(isinstance(terminal.get(k), str) and terminal.get(k, "").strip()
                    for k in ("stop_class", "error"))
    if named and stop_meta:
        return True
    return _snapshot_ended_on_stop(cdir)


def _terminal_counts(arm: str, terminal: Mapping[str, Any] | None) -> tuple[int, int]:
    if not isinstance(terminal, Mapping):
        raise PairCheckError("missing_field", "terminal record missing",
                             field="terminal_record")
    spending = terminal.get("spending")
    if not isinstance(spending, Mapping):
        raise PairCheckError("missing_field", "terminal spending missing",
                             field="terminal_spending")
    if spending.get("reconciled") is not True:
        raise PairCheckError("missing_field", "terminal spending not reconciled",
                             field="terminal_reconciled")
    runs = spending.get("worker_runs")
    requests = spending.get("manager_requests")
    if not _is_int(runs) or runs < 0:
        raise PairCheckError("missing_field", "terminal worker_runs missing",
                             field="terminal_worker_runs")
    if not _is_int(requests) or requests < 0:
        raise PairCheckError("missing_field", "terminal manager_requests missing",
                             field="terminal_manager_requests")
    return int(runs), int(requests)


def _reconcile_arm_records(arm: str, terminal: Mapping[str, Any] | None,
                           cdir: Path, trial_rows: list[dict],
                           a4_raw_rows: list[dict],
                           events: list[dict] | None,
                           ledger_count: int) -> None:
    term_runs, term_requests = _terminal_counts(arm, terminal)
    ledger_runs = sum(_charged_runs_of(row) for row in trial_rows)
    if term_runs != ledger_runs:
        raise PairCheckError("invalid_field", "terminal worker_runs differs from ledger",
                             field="terminal_worker_runs")
    if events is not None:
        worker_event_types = ("worker_finished", "decision_made", "control_decision")
        if any(event.get("event_type") in worker_event_types for event in events):
            event_runs = _event_worker_runs(events)
            if term_runs != event_runs or ledger_runs != event_runs:
                raise PairCheckError("invalid_field",
                                     "worker_runs differs between records",
                                     field="terminal_worker_runs")
    sources: list[tuple[str, int]] = []
    if events is not None:
        sources.append(("events", _event_sends(events)))
    a4_source = _a4_request_source(a4_raw_rows, events)
    if a4_source is not None:
        sources.append(("a4_ledger", a4_source))
    if sources:
        for _name, value in sources:
            if value != term_requests:
                raise PairCheckError(
                    "invalid_field", "terminal manager_requests differs from records",
                    field="terminal_manager_requests")
    elif term_requests != 0:
        raise PairCheckError("missing_field", "request records missing for terminal count",
                             field="manager_requests_records")


def _campaign_dir(attempt_dir: Path, campaign_id: str, terminal: Mapping[str, Any] | None) -> Path:
    direct = Path(attempt_dir) / "chunk" / "campaigns" / campaign_id
    if direct.is_dir():
        return direct
    if isinstance(terminal, Mapping) and isinstance(terminal.get("campaign_dir"), str):
        candidate = Path(terminal["campaign_dir"])
        if candidate.is_dir():
            return candidate
    return direct


def _start_digest(cdir: Path, terminal: Mapping[str, Any] | None) -> str:
    final_path = cdir / "snapshots" / "final.json"
    if not final_path.is_file():
        raise PairCheckError("start_digest_missing", "final snapshot absent")
    final = _read_json(final_path, "final snapshot")
    start_config = final.get("start_config")
    if not isinstance(start_config, Mapping) or not start_config:
        raise PairCheckError("start_digest_missing", "start_config missing or empty")
    digest = config_sha256(dict(start_config))
    if not _is_digest(digest) or digest in _FORBIDDEN_START_DIGESTS:
        raise PairCheckError("start_digest_invalid", "start digest is null/empty or invalid")
    if isinstance(terminal, Mapping):
        recorded = terminal.get("start_files_sha256")
        if recorded is None:
            raise PairCheckError("start_digest_missing", "terminal start_files_sha256 missing")
        if not _is_digest(recorded):
            raise PairCheckError("start_digest_invalid", "terminal start_files_sha256 invalid")
        if recorded != digest:
            raise PairCheckError("start_digest_invalid", "terminal start digest differs from snapshot")
    return digest


def _seed_fields(manifest: Mapping[str, Any], start: Mapping[str, Any],
                 cdir: Path, terminal: Mapping[str, Any] | None) -> dict[str, Any]:
    a4 = manifest.get("a4")
    if not isinstance(a4, Mapping) or not isinstance(a4.get("start"), Mapping):
        raise PairCheckError("missing_field", "manifest a4.start missing")
    start_row = a4["start"]
    start_seed = start_row.get("start_seed")
    repetition = start_row.get("repetition")
    if not _is_int(start_seed) or start_seed <= 0 or not _is_int(repetition):
        raise PairCheckError("worker_seed_missing", "manifest start_seed/repetition missing")
    if start_seed != int(start["start_seed"]):
        raise PairCheckError("worker_seed_mismatch", "manifest start_seed differs from roster")
    d3 = manifest.get("d3")
    if not isinstance(d3, Mapping):
        raise PairCheckError("missing_field", "manifest d3 missing")
    verify_base = d3.get("verify_seed_base")
    verify_policy = d3.get("verify_split_policy")
    if not _is_int(verify_base) or verify_base <= 0:
        raise PairCheckError("split_seed_missing", "verify_seed_base missing")
    if verify_policy not in ("fixed", "vary"):
        raise PairCheckError("split_seed_missing", "verify_split_policy missing")
    if isinstance(terminal, Mapping):
        if terminal.get("start_seed") is not None and terminal.get("start_seed") != start_seed:
            raise PairCheckError("worker_seed_mismatch", "terminal start_seed differs")
        if terminal.get("repetition") is not None and terminal.get("repetition") != repetition:
            raise PairCheckError("worker_seed_mismatch", "terminal repetition differs")
        if terminal.get("verify_seed_base") is not None \
                and terminal.get("verify_seed_base") != verify_base:
            raise PairCheckError("split_seed_mismatch", "terminal verify_seed_base differs")
    campaign_path = cdir / "campaign.json"
    if campaign_path.is_file():
        campaign = _read_json(campaign_path, "campaign record")
        if campaign.get("instance_seed") != start_seed:
            raise PairCheckError("worker_seed_mismatch", "campaign instance_seed differs")
        if campaign.get("repetition") is not None and campaign.get("repetition") != repetition:
            raise PairCheckError("worker_seed_mismatch", "campaign repetition differs")
    chunk_path = cdir.parent.parent / "chunk.json"
    if chunk_path.is_file():
        chunk = _read_json(chunk_path, "chunk record")
        binding = (chunk.get("notes") or {}).get("a4_binding") if isinstance(chunk.get("notes"), Mapping) else None
        if isinstance(binding, Mapping) and binding.get("start_seed") != start_seed:
            raise PairCheckError("worker_seed_mismatch", "chunk start_seed differs")
    return {"start_seed": start_seed, "repetition": repetition,
            "verify_seed_base": verify_base, "verify_split_policy": verify_policy}


def _norm_decision(value: Any) -> str:
    text = str(value or "").strip().lower()
    if text in ("keep", "kept"):
        return "keep"
    if text in ("discard", "discarded"):
        return "discard"
    if text in ("skip", "skipped"):
        return "skipped"
    if text in ("failed_invalid", "failed-invalid", "invalid"):
        return "invalid"
    return text or "unknown"


def _manager_seed(row: Mapping[str, Any]) -> int | None:
    extra = row.get("extra")
    if not isinstance(extra, Mapping):
        return None
    manager = extra.get("manager")
    if not isinstance(manager, Mapping):
        return None
    candidates = []
    llm = manager.get("llm_call")
    if isinstance(llm, Mapping) and _is_int(llm.get("seed")):
        candidates.append(int(llm["seed"]))
    scripted = manager.get("scripted")
    if isinstance(scripted, Mapping) and _is_int(scripted.get("seed")):
        candidates.append(int(scripted["seed"]))
    if isinstance(manager.get("seed"), int) and not isinstance(manager.get("seed"), bool):
        candidates.append(int(manager["seed"]))
    if not candidates:
        return None
    if len(set(candidates)) != 1:
        raise PairCheckError("proposer_seed_mismatch", "conflicting recorded proposer seeds")
    return candidates[0]


def _event_trial_index(event: Mapping[str, Any]) -> int | None:
    payload = event.get("payload")
    if isinstance(payload, Mapping):
        for key in ("budget_index", "trial_index"):
            value = payload.get(key)
            if _is_int(value) and value > 0:
                return int(value)
    trial_id = event.get("trial_id")
    if isinstance(trial_id, str):
        digits = re.findall(r"trial[-_]?(\d+)", trial_id)
        if digits:
            return int(digits[-1])
    return None


def _event_proposer_seeds(cdir: Path) -> dict[int, list[int]]:
    path = cdir / "events.jsonl"
    if not path.exists():
        return {}
    events = _jsonl(path, "campaign events")
    found: dict[int, list[int]] = {}
    for event in events:
        event_type = event.get("event_type")
        if event_type not in ("llm_call", "llm_call_failed"):
            continue
        trial = _event_trial_index(event)
        if trial is None:
            raise PairCheckError("missing_field", "proposer event trial missing")
        payload = event.get("payload")
        seed = payload.get("seed") if isinstance(payload, Mapping) else None
        if not _is_int(seed):
            raise PairCheckError("proposer_seed_missing",
                                 "proposer request event has no recorded seed",
                                 row=trial, field="seed")
        found.setdefault(trial, []).append(int(seed))
    return found


def _worker_seed_rows(row: Mapping[str, Any]) -> list[Any]:
    found: list[Any] = []
    extra = row.get("extra")
    if isinstance(extra, Mapping):
        worker = extra.get("worker")
        if isinstance(worker, Mapping):
            for key in ("training_seed", "train_seed", "split_seed"):
                if worker.get(key) is not None:
                    found.append(worker.get(key))
    if row.get("training_seed") is not None:
        found.append(row.get("training_seed"))
    return found


def _measurement_of(row: Mapping[str, Any]) -> dict[str, Any]:
    """Fields the worker returned before the keep decision (never reason text/times)."""
    out: dict[str, Any] = {}
    for key in ("parsed_metrics", "execution_status", "validity_status", "failure_category"):
        if key not in row:
            out[key] = _MISSING
        else:
            value = row.get(key)
            if key == "parsed_metrics" and isinstance(value, Mapping):
                value = dict(value)
            out[key] = value
    seed: Any = _MISSING
    if "training_seed" in row:
        seed = row.get("training_seed")
    else:
        extra = row.get("extra")
        if isinstance(extra, Mapping):
            worker = extra.get("worker")
            if isinstance(worker, Mapping):
                for key in ("training_seed", "train_seed"):
                    if key in worker:
                        seed = worker.get(key)
                        break
    out["training_seed"] = seed
    return out


def _load_arm(arm: str, cdir: Path, manifest: Mapping[str, Any],
              start: Mapping[str, Any], terminal: Mapping[str, Any] | None) -> dict[str, Any]:
    digest = _start_digest(cdir, terminal)
    seeds = _seed_fields(manifest, start, cdir, terminal)
    ledger_path = cdir / "a4_ledger.jsonl"
    trials_path = cdir / "ledger.jsonl"
    status = str((terminal or {}).get("status") or "")
    if ledger_path.is_file():
        raw_rows = _jsonl(ledger_path, "a4 ledger")
    elif status and status != "COMPLETE":
        raw_rows = []
    else:
        raise PairCheckError("ledger_unreadable", "a4_ledger.jsonl missing")
    if trials_path.is_file():
        trial_rows = _jsonl(trials_path, "campaign ledger")
    elif status and status != "COMPLETE":
        trial_rows = []
    else:
        raise PairCheckError("ledger_unreadable", "ledger.jsonl missing")

    a4_rows: list[dict[str, Any]] = []
    seen_epochs: set[tuple[int, str]] = set()
    for index, wrapper in enumerate(raw_rows):
        record = wrapper.get("record")
        if not isinstance(record, Mapping):
            raise PairCheckError("missing_field", f"a4 ledger row {index}: no record")
        hist = record.get("prefix_sha256")
        prop = record.get("proposal_sha256")
        if hist is None or prop is None:
            raise PairCheckError("missing_field", f"a4 ledger row {index}: digest missing")
        if not _is_digest(hist) or not _is_digest(prop):
            raise PairCheckError("invalid_field", f"a4 ledger row {index}: digest invalid")
        randomization = record.get("randomization")
        if not isinstance(randomization, Mapping):
            raise PairCheckError("missing_field", f"a4 ledger row {index}: randomization missing")
        action = randomization.get("action_selected")
        epoch = randomization.get("epoch")
        trial = randomization.get("request_index")
        if not isinstance(action, str) or not action:
            raise PairCheckError("missing_field", f"a4 ledger row {index}: action missing")
        if not isinstance(epoch, str) or not epoch:
            raise PairCheckError("missing_field", f"a4 ledger row {index}: epoch missing")
        if not _is_int(trial) or trial <= 0:
            raise PairCheckError("missing_field", f"a4 ledger row {index}: request_index missing")
        key = (trial, epoch)
        if key in seen_epochs:
            raise PairCheckError("duplicate_row", "duplicate trial/epoch row in a4 ledger",
                                 row=trial, field=f"duplicate_{epoch}")
        seen_epochs.add(key)
        a4_rows.append({"index": index, "trial": trial, "epoch": epoch, "action": action,
                        "history": hist, "proposal": prop})

    events_path = cdir / "events.jsonl"
    events_exist = events_path.is_file()
    event_seeds = _event_proposer_seeds(cdir)
    events_doc = _jsonl(events_path, "campaign events") if events_exist else None
    ledger_by_trial: dict[int, dict[str, Any]] = {}
    for row in trial_rows:
        trial = row.get("budget_index")
        if not _is_int(trial) or trial <= 0:
            raise PairCheckError("missing_field", "ledger row budget_index missing")
        if trial in ledger_by_trial:
            raise PairCheckError("invalid_field", "duplicate ledger trial")
        decision = row.get("decision")
        if not isinstance(decision, str) or not decision:
            raise PairCheckError("missing_field", "ledger decision missing")
        if trial in event_seeds:
            proposer_seeds = list(event_seeds[trial])
        else:
            manager = row["extra"].get("manager") if isinstance(row.get("extra"), Mapping) else None
            llm_row = isinstance(manager, Mapping) and manager.get("llm_call") is not None
            proposer_seed = _manager_seed(row)
            if events_exist and not event_seeds and not llm_row:
                # No request event in the whole campaign and no request in this
                # row: a scripted manager that makes no LLM request.
                proposer_seeds = []
            elif proposer_seed is not None:
                proposer_seeds = [proposer_seed]
            else:
                # Neither the event record nor the row holds this request.
                raise PairCheckError("proposer_seed_missing",
                                     "proposer request seed not recorded",
                                     row=trial, field="proposer_seed")
        # A search run uses the seed of the start; every recorded seed must equal it.
        worker_seeds = _worker_seed_rows(row)
        worker_failed_before_run = (
            _norm_decision(row.get("decision")) == "invalid"
            and row.get("failure_category") == "edit_failed")
        if _executed_row(row) and not worker_failed_before_run and not worker_seeds:
            raise PairCheckError("worker_seed_missing", "executed trial has no worker seed",
                                 row=trial, field="worker_seed")
        for value in worker_seeds:
            if not _is_int(value) or value != seeds["start_seed"]:
                raise PairCheckError("worker_seed_mismatch", "recorded worker seed differs",
                                     row=trial, field="worker_seed")
        verify_seeds = None
        verify_metrics = None
        extra = row.get("extra")
        if isinstance(extra, Mapping):
            control = extra.get("control")
            if isinstance(control, Mapping) and isinstance(control.get("verify"), Mapping):
                verify = control["verify"]
                vs = verify.get("seeds")
                if isinstance(vs, list):
                    verify_seeds = list(vs)
                verify_metrics = {field: verify.get(field, _MISSING)
                                  for field in ("candidate_metrics", "incumbent_metrics")}
                # The harness verifies with base + 10 * trial + pair, two pairs.
                expected = [seeds["verify_seed_base"] + 10 * trial + pair
                            for pair in range(VERIFY_PAIRS)]
                if verify_seeds != expected or not all(_is_int(v) for v in verify_seeds):
                    raise PairCheckError("split_seed_mismatch", "recorded verify seeds differ",
                                         row=trial, field="verify_seeds")
                if any(not isinstance(v, list) or len(v) != VERIFY_PAIRS
                       for v in verify_metrics.values()):
                    raise PairCheckError("missing_field", "verify evidence incomplete",
                                         row=trial, field="verify_metrics")
        ledger_by_trial[trial] = {"decision": _norm_decision(decision),
                                  "proposer_seeds": proposer_seeds,
                                  "verify_seeds": verify_seeds,
                                  "verify_metrics": verify_metrics,
                                  "no_e1": _no_e1_reason(row),
                                  "measurement": _measurement_of(row)}
    documented = _documented_end(terminal, cdir)
    snapshot_stop = _snapshot_ended_on_stop(cdir)
    _require_complete_rows(ledger_by_trial, a4_rows, documented_end=documented,
                           complete=(status == "COMPLETE"),
                           snapshot_ended_on_stop=snapshot_stop)
    _reconcile_arm_records(arm, terminal, cdir, trial_rows, raw_rows, events_doc,
                           len(ledger_by_trial))
    return {"arm": arm, "start_digest": digest, "seeds": seeds,
            "a4_rows": a4_rows, "ledger": ledger_by_trial,
            "complete": status == "COMPLETE", "documented_end": documented,
            "snapshot_ended_on_stop": snapshot_stop}


def _no_e1_reason(row: Mapping[str, Any]) -> str | None:
    """Why the released loop legitimately asked no controller at E1, or None.

    ``precondition``: the edit was rejected before the worker (no-op, unreadable or
    impossible edit); E2 is still asked.  ``inactive_key``: the edit named a key without
    effect after all revisions; the trial is skipped without a question.
    """
    if _norm_decision(row.get("decision")) == "invalid" \
            and row.get("failure_category") == "proposal_precondition_failed":
        return "precondition"
    extra = row.get("extra")
    control = extra.get("control") if isinstance(extra, Mapping) else None
    if _norm_decision(row.get("decision")) == "skipped" and isinstance(control, Mapping) \
            and control.get("reason") == "inactive_key":
        return "inactive_key"
    return None


def _require_complete_rows(ledger: Mapping[int, Mapping[str, Any]],
                           a4_rows: list[dict[str, Any]],
                           documented_end: bool = False, *,
                           complete: bool = False,
                           snapshot_ended_on_stop: bool = False) -> None:
    """No interior gap; legal terminal row shapes by arm terminal status.

    A COMPLETE arm may carry one extra controller trial only as the released E0 stop:
    trial = last ledger trial + 1, a single E0 row with action ``stop``, and the final
    snapshot with ``ended_on: stop``.  No E1/E2 row may exist there, any other action is
    refused, and a stop row and the snapshot flag must imply each other.  A documented
    STOP, BUDGET_STOP or INFRASTRUCTURE_STOP arm may carry its completed ledger trials
    plus at most one partial next trial (E0, optionally E1, optionally E2, in order, no
    ``stop`` action); such an arm is never complete.
    """
    for expected, trial in enumerate(sorted(ledger), start=1):
        if trial != expected:
            raise PairCheckError("missing_field", "gap in the campaign ledger",
                                 row=expected, field="ledger_trial")
    actions = {(r["trial"], r["epoch"]): r["action"] for r in a4_rows}
    max_action = max((t for t, _ in actions), default=0)
    max_ledger = max(ledger, default=0)
    for trial in range(1, max_ledger + 1):
        if (trial, "E0") not in actions:
            raise PairCheckError("missing_field", "gap in the a4 ledger",
                                 row=trial, field="a4_row")
    for trial, row in ledger.items():
        if (trial, "E0") not in actions:
            raise PairCheckError("missing_field", "trial without an action row",
                                 row=trial, field="a4_row")
        # The released loop does not ask at E1 in two recorded cases only.
        if (trial, "E1") not in actions and row["no_e1"] is None:
            raise PairCheckError("missing_field", "trial without an E1 row",
                                 row=trial, field="a4_row")
        if row["no_e1"] == "precondition" and (trial, "E2") not in actions:
            raise PairCheckError("missing_field", "rejected edit without an E2 row",
                                 row=trial, field="a4_row")
        if row["decision"] in ("keep", "discard") and (trial, "E2") not in actions:
            raise PairCheckError("missing_field", "executed trial without an E2 row",
                                 row=trial, field="a4_row")
        if (actions.get((trial, "E2")) == "verify") != (row["verify_metrics"] is not None):
            raise PairCheckError("missing_field", "verify action and evidence differ",
                                 row=trial, field="verify")
    extra = sorted((t, e, a) for (t, e), a in actions.items() if t > max_ledger)
    if complete:
        if extra:
            for t, e, _a in extra:
                if t != max_ledger + 1:
                    raise PairCheckError("invalid_field", "action row after terminal stop",
                                         row=t, field="a4_row")
                if e != "E0":
                    raise PairCheckError("invalid_field", "orphan action row at terminal stop",
                                         row=t, field="a4_row")
            action = actions[(max_ledger + 1, "E0")]
            if action != "stop":
                raise PairCheckError("invalid_field", "extra controller trial is not stop",
                                     row=max_ledger + 1, field="stop_action")
            if not snapshot_ended_on_stop:
                raise PairCheckError("invalid_field", "stop row without ended_on stop snapshot",
                                     row=max_ledger + 1, field="ended_on")
        elif snapshot_ended_on_stop:
            raise PairCheckError("missing_field", "ended_on stop snapshot without stop row",
                                 row=max_ledger + 1, field="stop_row")
    else:
        if extra:
            if not documented_end:
                raise PairCheckError("missing_field", "action row without a ledger trial",
                                     row=max_ledger + 1, field="ledger_trial")
            for t, e, _a in extra:
                if t != max_ledger + 1 or e not in ("E0", "E1", "E2"):
                    raise PairCheckError("missing_field", "action row without a ledger trial",
                                         row=max_ledger + 1, field="ledger_trial")
            present = {e for _t, e, _a in extra}
            if "E0" not in present or ("E2" in present and "E1" not in present):
                raise PairCheckError("missing_field", "gap in a4 ledger",
                                     row=max_ledger + 1, field="a4_row")
            if actions.get((max_ledger + 1, "E0")) == "stop":
                raise PairCheckError("invalid_field",
                                     "controller stop row on a non-COMPLETE arm",
                                     row=max_ledger + 1, field="stop_action")
    if max_action > max_ledger and not extra:
        raise PairCheckError("missing_field", "action rows unaccounted",
                             row=max_ledger + 1, field="a4_row")

def _compare_arm_pair(a: dict[str, Any], b: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    """Return (status, private details) for one F/X pair."""
    private: dict[str, Any] = {"schema": PRIVATE_SCHEMA, "row": None, "kind": None,
                               "field": None}
    if a["start_digest"] != b["start_digest"]:
        return "start_digest_mismatch", {**private, "field": "start_digest"}
    if a["seeds"]["start_seed"] != b["seeds"]["start_seed"] or \
            a["seeds"]["repetition"] != b["seeds"]["repetition"]:
        return "worker_seed_mismatch", {**private, "field": "worker_seed"}
    if a["seeds"]["verify_seed_base"] != b["seeds"]["verify_seed_base"] or \
            a["seeds"]["verify_split_policy"] != b["seeds"]["verify_split_policy"]:
        return "split_seed_mismatch", {**private, "field": "split_seed"}

    rows_a = a["a4_rows"]
    rows_b = b["a4_rows"]
    by_key_a = {(r["trial"], r["epoch"]): r for r in rows_a}
    by_key_b = {(r["trial"], r["epoch"]): r for r in rows_b}
    trials = sorted(set(a["ledger"]) | set(b["ledger"]))
    # A trial that exists in only one campaign ends the common part (an early-ended
    # campaign is compared over what both recorded).
    common_trials = sorted(set(a["ledger"]) & set(b["ledger"]))
    divergence = None
    checked_trials: list[int] = []
    max_trial = max(common_trials) if common_trials else 0
    for trial in range(1, max_trial + 1):
        la = a["ledger"].get(trial)
        lb = b["ledger"].get(trial)
        if la is None or lb is None:
            return "missing_field", {**private, "row": trial, "field": "ledger_trial"}
        checked_trials.append(trial)
        for epoch in ("E0", "E1", "E2"):
            ra = by_key_a.get((trial, epoch))
            rb = by_key_b.get((trial, epoch))
            if ra is None and rb is None:
                continue
            if ra is None or rb is None:
                return "missing_field", {**private, "row": trial, "kind": "missing_action_row",
                                         "field": "a4_row"}
            if ra["history"] != rb["history"]:
                _kind = "execute_action" if ra["action"] != rb["action"] else "common"
                return "history_mismatch", {**private, "row": ra["index"],
                                            "kind": _kind, "field": "history"}
            if ra["proposal"] != rb["proposal"]:
                _kind = "execute_action" if ra["action"] != rb["action"] else "common"
                return "proposal_mismatch", {**private, "row": ra["index"],
                                             "kind": _kind, "field": "proposal"}
            if la["proposer_seeds"] != lb["proposer_seeds"]:
                _kind = "execute_action" if ra["action"] != rb["action"] else "common"
                return "proposer_seed_mismatch", {**private, "row": ra["index"],
                                                  "kind": _kind,
                                                  "field": "proposer_seed"}
            if divergence is None and ra["action"] != rb["action"]:
                divergence = {"kind": "execute_action", "row": ra["index"],
                              "trial": trial, "epoch": epoch}
                break
        if divergence is not None:
            break
        if la["decision"] != lb["decision"]:
            divergence = {"kind": "keep_decision", "row": trial, "trial": trial}
            break

    # With no divergence in the common ledger trials, compare the next trial's E0 row
    # in both arms: common pre-action inputs first, then the action (a genuine E0 stop
    # against another action is the first divergence; one arm with that row and the other
    # without it, with no earlier divergence, is refused).
    if divergence is None:
        next_trial = max_trial + 1
        ra_next = by_key_a.get((next_trial, "E0"))
        rb_next = by_key_b.get((next_trial, "E0"))
        if (ra_next is None) != (rb_next is None):
            return "missing_field", {**private, "row": next_trial,
                                     "kind": "missing_action_row", "field": "a4_row"}
        if ra_next is not None and rb_next is not None:
            same_action = ra_next["action"] == rb_next["action"]
            _kind = "execute_action" if not same_action else "common"
            if ra_next["history"] != rb_next["history"]:
                return "history_mismatch", {**private, "row": ra_next["index"],
                                            "kind": _kind, "field": "history"}
            if ra_next["proposal"] != rb_next["proposal"]:
                return "proposal_mismatch", {**private, "row": ra_next["index"],
                                             "kind": _kind, "field": "proposal"}
            if not same_action:
                divergence = {"kind": "execute_action", "row": ra_next["index"],
                              "trial": next_trial, "epoch": "E0"}

    # Without a divergence both campaigns spend the same budget.  A shorter one is
    # then a lost tail, unless its terminal record documents an early end.
    if divergence is None and len(a["ledger"]) != len(b["ledger"]):
        shorter = a if len(a["ledger"]) < len(b["ledger"]) else b
        if not shorter.get("documented_end"):
            return "missing_field", {**private, "row": max_trial + 1, "field": "ledger_trial"}

    # Compare all common rows up to the divergence.  For an action divergence the
    # divergence row itself must still have equal pre-action inputs; a keep divergence
    # includes all action rows of that trial.
    if divergence is None:
        limit_trial = max_trial
    else:
        limit_trial = min(int(divergence["trial"]), max_trial)
    for trial in range(1, limit_trial + 1):
        la = a["ledger"][trial]
        lb = b["ledger"][trial]
        # The final decision follows E1 execution and E2 verification. It may
        # differ on the divergence trial itself, including after a changed action.
        # Still check the shared inputs and any pre-action measurement below.
        if (divergence is None or trial < divergence["trial"]) and la["decision"] != lb["decision"]:
            return "pair_identity_mismatch", {**private, "row": trial,
                                              "kind": "keep_decision",
                                              "field": "keep_decision"}
        action_divergence_trial = bool(
            divergence is not None and divergence["kind"] == "execute_action"
            and divergence["trial"] == trial)
        for epoch in ("E0", "E1", "E2"):
            if action_divergence_trial:
                order = {"E0": 0, "E1": 1, "E2": 2}
                if order[epoch] > order.get(str(divergence.get("epoch")), 2):
                    continue
            ra = by_key_a.get((trial, epoch))
            rb = by_key_b.get((trial, epoch))
            if ra is None or rb is None:
                continue
            if ra["history"] != rb["history"]:
                return "history_mismatch", {**private, "row": ra["index"],
                                            "kind": divergence["kind"] if divergence else "common",
                                            "field": "history"}
            if ra["proposal"] != rb["proposal"]:
                return "proposal_mismatch", {**private, "row": ra["index"],
                                             "kind": divergence["kind"] if divergence else "common",
                                             "field": "proposal"}
            if la["proposer_seeds"] != lb["proposer_seeds"]:
                return "proposer_seed_mismatch", {**private, "row": ra["index"],
                                                  "kind": divergence["kind"] if divergence else "common",
                                                  "field": "proposer_seed"}
            if not action_divergence_trial and la["verify_seeds"] != lb["verify_seeds"]:
                return "split_seed_mismatch", {**private, "row": ra["index"],
                                               "kind": divergence["kind"] if divergence else "common",
                                               "field": "split_seed"}
        skip_measurement = bool(
            action_divergence_trial and str(divergence.get("epoch")) != "E2")
        if not skip_measurement:
            ma = la.get("measurement") or {}
            mb = lb.get("measurement") or {}
            for field in MEASUREMENT_FIELDS:
                va = ma.get(field, _MISSING)
                vb = mb.get(field, _MISSING)
                if va is _MISSING or vb is _MISSING or va != vb:
                    return "measurement_mismatch", {
                        **private, "row": trial, "kind": "measurement", "field": field}
            # failure_category is overwritten by the keep decision on valid runs
            # (e.g. degraded_metric on discard), so only a non-success/invalid run
            # compares it as part of the crash/failure state.
            if ma.get("execution_status") != "success" or ma.get("validity_status") != "valid":
                va = ma.get("failure_category", _MISSING)
                vb = mb.get("failure_category", _MISSING)
                if va is _MISSING or vb is _MISSING or va != vb:
                    return "measurement_mismatch", {
                        **private, "row": trial, "kind": "measurement",
                        "field": "failure_category"}
            vma = la.get("verify_metrics")
            vmb = lb.get("verify_metrics")
            if vma is not None and vmb is not None:
                for field in ("candidate_metrics", "incumbent_metrics"):
                    va = vma.get(field, _MISSING)
                    vb = vmb.get(field, _MISSING)
                    if va is _MISSING or vb is _MISSING or va != vb:
                        return "measurement_mismatch", {
                            **private, "row": trial, "kind": "measurement", "field": field}
    if not (a.get("complete") and b.get("complete")):
        return "incomplete_arm", {**private, "row": None, "kind": "incomplete_arm",
                                  "field": "terminal_status"}
    if divergence is not None:
        private = {**private, "row": divergence["row"], "kind": divergence["kind"]}
    return "pass", private


def check_pair(start: Mapping[str, Any], manifests: Mapping[str, Mapping[str, Any]],
               attempt_dirs: Mapping[str, Path], terminals: Mapping[str, Mapping[str, Any] | None]
               ) -> dict[str, Any]:
    """Check one start's arms pairwise up to each pair's first divergence.

    The pilot has F and X; the confirmation has F, X and L.  Every pair of a start's
    arms is checked and one failing pair stops the start.  Public output is ``pass``
    or a fixed code; row/kind/field details stay private.
    """
    raw_arms = [str(a) for a in start.get("arm_order") or []]
    present = set(raw_arms)
    base = {"schema": SCHEMA, "campaign_id": str(start.get("campaign_id")),
            "task": str(start.get("task")), "start_seed": int(start.get("start_seed"))}
    if not present <= {"F", "X", "L"} or not (
            present <= {"L"} or present in ({"F", "X"}, {"F", "X", "L"})):
        return {"public": {**base, "arms": raw_arms, "status": "pair_identity_mismatch"},
                "private": {"schema": PRIVATE_SCHEMA, "row": None, "kind": None,
                            "field": "arms"}}
    arms = [arm for arm in ("F", "X", "L") if arm in present]
    if len(arms) <= 1:
        # No pair exists for a one-arm start (the historical L-only shape).
        return {"public": {**base, "arms": arms, "status": "pass"},
                "private": {"schema": PRIVATE_SCHEMA, "row": None, "kind": None,
                            "field": None}}
    loaded: dict[str, dict[str, Any]] = {}
    for arm in arms:
        if arm not in attempt_dirs:
            return {"public": {**base, "arms": arms, "status": "missing_field"},
                    "private": {"schema": PRIVATE_SCHEMA, "row": None,
                                "kind": "missing_arm", "field": arm}}
        cdir = _campaign_dir(attempt_dirs[arm], str(start["campaign_id"]),
                             terminals.get(arm))
        try:
            loaded[arm] = _load_arm(arm, cdir, manifests[arm], start, terminals.get(arm))
        except PairCheckError as exc:
            return {"public": {**base, "arms": arms, "status": exc.code},
                    "private": {"schema": PRIVATE_SCHEMA, "row": exc.row,
                                "kind": "load_error",
                                "field": exc.field or exc.code, "detail": exc.detail}}
    first_private = None
    for index, arm_a in enumerate(arms):
        for arm_b in arms[index + 1:]:
            status, private = _compare_arm_pair(loaded[arm_a], loaded[arm_b])
            if status not in PUBLIC_FAILURE_CODES and status != "pass":
                status = "other"
            if status != "pass":
                return {"public": {**base, "arms": arms, "status": status},
                        "private": private}
            if first_private is None:
                first_private = private
    return {"public": {**base, "arms": arms, "status": "pass"},
            "private": first_private}
