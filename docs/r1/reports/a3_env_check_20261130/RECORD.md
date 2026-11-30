# A3 T1 environment check — deepthought, 30 November 2026

**Task:** `compute/20261130-04`, the ENGINEERING check handed over by `local/20261130-11`.
**Binding:** `docs/r1/proposals/A3_T1_ENVIRONMENT_BINDING_20261130.md` at
`012f287f0f436625a60c8777a3e1509db12561f2`, sha256
`0fdec941d93bbf1c9abdd38fcabadf433733911ab5ac424ecb7bfd9aabc71625`.
**Card base:** `8af98215ef10558d3aef944ba84ffe71ff260fa3` (published; ancestor of `origin/main`).
**Host:** deepthought, account `dwong`, CPU only. **No GPU, scheduler job or label read.**
**Result: PASS.** 56 tests passed, 0 failed, 0 skipped, 0 errors; exit code 0.

## What was checked

The exact command block in the binding was executed on a fresh clone of the binding base. It checks
the A3 CPU runtime used by the T1 fit path (`r1/c3/arms_freeze.py`), not the fitting itself:

| Binding pin | Observed |
|---|---|
| Interpreter `/work/dwong/arms_t0_20261123/venv/bin/python`, CPython 3.13.15 | **matches**; `sys.version_info` 3.13.15 |
| Resolved binary `/ceph/dwong/r1_prepare_20261025/python/cpython-3.13.15-linux-x86_64-gnu/bin/python3.13` | **matches** (asserted in `runtime.json`); binary sha256 `ce20f82411f2b0ccdf3e2212ca62303519521d73d25178588f1a9c8d4935c866` |
| Eight-package freeze sha256 `e536366970176cddbc297b23bcf13601f39a55bac4695b1f9fabe23f66d685a5` | **matches**; `pip freeze` byte-identical to the Run I freeze |
| NumPy 2.4.4, SciPy 1.17.1, scikit-learn 1.8.0, LightGBM 4.7.0 | **matches**, and all import from the Run I venv prefix |
| `r1/c3/arms_freeze.py` sha256 `2676cff80a52f727d9a30576124956010d22836e08663ef76cadeb1b12c18ecd` | **matches** |
| `r1/c3/arms.py` sha256 `4af42c4330e6c9d2ae727c40afa75e13b94786bfa16811b5a8d2344c3b3c8254` | **matches** |
| `r1/tests/test_c3_arms_freeze.py` sha256 `46d935f33f86f3ec290e236fad75728963e26911f98f8bc50ab17f2b5d2ff93d` | **matches** |

The test-only tools were staged separately from the Run I venv: pytest 9.2.0 with iniconfig 2.3.1,
packaging 26.4, pluggy 1.7.0 and Pygments 2.21.0 in
`/work/dwong/a3_env_check_20261130/support`, installed offline from the wheels whose hashes are in
`wheels.sha256`. The Run I venv was not modified; its freeze still equals the published 8-package
freeze after the run.

## Execution

- Fresh clone: `/work/dwong/a3_env_check_20261130/repo`, `HEAD = 8af98215e`, tracked files clean
  (`git status --porcelain --untracked-files=no` empty), `git merge-base --is-ancestor 8af98215e
  origin/main` true at the run.
- Command: the binding block verbatim, saved as `run_check.sh`
  (sha256 `f0f42537b20409cabb06fcd7374acbf860929f4bb86b8b81ebec6d9804b13d64`).
- Receipt root: a fresh `/work/dwong/a3_env_check_20261130/receipt`.
- Thread settings: `OMP/MKL/OPENBLAS/NUMEXPR_NUM_THREADS=1`, `CUDA_VISIBLE_DEVICES=`,
  `PYTHONPATH` unset for the frozen-runtime step and set only to the separate support directory for
  the import and pytest steps, `PYTHONDONTWRITEBYTECODE=1`, `PYTHONNOUSERSITE=1`,
  `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`.
- Host at start: 40 logical CPUs, affinity 0–39, load `0.99 / 0.61 / 0.45`, 457 GiB available RAM;
  `/work` 864 GiB free, `/ceph` 332 TiB free (`host.txt`).
- Exit: `0` (`check.rc`), stderr empty (`check.err`), stdout `check.out`.

## Tests

`pytest.txt`:

```
........................................................                 [100%]
56 passed in 35.46s
```

No skip marker appears, and the read-only collection (`collect.txt`) lists exactly the same 56 node
IDs. The cases named by the binding cover:

| Covered behaviour | Test |
|---|---|
| fit, selection, calibration and prediction | `test_freeze_a3_selects_calibrates_and_predicts_every_proposal` |
| temperature calibration fit and switch | `test_temperature_calibration_fit_and_switch` |
| calibration `none` and determinism | `test_calibration_switch_none_and_determinism` |
| calibration uses primary dev audit rows; twins downweighted | `test_calibration_uses_only_primary_dev_audit_rows_and_twins_are_downweighted` |
| folds hold out their nodes | `test_fold_arm_holds_out_its_nodes` |
| training rows equal the builder's construction / refusals | `test_training_rows_equal_the_builders_construction`, `test_training_rows_refusals` |
| input paths, receipt pins and evaluation/test-row refusal | `test_load_traindev_pins_the_receipt_and_refuses_evaluation_or_test_rows`, `test_input_paths_refused` |
| artefact and entry writing | `test_write_arm_artefacts_and_entry` |

The LightGBM-backed synthetic cases are inside this module; LightGBM 4.7.0 imported from the Run I
venv (`imports.json`). No real table, label block, evaluation block or receipt was opened: the
module is synthetic as its docstring states, and no data path outside the fresh clone and the
receipt root was read.

## Captures and hashes

| File | sha256 |
|---|---|
| `code.sha256` | `b0cacf316c6e47340e7288a144601a801c85889a0eee0e7ac2ee1295aa64a258` |
| `pip-freeze.txt` | `e536366970176cddbc297b23bcf13601f39a55bac4695b1f9fabe23f66d685a5` |
| `runtime.json` | `4b97e02a1fa8a64ba3fbeb42b16885dedb0142b4b23ec1351334bce58823e7cd` |
| `imports.json` | `0ac198abe61f1066647fa903ab8248a8d1c4e788504c7252cc1f9a4f96baa792` |
| `pytest.txt` | `21900591f1906d81d71eb541b6e354e32327421925f6bc2fe4a522ea289dbe52` |
| `run_check.sh` | `f0f42537b20409cabb06fcd7374acbf860929f4bb86b8b81ebec6d9804b13d64` |

`SHA256SUMS.txt` covers every capture in this directory. The wheel hashes are in `wheels.sha256`;
the support freeze is `support-freeze.txt`.

## Decision and next step

Decided alone: the fresh clone and receipt locations, the offline wheel install into a separate
support directory, and the 1-thread library settings taken from the binding. No signed condition,
evidence request, cap or input was changed.

The environment check passes. It is an ENGINEERING receipt only: A3 fitting still awaits the three
bound train/dev releases (sweep 1, sweep 2 and the released G.5 primary table) and the stage
authority that admits T1. This receipt cannot authorize a fit, arms freeze or D.3b launch.
