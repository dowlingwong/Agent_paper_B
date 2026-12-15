"""Shared exact kernels for the DACBench controls (R1-BC-DACBENCH).

Paper B (LeadingOnes offers and an execution price) and Paper C (LeadingOnes
and OneMax matched horizons, plus the modified ToySGD fixture) use one
transfer kernel here.  Everything in the bit-string model is exact rational
arithmetic (``fractions.Fraction``); no package beyond the standard library is
imported.

Conventions fixed by runbook section 4E and the archived study:

* State ``i`` is the current incumbent score, ``0 <= i <= n``.  ``n`` is
  absorbing.  Initialization is counted separately from the ``h`` mutation
  decisions.
* The incumbent is a bit string of length ``n``.  One elitist (1+1) RLS step
  flips exactly ``r`` distinct positions uniformly without replacement and
  retains the candidate when its score is at least the incumbent's.
* A legal action set ``radii`` is an ordered tuple of distinct integers in
  ``{1, ..., n}``.  Action index ``a`` (0-based, the DACBench convention)
  maps to ``radii[a]``.  Ties in an optimal action set are kept as a set;
  no scalar tie penalty is added.
* LeadingOnes counts leading ones; OneMax counts all ones.  Both transition
  laws use the uniform hidden-suffix convention when only ``(n, i, r)`` are
  observed.
* For Paper B, ``u_r`` is the expected retained increment of a one-proposal
  trial.  Execute iff the forecast strictly exceeds price ``g`` (ties skip).
  The exact value of observing ``r`` is
  ``E[(u_r - g)_+] - (E[u_r] - g)_+``.
* For Paper C, ``V_0(i) = i``, ``Q_h^*(i, r) = sum_j P(j | i, r) V_{h-1}(j)``
  and ``V_h(i) = max_{r in A} Q_h^*(i, r)``.  A strict reversal requires
  disjoint maximizer sets at ``h = 1`` and at the actual horizon.  The regret
  of choosing ``r`` is ``V_h(i) - Q_h^*(i, r)``.
* The modified ToySGD fixture uses ``f(x) = x^2 / 2``, ``x_0 = 1``, ``v_0 = 0``
  and the true initial gradient: ``v_{t+1} = beta v_t + alpha_t x_t``,
  ``x_{t+1} = x_t - v_{t+1}``.  Terminal loss is ``f(x_h)``; actions are
  finite learning rates and complete sequences are enumerated.

Hidden suffix and flip masks are never part of controller input.  The
``sample_*`` helpers exist only for synthetic scoring/fixture use and take an
explicit deterministic seed.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from typing import Iterable, Mapping, Sequence

TASKS = ("LO", "OM")
DEFAULT_RADII = (1, 2, 4, 8, 16)
TWO_STEP_RATES = (Fraction(1, 4), Fraction(3, 4))
TWO_STEP_MOMENTUM_BOUNDARY = Fraction(3, 8)


class KernelError(ValueError):
    """Invalid kernel, state, action, budget or fixture input."""


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _check_task(task: str) -> str:
    if task not in TASKS:
        raise KernelError(f"unknown task {task!r}; expected one of {TASKS}")
    return task


def _check_n(n: int) -> int:
    if not _is_int(n) or n < 1:
        raise KernelError(f"n must be a positive integer, got {n!r}")
    return n


def check_score(n: int, i: int) -> int:
    _check_n(n)
    if not _is_int(i) or not (0 <= i <= n):
        raise KernelError(f"score i must be an integer in [0, {n}], got {i!r}")
    return i


def check_radius(n: int, r: int) -> int:
    _check_n(n)
    if not _is_int(r) or not (1 <= r <= n):
        raise KernelError(f"radius r must be an integer in [1, {n}], got {r!r}")
    return r


def normalize_radii(radii: Iterable[int], n: int) -> tuple[int, ...]:
    """Validate an ordered action set of distinct radii in ``1..n``.

    Order is preserved because DACBench actions are indices into this list.
    """

    _check_n(n)
    out = tuple(radii)
    if not out:
        raise KernelError("action set must be non-empty")
    if any(not _is_int(r) for r in out):
        raise KernelError("every radius must be an integer")
    if len(set(out)) != len(out):
        raise KernelError("action set must not contain duplicate radii")
    for r in out:
        check_radius(n, r)
    return out


def action_radii(actions: Iterable[int], radii: Sequence[int], n: int) -> tuple[int, ...]:
    """Convert 0-based DACBench action indices to their radii."""

    validated = normalize_radii(radii, n)
    out = []
    for action in actions:
        if not _is_int(action) or not (0 <= action < len(validated)):
            raise KernelError(
                f"action index must be an integer in [0, {len(validated) - 1}], got {action!r}"
            )
        out.append(validated[action])
    return tuple(out)


def fitness(task: str, bits: Iterable[int]) -> int:
    """Score a bit string: leading ones (LO) or all ones (OM)."""

    _check_task(task)
    values = tuple(bits)
    if not values:
        raise KernelError("bit string must be non-empty")
    if any(b not in (0, 1) for b in values):
        raise KernelError("bit string entries must be 0 or 1")
    if task == "OM":
        return sum(values)
    score = 0
    for bit in values:
        if bit == 0:
            break
        score += 1
    return score


@lru_cache(maxsize=None)
def _transition_items(task: str, n: int, i: int, r: int) -> tuple[tuple[int, Fraction], ...]:
    if i == n:
        return ((n, Fraction(1)),)
    if task == "LO":
        # p_i(r): retain the first i ones, flip position i (the first zero),
        # and choose the remaining r-1 flips from the n-i-1 suffix positions.
        p = Fraction(math.comb(n - i - 1, r - 1), math.comb(n, r))
        masses: dict[int, Fraction] = {}
        if p:
            # Conditional on improvement, jump length k in 1..n-i-1 has
            # probability 2^-k; reaching n (k = n-i) has the remaining mass.
            for k in range(1, n - i):
                masses[i + k] = p / (2 ** k)
            masses[n] = p * Fraction(2, 2 ** (n - i))
        masses[i] = Fraction(1) - sum(masses.values(), Fraction(0))
    else:
        # OneMax: m zeros flipped gives retained score i + max(0, 2m - r).
        total = math.comb(n, r)
        masses = {}
        low = max(0, r - i)
        high = min(n - i, r)
        for m in range(low, high + 1):
            prob = Fraction(math.comb(n - i, m) * math.comb(i, r - m), total)
            if not prob:
                continue
            next_score = i + max(0, 2 * m - r)
            masses[next_score] = masses.get(next_score, Fraction(0)) + prob
    return tuple(sorted((j, mass) for j, mass in masses.items() if mass))


def transition(task: str, n: int, i: int, r: int) -> dict[int, Fraction]:
    """Exact distribution of the retained score after one RLS mutation.

    Returns a mapping ``next_score -> probability`` as ``Fraction``.  State
    ``n`` is absorbing: its distribution is always ``{n: 1}``.
    """

    _check_task(task)
    _check_n(n)
    check_score(n, i)
    check_radius(n, r)
    return dict(_transition_items(task, n, i, r))


def validate_kernel(task: str, n: int, radii: Iterable[int] | None = None) -> None:
    """Check normalization, support, and the absorbing terminal state.

    When ``radii`` is omitted, every legal radius ``1..n`` is checked.
    """

    _check_task(task)
    _check_n(n)
    checked = normalize_radii(tuple(range(1, n + 1)) if radii is None else radii, n)
    for r in checked:
        row = transition(task, n, n, r)
        if row != {n: Fraction(1)}:
            raise KernelError(f"state n is not absorbing for r={r}: {row!r}")
        for i in range(n):
            dist = transition(task, n, i, r)
            if not dist:
                raise KernelError(f"empty kernel at {task} n={n} i={i} r={r}")
            if any(j < i or j > n for j in dist):
                raise KernelError(f"kernel left the monotone support at i={i} r={r}: {dist!r}")
            if any(p < 0 for p in dist.values()):
                raise KernelError(f"negative probability at i={i} r={r}: {dist!r}")
            if sum(dist.values(), Fraction(0)) != 1:
                raise KernelError(f"kernel does not sum to one at i={i} r={r}: {dist!r}")


def initial_score_distribution(task: str, n: int) -> dict[int, Fraction]:
    """Exact score law of a uniformly random length-``n`` bit string."""

    _check_task(task)
    _check_n(n)
    if task == "OM":
        total = 2 ** n
        return {i: Fraction(math.comb(n, i), total) for i in range(n + 1)}
    # LeadingOnes: score i < n requires i leading ones then a zero; n is all ones.
    out = {i: Fraction(1, 2 ** (i + 1)) for i in range(n)}
    out[n] = Fraction(1, 2 ** n)
    return out


def sample_initial_bits(n: int, seed: int) -> tuple[int, ...]:
    """Deterministic uniformly random initial bit string (scoring/fixture use)."""

    _check_n(n)
    if not _is_int(seed):
        raise KernelError(f"seed must be an integer, got {seed!r}")
    rng = random.Random(seed)
    value = rng.getrandbits(n)
    return tuple((value >> k) & 1 for k in range(n))


def sample_initial_score(task: str, n: int, seed: int) -> int:
    _check_task(task)
    return fitness(task, sample_initial_bits(n, seed))


@dataclass(frozen=True)
class RLSStep:
    """One synthetic elitist RLS mutation.  ``bits`` is the retained incumbent."""

    initial_score: int
    candidate_score: int
    retained_score: int
    flipped_positions: tuple[int, ...]
    candidate_bits: tuple[int, ...]
    retained_bits: tuple[int, ...]


def sample_rls_step(task: str, bits: Sequence[int], radius: int, seed: int) -> RLSStep:
    """Sample one RLS mutation with an explicit deterministic seed.

    This is a scoring/fixture helper.  It deliberately returns the realized
    flip positions and candidate string; controllers must not receive them
    before an action is chosen.
    """

    _check_task(task)
    n = len(bits)
    _check_n(n)
    check_radius(n, radius)
    if not _is_int(seed):
        raise KernelError(f"seed must be an integer, got {seed!r}")
    state = tuple(bits)
    if any(b not in (0, 1) for b in state):
        raise KernelError("bit string entries must be 0 or 1")
    rng = random.Random(seed)
    positions = tuple(sorted(rng.sample(range(n), radius)))
    candidate = list(state)
    for pos in positions:
        candidate[pos] ^= 1
    candidate_bits = tuple(candidate)
    initial_score = fitness(task, state)
    candidate_score = fitness(task, candidate_bits)
    retained = candidate_bits if candidate_score >= initial_score else state
    return RLSStep(
        initial_score=initial_score,
        candidate_score=candidate_score,
        retained_score=max(initial_score, candidate_score),
        flipped_positions=positions,
        candidate_bits=candidate_bits,
        retained_bits=retained,
    )


def sample_transition(distribution: Mapping[int, Fraction], seed: int) -> int:
    """Draw one outcome from an exact transition row with a deterministic seed."""

    if not _is_int(seed):
        raise KernelError(f"seed must be an integer, got {seed!r}")
    items = tuple(sorted(distribution.items()))
    if not items:
        raise KernelError("cannot sample an empty distribution")
    if any(p < 0 for _, p in items):
        raise KernelError("negative probability")
    if sum((p for _, p in items), Fraction(0)) != 1:
        raise KernelError("distribution does not sum to one")
    rng = random.Random(seed)
    draw = Fraction(rng.getrandbits(53), 1 << 53)
    cumulative = Fraction(0)
    for outcome, prob in items:
        cumulative += prob
        if draw < cumulative:
            return outcome
    return items[-1][0]


def expected_retained_increment(task: str, n: int, i: int, r: int) -> Fraction:
    """Exact expected score gain from one executed mutation at state ``i``."""

    return sum(
        (j - i) * prob
        for j, prob in transition(task, n, i, r).items()
    )


def leadingones_expected_increment(n: int, i: int, r: int) -> Fraction:
    """Closed form ``u_r = 2 (1 - 2^{-(n-i)}) p_i(r)`` for LeadingOnes."""

    _check_n(n)
    check_score(n, i)
    check_radius(n, r)
    if i == n:
        return Fraction(0)
    p = Fraction(math.comb(n - i - 1, r - 1), math.comb(n, r))
    return 2 * (1 - Fraction(1, 2 ** (n - i))) * p


def onemax_expected_increment(n: int, i: int, r: int) -> Fraction:
    """Closed-form expected gain for OneMax from the hypergeometric law."""

    _check_n(n)
    check_score(n, i)
    check_radius(n, r)
    if i == n:
        return Fraction(0)
    total = math.comb(n, r)
    gain = Fraction(0)
    for m in range(max(0, r - i), min(n - i, r) + 1):
        g = max(0, 2 * m - r)
        if g:
            gain += Fraction(g * math.comb(n - i, m) * math.comb(i, r - m), total)
    return gain


@dataclass(frozen=True)
class HorizonSolution:
    """Exact finite-horizon solution tables.

    ``q_tables[h-1][i][r]`` is ``Q_h^*(i, r)`` for ``1 <= h <= horizon`` and
    ``0 <= i < n``.  ``value_tables[h][i]`` is ``V_h(i)`` including the
    absorbing state ``i = n``.  All values are expected terminal scores.
    """

    task: str
    n: int
    radii: tuple[int, ...]
    horizon: int
    q_tables: tuple[tuple[dict[int, Fraction], ...], ...]
    value_tables: tuple[tuple[Fraction, ...], ...]

    def optimal_radii(self, h: int, i: int, *, allow_terminal: bool = False) -> tuple[int, ...]:
        if not _is_int(h) or not (1 <= h <= self.horizon):
            raise KernelError(f"horizon h must be in [1, {self.horizon}], got {h!r}")
        check_score(self.n, i)
        if i == self.n:
            if allow_terminal:
                return ()
            raise KernelError("terminal state has no action")
        row = self.q_tables[h - 1][i]
        best = max(row.values())
        return tuple(r for r in self.radii if row[r] == best)

    def myopic_radii(self, i: int) -> tuple[int, ...]:
        return self.optimal_radii(1, i)

    def strict_reversals(self, h: int) -> tuple[int, ...]:
        if not _is_int(h) or not (1 <= h <= self.horizon):
            raise KernelError(f"horizon h must be in [1, {self.horizon}], got {h!r}")
        if h == 1:
            return ()
        out = []
        for i in range(self.n):
            if set(self.myopic_radii(i)).isdisjoint(self.optimal_radii(h, i)):
                out.append(i)
        return tuple(out)

    def regret(self, h: int, i: int, r: int) -> Fraction:
        if not _is_int(h) or not (1 <= h <= self.horizon):
            raise KernelError(f"horizon h must be in [1, {self.horizon}], got {h!r}")
        check_score(self.n, i)
        if i == self.n:
            raise KernelError("terminal state has no action")
        if r not in self.radii:
            raise KernelError(f"radius {r!r} is not in the action set {self.radii!r}")
        return self.value_tables[h][i] - self.q_tables[h - 1][i][r]


def solve(task: str, n: int, radii: Iterable[int], horizon: int) -> HorizonSolution:
    """Solve the finite-horizon absorption DP exactly."""

    _check_task(task)
    _check_n(n)
    checked = normalize_radii(radii, n)
    if not _is_int(horizon) or horizon < 1:
        raise KernelError(f"horizon must be a positive integer, got {horizon!r}")
    kernels = [
        {r: transition(task, n, i, r) for r in checked}
        for i in range(n)
    ]
    values: list[tuple[Fraction, ...]] = [
        tuple(Fraction(i) for i in range(n + 1))
    ]
    q_tables: list[tuple[dict[int, Fraction], ...]] = []
    previous = values[0]
    for _ in range(horizon):
        q_rows = []
        for state in kernels:
            q_rows.append(
                {
                    r: sum(prob * previous[j] for j, prob in row.items())
                    for r, row in state.items()
                }
            )
        q_tables.append(tuple(q_rows))
        current = tuple(max(row.values()) for row in q_rows) + (Fraction(n),)
        values.append(current)
        previous = current
    return HorizonSolution(
        task=task,
        n=n,
        radii=checked,
        horizon=horizon,
        q_tables=tuple(q_tables),
        value_tables=tuple(values),
    )


def mean_uncapped_mutations(
    task: str,
    n: int,
    radii: Iterable[int],
    *,
    greedy: bool = False,
) -> Fraction:
    """Exact expected mutations to the optimum from a uniform start.

    This is the separate uncapped solving-time endpoint.  It excludes the
    initial evaluation.  With ``greedy=True``, ties in one-step expected gain
    break toward the faster action under the same greedy continuation.
    """

    _check_task(task)
    _check_n(n)
    checked = normalize_radii(radii, n)
    if 1 not in checked:
        raise KernelError("uncapped solving time requires radius 1 in the action set")
    t = [Fraction(0) for _ in range(n + 1)]
    for i in reversed(range(n)):
        costs: dict[int, Fraction] = {}
        drift: dict[int, Fraction] = {}
        for r in checked:
            row = transition(task, n, i, r)
            p = 1 - row.get(i, Fraction(0))
            if p:
                costs[r] = (
                    1 + sum(w * t[j] for j, w in row.items() if j > i)
                ) / p
                drift[r] = sum(w * (j - i) for j, w in row.items())
        if not costs:
            raise KernelError(f"no radius makes progress from state {i}")
        if greedy:
            best_drift = max(drift[r] for r in costs)
            candidates = [r for r in costs if drift[r] == best_drift]
        else:
            candidates = list(costs)
        t[i] = min(costs[r] for r in candidates)
    if task == "LO":
        return sum(t[i] / (2 ** (i + 1)) for i in range(n))
    return sum(t[i] * math.comb(n, i) for i in range(n)) / (2 ** n)


@dataclass(frozen=True)
class ScreenResult:
    """Exact one-proposal execute/skip screen for Paper B."""

    task: str
    n: int
    state: int
    radii: tuple[int, ...]
    proposal_probs: tuple[Fraction, ...]
    forecasts: tuple[Fraction, ...]
    price: Fraction
    informed_execute: tuple[bool, ...]
    context_execute: bool
    informed_expected_net: Fraction
    context_expected_net: Fraction
    advantage: Fraction


def paper_b_screen(
    task: str,
    n: int,
    i: int,
    radii: Sequence[int],
    proposal_probs: Sequence[Fraction | int | float],
    price: Fraction | int | float,
) -> ScreenResult:
    """Exact execute/skip value of observing the offered radius in Paper B.

    Both controllers know state, proposal law and price.  The informed arm
    sees ``r`` and executes iff ``u_r > price``; the context arm sees only the
    state and executes iff ``E[u_r] > price``.  Ties skip in both arms.
    """

    _check_task(task)
    _check_n(n)
    check_score(n, i)
    checked = normalize_radii(radii, n)
    probs = tuple(_fraction(p) for p in proposal_probs)
    if len(probs) != len(checked):
        raise KernelError("proposal_probs must match the action set length")
    if any(p < 0 for p in probs) or sum(probs, Fraction(0)) != 1:
        raise KernelError("proposal_probs must be nonnegative and sum to one")
    g = _fraction(price)
    forecasts = tuple(expected_retained_increment(task, n, i, r) for r in checked)
    informed_execute = tuple(u > g for u in forecasts)
    informed_net = sum(
        (
            (p * (u - g) if execute else Fraction(0))
            for p, u, execute in zip(probs, forecasts, informed_execute)
        ),
        Fraction(0),
    )
    context_forecast = sum((p * u for p, u in zip(probs, forecasts)), Fraction(0))
    context_execute = context_forecast > g
    context_net = context_forecast - g if context_execute else Fraction(0)
    return ScreenResult(
        task=task,
        n=n,
        state=i,
        radii=checked,
        proposal_probs=probs,
        forecasts=forecasts,
        price=g,
        informed_execute=informed_execute,
        context_execute=context_execute,
        informed_expected_net=informed_net,
        context_expected_net=context_net,
        advantage=informed_net - context_net,
    )


def _fraction(value: Fraction | int | float | str) -> Fraction:
    if isinstance(value, bool):
        raise KernelError("boolean is not a numeric value")
    if isinstance(value, Fraction):
        return value
    if isinstance(value, int):
        return Fraction(value)
    if isinstance(value, str):
        return Fraction(value)
    if isinstance(value, float):
        return Fraction(value).limit_denominator(10 ** 12)
    raise KernelError(f"cannot convert {value!r} to a Fraction")


@dataclass(frozen=True)
class QuadraticRecord:
    """One complete modified-ToySGD action sequence."""

    sequence: tuple[Fraction, ...]
    x: tuple[Fraction, ...]
    v: tuple[Fraction, ...]
    losses: tuple[Fraction, ...]
    terminal_loss: Fraction


def quadratic_trajectory(
    beta: Fraction | int | float,
    sequence: Sequence[Fraction | int | float],
    *,
    curvature: Fraction | int | float = Fraction(1),
    x0: Fraction | int | float = Fraction(1),
) -> QuadraticRecord:
    """Run ``f(x) = curvature * x^2 / 2`` with the modified ToySGD update.

    ``v_0 = 0`` and the true initial gradient ``curvature * x_0`` are used;
    the first update is therefore not stuck at zero.  Steps are
    ``v_{t+1} = beta v_t + alpha_t * curvature * x_t``,
    ``x_{t+1} = x_t - v_{t+1}``.
    """

    b = _fraction(beta)
    k = _fraction(curvature)
    if k <= 0:
        raise KernelError("curvature must be positive for a convex quadratic")
    rates = tuple(_fraction(alpha) for alpha in sequence)
    if not rates:
        raise KernelError("action sequence must be non-empty")
    if any(alpha <= 0 for alpha in rates):
        raise KernelError("learning rates must be positive")
    x = _fraction(x0)
    v = Fraction(0)
    xs = [x]
    vs = [v]
    losses = [k * x * x / 2]
    for alpha in rates:
        v = b * v + alpha * k * x
        x = x - v
        xs.append(x)
        vs.append(v)
        losses.append(k * x * x / 2)
    return QuadraticRecord(
        sequence=rates,
        x=tuple(xs),
        v=tuple(vs),
        losses=tuple(losses),
        terminal_loss=losses[-1],
    )


def quadratic_two_step_closed_form(
    beta: Fraction | int | float,
    alpha1: Fraction | int | float,
    alpha2: Fraction | int | float,
) -> Fraction:
    """Closed-form ``x_2 = (1 - a1)(1 - a2) - beta a1`` for curvature 1."""

    b = _fraction(beta)
    a1 = _fraction(alpha1)
    a2 = _fraction(alpha2)
    return (1 - a1) * (1 - a2) - b * a1


def enumerate_quadratic(
    beta: Fraction | int | float,
    rates: Sequence[Fraction | int | float],
    horizon: int,
    *,
    curvature: Fraction | int | float = Fraction(1),
    x0: Fraction | int | float = Fraction(1),
) -> dict[tuple[Fraction, ...], QuadraticRecord]:
    """Enumerate every length-``horizon`` action sequence exactly."""

    rate_tuple = tuple(_fraction(r) for r in rates)
    if not rate_tuple:
        raise KernelError("rates must be non-empty")
    if any(r <= 0 for r in rate_tuple):
        raise KernelError("learning rates must be positive")
    if not _is_int(horizon) or horizon < 1:
        raise KernelError(f"horizon must be a positive integer, got {horizon!r}")
    out: dict[tuple[Fraction, ...], QuadraticRecord] = {}
    for sequence in product(rate_tuple, repeat=horizon):
        out[sequence] = quadratic_trajectory(
            beta, sequence, curvature=curvature, x0=x0
        )
    return out


def best_terminal_loss_by_first_rate(
    beta: Fraction | int | float,
    rates: Sequence[Fraction | int | float],
    horizon: int = 2,
    *,
    curvature: Fraction | int | float = Fraction(1),
    x0: Fraction | int | float = Fraction(1),
) -> dict[Fraction, Fraction]:
    """For each possible first rate, the best terminal loss over the horizon."""

    records = enumerate_quadratic(
        beta, rates, horizon, curvature=curvature, x0=x0
    )
    best: dict[Fraction, Fraction] = {}
    for sequence, record in records.items():
        first = sequence[0]
        if first not in best or record.terminal_loss < best[first]:
            best[first] = record.terminal_loss
    return best


def optimal_first_rates(
    beta: Fraction | int | float,
    rates: Sequence[Fraction | int | float],
    horizon: int = 2,
    *,
    curvature: Fraction | int | float = Fraction(1),
    x0: Fraction | int | float = Fraction(1),
) -> tuple[Fraction, ...]:
    """All first rates attaining the minimum terminal loss (ties kept)."""

    best = best_terminal_loss_by_first_rate(
        beta, rates, horizon, curvature=curvature, x0=x0
    )
    optimum = min(best.values())
    return tuple(rate for rate in rates if _fraction(rate) in best and best[_fraction(rate)] == optimum)


def two_step_momentum_boundary() -> Fraction:
    """Boundary of the verified two-step fixture: ``beta = 3/8``."""

    return TWO_STEP_MOMENTUM_BOUNDARY


def validate_transition_kernels(n: int = 6) -> dict[str, int]:
    """Independent in-module enumeration check over all length-``n`` strings.

    Returns counts of compared (task, state, radius) kernels.  Tests also
    enumerate independently to avoid relying on this helper.
    """

    _check_n(n)
    checked: dict[str, int] = {}
    for task in TASKS:
        count = 0
        for r in range(1, n + 1):
            counts = [dict() for _ in range(n + 1)]
            for bits in product((0, 1), repeat=n):
                i = fitness(task, bits)
                if i == n:
                    counts[n][n] = counts[n].get(n, 0) + 1
                    continue
                for flip in combinations(range(n), r):
                    candidate = list(bits)
                    for pos in flip:
                        candidate[pos] ^= 1
                    j = max(i, fitness(task, candidate))
                    counts[i][j] = counts[i].get(j, 0) + 1
            for i in range(n):
                total = sum(counts[i].values())
                empirical = {j: Fraction(c, total) for j, c in counts[i].items()}
                if empirical != transition(task, n, i, r):
                    raise KernelError(
                        f"enumeration mismatch for {task} n={n} i={i} r={r}: "
                        f"{empirical!r} != {transition(task, n, i, r)!r}"
                    )
                count += 1
            if transition(task, n, n, r) != {n: Fraction(1)}:
                raise KernelError(f"terminal state not absorbing for {task} n={n} r={r}")
        checked[task] = count
    return checked

