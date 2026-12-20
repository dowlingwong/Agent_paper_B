"""§4F B4F-SHARE-1 delay/failure fixtures (compute/20261219-75 add. 123). Tier-2 CPU; no GPU, no launch.

Matched inputs: one cleared synthetic start (``digits_mlp``, order 0, roster arm order K, P, L, X), the
scripted proposer, a config-metric worker, fake K/P sidecars and the injected audit runner, run through
the production path ``B4FUnitRunner -> b4f_executor.arm_executor -> released D.3 run_chunk/
run_real_campaign -> b4f_executor.audit_executor`` exactly as in ``test_b4f_executor``. Each scenario
changes one timing or failure factor and compares, per arm, the decision fingerprint (status, caps,
search decisions and edits, controller actions, audit gains) with the unperturbed run.

The injected magnitudes are fixture-scale (tens of milliseconds, a 0.5 s stand-in for the 600 s run
limit, virtual card-seconds for the U_max watchdog); they show which code path a delay or failure takes,
not production durations. When ``B4F_TIMING_FIXTURE_OUT`` names a directory, every scenario writes its
fingerprint and comparison there as JSON.
"""
from __future__ import annotations

import functools
import hashlib
import json
import os
import threading
import time
from pathlib import Path

import pytest

from r1.c3 import a4_campaign_runner as R4
from r1.c3 import b4f_contracts as C
from r1.c3 import b4f_executor as E
from r1.c3 import b4f_guards as G
from r1.c3 import b4f_roster as R
from r1.c3 import b4f_runner as BR
from r1.c3.serve import FakeLoader, Pin, Sidecar, write_fake_pin
from r1.headroom.scripted_manager import ScriptedRandomManager
from r1.tests import test_b4f_executor as X
from r1.tests.c3_campaign_fixtures import HARNESS, SeededConfigMetricWorker, apply_edit, config_metric
from autoresearch.worker.base import WorkerResult

TASK = "digits_mlp"
BASE_S = 0.01            # fixture base latency per proposer call, sidecar forecast and search run
PER_ARM_CARD_S = 800.0   # virtual held card-seconds per arm for the U_max watchdog scenarios
OUT = os.environ.get("B4F_TIMING_FIXTURE_OUT")

# Injection plan, read in the parent and (for workers) in the forked search-run child.
PLAN: dict = {}


class APITimeoutError(Exception):
    """Stand-in with the OpenAI SDK class name: what the harness surfaces when a proposer request
    exceeds the client timeout (``transport_retry.py:108-109`` does not retry timeouts)."""


class APIConnectionError(Exception):
    """Stand-in with the OpenAI SDK class name: the proposer server went away (services released)."""


class InternalServerError(Exception):
    """Stand-in for the SDK status error left after the harness's bounded retries of an HTTP 503
    (``transport_retry.py`` retries ``server_5xx`` three times, then re-raises the last error)."""
    status_code = 503


# add. 124: set by the fixture's release hook (the unit's bounded release stops the lane services).
RELEASED = threading.Event()
HANGING = threading.Event()  # set while an injected proposer call hangs


def _arm_of(node_dir) -> str:
    parts = Path(node_dir).parts
    return parts[parts.index("search") + 1] if "search" in parts else "?"


def _worker_factory(node_dir, seed):
    arm = _arm_of(node_dir)

    class TimingWorker(SeededConfigMetricWorker):
        @staticmethod
        def _editable(node_spec):
            editable = getattr(node_spec, "editable_paths", None) or ("train.py",)
            return str(editable[0])

        def _apply(self, proposal, node_spec):
            rel = self._editable(node_spec)
            path = Path(self.node_root) / rel
            files = {rel: path.read_text()}
            edit = (proposal.extra or {}).get("structured_edit")
            if edit:
                files = apply_edit(files, edit)
                path.write_text(files[rel])
            return rel, files[rel], getattr(node_spec, "metric_name", None) or "val_score"

        def run_trial(self, proposal, node_spec, budget_index):
            plan = PLAN.get("worker", {})
            time.sleep((plan.get("delay_by_arm") or {}).get(arm, plan.get("delay", 0.0)))
            if plan.get("arm") == arm and plan.get("index") == budget_index:
                if plan.get("kind") == "stall":
                    time.sleep(plan["stall_s"])
                elif plan.get("kind") == "oom":
                    from autoresearch.memory.schemas import FailureCategory
                    return WorkerResult(
                        worker_mode="fixture_oom_worker", changed_files=(), success=False,
                        parsed_metrics={}, raw_log_ref="", patch_ref="",
                        git_commit_before="b", git_commit_after="b",
                        failure_message="torch.OutOfMemoryError: CUDA out of memory (injected)",
                        extra={"failure_category": FailureCategory.RUNTIME_ERROR.value})
            self.runs += 1
            rel, text, metric_name = self._apply(proposal, node_spec)
            return WorkerResult(
                worker_mode=self.mode, changed_files=(rel,), success=True,
                parsed_metrics={metric_name: config_metric(text, self.scale)},
                raw_log_ref="fake.log", patch_ref="fake.diff",
                git_commit_before="b", git_commit_after="a")

        def run_trial_at_seed(self, proposal, node_spec, budget_index, *, train_seed, split_seed=None):
            plan = PLAN.get("worker", {})
            time.sleep((plan.get("delay_by_arm") or {}).get(arm, plan.get("delay", 0.0)))
            self.runs += 1
            rel, text, metric_name = self._apply(proposal, node_spec)
            h = int(hashlib.sha256(f"{text}|{train_seed}|{split_seed}".encode()).hexdigest()[:8], 16)
            metric = round(config_metric(text, self.scale) + self.scale * ((h % 9) - 4) / 8.0, 6)
            return WorkerResult(
                worker_mode=self.mode, changed_files=(), success=True,
                parsed_metrics={metric_name: metric}, raw_log_ref="fake.log", patch_ref="",
                git_commit_before="b", git_commit_after="b")

    return TimingWorker(node_dir)


class _OOMOnce:
    """Fake sidecar model that fails one forecast the way a CUDA OOM in the service would (HTTP 500)."""

    def __init__(self, call: int):
        self.call = call

    def load(self, pin):
        seen = {"n": 0}

        def predict(row):
            seen["n"] += 1
            if seen["n"] == self.call:
                raise RuntimeError("CUDA out of memory (injected)")
            return list(X.RAW)
        return predict


def _manager_factory(order, built):
    def factory(_manifest, seed, repetition):
        arm = order[len(built)]
        built.append(arm)
        manager = ScriptedRandomManager(TASK, seed=seed, repetition=repetition)
        inner = manager.propose_next_trial
        calls = {"n": 0}

        @functools.wraps(inner)
        def propose_next_trial(*args, **kwargs):
            calls["n"] += 1
            plan = PLAN.get("manager", {})
            time.sleep((plan.get("delay_by_arm") or {}).get(arm, plan.get("delay", 0.0)))
            if plan.get("arm") == arm and plan.get("call") == calls["n"]:
                if plan["kind"] == "stall":
                    time.sleep(plan["stall_s"])
                elif plan["kind"] == "timeout":
                    raise APITimeoutError("Request timed out (injected)")
                elif plan["kind"] == "http_5xx_exhausted":  # add. 124: retries exhausted on 503
                    raise InternalServerError("Error code: 503 (injected, after 3 attempts)")
                elif plan["kind"] == "refused_retry":  # add. 124: the send reservation refused a retry
                    from r1.c3 import b4f_proposals as P
                    raise P.RefusedRetry({"injected": True})
                elif plan["kind"] == "hang_until_release":
                    # add. 124: no client request timeout in the pinned stack (timeout=None); the call
                    # waits until the unit's bounded release stops the services, then the connection drops.
                    HANGING.set()
                    if not RELEASED.wait(plan.get("max_wait_s", 30.0)):
                        raise AssertionError("fixture: the release never came")
                    raise APIConnectionError("Connection error (services released, injected)")
            return inner(*args, **kwargs)

        manager.propose_next_trial = propose_next_trial
        return manager
    return factory


def _jsonl(path: Path) -> list:
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def _digest(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=str).encode()).hexdigest()


def _fingerprint(attempt_root: Path, attempt_id: str, unit_id: str, terminal: dict, order) -> dict:
    audits_path = attempt_root / "audits" / f"audits-{attempt_id}.json"
    audit_arms = (json.loads(audits_path.read_text())["starts"][0]["arms"]
                  if audits_path.is_file() else {})
    arms = {}
    for arm in order:
        sroot = attempt_root / "search" / arm / attempt_id
        term_path = sroot / "terminal.json"
        if not term_path.is_file():
            arms[arm] = {"ran": False}
            continue
        term = json.loads(term_path.read_text())
        camp = sroot / "chunk" / "campaigns" / unit_id
        ledger = _jsonl(camp / "ledger.jsonl")
        decisions = [[r.get("budget_index"), r.get("decision"),
                      ((r.get("extra") or {}).get("manager") or {}).get("structured_edit"),
                      r.get("parsed_metrics")] for r in ledger]
        actions = [[(row.get("record") or {}).get("randomization", {}).get("action_selected"),
                    (row.get("record") or {}).get("randomization", {}).get("sidecar_fallback")]
                   for row in _jsonl(camp / "a4_ledger.jsonl")
                   if isinstance((row.get("record") or {}).get("randomization"), dict)]
        events = _jsonl(camp / "events.jsonl")
        audit = audit_arms.get(arm, {})
        arms[arm] = {
            "ran": True,
            "status": term.get("status"), "stop_class": term.get("stop_class"),
            "retry_allowed": term.get("retry_allowed"), "ended_on": term.get("ended_on"),
            "endpoint_status": term.get("endpoint_status"),
            "counts": (term.get("limits") or {}).get("counts"),
            "sidecar_calls_attempted": term.get("sidecar_calls_attempted"),
            "fallback_calls": term.get("fallback_calls"),
            "proposer_errors": term.get("proposer_errors"),
            "decisions_sha256": _digest(decisions), "n_decisions": len(decisions),
            "failed_invalid": sum(1 for d in decisions if d[1] == "failed_invalid"),
            "n_keeps": sum(1 for d in decisions if d[1] == "kept"),  # add. 124: keeps (TrialDecision.KEPT)
            "opportunities": [d[0] for d in decisions],  # add. 124: the budget-index sequence
            "actions_sha256": _digest(actions), "n_actions": len(actions),
            "audit_status": audit.get("status"),
            "audit_gains_sha256": _digest(audit.get("audit_raw_gains")),
            "final_config_sha256": audit.get("final_config_sha256"),
            # recorded timing (never a decision input): compared only to show what timing changes
            "timing": {
                "ledger_wall_clock_s": round(sum(float(r.get("wall_clock_seconds") or 0.0)
                                                 for r in ledger), 3),
                "sidecar_waiting_events": sum(1 for e in events
                                              if e.get("event_type") == "sidecar_waiting"),
                "ledger_sha256": term.get("ledger_sha256"),
                "final_snapshot_sha256": term.get("final_snapshot_sha256"),
            },
        }
    return {"unit_status": terminal.get("status"),
            "completed_arms": [c.split(":")[1] for c in terminal.get("completed_arms") or []],
            "stop_reason": (terminal.get("evidence") or {}).get("stop_reason")
            if isinstance(terminal.get("evidence"), dict) else terminal.get("stop_reason"),
            "error": terminal.get("error"), "arms": arms}


DECISION_KEYS = ("ran", "status", "stop_class", "retry_allowed", "ended_on", "endpoint_status", "counts",
                 "sidecar_calls_attempted", "fallback_calls", "proposer_errors", "decisions_sha256",
                 "n_decisions", "failed_invalid", "n_keeps", "opportunities", "actions_sha256", "n_actions",
                 "audit_status",
                 "audit_gains_sha256", "final_config_sha256")


def _compare(base: dict, other: dict) -> dict:
    out = {}
    for arm, b in base["arms"].items():
        o = other["arms"][arm]
        changed = [k for k in DECISION_KEYS if b.get(k) != o.get(k)]
        timing = [k for k in ("ledger_wall_clock_s", "sidecar_waiting_events", "ledger_sha256",
                              "final_snapshot_sha256")
                  if (b.get("timing") or {}).get(k) != (o.get("timing") or {}).get(k)]
        out[arm] = {"decision_fields_changed": changed, "recorded_timing_changed": timing}
    return out


def run_unit(tmp_path: Path, plan: dict, *, sidecar=None, probe=None, monitor_interval_s=1.0) -> dict:
    """One matched four-arm start; ``plan`` injects proposer/worker delays or failures.

    add. 124: ``monitor_interval_s`` runs the runner's own watchdog/heartbeat loop during the arms, as
    the job wrapper's 2 s heartbeat loop does in production (default 1 s). Without it the independent
    dead-man (5 s detection) releases a unit whose arm runs longer than 5 s; ``None`` turns it off.
    A deadline can then fire inside a running arm; its stop hook releases the unit, and the fixture's
    primary release sets ``RELEASED`` (the lane services are stopped)."""
    PLAN.clear()
    PLAN.update(plan)
    RELEASED.clear()
    HANGING.clear()
    sidecar = sidecar or {}
    roster = R.build_roster(n=14)
    row = next(r for r in roster["starts"] if r["task"] == TASK)
    order = list(row["arm_order"])
    unit_id = row["campaign_id"]
    attempt_id = f"{unit_id}__a01"
    servers, urls, digests = [], {}, {}
    for arm, base in (("K", "fake-base-k@0"), ("P", "fake-base-p@0")):
        pin = Pin.load(write_fake_pin(tmp_path / f"pin-{arm}", base=base))
        spec = sidecar.get(arm, {})
        server = Sidecar(pin, spec.get("loader") or FakeLoader({"default": X.RAW}),
                         delay_s=spec.get("delay_s", 0.0), delay_calls=spec.get("delay_calls"))
        urls[arm] = server.start()
        digests[arm] = server.digest
        servers.append(server)
    built: list = []
    pins = X._arm_pins(digests["K"], digests["P"])
    config = {
        "schema": E.EXECUTOR_SCHEMA, "roster_row": row, "arm_pins": pins,
        "proposer_manifest": {
            "proposer": dict(C.EXPECTED_PROPOSER_SETTINGS),
            "arms": {arm: {"proposer": dict(C.EXPECTED_PROPOSER_SETTINGS), "state_reset": {
                "state_id": f"{unit_id}:{arm}", "cache_id": f"{unit_id}:{arm}:cache",
                "fresh_service_state": True, "shared_conversation": False, "shared_cache": False,
                "fresh_start": arm == order[0], "reset_before_arm": True,
                "reset_after_previous_arm": True}} for arm in order}},
        "d3_manifest": X._d3_doc(), "observed": X._observed(), "harness_root": str(HARNESS),
        "apply_env": False, "sidecar": {"urls": urls}, "sidecar_poll_s": 0.005,
        "manager_factory": _manager_factory(order, built), "worker_factory": _worker_factory,
        "tokenizers": X._tokenizers(),
        "x_supply": lambda _view, _row: {"vector": X.RAW, "version": "fixture-X/v1",
                                          "digest": R.X_MODEL_SHA256},
        "audit_runner": X._audit_runner_factory({"fits": []}),
        "audit_environment_probe": lambda: {"ok": True}, "base_dir": str(X.REPO),
    }
    refit_state = tmp_path / "refit.json"
    refit_guard = G.B4FRefitGuard(refit_state)
    for arm in ("K", "P"):
        refit_guard.admit(arm, 100.0, projected_gpu_h=0.1, recipe_sha256="a" * 64, inputs_sha256="b" * 64)
        refit_guard.settle(arm, actual_gpu_h=0.1, status="complete",
                           weights_sha256=pins[arm]["model"]["sha256"])
    receipts = {arm: refit_guard.terminal_receipt(arm) for arm in ("K", "P")}
    weight_inputs = {"arm_pins": pins, "refit_receipts": receipts,
                     "routing_table": C.policy_routing_table(pins),
                     "published_digests": {arm: {"sha256": pins[arm]["model"]["sha256"], "published": True}
                                           for arm in ("K", "P")}}
    attempt_root = tmp_path / "launch" / unit_id / attempt_id
    holder = {}
    runner = BR.B4FUnitRunner(
        unit_id=unit_id, attempt_id=attempt_id, host="c03-001-175.gridka.de",
        card="GPU-fixture-0001", attempt_root=attempt_root, launch_root=tmp_path / "launch",
        roster_row=row, budget_state_path=tmp_path / "budget.json",
        storage_state_path=tmp_path / "storage.json", refit_state_path=refit_state,
        audit_state_path=tmp_path / "audit.json", weight_gate_state_path=tmp_path / "weight_gate.json",
        weight_gate_inputs=weight_inputs,
        release_primary=lambda unit, reason: (RELEASED.set(), {"released": True, "channel": "primary"})[1],
        release_fallback=lambda unit, reason: {"released": True, "channel": "fallback"},
        arm_executor=E.arm_executor, audit_executor=E.audit_executor, executor_config=config,
        deadman_poll_interval_s=0.05,
        telemetry_probe=(lambda: probe(holder["runner"], attempt_root, attempt_id, order))
        if probe else None)
    holder["runner"] = runner
    runner.admit(host_free_bytes={"c03-001-175.gridka.de": 20 * G.GIB},
                 host_free_entries={"c03-001-175.gridka.de": 2_000_000},
                 now=time.monotonic(), acquired_at=time.monotonic())
    raised = None
    if monitor_interval_s is not None:
        runner.start_monitor(monitor_interval_s)
    try:
        terminal = runner.execute()
    except BR.B4FRunnerError as exc:
        raised = f"{type(exc).__name__}: {exc}"
        terminal = dict(runner.terminal or {})
    finally:
        if monitor_interval_s is not None:
            runner.stop_monitor()
        for server in servers:
            server.stop()
        PLAN.clear()
    fp = _fingerprint(attempt_root, attempt_id, unit_id, terminal, order)
    fp.update(order=order, managers_built=built, runner_raised=raised, release_called=RELEASED.is_set(),
              budget_stop_reason=runner.budget.state.get("stop_reason"),
              budget_uncertain_card_s=runner.budget.state.get("uncertain_card_seconds"))
    return fp


@pytest.fixture(scope="module")
def base(tmp_path_factory):
    return run_unit(tmp_path_factory.mktemp("base"), {})


def _record(name: str, fp: dict, base_fp: dict) -> dict:
    cmp = _compare(base_fp, fp)
    if OUT:
        Path(OUT).mkdir(parents=True, exist_ok=True)
        Path(OUT, f"{name}.json").write_text(json.dumps(
            {"scenario": name, "fingerprint": fp, "vs_base": cmp}, indent=1, sort_keys=True, default=str))
    return cmp


AUDIT_KEYS = ("audit_status", "audit_gains_sha256", "final_config_sha256")


def _unchanged(cmp, arms, *, search_only=False):
    ignore = AUDIT_KEYS if search_only else ()
    return all(not [k for k in cmp[a]["decision_fields_changed"] if k not in ignore] for a in arms)


def _no_audit(fp) -> bool:
    """A unit stopped before the audit: no arm of the start has an audit endpoint (b4f_runner execute)."""
    return all(arm.get("audit_status") is None for arm in fp["arms"].values())


def test_base_is_complete_and_reproducible(base, tmp_path):
    assert base["order"] == ["K", "P", "L", "X"]
    assert base["unit_status"] == "complete" and base["completed_arms"] == base["order"]
    for arm in base["order"]:
        a = base["arms"][arm]
        assert a["status"] == "COMPLETE" and a["counts"]["runs"] == 20 and a["audit_status"] == "COMPLETE"
        assert a["n_keeps"] >= 1  # add. 124: the keep count is live (finite keeps)
    again = run_unit(tmp_path, {})
    cmp = _record("base_repeat", again, base)
    _record("base", base, base)
    assert _unchanged(cmp, base["order"]), cmp


@pytest.mark.parametrize("factor", [1.5, 3.0])
def test_uniform_latency_changes_no_decision(base, tmp_path, factor):
    """x1.5 and x3 per call on every proposer call, sidecar forecast and search run, all arms."""
    d = BASE_S * factor
    fp = run_unit(tmp_path, {"manager": {"delay": d}, "worker": {"delay": d}},
                  sidecar={"K": {"delay_s": d}, "P": {"delay_s": d}})
    cmp = _record(f"latency_x{factor}", fp, base)
    assert fp["unit_status"] == "complete"
    assert _unchanged(cmp, base["order"]), cmp
    assert any(cmp[a]["recorded_timing_changed"] for a in base["order"])  # timing is recorded, not used


def test_stalled_proposer_and_sidecar_calls_change_no_decision(base, tmp_path):
    """One proposer call (P, call 5) stalls 1 s; one K forecast stalls 0.5 s while the client polls."""
    fp = run_unit(tmp_path, {"manager": {"arm": "P", "call": 5, "kind": "stall", "stall_s": 1.0}},
                  sidecar={"K": {"delay_s": 0.5, "delay_calls": {3}}})
    cmp = _record("stall_proposer_P5_sidecar_K3", fp, base)
    assert fp["unit_status"] == "complete"
    assert _unchanged(cmp, base["order"]), cmp
    assert fp["arms"]["K"]["timing"]["sidecar_waiting_events"] > 0


@pytest.mark.parametrize("arm", ["K", "P", "L", "X"])
def test_proposer_timeout_ends_only_that_arm_as_infrastructure(base, tmp_path, arm):
    fp = run_unit(tmp_path, {"manager": {"arm": arm, "call": 5, "kind": "timeout"}})
    cmp = _record(f"proposer_timeout_{arm}", fp, base)
    a = fp["arms"][arm]
    assert a["status"] == "INFRASTRUCTURE_STOP" and a["stop_class"] == "service_lost"
    assert a["retry_allowed"] is True
    assert fp["unit_status"] == "interrupted" and arm not in fp["completed_arms"]
    assert _unchanged(cmp, [o for o in base["order"] if o != arm]), cmp


@pytest.mark.parametrize("arm", ["K", "P", "L", "X"])
def test_search_run_over_the_run_limit_stops_that_arm(base, tmp_path, monkeypatch, arm):
    """Stand-in 0.5 s for the 600 s ``SEARCH_RUN_LIMIT_S``; run 4 of one arm stalls 1.5 s."""
    monkeypatch.setattr(R4, "SEARCH_RUN_LIMIT_S", 0.5)
    fp = run_unit(tmp_path, {"worker": {"arm": arm, "index": 4, "kind": "stall", "stall_s": 1.5}})
    cmp = _record(f"run_limit_{arm}", fp, base)
    a = fp["arms"][arm]
    assert a["status"] == "STOP" and a["stop_class"] == "limit_hit" and a["retry_allowed"] is False
    assert fp["unit_status"] == "interrupted" and arm not in fp["completed_arms"]
    assert _unchanged(cmp, [o for o in base["order"] if o != arm]), cmp


@pytest.mark.parametrize("arm", ["K", "P", "L", "X"])
def test_worker_oom_is_a_charged_failed_run_that_changes_that_arm(base, tmp_path, arm):
    fp = run_unit(tmp_path, {"worker": {"arm": arm, "index": 4, "kind": "oom"}})
    cmp = _record(f"worker_oom_{arm}", fp, base)
    a = fp["arms"][arm]
    assert a["status"] == "COMPLETE" and a["counts"]["runs"] == 20
    assert a["failed_invalid"] == base["arms"][arm]["failed_invalid"] + 1
    assert "decisions_sha256" in cmp[arm]["decision_fields_changed"]
    assert _unchanged(cmp, [o for o in base["order"] if o != arm]), cmp


@pytest.mark.parametrize("arm", ["K", "P"])
def test_sidecar_oom_answer_falls_back_and_stops_that_arm(base, tmp_path, arm):
    fp = run_unit(tmp_path, {}, sidecar={arm: {"loader": _OOMOnce(3)}})
    cmp = _record(f"sidecar_oom_{arm}", fp, base)
    a = fp["arms"][arm]
    assert a["fallback_calls"] == 1 and a["status"] == "STOP" and a["stop_class"] == "fallback_stop"
    assert fp["unit_status"] == "interrupted" and arm not in fp["completed_arms"]
    assert _unchanged(cmp, [o for o in base["order"] if o != arm]), cmp


def _completed(attempt_root: Path, attempt_id: str, order) -> int:
    return sum(1 for arm in order if (attempt_root / "search" / arm / attempt_id / "terminal.json").is_file())


def test_monitoring_gap_under_the_deadline_changes_no_decision(base, tmp_path):
    """Telemetry 31 s old (> TELEMETRY_MAX_GAP_S) at the heartbeat before the third arm.

    Virtual clock: every sample is 100 s after the real time, so a 31 s gap fits after the unit start.
    """
    def probe(runner, root, attempt_id, order):
        now = time.monotonic() + 100.0
        started = float((runner.budget.state.get("active") or {}).get("started_at", now))
        last = now - 31.0 if _completed(root, attempt_id, order) == 2 else now
        return {"now": now, "observed_card_seconds": max(0.0, last - started), "last_telemetry_at": last}
    fp = run_unit(tmp_path, {}, probe=probe)
    cmp = _record("monitoring_gap_31s", fp, base)
    assert fp["unit_status"] == "complete"
    assert fp["budget_uncertain_card_s"] and fp["budget_uncertain_card_s"] > 0
    assert _unchanged(cmp, base["order"]), cmp


def test_invalid_telemetry_stops_the_unit_and_loses_later_arms(base, tmp_path):
    """A telemetry stamp before the unit start (monitor restart) at the heartbeat before the third arm."""
    def probe(runner, root, attempt_id, order):
        now = time.monotonic()
        started = float((runner.budget.state.get("active") or {}).get("started_at", now))
        bad = _completed(root, attempt_id, order) >= 2
        return {"now": now, "observed_card_seconds": max(0.0, now - started),
                "last_telemetry_at": started - 1.0 if bad else now}
    fp = run_unit(tmp_path, {}, probe=probe)
    cmp = _record("monitoring_invalid", fp, base)
    assert fp["budget_stop_reason"] == "budget_stop_invalid_or_untrusted_telemetry"
    assert fp["completed_arms"] == ["K", "P"]
    assert not fp["arms"]["L"]["ran"] and not fp["arms"]["X"]["ran"]
    assert _unchanged(cmp, ["K", "P"], search_only=True), cmp
    assert _no_audit(fp)  # the whole start loses its audit endpoints, completed arms included


@pytest.mark.parametrize("factor,expected", [(1.0, ["K", "P", "L", "X"]), (1.5, ["K", "P", "L"]),
                                              (3.0, ["K", "P"])])
def test_slowdown_against_the_unit_deadline_truncates_later_arms(base, tmp_path, factor, expected):
    """Virtual held card-seconds: 800 s per arm x factor; U_max = 3,600 s (b4f_guards.py:37,49)."""
    def probe(runner, root, attempt_id, order):
        now = time.monotonic()
        started = float((runner.budget.state.get("active") or {}).get("started_at", now))
        virtual = _completed(root, attempt_id, order) * PER_ARM_CARD_S * factor
        return {"now": now, "observed_card_seconds": max(now - started, virtual), "last_telemetry_at": now}
    fp = run_unit(tmp_path, {}, probe=probe)
    cmp = _record(f"umax_slowdown_x{factor}", fp, base)
    assert fp["completed_arms"] == expected
    lost = [a for a in base["order"] if a not in expected]
    assert all(not fp["arms"][a]["ran"] for a in lost)
    if lost:
        assert fp["budget_stop_reason"] == "budget_stop_held_card_seconds_deadline"
        # The watchdog also fires before the audit: no arm of the start is scored.
        assert _no_audit(fp)
        assert _unchanged(cmp, expected, search_only=True), cmp
    else:
        assert fp["unit_status"] == "complete"
        assert _unchanged(cmp, expected), cmp
