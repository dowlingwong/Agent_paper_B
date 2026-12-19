"""Prospective Ada binding and CPU replay. No device or retry authority."""
from dataclasses import dataclass
import re

import numpy as np

from r1.c3 import d3c_outcome as c7
from r1.c3.d3c_launch_binding import D3CLeaseLaunchBinding

# G.1b seven/runs.jsonl 1f56c068… (seconds, maxima over the entire census).
SLOWEST = dict(zip(("mlab_cifar10", "mlgym_fmnist", "mlgym_breakout_minatar"),
                   (6.470, 13.223, 51.754)))


def require(ok):
    if not ok:
        raise ValueError("unresolved Ada residency or placement")


class AdaLease(D3CLeaseLaunchBinding):
    """One physical device. The device broker must independently arm expiry."""
    def __init__(self, *, index, uuid, broker, **kw):
        require(type(index) is int and index in (6, 7) and
                re.fullmatch(r"GPU-[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}", uuid))
        key = f"ucrtasl:{index}:{uuid}"
        self.HOSTS = (key,)

        def acquire():
            require(broker.acquire_if_armed(key, self.unit_id, self.budget.state["active"]["started_at"], 8440.21, 60) is True)

        super().__init__(acquire={key: acquire},
                         release_primary={key: lambda: broker.close_primary(key, self.unit_id)},
                         release_fallback={key: lambda: broker.close_fallback(key, self.unit_id)},
                         **kw)


    def _abort_acquisition(self, acquired, reason):
        # A lost broker reply cannot establish absence of the one lease.
        return super()._abort_acquisition(list(self.HOSTS), reason)

    def acquire_and_admit(self, *, projected_gpu_h, evidence=None):
        require(0 < projected_gpu_h <= 8380 / 3600)
        return super().acquire_and_admit(projected_gpu_h=projected_gpu_h, evidence=evidence)


@dataclass(frozen=True)
class Window:
    # Produced by the attested collector. No foreign identities cross its boundary.
    start_ns: int
    end_ns: int
    run: str
    phase: str
    owned: tuple  # (role, approved process identity, context, MiB, active)
    foreign_count: int
    verified: bool


def replay(key, windows, *, authorized, worker_ids, audit_ids):
    """Replay contiguous collector intervals against independently sealed run IDs."""
    node, seed, arm = key
    require(node in SLOWEST and arm in c7.ARMS and type(seed) is int)
    require(type(windows) in (tuple, list) and type(authorized) in (set, frozenset))
    require(1 <= len(worker_ids) <= 20 and len(audit_ids) in (10, 20))
    ids = list(worker_ids) + list(audit_ids)
    require(len(set(ids)) == len(ids) and all(type(i) is str and i for i in ids))
    raw, observed = [], []
    clean = sole = True
    prev = None
    for w in windows:
        require(type(w) is Window and w.verified is True and
                type(w.foreign_count) is int and w.foreign_count >= 0 and
                type(w.start_ns) is type(w.end_ns) is int and 0 <= w.start_ns < w.end_ns and
                (prev is None or prev.end_ns == w.start_ns))
        require(w.phase in ("admission", "worker", "audit", "proposer", "forecast", "end"))
        require((w.phase == "admission") == (prev is None) and
                (prev is None or prev.phase != "end"))
        require(type(w.owned) is tuple and type(w.run) is str)
        roles = set()
        for role, identity, ctx, mib, active in w.owned:
            require(role not in roles and type(identity) is str and identity and
                    type(ctx) is str and ctx and (role, identity, ctx) in authorized and
                    type(mib) is int and mib > 0 and type(active) is bool)
            roles.add(role)
            require(active == (role == w.phase or (role == "A5" and w.phase == "forecast")))
            if role == "A5":
                require(arm == "A5" and mib <= 9360)
        if w.phase in ("worker", "audit"):
            require(roles == ({w.phase, "A5"} if arm == "A5" else {w.phase}))
            require(w.run in (worker_ids if w.phase == "worker" else audit_ids))
            if prev.run != w.run:
                observed.append(w.run)
        else:
            require(w.run == "")
            if w.phase in ("admission", "end"):
                require(not roles and not w.foreign_count)
            else:
                expected = {"A5"} if w.phase == "forecast" else {"proposer"}
                if arm == "A5":
                    expected.add("A5")
                require(roles == expected)
        clean &= w.foreign_count == 0
        alone = len(roles) <= 1 and not w.foreign_count
        sole &= alone
        raw.append((w, clean, alone))
        prev = w
    require(prev is not None and prev.phase == "end" and observed == ids)
    return dict(key=key, card_to_itself=clean, sole=sole, history=raw)


def classify_run(key, receipt, run, phase, **event):
    """Classify at the last interval of this run, excluding later interference."""
    flags = replay(key, **receipt)
    require(phase in ("baseline", "proposal", "audit"))
    expected = "audit" if phase == "audit" else "worker"
    require((phase == "baseline") == (run == receipt["worker_ids"][0]))
    history = [clean for window, clean, _ in flags["history"]
               if window.run == run and window.phase == expected]
    require(history)
    return resource_event(key[0], phase, history[-1], **event)


def resource_event(node, phase, through_event, *, timeout=False, oom=False):
    """Use cumulative verified ownership, never sole residency, at the event."""
    require(node in SLOWEST and type(through_event) is bool and
            type(timeout) is type(oom) is bool)
    if phase not in ("proposal", "audit"):
        return "STOP"
    if not through_event:
        return "8.4_reconcile" if timeout or oom else None
    if timeout or oom:
        return "charge_proposal" if phase == "proposal" else "STOP"
    return 3 * SLOWEST[node] if phase == "proposal" else None


def analyse(table, receipts, *, sigma_source):
    full = c7.analyse(table, bootstrap_seed=20261211, sigma_source=sigma_source)
    gains = {(r["node"], r["instance_seed"], r["arm"]):
             float(r["y_raw"]) / float(table["sigma_node"]["values"][r["node"]])
             for r in table["rows"]}
    require(set(gains) == set(receipts) and len(gains) == 144)
    flags = {k: replay(k, **v) for k, v in receipts.items()}
    for row in table["rows"]:
        receipt = receipts[row["node"], row["instance_seed"], row["arm"]]
        require(len(receipt["worker_ids"]) == row["worker_runs"])
        same = row["start_config_hash"] == row["final_config_hash"]
        require(len(receipt["audit_ids"]) == (10 if same else 20))
    rows, counts = [], {}
    for node in c7.NODES:
        seeds = sorted({s for n, s, a in gains if n == node})
        require(len(seeds) == 12)
        counts[node] = {}
        for arm in c7.ARMS:
            records = [flags[node, s, arm] for s in seeds]
            counts[node][arm] = dict(total=12, shared=sum(not r["card_to_itself"] for r in records),
                                     sole=sum(r["sole"] for r in records))
        for a, b in c7.CONTRASTS:
            name = f"{a}-{b}"
            excluded = {s: [arm for arm in (a, b) if not flags[node, s, arm]["card_to_itself"]]
                        for s in seeds}
            kept = [s for s in seeds if not excluded[s]]
            n = len(kept)
            diffs = np.array([gains[node, s, a] - gains[node, s, b] for s in kept])
            estimate = float(diffs.mean()) if n else None
            ci = None
            status = "too_few_pairs" if n else "no_pairs"
            if n == 12:
                ref = full["per_node"][node]["contrasts"][name]
                estimate, ci, status = ref["estimate"], ref["ci95_bootstrap"], "full"
            elif n >= 6:
                rng = np.random.Generator(np.random.PCG64(20261211))
                means = diffs[rng.integers(0, n, size=(10000, n))].mean(axis=1)
                ci = np.quantile(means, [.025, .975], method="linear").tolist()
                status = "reduced"
            rows.append(dict(node=node, contrast=name, n_total=12, n=n, n_excluded=12-n,
                             estimate=estimate, ci95_bootstrap=ci, status=status,
                             retained=kept, foreign_by_seed={s: v for s, v in excluded.items() if v}))
    return dict(full=full, sensitivity=rows, counts=counts)
