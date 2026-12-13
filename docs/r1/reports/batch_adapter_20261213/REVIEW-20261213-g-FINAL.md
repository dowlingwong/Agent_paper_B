# Independent review — `compute/20261213-02` batch host adapter (round 7, final tip)

**Verdict: CHANGES REQUIRED.**

The exact round-6 F1 probe is fixed: an absolute script under `host.run_root`
that is absent at validation and replaced by a symlink before execution is now
refused by the wrapper. But the execution-time re-check is narrower than the
claim, and four concrete validate-then-plant variants still execute foreign code
through the real `Monitor` + `SubprocessAdapter`:

1. the path-valued **executable** (`command[0]`) is never re-checked;
2. the wrapper re-checks the **first absolute argument**, which a `-W` value can
   occupy while the real, relative script runs unchecked;
3. a script under the allowed **`host.code_root`** is never resolve-checked, so
   a symlinked parent directory planted after validation executes a foreign
   script outside both stage roots;
4. the check rejects only a final-component **symlink**; a hardlink planted at
   the script path after validation executes foreign content.

Reviewer: `reviewer-batch-g`, a fresh independent reviewer. I did not write this
delivery code. Reviewed tip `310a76783e16cd241c8d7eec0366a0ba2805122b`
("compute 02: close round-6 review F1 TOCTOU; execution-time script re-check; 92
tests"), parent `a3002efce300b3caf87a348e3ac9adf31015115b`, in the clean
detached worktree `/private/tmp/pb-review-20261213-02-g`. Reviewed UTC:
`2026-12-13T03:43:36Z`. All checks were local; no remote host, scheduler, GPU,
sealed input, seed, signed campaign, or release/gate/C1/scoring path was
touched.

Writes are this review, `REVIEW-VERDICT-g.json`, and scratch under
`/private/tmp/pb-review-20261213-02-g-probes/`. No `r1/` file was modified and
no branch was pushed.

---

## 1. Delta and scope

`git diff --name-status a3002efce..310a76783`:

```
M docs/r1/reports/batch_adapter_20261213/README.md
A docs/r1/reports/batch_adapter_20261213/REVIEW-20261213-f-FINAL.md
A docs/r1/reports/batch_adapter_20261213/REVIEW-VERDICT-f.json
M docs/r1/reports/batch_adapter_20261213/SCHEMA.md
M r1/batch/wrapper.py
M r1/tests/test_batch_review_fixes.py
```

The only production-code change is `wrapper.py:98-111` (14 added lines): after
`run_dir.mkdir`, it selects `script_arg = next((arg for arg in command[1:] if
os.path.isabs(arg)), None)` and, if present, requires `is_file()` and not
`is_symlink()`, plus a `resolve()` check against `run_dir.parent` when the
lexical path is under that parent. The two new tests call `wrapper.main`
directly. Nothing else in the six modules changed.

I read `manifest.py`, `wrapper.py`, `adapter.py`, `monitor.py`, `receipts.py`,
`gpu.py` and the six batch test files at the tip. The prior F1/F5 closures and
the §2–5 monitor/ledger behaviour were not otherwise re-audited in depth; the
scope here is the tip delta and regressions it could introduce.

## 2. Test result at the exact tip

```
$ cd /private/tmp/pb-review-20261213-02-g
$ PYTHONPATH=$PWD /Users/wongdowling/anaconda3/bin/python3.11 -m pytest -q -p no:cacheprovider \
    r1/tests/test_batch_ledger.py r1/tests/test_batch_monitor.py \
    r1/tests/test_batch_isolation.py r1/tests/test_batch_admission.py \
    r1/tests/test_batch_review_fixes.py r1/tests/test_batch_demo.py
........................................................................ [ 78%]
....................                                                     [100%]
92 passed in 5.03s
```

Exit 0. Interpreter Python 3.11.5, pytest 7.4.0. Per-file `--collect-only`
counts are 11 + 19 + 6 + 24 + 31 + 1 = **92**, matching the README's 92-test
claim. The two new tip tests pass on their own:

```
$ ... -m pytest -q ... r1/tests/test_batch_review_fixes.py::test_review_f_missing_script_is_refused_by_the_wrapper \
      r1/tests/test_batch_review_fixes.py::test_review_f_planted_symlink_after_validation_is_refused
2 passed in 0.04s
```

They assert `wrapper_main(...) == 74`; they do not exercise the bypasses below.

## 3. Probes

Probe script (scratch, not tracked):
`/private/tmp/pb-review-20261213-02-g-probes/probe_g.py`. Run with:

```
$ cd /private/tmp/pb-review-20261213-02-g
$ PYTHONPATH=$PWD /Users/wongdowling/anaconda3/bin/python3.11 \
    /private/tmp/pb-review-20261213-02-g-probes/probe_g.py
```

Each live scenario validates a manifest, manipulates the stage root, then runs
the **real** `Monitor` with a **real** `SubprocessAdapter` (not a direct wrapper
call and not a mock), polling `ledger.state()`/`adapter.status()`. The foreign
script writes a unique sentinel file, so `sentinel_exists: True` means the
scheduler executed code it should not have.

### 3.1 Prior F1 cases (all still refused) and F5

```
relative_script: REFUSED: roots[0]: command script 'evil.py' must be an absolute path ...
relative_executable: REFUSED: roots[0]: path-valued command executable './python3' must be absolute ...
foreign_absolute_python3: REFUSED: ... is outside the stage run/code roots ...
absolute_symlink_attempt_dir: REFUSED: ... is outside the stage run/code roots ...
legit_absolute_script: ACCEPTED: ('python3', '<run>/unit.py')
F5 low-memory listed foreign app (fake nvidia-smi, used=20, app listed):
  snapshot_apps: [{'gpu_uuid': 'GPU-test', 'pid': 123, 'used_memory_mib': 20}]
  assert_free: REFUSED: GPU GPU-test is held by another process ...
  default_probe: False
```

The prior F1 cases and F5 remain closed. The legitimate absolute stage-script
path also still runs (scenario B: `sentinel: legit-ran`, unit `verified`,
exit 0).

### 3.2 The exact round-6 F1 probe — now refused

Scenario A: validate `['python3', '<run_root>/later.py']` while `later.py` does
not exist, then `later.py.symlink_to(foreign.py)`, then run the real monitor.

```
A validate accepted absent absolute script: ('python3', '.../a_symlink/run/later.py')
A planted symlink: .../foreign.py -> is_symlink: True
sentinel_exists: False
snapshots: [{'frozen': False, 'state': 'submitted', 'starts': 1},
            {'frozen': True,  'state': 'submitted', 'starts': 1}]
launcher_logs: {'baaaaaaaa-...-a01': 'REFUSE script is missing or a symlink at execution time: .../later.py\n'}
```

The wrapper returns 74 before writing status; the adapter sees the unit absent
and the monitor freezes (`acknowledged unit ... vanished from the adapter`).
This specific TOCTOU is closed.

### 3.3 Blocking F1 residuals

#### F1-a — path-valued executable (`command[0]`) is not re-checked

`wrapper.py:102` scans only `command[1:]`; the allowlisted absolute executable is
validated at manifest time and never again. `manifest._is_under`
(`manifest.py:145-149`) uses non-strict `Path.resolve()`, so an absent executable
path passes at validation.

Probe F (real monitor):

```
F validate accepted absent absolute executable:
  ('.../f_exec/run/python3', '.../f_exec/run/unit.py')
F planted executable symlink: .../foreign_exec -> is_symlink: True
sentinel_exists: True
sentinel: exec-ran
snapshots: [{'state': 'submitted'}, {'state': 'verified'}]
```

`<run_root>/python3` was absent at `validate`; after validation it was replaced
by a symlink to a foreign `#!/bin/sh` script. The wrapper re-checked only
`unit.py` (a regular file), then `Popen` executed the foreign script through the
symlinked executable. The ledger receipt is `verified`, exit 0. This is the
round-5 "foreign absolute `python3` is refused" rule defeated by the same
validate-then-plant TOCTOU, and it contradicts `README.md:357` ("a path-valued
executable must also be stage-local, so a foreign binary merely named `python3`
is refused").

#### F1-b — wrapper re-checks the wrong absolute argument (`-W` decoy)

`wrapper.py:102` picks the first absolute string in `command[1:]`, not the
argument the validator treated as the script. `manifest._check_command` classifies
any non-flag argument containing `/` as a script argument
(`manifest.py:194-213`), so an interpreter option value can occupy the single
script slot while the real script is a suffixless relative name.

Probe E: command `['python3', '-W', '<run_root>/decoy_warning', 'payload']`.
`validate` accepts it, counting the `-W` value as the one script argument and
ignoring `payload`. The wrapper re-checks the regular decoy, then Python executes
`payload` from `cwd=run_dir`. The run directory is predictable
(`run_root/<stage prefix>-<key prefix>-a01`), so it was pre-created with
`payload -> foreign.py`; a first unit can do the same for a later unit.

```
E validate accepted decoy command:
  ('python3', '-W', '.../run/decoy_warning', 'payload')
E pre-planted .../run/beeeeeeee-...-a01/payload -> .../foreign.py
sentinel_exists: True
sentinel: executed-e_decoy
snapshots: [{'state': 'submitted'}, {'state': 'verified'}]
console.log: "Invalid -W option ignored: invalid action: '.../decoy_warning'"
             "foreign script ran"
```

This is a concrete "wrapper picking the wrong absolute argument" defect. It also
means the documented "relative script paths are refused" and "exactly one
stage-local script argument" properties are enforced only against a heuristic
that a flag value can satisfy; the actual relative script is never checked.

#### F1-c — `host.code_root` scripts are never resolve-checked

`wrapper.py:108-111` computes `stage_root = run_dir.parent.resolve()` — with the
monitor this is `host.run_root` — and applies the `resolve()` check only when
`script.is_relative_to(stage_root)`. `manifest.py:283-287` also allows scripts
under `host.code_root`. A `code_root` script is therefore only subject to the
final-component `is_symlink()` test; its resolved target is never compared to
`code_root`.

Probe D: validate `['python3', '<code_root>/sub/later.py']` while `sub` does not
exist (non-strict resolve passes), then plant `code_root/sub -> foreign_dir`
containing `later.py`, then run the real monitor.

```
D validate accepted absent absolute code_root script:
  ('python3', '.../code/sub/later.py')
D planted dir symlink: .../foreign_dir, script.is_symlink=False,
  script.resolve()=.../foreign_dir/later.py
sentinel_exists: True
sentinel: code-root-parent-ran
snapshots: [{'state': 'submitted'}, {'state': 'verified'}]
```

The executed path resolves outside both `run_root` and `code_root`, exactly the
case `SCHEMA.md:64` says is refused. Precondition: the stage can write
`code_root` (the prior F1 finding assumes units can write `run_root`; a stage
checkout on the same account is normally writable too). Even if `code_root` is
read-only in some deployment, the wrapper's claim is still false for this
allowed root.

#### F1-d — hardlink planted after validation

`wrapper.py:105` rejects `is_symlink()` only. A hardlink is `is_file() == True`,
`is_symlink() == False`, and `resolve()` is the stage path, so it passes.
Probe C: validate `['python3', '<run_root>/later.py']` while absent, then
`os.link(foreign.py, later.py)`, then run the real monitor.

```
C planted hardlink: is_symlink=False is_file=True
  resolve=.../run/later.py same inode as foreign=True
sentinel_exists: True
sentinel: executed-c_hardlink
snapshots: [{'state': 'submitted'}, {'state': 'verified'}]
```

This is the same "plant after validation, execute foreign content" outcome the
tip claims to close; it needs a same-filesystem hardlink (and, on hosts with
`protected_hardlinks`, ownership/read-write access to the target). The executed
path is lexically inside `run_root`, so if the maintainers scope F1 strictly to
symlinks this one can be recorded as a residual rather than the primary blocker;
F1-a/F1-b/F1-c do not need that scoping.

## 4. Documentation audit

Verified true at the tip:

- `README.md:136` "**92 new tests pass** (`92 passed`)" — I measured 92 passed,
  92 collected (11+19+6+24+31+1).
- `README.md:233-235` "The final tip adds 19 more regression tests, so the
  six-file batch set is 92 tests (all passing)" — 73 at `23075b56f` + 19 = 92.
- `README.md:359` "the final-tip batch count is 92 (74 + 12 + 6)" and the
  `README.md:306` "92 tests (from 37)" are internally consistent with the
  per-file counts.
- `REVIEW-20261213-f-FINAL.md` records its own reviewed tip `a3002efce` and a
  `90 passed` result (consistent with the `a3002efce` commit message);
  `REVIEW-VERDICT-f.json` carries the matching tip. Those are historical and not
  stale at this tip.
- The tip commit message "92 tests" is true.
- The two new round-6 regression tests exist and pass.

False or overbroad at the tip (all directly contradicted by the probes above):

- `README.md:60-63`: "exactly one stage-local script argument must be an
  **absolute** path ... relative script ... paths are refused ... the wrapper
  re-checks the resolved script immediately before `Popen` (so a symlink planted
  after validation is refused too)." F1-b shows a relative actual script running
  with a flag value occupying the absolute-script slot; F1-a shows the
  executable is not re-checked.
- `README.md:357`: "every symlink is resolved by `_is_under` ... a path-valued
  executable must also be stage-local, so a foreign binary merely named
  `python3` is refused." F1-a executes exactly such a foreign executable via a
  post-validation symlink; F1-c executes an outside target under `code_root`
  because the wrapper never resolves it against `code_root`.
- `SCHEMA.md:63-64`: "exactly one non-flag argument must be an absolute
  stage-local script path that resolves (symlinks included) ... The wrapper
  re-checks the resolved script (and refuses a symlink or a target outside the
  stage root) immediately before `Popen`." The wrapper checks only the first
  absolute `command[1:]` entry, only a final-component symlink, and only against
  `run_root`; F1-a/F1-b/F1-c falsify the general statement.

No stale "reviewed tip" claim was found in `README.md` (it does not claim a
reviewed tip), and no test-count claim was found to be false.

## 5. What would close the finding

The execution-time check should be tied to the same arguments the validator
approved, at execution time, not re-derived by a heuristic:

- Re-check **both** the path-valued executable (`command[0]`) and the actual
  script argument; reject if either is missing, is a symlink, or resolves
  outside `run_root`/`code_root`. Do not select the script as "first absolute
  argument"; parse known interpreter/shell options and refuse an unknown
  path-valued option value, or have the validator return the exact script index
  and pass it to the wrapper.
- For `code_root`, resolve against `code_root` too; currently the wrapper only
  knows `run_dir.parent`.
- To close hardlink/rename, require the file to exist and be a regular file at
  validation, record its digest/inode, and re-verify it before `Popen` (or open
  it once and hand the interpreter a file descriptor / `/dev/fd/N`). A
  path-only check cannot distinguish a hardlink from a normal file.
- Add end-to-end regression tests, through `Monitor` + `SubprocessAdapter`, for
  the four probes above. The current two wrapper-level tests cover only a
  final-component symlink at the script path.

## 6. Explicit non-claims

- I did not run the full `r1/tests` suite; a separate final-tip full-suite
  capture is running elsewhere. My test statement is limited to the six-file
  batch set above.
- I did not touch or query any remote host, scheduler, tmux session, GPU, sealed
  input, seed, signed campaign, release/gate/C1/scoring path, or credential. No
  GPU time was used by this review.
- I did not re-audit the full BATCH_EXECUTION §§2–5/§7 semantics or the demo-b/
  demo-c/gpu-probe evidence; the findings are confined to the tip's F1
  execution-time re-check and its documentation.
- The `code_root` bypass assumes the stage can write `code_root`; the
  executable, `-W` decoy and hardlink probes use only the documented
  unit-writable `run_root`. The `-W` probe assumes the stage manifest can be
  written with the decoy command, and a unit can predict the later unit's
  attempt directory name (both derivable from the manifest).
- I make no claim that the hardlink variant grants a capability beyond copying
  a readable foreign file; it is reported because it defeats the stated
  execution-time check and the tip's claims that a foreign executable/script is
  refused.

## 7. Verdict

**CHANGES REQUIRED.** The exact round-6 F1 TOCTOU is closed and the requested
F1/F5 regressions and the 92-test set pass, but the fix does not cover the
path-valued executable, a misidentified script argument, the allowed
`code_root`, or a non-symlink replacement. All four are reproducible through the
real monitor at this tip with sentinels written by foreign code; the README and
SCHEMA claims that the wrapper re-checks "the resolved script" and refuses "a
target outside the stage root" are therefore false as written.
