"""Ordered D.3b engineering cases using the production controller and accounting."""
from __future__ import annotations

from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from threading import Event, Thread

import numpy as np

from r1.c3.d3 import assemble
from r1.c3.d3.campaign_chunk import _write_json, sha256sums
from r1.c3.d3.d3b_launch import LaunchStop, require
from r1.c3.d3_sidecar import POLL_S, SidecarLost, SidecarPinMismatch, fallback_stop
from r1.c3.prior_model import Forecast
from r1.c3.train.types import BIN_OPTIONS


CASES = ("startup", "a5_e1_e2", "a3_e1_e2", "delayed_response", "reply_failures",
         "process_loss", "wrong_digest", "accounting_boundary", "last_health_exit")
FAULT_RELEASE_SECONDS = 2 * POLL_S


class SmokeAdmissionRefusal(LaunchStop):
    """The selected card was occupied before the smoke could start."""


def append(path, record):
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, sort_keys=True, allow_nan=False) + "\n")
        handle.flush()


def journal_event(campaign, trial, epoch, event, payload):
    return {"campaign_id": campaign, "trial_id": trial, "event_type": event,
            "payload": {**payload, "epoch": epoch}}


class Attempt:
    def __init__(self, path, campaign):
        self.path = Path(path)
        self.path.mkdir()
        self.campaign = campaign
        self.events = []
        self.trial = None

    def event(self, event_type, payload):
        record = journal_event(self.campaign, self.trial, self.epoch, event_type, payload)
        self.events.append(record)
        append(self.path / "events.jsonl", record)

    def progress(self, data):
        require(data["epoch"] == self.epoch and data["budget_index"] == self.budget_index,
                "sidecar progress has the wrong forecast identity")
        self.event("sidecar_waiting", data)

    def decide(self, controller, view):
        self.budget_index, self.epoch = view.budget_index, view.epoch
        self.trial = f"t{self.budget_index:03d}"
        view_sha256 = view.input_hash()
        self.event("forecast_view", {"view_sha256": view_sha256, "budget_index": self.budget_index})
        origin = None
        if view.epoch == "E2":
            origin = controller.keep_prior(view).source
        decision = controller.decide(view, {"continue": True, "skip": False, "verify": False})
        require(decision.llm_calls == 0, "a learned forecast charged an LLM call")
        self.event("control_decision", {"detail": decision.detail, "llm_calls": decision.llm_calls,
                                        "view_sha256": view_sha256, "prior_source": origin})
        for event_type, payload in decision.events:
            self.event(event_type, payload)
        return decision.detail, origin

    def counts(self, forecasts, fallbacks):
        counts = fallback_stop([self.events])
        require((counts["forecasts"], counts["fallbacks"]) == (forecasts, fallbacks),
                f"unexpected forecast accounting in {self.path.name}: {counts}")
        return counts

    def seal(self, status, **fields):
        _write_json(self.path / "chunk.json", {"stage": "b", "status": status, "label": "ENGINEERING_ONLY", **fields})
        sha256sums(self.path)


def parity(detail, reference):
    served = Forecast(tuple(detail["probs"]), "served", "", 0).probs
    expected = Forecast(tuple(reference["probs"]), "reference", "", 0).probs
    error = float(np.max(np.abs(np.asarray(served) - expected)))
    require(error <= 1e-6 and np.argmax(served) == np.argmax(expected), "frozen forecast parity failed")
    return {"served": served, "reference": expected, "max_abs_error": error, "mode": int(np.argmax(served))}


@contextmanager
def fault_endpoint(status, body, *, delayed=False, health=False):
    """One job-owned loopback response. The journal releases the partial body."""
    requests = []
    partial, release, progress_released = Event(), Event(), Event()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def reply(self):
            requests.append((self.command, self.path))
            self.send_response(status)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            if delayed:
                self.wfile.write(body[:9])
                self.wfile.flush()
                partial.set()
                # A broken progress path must finish and fail the case.
                if release.wait(FAULT_RELEASE_SECONDS):
                    progress_released.set()
                self.wfile.write(body[9:])
            else:
                self.wfile.write(body)

        def do_GET(self):
            if health and self.path == "/health":
                self.reply()
            else:
                self.send_error(404)

        def do_POST(self):
            if not health and self.path == "/forecast":
                self.rfile.read(int(self.headers["Content-Length"]))
                self.reply()
            else:
                self.send_error(404)

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}", requests, partial, release, progress_released
        finally:
            release.set()
            server.shutdown()
            thread.join()


@contextmanager
def expected_failure(exception, *, match=None):
    result = {}
    try:
        yield result
    except exception as exc:
        require(match is None or match in str(exc), f"unexpected {type(exc).__name__} disposition: {exc}")
        result.update(exception=type(exc).__name__, detail=str(exc))
    else:
        require(False, f"expected {exception.__name__}")


class Smoke:
    def __init__(self, host):
        self.host = host
        self.fixture = host.fixture
        self.out = host.out
        self.lost = None

    def attempt(self, case, name="attempt-01"):
        return Attempt(self.out / f"{case}-{name}", self.fixture.campaign)

    def startup(self):
        return self.host.startup()

    def a5_e1_e2(self):
        run = self.attempt("02")
        controller = self.host.controller("A5", progress=run.progress)
        start = len(self.host.sidecar_forecasts())
        e1, _ = run.decide(controller, self.fixture.view("e1"))
        first = self.host.sidecar_forecasts()[start:]
        _, reused = run.decide(controller, self.fixture.view("reuse_e2"))
        require(reused.endswith(":e1_forecast") and self.host.sidecar_forecasts()[start:] == first,
                "E2 reuse made another request")
        run.counts(1, 0)
        fresh, origin = run.decide(controller, self.fixture.view("fresh_e2"))
        require(origin.endswith(":e2_forecast"), "fresh E2 did not reforecast")
        captures = self.host.sidecar_forecasts()[start:]
        reference = self.host.reference["predictions"]
        require(len(captures) == 2 and [item["prompt_sha256"] for item in captures] ==
                [self.host.prompts[name]["sha256"] for name in ("e1", "fresh_e2")],
                "served prompt bytes differ from the offline replay")
        result = {"e1": parity(e1, reference["e1"]), "fresh_e2": parity(fresh, reference["fresh_e2"]),
                  "sidecar_requests": len(captures), "reuse": reused, "counts": run.counts(2, 0),
                  "sidecar": captures, "calibration_sha256": self.host.reference["calibration_sha256"],
                  "bin_order": list(BIN_OPTIONS)}
        run.seal("complete")
        return result

    def a3_e1_e2(self):
        run = self.attempt("03")
        controller = self.host.controller("A3")
        start = self.host.sidecar_forecasts()
        result = {}
        for name in ("e1", "fresh_e2"):
            detail, origin = run.decide(controller, self.fixture.view(name))
            if name == "fresh_e2":
                require(origin.endswith(":e2_forecast"), "A3 fresh E2 did not reforecast")
            result[name] = parity(detail, self.host.a3_reference[name])
        require(self.host.sidecar_forecasts() == start, "A3 made a sidecar request")
        result.update(counts=run.counts(0, 0), sidecar_requests=0, bin_order=list(BIN_OPTIONS))
        run.seal("complete")
        return result

    def delayed_response(self):
        run = self.attempt("04")
        body = json.dumps({"digest": self.host.sidecar_digest, "probs": self.host.reference["predictions"]["e1"]["probs"]})
        with fault_endpoint(200, body.encode(), delayed=True) as (url, requests, partial, release, progress_released):
            def progress(record):
                if partial.is_set():
                    run.progress(record)
                    release.set()

            controller = self.host.controller("A5", url=url, progress=progress)
            detail, _ = run.decide(controller, self.fixture.view("e1"))
        progress_events = [event for event in run.events if event["event_type"] == "sidecar_waiting"]
        require(requests == [("POST", "/forecast")] and progress_events and progress_released.is_set(),
                "partial reply lacked attributable progress or issued more than one request")
        run.seal("complete")
        return {"requests": requests, "progress": progress_events, "counts": run.counts(1, 0),
                "parity": parity(detail, self.host.reference["predictions"]["e1"])}

    def reply_failures(self):
        digest = self.host.sidecar_digest
        variants = (("http", 503, b"{}"), ("invalid-json", 200, b"["),
                    ("missing", 200, {"digest": digest}), ("non-numeric", 200, {"digest": digest, "probs": ["x"] * 12}),
                    ("invalid-sum", 200, {"digest": digest, "probs": [0.5] * 12}))
        findings = {}
        for label, status, data in variants:
            run = self.attempt("05", label)
            with fault_endpoint(status, data if isinstance(data, bytes) else json.dumps(data).encode()) as (url, requests, _, _, _):
                controller = self.host.controller("A5", url=url, progress=run.progress)
                detail, _ = run.decide(controller, self.fixture.view("e1"))
            require(requests == [("POST", "/forecast")] and str(detail.get("fallback")).startswith("prior_unavailable:"),
                    f"{label} did not take one reply-level fallback")
            expected = controller.prior.fallback.forecast({"node": "digits_mlp"})
            require(np.allclose(detail["probs"], expected.probs, rtol=0, atol=1e-12),
                    f"{label} returned a different fallback prior")
            findings[label] = {"counts": run.counts(1, 1), "requests": requests, "fallback": detail["fallback"],
                               "reason": next(e["payload"] for e in run.events if e["event_type"] == "prior_unavailable")}
            run.seal("complete")
        return findings

    def process_loss(self):
        lost = self.attempt("06")
        before = self.host.live("before-loss")
        self.host.stop_sidecar()
        controller = self.host.controller("A5", progress=lost.progress)
        with expected_failure(SidecarLost) as outcome:
            lost.decide(controller, self.fixture.view("e1"))
        counts = lost.counts(0, 0)
        lost.seal("infrastructure_lost", **outcome, admitted=False,
                  admitted_outcomes=0, admitted_worker_runs=0, admitted_forecasts=0,
                  co_tenants=self.host.cotenants(), gpu_uuid=self.host.uuid)
        self.lost = lost.path
        retry = self.attempt("06", "attempt-02")
        self.host.start_sidecar()
        restarted = self.host.live("after-restart")
        require(before["gpu_uuid"] == restarted["gpu_uuid"] and before["model"] == restarted["model"]
                and before["sidecar_pid"] != restarted["sidecar_pid"], "restart changed lease or reused the service PID")
        detail, _ = retry.decide(self.host.controller("A5", progress=retry.progress), self.fixture.view("e1"))
        result = {"lost": lost.path.name, "retry": retry.path.name, "sidecar_lost_reattempts": 1,
                  "lost_counts": counts, "retry_counts": retry.counts(1, 0),
                  "parity": parity(detail, self.host.reference["predictions"]["e1"]),
                  "before": before, "restarted": restarted}
        retry.seal("complete", retry_of=lost.path.name, gpu_uuid=self.host.uuid)
        return result

    def wrong_digest(self):
        expected = self.host.sidecar_digest
        wrong = "0" * 64 if expected != "0" * 64 else "1" * 64
        findings = {}
        for phase in ("health", "forecast"):
            run = self.attempt("07", phase)
            health = phase == "health"
            body = {"digest": wrong, "status": "ok"} if health else {"digest": wrong, "probs": [1 / 12] * 12}
            with fault_endpoint(200, json.dumps(body).encode(), health=health) as (url, requests, _, _, _):
                with expected_failure(SidecarPinMismatch) as outcome:
                    if health:
                        self.host.check_health(url, self.host.job_pid, expected, fault=True)
                    else:
                        self.host.live("before-forecast-mismatch")
                        run.decide(self.host.controller("A5", url=url, progress=run.progress), self.fixture.view("e1"))
            require(requests == ([("GET", "/health")] if health else [("POST", "/forecast")]),
                    "digest STOP issued a follow-on request")
            findings[phase] = {**outcome, "expected": expected, "observed": wrong,
                               "counts": run.counts(0, 0), "requests": requests}
            run.seal("protocol_stopped", **findings[phase])
        return findings

    def accounting_boundary(self):
        require(self.lost is not None, "there is no sealed SidecarLost attempt to exclude")
        n = self.fixture.data["accounting_fresh_forecasts"]
        require(n == 100, "the accounting fixture requires 100 fresh forecasts")
        findings = {}
        for fallbacks in (1, 2):
            chunk, events = self.accounting_chunk(n, fallbacks)
            counts = fallback_stop([events])
            require((counts["forecasts"], counts["fallbacks"], counts["stop"]) == (100, fallbacks, fallbacks == 2),
                    "the synthetic accounting journal lost forecast/fallback identity")
            if fallbacks == 1:
                require(assemble.check_stage_b_fallbacks([chunk]) == counts, "G7 differed at exactly 1%")
                disposition = "PASS"
            else:
                with expected_failure(assemble.AssembleStop, match="2/100") as disposition:
                    assemble.check_stage_b_fallbacks([chunk])
            findings[str(fallbacks)] = {"counts": counts, "disposition": disposition, "admitted": [chunk.name]}
        with expected_failure(assemble.AssembleStop, match="complete accepted attempt") as excluded:
            assemble.check_stage_b_fallbacks([self.lost, self.out / "08-fallbacks-1"])
        return {"replays": findings, "excluded_attempt": self.lost.name, "excluded_refusal": excluded}

    def accounting_chunk(self, n, fallbacks):
        chunk = self.out / f"08-fallbacks-{fallbacks}"
        campaign = chunk / "campaigns" / self.fixture.campaign
        campaign.mkdir(parents=True)
        events = []
        for i in range(n):
            trial = f"t{i + 1:03d}"
            detail = {"fallback": "prior_unavailable: synthetic"} if i < fallbacks else {"sidecar_compute_s": 0.01}
            events.append(journal_event(campaign.name, trial, "E1", "control_decision", {"detail": detail, "llm_calls": 0}))
            if i < fallbacks:
                events.append(journal_event(campaign.name, trial, "E1", "prior_unavailable", {"reason": detail["fallback"]}))
        events.append(journal_event(campaign.name, "t100", "E2", "control_decision", {"detail": {}, "llm_calls": 0,
                                                                                     "prior_source": "A5:e1_forecast"}))
        require(all(e["event_type"] != "llm_call" and e["payload"].get("llm_calls", 0) == 0 for e in events),
                "sidecar accounting replay charged an LLM call")
        for event in events:
            append(campaign / "events.jsonl", event)
        meta = {"stage": "b", "arm": "A5", "node": "digits_mlp", "repetition": 0, "status": "complete"}
        _write_json(chunk / "chunk.json", {**meta, "instances": [campaign.name]})
        _write_json(campaign / "summary.json", {**meta, "instance_seed": int(campaign.name.split("__s")[1])})
        sha256sums(chunk)
        return chunk, events

    def last_health_exit(self):
        run = self.attempt("09")
        self.host.live("before-last-forecast")
        detail, _ = run.decide(self.host.controller("A5", progress=run.progress), self.fixture.view("e1"))
        result = {"parity": parity(detail, self.host.reference["predictions"]["e1"]), "counts": run.counts(1, 0),
                  "last_health": self.host.live("last-health"), "cleanup": self.host.stop_services()}
        run.seal("complete")
        return result

    def run(self, bindings, *, validate):
        results = []
        receipt = {"schema": "r1_d3b_same_job_smoke/v1", "label": "ENGINEERING_ONLY", **bindings}
        receipt.update(status="FAIL", cases_passed=[], cases=results)
        case = 0
        try:
            for case, name in enumerate(CASES, 1):
                result = getattr(self, name)()
                require(isinstance(result, dict) and result, f"case {case:02} produced no result")
                results.append({"case": case, "name": name, "status": "PASS", "result": result})
                receipt["cases_passed"].append(case)
                _write_json(self.out / "receipt.json", receipt)
            receipt.update(self.host.finish())
            validate({**receipt, "status": "PASS"})
            receipt["status"] = "PASS"
        except BaseException as exc:
            failed_case = 0 if case == 1 and isinstance(exc, SmokeAdmissionRefusal) else case
            receipt.update(failure={"case": failed_case, "exception": type(exc).__name__, "detail": str(exc)})
            if failed_case and failed_case not in receipt["cases_passed"]:
                results.append({"case": case, "name": CASES[case - 1], "status": "FAIL"})
            receipt.update(cleanup_after_failure=self.host.cleanup())
            raise
        finally:
            _write_json(self.out / "receipt.json", receipt)
            sha256sums(self.out)
        return receipt
