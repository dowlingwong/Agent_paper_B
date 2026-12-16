"""LeadingOnes B, v1.1. Engineering checks and prediction only. No scoring or release."""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import os
import platform
import random
import sys
import subprocess
import shutil
from pathlib import Path

import numpy as np
import scipy
from scipy import linalg
from threadpoolctl import threadpool_info

from r1.c3 import dacbench as db

THREADS = ("VECLIB_MAXIMUM_THREADS", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")
STREAMS = ("suffix", "offer", "mask")
FIT = ((10, 20, 50), ((1, 4), (1, 8)))
EVAL = ((16, 32), ((1, 3), (2, 7)))
TERMS = tuple(t for deg in range(4) for t in itertools.combinations_with_replacement(range(3), deg))
ROOT = Path(__file__).resolve().parents[2]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def encode(record):
    return (json.dumps(record, sort_keys=True, allow_nan=False, separators=(",", ":")) + "\n").encode()


def runtime():
    require(sys.implementation.name == "cpython" and sys.version_info[:3] == (3, 14, 5), "CPython 3.14.5 required")
    require(all(os.environ.get(k) == "1" for k in THREADS), "set all thread limits before import")
    require(sys.flags.optimize == 0, "use normal Python checks")
    pools = [lib for lib in threadpool_info() if lib["user_api"] == "blas"]
    require(all(lib["num_threads"] == 1 for lib in pools), "multi-threaded BLAS")
    require(pools or sys.platform == "darwin", "cannot identify host BLAS")
    blas = [dict(name=lib["internal_api"], version=lib["version"], binary=sha(lib["filepath"]))
            for lib in pools]
    return dict(blas=blas, python=sys.version.split()[0], numpy=np.__version__, scipy=scipy.__version__,
                os=platform.platform(), host_sha256=hashlib.sha256(platform.node().encode()).hexdigest(),
                lapack=sha(linalg.lapack._flapack.__file__), python_sha256=sha(sys.executable),
                prng=sha(random.__file__), solver="DGELSD", threads={k: 1 for k in THREADS})


def grid(spec):
    lengths, lists = spec
    return tuple((n, a, i) for n in lengths for a in lists for i in range(n))


def seed(split, cell, root, repeat, stream, step=0):
    key = f"dac-v11/B/screen/{split}/{cell}/{root}/{repeat}/{stream}/{step}"
    return int.from_bytes(hashlib.sha256(key.encode()).digest()[:8], "big") & ((1 << 63) - 1)


def allocation():
    for split, spec, repeats in (("fit", FIT, 32), ("evaluation", EVAL, 1)):
        for repeat in range(repeats):
            for cell in range(len(grid(spec))):
                for root in range(512):
                    for stream in STREAMS:
                        yield seed(split, cell, root, repeat, stream)
    for step in range(10000):
        yield seed("interval", 0, 0, 0, "bootstrap", step)


def exclusions():
    from r1.c3 import d3_analysis as d3, d3_verify_namespaces as verify, d3c_namespaces as ns
    checked = ns.check_d3c_namespaces()
    require(checked["registry"]["sha256"] == "e1f57ddd7d4c627fcbf9e5548b169efd4f890e8708a56c75b5461b5179fdc733"
            and checked["extension"]["sha256"] == "de958af79eb73647f795305bcfe5a309ef55116fafc1d6f2cb25eeb7a2cdc68f",
            "registry changed, reconcile assignments")
    ranges = [(a, b) for _, a, b in ns._registry_ranges(json.loads(ns.REGISTRY_PATH.read_text()),
                                                        json.loads(ns.EXTENSION_PATH.read_text()))]
    require(len(ranges) == 81, "incomplete registry")
    # Conservative closed envelopes also cover sparse D.3 verify and sweep blocks.
    for table in (checked["reserved"], checked["blocks"], d3.check_namespaces()["d3_blocks"]):
        ranges.extend((lo, hi + 1) for lo, hi, count in table.values())
    v = verify.check_verify_namespaces()
    return ranges + [(v["min_seed"], v["max_seed"] + 1), (d3.BOOT_SEED, d3.BOOT_SEED + 1)]


def check_seeds(values, ranges):
    values.sort()
    require(len(values) and not np.any(values[1:] == values[:-1]), "seed collision")
    for lo, hi in ranges:
        require(0 <= lo < hi and values.searchsorted(lo) == values.searchsorted(hi), "reserved seed overlap")


def ledger():
    bounds = exclusions()
    values = np.fromiter(allocation(), dtype=">u8")
    require(len(values) == 8021776, "incomplete ledger")
    digest = hashlib.sha256(values).hexdigest()
    check_seeds(values, bounds)
    return dict(sha256=digest, records=len(values), encoding="uint64 big endian, generator order",
                reserved_ranges=len(bounds), collisions=0, narrowing=False, minimum=int(values[0]))


def draw_mask(n, radius, draw):
    db.check_radius(n, radius)
    perm = list(range(n))
    for k in range(radius):
        offset = draw(n - k)
        require(type(offset) is int and 0 <= offset < n - k, "bad bounded draw")
        j = k + offset
        perm[k], perm[j] = perm[j], perm[k]
    return tuple(sorted(perm[:radius]))


def step(task, bits, radii, action, remaining, draw=None, *, mask=None):
    """Private simulator transition. None means no evaluation at absorption or exhaustion."""
    n = len(bits)
    radius, = db.action_radii((action,), radii, n)
    require(type(remaining) is int and remaining >= 0, "invalid budget")
    old = db.fitness(task, bits)
    if old == n or remaining == 0:
        return None
    require((mask is None) != (draw is None), "provide one source of positions")
    if mask is None:
        mask = draw_mask(n, radius, draw)
    require(len(mask) == len(set(mask)) == radius and
            all(type(j) is int and 0 <= j < n for j in mask), "invalid mask")
    candidate = list(bits)
    for j in mask:
        candidate[j] ^= 1
    candidate = tuple(candidate)
    new = db.fitness(task, candidate)
    return db.RLSStep(old, new, max(old, new), tuple(sorted(mask)), candidate,
                      candidate if new >= old else tuple(bits))


def initial(n, draw, score=None):
    """Unconditional fair initialization, or the LO string conditional on score."""
    db.check_score(n, 0 if score is None else score)
    prefix = () if score is None else (1,) * score + (0,) * int(score < n)
    tail = tuple(draw(2) for _ in range(n-len(prefix)))
    require(all(type(b) is int and b in (0, 1) for b in tail), "invalid bit")
    return prefix + tail


def trial(split, cell, root, repeat, spec):
    n, radii, i = spec
    suffix, offer, mask = (random.Random(seed(split, cell, root, repeat, stream)) for stream in STREAMS)
    bits = initial(n, suffix.randrange, i)
    action = offer.randrange(2)
    result = step("LO", bits, radii, action, 1, mask.randrange)
    return n, i, radii[action], result.retained_score - i


def features(n, i, r):
    x = (1/n, i/n, r/n)
    return [math.prod(x[k] for k in term) for term in TERMS]


def fit(rows):
    data = np.asarray(list(rows), dtype=np.float64)
    require(data.ndim == 2 and data.shape[1] == 4 and len(data) >= len(TERMS), "insufficient fit rows")
    x = np.asarray([features(*row[:3]) for row in data], dtype=np.float64) / math.sqrt(len(data))
    y = data[:, 3] / math.sqrt(len(data))
    penalty = np.eye(len(TERMS), dtype=np.float64)[1:] * 1e-3
    def solve(a, b):
        coef, _, rank, s = linalg.lstsq(a, b, cond=1e-14, lapack_driver="gelsd")
        require(np.isfinite(s).all() and np.isfinite(coef).all(), "nonfinite fit")
        condition = float(s[0]/s[-1]) if rank == len(TERMS) else "infinity"
        return coef, dict(rank=int(rank), condition=condition)
    _, before = solve(x, y)
    coef, after = solve(np.vstack((x, penalty)), np.append(y, np.zeros(len(penalty))))
    require(after["rank"] == len(TERMS), "deficient augmented rank")
    return dict(before=before, after=after, coefficients=coef.tolist(),
                training_sha256=hashlib.sha256(data.astype(">f8")).hexdigest())


def forecast(model, n, radii, i):
    """Price independent. No offer index, hidden draw or seed enters the paired forecasts."""
    db.check_score(n, i)
    require(len(db.normalize_radii(radii, n)) == 2 and i < n, "invalid offer")
    raw = [float(np.dot(features(n, i, r), model["coefficients"])) for r in radii]
    require(all(map(math.isfinite, raw)), "nonfinite forecast")
    clipped = [min(n-i, max(0.0, x)) for x in raw]
    return dict(raw=raw, informed=[format(x, ".12f") for x in clipped],
                context=format(sum(clipped)/2, ".12f"))


def prediction_rows(repeat, model, cells):
    for cell, (n, radii, i) in enumerate(cells):
        offered = forecast(model, n, radii, i)
        mirror = forecast(model, n, radii[::-1], i)
        require(offered["context"] == mirror["context"] and offered["informed"] == mirror["informed"][::-1],
                "order-sensitive forecasts")
        yield encode(dict(repeat=repeat, cell=cell, n=n, radii=radii, i=i, **offered))


def _write_refits(fits, predictions, raw, training, target, repeats, count, split):
    rows = 0
    for repeat in range(repeats):
        def samples():
            for cell, spec in enumerate(training):
                for root in range(count):
                    sample = trial(split, cell, root, repeat, spec)
                    raw.write(encode([repeat, cell, root, *sample]))
                    yield sample
        model = fit(samples())
        require(model["before"]["rank"] < len(TERMS), "unexpected design rank")
        fits.write(encode(dict(repeat=repeat, **model)))
        for row in prediction_rows(repeat, model, target):
            predictions.write(row)
            rows += 1
    require(rows == len(target) * repeats, "incomplete predictions")
    return rows


def write_predictions(directory, *, approved_runtime, approved_ledger):
    """Fit-only entry for the authorized operator. Caller owns approval and exclusive attempt admission.

    There is no CLI for this operation. Never invoke as a preflight. This layer cannot approve,
    publish, score, retry or read any outcomes. Preserve partial attempts on every exception.
    """
    info = runtime()
    require(info == approved_runtime, "runtime drift")
    seeds = ledger()
    require(seeds == approved_ledger, "seed drift")
    folder = Path(directory)
    require(folder.is_absolute() and folder.resolve() == folder and not folder.is_relative_to(ROOT),
            "require an external, absolute, unaliased seal path")
    folder.mkdir(mode=0o700, exist_ok=False)
    files = [folder / f for f in ("fits.jsonl", "screen.jsonl", "training.jsonl")]
    with files[0].open("xb") as fits, files[1].open("xb") as predictions, files[2].open("xb") as raw:
        rows = _write_refits(fits, predictions, raw, grid(FIT), grid(EVAL), 32, 512, "fit")
    require(rows == 3072, "wrong cell coverage")
    manifest = dict(rows=rows, offers=2621440, runtime=info, seeds=seeds,
                    files={f.name: sha(f) for f in files})
    with (folder / "prediction-receipt.json").open("xb") as receipt:
        receipt.write(encode(manifest))
    return manifest


def qualify():
    """Only engineering keys on development lengths. No validation map or fitted study."""
    info = runtime()
    cells = grid(FIT)
    m = fit(trial("engineering", cell, root, 0, spec) for cell, spec in enumerate(cells) for root in range(8))
    require(m["before"]["rank"] < len(TERMS), "expected cubic dependence")
    payload = b"".join(prediction_rows(0, m, cells))
    return dict(runtime=info, engineering_rows=len(cells)*8, before=m["before"], after=m["after"],
                dev_sha256=hashlib.sha256(payload).hexdigest())


def host_packet(reserved_bytes):
    """Emit measured properties for the unsigned manifest. No secrets, assignments or file creation."""
    require(type(reserved_bytes) is int and reserved_bytes >= 0, "missing outstanding storage reservations")
    base = Path("/work/dwong/paperb")
    require(base.resolve() == base and base.is_dir() and os.access(base, os.W_OK), "unconfirmed output root")
    free = shutil.disk_usage(base).free
    require(free >= reserved_bytes + (1 << 30) + (5 << 30), "insufficient storage")
    require(platform.node().split(".")[0] == "deepthought2", "wrong candidate host")
    def git(*args):
        return subprocess.check_output(["git", "--no-optional-locks", *args], cwd=ROOT)
    commit = git("rev-parse", "--verify", "HEAD").decode().strip()
    inputs = ["r1/c3/" + name + ".py" for name in ("dacbench_screen", "dacbench", "d3_analysis",
              "d3c_namespaces", "d3_verify_namespaces", "p3_split", "analysis_guard")]
    inputs += ["r1/tests/test_dacbench_screen.py", "r1/tests/test_dacbench_kernels.py",
               "paperC/seeds/registry_v1.json", "paperC/seeds/registry_e2_extension_v1.json"]
    pins = {}
    for rel in inputs:
        file = ROOT / rel
        require(file.resolve() == file and git("show", commit + ":" + rel) == file.read_bytes(),
                "dirty or aliased input " + rel)
        pins[rel] = sha(file)
    require(git("rev-parse", "HEAD").decode().strip() == commit, "source changed")
    return dict(status="UNSIGNED", source_commit=commit, source_sha256=pins,
                measured_free=free, outstanding_bytes=reserved_bytes,
                seal_template=str(base / "dacbench_b_cpu_v1/<manifest-sha256>/attempt-01"),
                qualification=qualify(), ledger=ledger())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("check", choices=["qualify", "ledger", "host"])
    parser.add_argument("--outstanding-bytes", type=int)
    args = parser.parse_args()
    if args.check == "host":
        result = host_packet(args.outstanding_bytes)
    else:
        require(args.outstanding_bytes is None, "reservations apply only to host")
        result = qualify() if args.check == "qualify" else ledger()
    print(encode(result).decode(), end="")


if __name__ == "__main__":
    main()
