"""Receipt verification, charge reconciliation, disk admission and retry rules.

These are pure functions so the monitor's decisions can be tested without a
scheduler.  They implement BATCH_EXECUTION §§2-4 for one completed unit.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

GIB = 1024**3
DISK_MARGIN_BYTES = 5 * GIB
CHARGE_FIELDS = ("gpu_hours", "cpu_hours", "money_cny")
CHARGE_TOLERANCE = 1e-6


@dataclass(frozen=True)
class Verdict:
    ok: bool
    problems: tuple[str, ...]
    # A refusal that may clear on its own (a busy lane, a failed probe) is a
    # bounded block; everything else is a hard refusal that must freeze.
    transient: bool = False
    # C3: the card is held by this stage's own in-flight sibling unit.  That is
    # forward progress in the stage, not a stuck lane, so it never feeds the
    # bounded transient-block counter.
    sibling: bool = False


def verify_unit_terminal(
    *,
    state: str,
    exit_code: int | None,
    token: str | None,
    expected_token: str,
    unit_key: str | None = None,
    expected_unit_key: str | None = None,
    artifacts: dict | None = None,
    required_artifacts: Iterable[str] = (),
    pins: dict | None = None,
    expected_pins: dict | None = None,
) -> Verdict:
    problems: list[str] = []
    if state != "done":
        problems.append(f"state is {state!r}, not done")
    if exit_code != 0:
        problems.append(f"exit is {exit_code!r}, not 0")
    if token != expected_token:
        problems.append("ownership token mismatch")
    if expected_unit_key is not None and unit_key != expected_unit_key:
        problems.append(f"unit_key {unit_key!r} does not match {expected_unit_key!r}")
    artifacts = artifacts or {}
    for rel in required_artifacts:
        if rel not in artifacts:
            problems.append(f"required artifact missing: {rel}")
    for rel, digest in artifacts.items():
        if not isinstance(digest, str) or len(digest) != 64:
            problems.append(f"artifact {rel!r} has no sha256")
    if expected_pins:
        pins = pins or {}
        for key, value in expected_pins.items():
            if pins.get(key) != value:
                problems.append(f"pin mismatch for {key!r}: {pins.get(key)!r} != {value!r}")
    return Verdict(not problems, tuple(problems))


def reconcile_charge(actual: dict | None, reported: dict | None, *, tolerance: float = CHARGE_TOLERANCE) -> Verdict:
    """Compare the unit's receipt charge to the scheduler/host charge report."""
    problems: list[str] = []
    if actual is None or reported is None:
        return Verdict(False, ("charge missing on receipt or scheduler report",))
    for field in CHARGE_FIELDS:
        try:
            a = float(actual.get(field, 0.0))
            r = float(reported.get(field, 0.0))
        except (TypeError, ValueError):
            problems.append(f"charge field {field!r} is not numeric")
            continue
        if abs(a - r) > tolerance:
            problems.append(f"charge mismatch on {field}: receipt {a} != scheduler {r}")
    return Verdict(not problems, tuple(problems))


def reconcile_charge_lower_bound(actual: dict | None, sample: dict | None, *,
                                 tolerance: float = CHARGE_TOLERANCE) -> Verdict:
    """Reconcile a terminal charge against a host sample taken while alive.

    ``host_charge_probe`` reads ``ps``/``nvidia-smi`` for the admitted child, so
    its last observation is cumulative only up to the last poll.  The final
    wrapper charge may therefore be larger than the sample; that residual lies
    inside the unsampled interval and is recorded, not called a mismatch.  A
    terminal charge *below* the observed sample is a contradiction and freezes.
    """
    problems: list[str] = []
    if actual is None or sample is None:
        return Verdict(False, ("charge missing on receipt or host sample",))
    for field in CHARGE_FIELDS:
        try:
            a = float(actual.get(field, 0.0))
            s = float(sample.get(field, 0.0))
        except (TypeError, ValueError):
            problems.append(f"charge field {field!r} is not numeric")
            continue
        if s - a > tolerance:
            problems.append(
                f"terminal charge {field} {a} is below the host-observed lower bound {s}"
            )
    return Verdict(not problems, tuple(problems))


def disk_admission(free_bytes: int, reserved_bytes: int, peak_bytes: int, *, margin: int = DISK_MARGIN_BYTES,
                   pending_bytes: int = 0) -> Verdict:
    for name, value in (("reserved", reserved_bytes), ("peak", peak_bytes), ("pending", pending_bytes)):
        if int(value) < 0:
            return Verdict(False, (f"disk admission refused: {name}_bytes is negative ({value})",))
    required = int(pending_bytes) + int(reserved_bytes) + int(peak_bytes) + int(margin)
    if int(free_bytes) < required:
        return Verdict(
            False,
            (f"disk shortfall: free {free_bytes} < in-flight {pending_bytes} + reserved {reserved_bytes} "
             f"+ peak {peak_bytes} + margin {margin}",),
        )
    return Verdict(True, ())


def cap_admission(*, counters_units: int, max_units: int, unit_gpu_hours: float, used_gpu_hours: float, cap_gpu_hours: float,
                  unit_cpu_hours: float, used_cpu_hours: float, cap_cpu_hours: float,
                  unit_money: float, used_money: float, cap_money: float) -> Verdict:
    for name, value in (
        ("unit_gpu_hours", unit_gpu_hours),
        ("used_gpu_hours", used_gpu_hours),
        ("cap_gpu_hours", cap_gpu_hours),
        ("unit_cpu_hours", unit_cpu_hours),
        ("used_cpu_hours", used_cpu_hours),
        ("cap_cpu_hours", cap_cpu_hours),
        ("unit_money", unit_money),
        ("used_money", used_money),
        ("cap_money", cap_money),
    ):
        if float(value) < 0:
            return Verdict(False, (f"cap admission refused: {name} is negative ({value})",))
    problems: list[str] = []
    if counters_units + 1 > max_units:
        problems.append(f"unit cap reached ({counters_units}/{max_units})")
    if used_gpu_hours + unit_gpu_hours > cap_gpu_hours + CHARGE_TOLERANCE:
        problems.append(f"GPU-hour cap: {used_gpu_hours}+{unit_gpu_hours} > {cap_gpu_hours}")
    if used_cpu_hours + unit_cpu_hours > cap_cpu_hours + CHARGE_TOLERANCE:
        problems.append(f"CPU-hour cap: {used_cpu_hours}+{unit_cpu_hours} > {cap_cpu_hours}")
    if used_money + unit_money > cap_money + CHARGE_TOLERANCE:
        problems.append(f"money cap: {used_money}+{unit_money} > {cap_money}")
    return Verdict(not problems, tuple(problems))


def assess_retry(
    *,
    reason: str | None,
    allowlist: Iterable[str],
    per_unit_failures: int,
    max_per_unit: int,
    consecutive_infra_roots: list[str],
    root_id: str,
    streak_limit: int = 2,
) -> Verdict:
    """One allowlisted infrastructure retry, new attempt, same unit/pins."""
    if reason not in set(allowlist):
        return Verdict(False, (f"reason {reason!r} is not allowlisted",))
    if per_unit_failures > max_per_unit:
        return Verdict(False, (f"unit already used its {max_per_unit} retry",))
    roots = [r for r in consecutive_infra_roots]
    if root_id not in roots:
        roots = roots + [root_id]
    distinct = []
    for r in roots:
        if r not in distinct:
            distinct.append(r)
    if len(distinct) >= streak_limit:
        return Verdict(False, (f"two distinct roots with infrastructure failure: {distinct}",))
    return Verdict(True, ())


def update_infra_streak(streak: list[str], root_id: str, *, infrastructure: bool) -> list[str]:
    if not infrastructure:
        return []
    out = list(streak)
    if root_id not in out:
        out.append(root_id)
    return out[-2:]
