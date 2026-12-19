# CPU accounting · compute/20261219-69 reference v2 and v3 (Mac CPU)

All runs are Mac CPU, Python 3.14.5, exact `fractions.Fraction`; no remote job, host
session, new data collection, B resource or paid call. CPU-s below are process CPU time
unless noted.

| Task / run | Command / script | CPU-s | Wall-s | Record |
|---|---|---:|---:|---|
| `compute/20261219-67` addendum 1 | `python3 -B check_67_add1.py` (accepted) | **52.09** | not recorded in report | earlier task, separate |
| `compute/20261219-69` addendum 3 | `python3 -B design_69_add3.py` (accepted) | **146.97** | 150.20 | earlier task, separate (`time -p`: user 146.50, sys 0.52) |
| `compute/20261219-69` addendum 5 | `python3 -B make_reference_v2.py` (accepted v2) | **192.4239** | 195.8388 | v2 run log; separate from the two earlier tasks |
| `compute/20261219-69` addendum 5 | five script-development invocations (failed before accepted output) | **not recorded** | not recorded | dict-key bug; B/H/M mass double-count caught by v1 reconciliation; two metadata/serialization preservation-check bugs; Path JSON-log bug after JSON was written. None published; no per-run timer output survived in the saved logs |
| `compute/20261219-69` addendum 7 | `python3 -B make_reference_v3.py` (accepted v3) | **2.1384** | 2.6589 | this run (`/usr/bin/time -p`: user 2.05, sys 0.12, real 2.70); one v3 run, no failed/development v3 invocation |

- **v2 accepted run:** 192.4239 CPU-s process time (195.8388 s wall), separate from
  `-67` add. 1 (52.09 CPU-s) and `-69` add. 3 (146.97 CPU-s). The five v2
  development/failed invocations are listed by cause above; their CPU-s were not captured
  in the surviving records and are reported as unrecorded rather than estimated.
- **v3 run:** **2.1384 CPU-s** process time (2.6589 s wall), recorded in `run_log.txt` and
  `v3_verification.json`.
- **v3 cap:** 10 CPU-minutes cumulative = 600 CPU-s. Cumulative v3 accepted runs:
  **2.1384 CPU-s (0.03564 CPU-min)**; remaining within the v3 cap: **597.8616 CPU-s**
  (9.96436 CPU-min). No failed v3 run occurred.
- **All listed accepted reference/check runs** (v1-era `-67` add. 1, `-69` add. 3,
  v2, v3) sum to 52.09 + 146.97 + 192.4239 + 2.1384 = **393.6223 CPU-s** (6.560372 CPU-min),
  kept separate from the v3 10 CPU-min cap and from the unrecorded v2 development
  invocations.
