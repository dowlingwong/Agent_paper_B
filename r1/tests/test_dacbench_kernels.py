"""Independent checks for the shared DACBench kernels (R1-BC-DACBENCH).

The small-n enumeration here is deliberately written from the bit-string
definition, independently of ``r1.c3.dacbench.validate_transition_kernels``.
All arithmetic is exact.
"""

from fractions import Fraction as F
from itertools import combinations, product
from math import comb

import pytest

from r1.c3 import dacbench as db


def _enumerate_transition(task: str, n: int, r: int) -> list[dict[int, F]]:
    """Empirical kernel over every length-n string and every flip subset."""

    def score(bits):
        if task == "OM":
            return sum(bits)
        i = 0
        while i < n and bits[i] == 1:
            i += 1
        return i

    counts = [dict() for _ in range(n + 1)]
    for bits in product((0, 1), repeat=n):
        i = score(bits)
        if i == n:
            counts[n][n] = counts[n].get(n, 0) + 1
            continue
        for flip in combinations(range(n), r):
            candidate = list(bits)
            for pos in flip:
                candidate[pos] ^= 1
            j = max(i, score(candidate))
            counts[i][j] = counts[i].get(j, 0) + 1
    out = []
    for i in range(n):
        total = sum(counts[i].values())
        assert total > 0 and total % comb(n, r) == 0, (n, r, total)
        out.append({j: F(c, total) for j, c in counts[i].items()})
    return out


@pytest.mark.parametrize("task", ["LO", "OM"])
def test_transition_matches_exhaustive_n6_enumeration(task):
    n = 6
    for r in range(1, n + 1):
        empirical = _enumerate_transition(task, n, r)
        for i in range(n):
            row = db.transition(task, n, i, r)
            assert row == empirical[i], (task, n, i, r, row, empirical[i])
            assert all(p >= 0 for p in row.values())
            assert sum(row.values(), F(0)) == 1
            assert all(i <= j <= n for j in row)
        assert db.transition(task, n, n, r) == {n: F(1)}


@pytest.mark.parametrize("task", ["LO", "OM"])
def test_validate_kernel_normalized_support_and_absorbing(task):
    for n in (1, 2, 6, 10):
        db.validate_kernel(task, n, range(1, n + 1))
    counts = db.validate_transition_kernels(6)
    assert counts == {"LO": 36, "OM": 36}
    # Omitting radii checks every legal radius for small n as well.
    db.validate_kernel(task, 6)


def test_leadingones_closed_form_and_conditional_jump_law():
    for n in range(1, 9):
        for i in range(n):
            for r in range(1, n + 1):
                row = db.transition("LO", n, i, r)
                p = F(comb(n - i - 1, r - 1), comb(n, r))
                assert 1 - row.get(i, F(0)) == p
                for k in range(1, n - i):
                    assert row.get(i + k, F(0)) == p / (2 ** k)
                assert row.get(n, F(0)) == p * F(2, 2 ** (n - i))
                assert row.get(i, F(0)) == 1 - p
                assert db.leadingones_expected_increment(n, i, r) == db.expected_retained_increment(
                    "LO", n, i, r
                )


def test_onemax_hypergeometric_and_expected_increment():
    for n in range(1, 9):
        for i in range(n):
            for r in range(1, n + 1):
                row = db.transition("OM", n, i, r)
                total = comb(n, r)
                expected = {}
                for m in range(max(0, r - i), min(n - i, r) + 1):
                    j = i + max(0, 2 * m - r)
                    mass = F(comb(n - i, m) * comb(i, r - m), total)
                    expected[j] = expected.get(j, F(0)) + mass
                expected = {j: p for j, p in expected.items() if p}
                assert row == expected
                gain = sum(
                    F(max(0, 2 * m - r) * comb(n - i, m) * comb(i, r - m), total)
                    for m in range(max(0, r - i), min(n - i, r) + 1)
                )
                assert db.onemax_expected_increment(n, i, r) == gain
                assert db.expected_retained_increment("OM", n, i, r) == gain


def test_action_mapping_budget_and_uniform_initialization():
    radii = (1, 2, 4, 8, 16)
    assert db.action_radii(range(len(radii)), radii, 50) == radii
    assert db.action_radii([0, 4, 2], radii, 50) == (1, 16, 4)
    assert db.action_radii((), radii, 50) == ()
    for bad in ([5], [-1], [True]):
        with pytest.raises(db.KernelError):
            db.action_radii(bad, radii, 50)
    for bad_radii in ((), (1, 1), (0,), (51,), (1, 2.0)):
        with pytest.raises(db.KernelError):
            db.normalize_radii(bad_radii, 50)

    # Uniform initialization by score equals the exact enumeration counts.
    n = 6
    for task in ("LO", "OM"):
        counts = {}
        for bits in product((0, 1), repeat=n):
            j = db.fitness(task, bits)
            counts[j] = counts.get(j, 0) + 1
        expected = {j: F(c, 2 ** n) for j, c in counts.items()}
        got = db.initial_score_distribution(task, n)
        assert got == expected
        assert sum(got.values(), F(0)) == 1
        assert set(got) == set(range(n + 1))

    # Seeded sampling is deterministic and stays inside the exact support.
    for task in ("LO", "OM"):
        row = db.transition(task, 5, 2, 2)
        assert db.sample_transition(row, 123) == db.sample_transition(row, 123)
        assert db.sample_transition(row, 124) in row
        bits = db.sample_initial_bits(8, 7)
        assert bits == db.sample_initial_bits(8, 7)
        assert db.sample_initial_score(task, 8, 7) == db.fitness(task, bits)
        step = db.sample_rls_step(task, bits, 3, 9)
        assert step == db.sample_rls_step(task, bits, 3, 9)
        assert len(step.flipped_positions) == 3
        assert len(set(step.flipped_positions)) == 3
        assert step.candidate_score == db.fitness(task, step.candidate_bits)
        assert step.retained_score == max(step.initial_score, step.candidate_score)
        if step.candidate_score >= step.initial_score:
            assert step.retained_bits == step.candidate_bits
        else:
            assert step.retained_bits == tuple(bits)
        # A sampled step is always one of the exact next-score outcomes.
        assert step.retained_score in db.transition(task, len(bits), step.initial_score, 3)


def test_budget_and_terminal_validation_with_adapter():
    sol = db.solve("LO", 4, (1, 2, 4), 3)
    assert sol.task == "LO" and sol.n == 4 and sol.radii == (1, 2, 4)
    assert len(sol.q_tables) == 3 and len(sol.value_tables) == 4
    for h in range(4):
        assert sol.value_tables[h][4] == 4
    assert sol.value_tables[0] == tuple(F(i) for i in range(5))
    with pytest.raises(db.KernelError):
        db.solve("LO", 4, (1, 2, 4), 0)
    with pytest.raises(db.KernelError):
        sol.optimal_radii(0, 1)
    with pytest.raises(db.KernelError):
        sol.optimal_radii(1, 4)
    assert sol.optimal_radii(1, 4, allow_terminal=True) == ()
    with pytest.raises(db.KernelError):
        sol.regret(1, 4, 1)
    with pytest.raises(db.KernelError):
        sol.regret(1, 1, 3)


def test_paper_b_exact_screen_anchor_and_boundary_ties():
    n, i, radii = 50, 4, (1, 8)
    probs = (F(1, 2), F(1, 2))
    u1 = db.leadingones_expected_increment(n, i, 1)
    u8 = db.leadingones_expected_increment(n, i, 8)
    assert abs(float(u1) - 0.04000) < 5e-6
    assert abs(float(u8) - 0.16905) < 5e-6

    s002 = db.paper_b_screen("LO", n, i, radii, probs, F(1, 50))
    assert s002.informed_execute == (True, True)
    assert s002.context_execute is True
    assert s002.advantage == 0

    s010 = db.paper_b_screen("LO", n, i, radii, probs, F(1, 10))
    assert s010.informed_execute == (False, True)
    assert s010.context_execute is True
    assert abs(float(s010.advantage) - 0.030) < 5e-5

    s020 = db.paper_b_screen("LO", n, i, radii, probs, F(1, 5))
    assert s020.informed_execute == (False, False)
    assert s020.context_execute is False
    assert s020.advantage == 0

    # A forecast exactly equal to the price skips in both arms.
    tie_high = db.paper_b_screen("LO", n, i, radii, probs, u8)
    assert tie_high.informed_execute == (False, False)
    assert tie_high.context_execute is False
    assert tie_high.advantage == 0
    tie_low = db.paper_b_screen("LO", n, i, radii, probs, u1)
    assert tie_low.informed_execute == (False, True)
    assert tie_low.context_execute is True
    # At the lower boundary the context arm's gain from r=8 equals the
    # informed arm's gain, so the value of observing r is zero.
    assert tie_low.advantage == 0
    above_low = db.paper_b_screen("LO", n, i, radii, probs, u1 + F(1, 1000))
    assert above_low.informed_execute == (False, True)
    assert above_low.context_execute is True
    assert above_low.advantage > 0
    # At the context-arm boundary g = E[u_r], the context arm skips the tie;
    # the informed arm still executes r=8 and its advantage is
    # (u_8 - u_1) / 4.
    context_tie = db.paper_b_screen("LO", n, i, radii, probs, (u1 + u8) / 2)
    assert context_tie.informed_execute == (False, True)
    assert context_tie.context_execute is False
    assert context_tie.advantage == (u8 - u1) / 4

    for bad_probs in ((F(1, 2),), (F(1, 2), F(1, 2), F(0)), (F(-1, 2), F(3, 2))):
        with pytest.raises(db.KernelError):
            db.paper_b_screen("LO", n, i, radii, bad_probs, F(1, 10))


def test_paper_c_onemax_reversal_fixture_and_regret():
    sol_om = db.solve("OM", 10, range(1, 11), 2)
    assert sol_om.myopic_radii(4) == (10,)
    assert sol_om.optimal_radii(2, 4) == (8,)
    assert sol_om.q_tables[1][4][8] == F(488, 75)
    assert sol_om.q_tables[1][4][10] == F(32, 5)
    assert sol_om.value_tables[2][4] == F(488, 75)
    assert sol_om.regret(2, 4, 10) == F(8, 75)
    assert sol_om.regret(2, 4, 8) == 0
    assert sol_om.strict_reversals(2) == (4,)

    sol_lo = db.solve("LO", 10, range(1, 11), 2)
    assert sol_lo.strict_reversals(2) == ()
    assert sol_lo.value_tables[2][10] == 10


def test_paper_c_strict_reversal_levels_and_ties():
    sol_om20 = db.solve("OM", 20, range(1, 21), 10)
    assert sol_om20.strict_reversals(10) == (8, 9, 10, 11)
    sol_lo20 = db.solve("LO", 20, range(1, 21), 10)
    assert sol_lo20.strict_reversals(10) == ()

    # Maximizer sets retain every tie and match a direct scan of the Q row.
    for task in ("LO", "OM"):
        sol = db.solve(task, 8, (1, 2, 3, 5, 8), 4)
        for i in range(8):
            for h in (1, 2, 4):
                row = sol.q_tables[h - 1][i]
                best = max(row.values())
                manual = tuple(r for r in sol.radii if row[r] == best)
                assert sol.optimal_radii(h, i) == manual
                for r in sol.radii:
                    assert sol.regret(h, i, r) == best - row[r] >= 0


def test_paper_c_low_opportunity_control_has_no_strict_conflicts():
    radii = (1, 2, 4, 8, 16)
    for task in ("LO", "OM"):
        for h in (2, 3, 5, 10, 20, 40):
            sol = db.solve(task, 50, radii, h)
            assert sol.strict_reversals(h) == (), (task, h)
            # Ties are kept in the denominator as complete maximizer sets.
            for i in range(50):
                assert sol.optimal_radii(1, i)
                assert sol.optimal_radii(h, i)


def test_paper_c_action_radii_order_and_budget_adapter():
    sol = db.solve("OM", 10, (10, 8, 1), 2)
    assert sol.radii == (10, 8, 1)
    assert db.action_radii([0], (10, 8, 1), 10) == (10,)
    assert sol.optimal_radii(1, 4) == (10,)
    assert sol.optimal_radii(2, 4) == (8,)
    assert sol.regret(2, 4, 1) == F(488, 75) - sol.q_tables[1][4][1]
    with pytest.raises(db.KernelError):
        db.solve("OM", 10, (10, 8, 1), -1)
    with pytest.raises(db.KernelError):
        db.solve("OM", 10, (10, 10), 2)
    with pytest.raises(db.KernelError):
        db.transition("XX", 6, 1, 1)


def test_uncapped_runtime_matches_independent_small_state_systems():
    # n=2, LeadingOnes, radii=(1,2): state 0 -> improvement always to 1 or 2;
    # independent linear solve for exact expected mutation counts.
    n, radii = 2, (1, 2)
    # Under the uniform hidden suffix, state 1 (LeadingOnes n=2) has only
    # r=1 improving (prob 1/2), so t1 = 1 + (1/2)t1 = 2.  At state 0, r=2
    # reaches score 1 or 2 with probability 1/2 each (cost 2) and r=1 has
    # cost 3, so t0 = 2.  Uniform start: P(0)=1/2, P(1)=1/4, P(2)=1/4 and
    # mean = 1/2*2 + 1/4*2 = 3/2 for both greedy and optimal.
    assert db.mean_uncapped_mutations("LO", n, radii, greedy=True) == F(3, 2)
    assert db.mean_uncapped_mutations("LO", n, radii, greedy=False) == F(3, 2)
    # OneMax n=2: at state 1 r=1 improves with probability 1/2 (t1=2) while
    # r=2 cannot improve; at state 0 r=2 solves at once (t0=1) and beats r=1.
    # Uniform OM start: P(0)=1/4, P(1)=1/2, P(2)=1/4 -> mean 5/4.
    assert db.mean_uncapped_mutations("OM", n, radii, greedy=True) == F(5, 4)
    assert db.mean_uncapped_mutations("OM", n, radii, greedy=False) == F(5, 4)
    with pytest.raises(db.KernelError):
        db.mean_uncapped_mutations("LO", 4, (2, 4))


def test_modified_toysgd_two_step_closed_form_and_boundary():
    rates = (F(1, 4), F(3, 4))
    # First update by hand, true initial gradient.
    first_quarter = db.quadratic_trajectory(F(3, 5), (F(1, 4),))
    assert first_quarter.v[1] == F(1, 4)
    assert first_quarter.x[1] == F(3, 4)
    assert first_quarter.losses[1] == F(9, 32)
    first_three_quarters = db.quadratic_trajectory(F(3, 5), (F(3, 4),))
    assert first_three_quarters.v[1] == F(3, 4)
    assert first_three_quarters.x[1] == F(1, 4)
    assert first_three_quarters.losses[1] == F(1, 32)

    for beta in (F(1, 10), F(3, 8), F(3, 5)):
        records = db.enumerate_quadratic(beta, rates, 2)
        assert len(records) == 4
        for sequence, record in records.items():
            x2 = db.quadratic_two_step_closed_form(beta, sequence[0], sequence[1])
            assert record.x[-1] == x2
            assert record.terminal_loss == x2 * x2 / 2
            assert record.losses[-1] == record.terminal_loss

    # Exact fixture values at beta = 0.6.
    rec_060 = db.enumerate_quadratic(F(3, 5), rates, 2)
    assert rec_060[(F(3, 4), F(1, 4))].terminal_loss == F("0.034453125")
    assert rec_060[(F(1, 4), F(3, 4))].terminal_loss == F("0.000703125")
    best_060 = db.best_terminal_loss_by_first_rate(F(3, 5), rates, 2)
    assert best_060[F(3, 4)] == F("0.034453125")
    assert best_060[F(1, 4)] == F("0.000703125")
    assert db.optimal_first_rates(F(3, 5), rates, 2) == (F(1, 4),)

    # The boundary is exactly 3/8, with a tie there and opposite sides around it.
    assert db.two_step_momentum_boundary() == F(3, 8)
    assert db.optimal_first_rates(F(3, 8), rates, 2) == (F(1, 4), F(3, 4))
    assert db.optimal_first_rates(F(3, 8) - F(1, 1000), rates, 2) == (F(3, 4),)
    assert db.optimal_first_rates(F(3, 8) + F(1, 1000), rates, 2) == (F(1, 4),)

    # Independent exhaustive sweep over the whole [0, 1] interval.
    for k in range(81):
        beta = F(k, 80)
        best = db.best_terminal_loss_by_first_rate(beta, rates, 2)
        boundary = F(3, 8)
        if beta < boundary:
            assert best[F(3, 4)] < best[F(1, 4)], beta
        elif beta == boundary:
            assert best[F(3, 4)] == best[F(1, 4)], beta
        else:
            assert best[F(1, 4)] < best[F(3, 4)], beta


def test_modified_toysgd_held_out_horizon_rates_and_curvature():
    rates = (F(1, 2), F(1, 4), F(3, 4))
    records = db.enumerate_quadratic(F(1, 2), rates, 3, curvature=2, x0=3)
    assert len(records) == 27
    # Manual first update for curvature k=2: v1 = alpha * k * x0, x1=x0-v1.
    rec = db.quadratic_trajectory(F(1, 2), (F(1, 2), F(1, 4), F(3, 4)), curvature=2, x0=3)
    assert rec.v[1] == F(3)
    assert rec.x[1] == 0
    assert rec.losses[1] == 0
    assert rec.terminal_loss == 0
    assert all(r.terminal_loss >= 0 for r in records.values())
    # Independent nested-loop recurrence for the held-out curvature/x0 case.
    beta = F(1, 2)
    k = F(2)
    x0 = F(3)
    manual = {}
    for seq in product(rates, repeat=3):
        x = x0
        v = F(0)
        for alpha in seq:
            v = beta * v + alpha * k * x
            x = x - v
        manual[seq] = k * x * x / 2
    assert manual == {seq: rec.terminal_loss for seq, rec in records.items()}
    best_all = min(manual.values())
    expected_first = tuple(
        rate for rate in rates
        if any(manual[seq] == best_all and seq[0] == rate for seq in manual)
    )
    assert db.optimal_first_rates(F(1, 2), rates, 3, curvature=2, x0=3) == expected_first

    with pytest.raises(db.KernelError):
        db.enumerate_quadratic(F(1, 2), (), 2)
    with pytest.raises(db.KernelError):
        db.enumerate_quadratic(F(1, 2), rates, 0)
    with pytest.raises(db.KernelError):
        db.quadratic_trajectory(F(1, 2), (F(0),))
    with pytest.raises(db.KernelError):
        db.quadratic_trajectory(F(1, 2), (F(1, 2),), curvature=0)
