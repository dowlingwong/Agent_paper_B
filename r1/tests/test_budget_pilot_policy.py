"""Synthetic approval and read-only ledger projections. Never construct a real launch note."""
from dataclasses import replace
from pathlib import Path

import pytest

from r1.c3 import budget_pilot_policy as P
from r1.c3.budget_pilot import PilotStop, digest, search_cells
from r1.tests.test_budget_pilot import build


TEMPLATE = (Path(__file__).parent / "fixtures/budget_pilot/p1.txt").read_bytes()
REVIEW = b"fixture only"
PLAN = digest("current")


def example(**changes):
    draft = P.fields(TEMPLATE)
    pins = {k: digest(k)[:40 if k.endswith("_commit") else 64] for k, v in draft.items() if v == "<pin>"}
    pins.update(run_id="synthetic", cleared_lanes="2", tier_e_review_path="docs/r1/reviews/fixture.md",
                tier_e_review_sha256=P.sha(REVIEW))
    signed = dict(draft, **pins)
    signed.update(approved="true", signed_utc="2026-12-13T00:00:00Z")
    signed.update(changes)
    def encode(data):
        return b"fixture\n~~~text\n" + "".join(f"{k}: {v}\n" for k,v in data.items()).encode() + b"~~~\n"
    note = encode(signed)
    payload = encode(dict(draft, **{k:v for k,v in pins.items() if not k.startswith("tier_e_review_")}))
    return note, P.Authority(P.ROW, P.SIGNER, PLAN, P.sha(note), P.sha(payload), pins)


def validate(note, auth):
    return P.validate_signature(note, TEMPLATE, auth, current_plan_sha256=PLAN, acceptance=REVIEW)


def test_coordinator_literal_and_19_p1_bindings():
    note, auth = example()
    assert validate(note, auth)["signed_by"] == "coordinator (R1-COORDINATOR-EXPERIMENT-AUTHORITY)"
    for k in auth.bindings:
        with pytest.raises(PilotStop):
            validate(*example(**{k: "<pin>"}))
        with pytest.raises(PilotStop):
            validate(note, replace(auth, bindings={n:v for n,v in auth.bindings.items() if n != k}))
    with pytest.raises(PilotStop):
        validate(TEMPLATE, replace(auth, signed_note_sha256=P.sha(TEMPLATE)))
    for bad in (replace(auth, row_id="OLD"), replace(auth, plan_sha256=digest("stale")),
                replace(auth, signed_note_sha256=digest("other"))):
        with pytest.raises(PilotStop):
            validate(note, bad)
    with pytest.raises(PilotStop, match="payload"):
        validate(note+b"extra", replace(auth, signed_note_sha256=P.sha(note+b"extra")))
    with pytest.raises(PilotStop, match="digest"):
        P.validate_signature(note, TEMPLATE, auth, current_plan_sha256=PLAN, acceptance=b"changed")


@pytest.mark.parametrize("changes", [
    {"approved":"false"}, {"signed_utc":"null"}, {"signed_utc":""}, {"signed_by":"author"},
    {"signed_by":"coordinator"}, {"signed_utc":"2026-02-31T01:00:00Z"}, {"analysis":"true"},
    {"release":"true"}, {"max_total_gpu_hours":"66"}, {"max_infrastructure_retries_per_stage":"5"},
    {"extra":"yes"}, {"signed_utc":"2026-12-13T12:00:00Z\napproved: true"},
])
def test_bad_signature(changes):
    with pytest.raises(ValueError):
        validate(*example(**changes))


@pytest.fixture(scope="module")
def roots():
    return [root for batch in build()["batches"] for root in batch]


STAGE = digest("synthetic stage")
COMMANDS = [digest(i) for i in range(56)]
EMPTY = (P.Usage(1, 2, 1, 0, 0), P.Usage(0, 0, 0, 0, 0))


def attempt(roots, i, outcome="complete", number=0, **changes):
    a = P.Attempt(i, number, P.assignment(roots[i], STAGE, COMMANDS[i]), f"job-{i}-{number}", outcome,
                  P.FULL if outcome == "complete" else EMPTY, outcome != "running", True, True,
                  outcome == "complete", False)
    return replace(a, **changes)


def admit(roots, attempts, i, **changes):
    snap = P.Snapshot(tuple(attempts), i//8, False, True, 100, 0, 32*P.HOUR, 2)
    return P.admit(roots, STAGE, COMMANDS, replace(snap, **changes), i, P.HOUR)


@pytest.mark.parametrize("loss", sorted(P.LOSSES))
def test_whole_root_replay_and_reentry(roots, loss):
    original = admit(roots, [], 0)
    prior = attempt(roots, 0, loss)
    retry = admit(roots, [prior], 0)
    assert len(retry) == 4 and [replace(c, attempt=0) for c in retry] == list(original)
    assert all(c.key != r.key and c.stream == r.stream for c,r in zip(original,retry))
    assert admit(roots, [prior, attempt(roots, 0, number=1)], 1) == search_cells(roots[1])
    for change in (dict(terminal=False), dict(reconciled=False), dict(independent_classification=False),
                   dict(audit_started=True), dict(assignment_sha256=digest(4)), dict(job_id="")):
        with pytest.raises(PilotStop):
            admit(roots, [replace(prior, **change)], 0)
    for outcome in ("unknown", "bad_score", "tie", "scientific_failure", "audit_failure", "operator_error"):
        with pytest.raises(PilotStop):
            admit(roots, [replace(prior, outcome=outcome)], 0)
    with pytest.raises(PilotStop, match="second loss"):
        admit(roots, [prior, attempt(roots, 0, loss, 1)], 0)
    with pytest.raises(PilotStop, match="consecutive"):
        admit(roots, [prior, attempt(roots, 0, number=1), attempt(roots, 1, loss)], 1)


def test_admission_stops_and_inflight(roots):
    for changes in (dict(fresh=False), dict(stopped=True), dict(spent_ms=65*P.HOUR),
                    dict(expected_ms=32*P.HOUR+1), dict(unpaid_ms=64*P.HOUR), dict(lanes=3)):
        with pytest.raises(PilotStop):
            admit(roots, [], 0, **changes)
    assert admit(roots, [], 0, spent_ms=64*P.HOUR)
    first = attempt(roots, 0, "running")
    assert admit(roots, [first], 1, unpaid_ms=10)
    with pytest.raises(PilotStop, match="HOLD"):
        admit(roots, [first, attempt(roots, 1, "device_loss")], 1, unpaid_ms=10)
    with pytest.raises(PilotStop, match="duplicate"):
        admit(roots, [first], 0, unpaid_ms=10)
    with pytest.raises(PilotStop, match="duplicate"):
        admit(roots, [first, attempt(roots, 1, job_id=first.job_id)], 2, unpaid_ms=10)


def test_stage_limit_and_no_new_budget_for_retry(roots):
    history = []
    for i in range(8):
        if i%2 == 0:
            history.append(attempt(roots, i, "host_preemption"))
        history.append(attempt(roots, i, number=int(i%2 == 0)))
    with pytest.raises(PilotStop, match="stage retry"):
        admit(roots, history+[attempt(roots, 8, "device_loss")], 8)
    history = [attempt(roots, i) for i in range(55)]
    assert admit(roots, history, 55)
    for cost in (P.Usage(1,0,0,0,0), P.Usage(0,1,0,0,0)):
        with pytest.raises(PilotStop, match="per-arm"):
            admit(roots, history+[attempt(roots, 55, "device_loss", usage=(cost, EMPTY[1]))], 55)


def test_stopping_boundaries(roots):
    rows = [attempt(roots, i, short_f40=True) for i in range(12)]
    assert P.failure_summary(rows[:2])["flagged"] == ["digits_mlp"]
    with pytest.raises(PilotStop, match="shortfall"):
        admit(roots, rows, 12)
    assert P.failure_summary([])["zero_denominator"]
    # A 10,000-run arithmetic boundary, exercised independently of pilot size.
    def close(failures):
        return P.failure_summary([replace(rows[0], usage=(P.Usage(10000,0,0,0,failures), EMPTY[1]))])
    assert not close(1853)["zero_denominator"]
    with pytest.raises(PilotStop, match="failure"):
        close(1854)


def test_full_retry_receipt_requires_only_new_cell_ids(roots):
    from r1.tests.test_budget_pilot import trial
    root = roots[0]
    cells = search_cells(root, attempt=1)
    records, forecasts = [], {}
    for c in cells:
        rows = [trial(c, i, "invalid") for i in range(1,81)]
        start = c.start.start_sha256
        audits = [dict(cell=c.key, endpoint=e, config=start, seed=s, run_sha256=digest([c.key,e,s]), valid=True)
                  for e in ("start", "terminal") for s in root["audits"]]
        from r1.c3.budget_pilot import reconcile
        records.append(dict(trials=rows, counts=reconcile(c, rows), start=start, terminal=start, audit=audits))
        forecasts[c.key] = 0
    from r1.c3 import budget_pilot_batch as bridge
    instance = cells[0].start.instance
    order = [f"{c.name[0]}:{c.W}:search:0:{instance}" for c in cells]
    receipt = dict(root_id=cells[0].start.key, task=cells[0].start.node, attempt=2,
                   status="complete", order=order, start_hash=start, restore_hash=start,
                   seed_sets=[[instance, *root["audits"]]] * 4,
                   resources=dict(worker_runs=0, manager_calls=320),
                   checksums=dict(zip(order, map(bridge.trace_digest, records))))
    for patch in (dict(attempt=1), dict(order=order[::-1]), dict(restore_hash=digest(99)),
                  dict(seed_sets=[]), dict(resources=dict(worker_runs=1, manager_calls=320)),
                  dict(checksums={})):
        with pytest.raises(PilotStop):
            bridge.check_completed(root, 1, records, forecasts, dict(receipt, **patch))
    assert bridge.check_completed(root, 1, records, forecasts, receipt) == ((P.Usage(0,160,0,40,0),)*2, True)
    with pytest.raises(PilotStop):
        P.verified_usage(root, records, 0, forecasts)
    with pytest.raises(PilotStop):
        P.verified_usage(root, records[:-1], 1, forecasts)


def test_replay_rejects_retry_before_earlier_status_and_duplicated_start(roots):
    rows = [attempt(roots, 0, "running"), attempt(roots, 1, "device_loss"), attempt(roots, 1, number=1)]
    with pytest.raises(PilotStop, match="unresolved earlier"):
        admit(roots, rows, 2, unpaid_ms=5)
    with pytest.raises(PilotStop, match="duplicate start"):
        admit([roots[0]]*2 + roots[2:], [], 0)


def test_seven_checked_closes_including_last_loss(roots):
    rows = [attempt(roots, i) for i in range(56)]
    def close(attempts, batch=6, **changes):
        snapshot = P.Snapshot(tuple(attempts), batch, False, True, 100, 0, 32*P.HOUR, 2)
        return P.check_close(roots, STAGE, COMMANDS, replace(snapshot, **changes))
    for batch in range(7):
        assert not close(rows[:8*(batch+1)], batch)["zero_denominator"]
    last = attempt(roots, 55, "device_loss")
    for ending in ([], [last], [last, replace(last, number=1, job_id="again")],
                   [attempt(roots, 55, "running")], [replace(rows[55], reconciled=False)],
                   [last, attempt(roots, 55, number=1)]):
        with pytest.raises(PilotStop):
            close(rows[:55]+ending)
    for changes in (dict(stopped=True), dict(unpaid_ms=5), dict(spent_ms=65*P.HOUR)):
        with pytest.raises(PilotStop):
            close(rows, **changes)


def test_p1_rejects_stale_template_and_single_lane():
    note, auth = example()
    assert len(auth.bindings) == 19
    old = (Path(__file__).parent / "fixtures/budget_pilot/rev3.txt").read_bytes()
    with pytest.raises(PilotStop, match="P1 template"):
        P.validate_signature(note, old, auth, current_plan_sha256=PLAN, acceptance=REVIEW)
    for key in ("batch_scheduler_commit", "scheduler_tier_e_delta_acceptance_sha256"):
        with pytest.raises(PilotStop, match="fixed"):
            validate(*example(**{key: "1" * len(P.fields(TEMPLATE)[key])}))
    note, auth = example(cleared_lanes="1")
    with pytest.raises(PilotStop, match="unresolved"):
        validate(note, replace(auth, bindings=dict(auth.bindings, cleared_lanes="1")))
