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
