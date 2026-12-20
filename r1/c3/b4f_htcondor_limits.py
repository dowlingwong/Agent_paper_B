"""§4F A100 Stage 0 gap G5 (compute/20261219-75 add. 135-137): map the deadline ladder and the held-card ceiling
onto HTCondor job limits and the in-job dead-man. INACTIVE: nothing on any launch path imports this module; no
job is rendered for submission here. For A100-Q drafting and Local/Science review only.

Clock alignment on HTCondor (one card per job, ``request_GPUs = 1``):
* the card is held from the claim/activation (``JobCurrentStartDate``), including input transfer; the job record's
  ``RemoteWallClockTime`` counts from there (r4: 613 s wall, 274 s input transfer, 325 s execute). So the ladder's
  acquisition instant is ``t_acq = JobCurrentStartDate`` and ``t0 = t_acq - LEAD_S`` (``make_ladder`` default),
  reconstructed in-job from the job ad, never from the in-job start;
* layer 1, the in-job containment dead-man, kills at F (span clock) and keeps the ladder unchanged (search B - A,
  audit B, settle cut, release by F). It fires first;
* layer 2, the startd ``allowed_job_duration``, counts from execution start (after input transfer). It is set to
  ``F + TAIL_S - t_acq`` so it can never fire before layer 1, whatever the transfer took. It ends within the span
  (``<= hard_end``) only if input transfer <= ``hard_end - F - TAIL_S``; a larger declared bound is a violation;
* layer 3, the schedd ``periodic_hold`` on ``time() - JobCurrentStartDate``, is evaluated only every
  ``PERIODIC_EXPR_INTERVAL``. Its threshold is ``hard_end - t_acq - interval`` so that the hold is raised by
  ``hard_end``, and it must be no earlier than ``F + TAIL_S - t_acq`` (add. 140 F1), so it never lands inside
  layer 1's tail. With layer 2 this needs ``R - T >= LEAD_S + TAIL_S + max(interval, input transfer)``
  (299 s at the r4 274 s transfer; 85 s at zero transfer). The removal latency after a hold (vacate) is not known on TOpAS (G4): until it is read, a held
  job is a unit STOP charged to the worst-case liability below, never to the ladder ceiling;
* no restart: ``NumJobStarts > 1`` hold, ``Requirements`` with ``NumJobStarts == 0``, ``max_retries = 0``,
  eviction while idle-after-start held (the 19 Dec pattern, unchanged). An eviction is a unit STOP (G4);
* the queue-age hold bounds waiting before the claim. Waiting before the claim does not move t_acq; it consumes
  only the campaign's absolute wall deadline, which the caller passes as ``queue_age_s``;
* release on HTCondor = job exit + output transfer + slot hand-back, inside the ladder's ``RELEASE_S`` = 60 s.
  An output-transfer bound above the release bound minus the in-job stop is a violation.
Worst-case liability (to be reserved atomically before dispatch, B4F-A100-20 item 3): ``hard_end - t_acq`` plus one
evaluation interval plus the declared vacate bound, times the cards. Actual charges are counted once from the job
record (``RemoteWallClockTime x RequestGPUs``), never from ``CumulativeSlotTime``.
"""
from __future__ import annotations

import math
from typing import Any

from r1.c3 import b4f_containment as CT
from r1.c3 import b4f_guards as G
from r1.c3 import b4f_ladder as L

SCHEMA = "b4f_htcondor_limits/v1"
DEFAULT_PERIODIC_EXPR_INTERVAL_S = 60.0   # HTCondor default; TOpAS value unread (G1/G4)


def _pos(name: str, v: float, *, zero_ok: bool = False) -> float:
    if not isinstance(v, (int, float)) or isinstance(v, bool) or not math.isfinite(v) or v < 0 \
            or (v == 0 and not zero_ok):
        raise L.LadderError(f"{name} must be finite and {'>= 0' if zero_ok else '> 0'}, got {v!r}")
    return float(v)


def htcondor_limits(ladder: L.Ladder, *, transfer_in_bound_s: float, transfer_out_bound_s: float,
                    in_job_stop_s: float, vacate_bound_s: float, queue_age_s: float,
                    periodic_expr_interval_s: float = DEFAULT_PERIODIC_EXPR_INTERVAL_S) -> dict[str, Any]:
    """The HTCondor limits for one ladder span, every constraint checked. ``violations`` must be empty before
    any use; the result is a design value, not a submit description."""
    x_in = _pos("transfer_in_bound_s", transfer_in_bound_s, zero_ok=True)
    x_out = _pos("transfer_out_bound_s", transfer_out_bound_s, zero_ok=True)
    stop = _pos("in_job_stop_s", in_job_stop_s, zero_ok=True)
    vacate = _pos("vacate_bound_s", vacate_bound_s, zero_ok=True)
    q = _pos("queue_age_s", queue_age_s)
    iv = _pos("periodic_expr_interval_s", periodic_expr_interval_s)
    t_acq, F, hard_end = ladder.t_acq, ladder.F, ladder.hard_end
    allowed = math.ceil(F + CT.TAIL_S - t_acq)                    # layer 2, execution-relative
    hold_after = math.floor(hard_end - t_acq - iv)                 # layer 3, claim-relative
    violations = []
    if allowed + x_in > hard_end - t_acq + 1e-9:
        violations.append(f"allowed_job_duration {allowed} + input transfer {x_in:g} exceeds hard_end - t_acq "
                          f"{hard_end - t_acq:g}")
    # add. 140 F1: the hold must not land inside the in-job tail (termination, drain, confirm, settle), so it is
    # checked against F + TAIL_S, the same end as layer 2. Minimum slack: R - T >= LEAD + TAIL + max(iv, X_in).
    if hold_after < F + CT.TAIL_S - t_acq - 1e-9:
        violations.append(f"periodic_hold threshold {hold_after} precedes F + TAIL_S - t_acq "
                          f"{F + CT.TAIL_S - t_acq:g} (would pre-empt the in-job dead-man or its tail)")
    if stop + x_out > L.RELEASE_S + 1e-9:
        violations.append(f"in-job stop {stop:g} + output transfer {x_out:g} exceeds the release bound "
                          f"{L.RELEASE_S:g}")
    worst_card_s = (hard_end - t_acq + iv + vacate) * G.HELD_CARDS
    return {
        "schema": SCHEMA,
        "clock": {"t_acq": "JobCurrentStartDate", "t0": "t_acq - LEAD_S", "lead_s": CT.LEAD_S, "tail_s": CT.TAIL_S},
        "layer1_in_job": {"kill_at_span_s": round(F - ladder.t0, 6), "kill_at_claim_s": round(F - t_acq, 6),
                          "held_card_ceiling_s": round(ladder.held_card_ceiling_s, 6)},
        "layer2_allowed_job_duration_s": allowed,
        "layer3_periodic_hold_after_claim_s": hold_after,
        "no_restart": {"max_retries": 0, "requirements": "NumJobStarts == 0", "hold": "NumJobStarts > 1"},
        "queue_age_hold_s": math.floor(q),
        "worst_case_liability_card_s": round(worst_card_s, 6),
        "charge_rule": "RemoteWallClockTime x RequestGPUs from the job record",
        "inputs": {"transfer_in_bound_s": x_in, "transfer_out_bound_s": x_out, "in_job_stop_s": stop,
                   "vacate_bound_s": vacate, "periodic_expr_interval_s": iv},
        "violations": violations,
    }


def periodic_hold_expression(limits: dict[str, Any]) -> str:
    """The periodic_hold text for review (not submitted). Mirrors the 19 Dec r4 pattern with ladder values."""
    if limits.get("violations"):
        raise L.LadderError("limits have violations; no expression is rendered")
    return ("(NumJobStarts > 1)"
            " || (JobStatus == 1 && (NumJobStarts > 0 || NumJobMatches > 0 && LastVacateTime > 0))"
            f" || ((JobStatus == 2 || JobStatus == 6 || JobStatus == 7)"
            f" && (time() - JobCurrentStartDate > {limits['layer3_periodic_hold_after_claim_s']}))"
            f" || (JobStatus == 1 && time() - QDate > {limits['queue_age_hold_s']})")
