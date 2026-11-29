"""Exact CPU-only development comparison for the verification-value study."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import asdict, dataclass
from fractions import Fraction as Q
import json
from pathlib import Path

CURRENT = Q(1, 4)
SAFE = Q(1, 8)
CALL_CAP = 3
SEED_COUNT = 32


@dataclass(frozen=True)
class Setting:
    name: str
    accuracy: Q = Q(3, 4)
    delivery: str = "before_safe"
    verification_cost: int = 1
    run_cap: int = 3
    run_price: Q = Q(0)


SETTINGS = (
    Setting("nf-ni-price-1-16", accuracy=Q(1, 2), run_cap=4, run_price=Q(1, 16)),
    Setting("nf-ni-price-1-8", accuracy=Q(1, 2), run_cap=4, run_price=Q(1, 8)),
    Setting("informative"),
    Setting("cost-2", verification_cost=2),
    Setting("delay-before-target", delivery="before_target"),
    Setting("delay-after-target", delivery="after_target"),
    Setting("accuracy-1-2", accuracy=Q(1, 2)),
    Setting("accuracy-9-16", accuracy=Q(9, 16)),
    Setting("accuracy-5-8", accuracy=Q(5, 8)),
    Setting("accuracy-1", accuracy=Q(1)),
)


@dataclass(frozen=True)
class Observation:
    signal: int | None = None
    pending: bool = False


class Policy:
    """Value the public continuation. The reference prices runs without future information."""

    def __init__(self, setting: Setting, *, sequential: bool):
        self.setting = setting
        self.sequential = sequential

    def target_forecast(self, observed: Observation) -> Q:
        return (observed.signal or 0) * (2 * self.setting.accuracy - 1)

    def target_value(self, runs: int, observed: Observation) -> Q:
        if not runs:
            return Q(0)
        return max(Q(0), self.target_forecast(observed) - self.setting.run_price)

    def target_continuation(self, runs: int, observed: Observation) -> Q:
        if self.sequential and observed.pending and self.setting.delivery == "before_target":
            return sum(self.target_value(runs, Observation(signal)) for signal in (-1, 1)) / 2
        return self.target_value(runs, observed)

    def safe_options(self, runs: int, observed: Observation) -> tuple[Q, Q]:
        skip = self.target_continuation(runs, observed)
        execute = skip
        if runs:
            execute = SAFE - self.setting.run_price + self.target_continuation(runs - 1, observed)
        return skip, execute

    def execute_safe(self, runs: int, observed: Observation) -> bool:
        skip, execute = self.safe_options(runs, observed)
        return execute > skip

    def execute_target(self, runs: int, observed: Observation) -> bool:
        return self.target_value(runs, observed) > 0

    def request(self, runs: int) -> bool:
        cost = self.setting.verification_cost
        if cost > runs:
            return False

        # C has the same payoff for both verification signals, so its keep value cancels.
        pass_value = max(self.safe_options(runs, Observation()))
        if self.sequential and self.setting.delivery == "before_safe":
            request_value = sum(max(self.safe_options(runs - cost, Observation(signal)))
                                for signal in (-1, 1)) / 2
        else:
            request_value = max(self.safe_options(runs - cost, Observation(pending=True)))
        return request_value - self.setting.run_price * cost > pass_value


@dataclass(frozen=True)
class Event:
    opportunity: int
    action: str
    spent_runs: int
    spent_calls: int
    observed_signal: int | None
    pending: bool


@dataclass(frozen=True)
class Trace:
    events: tuple[Event, ...]
    kept: tuple[str, ...]
    spent_runs: int
    spent_calls: int
    request_opportunity: int | None
    delivery_point: str | None
    unused_verification: bool
    pending: bool


def run_trajectory(policy: Policy, potential_signal: int) -> Trace:
    """Deliver only observations available at each decision, and log charged actions."""
    setting = policy.setting
    observed = Observation()
    events = []
    kept = []
    runs = setting.run_cap
    calls = 0
    opportunity = 0
    delivery_point = None

    def record(action: str) -> None:
        events.append(Event(opportunity, action, setting.run_cap - runs, calls,
                            observed.signal, observed.pending))

    def arrive(step: int) -> None:
        nonlocal opportunity, calls
        opportunity = step
        if calls >= CALL_CAP:
            raise ValueError("manager-call cap exceeded")
        calls += 1
        record("arrive")

    def charge(cost: int, action: str) -> None:
        nonlocal runs
        if cost > runs:
            raise ValueError("worker-run cap exceeded")
        runs -= cost
        record(action)

    def keep(edit: str, forecast: Q) -> None:
        if forecast > 0:
            kept.append(edit)
            record(f"keep_{edit}")
        else:
            record(f"discard_{edit}")

    def deliver(point: str) -> None:
        nonlocal observed, delivery_point
        if observed.pending and setting.delivery == point:
            delivery_point = point
            observed = Observation(potential_signal)
            record("deliver")

    arrive(0)
    charge(1, "assess_C")
    keep("C", CURRENT)
    requested = policy.request(runs)
    if requested:
        observed = Observation(pending=True)
        charge(setting.verification_cost, "request")
    else:
        record("pass")

    deliver("before_safe")
    arrive(1)
    if policy.execute_safe(runs, observed):
        charge(1, "execute_D")
        keep("D", SAFE)
    else:
        record("skip_D")

    deliver("before_target")
    arrive(2)
    if policy.execute_target(runs, observed):
        charge(1, "execute_E")
        keep("E", policy.target_forecast(observed))
    else:
        record("skip_E")
    deliver("after_target")
    return Trace(tuple(events), tuple(kept), setting.run_cap - runs, calls,
                 0 if requested else None, delivery_point,
                 requested and delivery_point in (None, "after_target"), observed.pending)


def private_case(index: int, accuracy: Q) -> tuple[int, int]:
    """Map one equally weighted synthetic index to the oracle state and potential signal."""
    state = -1 if index < 16 else 1
    signal = state if index % 16 < 16 * accuracy else -state
    return state, signal


def terminal_gain(trace: Trace, state: int) -> Q:
    values = {"C": CURRENT, "D": SAFE, "E": Q(state)}
    return sum((values[edit] for edit in trace.kept), Q(0))


def decision(trace: Trace, opportunity: int) -> tuple[str, ...]:
    return tuple(event.action for event in trace.events
                 if event.opportunity == opportunity and event.action not in ("arrive", "deliver"))


def enumerate_setting(setting: Setting) -> tuple[dict, list[dict]]:
    one_step = Policy(setting, sequential=False)
    sequential = Policy(setting, sequential=True)
    trace_rows = []
    gains = [Q(0), Q(0)]
    objectives = [Q(0), Q(0)]
    delta_counts: Counter[Q] = Counter()
    changes = [0, 0, 0]
    agree = 0
    for index in range(SEED_COUNT):
        state, signal = private_case(index, setting.accuracy)
        traces = [run_trajectory(policy, signal) for policy in (one_step, sequential)]
        outcomes = [terminal_gain(trace, state) for trace in traces]
        for i, (trace, value) in enumerate(zip(traces, outcomes, strict=True)):
            gains[i] += value
            objectives[i] += value - setting.run_price * trace.spent_runs
        delta_counts[outcomes[1] - outcomes[0]] += 1
        changed = [decision(traces[0], step) != decision(traces[1], step) for step in range(CALL_CAP)]
        changes = [count + differs for count, differs in zip(changes, changed, strict=True)]
        agree += not any(changed)
        trace_rows.append({"setting": setting.name, "seed_id": f"VSYN-{index:02}",
                           "one_step": asdict(traces[0]), "sequential": asdict(traces[1])})
    return {
        "name": setting.name,
        "accuracy": str(setting.accuracy),
        "delivery": setting.delivery,
        "verification_cost": setting.verification_cost,
        "run_cap": setting.run_cap,
        "run_price": str(setting.run_price),
        "manager_call_cap": CALL_CAP,
        "paired_seeds": SEED_COUNT,
        "mean_gain": dict(zip(("one_step", "sequential"), (str(x / SEED_COUNT) for x in gains), strict=True)),
        "mean_objective": dict(zip(("one_step", "sequential"), (str(x / SEED_COUNT) for x in objectives),
                                   strict=True)),
        "mean_paired_gain_difference": str((gains[1] - gains[0]) / SEED_COUNT),
        "paired_gain_difference_counts": {str(delta): delta_counts[delta] for delta in sorted(delta_counts)},
        "changed_decisions": dict(zip(("C", "D", "E"), changes, strict=True)),
        "all_decisions_agree": agree,
    }, trace_rows


def run_study(out: Path) -> None:
    """Run the two controls before the eight one-factor settings; keep outputs immutable."""
    out.mkdir()
    results = []
    with (out / "traces.jsonl").open("x") as traces:
        for index, setting in enumerate(SETTINGS):
            result, rows = enumerate_setting(setting)
            if index < 2 and result["all_decisions_agree"] != SEED_COUNT:
                raise ValueError(f"fixed-price reduction failed: {setting.name}")
            results.append(result)
            for row in rows:
                traces.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
    with (out / "summary.json").open("x") as summary:
        json.dump({"scope": "synthetic development", "uncertainty": "exact finite enumeration",
                   "paired_trajectories": len(SETTINGS) * SEED_COUNT, "settings": results},
                  summary, indent=2, sort_keys=True)
        summary.write("\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, help="new output directory")
    run_study(parser.parse_args().out)


if __name__ == "__main__":
    main()
