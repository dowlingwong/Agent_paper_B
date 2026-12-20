"""Local -83 batch 2 (add. 4 item 3, add. 5): trace the clock-derived ``worker_seconds_used`` / ``input_hash``
through the production arm controller under controlled timing perturbations.

Test-only, CPU only.  One fresh process per invocation (``python -m r1.tests.local_83_ktrace <args.json>``).
It runs ``local_83_driver.run`` (the production §4F factory and the pinned ``run_real_campaign``) with:

* a controlled perturbation of the ONE clock the harness charges ``worker_seconds`` from: the module
  ``time`` seen by ``autoresearch.control_plane.campaign`` is replaced by a proxy whose ``perf_counter`` is
  ``scale * t + offset + cumulative jitter`` (monotonic).  Every other clock, deadline and limit stays real;
* optional real slowdowns of each worker run (``slow_s``, a real sleep);
* recording, at every controller call, of the raw ``ControlView.canonical_payload()``, its ``input_hash`` and
  the returned ``ControlDecision``; at every prior (sidecar) call, the row the controller sent and the
  forecast; at every proposer call, the status, memory context and revision feedback the proposer received
  and the proposal it returned.

Nothing is excluded at record time: the raw values (clock fields included) are written to the trace.
"""
from __future__ import annotations

import dataclasses
import functools
import hashlib
import json
import sys
import time as _real_time
from pathlib import Path
from typing import Any, Mapping

from r1.tests import local_83_driver as D

HC = D.HC

CLOCK_BUDGET_KEYS = ("worker_seconds_used", "worker_seconds_remaining")


class ClockProxy:
    """``time`` as seen by the harness campaign module, with a controlled ``perf_counter``."""

    def __init__(self, *, scale: float = 1.0, offset: float = 0.0, jitter: float = 0.0):
        self._scale, self._offset, self._jitter = float(scale), float(offset), float(jitter)
        self._n = 0
        self._extra = 0.0
        self.calls = 0

    def perf_counter(self) -> float:
        self._n += 1
        self.calls += 1
        if self._jitter:
            self._extra += self._jitter * ((self._n * 7919) % 13) / 13.0
        return self._scale * _real_time.perf_counter() + self._offset + self._extra

    def __getattr__(self, name: str) -> Any:
        return getattr(_real_time, name)


def jsonable(value: Any) -> Any:
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        value = {f.name: getattr(value, f.name) for f in dataclasses.fields(value)}
    return json.loads(json.dumps(value, sort_keys=True, default=str))


def sha(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     default=str).encode()).hexdigest()


TRACE: dict[str, list] = {"controller": [], "prior": [], "proposer": []}


PLANT = {"on": False}


def _wrap_controller(controller: Any) -> None:
    orig = controller.decide

    @functools.wraps(orig)
    def decide(view, mask):
        decision = orig(view, mask)
        if PLANT["on"]:
            # Negative control only: a planted clock-derived value in the decision detail (never in production).
            used = float((view.budget or {}).get("worker_seconds_used") or 0.0)
            decision = dataclasses.replace(decision, detail={**decision.detail,
                                                             "planted_clock_bucket": int(used * 10)})
        TRACE["controller"].append({
            "epoch": str(view.epoch), "budget_index": int(view.budget_index),
            "payload": jsonable(view.canonical_payload()), "view_input_hash": view.input_hash(),
            "mask": jsonable(mask),
            "decision": {"action": decision.action, "scores": jsonable(decision.scores),
                         "controller_version": decision.controller_version,
                         "input_hash": decision.input_hash, "llm_calls": decision.llm_calls,
                         "detail": jsonable(decision.detail), "events": jsonable(list(decision.events))}})
        return decision

    controller.decide = decide


def _install_proposer_recorder() -> None:
    """Class-level: the §4F wrappers bind ``propose_next_trial`` when they are built (b4f_executor.py:497)."""
    cls = D.ScriptedRandomManager
    orig = cls.propose_next_trial

    @functools.wraps(orig)
    def propose(self, status, memory_context, node_spec, *args, **kwargs):
        proposal = orig(self, status, memory_context, node_spec, *args, **kwargs)
        TRACE["proposer"].append({
            "budget_index": int(getattr(status, "budget_index", -1)),
            "status": jsonable(status), "memory_context": jsonable(memory_context),
            "extra_args": jsonable([list(args), kwargs]),
            "proposal": jsonable({"summary": getattr(proposal, "proposal_summary", None),
                                  "objective": getattr(proposal, "objective", None),
                                  "extra": getattr(proposal, "extra", None)})})
        return proposal

    cls.propose_next_trial = propose


def _install_prior_recorder() -> None:
    orig = D.InProcessPrior.forecast

    def forecast(self, row, *, on_progress=None):
        out = orig(self, row, on_progress=on_progress)
        TRACE["prior"].append({"name": self.name, "row_sha256": sha(jsonable(row)), "row": jsonable(row),
                               "probs": list(out.probs)})
        return out

    D.InProcessPrior.forecast = forecast


def _install_compose_hook() -> None:
    orig_compose = D.compose

    def compose(args, cdir, unit_root, *, guard_prior):
        comp = orig_compose(args, cdir, unit_root, guard_prior=guard_prior)
        factory = comp["factory"]

        def wrapped(spec, seed, campaign_dir, recorder):
            kwargs, extra = factory(spec, seed, campaign_dir, recorder)
            _wrap_controller(kwargs["controller"])
            return kwargs, extra

        comp["factory"] = wrapped
        return comp

    D.compose = compose


def main(argv: list[str]) -> int:
    args = json.loads(Path(argv[1]).read_text())
    pert = dict(args.get("perturb") or {})
    clock = ClockProxy(scale=pert.get("scale", 1.0), offset=pert.get("offset", 0.0),
                       jitter=pert.get("jitter", 0.0))
    HC.time = clock
    PLANT["on"] = bool(args.get("plant_clock_dependency"))
    _install_prior_recorder()
    _install_proposer_recorder()
    _install_compose_hook()
    try:
        out = D.run(args)
    except D.CK.CheckpointStop as exc:
        out = {"mode": args["mode"], "status": "refused", "reason": exc.reason, "detail": exc.detail}
    out["perturb"] = pert
    out["slow_s"] = args.get("slow_s", 0.0)
    out["clock_calls"] = clock.calls
    out["trace"] = TRACE
    Path(args["out"]).write_text(json.dumps(out, sort_keys=True, indent=1, default=str) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
