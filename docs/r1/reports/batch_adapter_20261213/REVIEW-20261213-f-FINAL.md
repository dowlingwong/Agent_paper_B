# Independent review — `compute/20261213-02` batch host adapter (round 6, final fix check)

**Verdict: CHANGES REQUIRED** (one remaining F1 residual; the requested
round-5 probes are otherwise fixed).

Reviewer: `reviewer-batch-d`, the same independent reviewer as rounds 4–5.
Reviewed tip `a3002efce300b3caf87a348e3ac9adf31015115b` ("compute 02: close
round-5 review F1; absolute stage paths; 90 tests"), parent `7bfcce592`,
against `origin/main` `9e44891ca`. Review checkout:
`/private/tmp/pb-review-20261213-02-f` (fresh detached worktree). Reviewed UTC:
`2026-12-13T03:38:00Z`.

I did not write the delivery code. I re-ran the six-file set, the exact
relative-symlink probe, the relative `./python3` probe, the foreign-absolute
`python3` probe, the F5 low-memory probe, and audited the doc/evidence fixes.
Writes are this review, `REVIEW-VERDICT-f.json`, and scratch under
`/private/tmp/pb-review-20261213-02-d-probes/`.

---

## 1. Delta and scope

`git diff --stat 7bfcce592..a3002efce` is six files: `r1/batch/manifest.py`,
`r1/tests/test_batch_review_fixes.py`, and the report directory
(`README.md`, `SCHEMA.md`, the tracked `REVIEW-20261213-e-FINAL.md` and
`REVIEW-VERDICT-e.json`). No out-of-scope path, no sealed/credential/
`_to_delete` content. The change makes relative script and relative path-valued
executable arguments invalid; scripts must be absolute under
`host.run_root`/`host.code_root` (`manifest.py:164-215`). `demo.py` was already
using a bare interpreter name from round 5; the demo still validates/runs.

---

## 2. Tests and requested probes

```
$ cd /private/tmp/pb-review-20261213-02-f
$ AR_HARNESS_ROOT=... PYTHONPATH=$PWD python3.11 -m pytest -q -p no:cacheprovider \
    r1/tests/test_batch_ledger.py r1/tests/test_batch_monitor.py \
    r1/tests/test_batch_isolation.py r1/tests/test_batch_admission.py \
    r1/tests/test_batch_review_fixes.py r1/tests/test_batch_demo.py
........................................................................ [ 80%]
..................                                                       [100%]
90 passed in 4.96s
```

`--collect-only` gives `90 tests collected`. The new
`test_review_e_f1_absolute_symlink_in_the_attempt_dir_is_refused` passes.

The exact round-5 probes now behave as claimed:

- Relative script symlink (`probe_f1_exec.py`, the probe that failed rounds
  4–5):
  ```
  r1.batch.manifest.ManifestError: roots[0]: command script 'evil.py' must be an
  absolute path under the stage run/code roots; relative script paths are refused
  EXIT=1
  ```
  It is refused at validation; no ledger event, no execution.

- Relative executable:
  ```
  REFUSED relative ./python3 :: roots[0]: path-valued command executable
  './python3' must be absolute under the stage run/code roots; relative
  executables are refused
  ```

- Foreign absolute executable named `python3`:
  ```
  REFUSED foreign absolute python3 :: roots[0]: command executable
  '/private/tmp/.../round5/python3' is outside the stage run/code roots
  ```

- A legitimate absolute stage script is accepted:
  `ACCEPTED absolute script under run_root ['python3', '.../run/unit.py']`.

- F5 low-memory listed foreign app (fake `nvidia-smi`, `used=20`, app listed):
  `default_probe -> False`; monitor `starts=0`,
  `tick={'blocked': 1, ...}`. F5 remains closed.

---

## 3. Remaining blocking finding — F1 TOCTOU: a symlink planted after validation is still executed

The absolute-path rule closes the round-4/5 per-attempt `run_dir` case for a
symlink that exists **at validation time**; `_is_under` resolves an existing
target and refuses it. It does **not** require the script to exist at
validation, and the wrapper does not re-check the resolved target before
`Popen` (`wrapper.py:144`). A path under `run_root` that is created as a
symlink after validation is accepted and executed.

Exact probe:

```
$ cd /private/tmp/pb-review-20261213-02-f
$ PYTHONPATH=$PWD python3.11 - <<'PY'
... validate manifest with command ['python3', '<run_root>/later.py'] while later.py does not exist ...
... then create run_root/later.py -> <foreign.py> ...
... run the real Monitor + SubprocessAdapter ...
PY
ACCEPTED at validation (later.py absent):
  ('python3', '/private/tmp/pb-review-20261213-02-d-probes/toctou/run/later.py')
sentinel: True TOCTOU executed
```

`manifest.py:213-218` calls `_is_under(arg, root)`; with a nonexistent
`arg`, `Path.resolve()` is non-strict and returns the path under `run_root`, so
the check passes. `run_root` is writable by the stage's own units (a unit can
write `../later.py` under `run_root`), so a first unit can plant the symlink
for a later unit. The wrapper then executes the foreign script. This is still
a scheduler path to a script outside the stage roots, and README.md:355's
"every symlink is resolved by `_is_under`" / README:60 and SCHEMA:63's
"resolves (symlinks included)" are false for symlinks created after validation.

**What would close it:** require the absolute script to exist and be a regular
file at validation (`Path(arg).is_file()`), and/or re-resolve and re-check the
script target with `Path.resolve().is_relative_to(run_root/code_root)`
immediately before `Popen` in the wrapper; add a validate-then-plant test.

---

## 4. Documentation/evidence (round-5 items)

Verified fixed: `evidence/suite-env.txt` names `23075b56f` part-A;
`REVIEW-20261213-c-FINAL.md`, `REVIEW-20261213-d-FINAL.md`,
`REVIEW-20261213-e-FINAL.md` and the d/e verdicts are tracked; the split
rationale is a capture choice; the README file table lists all six test files;
the count is 90; README.md:231-232 now says the final tip adds 17 (73 -> 90,
correct); the relative-path/absolute-path rule is stated; F5 and the
pre-F5 GPU probe are handled.

Minor non-blocking stale text: README.md:27 describes
`test_batch_review_fixes.py` as "round-2 and round-3/4 regression cases for
every reviewed finding" but now also holds round-5/6 cases; and the
"every symlink"/"resolves (symlinks included)" phrasing needs the
execution-time caveat from §3.

---

## 5. Verdict

**CHANGES REQUIRED.** The requested round-5 fixes are real: the relative
symlink, relative `./python3`, foreign absolute `python3` and F5 low-memory
cases are now refused, and `90 passed`. The remaining blocker is the
validate-then-plant-symlink TOCTOU: an absolute script path that does not exist
at validation is accepted, and a symlink created before execution is followed,
producing `sentinel: True TOCTOU executed` through the real
`Monitor`/`SubprocessAdapter`. Requiring the script to exist and re-checking
the resolved target in the wrapper closes it.
