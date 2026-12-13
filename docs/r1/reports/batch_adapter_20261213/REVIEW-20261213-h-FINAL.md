# Independent review — `compute/20261213-02` batch host adapter (round 8, final tip)

**Verdict: CHANGES REQUIRED.**

The tip does close the four exact round-7 probes: an absent script is now refused
at validation, a script symlink/hardlink planted after validation is refused at
execution, a `code_root` parent-directory symlink is rejected against both
roots, a `-W`/valued flag can no longer occupy the script slot, and an
executable **symlink** planted after validation is refused.  The legitimate
absolute stage-script case still runs and verifies, and the prior F1/F5 cases
remain closed.

However, the executable check is still path-shaped rather than content-bound.
The manifest approves a path-valued `command[0]` as "an existing regular
non-symlink file under the stage roots", but `Root` records only the **script**
index and sha256.  A process with write access to `run_root` can replace the
approved executable with a hardlink (or a newly renamed regular file) between
validation and `Popen`; the wrapper's `_verify_command` sees a regular,
non-symlink, in-root file, skips any content comparison for `command[0]`, and
executes the foreign content.  I reproduced this twice through the real
`Monitor` + `SubprocessAdapter`: the foreign sentinel was written and the unit
was recorded `verified`, exit 0.  This is the same validate-then-plant class as
round-7 F1-a, one `os.link`/`rename` away from the fixed symlink variant, and it
contradicts `README.md:65` and `SCHEMA.md:69` ("a symlink, hardlink or rename
planted after validation is refused").

There is also a new functional regression: the "only reviewed no-value flags"
rule is applied to every dash-prefixed token in the command, including script
arguments *after* the script.  A valid production command such as
`["python3", "<run_root>/unit.py", "--config", "cfg.yaml"]` is now refused,
although the parent tip accepted it; the rule was meant to protect the
interpreter/shell option prefix, not the unit's own argv.

Reviewer: `reviewer-batch-h`, a fresh independent reviewer.  I did not write this
delivery code.  Reviewed tip `a729265027cc62137f98d9c566e53e3354e94ce2` ("compute
02: preserve round-7 review g"), parent `7399751b3` (the code fix; `a72926502`
only adds the round-7 review artifacts), in the clean detached worktree
`/private/tmp/pb-review-20261213-02-h`.  Reviewed UTC: `2026-12-13T03:52:00Z`.
All checks were local; no remote host, scheduler, GPU, sealed input, seed,
signed campaign, credential, release/gate/C1/scoring path was touched.

Writes are this review, `REVIEW-VERDICT-h.json`, and scratch under
`/private/tmp/pb-review-20261213-02-h-probes/`.  No `r1/` file was modified and
no branch was pushed.

---

## 1. Delta and scope

`git diff --stat 310a76783..HEAD` (the tip includes the round-g artifacts; the
code delta is `7399751b3`):

```
 docs/r1/reports/batch_adapter_20261213/README.md    |  51 ++-
 .../REVIEW-20261213-g-FINAL.md                      | 341 +++++++++++++
 .../batch_adapter_20261213/REVIEW-VERDICT-g.json    |  19 ++
 docs/r1/reports/batch_adapter_20261213/SCHEMA.md    |   9 +-
 r1/batch/adapter.py                                 |  58 +++-
 r1/batch/manifest.py                                |  81 +++--
 r1/batch/monitor.py                                 |  14 +-
 r1/batch/wrapper.py                                 |  83 ++++-
 r1/tests/test_batch_admission.py                    |  13 +-
 r1/tests/test_batch_monitor.py                      |   1 +
 r1/tests/test_batch_review_fixes.py                 | 115 ++++++-
 11 files changed, 728 insertions(+), 57 deletions(-)
```

`a72926502` is review-artifact-only (`git diff 7399751b3..a72926502 --stat` is
the two review-g files).  The production delta is four modules:

- `manifest.py`: `CommandSpec`; `Root.script_index`/`script_sha256`;
  executable/script must exist as a regular non-symlink file under the roots;
  script digest computed at validation; flags restricted to
  `SAFE_INTERPRETER_FLAGS`/`SAFE_SHELL_FLAGS`.
- `monitor.py`: passes `host.run_root` and `host.code_root`, plus
  `root.script_index` and `root.script_sha256`, to `adapter.submit`.
- `adapter.py`: optional `allowed_roots`/`script_index`/`script_sha256` on
  `submit`, forwarded to the wrapper by `SubprocessAdapter` and (shell-quoted)
  by `TmuxAdapter`.
- `wrapper.py`: `_verify_command` re-checks `command[0]` (if path-valued), the
  exact script index, both roots, and the script digest immediately before
  `Popen`; no-root callers keep the old best-effort final-component check.

I read all four modules, `receipts.py`, `gpu.py`, the six batch test files, the
README §2/§7e and SCHEMA changes.  I did not re-audit the full
BATCH_EXECUTION §§2–5/§7 semantics, the ledger/receipt machinery, or the demo
evidence; the scope is the tip delta and its claims.

## 2. Test result at the exact tip

```
$ cd /private/tmp/pb-review-20261213-02-h
$ PYTHONPATH=$PWD /Users/wongdowling/anaconda3/bin/python3.11 -m pytest -q -p no:cacheprovider \
    r1/tests/test_batch_ledger.py r1/tests/test_batch_monitor.py \
    r1/tests/test_batch_isolation.py r1/tests/test_batch_admission.py \
    r1/tests/test_batch_review_fixes.py r1/tests/test_batch_demo.py
........................................................................ [ 74%]
.........................                                                [100%]
97 passed in 4.96s
```

Exit 0.  Interpreter Python 3.11.5, pytest 7.4.0.  Per-file collection:
`11 + 19 + 6 + 24 + 36 + 1 = 97`, matching the README's **97** claim.  The five
new round-7 regression tests are in `test_batch_review_fixes.py` and pass.  The
test count is not a weakness; the coverage of the new regressions is (below).

## 3. Prior round-7 probes — all four closed

Probe harness: `/private/tmp/pb-review-20261213-02-h-probes/probe_h.py`, run
with `PYTHONPATH=/private/tmp/pb-review-20261213-02-h` and the same Python 3.11.
Each execution scenario validates a manifest, manipulates the stage root, then
runs the **real** `Monitor` with a **real** `SubprocessAdapter` and polls
`ledger.state()`.  The foreign script writes a unique sentinel outside the stage
roots; `sentinel_exists: True` means foreign code ran.

| Round-7 probe | Tip result |
|---|---|
| (a) path-valued executable **symlink** planted after validation | **REFUSED** at execution: `executable ... is a symlink at execution time`; no sentinel, monitor freezes |
| (b) `-W` value in the script slot with a relative payload | **REFUSED** at validation: `flag '-W' is not an allowed boolean flag` |
| (c) `code_root` parent-directory symlink planted after validation | **REFUSED** at execution: `script ... resolves outside the stage roots`; no sentinel, monitor freezes |
| (d) script **hardlink** planted after validation | **REFUSED** at execution: `script ... changed since validation`; no sentinel, monitor freezes |
| legitimate absolute stage script | **RUNS** and verifies: sentinel `legit-ran`, unit `verified`, exit 0 |
| script **symlink** planted after validation (extra) | **REFUSED** at execution: `script ... is a symlink at execution time` |
| script renamed with changed content (extra) | **REFUSED** at execution: `script ... changed since validation` |

Exact excerpts:

```
A absent script at validation: REFUSED: roots[0]: command script '.../later.py'
  must be an existing regular file
B legit absolute: sentinel 'legit-ran', unit_state 'verified', exit 0, starts 1
C script hardlink: sentinel False; log 'REFUSE at execution time: script ... changed since validation'
C2 script symlink: sentinel False; log '... is a symlink at execution time'
C3 renamed+changed: sentinel False; log '... changed since validation'
D code_root parent symlink: sentinel False; log '... resolves outside the stage roots'
E executable symlink: sentinel False; log 'executable ... is a symlink at execution time'
```

Prior F1/F5 remain closed: relative script, relative `./python3`, foreign
absolute `python3`, and an attempt-dir absolute symlink are refused at
validation; the F5 fake `nvidia-smi` with a listed foreign app at 20 MiB is
still refused by `assert_free` (`default_probe` is `False`).

So the four exact round-7 findings are genuinely fixed, and the legitimate
absolute script path is not broken.  The blocker is a residual of the same
validate-then-plant class on the executable's **content**, not its final path
component.

## 4. Blocking finding H1 — executable content is not bound, so a hardlink or
regular-file replacement after validation still executes

### 4.1 Code path

`manifest._check_command` (`manifest.py:179-206`) requires a path-valued
`command[0]` to exist at validation, be a regular file, not a symlink, and
resolve under an allowed root.  It records only:

```
Root(..., script_index=spec.script_index, script_sha256=spec.script_sha256)
```

There is no `executable_sha256` (or inode/fd).  `wrapper._verify_command`
(`wrapper.py:100-107`) re-checks `command[0]` for `is_symlink()`, `is_file()`
and `_under()`, but **never hashes it**.  A regular, non-symlink, in-root file
with foreign content therefore passes every check.  `Popen(command, cwd=run_dir)`
then executes it; the approved script argument is unchanged and its digest still
matches, so the unit runs to exit 0 and the monitor records it `verified`.

The fix for round-7 F1-a only added the symlink/regular/root checks for the
executable.  That is a path check, not a content check; the digest mechanism
that closes the script hardlink was not applied to `command[0]`.

### 4.2 Probe F — executable hardlink planted after validation

1. At validation, `<run_root>/python3` is a regular executable shell script
   (`#!/bin/sh` + `exec <sys.executable> "$@"`) and `<run_root>/unit.py` is
   benign.  `validate` accepts `["<run_root>/python3", "<run_root>/unit.py"]`.
2. After validation, unlink `<run_root>/python3` and `os.link` a foreign
   executable (`#!/bin/sh; printf exec-hardlink-ran > <sentinel>; exit 0`)
   onto the same path.  The hardlink is `is_symlink() == False`,
   `is_file() == True`, and resolves under `run_root`.
3. Run the real `Monitor` + `SubprocessAdapter`.

```
F_executable_hardlink_after_validation:
  validated: True
  sentinel_exists: True
  sentinel: exec-hardlink-ran
  unit_state: verified
  unit_exit: 0
  starts: 1
  frozen: False
  launcher_logs: {...: ''}
```

The wrapper printed nothing and wrote a normal `done` status; the ledger
receipt verified.  This is foreign code executed by the scheduler after
validation, with a `verified` receipt, exactly the outcome the round-7 finding
was meant to prevent.

### 4.3 Probe F2 — executable replaced by a renamed regular file

The same result without a hardlink: create the foreign executable under a
different name in `run_root` (or in `tmp`), `rename()` it over the approved
`<run_root>/python3` after validation, then run the monitor.

```
F2_executable_replaced_regular_file:
  sentinel_exists: True
  sentinel: exec-replace-ran
  unit_state: verified
  unit_exit: 0
  starts: 1
  frozen: False
```

The rename variant needs only write access to `run_root` (which the design
already treats as unit-writable), not same-filesystem link privileges.  It is
therefore at least as reachable as round-7 F1-a, which was blocking.

### 4.4 Why this is blocking

- It is reproducible through the real production path (`Monitor` ->
  `SubprocessAdapter` -> `wrapper` -> `Popen`), not a direct wrapper call.
- The foreign sentinel is written and the unit is `verified`; there is no
  freeze or failed-status signal.
- The claim in `README.md:65` and `SCHEMA.md:69` that "a symlink, hardlink or
  rename planted after validation is refused" is false for `command[0]`.
- The new tests cover only an executable **symlink**; the hardlink/rename
  variants are not covered.  `test_review_g_executable_symlink_...` passes, but
  it does not exercise the content replacement that defeats the check.

### 4.5 What closes it

Bind the executable's content the same way the script is bound, or remove the
path-valued-executable feature:

- Record `executable_sha256` (and, ideally, the resolved path) in `Root` at
  validation, pass it to the wrapper, and re-hash `command[0]` immediately
  before `Popen`; refuse on mismatch.  This mirrors the script digest and
  closes both F and F2.
- Stronger: open the executable and script once at validation/startup with
  `O_NOFOLLOW`, fstat/verify, and execute via a pinned fd (`fexecve`/`/dev/fd/N`
  with `pass_fds`) so there is no check-then-open window at all.
- Simpler and narrower: refuse path-valued executables entirely and require a
  bare allowlisted interpreter name resolved from a trusted `PATH`; the current
  allowlist already admits `python3`/`bash`/`sh`/`dash`/`zsh`.  If path-valued
  executables are kept for a stage-local virtualenv, they need the digest/fd
  binding.
- Add end-to-end regressions through `Monitor` + `SubprocessAdapter` for the
  executable hardlink and rename variants, asserting no sentinel and not
  `verified`.

## 5. Additional findings and regressions

### H2 (high, non-blocking) — digest/index enforcement is opt-in and can be
silently omitted by a caller

`SubprocessAdapter.submit` defaults to `allowed_roots=()`, `script_index=None`,
`script_sha256=None`.  When no `--allowed-root` is passed, the wrapper executes
its old best-effort branch (`wrapper.py:155-169`); when roots are passed but
`--script-sha256` is omitted, `_verify_command` skips the digest block
(`wrapper.py:119`).  The production `Monitor` always passes all three, so this
is not a bypass through the monitor, but the adapter is a public backend and the
strong check is not mandatory.

Reproduction (direct adapter, not the monitor): validate a benign script, then
unlink it and `os.link` a foreign script onto the path; call
`adapter.submit(..., allowed_roots=(run_root,), script_index=1,
script_sha256=None)`.  The wrapper accepted it and the status became `done`,
exit 0, with the foreign sentinel written:

```
H_digest_omitted_direct_adapter:
  sentinel_exists: True
  sentinel: executed-digest-omitted
  status_state: done
  status_exit: 0
```

Condition: when `--allowed-root` is supplied, require `--script-index` and a
64-hex `--script-sha256`; otherwise refuse.  Remove the no-root fallback from
the production wrapper path (gate it behind an explicit test-only flag), and
make the adapter/`Root` fields required rather than defaulted.  The no-root
fallback is currently needed by direct-adapter tests that submit `["true"]` or
`["python3", "-c", ...]`; those tests should pass a test-only opt-out instead of
silently weakening production enforcement.

A mismatched in-range index/digest *is* correctly refused (checked directly:
`REFUSE at execution time: script ... changed since validation`), so the digest
logic itself is sound; the gap is that the parameters are optional.

### H3 (blocking functional regression) — flags after the script are
misclassified as interpreter flags

`manifest.py:211-224` tests `arg.startswith("-")` for every `command[1:]` token
before it is classified as a script argument, and requires the token to be in
`SAFE_INTERPRETER_FLAGS`/`SAFE_SHELL_FLAGS`.  This is correct for the
interpreter option prefix, but after the script has been identified those
tokens are the unit script's own argv and are passed through to it.  The tip
therefore refuses ordinary unit options:

```
flags-after-script --config cfg.yaml:
  REFUSED: roots[0]: flag '--config' is not an allowed boolean flag;
  valued flags can hide the script argument, so only the reviewed no-value
  flags are accepted
```

At parent `310a76783`, the same command is accepted:

```
PARENT 310a76783 ACCEPTED:
  ('python3', '<run>/unit.py', '--config', 'cfg.yaml')
```

A production unit that consumes `--seed`, `--arm`, `--config`, `--out`, `-c`,
`-m`, etc. after the script can no longer be launched, even though the security
concern (a valued flag hiding the script slot) only applies before the script.
`README.md` §6 documents strictness for path-valued data/output arguments, not
for all dash-prefixed script arguments, so this is an unintended regression.
Condition: apply the safe-flag/inline-flag checks only while `script_index is
None`; after the script, allow script arguments (keep the control-character,
shell-substitution and extra-path checks).  Add a regression that validates
`["python3", "<run>/unit.py", "--config", "cfg.yaml"]` and a test that the
`-W`-before-script decoy is still refused.

### H4 (documentation, non-blocking) — overclaims in README/SCHEMA

- `README.md:65` and `SCHEMA.md:69`: "a symlink, hardlink or rename planted
  after validation is refused."  F/F2 above falsify this for `command[0]`; the
  script variants are refused.  Narrow the claim to the script, or fix H1.
- `README.md:388`: "All five new regressions run through `Monitor` +
  `SubprocessAdapter` and assert no foreign sentinel is written."  Only three of
  the five do: `test_review_g_executable_symlink_...`,
  `test_review_g_hardlink_...` and `test_review_g_code_root_parent_...` call
  `_run_real_monitor`; `test_review_g_absent_script_is_refused_at_validation`
  and `test_review_g_valued_interpreter_flag_is_refused` are
  `pytest.raises(ManifestError)` validation-only tests and do not assert a
  sentinel.  Correct the sentence.
- `SCHEMA.md:25` still shows `"command": ["python3", "-m", "..."]` as the
  example, but `-m` is in `INLINE_FLAGS` and is refused.  This predates the
  delta but the delta's `SCHEMA.md` edit leaves the contradiction in place; a
  reader following the example gets a `ManifestError`.  Update the example to
  `["python3", "/work/stage/run/unit.py"]`.
- Minor: `host.run_root`/`host.code_root` are not required to be absolute.
  A relative root is resolved against different working directories by
  `manifest.validate` (monitor cwd), `Monitor.run_dir` (monitor cwd) and
  `wrapper._verify_command` (wrapper cwd, i.e. the attempt directory), so a
  legitimate command can be refused (and the allowed root is not stable).  The
  documented/demo manifests use absolute paths; consider rejecting a relative
  root at validation.  This is not a bypass because the manifest is the
  reviewed/authorised input, not a unit-writable artifact.

### H5 (minor, residual race) — check-then-`Popen` window

`_verify_command` hashes the script and then `Popen` opens it again; an attacker
who can swap the file in that microsecond window can still win.  The digest
re-check narrows this substantially and I did not reproduce it deterministically;
it is a residual design limitation, not a finding on its own.  The fd-pinning
approach in §4.5 would eliminate it for both the script and the executable.

## 6. What would close the blocking findings

1. Bind `command[0]` content: record an executable sha256 in `Root` and verify
   it before `Popen` (or refuse path-valued executables; or execute both
   executable and script via pinned fds).  Add hardlink and rename regressions
   through `Monitor` + `SubprocessAdapter` with a sentinel assertion.
2. Make the strong check mandatory: when `--allowed-root` is present, require
   `--script-index` and `--script-sha256`; remove/flag the no-root fallback for
   production.
3. Restrict flag parsing to the prefix before the script; allow the unit's own
   argv after it, preserving the `-W`/`-c`/`-m` refusal before the script.
4. Correct the README/SCHEMA overclaims and the "all five" test description;
   update the SCHEMA example away from `-m`.

## 7. Explicit non-claims

- I did not run the full `r1/tests` suite; a separate final-tip full-suite
  capture is running elsewhere.  My test statement is limited to the six-file
  batch set (97 passed).
- I did not touch or query any remote host, scheduler, tmux session, GPU, sealed
  input, seed, signed campaign, release/gate/C1/scoring path, or credential.  No
  GPU time was used by this review.
- I did not re-audit the ledger/fencing/receipt/demo/GPU evidence behaviour; the
  findings are confined to the tip's execution-time command check, the
  validator's flag parsing, and the associated documentation.
- The executable hardlink probe needs write access to `run_root` and
  same-filesystem hardlink permission (or ownership/write on hosts with
  `protected_hardlinks`); the rename probe needs only write access to
  `run_root`, which the design already treats as unit-writable.  No claim is
  made that either grants a capability beyond replacing a file the stage can
  write.
- The direct-adapter digest-omission probe does not go through `Monitor`; I
  report it as an opt-in-enforcement gap, not as a production-monitor bypass.
- The relative-root note is a configuration/robustness observation, not a
  unit-controlled bypass.

## 8. Verdict

**CHANGES REQUIRED.**  The four exact round-7 probes are closed and the 97-test
six-file set passes, but the executable content is still unbound: a hardlink or
renamed regular file planted at `command[0]` after validation executes foreign
code through the real `Monitor` + `SubprocessAdapter`, writes a foreign
sentinel, and produces a `verified` unit.  The fix must bind the executable
digest (or pin the fd, or drop path-valued executables), make the digest/index
mandatory when roots are passed, and stop applying the interpreter-flag
restriction to the unit's own argv after the script.  The README/SCHEMA
"hardlink or rename" claim is false as written until then.
