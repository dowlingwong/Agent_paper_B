# Independent review — `compute/20261213-02` batch host adapter (round 5, fix check)

**Verdict: CHANGES REQUIRED.**

Reviewer: `reviewer-batch-d`, the same independent reviewer as round 4. Reviewed
fix tip `7bfcce592967711450e0a06bdd22f72eafb260c9` ("compute 02: close round-4
review F1/F5/F6; 89 tests"), parent `d289cb405`, against `origin/main`
`9e44891ca`; branch `compute-20261213-02-batch-host-adapter`. Review checkout:
`/private/tmp/pb-review-20261213-02-e` (fresh detached worktree). Reviewed UTC:
`2026-12-13T03:30:00Z`.

I did not write the delivery code. I re-ran the six-file batch set, re-ran my
round-4 probes against the new code, added the relative-executable variant, and
audited the doc/evidence fixes with `git ls-files` and
`git diff d289cb405..7bfcce592`. Writes are this review,
`REVIEW-VERDICT-e.json`, and scratch under `/private/tmp/pb-review-20261213-02-d-probes/`.

---

## 1. Delta and scope

`git diff --name-status d289cb405..7bfcce592` is 11 files: `r1/batch/demo.py`,
`gpu.py`, `manifest.py`, `receipts.py`, `r1/tests/test_batch_review_fixes.py`,
and the report directory (`README.md`, `SCHEMA.md`,
`evidence/suite-env.txt`, the tracked round-3/round-4 reviews and
`REVIEW-VERDICT-d.json`). No out-of-scope path; no existing `r1` module other
than the four named is modified; no sealed/credential/`_to_delete` content.

---

## 2. Tests and demo

```
$ cd /private/tmp/pb-review-20261213-02-e
$ AR_HARNESS_ROOT=... PYTHONPATH=$PWD python3.11 -m pytest -q -p no:cacheprovider \
    r1/tests/test_batch_ledger.py r1/tests/test_batch_monitor.py \
    r1/tests/test_batch_isolation.py r1/tests/test_batch_admission.py \
    r1/tests/test_batch_review_fixes.py r1/tests/test_batch_demo.py
........................................................................ [ 80%]
.................                                                        [100%]
89 passed in 5.12s
```

`--collect-only` confirms `89 tests collected` (74 at `7f3dd91a` + 12 at
`d289cb405` + 3 here = 89). The three new tests are
`test_review_d_f1_relative_symlink_script_is_refused`,
`test_review_d_f1_foreign_executable_named_python3_is_refused`, and
`test_review_d_f5_listed_foreign_app_at_low_memory_is_refused`. The demo still
runs (`r1.batch.demo` on a scratch root, 2 submitted/2 verified, exit 0).

---

## 3. Re-test of the round-4 blockers

### 3.1 F1 — STILL NOT CLOSED (BLOCKING)

The fix resolves a relative script argument against `host.run_root`:
`manifest.py:198-211` does
`_is_under(os.path.join(root, arg), root)` where `root` is `host.run_root`.
But the wrapper executes the command with `cwd=run_dir`
(`wrapper.py:144`), and `run_dir = host.run_root / <remote_name>`. The
validator therefore checks `run_root/evil.py`, while the process executes
`run_root/<remote_name>/evil.py`. A symlink in the actual run directory still
escapes.

Exact probe (the same one that failed round 4; it pre-creates the symlink at
`run_dir`, exactly where the wrapper will execute it):

```
$ cd /private/tmp/pb-review-20261213-02-e
$ PYTHONPATH=$PWD python3.11 /private/tmp/pb-review-20261213-02-d-probes/probe_f1_exec.py "$PWD"
manifest.validate ACCEPTED command: ('python3', 'evil.py')
pre-created run_dir: .../f1exec/run/bbbbbbbbb-b5e6814bedf3-a01  evil.py -> .../f1exec/foreign.py
tick 1: {'submitted': 1, ...}
tick 2: {'checked': 1, 'completed': 1, 'verified': 1, ...}
SENTINEL EXISTS: True
SENTINEL: foreign script executed through a relative symlink
adapter.starts: 1
EXIT=0
```

The new test `test_review_d_f1_relative_symlink_script_is_refused` puts the
symlink at `run_root/evil.py` (`test_batch_review_fixes.py` new test), which
the validator does catch; it does not model the actual execution base
(`run_dir`). The README/SCHEMA claim "including relative symlinks" /
"symlinks included" is therefore still false.

The same base-path mismatch also defeats the new path-valued-executable check.
`manifest.py:164-180` checks a relative `command[0]` against
`os.path.join(run_root, command[0])`, but the executable is resolved with
`cwd=run_dir`. Probe:

```
$ cd /private/tmp/pb-review-20261213-02-e
$ PYTHONPATH=$PWD python3.11 - <<'PY'
... manifest command = ["./python3", "unit.py"]; run_dir/python3 -> foreign ...
PY
ACCEPTED relative executable ./python3
sentinel: True foreign-relative-executable
```

The absolute foreign executable named `python3` **is** now refused (round-4
probe):

```
REFUSED foreign executable: roots[0]: command executable
'/private/tmp/.../f1exe_e/python3' is outside the stage run/code roots;
batch execution may only run a stage-local executable
```

So one half of F1 (absolute path) is fixed; the relative-path half is not,
because validation uses `run_root` while execution uses `run_dir`.

**What would close it:** resolve relative script/executable paths against the
actual `run_dir` at admission/execution (or reject relative paths and require
absolute paths under `host.run_root`); re-check the resolved target in the
wrapper immediately before `Popen`; add a test that creates the symlink in
`run_dir`, not `run_root`. Also keep the existing absolute-executable refusal.

### 3.2 F5 — CLOSED

`gpu.assert_free` now checks `snap.apps` before the `used <= 64` return. Fake
`nvidia-smi` probe on the fix:

```
missing uuid (other card) -> False
used=500 no apps          -> False
used=500 foreign app      -> False
used=20  foreign app      -> False
used=64  foreign app      -> False
used=65  no apps          -> False
used=0   free             -> True
monitor admission: used=500 no apps -> starts=0; used=20 foreign app -> starts=0
```

The README §6 claim and the code now match, and
`test_review_d_f5_listed_foreign_app_at_low_memory_is_refused` pins it.

### 3.3 F6/F8 — doc/evidence fixes mostly land; two stale statements remain

Verified fixed: `evidence/suite-env.txt` now says `23075b56f` part-A;
`REVIEW-20261213-c-FINAL.md`, `REVIEW-20261213-d-FINAL.md` and
`REVIEW-VERDICT-d.json` are tracked (`git ls-files`); the split rationale is
now "a capture choice, not a 20-minute limit"; the README file table lists all
six test files; counts are 89; `infra_streak` is in the SCHEMA event list;
`cap_admission` refuses negative inputs; the adapter-unknown wording now says
the ledger unit stays `running`; the strict one-script rule and the pre-F5 GPU
probe are documented as limits.

Remaining stale statements (documentation, not code):
- `README.md:230`: "The final commit adds 15 more regression tests, so the
  six-file batch set is 89 tests." The actual arithmetic is 73 at `23075b56f`
  -> 89, i.e. +16, or +12+3 for the two later commits; 73+15=88. The §7d line
  356 gets it right ("89 (74 + 12 + 3)"), so line 230 should be corrected.
- `README.md:59-60` and `SCHEMA.md:62-64` still say relative symlinks are
  resolved under the stage roots; as shown in §3.1 they are not, in the
  execution base. The §7d F1 closure row (README:354) repeats this.
These are consequences of the F1 code defect and should be corrected with it.

---

## 4. Verdict

**CHANGES REQUIRED.** F5 is genuinely fixed (low-memory listed foreign app now
refused, monitor `starts=0`). F6/F8's evidence fixes are real (suite-env,
tracked reviews, split rationale, file table, 89 count, SCHEMA event,
cap negatives, documented limits), with two small arithmetic/claim stale
points. F1 is **not** closed: the relative-script symlink and the relative
`./python3` symlink both still validate and execute through the real
monitor/`SubprocessAdapter`, because validation resolves relative paths against
`host.run_root` while the wrapper executes with `cwd=run_dir`. The absolute
foreign-executable case is fixed, so only the relative-path half remains.
