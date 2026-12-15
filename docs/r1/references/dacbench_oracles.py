"""Exact preflight calculations for a DACBench study. Python 3.9+, no packages.

Run python3 dacbench_oracles.py. This program does not import DACBench, train an
agent or use any project data. It evaluates three mathematical models.

* LeadingOnes follows the (1+1) RLS convention with a uniform unobserved suffix.
  See Biedenkapp et al. https://arxiv.org/abs/2202.03259
* OneMax changes the fitness function. It is an extension, not a native
  DACBench TheoryBenchmark option. See https://arxiv.org/abs/1904.07818
* The quadratic example uses a deterministic, discrete, scalar adaptation of
  ToySGD's update. Its two-step terminal loss is the objective.

For RLS the main endpoint is expected terminal fitness after h mutations.
The reference tables below are computed before rounding using fractions.
Each policy sees n, the current fitness, the allowed radii, and the budget.
The solver handles ties as sets. No penalty is charged for ties.
"""

from fractions import Fraction as F
from itertools import combinations, product
from math import comb


def transition(task, n, i, r):
    """Distribution of next incumbent fitness. Mutation flips r distinct bits."""
    if task not in ("LO", "OM") or not (0 <= i < n and 1 <= r <= n):
        raise ValueError((task, n, i, r))
    if task == "LO":
        # Strict improvement requires flipping the first zero but no earlier bit.
        # Conditional on improvement the new suffix consists of unbiased bits.
        p = F(comb(n - i - 1, r - 1), comb(n, r))
        out = {j: p / 2 ** (j - i - int(j == n)) for j in range(i + 1, n + 1)}
    else:
        # m is the number of zeros flipped. Gain is 2*m-r if positive.
        out = {
            i + 2 * m - r: F(comb(n - i, m) * comb(i, r - m), comb(n, r))
            for m in range(1 + r // 2, min(n - i, r) + 1)
        }
    out[i] = 1 - sum(out.values(), F(0))
    assert min(out.values()) >= 0 and sum(out.values()) == 1
    return {j: p for j, p in out.items() if p}


def argmax(q):
    best = max(q.values())
    return tuple(r for r in q if q[r] == best)


def solve(task, n, radii, horizon):
    """Return one-step-optimal actions and all exact finite-horizon Q tables.

    tables[h-1][i][r] is the expected final fitness for first action r at
    fitness i with h decisions left and optimal continuation. A value gap
    is max(q.values()) - q[r]. The optimum n is absorbing.
    """
    if horizon < 1 or 1 not in radii:
        raise ValueError("Use a positive horizon and include radius 1")
    kernels = [{r: transition(task, n, i, r) for r in radii} for i in range(n)]
    v = list(map(F, range(n + 1)))
    tables = []
    for _ in range(horizon):
        q = [{r: sum(p * v[j] for j, p in row.items())
              for r, row in state.items()} for state in kernels]
        tables.append(q)
        v = [max(row.values()) for row in q] + [F(n)]
    return [argmax(q) for q in tables[0]], tables


def mean_runtime(task, n, radii, greedy=False):
    """Uncapped mutations to the optimum from a uniform random bit string.

    This is a separate endpoint. For a greedy tie, choose the faster
    action under the same greedy continuation. Exclude the initial evaluation.
    """
    t = [F(0)] * (n + 1)
    for i in reversed(range(n)):
        costs, drift = {}, {}
        for r in radii:
            row = transition(task, n, i, r)
            p = 1 - row.get(i, F(0))
            if p:
                costs[r] = (1 + sum(w * t[j] for j, w in row.items() if j > i)) / p
                drift[r] = sum(w * (j - i) for j, w in row.items())
        t[i] = min(costs[r] for r in (argmax(drift) if greedy else costs))
    if task == "LO":
        return sum(t[i] / 2 ** (i + 1) for i in range(n))
    return sum(t[i] * comb(n, i) for i in range(n)) / 2 ** n


def quadratic(beta):
    """Four sequences from x=1, v=0 with f=x^2/2 and correct initial gradient."""
    results = {}
    for pair in product((F(1, 4), F(3, 4)), repeat=2):
        x, v = F(1), F(0)
        losses = []
        for alpha in pair:
            v = beta * v + alpha * x
            x -= v
            losses.append(x * x / 2)
        results[pair] = tuple(losses)
    return results


def validate_kernels(n=6):
    """Check both formulas against enumeration of all bit strings and flip sets."""
    for task in ("LO", "OM"):
        def fitness(bits):
            if task == "OM":
                return sum(bits)
            return bits.index(0) if 0 in bits else n
        for r in range(1, n + 1):
            counts = [{} for _ in range(n)]
            for x in product((0, 1), repeat=n):
                i = fitness(x)
                if i == n:
                    continue
                for flip in combinations(range(n), r):
                    y = list(x)
                    for k in flip:
                        y[k] ^= 1
                    j = max(i, fitness(y))
                    counts[i][j] = counts[i].get(j, 0) + 1
            for i, row in enumerate(counts):
                empirical = {j: F(c, sum(row.values())) for j, c in row.items()}
                assert empirical == transition(task, n, i, r)


def main():
    validate_kernels()
    print("Both transition kernels match exhaustive enumeration for n=6.")
    radii = (1, 2, 4, 8, 16)
    for n, actions in [(50, radii), (10, tuple(range(1, 11))),
                       (20, tuple(range(1, 21)))]:
        for task in ("LO", "OM"):
            myopic, tables = solve(task, n, actions, 40)
            if task == "LO" and n == 50:
                print("LO, n=50. Optimal radii by interval of current fitness")
                start = 0
                for i in range(1, n + 1):
                    if i == n or myopic[i] != myopic[start]:
                        print(f"  {start:2d}..{i-1:2d} -> {myopic[start]}")
                        start = i
            # A strict reversal excludes every optimal one-step action.
            for h in (2, 3, 5, 10, 20, 40):
                reversals = [i for i, q in enumerate(tables[h-1])
                             if set(myopic[i]).isdisjoint(argmax(q))]
                print(f"{task} n={n}, h={h}, strict reversal levels: {reversals}")
                if task == "LO" or n == 50:
                    assert not reversals
            if task == "OM" and n == 10:
                q = tables[1][4]
                assert myopic[4] == (10,) and argmax(q) == (8,)
                assert q[8] == F(488, 75) and q[10] == F(32, 5)
                print("OM n=10, i=4, h=2. Q(8), Q(10), gap:", q[8], q[10], q[8]-q[10])
            if n == 50:
                g = mean_runtime(task, n, actions, greedy=True)
                opt = mean_runtime(task, n, actions)
                print(f"{task} uncapped mean mutation counts: greedy {float(g):.6f}, optimal {float(opt):.6f}")
    # Adapted one-proposal screen (Paper B). The proposer draws r uniformly.
    # After payment the candidate score is exact. Keep iff it improves.
    # Both controllers see the current level. Only one sees the offered radius.
    for cost in (F(1, 50), F(1, 10), F(1, 5)):
        gains = [sum((j - 4) * p for j, p in transition("LO", 50, 4, r).items())
                 for r in (1, 8)]
        informed = sum(max(F(0), gain - cost) for gain in gains) / 2
        blind = max(F(0), sum(gains) / 2 - cost)
        print("LO screen: price", float(cost), "gross gains", list(map(float, gains)),
              "value of observing r", float(informed - blind))
        assert (informed > blind) == (cost == F(1, 10))
    for beta in (F(1, 10), F(3, 8), F(3, 5)):
        data = quadratic(beta)
        best = min(v[1] for v in data.values())
        first = {pair[0] for pair, losses in data.items() if losses[1] == best}
        print(f"Quadratic beta={beta}, optimal first learning rates: {sorted(map(float,first))}")
        for pair, (l1, l2) in data.items():
            print(tuple(map(float, pair)), "L1", float(l1), "L2", float(l2))
        if beta == F(3, 5):
            assert min(loss[1] for pair, loss in data.items() if pair[0] == F(3, 4)) == 49 * best
        if beta == F(3, 8):
            assert len(first) == 2


if __name__ == "__main__":
    main()
