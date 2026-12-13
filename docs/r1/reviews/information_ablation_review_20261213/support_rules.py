# Writer's occupancy model (block 1), adding two untrimmed donor rules for comparison.
import numpy as np
rng = np.random.Generator(np.random.PCG64(2026121314))
sizes = [19, 16, 29, 29, 23, 27, 38]
for classes in (1, 2):
    trip, two, three = [], [], []
    for i, n in enumerate(sizes):
        cells = 4 * (1 if i in (0, 6) else classes)
        counts = rng.multinomial(n, [1/(3*cells)] * (3*cells), 21000)
        ok = counts.reshape(-1, 4, cells//4, 3).sum(axis=2).max(axis=(1, 2)) <= 10
        c = counts[ok][:20000].reshape(-1, cells, 3)
        present = (c > 0).sum(axis=2)
        trip.append(3 * c.min(axis=2).sum(axis=1))                       # writer: trimmed triples
        two.append((c.sum(axis=2) * (present >= 2)).sum(axis=1))          # every row whose cell has >=1 other start
        three.append((c.sum(axis=2) * (present == 3)).sum(axis=1))        # every row whose cell has all 3 starts
    for name, kept in (("triples", trip), ("all rows, >=2 starts", two), ("all rows, 3 starts", three)):
        rows = np.sum(kept, axis=0); full = np.min(kept, axis=0) > 0
        print(classes, f"{name:22s}", np.quantile(rows, [.05, .5, .95]), round(full.mean(), 5),
              round((full & (2*rows >= sum(sizes))).mean(), 5))
