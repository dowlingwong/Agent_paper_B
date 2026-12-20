"""§4F decision-boundary checkpoint: CPU prototype (Local -83, owner decision B4F-SEGMENT-20).

INACTIVE.  No launch, runner, executor, controller, ladder or proof path imports this module, and
it opens no lease, GPU, socket, model, sidecar or protected read.  It exists only so that the
matched CPU tests (uninterrupted run against a fresh-process split run) can exercise one explicit
protocol.  Any execution change needs an independent technical review and a Science review first;
CPU agreement does not show GPU equivalence.

Protocol (one segment = one process):

1. A *prospective, outcome-independent* trigger, frozen before the start, may request a pause.  It
   sees only resource fields (``RESOURCE_FIELDS``); any other key is a STOP.
2. A pause is taken only at a **decision boundary**: the last decision's ledger record is appended,
   its pending guard is released, no send / worker / update / audit is in flight and the next
   decision has not started (``check_boundary``).
3. One atomic checkpoint binds identity (start, arm, order, versions, model, inputs, artifacts), the
   exact history (ledger, events, forecast ledger, workspace), search / selector / recorder state,
   random streams, pending IDs, every counter, charge, audit and STOP state
   (``write_checkpoint``: blobs + manifest written to a temporary directory, each file fsynced,
   directory renamed, parent fsynced, then the ``CURRENT`` pointer replaced the same way).
4. The pausing process confirms the release of every resource it owns (``record_release``); an
   unconfirmed release is a STOP.
5. A fresh process claims the resume exactly once (``ResumeClaim``, O_EXCL), verifies every digest
   (``load_checkpoint``), reconciles **once** against the observed state (``reconcile_once``) and
   resumes **only** the next uncommitted decision (``resume_plan``).  It never replays a completed
   operation (``NoReplayGuard``).
6. Ambiguous in-flight work, corruption, stale identity or conflicting ownership: STOP and reconcile.
   A terminal STOP recorded in the checkpoint is never overridden.
7. Release and restart time and cost are recorded; counters and allowances are carried, never reset
   (``carry_allowances``).

Mid-decision interference that changes an outcome cannot be repaired by rolling the decision back:
this protocol only moves the process boundary between committed decisions.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import shutil
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Mapping

SCHEMA = "b4f_decision_boundary_checkpoint/v0-proto"
RELEASE_SCHEMA = "b4f_checkpoint_release/v0-proto"
CLAIM_SCHEMA = "b4f_checkpoint_resume_claim/v0-proto"
RECONCILE_SCHEMA = "b4f_checkpoint_reconcile/v0-proto"
TRIGGER_SCHEMA = "b4f_pause_trigger/v0-proto"

# The only fields a pause trigger may read.  No metric, decision, keep, proposal, forecast or
# score can reach it, so a pause cannot depend on the outcome of the search.
RESOURCE_FIELDS = frozenset({
    "next_index", "held_card_seconds", "lease_remaining_s", "wall_s_since_segment_start",
    "worker_runs_used", "llm_calls_used",
})

BINDING_KEYS = (
    "start_id", "unit_id", "attempt_id", "arm", "arm_order", "arm_index", "task", "start_seed",
    "code_versions", "model_pin", "input_digests", "artifact_digests",
)
STATE_SECTIONS = (
    "loop", "controller", "recorder", "limits", "budget_guard", "manager", "worker",
    "random_streams", "pending_ids", "charges", "audit", "stop",
)
# Event types that close one committed decision in the pinned harness loop
# (campaign.py:1954-1969 at 9bb4168).
COMMIT_EVENTS = ("trial_record_appended", "pending_guard_released")
TERMINAL_STOP_STATUSES = frozenset({"STOP", "BUDGET_STOP", "TERMINAL"})


class CheckpointStop(RuntimeError):
    """Refusal: the caller must stop and reconcile.  ``reason`` is a stable code."""

    def __init__(self, reason: str, detail: str = ""):
        super().__init__(f"{reason}: {detail}" if detail else reason)
        self.reason = reason
        self.detail = detail


# ----------------------------------------------------------------------------- helpers

def canonical(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_json(obj: Any) -> str:
    return sha256_bytes(canonical(obj))


def _fsync_dir(path: Path) -> None:
    fd = os.open(str(path), os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _write_fsync(path: Path, data: bytes) -> None:
    with open(path, "wb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())


def atomic_replace(path: Path, data: bytes) -> None:
    """Write ``data`` to ``path`` with fsync + rename + parent fsync."""
    path = Path(path)
    tmp = path.with_name(f".{path.name}.tmp-{os.getpid()}")
    _write_fsync(tmp, data)
    os.replace(tmp, path)
    _fsync_dir(path.parent)


# ----------------------------------------------------------------------------- trigger

@dataclass(frozen=True)
class ProspectiveTrigger:
    """A pause rule frozen before the start; it reads resource fields only.

    ``pause_at`` lists decision indices fixed in advance (the matched tests use this form);
    ``held_card_seconds_ceiling`` pauses at the first boundary at or after a resource ceiling.
    Both are prospective: they are fixed before any outcome exists and are bound into every
    checkpoint by digest.
    """

    pause_at: tuple[int, ...] = ()
    held_card_seconds_ceiling: float | None = None
    frozen_before_start: bool = True

    def spec(self) -> dict[str, Any]:
        return {"schema": TRIGGER_SCHEMA, "pause_at": list(self.pause_at),
                "held_card_seconds_ceiling": self.held_card_seconds_ceiling,
                "frozen_before_start": self.frozen_before_start}

    def digest(self) -> str:
        return sha256_json(self.spec())

    def should_pause(self, view: Mapping[str, Any]) -> bool:
        if not self.frozen_before_start:
            raise CheckpointStop("trigger_not_prospective", "the trigger was not frozen before the start")
        extra = sorted(set(view) - RESOURCE_FIELDS)
        if extra:
            raise CheckpointStop("outcome_dependent_trigger",
                                 f"trigger view carries non-resource fields {extra}")
        index = view.get("next_index")
        if type(index) is not int or index < 0:
            raise CheckpointStop("trigger_view_invalid", "next_index must be a non-negative int")
        if index in self.pause_at:
            return True
        ceiling = self.held_card_seconds_ceiling
        held = view.get("held_card_seconds")
        if ceiling is not None and held is not None:
            if not (isinstance(held, (int, float)) and math.isfinite(float(held))):
                raise CheckpointStop("trigger_view_invalid", "held_card_seconds must be finite")
            return float(held) >= float(ceiling)
        return False


# ----------------------------------------------------------------------------- boundary

def check_boundary(*, next_index: int, ledger_rows: list[Mapping[str, Any]],
                   events: list[Mapping[str, Any]], pending_guard_paths: Iterable[Path],
                   in_flight_sends: int, live_worker_children: int, audit_in_progress: bool,
                   forecast_ledger_count: int | None = None) -> dict[str, Any]:
    """Refuse unless the last decision is durably committed and nothing is in flight."""
    problems: list[str] = []
    # Harness budget indices are 1-based (BudgetState.next_budget_index = consumed + 1).
    if type(next_index) is not int or next_index < 1:
        raise CheckpointStop("not_at_decision_boundary", "next_index must be an int >= 1")
    indices = [int(row.get("budget_index", -1)) for row in ledger_rows]
    if indices != list(range(1, next_index)):
        problems.append(f"ledger indices {indices} are not 1..{next_index - 1}")
    pending = [str(p) for p in pending_guard_paths if Path(p).exists()]
    if pending:
        problems.append(f"pending guard present {pending}")
    if in_flight_sends:
        problems.append(f"{in_flight_sends} proposer send(s) reserved without answer or abandonment")
    if live_worker_children:
        problems.append(f"{live_worker_children} worker child process(es) alive")
    if audit_in_progress:
        problems.append("an audit is in progress")
    started = {int(e["payload"]["budget_index"]) for e in events
               if e.get("event_type") == "trial_started"
               and isinstance(e.get("payload"), Mapping) and "budget_index" in e["payload"]}
    if next_index in started:
        problems.append(f"decision {next_index} has already started")
    if next_index > 1:
        trial_id_suffix = f"-trial-{next_index - 1:03d}"
        closing = [e.get("event_type") for e in events
                   if str(e.get("trial_id") or "").endswith(trial_id_suffix)]
        for kind in COMMIT_EVENTS:
            if kind not in closing:
                problems.append(f"decision {next_index - 1} lacks the {kind} event")
        if closing and closing[-1] != COMMIT_EVENTS[-1]:
            problems.append(f"decision {next_index - 1} has events after {COMMIT_EVENTS[-1]}")
    if problems:
        raise CheckpointStop("not_at_decision_boundary", "; ".join(problems))
    return {"next_index": next_index, "ledger_records": len(ledger_rows),
            "forecast_ledger_count": forecast_ledger_count, "checked_utc": _utc()}


def _utc() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


# ----------------------------------------------------------------------------- I1 observer (add. 7)

# The candidate harness's BoundaryState schema (``campaign.BOUNDARY_SCHEMA``, I1 harness candidate).
HARNESS_BOUNDARY_SCHEMA = "campaign_boundary/v1"
OBSERVER_SCHEMA = "b4f_boundary_observer/v1-proto"


def harness_state_sha256(state: Any) -> str:
    """Recompute the harness ``BoundaryState.state_sha256`` independently of the harness."""
    return sha256_json(state.digest_fields())


def _file_sha256(path: Path) -> str:
    return sha256_bytes(Path(path).read_bytes())


class BoundaryObserver:
    """The Q1/I1 observer: called by the harness only after a decision is durably committed.

    It replaces reading the ``run_real_campaign`` frame (batches 1–3, test-only).  At each
    boundary it verifies, independently of the harness:

    * the schema and the cursor (``records_on_disk == next_budget_index - 1``, the last event is
      this decision's guard release);
    * the complete state digest (``state_sha256`` recomputed from the shown fields);
    * the ledger and event digests (both files re-hashed from disk);
    * that the caller has no outstanding effect (``outstanding`` returns problems: open sends,
      live worker children, a running audit) and no terminal cause (``terminal_cause``).

    Any failure is a ``CheckpointStop`` (stop and reconcile; nothing pauses).  Only then may the
    prospective trigger (resource fields only) request a pause, by raising ``pause_exc`` (the
    harness ``CampaignPause``, passed in so this module imports no harness code).  A pause at a
    terminal boundary is never requested.
    """

    def __init__(self, trigger: ProspectiveTrigger, *, pause_exc: type[BaseException],
                 resource_view: Any = None, outstanding: Any = None, terminal_cause: Any = None,
                 deadline_monotonic: float | None = None, stack_codec: Any = None):
        self.stack_codec = stack_codec
        self.trigger = trigger
        self.pause_exc = pause_exc
        self.resource_view = resource_view
        self.outstanding = outstanding
        self.terminal_cause = terminal_cause
        self.deadline = deadline_monotonic
        self.started = time.monotonic()
        self.observed: dict[int, dict[str, Any]] = {}
        self.paused: tuple[int, Any] | None = None

    def verify(self, state: Any) -> dict[str, Any]:
        problems: list[str] = []
        if getattr(state, "schema", None) != HARNESS_BOUNDARY_SCHEMA:
            raise CheckpointStop("not_at_decision_boundary", f"boundary schema {getattr(state, 'schema', None)!r}")
        if harness_state_sha256(state) != state.state_sha256:
            problems.append("boundary state digest does not match its fields")
        nxt = int(state.next_budget_index)
        if int(state.records_on_disk) != nxt - 1 or int(state.consumed_trials) != nxt - 1:
            problems.append(f"cursor {nxt} does not follow {state.records_on_disk} durable records")
        if int(state.budget_index) != nxt - 1:
            problems.append(f"boundary of decision {state.budget_index} reports next index {nxt}")
        if Path(state.records_path).is_file():
            if _file_sha256(Path(state.records_path)) != state.ledger_sha256:
                problems.append("ledger on disk differs from the boundary digest")
        else:
            problems.append("ledger missing at the boundary")
        if state.events_path is None:
            problems.append("no event stream at the boundary (the §4F path always has one)")
        elif _file_sha256(Path(state.events_path)) != state.events_sha256:
            problems.append("event stream on disk differs from the boundary digest")
        if state.last_event_type != COMMIT_EVENTS[-1]:
            problems.append(f"last event {state.last_event_type!r} is not {COMMIT_EVENTS[-1]}")
        if self.outstanding is not None:
            problems.extend(str(p) for p in (self.outstanding(state) or ()))
        if problems:
            raise CheckpointStop("not_at_decision_boundary", "; ".join(problems))
        cause = self.terminal_cause(state) if self.terminal_cause is not None else None
        return {"next_index": nxt, "terminal": bool(state.terminal) or cause is not None,
                "terminal_cause": cause}

    def __call__(self, state: Any) -> None:
        checked = self.verify(state)
        nxt = checked["next_index"]
        self.observed[nxt] = boundary_loop(state, self.stack_codec)
        if checked["terminal"]:
            return
        view: dict[str, Any] = {"next_index": nxt,
                                "worker_runs_used": int(state.compute_budget.get("worker_runs", 0)),
                                "llm_calls_used": int(state.compute_budget.get("llm_calls", 0)),
                                "wall_s_since_segment_start": time.monotonic() - self.started}
        if self.resource_view is not None:
            view.update(self.resource_view(state))
        due = self.trigger.should_pause(view)
        if not due and self.deadline is not None and time.monotonic() >= self.deadline:
            due = True  # resource trigger: the segment's wall-clock allowance is used up
        if due:
            self.paused = (nxt, state)
            raise self.pause_exc(f"{TRIGGER_SCHEMA}:{self.trigger.digest()}")


def boundary_loop(state: Any, stack_codec: Any = None) -> dict[str, Any]:
    """The checkpoint ``loop`` section from a harness ``BoundaryState`` (no frame access).

    ``stack_codec`` serialises one incumbent entry with its file contents (needed to resume);
    the harness per-file digests are kept beside it and checked on restore
    (``verify_stack_contents``)."""
    return {
        "next_index": int(state.next_budget_index),
        "budget_total": int(state.total_trials),
        "current_best": state.current_best,
        "incumbent_stack": ([stack_codec(e) for e in state.incumbent_stack] if stack_codec is not None
                            else [dict(e) for e in state.incumbent_stack_digest]),
        "incumbent_stack_digest": [dict(e) for e in state.incumbent_stack_digest],
        "seen_effective_hashes": list(state.seen_effective_hashes),
        "seen_active_hashes": list(state.seen_active_hashes),
        "compute_budget": {k: v for k, v in state.compute_budget.items() if k != "exhausted"},
        "incumbent_effective_sha256": state.incumbent_effective_sha256,
        "pending_unknown_marker": bool(state.pending_unknown_marker),
        "records_in_memory": int(state.records_in_memory),
        "harness_boundary": {"state_sha256": state.state_sha256, "ledger_sha256": state.ledger_sha256,
                             "ledger_bytes": int(state.ledger_bytes), "events_sha256": state.events_sha256,
                             "events_count": state.events_count, "trial_id": state.trial_id},
    }


def verify_stack_contents(loop: Mapping[str, Any], decoded: list[Mapping[str, bytes | None] | None]) -> None:
    """Refuse a restored incumbent stack whose file contents do not hash to the boundary digests."""
    want = loop.get("incumbent_stack_digest")
    if want is None:
        raise CheckpointStop("checkpoint_incomplete", "no incumbent stack digests (pre-I1 checkpoint)")
    if len(want) != len(decoded):
        raise CheckpointStop("state_inconsistent", "incumbent stack depth differs from the boundary")
    for i, (meta, files) in enumerate(zip(want, decoded)):
        got = None if files is None else {k: (None if v is None else sha256_bytes(v))
                                          for k, v in sorted(files.items())}
        if got != meta.get("files"):
            raise CheckpointStop("state_inconsistent", f"incumbent entry {i} contents differ from the boundary")


def verify_paused_files(doc: Mapping[str, Any], ledger: bytes | None, events: bytes | None) -> None:
    """On resume: the restored ledger is the boundary ledger and the events are the boundary events
    plus exactly one ``campaign_paused`` naming this boundary.  Anything else refuses."""
    hb = (doc.get("state", {}).get("loop") or {}).get("harness_boundary")
    if not hb:
        raise CheckpointStop("checkpoint_incomplete", "no harness boundary digests (pre-I1 checkpoint)")
    if ledger is None or sha256_bytes(ledger) != hb["ledger_sha256"]:
        raise CheckpointStop("reconcile_failed", "restored ledger differs from the boundary ledger")
    lines = (events or b"").splitlines(keepends=True)
    count = hb["events_count"]
    if count is None or len(lines) != int(count) + 1:
        raise CheckpointStop("reconcile_failed", "event stream is not the boundary events plus one pause")
    if sha256_bytes(b"".join(lines[:-1])) != hb["events_sha256"]:
        raise CheckpointStop("reconcile_failed", "restored events differ from the boundary events")
    try:
        last = json.loads(lines[-1])
    except ValueError as exc:
        raise CheckpointStop("checkpoint_corrupt", "pause event unreadable") from exc
    if last.get("event_type") != "campaign_paused" or \
            (last.get("payload") or {}).get("state_sha256") != hb["state_sha256"]:
        raise CheckpointStop("reconcile_failed", "the last event is not the pause of this boundary")


# ----------------------------------------------------------------------------- checkpoint

def _require_binding(binding: Mapping[str, Any]) -> None:
    missing = [k for k in BINDING_KEYS if k not in binding or binding[k] in (None, "")]
    if missing:
        raise CheckpointStop("binding_incomplete", f"missing {missing}")


def _require_state(state: Mapping[str, Any]) -> None:
    missing = [k for k in STATE_SECTIONS if k not in state]
    if missing:
        raise CheckpointStop("state_incomplete", f"missing {missing}")


def write_checkpoint(root: Path, *, segment: int, binding: Mapping[str, Any],
                     state: Mapping[str, Any], files: Mapping[str, Path],
                     boundary: Mapping[str, Any], trigger: ProspectiveTrigger,
                     previous_digest: str | None = None,
                     inject_fault: str | None = None) -> dict[str, Any]:
    """Write checkpoint ``segment`` under ``root`` atomically; return its manifest.

    ``inject_fault`` is a test hook (``"before_rename"`` / ``"before_pointer"``) that aborts the
    write at that point, leaving exactly the state a crash would leave.
    """
    _require_binding(binding)
    _require_state(state)
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    name = f"ckpt-{int(segment):03d}"
    final = root / name
    if final.exists():
        raise CheckpointStop("checkpoint_exists", f"{final} already exists (no overwrite)")
    tmp = root / f".{name}.tmp-{os.getpid()}"
    if tmp.exists():
        shutil.rmtree(tmp)
    (tmp / "blobs").mkdir(parents=True)
    blobs: dict[str, dict[str, Any]] = {}
    for key, src in sorted(files.items()):
        src = Path(src)
        if src.is_symlink():
            raise CheckpointStop("checkpoint_input_symlink", str(src))
        if not src.exists():
            blobs[key] = {"present": False}
            continue
        data = src.read_bytes()
        digest = sha256_bytes(data)
        _write_fsync(tmp / "blobs" / digest, data)
        blobs[key] = {"present": True, "sha256": digest, "bytes": len(data)}
    _fsync_dir(tmp / "blobs")
    doc = {
        "schema": SCHEMA, "segment": int(segment), "binding": dict(binding),
        "binding_sha256": sha256_json(dict(binding)), "state": dict(state),
        "files": blobs, "boundary": dict(boundary), "trigger": trigger.spec(),
        "trigger_sha256": trigger.digest(), "previous_checkpoint_sha256": previous_digest,
        "written_utc": _utc(),
    }
    doc["checkpoint_sha256"] = sha256_json({k: v for k, v in doc.items() if k != "checkpoint_sha256"})
    _write_fsync(tmp / "checkpoint.json", canonical(doc) + b"\n")
    _fsync_dir(tmp)
    if inject_fault == "before_rename":
        raise CheckpointStop("injected_fault", "crash before the directory rename")
    os.rename(tmp, final)
    _fsync_dir(root)
    if inject_fault == "before_pointer":
        raise CheckpointStop("injected_fault", "crash before the CURRENT pointer")
    atomic_replace(root / "CURRENT", canonical({"name": name, "sha256": doc["checkpoint_sha256"]}) + b"\n")
    return doc


_CKPT_DIR = re.compile(r"^ckpt-(\d{3})$")


def _checkpoint_dirs(root: Path) -> list[str]:
    return sorted(p.name for p in Path(root).iterdir() if p.is_dir() and _CKPT_DIR.match(p.name))


def load_checkpoint(root: Path) -> dict[str, Any]:
    """Load the checkpoint named by ``CURRENT`` and verify every digest; refuse anything else."""
    root = Path(root)
    pointer_path = root / "CURRENT"
    if not pointer_path.is_file():
        published = _checkpoint_dirs(root) if root.is_dir() else []
        if published:  # add. 10 N1: a crash after the rename, before the pointer
            raise CheckpointStop("checkpoint_unpointed", f"published checkpoint(s) {published} but no CURRENT")
        raise CheckpointStop("checkpoint_missing", f"no CURRENT pointer under {root}")
    try:
        pointer = json.loads(pointer_path.read_text(encoding="utf-8"))
        name, want = str(pointer["name"]), str(pointer["sha256"])
    except (ValueError, KeyError, TypeError) as exc:
        raise CheckpointStop("checkpoint_corrupt", f"CURRENT unreadable: {type(exc).__name__}") from exc
    stray = sorted(p.name for p in root.iterdir() if p.name.startswith(".ckpt-"))
    if stray:
        raise CheckpointStop("checkpoint_ambiguous", f"interrupted checkpoint write(s) present {stray}")
    newer = [n for n in _checkpoint_dirs(root) if n > name]  # add. 10 N1
    if newer:
        raise CheckpointStop("checkpoint_unpointed",
                             f"published checkpoint(s) {newer} newer than CURRENT {name!r}")
    path = root / name / "checkpoint.json"
    try:
        raw = path.read_bytes()
        doc = json.loads(raw)
    except (OSError, ValueError) as exc:
        raise CheckpointStop("checkpoint_corrupt", f"{path}: {type(exc).__name__}") from exc
    if doc.get("schema") != SCHEMA:
        raise CheckpointStop("checkpoint_corrupt", "schema mismatch")
    body = {k: v for k, v in doc.items() if k != "checkpoint_sha256"}
    if sha256_json(body) != doc.get("checkpoint_sha256") or doc.get("checkpoint_sha256") != want:
        raise CheckpointStop("checkpoint_corrupt", "checkpoint digest mismatch")
    if sha256_json(doc["binding"]) != doc.get("binding_sha256"):
        raise CheckpointStop("checkpoint_corrupt", "binding digest mismatch")
    for key, meta in doc["files"].items():
        if not meta.get("present"):
            continue
        blob = root / name / "blobs" / meta["sha256"]
        if not blob.is_file() or sha256_bytes(blob.read_bytes()) != meta["sha256"]:
            raise CheckpointStop("checkpoint_corrupt", f"blob {key} missing or altered")
    doc["_dir"] = str(root / name)
    return doc


def blob_bytes(doc: Mapping[str, Any], key: str) -> bytes | None:
    meta = doc["files"].get(key)
    if meta is None:
        raise CheckpointStop("checkpoint_incomplete", f"no file entry {key}")
    if not meta.get("present"):
        return None
    return (Path(doc["_dir"]) / "blobs" / meta["sha256"]).read_bytes()


# ----------------------------------------------------------------------------- release / claim

def record_release(root: Path, doc: Mapping[str, Any], *, owned: Mapping[str, bool],
                   release_started_ns: int, release_ended_ns: int,
                   cost: Mapping[str, float]) -> dict[str, Any]:
    """Persist the confirmed release of every resource the pausing process owned."""
    unconfirmed = sorted(k for k, ok in owned.items() if ok is not True)
    if not owned or unconfirmed:
        raise CheckpointStop("release_unconfirmed", f"unconfirmed: {unconfirmed or 'none listed'}")
    rec = {"schema": RELEASE_SCHEMA, "checkpoint_sha256": doc["checkpoint_sha256"],
           "owned": dict(owned), "release_seconds": (release_ended_ns - release_started_ns) / 1e9,
           "cost": dict(cost), "released_utc": _utc()}
    path = Path(root) / f"release-{int(doc['segment']):03d}.json"
    if path.exists():
        raise CheckpointStop("release_exists", str(path))
    atomic_replace(path, canonical(rec) + b"\n")
    return rec


class ResumeClaim:
    """Exactly one resume per checkpoint: O_EXCL claim file carrying the claimant identity."""

    def __init__(self, root: Path, doc: Mapping[str, Any], *, claimant: str,
                 expected_binding_sha256: str):
        self.root, self.doc, self.claimant = Path(root), doc, str(claimant)
        if doc["binding_sha256"] != expected_binding_sha256:
            raise CheckpointStop("stale_identity", "checkpoint binding differs from the resuming start")
        if doc["state"]["stop"].get("terminal"):
            raise CheckpointStop("terminal_stop", f"checkpoint records terminal STOP "
                                 f"{doc['state']['stop'].get('reason')!r}; never overridden")
        release = self.root / f"release-{int(doc['segment']):03d}.json"
        if not release.is_file():
            raise CheckpointStop("release_unconfirmed", "no release record for this checkpoint")
        rel = json.loads(release.read_text(encoding="utf-8"))
        if rel.get("checkpoint_sha256") != doc["checkpoint_sha256"]:
            raise CheckpointStop("release_unconfirmed", "release record names another checkpoint")
        self.path = self.root / f"resume-{int(doc['segment']):03d}.claim"
        try:
            fd = os.open(str(self.path), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError as exc:
            other = self.path.read_text(encoding="utf-8", errors="replace").strip()
            raise CheckpointStop("duplicate_resume", f"already claimed: {other[:200]}") from exc
        try:
            os.write(fd, canonical({"schema": CLAIM_SCHEMA, "claimant": self.claimant,
                                    "checkpoint_sha256": doc["checkpoint_sha256"],
                                    "pid": os.getpid(), "claimed_utc": _utc()}) + b"\n")
            os.fsync(fd)
        finally:
            os.close(fd)
        _fsync_dir(self.root)
        self.reconciled = False


# add. 10 M1: every observation is required.  A failed or ambiguous query never proves absence, so
# a missing key (or ``None``) refuses as ``reconcile_incomplete``; it is never read as "clean".
OBSERVATION_KEYS = ("ledger_sha256", "ledger_records", "pending_guards", "other_owner",
                    "unknown_remote_jobs", "later_checkpoint")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")


def _observation_problems(observed: Mapping[str, Any]) -> list[str]:
    bad: list[str] = []
    for key in OBSERVATION_KEYS:
        if key not in observed or observed[key] is None:
            bad.append(f"{key} not observed")
    if bad:
        return bad
    if not isinstance(observed["ledger_sha256"], str) or not _SHA256.match(observed["ledger_sha256"]):
        bad.append("ledger_sha256 is not a sha256 digest")
    if isinstance(observed["ledger_records"], bool) or not isinstance(observed["ledger_records"], int):
        bad.append("ledger_records is not an integer")
    for key in ("pending_guards", "other_owner", "unknown_remote_jobs", "later_checkpoint"):
        if not isinstance(observed[key], (list, tuple)):
            bad.append(f"{key} is not an observed list (got {type(observed[key]).__name__})")
    return bad


def observe_checkpoint_root(root: Path, doc: Mapping[str, Any], claim: "ResumeClaim") -> dict[str, list[str]]:
    """Disk observations of the checkpoint root: later checkpoints and other owners' claims."""
    root = Path(root)
    seg = int(doc["segment"])
    later = [n for n in _checkpoint_dirs(root) if int(n[len("ckpt-"):]) > seg]
    later += sorted(p.name for p in root.iterdir() if p.name.startswith(".ckpt-"))
    others = sorted(p.name for p in root.glob("resume-*.claim")
                    if p.resolve() != Path(claim.path).resolve() and int(p.name[7:10]) >= seg)
    return {"later_checkpoint": later, "other_owner": others}


def observe_ledger(path: Path) -> dict[str, Any]:
    """The live ledger as it is on disk; an absent ledger is not an observation of an empty one."""
    path = Path(path)
    if not path.is_file():
        return {}
    data = path.read_bytes()
    return {"ledger_sha256": sha256_bytes(data),
            "ledger_records": sum(1 for line in data.splitlines() if line.strip())}


def reconcile_once(claim: ResumeClaim, *, observed: Mapping[str, Any]) -> dict[str, Any]:
    """Compare the observed world with the checkpoint once, before anything is reacquired.

    Every key in ``OBSERVATION_KEYS`` must be observed (add. 10 M1); a missing one is a STOP.
    """
    if claim.reconciled:
        raise CheckpointStop("reconcile_repeated", "reconciliation runs exactly once per claim")
    doc = claim.doc
    incomplete = _observation_problems(observed)
    problems: list[str] = []
    if not incomplete:
        want_ledger = doc["files"].get("ledger", {}).get("sha256")
        if observed["ledger_sha256"] != want_ledger:
            problems.append("live ledger differs from the checkpoint (completed or partial work after the pause)")
        if int(observed["ledger_records"]) != int(doc["boundary"]["ledger_records"]):
            problems.append("ledger record count differs from the checkpoint boundary")
        if observed["pending_guards"]:
            problems.append(f"pending guards present {list(observed['pending_guards'])}")
        if observed["other_owner"]:
            problems.append(f"conflicting ownership {list(observed['other_owner'])}")
        if observed["unknown_remote_jobs"]:
            problems.append(f"remote work of unknown state {list(observed['unknown_remote_jobs'])}")
        if observed["later_checkpoint"]:
            problems.append(f"a later checkpoint exists for this start {list(observed['later_checkpoint'])}")
    claim.reconciled = True
    rec = {"schema": RECONCILE_SCHEMA, "checkpoint_sha256": doc["checkpoint_sha256"],
           "observed": dict(observed), "incomplete": incomplete, "problems": problems,
           "reconciled_utc": _utc()}
    atomic_replace(claim.root / f"reconcile-{int(doc['segment']):03d}.json",
                   canonical(json.loads(json.dumps(rec, default=str))) + b"\n")
    if incomplete:
        raise CheckpointStop("reconcile_incomplete", "; ".join(incomplete))
    if problems:
        raise CheckpointStop("reconcile_failed", "; ".join(problems))
    return rec


# ----------------------------------------------------------------------------- resume

def resume_plan(doc: Mapping[str, Any]) -> dict[str, Any]:
    k = int(doc["boundary"]["next_index"])
    return {"next_index": k, "completed_indices": list(range(1, k)),
            "segment": int(doc["segment"]) + 1, "checkpoint_sha256": doc["checkpoint_sha256"]}


class NoReplayGuard:
    """Refuse any operation whose decision index is already committed, or that skips a decision.

    add. 10 M7: the first check after a resume must be exactly ``next_index`` (the next uncommitted
    decision); every later check must be the current decision or the one after it.
    """

    def __init__(self, next_index: int):
        self.next_index = int(next_index)
        self.seen: list[int] = []

    def check(self, budget_index: int, what: str) -> None:
        index = int(budget_index)
        if index < self.next_index:
            raise CheckpointStop("replay_refused",
                                 f"{what} for committed decision {index} (< {self.next_index})")
        current = self.seen[-1] if self.seen else None
        if current is None and index != self.next_index:
            raise CheckpointStop("skip_refused",
                                 f"first operation after resume is for decision {index}, not {self.next_index}")
        if current is not None and index < current:
            raise CheckpointStop("replay_refused", f"{what} for decision {index} after decision {current}")
        if current is not None and index > current + 1:
            raise CheckpointStop("skip_refused", f"{what} for decision {index} skips past {current + 1}")
        self.seen.append(index)


def carry_allowances(doc: Mapping[str, Any], restored: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
    """Refuse a restored counter below its checkpoint value (a reset allowance)."""
    out: dict[str, Any] = {}
    for section in ("limits", "budget_guard", "charges"):
        saved = doc["state"].get(section) or {}
        new = restored.get(section) or {}
        for key, value in _flat(saved).items():
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                got = _flat(new).get(key)
                # add. 10 M6: a NaN/inf compares False against anything, so it is refused outright.
                if not math.isfinite(float(value)):
                    raise CheckpointStop("allowance_nonfinite", f"{section}.{key}: saved value {value!r}")
                if (got is None or isinstance(got, bool) or not isinstance(got, (int, float))
                        or not math.isfinite(float(got))):
                    raise CheckpointStop("allowance_nonfinite" if isinstance(got, float) else "allowance_reset",
                                         f"{section}.{key}: {value} -> {got!r}")
                if float(got) < float(value):
                    raise CheckpointStop("allowance_reset", f"{section}.{key}: {value} -> {got}")
                out[f"{section}.{key}"] = got
    return out


def _flat(obj: Any, prefix: str = "") -> dict[str, Any]:
    if isinstance(obj, Mapping):
        out: dict[str, Any] = {}
        for k, v in obj.items():
            out.update(_flat(v, f"{prefix}{k}."))
        return out
    return {prefix[:-1]: obj}


__all__ = [
    "CheckpointStop", "NoReplayGuard", "ProspectiveTrigger", "ResumeClaim", "RESOURCE_FIELDS",
    "SCHEMA", "atomic_replace", "blob_bytes", "carry_allowances", "check_boundary",
    "load_checkpoint", "reconcile_once", "record_release", "resume_plan", "write_checkpoint",
    "OBSERVATION_KEYS", "observe_checkpoint_root", "observe_ledger",
]
