# A3 CPU environment binding for the T1 arms

Engineering handoff `local/20261130-11` → `compute/20261130-04`.
Published code base `8af98215ef10558d3aef944ba84ffe71ff260fa3`.
The environment check uses synthetic fixtures. A3 fitting remains pending the
published T1 train/dev receipt and reviewed three-source training bindings.

## Check on deepthought

Use CPU on `deepthought` as `dwong`, with one thread per numerical library.
Retain at least ten free logical CPUs under the existing shared-host rules.
Reuse the separate A3 venv from the accepted
[Run I](../reports/arms_a3_20261123/RUN_I.md), with the
[environment record](../reports/arms_a3_20261123/ENVIRONMENT.md) and
[exact package freeze](../reports/arms_a3_20261123/ENVIRONMENT_pip_freeze.txt).

| Pin | Value |
|---|---|
| Interpreter | `/work/dwong/arms_t0_20261123/venv/bin/python`, CPython 3.13.15 |
| Expected resolved binary | `/ceph/dwong/r1_prepare_20261025/python/cpython-3.13.15-linux-x86_64-gnu/bin/python3.13` |
| Fit packages | NumPy 2.4.4, SciPy 1.17.1, scikit-learn 1.8.0, LightGBM 4.7.0 |
| Run I eight-package freeze SHA-256 | `e536366970176cddbc297b23bcf13601f39a55bac4695b1f9fabe23f66d685a5` |
| A3 fit CLI `r1/c3/arms_freeze.py` SHA-256 | `2676cff80a52f727d9a30576124956010d22836e08663ef76cadeb1b12c18ecd` |
| Priors `r1/c3/arms.py` SHA-256 | `4af42c4330e6c9d2ae727c40afa75e13b94786bfa16811b5a8d2344c3b3c8254` |
| `r1/tests/test_c3_arms_freeze.py` SHA-256 | `46d935f33f86f3ec290e236fad75728963e26911f98f8bc50ab17f2b5d2ff93d` |

Run from the check checkout with Bash. Use the exact commit above, a fresh
`A3_CHECK_ROOT` path for the receipt, and an absolute `A3_TEST_SUPPORT` path
containing pytest 9.2.0 and its test-only dependencies. Stage those test tools
in a separate directory compatible with CPython 3.13 and retain their package
and wheel hashes in the receipt. Keep model packages in the Run I venv. The
check includes import provenance and the LightGBM-backed synthetic cases.

```bash
set -euo pipefail
test "$(hostname -s)" = deepthought
test "$(id -un)" = dwong
git fetch origin
base=8af98215ef10558d3aef944ba84ffe71ff260fa3
git merge-base --is-ancestor "$base" origin/main
test "$(git rev-parse HEAD)" = "$base"
test -z "$(git status --porcelain --untracked-files=no)"
: "${A3_CHECK_ROOT:?set a fresh receipt path}"
: "${A3_TEST_SUPPORT:?set a separate pytest support path}"
case "$A3_TEST_SUPPORT" in /*) ;; *) exit 2 ;; esac
PY=/work/dwong/arms_t0_20261123/venv/bin/python
export PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export CUDA_VISIBLE_DEVICES=
unset PYTHONPATH
umask 077
mkdir -m 700 "$A3_CHECK_ROOT"
mkdir -m 700 "$A3_CHECK_ROOT/tmp"
export TMPDIR="$A3_CHECK_ROOT/tmp"
sha256sum r1/c3/arms_freeze.py r1/c3/arms.py r1/tests/test_c3_arms_freeze.py \
  | tee "$A3_CHECK_ROOT/code.sha256"
"$PY" -B -m pip freeze > "$A3_CHECK_ROOT/pip-freeze.txt"
cmp "$A3_CHECK_ROOT/pip-freeze.txt" docs/r1/reports/arms_a3_20261123/ENVIRONMENT_pip_freeze.txt
"$PY" -B - <<'PY' | tee "$A3_CHECK_ROOT/runtime.json"
import hashlib
import json
import os
import platform
import sys
from importlib.metadata import distribution
from pathlib import Path

assert sys.version_info[:3] == (3, 13, 15), sys.version
prefix = Path("/work/dwong/arms_t0_20261123/venv")
assert Path(sys.prefix).resolve() == prefix.resolve(), sys.prefix
binary = Path(sys.executable).resolve(strict=True)
assert str(binary) == (
    "/ceph/dwong/r1_prepare_20261025/python/cpython-3.13.15-linux-x86_64-gnu/bin/python3.13"
), binary
freeze = Path("docs/r1/reports/arms_a3_20261123/ENVIRONMENT_pip_freeze.txt")
raw = freeze.read_bytes()
assert hashlib.sha256(raw).hexdigest() == (
    "e536366970176cddbc297b23bcf13601f39a55bac4695b1f9fabe23f66d685a5"
)
pins = dict(line.split("==", 1) for line in raw.decode().splitlines())
for package, expected in pins.items():
    installed = distribution(package)
    assert installed.version == expected, (package, installed.version, expected)
    assert Path(installed.locate_file("")).resolve().is_relative_to(prefix.resolve()), package
print(json.dumps({
    "hostname": platform.node(),
    "cpu_affinity": sorted(os.sched_getaffinity(0)),
    "python": platform.python_version(),
    "interpreter": sys.executable,
    "resolved_interpreter": str(binary),
    "interpreter_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
    "package_pins": pins,
}, sort_keys=True))
PY
PYTHONPATH="$A3_TEST_SUPPORT" "$PY" -B - <<'PY' | tee "$A3_CHECK_ROOT/imports.json"
import json
import sys
from pathlib import Path

import lightgbm
import numpy
import pytest
import scipy
import sklearn

assert pytest.__version__ == "9.2.0", pytest.__version__
import_roots = {}
for module in (lightgbm, numpy, scipy, sklearn):
    origin = Path(module.__file__).resolve()
    assert origin.is_relative_to(Path(sys.prefix).resolve()), origin
    import_roots[module.__name__] = str(origin)
print(json.dumps(import_roots, sort_keys=True))
PY
PYTHONPATH="$A3_TEST_SUPPORT" "$PY" -B -m pytest -q -p no:cacheprovider -rfEs \
  r1/tests/test_c3_arms_freeze.py | tee "$A3_CHECK_ROOT/pytest.txt"
```

Check the code digests against this binding. Verify that the fit, selection,
calibration and folds cases executed and passed. Report any skips and identify
the reason. Capture the exact package freeze, hostname and affinity, numerical
library thread settings, command exit results, log hashes and review. A
mismatched or unavailable runtime leaves the environment check pending.
Record the mismatch and route a replacement binding to Local and the coordinator.
Avoid changing the A3 or shared audit venv in place.

## Fit binding after the release

On a clean published checkout after the release, re-check the environment receipt
and the A3 consumer pins. Bind `sweep1`, `sweep2` and `g5` explicitly and pass
`--release-root SOURCE=DIR --receipt SOURCE=SHA256 --table SOURCE=DIR` for each.
The accepted T0 receipt hashes are `f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1`
for sweep 1 and `de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c`
for sweep 2. Sweep 1 must use the pinned v3 features table and the FEAT-ONE
identity JSON (Run I receipt SHA-256
`039b8360e293f44632e6a55bff79d32f2b4769045c112cfa4d54a596564853df`).
Use the matching released G.5 primary table and `build.json` for the signed
tail-law binding. The `--t1` JSON records `suites`, `modes` and `d3_k6`
from the admitted primary T1 set. For the signed K = 10 run, `d3_k6` is
`false`. Use the split v2 primary population without the 1GC siblings. Set
`--calibration temperature --twin-weight mode_group --folds --primary-t0 seven`
under R1-ARMS-DECISIONS and the signed primary seven-node T0 evaluation. The
A3 fit and selection cover all eight T0 nodes plus admitted T1. The seven-node
flag controls the primary T0 fold roster. Use a fresh `--out` under a recorded
`--artefact-root` for the full fit and all declared folds.

The selected variant is decided on uncalibrated PRE-DUP dev forecasts with the
declared shared exclusions. Temperature calibration follows selection. The
reviewed fit receipt binds all three receipt and partition digests, table hashes,
toolchain, model, selection, calibration, predictions and fold records. Use the
released train/dev data only. The environment receipt alone cannot authorize a
fit, freeze or D.3b launch.
