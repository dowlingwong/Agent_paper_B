"""Rev 3 policy predicates for the budget pilot. No ledger writer or launch path.

The caller supplies independently verified current PLAN and Tier E bindings.
Never obtain those from the candidate note. All money/time checks here use
integer GPU milliseconds. Host fencing and atomic ledger ownership are external.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import hashlib
from pathlib import PurePosixPath
import re

from .budget_pilot import TASKS, check_root, digest, require, search_cells, valid_hash

SIGNER = "coordinator (R1-COORDINATOR-EXPERIMENT-AUTHORITY)"
ROW = "R1-B-BUDGET-PILOT-P"
REV3_BLOCK = "08dbf1433b0204f177592606129a2deb3862f05f41597962e0cc67355c4ca021"
HOUR = 3600000
LOSSES = {"host_preemption", "device_loss"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def fields(block):
    lines = block.decode("utf-8").splitlines()
    require(lines[0] == "~~~text" and lines[-1] == "~~~", "signature block framing")
    result = {}
    for line in lines[1:-1]:
        k, sep, v = line.partition(": ")
        require(sep and k not in result and v and v == v.strip(), "duplicate or invalid field")
        result[k] = v
    return result


@dataclass(frozen=True)
class Authority:
    """Projection from the current published decision and independent review."""
    row_id: str
    signer: str
    plan_sha256: str
    signed_note_sha256: str
    reviewed_payload_sha256: str
    bindings: dict


def validate_signature(note, template, authority, *, current_plan_sha256, acceptance):
    """Check exact signed bytes, every rev-3 field, and the reviewed unsigned payload.

    Review projection replaces the three signature lines and two review fields
    with their draft values. All other bytes, including surrounding prose, stay.
    """
    require(sha(template) == REV3_BLOCK, "wrong rev 3 template")
    require(authority.row_id == ROW and authority.signer == SIGNER and valid_hash(current_plan_sha256)
            and current_plan_sha256 == authority.plan_sha256, "stale or wrong PLAN authority")
    require(sha(note) == authority.signed_note_sha256, "unpublished note")
    require(b"<pin>" not in note.split(b"~~~text\n", 1)[-1].split(b"\n~~~\n", 1)[0], "unresolved pin")
    require(note.count(b"~~~text\n") == 1 and b"\r" not in note, "ambiguous declaration")
    start = note.index(b"~~~text\n")
    finish = note.find(b"\n~~~\n", start)
    require(finish >= 0, "missing signature block end")
    block = note[start:finish+5]
    expected, actual = fields(template), fields(block)
    require(list(expected) == list(actual), "rev 3 schema mismatch")
    pins = {k for k, v in expected.items() if v == "<pin>"}
    require(set(authority.bindings) == pins and len(pins) == 21, "incomplete review bindings")
    require(actual["approved"] == "true" and actual["signed_by"] == SIGNER, "unsigned or wrong signer")
    utc = actual["signed_utc"]
    require(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", utc), "missing UTC")
    datetime.strptime(utc, "%Y-%m-%dT%H:%M:%SZ")
    projected = []
    for k, v in actual.items():
        if k in pins:
            require(v == authority.bindings[k], f"binding mismatch: {k}")
            if k.endswith("_commit"):
                ok = re.fullmatch("[0-9a-f]{40}", v)
            elif k == "run_id":
                ok = re.fullmatch("[A-Za-z0-9][A-Za-z0-9_.-]{0,127}", v) and v.lower() not in {"null", "none", "tbd"}
            elif k == "cleared_lanes":
                ok = v in ("1", "2")
            elif k == "tier_e_review_path":
                path = PurePosixPath(v)
                ok = (path.is_relative_to("docs/r1/reviews") and ".." not in path.parts
                      and str(path) == v and path.suffix == ".md" and "<" not in v)
            else:
                ok = valid_hash(v)
            require(ok and v.strip("0"), f"unresolved pin: {k}")
        elif k not in {"approved", "signed_utc"}:
            require(v == expected[k], f"fixed rev 3 field changed: {k}")
        projected.append(f"{k}: {expected[k] if k in {'approved', 'signed_by', 'signed_utc', 'tier_e_review_path', 'tier_e_review_sha256'} else v}")
    require(acceptance and sha(acceptance) == actual["tier_e_review_sha256"], "review digest mismatch")
    payload = note[:start] + ("~~~text\n" + "\n".join(projected) + "\n~~~\n").encode() + note[finish+5:]
    require(sha(payload) == authority.reviewed_payload_sha256, "reviewed payload changed")
    return actual


@dataclass(frozen=True)
class Usage:
    runs: int
    calls: int
    forecasts: int
    audits: int
    failures: int

    def check(self, arm, complete):
        for x in vars(self).values():
            require(type(x) is int and x >= 0, "invalid usage")
        require(self.runs <= 45 and self.calls <= 160 and self.failures <= self.runs
                and self.forecasts <= (self.calls if arm == "F" else 0)
                and self.audits == (40 if complete else 0), "invalid arm charge")


FULL = (Usage(45, 160, 160, 40, 0), Usage(45, 160, 0, 40, 0))


@dataclass(frozen=True)
class Attempt:
    index: int
    number: int
    assignment_sha256: str
    job_id: str
    outcome: str
    usage: tuple[Usage, Usage]  # F, S. Reconciled physical counts, including failed attempts.
    terminal: bool
    reconciled: bool
    independent_classification: bool
    audit_started: bool
    short_f40: bool


@dataclass(frozen=True)
class Snapshot:
    attempts: tuple[Attempt, ...]  # in intent order from the sole Compute ledger
    closed_batches: int
    stopped: bool
    fresh: bool
    spent_ms: int                 # includes billed work on active lanes and setup
    unpaid_ms: int                # remaining in-flight and shared commitments
    expected_ms: int
    lanes: int


def assignment(root, stage_pin, command_pin):
    """Same identity for both attempts. The stage binds every deployment and seed pin."""
    require(valid_hash(stage_pin) and valid_hash(command_pin), "unbound stage or command")
    return digest([stage_pin, command_pin, root])


def verified_usage(root, receipts, number, forecasts):
    """Auditor-only projection. No values or endpoint records go to the scheduler."""
    counts = check_root(root, receipts, attempt=number)
    cells = search_cells(root, attempt=number)
    require(set(forecasts) == {c.key for c in cells}, "missing forecast ledger")
    result = []
    for arm in "FS":
        rows = [r for c, r in zip(cells, counts) if c.name[0] == arm]
        for r in rows:
            n = forecasts[r["cell"]]
            require(type(n) is int and 0 <= n <= (r["llm_calls"] if arm == "F" else 0), "forecast mismatch")
        result.append(Usage(sum(r["worker_runs"] for r in rows), sum(r["llm_calls"] for r in rows),
                            sum(forecasts[r["cell"]] for r in rows), 40, sum(r["failed"] for r in rows)))
    return tuple(result), any(c.name == "F40" and not r["filled"] for c, r in zip(cells, counts))


def failure_summary(attempts):
    """Cumulative checks at every close, including the last. Return flagged task indices."""
    failures = sum(u.failures for a in attempts for u in a.usage)
    runs = sum(u.runs for a in attempts for u in a.usage)
    require(failures*10000 <= runs*1853, "batch failure STOP")
    short = {a.index for a in attempts if a.short_f40}
    require(len(short) < 12, "F40 shortfall STOP")
    return dict(zero_denominator=runs == 0, flagged=[TASKS[b] for b in range(7)
                if sum(i//8 == b for i in short) >= 2])


def admit(roots, stage_pin, commands, snapshot, index, candidate_ms):
    """Return all four descriptors or refuse. No scheduling or side effects.

    Called under the scheduler's stage lock on an authenticated snapshot. A
    running job holds its full search reservation. Unknown and unclassified
    states never admit a new intent. The caller handles HOLD vs durable STOP.
    """
    return _replay(roots, stage_pin, commands, snapshot, index, candidate_ms, closing=False)


def check_close(roots, stage_pin, commands, snapshot):
    """Check all attempts through the next batch before committing its closure."""
    return _replay(roots, stage_pin, commands, snapshot, None, 0, closing=True)


def _replay(roots, stage_pin, commands, s, index, candidate_ms, *, closing):
    require(s.stopped is False and s.fresh is True, "STOP or stale accounting")
    require(type(s.lanes) is int and s.lanes in (1, 2), "uncleared lanes")
    require(len(commands) == len(roots) and all(root["start"]["node"] == TASKS[i//8]
            for i, root in enumerate(roots) if i < 56), "wrong roster order")
    require(len({r["start"]["instance"] for r in roots}) == 56, "duplicate start")
    bindings = [assignment(r, stage_pin, c) for r, c in zip(roots, commands)]
    require(len(roots) == len(bindings) == len(set(bindings)) == 56 and all(map(valid_hash, bindings)),
            "incomplete roster")
    require(type(s.closed_batches) is int and 0 <= s.closed_batches < 7, "invalid batch")
    if not closing:
        require(type(index) is int and 0 <= index < 56 and s.closed_batches == index // 8, "wrong batch")
    for x in (s.spent_ms, s.unpaid_ms, s.expected_ms, candidate_ms):
        require(type(x) is int and x >= 0, "invalid GPU accounting")
    require(0 < s.expected_ms <= 32*HOUR and (closing or candidate_ms > 0) and s.spent_ms < 65*HOUR
            and s.spent_ms + s.unpaid_ms + candidate_ms <= 65*HOUR, "GPU cap")
    first, last, jobs = {}, {}, set()
    retries = active = 0
    shorts = set()
    used = [[0]*4 for _ in FULL]
    for a in s.attempts:
        i = a.index
        require(type(i) is int and 0 <= i < 56 and a.assignment_sha256 == bindings[i],
                "assignment or pin drift")
        require(type(a.number) is int and type(a.job_id) is str and a.job_id.strip()
                and a.job_id not in jobs, "unresolved or duplicate job")
        jobs.add(a.job_id)
        if i not in first:
            require(i == len(first) and a.number == 0, "duplicate or reordered first intent")
            first[i] = a.outcome
        else:
            require(a.number == 1 and last[i].number == 0 and first[i] in LOSSES, "duplicate retry")
            require(all(first[j] != "running" for j in range(i)), "unresolved earlier outcome at retry")
            require(all(j//8 <= i//8 for j in first), "retry after batch boundary")
            retries += 1
        last[i] = a
        complete = a.outcome == "complete"
        require(complete or a.outcome in LOSSES or a.outcome == "running", "unknown or ineligible loss")
        if a.outcome == "running":
            active += 1
            require(a.terminal is False and i // 8 == s.closed_batches, "bad in-flight status")
            amounts = FULL
        else:
            require(a.terminal is True and a.reconciled is True, "unreconciled job or charge")
            require(a.audit_started is complete and type(a.short_f40) is bool, "audit or flag mismatch")
            if not complete:
                require(a.independent_classification is True and a.number == 0, "unclassified or second loss")
                require(first.get(i-1) not in LOSSES, "consecutive infrastructure losses")
            amounts = a.usage
            require(len(amounts) == 2, "missing arm")
            for arm, cost in zip("FS", amounts):
                cost.check(arm, complete)
        require(type(a.short_f40) is bool, "missing shortfall flag")
        if a.short_f40:
            shorts.add(i)
        for totals, cost in zip(used, amounts):
            for j, value in enumerate((cost.runs, cost.calls, cost.forecasts, cost.audits)):
                totals[j] += value
    require(len(shorts) < 12, "F40 shortfall STOP")
    require(active < s.lanes and (not active or s.unpaid_ms > 0), "lane or reservation unavailable")
    require(all(i in last and last[i].outcome == "complete" for i in range(8*s.closed_batches)),
            "unclosed previous batch")
    require(len(first) <= 8*(s.closed_batches+1), "future batch intent")
    for boundary in range(1, s.closed_batches + 1):
        failure_summary([a for a in s.attempts if a.index < 8*boundary])
    pending = [i for i, a in last.items() if a.outcome in LOSSES]
    require(retries + len(pending) <= 4, "stage retry limit")
    if closing:
        require(not pending and not active and not s.unpaid_ms
                and len(first) == 8*(s.closed_batches+1), "incomplete batch")
        summary = failure_summary(s.attempts)
    elif pending:
        require(index == min(pending) and all(first[i] != "running" for i in range(index)),
                "HOLD refill until earlier outcomes resolve")
        number = 1
    else:
        require(index == len(first), "duplicate or out-of-order intent")
        number = 0
    for totals, full in zip(used, FULL):
        for actual, reserve, cap in zip(totals, (full.runs, full.calls, full.forecasts, full.audits),
                                        (2520, 8960, 8960, 2240)):
            require(actual + (0 if closing else reserve) <= cap, "per-arm limit")
    if closing:
        return summary
    return search_cells(roots[index], attempt=number)
