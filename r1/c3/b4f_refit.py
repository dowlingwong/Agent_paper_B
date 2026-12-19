"""Prospective §4F CPU reference. No study data access or training entry point."""
import math
from numbers import Real


def _row(values):
    values = tuple(values)
    if len(values) != 12 or any(isinstance(x, bool) or not isinstance(x, Real)
                                or not math.isfinite(x) for x in values):
        raise ValueError("expected twelve finite reals")
    return tuple(map(float, values))


def distribution(values):
    p = _row(values)
    if min(p) < 0 or abs(math.fsum(p) - 1.) > 1e-12:
        raise ValueError("invalid §4F distribution")
    return p


def _log_probs(row, temperature):
    peak = max(row)
    shifted = tuple((x - peak) / temperature for x in row)
    offset = math.log(math.fsum(map(math.exp, shifted)))
    return tuple(x - offset for x in shifted)


def server_probs(logits, temperature):
    """Apply calibration once to raw logits. Dispatch validates without scaling."""
    if isinstance(temperature, bool) or not 0.05 <= temperature <= 20.:
        raise ValueError("invalid calibration temperature")
    return distribution(map(math.exp, _log_probs(_row(logits), float(temperature))))


def fit_temperature(calibration_logits, calibration_targets):
    rows = tuple(map(_row, calibration_logits))
    labels = tuple(map(distribution, calibration_targets))
    if not rows or len(rows) != len(labels):
        raise ValueError("expected paired calibration examples")

    def evaluate(t):
        try:
            loss = math.fsum(
                -math.fsum(y * lp for y, lp in zip(target, _log_probs(row, t)))
                for row, target in zip(rows, labels)
            ) / len(rows)
        except OverflowError as error:
            raise ValueError("objective overflow") from error
        if not math.isfinite(loss):
            raise ValueError("nonfinite objective")
        return loss, t

    lo, hi = math.log(.05), math.log(20.)
    ratio = (math.sqrt(5.) - 1.) / 2.
    candidates = [evaluate(.05), evaluate(20.)]
    # Recompute both points each update, even after binary64 stagnation.
    # Clamp exp roundoff to the exact closed temperature interval.
    def sample(x):
        return evaluate(min(20., max(.05, math.exp(x))))

    for _ in range(80):
        delta = ratio * (hi - lo)
        left, right = sorted((hi - delta, lo + delta))
        a, b = sample(left), sample(right)
        candidates.extend((a, b))
        if a[0] <= b[0]:
            hi = right
        else:
            lo = left
    candidates.append(sample((lo + hi) / 2.))
    return min(candidates)[1]


def schedule(n):
    """Five epochs, effective batch 16, warmup over 5% of planned updates."""
    if type(n) is not int or n < 1:
        raise ValueError("empty or invalid training set")
    steps = (n + 15) // 16
    checks = {epoch * steps + (quarter * steps + 3) // 4
              for epoch in range(5) for quarter in range(1, 5)}
    return steps, (5 * steps + 19) // 20, (0, *sorted(checks))


def validation_rps(predictions, targets):
    """Bin-zero Brier plus conditional ordinal RPS, per train.metrics."""
    rows = tuple(map(distribution, predictions))
    labels = tuple(map(distribution, targets))
    if not rows or len(rows) != len(labels):
        raise ValueError("expected paired validation examples")
    def conditional(row):
        scale = max(math.fsum(row[1:]), 1e-8)
        return tuple(v / scale for v in row[1:])

    def score(p, y):
        q, r = conditional(p), conditional(y)
        ordinal = math.fsum((math.fsum(q[:i]) - math.fsum(r[:i])) ** 2
                            for i in range(1, 11)) / 10.
        return .5 * ((p[0] - y[0]) ** 2 + (1. - y[0]) * ordinal)

    return math.fsum(score(p, y) for p, y in zip(rows, labels)) / len(rows)


def select_checkpoint(observations):
    """Consume ordered (step, RPS) starting at zero until patience two."""
    best, previous, stale = math.inf, -1, 0
    for step, score in observations:
        if (type(step) is not int or step <= previous or
                (previous == -1 and step != 0) or not math.isfinite(score)):
            raise ValueError("invalid validation history")
        previous = step
        if score < best:
            best, chosen, stale = score, step, 0
        else:
            stale += 1
            if stale == 2:
                break
    if previous == -1:
        raise ValueError("missing step zero")
    return chosen


def dispatch(prior, *args, **kwargs):
    """Call the metered K/P prior and check its as-served response before use."""
    forecast = prior.forecast(*args, **kwargs)
    distribution(forecast.probs)
    return forecast


def microbatches(n):
    """Yield (start, stop, mean-loss weight) groups, one per optimizer step."""
    steps, _, _ = schedule(n)
    for step in range(steps):
        start = 16 * step
        end = min(start + 16, n)
        yield tuple((i, min(i + 8, end), min(8, end - i) / (end - start))
                    for i in range(start, end, 8))


def initialize_fit(torch):
    """Call once per fresh isolated fit process before constructing the model."""
    import random
    import numpy as np

    random.seed(0)
    np.random.seed(0)
    torch.manual_seed(0)
    torch.set_default_dtype(torch.float32)
    torch.use_deterministic_algorithms(True)
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.allow_tf32 = False
    torch.backends.cuda.matmul.allow_tf32 = False
