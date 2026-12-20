"""§4F per-span deadline ladder (compute/20261219-75 add. 128 item 1; Science trace r3 item 1). INACTIVE.

Nothing on the launch path imports this module until Local's review and Science's recheck. The coded
module constant ``b4f_guards.U_MAX_GPU_H`` (3,600 held card-s, the HTCondor admission unit) stays in force
for every existing path; this ladder is the proposed replacement for production and rehearsal spans.

For an audited span with sealed plan (t0, T, R) (``b4f_containment``):

* ``F = t0 + LEAD_S + T`` is the immutable hard kill, and ``F + TAIL_S <= t0 + R`` (unchanged);
* ``B = F - RELEASE_S - S - delta`` is the latest audit finish;
* ``B - A`` is the latest search finish;

where ``A`` bounds the audit's elapsed time, ``S`` durable settlement (fsynced terminals, seals,
settlement, controller finalization) and ``delta`` detection plus interruption, including a hung proposer
or sidecar request (the independent controller kills the unit's process group; it never waits for the
request). ``RELEASE_S`` = 60 s is the existing release bound (``b4f_guards.RELEASE_BOUND_SECONDS``).

So an orderly stop at the search or audit deadline (detect, interrupt, persist, settle, release) always ends
before F, and F remains the independent hard kill. The ladder maps every deadline to the span (wall) clock,
the acquisition clock (seconds since the lane's journaled acquisition) and the held-card clock (card-seconds
held, one card), and states the admission reserve: the full enforceable span liability through release
(``R``) plus the distinct residual guard reserves of ``b4f_guards`` (``R_GPU_H + H_GPU_H``), in GPU-s.

The balance stop, the release bound and the dead-man of ``b4f_guards`` are not replaced: the ladder is
checked in addition to them, and whichever fires first governs (first cause retained by the controller).

No experiment, launch, contact or spending is performed here.
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any, Mapping

from r1.c3 import b4f_containment as CT
from r1.c3 import b4f_guards as G
from r1.c3 import b4f_proposals as P

SCHEMA = "b4f_deadline_ladder/v1"
RELEASE_S = G.RELEASE_BOUND_SECONDS  # 60 s: detection + release, unchanged

# ---- provisional bounds (each must be measured on the bound Ada card before activation) ----
# A: audit elapsed bound. The audit is at most AUDIT_FITS_PER_START = 50 fits, each charged at most
#    AUDIT_FIT_CEILING_S = 9.2136 CPU-s (single thread, OMP/BLAS = 1), taken at the tolerated
#    slowdown x1.25, plus 30 s for staging and the per-file cache re-verification after every seed.
AUDIT_TOLERATED_SLOWDOWN = 1.25
AUDIT_STAGING_S = 30.0
A_PROVISIONAL_S = math.ceil(G.AUDIT_FITS_PER_START * G.AUDIT_FIT_CEILING_S * AUDIT_TOLERATED_SLOWDOWN
                            + AUDIT_STAGING_S)
# S: durable settlement: per-arm seal records (already appended), the audit terminal, the unit settlement
#    and the controller finalization, each fsynced (file and directory). Measured on the Mac APFS SSD in
#    add. 128 (test_b4f_controller: well under 1 s); 10 s is the provisional bound for /data1 on Ada.
S_PROVISIONAL_S = 10.0
# delta: detection (controller poll <= 1 s) + interruption by process-group TERM, GRACE_S, KILL and
#    confirmed empty tree (ESCALATION_S), the same phases containment uses at F. A hung request is ended by
#    the kill, never awaited. Measured on the Mac in add. 128 (hung-request kill test).
CONTROLLER_POLL_S = 1.0
DELTA_PROVISIONAL_S = CONTROLLER_POLL_S + CT.GRACE_S + CT.ESCALATION_S

# Declared operating pace: four serial arms at the modelled proposer envelope 80 * W (5,844.163 s per arm,
# b4f_proposals), times the pace factor. x1.25 is the priced scale of 8h r3 (T = 30,579 s).
ARM_ENVELOPE_S = P.ARM_BUDGET_NS / 1e9
ARMS_PER_UNIT = 4


class LadderError(ValueError):
    """A ladder plan or bound is inconsistent; the span must not start."""


@dataclass(frozen=True)
class Bounds:
    A_s: float
    S_s: float
    delta_s: float

    def check(self) -> None:
        for name, value in asdict(self).items():
            if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value) \
                    or value <= 0:
                raise LadderError(f"bound {name} must be positive and finite, got {value!r}")


PROVISIONAL = Bounds(A_s=float(A_PROVISIONAL_S), S_s=S_PROVISIONAL_S, delta_s=DELTA_PROVISIONAL_S)


@dataclass(frozen=True)
class Ladder:
    t0: float
    T: float
    R: float
    t_acq: float
    bounds: Bounds
    F: float
    hard_end: float
    audit_deadline: float   # B
    search_deadline: float  # B - A

    # ---- the three clocks ----
    def on_acquisition_clock(self, t: float) -> float:
        return t - self.t_acq

    def on_held_card_clock(self, t: float) -> float:
        # One held card (b4f_guards.HELD_CARDS): held card-seconds equal acquisition-clock seconds.
        return (t - self.t_acq) * G.HELD_CARDS

    def to_json(self) -> dict[str, Any]:
        rows = {}
        for name, t in (("search_deadline", self.search_deadline), ("audit_deadline", self.audit_deadline),
                        ("release_by", self.F - self.bounds.delta_s),
                        ("F", self.F), ("hard_end", self.hard_end)):
            rows[name] = {"span_s": round(t - self.t0, 6), "acquisition_s": round(t - self.t_acq, 6),
                          "held_card_s": round(self.on_held_card_clock(t), 6)}
        return {"schema": SCHEMA, "t0": self.t0, "T": self.T, "R": self.R, "t_acq": self.t_acq,
                "bounds": asdict(self.bounds), "release_s": RELEASE_S,
                "lead_s": CT.LEAD_S, "tail_s": CT.TAIL_S, "deadlines": rows,
                "admission_reserve_gpu_s": admission_reserve_gpu_s(self),
                "held_card_ceiling_s": round(self.F - self.t_acq, 6)}


def make_ladder(t0: float, T: float, R: float, *, t_acq: float | None = None,
                bounds: Bounds = PROVISIONAL) -> Ladder:
    """Build the ladder of one audited span from its sealed (t0, T, R) and the acquisition time."""
    bounds.check()
    for name, value in (("t0", t0), ("T", T), ("R", R)):
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value):
            raise LadderError(f"{name} must be finite")
    if T <= 0 or R <= CT.LEAD_S + CT.TAIL_S:
        raise LadderError("T must be positive and R must exceed LEAD_S + TAIL_S")
    F = float(t0) + CT.LEAD_S + float(T)
    hard_end = float(t0) + float(R)
    if F + CT.TAIL_S > hard_end + 1e-9:
        raise LadderError("F + TAIL_S exceeds t0 + R")
    t_acq = float(t0) + CT.LEAD_S if t_acq is None else float(t_acq)
    if not (float(t0) <= t_acq < F):
        raise LadderError("acquisition must lie in [t0, F)")
    B = F - RELEASE_S - bounds.S_s - bounds.delta_s
    search = B - bounds.A_s
    if search <= t_acq:
        raise LadderError("no search time: the ladder reserves exceed the span")
    return Ladder(t0=float(t0), T=float(T), R=float(R), t_acq=t_acq, bounds=bounds, F=F,
                  hard_end=hard_end, audit_deadline=B, search_deadline=search)


def admission_reserve_gpu_s(ladder: Ladder) -> float:
    """Full enforceable span liability through release (R, card-seconds) plus the distinct residual guard
    reserves (R_GPU_H + H_GPU_H of b4f_guards), all in GPU-seconds."""
    return round(ladder.R * G.HELD_CARDS + (G.R_GPU_H + G.H_GPU_H) * 3600.0, 6)


PHASES = ("before_arm", "search", "before_audit", "audit", "settle")


def decide(ladder: Ladder, now: float, phase: str) -> dict[str, Any]:
    """The ladder's verdict for ``phase`` at ``now`` (span clock).

    ``cut_search``: the search deadline has passed before the audit began: the start is cut (all four arms
    missing, cause recorded once). ``cut_audit``: the audit deadline has passed before the last audit fit
    was settled: the start is cut the same way. ``hard_kill``: F has passed (containment). Otherwise
    ``continue``. A cut is never scored and never replaced.
    """
    if phase not in PHASES:
        raise LadderError(f"unknown phase {phase!r}")
    if now >= ladder.F:
        return {"action": "hard_kill", "reason": "containment_F", "phase": phase,
                "late_s": round(now - ladder.F, 6)}
    if phase in ("before_arm", "search", "before_audit") and now >= ladder.search_deadline:
        return {"action": "cut", "reason": "search_deadline", "phase": phase,
                "late_s": round(now - ladder.search_deadline, 6)}
    if phase == "audit" and now >= ladder.audit_deadline:
        return {"action": "cut", "reason": "audit_deadline", "phase": phase,
                "late_s": round(now - ladder.audit_deadline, 6)}
    if phase == "settle" and now >= ladder.audit_deadline + ladder.bounds.S_s:
        return {"action": "cut", "reason": "settlement_deadline", "phase": phase,
                "late_s": round(now - ladder.audit_deadline - ladder.bounds.S_s, 6)}
    return {"action": "continue", "phase": phase}


def headroom(ladder: Ladder, *, pace: float, startup_s: float = 0.0,
             arm_envelope_s: float = ARM_ENVELOPE_S, arms: int = ARMS_PER_UNIT) -> dict[str, Any]:
    """Headroom of four serial arms at ``pace`` times the modelled envelope, after ``startup_s`` of lane
    service start-up on the acquisition clock. Negative headroom means the search deadline binds outcomes
    at that pace (every such start is cut), so the pace is not feasible for that plan."""
    if not math.isfinite(pace) or pace <= 0:
        raise LadderError("pace must be positive")
    search_s = arms * arm_envelope_s * pace
    available = ladder.search_deadline - ladder.t_acq - startup_s
    return {"pace": pace, "search_s": round(search_s, 6), "available_search_s": round(available, 6),
            "headroom_s": round(available - search_s, 6), "feasible": bool(available - search_s >= 0.0),
            "startup_s": startup_s, "audit_reserve_s": ladder.bounds.A_s}


def ladder_table(plans: Mapping[str, tuple[float, float]], paces=(1.0, 1.25, 1.5), *,
                 bounds: Bounds = PROVISIONAL, startup_s: float = 0.0) -> dict[str, Any]:
    """Deadlines and headroom for named (T, R) plans at t0 = 0."""
    out = {}
    for name, (T, R) in plans.items():
        lad = make_ladder(0.0, T, R, bounds=bounds)
        out[name] = {"ladder": lad.to_json(),
                     "headroom": {str(p): headroom(lad, pace=p, startup_s=startup_s) for p in paces}}
    return out
