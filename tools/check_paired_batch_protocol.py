"""Offline protocol examples. Run with python3 tools/check_paired_batch_protocol.py.

No scheduler client, actual manifest, clock, evidence reader or write path. One poll
represents 60 simulated seconds. Resource units and child receipts are fictional.
This cannot qualify a live adapter or demonstrate service isolation.
"""
from dataclasses import dataclass, field
import unittest


class Stop(Exception):
    pass


# Batch limit and ordered children of one synthetic root.
CASES = {
    "B-T0": (8, ("prior", "aligned", "donor", "audit")),
    "B-T1": (4, ("default", "rule", "tabular", "kev", "audit")),
    "C-Q2": (4, ("reference", "keep1", "discard1", "keep2", "discard2", "audit")),
    "C-Q1": (4, ("one_step", "sequential", "audit")),
}


@dataclass
class Fixture:
    stage: str
    roster: tuple
    lanes: int = 2
    retry: bool = False
    cap: int = 1000
    free_gib: int = 1000
    isolated: bool = True
    live: dict = field(default_factory=dict, init=False)
    first: dict = field(default_factory=dict, init=False)
    receipts: dict = field(default_factory=dict, init=False)
    done: dict = field(default_factory=dict, init=False)
    batches: list = field(default_factory=list, init=False)
    halted: bool = field(default=False, init=False)

    def __post_init__(self):
        if self.stage not in CASES or self.lanes not in (1, 2) or not self.isolated:
            raise Stop("scope or isolation")
        if not self.roster or len(set(self.roster)) != len(self.roster):
            raise Stop("invalid roster")
        self.size, self.children = CASES[self.stage]

    def require(self, ok, reason):
        if not ok:
            self.halted = True
            raise Stop(reason)

    def poll(self, events=(), healthy=True):
        self.require(not self.halted and healthy, "stop or ambiguous service state")
        # Process all known terminal events before issuing any new intent.
        for key, status, children, checks in events:
            if key in self.receipts:
                self.require(self.receipts[key] == (status, children, checks), "conflict")
                continue
            root, attempt = key
            self.require(self.live.get(root) == attempt and checks, "identity or integrity")
            expected = self.children
            if status == "empty" and self.stage == "C-Q2":
                expected = ("reference",)
            elif status == "infra":
                self.require(self.retry and attempt == 1, "retry forbidden")
                expected = ()
            else:
                self.require(status in {"complete", "scientific_failure"}, "ineligible")
            self.require(children == expected, "missing or reordered child")
            self.receipts[key] = (status, children, checks)
            del self.live[root]
            if attempt == 1:
                self.first[root] = status
            if status != "infra":
                self.done[root] = status

        for a, b in zip(self.roster, self.roster[1:]):
            self.require(not (self.first.get(a) == self.first.get(b) == "infra"), "streak")

        def batch():
            i = len(self.batches) * self.size
            return self.roster[i:i + self.size]

        current = batch()
        if current and all(r in self.done for r in current):
            self.require(not self.live, "unreconciled jobs")
            self.batches.append(current)
            current = batch()

        submitted = []
        for root in current:
            if len(self.live) == self.lanes:
                break
            if root in self.done or root in self.live:
                continue
            attempt = 2 if root in self.first else 1
            if attempt == 2 and any(
                r not in self.first for r in self.roster[:self.roster.index(root)]
            ):
                break
            # One cost unit and 1 GiB per attempt. Retain all completed charges.
            reserved = len(self.live) + 1
            self.require(len(self.receipts) + reserved <= self.cap, "budget")
            self.require(self.free_gib >= 5 + reserved, "disk")
            self.live[root] = attempt
            submitted.append((root, attempt))
        return submitted

    def event(self, root, status="complete"):
        c = {"empty": ("reference",), "infra": ()}.get(status, self.children)
        return (root, self.live[root]), status, c, True


class ProtocolTest(unittest.TestCase):
    def test_orders_and_tail(self):
        for stage, n, sizes in [
            ("B-T0", 18, [8, 8, 2]), ("B-T1", 12, [4, 4, 4]),
            ("C-Q2", 96, [4]*24), ("C-Q2", 192, [4]*48),
            ("C-Q1", 9, [4, 4, 1]),
        ]:
            for lanes in (1, 2):
                q = Fixture(stage, tuple(range(n)), lanes=lanes)
                submitted = q.poll()
                while q.live:
                    self.assertLessEqual(len(q.live), lanes)
                    self.assertEqual(len({r // q.size for r in q.live}), 1)
                    self.assertFalse(q.poll())  # no event, no duplicate launch
                    submitted += q.poll([q.event(max(q.live))])
                self.assertEqual([len(x) for x in q.batches], sizes)
                self.assertEqual(submitted, [(r, 1) for r in range(n)])
                self.assertEqual(len(q.receipts), n)

    def test_outcomes_and_replay(self):
        q = Fixture("C-Q2", (0, 1, 2))
        q.poll()
        e = q.event(1, "empty")
        self.assertEqual(q.poll([e]), [(2, 1)])
        self.assertFalse(q.poll([e]))
        q.poll([q.event(0, "scientific_failure"), q.event(2)])
        self.assertEqual(q.batches, [(0, 1, 2)])
        self.assertEqual(len(q.receipts), 3)
        with self.assertRaises(Stop):
            q.poll([(e[0], "complete", q.children, True)])

    def test_retry_and_streak(self):
        q = Fixture("B-T0", (0, 1, 2), retry=True)
        q.poll()
        self.assertEqual(q.poll([q.event(1, "infra")]), [])
        self.assertEqual(q.poll([q.event(0)]), [(1, 2), (2, 1)])
        with self.assertRaises(Stop):
            q.poll([q.event(1, "infra")])
        q = Fixture("C-Q2", tuple(range(5)), retry=True)
        q.poll()
        q.poll([q.event(0), q.event(1)])
        q.poll([q.event(2), q.event(3, "infra")])
        self.assertEqual(q.poll([q.event(3)]), [(4, 1)])
        with self.assertRaisesRegex(Stop, "streak"):
            q.poll([q.event(4, "infra")])

    def test_protected_and_unhealthy(self):
        for stage in ("release", "gate", "C1", "blind-score", "D.3c-smoke", "analysis"):
            with self.assertRaises(Stop):
                Fixture(stage, (1,))
        for kwargs in ({"lanes": 3}, {"isolated": False}, {"cap": 1}, {"free_gib": 6}):
            with self.assertRaises(Stop):
                Fixture("B-T0", (1, 2), **kwargs).poll()
        with self.assertRaises(Stop):
            Fixture("B-T0", (1, 1))
        q = Fixture("B-T0", (1, 2))
        q.poll()
        with self.assertRaises(Stop):
            q.poll(healthy=False)
        with self.assertRaises(Stop):
            q.poll()

    def test_exception_before_refill(self):
        for status in ("operator_error", "unknown", "refused", "infra", "empty"):
            q = Fixture("B-T0", (1, 2, 3))
            q.poll()
            with self.assertRaises(Stop):
                q.poll([q.event(1), q.event(2, status)])
            self.assertNotIn(3, q.live)
        for event in [((1, 1), "complete", (), True),
                      ((2, 1), "complete", CASES["B-T0"][1], False),
                      ((1, 2), "complete", CASES["B-T0"][1], True)]:
            q = Fixture("B-T0", (1, 2))
            q.poll()
            with self.assertRaises(Stop):
                q.poll([event])


if __name__ == "__main__":
    unittest.main(verbosity=2)
