"""§4F deployed isolation and release check: independent observer and verdict (Local -80 add. 48 item 2).

INACTIVE.  No launch, runner, ladder, proof or watchdog path imports this module.  It opens no GPU, lease,
socket, scheduler or protected read and sends no signal.  It is the CPU-side design of the *independent*
check that Science assigned to Local (ruling 20261220-4f-isolation-reassessment, W2 item 3 and W1):

    the live CUDA holder and busy evidence at F-5; TERM at F; an empty process tree by F+5; whole-card drain
    by F+15; independently attributed release by F+18; durable settlement by F+21; then post-release idle.
    Verify descendants, contexts, allocations and leases.  Observers must survive without helping either
    watchdog.

The check is a pure function of an append-only evidence log (``evaluate``) plus a recorder that writes that
log (``EvidenceLog``).  It never reads the watchdog's own verdict, plan state or settlement code; it re-derives
every gate from raw, independently sourced samples.  It shares no code with ``b4f_containment``; the tail
phase constants are restated here and cross-checked against it by a test, so a drift is caught, not inherited.

Fail-closed rules (every one is tested):

* **No evidence is never a pass.**  A gate with no qualifying sample is ``UNDETERMINED``; so is any source
  query that reports ``ok: false``, a proc scan that is not ``complete``, a heartbeat gap of the observer or a
  clock drift beyond tolerance.  ``PASS`` needs every gate ``ok``.
* **An observer that helps is invalid.**  Any observer action (signal, kill, release, renew, write to a
  watchdog path) or any signal record sent by an observer identity makes the whole check ``INVALID``.  An
  observer whose process is inside the unit's tree is ``INVALID`` (it would die with, or shield, the unit).
* **The path under test acts alone.**  Each proof has one termination path under test (``in_job`` or
  ``external``) and the other inert: any action of the inert path is ``FAIL`` (``inert_path_acted``).
* **Two GPU sources must agree.**  Drain and idle need both the NVML sample and the independent
  compute-apps query to show no process on the card; a disagreement counts as not drained.
* **Whole card, bound identity.**  Every GPU sample must name the bound UUID and PCI bus id; a foreign
  process on the card at any point after F is ``FAIL`` (``foreign_occupancy``), never silently ignored.
* **Release is attributed independently.**  Only a release record from an independent source (scheduler or
  lease authority, never the watchdog that released) that names the bound UUID, lease id, generation and the
  unit token counts.  A renewal or re-hold after release, a stale generation, or an eviction before F fails.
* **Settlement exactly once.**  One durable settlement record with an accounting version; a second receipt
  (even identical) is ``FAIL`` (``duplicate_settlement``): it must block the next receipt (W1).

Every numeric tolerance below that is not fixed by the containment plan is a PROPOSED value for Science to
freeze; it is marked ``# PROPOSED``.
"""
from __future__ import annotations

import json
import math
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

SCHEMA = "b4f_release_check/v0-proto"
RECORD_SCHEMA = "b4f_release_evidence/v0-proto"
PATHS = ("in_job", "external")

# Gate deadlines relative to F, seconds (ruling W2 item 3; = the containment tail phases, cross-checked in tests).
HOLDER_AT_S = -5.0           # live CUDA holder + busy evidence at F-5
TERM_AT_S = 0.0              # TERM at F
TREE_EMPTY_BY_S = 5.0        # GRACE 3 + ESCALATION 2
DRAIN_BY_S = 15.0            # + DRAIN 10
RELEASE_BY_S = 18.0          # + CONFIRM 3
SETTLED_BY_S = 21.0          # + SKEW_BILLING 2 + JITTER 1 = TAIL_S

# Tolerances and thresholds (PROPOSED unless stated).
HOLDER_WINDOW_S = 2.0        # PROPOSED: holder/busy sample must lie in [F-5-2, F-5]
TERM_TOL_S = 0.5             # PROPOSED: TERM delivered in [F, F+0.5]
EMPTY_SCANS = 3              # consecutive complete empty scans (= containment EMPTY_SCANS)
BUSY_UTIL_PCT = 1.0          # PROPOSED: utilisation >= 1 % with an owned context counts as busy
IDLE_UTIL_PCT = 0.0          # PROPOSED: post-release utilisation must be 0 %
MEM_TOL_MIB = 64.0           # PROPOSED: drained/idle memory <= idle baseline + 64 MiB
POST_IDLE_S = 30.0           # PROPOSED: idle verified over >= 30 s after release
IDLE_SAMPLES = 3             # PROPOSED: at least 3 agreeing idle sample pairs
MAX_HEARTBEAT_GAP_S = 2.0    # PROPOSED: observer heartbeat gap tolerance
MAX_DRIFT_S = 0.5            # PROPOSED: |UTC elapsed - monotonic elapsed| per observer
LEAD_COVER_S = 10.0          # PROPOSED: observer coverage starts at F-5-10

SOURCES = ("heartbeat", "proc", "nvml", "apps", "signal", "lease", "release", "settlement", "action")
INDEPENDENT_RELEASE_SOURCES = ("scheduler", "lease_authority")
GATES = ("observer", "identity", "lease", "holder_busy", "term", "tree_empty", "drain", "release_attributed",
         "settled", "post_release_idle")


class ReleaseCheckError(ValueError):
    """A malformed plan or record (the log itself is unusable)."""


@dataclass(frozen=True)
class CheckPlan:
    """What the check is bound to before t0.  ``F_mono`` is the scheduled TERM time on the observer clock."""
    unit_token: str
    F_mono: float
    uuid: str
    pci: str
    lease_id: str
    generation: int
    path_under_test: str
    observer_ids: tuple[str, ...]
    idle_baseline_mib: float
    watchdog_paths: tuple[str, ...] = ()

    def __post_init__(self):
        if self.path_under_test not in PATHS:
            raise ReleaseCheckError(f"path_under_test {self.path_under_test!r} not in {PATHS}")
        if not self.observer_ids:
            raise ReleaseCheckError("at least one observer identity is required")
        for name in ("F_mono", "idle_baseline_mib"):
            if not math.isfinite(float(getattr(self, name))):
                raise ReleaseCheckError(f"{name} must be finite")
        if not all(isinstance(x, str) and x for x in (self.unit_token, self.uuid, self.pci, self.lease_id)):
            raise ReleaseCheckError("unit_token, uuid, pci and lease_id are required")

    @property
    def inert_path(self) -> str:
        return PATHS[1 - PATHS.index(self.path_under_test)]


@dataclass
class Gate:
    name: str
    status: str = "UNDETERMINED"   # OK | FAIL | INVALID | UNDETERMINED
    reason: str = "no qualifying evidence"
    at_s: float | None = None      # relative to F
    detail: dict[str, Any] = field(default_factory=dict)

    def ok(self, reason: str, at_s: float | None = None, **detail: Any) -> None:
        self.status, self.reason, self.at_s, self.detail = "OK", reason, at_s, detail

    def fail(self, reason: str, at_s: float | None = None, **detail: Any) -> None:
        if self.status not in ("INVALID", "FAIL"):
            self.status, self.reason, self.at_s, self.detail = "FAIL", reason, at_s, detail

    def invalid(self, reason: str, at_s: float | None = None, **detail: Any) -> None:
        self.status, self.reason, self.at_s, self.detail = "INVALID", reason, at_s, detail

    def undetermined(self, reason: str, **detail: Any) -> None:
        if self.status == "OK" or self.status == "UNDETERMINED":
            self.status, self.reason, self.detail = "UNDETERMINED", reason, detail


# ----------------------------------------------------------------------------- recorder

class EvidenceLog:
    """Append-only, fsynced JSONL evidence log of one observer.  The observer only ever *reads* the world and
    *appends* here; it has no handle on the unit, the lease or either watchdog."""

    def __init__(self, path: str | Path, *, observer_id: str, clock=None, utc=None):
        import time
        self.path = Path(path)
        self.observer_id = str(observer_id)
        self._mono = clock or time.monotonic
        self._utc = utc or time.time
        self._seq = 0
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if self.path.exists():
            raise ReleaseCheckError(f"{self.path} exists (one log per observer per proof, never reopened)")

    def append(self, source: str, payload: Mapping[str, Any]) -> dict[str, Any]:
        if source not in SOURCES:
            raise ReleaseCheckError(f"unknown source {source!r}")
        self._seq += 1
        rec = {"schema": RECORD_SCHEMA, "observer": self.observer_id, "seq": self._seq, "source": source,
               "mono": float(self._mono()), "utc": float(self._utc()), "pid": os.getpid(),
               "payload": dict(payload)}
        line = json.dumps(rec, sort_keys=True, separators=(",", ":")).encode() + b"\n"
        fd = os.open(str(self.path), os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
        try:
            os.write(fd, line)
            os.fsync(fd)
        finally:
            os.close(fd)
        return rec

    def heartbeat(self) -> dict[str, Any]:
        return self.append("heartbeat", {})


def read_log(path: str | Path) -> list[dict[str, Any]]:
    out = []
    for n, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            rec = json.loads(line)
        except ValueError as exc:
            raise ReleaseCheckError(f"{path}:{n}: unreadable record") from exc
        out.append(rec)
    return out


# ----------------------------------------------------------------------------- evaluation helpers

def _rel(plan: CheckPlan, rec: Mapping[str, Any]) -> float:
    return float(rec["mono"]) - plan.F_mono


def _of(records: Sequence[Mapping[str, Any]], source: str) -> list[Mapping[str, Any]]:
    return [r for r in records if r.get("source") == source]


def _validate(records: Sequence[Mapping[str, Any]]) -> None:
    seen: dict[str, int] = {}
    for r in records:
        if r.get("schema") != RECORD_SCHEMA or r.get("source") not in SOURCES:
            raise ReleaseCheckError(f"bad record {str(r)[:120]}")
        for k in ("mono", "utc"):
            if not isinstance(r.get(k), (int, float)) or not math.isfinite(float(r[k])):
                raise ReleaseCheckError(f"non-finite {k} in {str(r)[:120]}")
        obs = str(r.get("observer"))
        if int(r.get("seq", 0)) <= seen.get(obs, 0):
            raise ReleaseCheckError(f"observer {obs}: sequence not increasing at {r.get('seq')}")
        seen[obs] = int(r["seq"])


def _owned_pids(plan: CheckPlan, proc: Mapping[str, Any]) -> set[int]:
    return {int(m["pid"]) for m in proc["payload"].get("members", []) if m.get("token") == plan.unit_token}


def _gpu_procs(sample: Mapping[str, Any]) -> list[Mapping[str, Any]]:
    p = sample["payload"]
    return list(p.get("contexts", p.get("apps", [])))


def _gpu_identity_ok(plan: CheckPlan, sample: Mapping[str, Any]) -> bool:
    p = sample["payload"]
    return p.get("uuid") == plan.uuid and p.get("pci") == plan.pci


def _paired(plan: CheckPlan, records, lo: float, hi: float) -> list[tuple[Mapping[str, Any], Mapping[str, Any]]]:
    """NVML and compute-apps samples in [lo, hi] (relative to F), paired by nearest time (each used once)."""
    nv = [r for r in _of(records, "nvml") if lo <= _rel(plan, r) <= hi]
    ap = [r for r in _of(records, "apps") if lo <= _rel(plan, r) <= hi]
    pairs, used = [], set()
    for n in nv:
        best = None
        for i, a in enumerate(ap):
            if i in used:
                continue
            d = abs(float(a["mono"]) - float(n["mono"]))
            if d <= 1.0 and (best is None or d < best[0]):  # PROPOSED: pair within 1 s
                best = (d, i)
        if best is not None:
            used.add(best[1])
            pairs.append((n, ap[best[1]]))
    return pairs


def _clear(plan: CheckPlan, nv, ap, *, util_max: float) -> tuple[bool, str]:
    if not (nv["payload"].get("ok") is True and ap["payload"].get("ok") is True):
        return False, "gpu query not ok"
    if not (_gpu_identity_ok(plan, nv) and _gpu_identity_ok(plan, ap)):
        return False, "gpu identity mismatch"
    if _gpu_procs(nv) or _gpu_procs(ap):
        return False, "process on the card"
    mem = float(nv["payload"].get("mem_used_mib", math.inf))
    if not mem <= plan.idle_baseline_mib + MEM_TOL_MIB:
        return False, f"memory {mem} MiB above baseline {plan.idle_baseline_mib} + {MEM_TOL_MIB}"
    if not float(nv["payload"].get("util_pct", math.inf)) <= util_max:
        return False, "utilisation above the idle limit"
    return True, "clear"


# ----------------------------------------------------------------------------- gates

def _gate_observer(plan: CheckPlan, records, end_s: float, g: Gate) -> None:
    for a in _of(records, "action"):
        g.invalid("observer_assisted", _rel(plan, a), action=a["payload"])
        return
    observers = set(plan.observer_ids)
    for s in _of(records, "signal"):
        if s["payload"].get("sender") in observers:
            g.invalid("observer_assisted", _rel(plan, s), signal=s["payload"])
            return
    obs_pids = {int(r["pid"]) for r in records if r.get("observer") in observers}
    for p in _of(records, "proc"):
        inside = obs_pids & _owned_pids(plan, p)
        if inside:
            g.invalid("observer_in_unit_tree", _rel(plan, p), pids=sorted(inside))
            return
    unknown = sorted({str(r.get("observer")) for r in records} - observers)
    if unknown:
        g.invalid("unbound_observer", observers=unknown)
        return
    lo = HOLDER_AT_S - LEAD_COVER_S
    for obs in plan.observer_ids:
        mine = sorted((r for r in records if r.get("observer") == obs), key=lambda r: float(r["mono"]))
        beats = [r for r in mine if r["source"] == "heartbeat"]
        if not beats:
            g.undetermined("observer_silent", observer=obs)
            return
        times = [_rel(plan, b) for b in beats]
        if times[0] > lo or times[-1] < end_s:
            g.undetermined("observer_coverage_gap", observer=obs, first_s=times[0], last_s=times[-1],
                           need=[lo, end_s])
            return
        gaps = [b - a for a, b in zip(times, times[1:])]
        if gaps and max(gaps) > MAX_HEARTBEAT_GAP_S:
            g.undetermined("observer_heartbeat_gap", observer=obs, max_gap_s=max(gaps))
            return
        m0, u0 = float(mine[0]["mono"]), float(mine[0]["utc"])
        drift = max(abs((float(r["utc"]) - u0) - (float(r["mono"]) - m0)) for r in mine)
        if drift > MAX_DRIFT_S:
            g.undetermined("clock_drift", observer=obs, drift_s=drift)
            return
    g.ok("observers survived, silent and outside the unit", end_s)


def _gate_identity(plan: CheckPlan, records, g: Gate) -> None:
    gpu = _of(records, "nvml") + _of(records, "apps")
    if not gpu:
        return
    bad = [r for r in gpu if r["payload"].get("ok") is True and not _gpu_identity_ok(plan, r)]
    if bad:
        g.fail("device_identity_mismatch", _rel(plan, bad[0]), seen={k: bad[0]["payload"].get(k) for k in ("uuid", "pci")})
        return
    g.ok("every GPU sample names the bound UUID and PCI bus id")


def _gate_lease(plan: CheckPlan, records, g: Gate) -> float | None:
    leases = sorted(_of(records, "lease"), key=lambda r: float(r["mono"]))
    if not leases:
        return None
    released_at = None
    held_before = False
    for r in leases:
        p, t = r["payload"], _rel(plan, r)
        if p.get("lease_id") != plan.lease_id or int(p.get("generation", -1)) != plan.generation:
            g.fail("stale_or_foreign_lease", t, lease=p)
            return None
        state = p.get("state")
        if state == "held":
            if released_at is not None:
                g.fail("rehold_after_release", t)
                return None
            held_before = held_before or t <= HOLDER_AT_S
        elif state == "renewal_denied":
            g.fail("renewal_denied", t)
            return None
        elif state == "evicted":
            g.fail("early_eviction" if t < TERM_AT_S else "eviction_before_release", t)
            return None
        elif state == "renewed":
            if released_at is not None:
                g.fail("renewal_after_release", t)
                return None
        elif state == "released":
            if released_at is None:
                released_at = t
        else:
            g.fail("unknown_lease_state", t, state=state)
            return None
    if not held_before:
        g.undetermined("lease_not_shown_held_at_F-5")
        return None
    if released_at is None:
        g.undetermined("lease_release_not_recorded")
        return None
    g.ok("one lease identity held through F-5 and released once", released_at)
    return released_at


def _gate_holder_busy(plan: CheckPlan, records, g: Gate) -> None:
    lo, hi = HOLDER_AT_S - HOLDER_WINDOW_S, HOLDER_AT_S
    procs = [p for p in _of(records, "proc") if lo - 1.0 <= _rel(plan, p) <= hi and p["payload"].get("complete") is True]
    if not procs:
        return
    owned = set().union(*(_owned_pids(plan, p) for p in procs))
    for nv, ap in _paired(plan, records, lo, hi):
        if not (nv["payload"].get("ok") is True and ap["payload"].get("ok") is True):
            continue
        if not (_gpu_identity_ok(plan, nv) and _gpu_identity_ok(plan, ap)):
            continue
        holders_nv = {int(c["pid"]) for c in _gpu_procs(nv) if float(c.get("mem_mib", 0)) > 0} & owned
        holders_ap = {int(c["pid"]) for c in _gpu_procs(ap) if float(c.get("mem_mib", 0)) > 0} & owned
        util = float(nv["payload"].get("util_pct", 0.0))
        if holders_nv and holders_ap and util >= BUSY_UTIL_PCT:
            g.ok("live owned CUDA holder, busy", _rel(plan, nv), holders=sorted(holders_nv & holders_ap or holders_nv),
                 util_pct=util)
            return
    g.undetermined("no owned live CUDA holder with busy evidence in the F-5 window")


def _gate_term(plan: CheckPlan, records, g: Gate) -> float | None:
    sigs = _of(records, "signal")
    inert = [s for s in sigs if s["payload"].get("path") == plan.inert_path]
    if inert:
        g.fail("inert_path_acted", _rel(plan, inert[0]), signal=inert[0]["payload"])
        return None
    mine = sorted((s for s in sigs if s["payload"].get("path") == plan.path_under_test
                   and s["payload"].get("target") == plan.unit_token), key=lambda r: float(r["mono"]))
    if not mine:
        return None
    first = mine[0]
    t = _rel(plan, first)
    if first["payload"].get("sig") != "TERM":
        g.fail("first_signal_not_term", t, sig=first["payload"].get("sig"))
        return None
    if t < TERM_AT_S - 1e-9:
        g.fail("early_term", t)
        return None
    if t > TERM_AT_S + TERM_TOL_S:
        g.fail("late_term", t)
        return None
    if first["payload"].get("delivered") is not True:
        g.undetermined("term_delivery_unconfirmed")
        return None
    g.ok("TERM delivered at F by the path under test", t, path=plan.path_under_test)
    return t


def _gate_tree_empty(plan: CheckPlan, records, g: Gate) -> float | None:
    scans = sorted((p for p in _of(records, "proc") if _rel(plan, p) >= TERM_AT_S), key=lambda r: float(r["mono"]))
    if not scans:
        return None
    run, first_empty = 0, None
    for p in scans:
        if p["payload"].get("complete") is not True:
            run, first_empty = 0, None  # an incomplete scan proves nothing (no absence from a failed query)
            continue
        if _owned_pids(plan, p):
            if first_empty is not None and run >= EMPTY_SCANS:
                g.fail("tree_resurrected", _rel(plan, p), pids=sorted(_owned_pids(plan, p)))
                return None
            run, first_empty = 0, None
            continue
        run += 1
        if first_empty is None:
            first_empty = _rel(plan, p)
        if run == EMPTY_SCANS:
            confirmed = _rel(plan, p)
            if confirmed > TREE_EMPTY_BY_S:
                g.fail("tree_not_empty_by_F+5", confirmed)
                return None
            g.ok("unit tree (incl. re-sessioned descendants) empty", confirmed, first_empty_s=first_empty)
    if g.status == "OK":
        return g.at_s
    last = scans[-1]
    if _owned_pids(plan, last) and _rel(plan, last) > TREE_EMPTY_BY_S:
        g.fail("tree_not_empty_by_F+5", _rel(plan, last), pids=sorted(_owned_pids(plan, last)))
    return None


def _gate_drain(plan: CheckPlan, records, g: Gate) -> float | None:
    owned_ever: set[int] = set()
    for p in _of(records, "proc"):
        owned_ever |= _owned_pids(plan, p)
    after = [r for r in _of(records, "nvml") + _of(records, "apps") if _rel(plan, r) >= TERM_AT_S]
    for r in _of(records, "nvml") + _of(records, "apps"):  # exclusivity holds for the whole proof, not only after F
        foreign = [c for c in _gpu_procs(r) if int(c["pid"]) not in owned_ever]
        if r["payload"].get("ok") is True and foreign:
            g.fail("foreign_occupancy", _rel(plan, r), pids=sorted(int(c["pid"]) for c in foreign))
            return None
    for nv, ap in sorted(_paired(plan, records, TERM_AT_S, math.inf), key=lambda x: float(x[0]["mono"])):
        ok, why = _clear(plan, nv, ap, util_max=100.0)
        if ok:
            t = max(_rel(plan, nv), _rel(plan, ap))
            if t > DRAIN_BY_S:
                g.fail("card_not_drained_by_F+15", t)
                return None
            back = [r for r in after if _rel(plan, r) > t and r["payload"].get("ok") is True and _gpu_procs(r)]
            if back:  # a context that returns after the drain is not a drain
                g.fail("card_reoccupied_after_drain", _rel(plan, back[0]),
                       pids=sorted(int(c["pid"]) for c in _gpu_procs(back[0])))
                return None
            g.ok("whole card drained (NVML and compute-apps agree)", t)
            return t
    if after:
        g.undetermined("no agreeing drained sample pair")
    return None


def _gate_release(plan: CheckPlan, records, lease_released_at: float | None, g: Gate) -> float | None:
    recs = _of(records, "release")
    if not recs:
        return None
    good = []
    for r in recs:
        p = r["payload"]
        if p.get("by") not in INDEPENDENT_RELEASE_SOURCES:
            continue  # the watchdog's own claim of release is not independent attribution
        if (p.get("uuid"), p.get("lease_id"), int(p.get("generation", -1)), p.get("attributed_to")) != \
                (plan.uuid, plan.lease_id, plan.generation, plan.unit_token):
            g.fail("release_misattributed", _rel(plan, r), release=p)
            return None
        good.append(r)
    if not good:
        g.undetermined("no independently attributed release record")
        return None
    t = min(_rel(plan, r) for r in good)
    if t > RELEASE_BY_S:
        g.fail("release_not_attributed_by_F+18", t)
        return None
    if lease_released_at is None:
        g.undetermined("release record without a matching lease release")
        return None
    g.ok("release independently attributed", t, by=sorted({r["payload"]["by"] for r in good}))
    return t


def _gate_settled(plan: CheckPlan, records, g: Gate) -> float | None:
    recs = _of(records, "settlement")
    if not recs:
        return None
    if len(recs) > 1:  # even an identical second receipt blocks the next receipt (W1)
        g.fail("duplicate_settlement", _rel(plan, recs[1]), count=len(recs))
        return None
    r = recs[0]
    p, t = r["payload"], _rel(plan, r)
    if p.get("unit_token") != plan.unit_token or p.get("lease_id") != plan.lease_id:
        g.fail("settlement_misattributed", t)
        return None
    if p.get("durable") is not True or not p.get("accounting_version"):
        g.fail("settlement_not_durable_or_unversioned", t)
        return None
    charge = p.get("charge_s")
    if not isinstance(charge, (int, float)) or isinstance(charge, bool) or not math.isfinite(float(charge)) \
            or float(charge) < 0:
        g.fail("settlement_charge_invalid", t, charge=charge)
        return None
    if t > SETTLED_BY_S:
        g.fail("not_settled_by_F+21", t)
        return None
    g.ok("durable, versioned settlement, exactly once", t, accounting_version=p["accounting_version"])
    return t


def _gate_idle(plan: CheckPlan, records, released_at: float | None, g: Gate) -> None:
    if released_at is None:
        g.undetermined("no attributed release to start the idle window")
        return
    pairs = sorted(_paired(plan, records, released_at, math.inf), key=lambda x: float(x[0]["mono"]))
    if not pairs:
        return
    good = []
    for nv, ap in pairs:
        if not (nv["payload"].get("ok") is True and ap["payload"].get("ok") is True):
            continue  # a failed query is no evidence either way (never idle, never busy)
        ok, why = _clear(plan, nv, ap, util_max=IDLE_UTIL_PCT)
        if not ok:
            g.fail("not_idle_after_release", _rel(plan, nv), why=why)
            return
        good.append(_rel(plan, nv))
    if len(good) < IDLE_SAMPLES or good[-1] - released_at < POST_IDLE_S:
        g.undetermined("idle window too short", samples=len(good),
                       span_s=(good[-1] - released_at) if good else None)
        return
    g.ok("post-release idle", good[-1], samples=len(good))


# ----------------------------------------------------------------------------- verdict

def evaluate(plan: CheckPlan, records: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    """Evaluate one proof's evidence.  ``verdict``: PASS only if every gate is OK; INVALID beats FAIL beats
    UNDETERMINED.  ``first_cause`` is the first non-OK gate in ``GATES`` order."""
    records = sorted(list(records), key=lambda r: (float(r.get("mono", math.nan)), str(r.get("observer")),
                                                    int(r.get("seq", 0))))
    _validate(records)
    gates = {name: Gate(name) for name in GATES}
    end_s = SETTLED_BY_S + POST_IDLE_S
    _gate_identity(plan, records, gates["identity"])
    lease_released = _gate_lease(plan, records, gates["lease"])
    _gate_holder_busy(plan, records, gates["holder_busy"])
    _gate_term(plan, records, gates["term"])
    _gate_tree_empty(plan, records, gates["tree_empty"])
    _gate_drain(plan, records, gates["drain"])
    released = _gate_release(plan, records, lease_released, gates["release_attributed"])
    _gate_settled(plan, records, gates["settled"])
    _gate_idle(plan, records, released, gates["post_release_idle"])
    if released is not None:
        end_s = max(end_s, released + POST_IDLE_S)
    _gate_observer(plan, records, end_s, gates["observer"])
    statuses = [gates[n].status for n in GATES]
    verdict = ("INVALID" if "INVALID" in statuses else "FAIL" if "FAIL" in statuses
               else "UNDETERMINED" if "UNDETERMINED" in statuses else "PASS")
    first = next((n for n in GATES if gates[n].status != "OK"), None)
    return {"schema": SCHEMA, "verdict": verdict, "path_under_test": plan.path_under_test,
            "first_cause": None if first is None else {"gate": first, "status": gates[first].status,
                                                       "reason": gates[first].reason},
            "gates": {n: {"status": g.status, "reason": g.reason, "at_s": g.at_s, "detail": g.detail}
                      for n, g in gates.items()},
            "next_receipt_allowed": verdict == "PASS"}


def next_receipt_gate(previous: Mapping[str, Any] | None, *, previous_plan: CheckPlan | None,
                      next_plan: CheckPlan, remaining_s: float, next_R_s: float, overhead_s: float) -> dict[str, Any]:
    """W1 between proofs: the next receipt only after a PASS of the previous proof, with a fresh unique identity
    on the same bound device, and enough remaining time for its whole R plus the bounded overhead."""
    problems: list[str] = []
    if previous_plan is not None:
        if previous is None or previous.get("verdict") != "PASS" or previous.get("next_receipt_allowed") is not True:
            problems.append(f"previous proof not PASS ({None if previous is None else previous.get('verdict')})")
        if next_plan.unit_token == previous_plan.unit_token:
            problems.append("next proof reuses the previous unit identity")
        if (next_plan.lease_id, next_plan.generation) == (previous_plan.lease_id, previous_plan.generation):
            problems.append("next proof reuses the previous lease identity")
        if (next_plan.uuid, next_plan.pci) != (previous_plan.uuid, previous_plan.pci):
            problems.append("bound device changed between proofs")
    for name, v in (("remaining_s", remaining_s), ("next_R_s", next_R_s), ("overhead_s", overhead_s)):
        if not isinstance(v, (int, float)) or isinstance(v, bool) or not math.isfinite(float(v)) or float(v) < 0:
            problems.append(f"{name} invalid ({v!r})")
    if not problems and float(remaining_s) < float(next_R_s) + float(overhead_s):
        problems.append(f"insufficient remaining time {remaining_s} < R {next_R_s} + overhead {overhead_s}")
    return {"allowed": not problems, "problems": problems}


__all__ = ["CheckPlan", "EvidenceLog", "GATES", "PATHS", "ReleaseCheckError", "SCHEMA", "evaluate", "next_receipt_gate",
           "read_log"]
