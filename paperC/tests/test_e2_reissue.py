"""Route loss and attempt-budget fixtures without model or benchmark execution."""

import json
from pathlib import Path
import sys
from types import SimpleNamespace

import pytest

from paperc import e2_pilot as P
from paperc import e2_pilot_run as R
from paperc.e2_route import RouteWatcher, file_identity

BASE = Path(__file__).resolve().parents[2]
SECOND = 1_000_000_000


def receipt(second, generation=0, state="ready", *, hold_at=None):
    value = {"checked_monotonic_ns": second * SECOND, "route_generation": generation, "route_state": state}
    if hold_at is not None:
        value["route_hold_started_monotonic_ns"] = hold_at * SECOND
    return value


def test_brief_hold_waits_then_admits_the_same_generation():
    clock = [1]
    states = iter([receipt(1), receipt(1, 1, "hold", hold_at=1), receipt(6, 1, "hold", hold_at=1),
                   receipt(11, 1), receipt(11, 1)])

    def pause(seconds):
        assert seconds == .1
        clock[0] += 5

    route = R.RecoverableRoute(lambda: next(states), monotonic_ns=lambda: clock[0] * SECOND, sleep=pause)
    assert route.ready()["route_generation"] == 0
    assert route.ready()["route_generation"] == 1
    route.check_reply(1)
    assert clock[0] == 11


@pytest.mark.parametrize("state,match", [
    (receipt(1), "heartbeat"),
    (receipt(21, 1, "hold", hold_at=1), "expired route hold"),
    (receipt(21, -1), "generation"),
    (receipt(21, 1, "revoked"), "did not admit"),
])
def test_bad_route_receipts_fail_closed(state, match):
    route = R.RecoverableRoute(lambda: state, monotonic_ns=lambda: 21 * SECOND)
    with pytest.raises(R.WindowClosed, match=match):
        route.ready()


def test_hold_cannot_restart_deadline_even_with_a_fresh_heartbeat():
    clock = [5]
    states = iter([receipt(5, 1, "hold", hold_at=5), receipt(10, 1, "hold", hold_at=10)])

    def pause(_):
        clock[0] += 5

    route = R.RecoverableRoute(lambda: next(states), monotonic_ns=lambda: clock[0] * SECOND, sleep=pause)
    with pytest.raises(R.WindowClosed, match="preserve its generation and deadline"):
        route.ready()


@pytest.mark.parametrize("new", [receipt(2, 1), receipt(2, 1, "hold", hold_at=2)])
def test_inflight_reply_cannot_cross_hold_or_recovered_generation(new):
    states = iter([receipt(1), new])
    clock = [1]
    route = R.RecoverableRoute(lambda: next(states), monotonic_ns=lambda: clock[0] * SECOND)
    generation = route.ready()["route_generation"]
    clock[0] = 2
    with pytest.raises(R.WindowClosed, match="manager exchange crossed"):
        route.check_reply(generation)


def test_verification_failure_during_hold_is_immediate():
    states = iter([receipt(1, 1, "hold", hold_at=1), R.WindowClosed("Paper B needs the slot")])

    def read():
        value = next(states)
        if isinstance(value, Exception):
            raise value
        return value

    route = R.RecoverableRoute(read, monotonic_ns=lambda: SECOND, sleep=lambda _: None)
    with pytest.raises(R.WindowClosed, match="Paper B needs the slot"):
        route.ready()


def test_total_cap_crosses_root_boundary_and_journal_cannot_be_replaced(tmp_path):
    path = tmp_path / "charges.jsonl"
    log = R.AttemptCharges(path, {"manager_calls_total": 1, "cpu_executions_total": 2})
    log.reserve("first", "start_runs")
    log.reserve("first", "manager_calls")
    log.reserve("second", "audit_runs")
    with pytest.raises(R.BudgetExhausted, match="cpu_executions"):
        log.reserve("second", "candidate_runs")
    with pytest.raises(R.BudgetExhausted, match="manager_calls"):
        log.reserve("second", "manager_calls")
    assert [json.loads(line) for line in path.read_text().splitlines()] == [
        {"root": "first", "operation": "start_runs", "charge": 1},
        {"root": "first", "operation": "manager_calls", "charge": 1},
        {"root": "second", "operation": "audit_runs", "charge": 2},
    ]
    with pytest.raises(FileExistsError):
        R.AttemptCharges(path, R.REISSUE_CAPS)


@pytest.mark.parametrize("schema,authorization,preparation_row,launch_row,task,attempt_id", [
    (R.REISSUE_SCHEMA, R.REISSUE_AUTHORIZATION, R.REISSUE_PREPARATION_ROW,
     R.REISSUE_LAUNCH_ROW, "local/20261202-02", R.REISSUE_ID),
    (R.SAME_HOST_SCHEMA, R.SAME_HOST_AUTHORIZATION, R.SAME_HOST_PREPARATION_ROW,
     R.SAME_HOST_LAUNCH_ROW, "local/20261202-07", R.SAME_HOST_ID),
])
def test_reissue_authority_requires_its_signed_row_and_bound_preflight(
        monkeypatch, schema, authorization, preparation_row, launch_row, task, attempt_id):
    raw = b"fixture spec"
    spec = {"schema": schema, "artifacts": {}}
    head = "b" * 40
    spec_path = "docs/r1/proposals/SPEC.json"
    review_path = "docs/r1/reviews/ACCEPTED.md"
    preflight_path = "docs/r1/reports/e2/PREFLIGHT.md"
    review = f"Code-Commit: {head}\nSpec-SHA256: {R.digest(raw)}\nVerdict: ACCEPTED\n".encode()
    preflight = review + f"Attempt-ID: {attempt_id}\n".encode()
    note = (
        "stage: paperc_digits_e2_relevance_pilot\n"
        f"task: {task}\napproved: true\nsigned_by: fixture\n"
        f"attempt_id: {attempt_id}\npaper_commit: {head}\n"
        f"spec_path: {spec_path}\nspec_sha256: {R.digest(raw)}\n"
        f"review_path: {review_path}\nreview_sha256: {R.digest(review)}\n"
        f"preflight_path: {preflight_path}\npreflight_sha256: {R.digest(preflight)}\n"
    )
    files = {authorization: f"```text\n{note}```\n".encode(),
             spec_path: raw, review_path: review, preflight_path: preflight}
    digest = R.digest(files[authorization])
    prep = f"| {preparation_row} | approved preparation |\n"
    launch = f"| {launch_row} | signed {digest} |\n"
    files["docs/r1/PLAN.md"] = prep.encode()
    monkeypatch.setattr(R.audit, "_published_bytes_ref", lambda _: "bound")
    monkeypatch.setattr(R, "git", lambda _, cmd, *args: files[args[0].removeprefix("bound:")]
                        if cmd == "show" else b"")

    with pytest.raises(ValueError, match="separately signed pilot launch row"):
        R.authorize(BASE, raw, spec, head)
    files["docs/r1/PLAN.md"] = (prep + launch).encode()
    assert R.authorize(BASE, raw, spec, head) == digest
    files[preflight_path] = review
    with pytest.raises(ValueError, match="preflight does not accept"):
        R.authorize(BASE, raw, spec, head)


@pytest.mark.parametrize("schema,attempt_id,window_attr", [
    (R.REISSUE_SCHEMA, R.REISSUE_ID, "REISSUE_WINDOW"),
    (R.SAME_HOST_SCHEMA, R.SAME_HOST_ID, "SAME_HOST_WINDOW"),
])
def test_reissue_cap_stop_seals_full_roster_coverage_and_refuses_duplicate(
        tmp_path, monkeypatch, schema, attempt_id, window_attr):
    source = tmp_path / "harness" / "nodes" / P.NODE
    source.mkdir(parents=True)
    (source / "train.py").write_text("fixture")
    receipt_path = tmp_path / "admission.json"
    receipt_path.write_text("{}")
    attempt_paths = [tmp_path / name for name in ("out", "scratch", "sealed")]
    out, scratch, sealed = attempt_paths
    roots = [{"instance_seed": i, "campaign_id": f"pc-digits-e2-s{i}"} for i in P.ROOTS]
    spec = {"schema": schema, "attempt_id": attempt_id, "harness_commit": R.HARNESS,
            "limits": {"manager_calls_total": 1, "cpu_executions_total": 1},
            "proposer": {"thinking": False, "model": "llamacpp/gemma4_31b", "proposal_schema": "manager_proposal/v1"}}
    monkeypatch.setattr(R, "bind", lambda *args: (spec, "fixture", {"roots": roots}))
    monkeypatch.setattr(R, "authorize", lambda *args: "fixture authority")
    monkeypatch.setattr(R, "paths", lambda _: attempt_paths)
    monkeypatch.setattr(R, "LOCK", tmp_path / "lock")
    monkeypatch.setattr(R, window_attr, receipt_path)
    monkeypatch.setattr(R, "import_harness", lambda: tmp_path / "harness")
    monkeypatch.setattr(R, "harness_commit", lambda *args: {"commit": R.HARNESS, "dirty": False})
    monkeypatch.setattr(R, "git", lambda *args: b"")
    monkeypatch.setattr(R, "runtime_guard", lambda *args: {
        **dict.fromkeys(R.SAME_HOST_ADMISSION_IDENTITY, "fixture"),
        "checked_monotonic_ns": R.time.monotonic_ns(), "route_generation": 0, "route_state": "ready"})
    monkeypatch.setitem(sys.modules, "autoresearch.nodes.registry", SimpleNamespace(load_registered_node=lambda *a, **k:
        SimpleNamespace(metric_name="val_score", metric_direction="maximize")))
    monkeypatch.setitem(sys.modules, "autoresearch.worker.seeds", SimpleNamespace(seed_environment=lambda *a: {}))
    started = []

    def interrupted(*args, route, charges_log):
        _, _, _, root, _, root_out, _, window = args
        started.append(root["instance_seed"])
        root_out.mkdir()
        window()
        charges_log.reserve(root["campaign_id"], "manager_calls")
        charges_log.reserve(root["campaign_id"], "manager_calls")
        pytest.fail("cap should stop before a second dispatch")

    monkeypatch.setattr(R, "run_root", interrupted)
    with pytest.raises(R.BudgetExhausted):
        R.run(tmp_path, b"{}", receipt_path)
    stop = json.loads((sealed / "STOP.json").read_bytes())
    assert stop["disposition"] == "relevance unevaluated"
    assert stop["charge_accounting"]["claimed"]["manager_calls"] == 1
    assert stop["root_coverage"][str(P.ROOTS.start)] == "partial"
    assert list(stop["root_coverage"].values()).count("not_started") == 59
    assert (out / "charges.jsonl").read_bytes() == (sealed / "charges.jsonl").read_bytes()
    assert not (out / "summary.json").exists()
    with pytest.raises(ValueError, match="unused canonical run root"):
        R.run(tmp_path, b"{}", receipt_path)
    assert started == [P.ROOTS.start]


def test_a03_spec_limits_route_changes_to_local_placement(monkeypatch):
    a02 = json.loads((BASE / R.A02_SPEC).read_bytes())
    local = {**a02["proposer"], "account": "dwong", "gpu_uuid": "GPU-12345678-1234-1234-1234-123456789012",
             "hardware": "NVIDIA L40S", "host": R.CPU_HOST, "lease_path": "/tmp/fixture-gpu.lock",
             "gguf_path": "/tmp/model.gguf", "server_path": "/tmp/llama-server",
             "route": R.SAME_HOST_ROUTE, "server_sha256": "1" * 64, "server_libraries_sha256": "2" * 64}
    artifacts = {**a02["artifacts"], R.A02_SPEC: R.A02_SPEC_SHA256}
    for path in (R.RUNNER, R.ROUTE_WATCH, R.ROUTE_MODULE):
        artifacts[path] = R.digest((BASE / path).read_bytes())
    spec = {**a02, "artifacts": artifacts, "schema": R.SAME_HOST_SCHEMA, "attempt_id": R.SAME_HOST_ID,
            "paper_commit": "fixture", "limits": {**a02["limits"], **R.SAME_HOST_CAPS}, "proposer": local}
    monkeypatch.setattr(R.socket, "gethostname", lambda: R.CPU_HOST)
    monkeypatch.setattr(R, "git", lambda _, cmd, *args: b"fixture" if cmd == "rev-parse" else b"")

    _, head, roster = R.bind(BASE, P.canonical(spec))
    assert head == "fixture"
    assert R.digest(P.canonical(roster)) == a02["manifest_sha256"]
    with pytest.raises(ValueError, match="stage-approved resource ceilings"):
        R.bind(BASE, P.canonical({**spec, "limits": a02["limits"]}))
    with pytest.raises(ValueError, match="same-host L40S"):
        R.bind(BASE, P.canonical({**spec, "proposer": a02["proposer"]}))
    with pytest.raises(ValueError, match="same-host L40S"):
        R.bind(BASE, P.canonical({**spec, "proposer": {**local, "gguf_path": "relative.gguf"}}))
    with pytest.raises(ValueError, match="fixed proposer setting"):
        R.bind(BASE, P.canonical({**spec, "proposer": {**local, "temperature": 0.3}}))
    with pytest.raises(ValueError, match="fresh a03"):
        R.bind(BASE, P.canonical({**spec, "attempt_id": R.REISSUE_ID}))


def test_a02_spec_binds_the_original_roster_runtime_and_lower_limits(monkeypatch):
    prior = json.loads((BASE / R.ORIGINAL_SPEC).read_bytes())
    spec = {**prior, "schema": R.REISSUE_SCHEMA, "attempt_id": R.REISSUE_ID, "paper_commit": "fixture",
            "limits": {**prior["limits"], **R.REISSUE_CAPS},
            "artifacts": {**prior["artifacts"], R.RUNNER: R.digest((BASE / R.RUNNER).read_bytes()),
                          R.ORIGINAL_SPEC: R.ORIGINAL_SPEC_SHA256, R.PRIOR_STOP: R.PRIOR_STOP_SHA256}}
    monkeypatch.setattr(R.socket, "gethostname", lambda: R.CPU_HOST)
    monkeypatch.setattr(R, "git", lambda _, cmd, *args: b"fixture" if cmd == "rev-parse" else b"")

    bound, head, roster = R.bind(BASE, P.canonical(spec))
    assert head == "fixture" and bound["limits"] == spec["limits"]
    assert R.digest(P.canonical(roster)) == prior["manifest_sha256"]
    with pytest.raises(ValueError, match="stage-approved resource ceilings"):
        R.bind(BASE, P.canonical({**spec, "limits": prior["limits"]}))
    with pytest.raises(ValueError, match="fixed a01 design or runtime binding"):
        R.bind(BASE, P.canonical({**spec, "proposer": {**prior["proposer"], "temperature": 0.3}}))
    with pytest.raises(ValueError, match="fresh a02"):
        R.bind(BASE, P.canonical({**spec, "attempt_id": prior["attempt_id"]}))


def test_openai_transport_exception_keeps_its_classification():
    openai = pytest.importorskip("openai")
    import httpx

    exc = openai.APIConnectionError(request=httpx.Request("POST", "http://127.0.0.1:18095"))
    assert R.transport_lost(exc)
    assert not R.transport_lost(ValueError("unrelated response parse error"))


@pytest.mark.parametrize("kind,outcome", [("protocol", R.ProtocolMismatch), ("resource", R.WindowClosed)])
@pytest.mark.parametrize("schema", [R.REISSUE_SCHEMA, R.SAME_HOST_SCHEMA])
def test_watcher_revocation_preserves_resource_or_protocol_class(tmp_path, monkeypatch, kind, outcome, schema):
    spec = json.loads((BASE / R.ORIGINAL_SPEC).read_bytes())
    spec["schema"] = schema
    spec["expected_worker"]["worker_python"] = sys.executable
    path = tmp_path / "admission.json"
    receipt = {"route_state": "revoked", "revocation_kind": kind}
    if schema == R.SAME_HOST_SCHEMA:
        receipt["server_host"] = R.os.uname().nodename
    path.write_bytes(P.canonical(receipt))
    monkeypatch.setitem(sys.modules, "autoresearch.llm.providers",
                        SimpleNamespace(llamacpp_cache_prompt=lambda: False))
    monkeypatch.setattr(R.os, "sched_getaffinity", lambda _: range(63), raising=False)
    monkeypatch.setattr(R.os, "getloadavg", lambda: (0, 0, 0))
    monkeypatch.setattr(R.shutil, "which", lambda _: sys.executable)
    for key, value in R.WORKER_THREAD_LIMITS.items():
        monkeypatch.setenv(key, value)
    monkeypatch.setenv("LLAMACPP_BASE_URL", spec["proposer"]["base_url"])
    with pytest.raises(outcome):
        R.runtime_guard(spec, path)
    if schema == R.SAME_HOST_SCHEMA:
        receipt["supervisor_state_path"] = "/tmp/cross-host-supervisor.json"
        path.write_bytes(P.canonical(receipt))
        with pytest.raises(R.ProtocolMismatch, match="requires the local proposer and watcher"):
            R.runtime_guard(spec, path)


def test_a03_watcher_admission_requires_both_pinned_live_runtime_files(tmp_path, monkeypatch):
    a02 = json.loads((BASE / R.A02_SPEC).read_bytes())
    gguf, server = tmp_path / "test.gguf", tmp_path / "llama-server"
    gguf.write_bytes(b"fixture weights")
    server.write_bytes(b"fixture executable")
    proposer = {**a02["proposer"], "host": R.CPU_HOST, "route": R.SAME_HOST_ROUTE,
                "gguf_path": str(gguf), "server_path": str(server)}
    spec = {**a02, "schema": R.SAME_HOST_SCHEMA, "attempt_id": R.SAME_HOST_ID,
            "expected_worker": {"worker_python": sys.executable}, "proposer": proposer}
    identity = {key: proposer[key] for key in ("base_url", "route", "remote_port", "gpu_uuid",
                "lease_path", "server_settings", "gguf_sha256", "server_sha256", "server_libraries_sha256",
                "gguf_path", "server_path")}
    identity.update(attempt_id=R.SAME_HOST_ID, cpu_host=R.CPU_HOST, affinity=list(range(63)),
                    proposer_host=R.CPU_HOST, proposer_account=proposer["account"],
                    server_host=R.os.uname().nodename, server_pid=42, server_process_started=100,
                    compute_job_id="fixture", gguf_identity=file_identity(gguf),
                    server_identity=file_identity(server))
    path = tmp_path / "admission.json"
    watcher = RouteWatcher(path, identity, base_url=proposer["base_url"])
    monkeypatch.setitem(sys.modules, "autoresearch.llm.providers",
                        SimpleNamespace(llamacpp_cache_prompt=lambda: False))
    monkeypatch.setattr(R.os, "sched_getaffinity", lambda _: range(63), raising=False)
    monkeypatch.setattr(R.os, "getloadavg", lambda: (0, 0, 0))
    monkeypatch.setattr(R.shutil, "which", lambda _: sys.executable)
    monkeypatch.setattr(R, "check_watcher", lambda _: None)
    for key, value in R.WORKER_THREAD_LIMITS.items():
        monkeypatch.setenv(key, value)
    monkeypatch.setenv("LLAMACPP_BASE_URL", proposer["base_url"])

    watcher.emit(state="ready", now_ns=SECOND)
    assert R.runtime_guard(spec, path)["gguf_identity"] == file_identity(gguf)
    for missing in ("gguf_path", "gguf_identity", "server_path", "server_identity"):
        watcher.identity.pop(missing)
        watcher.emit(state="ready", now_ns=SECOND)
        with pytest.raises(R.ProtocolMismatch, match=f"pinned {missing.split('_')[0]} file identity"):
            R.runtime_guard(spec, path)
        watcher.identity[missing] = identity[missing]
    server.write_bytes(b"replaced fixture executable")
    watcher.emit(state="hold", now_ns=SECOND, hold_started_ns=SECOND)
    with pytest.raises(R.ProtocolMismatch, match="pinned server file identity"):
        R.runtime_guard(spec, path)
