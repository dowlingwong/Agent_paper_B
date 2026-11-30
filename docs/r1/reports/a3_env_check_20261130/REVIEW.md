# Independent review — A3 T1 environment check (`compute/20261130-04`)

**Reviewer role:** independent reviewer for the Paper B compute unit; I did not author
this unit or its record.
**Review time:** 2026-11-30 02:06 UTC.
**Branch / tip / base reviewed:** `compute-20261130-04-a3-env-check` /
`53ea02e5f8685a35dbb2593b4ff81898b83847e1` /
`8af98215ef10558d3aef944ba84ffe71ff260fa3` (delivery commit parent is the base; the
branch adds only the 15 record files).
**Binding read directly:** `docs/r1/proposals/A3_T1_ENVIRONMENT_BINDING_20261130.md`
at commit `012f287f0f436625a60c8777a3e1509db12561f2`; I recomputed its sha256 as
`0fdec941d93bbf1c9abdd38fcabadf433733911ab5ac424ecb7bfd9aabc71625`, matching the
task and the record.
**Worktree:** `.worktrees/a3-env-check-30`; local tree was clean before this review.

## Commands and remote paths inspected

### Local (this worktree)

```bash
cd docs/r1/reports/a3_env_check_20261130
shasum -a 256 -c SHA256SUMS.txt
shasum -a 256 pip-freeze.txt \
  ../arms_a3_20261123/ENVIRONMENT_pip_freeze.txt
git show 012f287f0f436625a60c8777a3e1509db12561f2:docs/r1/proposals/A3_T1_ENVIRONMENT_BINDING_20261130.md | shasum -a 256
git show 8af98215ef10558d3aef944ba84ffe71ff260fa3:r1/c3/arms_freeze.py | shasum -a 256
git show 8af98215ef10558d3aef944ba84ffe71ff260fa3:r1/c3/arms.py | shasum -a 256
git show 8af98215ef10558d3aef944ba84ffe71ff260fa3:r1/tests/test_c3_arms_freeze.py | shasum -a 256
git diff --name-status 8af98215ef10558d3aef944ba84ffe71ff260fa3..HEAD
```

I also (a) extracted the binding's fenced `bash` block, removed blank lines, and diffed it
against `run_check.sh`; (b) verified `check.out` is the exact concatenation of
`code.sha256` + `runtime.json` + `imports.json` + `pytest.txt`; and (c) checked every
`collect.txt` node ID against the 38 test functions defined in the test module.

### Remote (`ssh -o BatchMode=yes dwong@deepthought`, read-only, no sudo, no re-run of the check)

Paths inspected:

- `/work/dwong/a3_env_check_20261130/{repo,receipt,logs,support,wheels}`
- `/work/dwong/arms_t0_20261123/venv`
- `/ceph/dwong/r1_prepare_20261025/python/cpython-3.13.15-linux-x86_64-gnu/bin/python3.13`

Read-only commands used: `hostname -s`, `id -un`, `git rev-parse`, `git status`,
`git merge-base --is-ancestor`, `git remote -v`, `sha256sum`, `ls`, `stat`, `find`,
`cat`, `tail`, `grep`, `wc`, a read-only `$PY -B -m pip freeze`, and one read-only
`PYTHONPATH=support $PY -B -c "import pytest; ..."` to confirm the support install's
origin. I did **not** execute `pytest`, the binding block, or any check step on
deepthought, and I made no content change to the remote tree.

## Finding-by-finding table

| # | Finding | Evidence | Result |
|---|---|---|---|
| 1 | Record checksum manifest verifies byte for byte | `shasum -a 256 -c SHA256SUMS.txt` in the record dir: all 15 listed files `OK`, RC 0. `SHA256SUMS.txt` does not list itself, which is expected. | PASS |
| 2 | Binding identity | Binding commit `012f287f…`; recomputed sha256 `0fdec941d93bbf1c9abdd38fcabadf433733911ab5ac424ecb7bfd9aabc71625`. | PASS |
| 3 | Code hashes match the binding | At base `8af98215` and in the worktree: `arms_freeze.py` `2676cff8…c18ecd`; `arms.py` `4af42c43…c3c8254`; `test_c3_arms_freeze.py` `46d935f3…2b5d2ff93d`. Remote clone files hash identically. | PASS |
| 4 | CPython version and resolved binary | `runtime.json` says CPython 3.13.15, interpreter `/work/dwong/arms_t0_20261123/venv/bin/python`, resolved binary `/ceph/dwong/r1_prepare_20261025/python/cpython-3.13.15-linux-x86_64-gnu/bin/python3.13`. Remote `sys.version` is `3.13.15`; `readlink -f` gives the expected `/ceph/…/python3.13`. | PASS |
| 5 | Interpreter sha256 | Record/`runtime.json`: `ce20f82411f2b0ccdf3e2212ca62303519521d73d25178588f1a9c8d4935c866`; remote `sha256sum` of the resolved binary gives the same. | PASS |
| 6 | Eight-package freeze | `pip-freeze.txt` sha256 = `e536366970176cddbc297b23bcf13601f39a55bac4695b1f9fabe23f66d685a5`, byte-identical to `docs/r1/reports/arms_a3_20261123/ENVIRONMENT_pip_freeze.txt` (same hash); exactly eight packages. | PASS |
| 7 | Four fit-package versions | NumPy 2.4.4, SciPy 1.17.1, scikit-learn 1.8.0, LightGBM 4.7.0 in `runtime.json`; `imports.json` shows all four importing from the Run I venv prefix. | PASS |
| 8 | Host, account, CPU | `host.txt`/`runtime.json`: `deepthought`, `dwong`, affinity 0–39 (40 logical CPUs), load 0.99/0.61/0.45; `/work` 864 GiB and `/ceph` 332 TiB free. | PASS |
| 9 | Fresh clone at the binding base | Remote `/work/dwong/a3_env_check_20261130/repo` is detached at `8af98215ef10558d3aef944ba84ffe71ff260fa3`; `git status --porcelain --untracked-files=no` count 0; `git merge-base --is-ancestor 8af98215 origin/main` = YES. `origin/main` is currently `4facbb96a`, so the pinned base is an ancestor, not a stale check-out relative to the binding. | PASS |
| 10 | Receipt/log files exist and hash-equal the record copies | Remote `receipt/code.sha256` `b0cacf31…`; `imports.json` `0ac198ab…`; `pip-freeze.txt` `e5363669…`; `pytest.txt` `21900591…`; `runtime.json` `4b97e02a…`. Remote `logs/check.err` `e3b0c442…`, `check.out` `a0fa51fa…`, `check.rc` `9a271f2a…`, `collect.txt` `26c28e34…`, `host.txt` `c052c14e…`, `support-freeze.txt` `1ff455c6…`, `wheels.sha256` `bffed272…`. Every value equals the copy in the record. | PASS |
| 11 | Exit status and streams | Remote `logs/check.rc` is `0`; `logs/check.err` is 0 bytes; `logs/check.out` ends `56 passed in 35.46s`. `check.out` is also the exact concatenation of the four `tee` captures. | PASS |
| 12 | Test result, no skips/failures | `pytest.txt` is `56 passed in 35.46s`; `grep -inE 'skip|fail|error|xfail'` over `pytest.txt`/`collect.txt` returns nothing. The `-rfEs` summary has no skip/failure section. | PASS |
| 13 | Collection count | `collect.txt`: 56 unique node IDs (56 `::` lines, 1.54 s collection), all 56 defined in the 38 test functions of the module; no referenced-but-undefined and no defined-but-uncollected test. | PASS |
| 14 | Named fit/selection/calibration/folds cases executed | `collect.txt` contains `test_freeze_a3_selects_calibrates_and_predicts_every_proposal`, `test_temperature_calibration_fit_and_switch`, `test_calibration_switch_none_and_determinism`, `test_calibration_uses_only_primary_dev_audit_rows_and_twins_are_downweighted`, `test_fold_arm_holds_out_its_nodes`, the training-row/refusal cases, and the artefact/entry case. All are inside the 56. | PASS |
| 15 | Test-only support install separate from the Run I venv | Support at `/work/dwong/a3_env_check_20261130/support` contains only pytest 9.2.0, iniconfig 2.3.1, packaging 26.4, pluggy 1.7.0, Pygments 2.21.0; no NumPy/SciPy/scikit-learn/LightGBM. `PYTHONPATH=support $PY -B -c "import pytest"` gives 9.2.0 from the support directory. The Run I venv still contains the eight model packages. | PASS |
| 16 | Run I venv not mutated | Read-only `$PY -B -m pip freeze` on `/work/dwong/arms_t0_20261123/venv` hashes to `e536366970176cddbc297b23bcf13601f39a55bac4695b1f9fabe23f66d685a5`; `find … -newermt "2026-11-30 02:00:00"` returns 0 files. No package was added, removed or changed. | PASS |
| 17 | Synthetic-only inputs | The test module's docstring and code build tables/labels/evaluation rows synthetically and write only under `tmp_path`. The only real files read are committed repo artifacts, e.g. the pinned preregistration markdown, the label-free `c3_p3_split_v1.json`, `r1/scripts/configs/trackp_sft.json`, `docs/r1/PLAN.md`, `r1/c3/gate_input_builder.py`, and `arms_freeze.py` itself for hash checks. No real table, label block, evaluation block or receipt was opened. | PASS |
| 18 | No overclaim / no authority beyond an environment receipt | `RECORD.md` reports an ENGINEERING environment PASS; it explicitly says A3 fitting awaits the three bound train/dev releases and stage authority, and that the receipt "cannot authorize a fit, arms freeze or D.3b launch" (`RECORD.md:96-98`). It claims no A3 fit, no release, no label/test read, and no authority. | PASS |
| 19 | Exact binding command block | Non-empty lines of the extracted binding block diff clean against `run_check.sh`; `run_check.sh` sha256 `f0f42537b20409cabb06fcd7374acbf860929f4bb86b8b81ebec6d9804b13d64`, as recorded. The block sets the required env, creates the receipt root, pins the frozen runtime, compares the freeze, and runs the module under pytest. | PASS |
| 20 | Delivery commit scope | `53ea02e5f` has parent `8af98215e` and adds exactly the 15 record files under `docs/r1/reports/a3_env_check_20261130/`; no code, venv or unrelated file changed. | PASS |

## Minors (none blocking)

1. **Wrapper exit does not propagate the check exit.** `run_wrapper.sh:1` uses
   `set -u` (not `-e`), and `run_wrapper.sh:21` is an unconditional `exit 0`. The
   authoritative `logs/check.rc` is `0`, so this is not a false PASS, but a caller that
   trusted the wrapper process's exit status alone could miss a later failure.
2. **Wrapper not mentioned in the Execution prose.** `RECORD.md:37-39` describes the
   binding block `run_check.sh` but does not say the block was invoked through
   `run_wrapper.sh:17` (which also redirects `check.out`/`check.err` and writes
   `host.txt`). The wrapper is present and hashed, so this is a documentation gap only.
3. **Supplemental-artifact provenance.** `RECORD.md:57` mentions the "read-only
   collection (`collect.txt`)" and `RECORD.md:26-30`/`:87-88` describe the support
   install and wheel hashes, but the commands that produced `collect.txt`,
   `support-freeze.txt` and `wheels.sha256` are not recorded in the receipt or in
   `run_wrapper.sh:1-21`. I independently verified their contents and wheel
   `sha256sum -c`, so this is provenance-only.
4. **Partial capture table.** The "Captures and hashes" table at `RECORD.md:78-85`
   lists 6 of the 16 files in the directory; the other 9 are covered by
   `SHA256SUMS.txt` (all verified) but not described in the table. Cosmetic.
5. **Thread settings captured only in the command/prose.** `run_check.sh:14-15` and
   `RECORD.md:40-43` record `OMP/MKL/OPENBLAS/NUMEXPR_NUM_THREADS=1` and empty
   `CUDA_VISIBLE_DEVICES`, but there is no runtime `env` capture of the effective
   values. The exact block is in the record, so the binding's capture requirement is
   met at the command level; this is a documentation nicety.

## Non-findings checked

- `host.txt:1` is `Mon Nov 30 02:00:39 UTC 2026` while `host.txt:5` prints `03:00:39`
  in `uptime`; this is the host's CET local time (UTC+1), not an inconsistency.
- `SHA256SUMS.txt` does not list itself; standard for a manifest.
- The base being an ancestor of a newer `origin/main` is required by the binding's
  `git merge-base --is-ancestor "$base" origin/main` check, not a stale-base defect.

## Verdict

Verdict: ACCEPTED WITH MINORS — no blocking defect. The binding hash, all three code
hashes, the frozen-runtime pins and eight-package hash, the four fit versions, the
remote clone/receipt hashes, the 56/56 pass with no skip, the separate support install,
the unmutated Run I venv, and the no-overclaim boundary all check out independently.
