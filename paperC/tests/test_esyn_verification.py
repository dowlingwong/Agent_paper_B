"""Check the declared reduction, information boundary, and committed enumeration."""

from collections import Counter, defaultdict
from fractions import Fraction as Q
import json
from pathlib import Path

from paperc.esyn import verification as V


RECORD = Path(__file__).resolve().parents[1] / "esyn" / "verification_value_20261129"


def test_fixed_price_reduction_and_ties():
    for setting, execute_safe in zip(V.SETTINGS[:2], (True, False), strict=True):
        for sequential in (False, True):
            policy = V.Policy(setting, sequential=sequential)
            assert not policy.request(3)
            assert policy.execute_safe(3, V.Observation()) is execute_safe
            assert not policy.execute_target(2, V.Observation())


def test_request_depends_on_delivered_information_and_budget():
    by_name = {setting.name: setting for setting in V.SETTINGS}
    informative = V.Policy(by_name["informative"], sequential=True)
    delayed = V.Policy(by_name["delay-before-target"], sequential=True)
    reference = V.Policy(by_name["informative"], sequential=False)
    assert not reference.request(2)
    assert informative.request(2)
    assert not informative.request(1)
    assert delayed.request(2)
    assert not delayed.execute_safe(1, V.Observation(pending=True))
    assert not delayed.execute_target(1, V.Observation(pending=True))
    assert delayed.execute_target(1, V.Observation(1))
    assert informative.execute_safe(1, V.Observation(-1))
    assert not informative.execute_safe(1, V.Observation(1))
    assert not V.Policy(by_name["accuracy-9-16"], sequential=True).request(2)
    assert not V.Policy(by_name["cost-2"], sequential=True).request(2)
    assert not V.Policy(by_name["delay-after-target"], sequential=True).request(2)


def test_committed_trace_pairing_caps_and_exact_outcomes():
    summary = json.loads((RECORD / "summary.json").read_text())
    rows = [json.loads(line) for line in (RECORD / "traces.jsonl").read_text().splitlines()]
    assert summary["paired_trajectories"] == len(rows) == 320
    cases = defaultdict(list)
    for row in rows:
        assert set(row) == {"seed_id", "setting", "one_step", "sequential"}
        cases[row["setting"]].append(row)
    assert list(cases) == [setting.name for setting in V.SETTINGS]
    deltas = (Q(0), Q(0), Q(3, 16), Q(0), Q(1, 8), Q(0), Q(0), Q(0), Q(1, 16), Q(7, 16))
    for setting, result, expected in zip(V.SETTINGS, summary["settings"], deltas, strict=True):
        assert result["name"] == setting.name
        paired = cases[setting.name]
        assert [row["seed_id"] for row in paired] == [f"VSYN-{i:02}" for i in range(32)]
        counts = Counter()
        changes = Counter()
        for i, row in enumerate(paired):
            state = -1 if i < 16 else 1
            signal = state if i % 16 < 16 * setting.accuracy else -state
            values = []
            decisions = []
            for trace in (row["one_step"], row["sequential"]):
                assert not {"theta", "state", "potential_signal"} & trace.keys()
                assert trace["spent_runs"] <= setting.run_cap
                assert trace["spent_calls"] == 3
                assert not trace["pending"]
                assert not trace["unused_verification"]
                assert "C" in trace["kept"]
                seen = None
                runs = calls = 0
                actions = defaultdict(list)
                for event in trace["events"]:
                    action = event["action"]
                    if action == "arrive":
                        calls += 1
                    elif action == "deliver":
                        assert seen is None
                        assert trace["delivery_point"] == setting.delivery
                        assert event["opportunity"] == {"before_safe": 0, "before_target": 1}[setting.delivery]
                        seen = signal
                    else:
                        actions[event["opportunity"]].append(action)
                        if action == "request":
                            runs += setting.verification_cost
                            assert event["pending"]
                        elif action in {"assess_C", "execute_D", "execute_E"}:
                            runs += 1
                    assert event["observed_signal"] == seen
                    assert event["spent_runs"] == runs <= setting.run_cap
                    assert event["spent_calls"] == calls <= 3
                assert runs == trace["spent_runs"]
                assert set(trace["kept"]) <= {"C", "D", "E"}
                values.append(Q(1, 4) + Q("D" in trace["kept"], 8) + state * ("E" in trace["kept"]))
                decisions.append(actions)
            counts[str(values[1] - values[0])] += 1
            for step, edit in enumerate(("C", "D", "E")):
                changes[edit] += decisions[0][step] != decisions[1][step]
        assert dict(counts) == result["paired_gain_difference_counts"]
        assert dict(changes) == result["changed_decisions"]
        assert sum(Q(delta) * count for delta, count in counts.items()) / 32 == expected
        assert Q(result["mean_paired_gain_difference"]) == expected
