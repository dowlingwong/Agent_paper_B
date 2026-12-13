# Independent review — `compute/20261213-02` batch host adapter (round 10, final tip)

**Verdict: ACCEPTED WITH CONDITIONS (one residual non-blocking condition, C6).**

Round 9 (`46c974775`) closes C1, C2, C3, C4 and C5 of
`REVIEW-VERDICT-i.json`, and closes the two safety-relevant halves of C6
(`adapter.starts == 1` on the executable hardlink/rename regressions and a
`TmuxAdapter` incomplete-approval case).  The remaining half of C6
(missing-script-digest, missing-executable-digest and wrapper
`--allowed-root`-without-index regressions) was not added.  Nothing in C1–C6 is
a production-path bypass, and no new blocking defect was reproduced.

Reviewer: `reviewer-batch-j`, a fresh independent reviewer.  I did not write this
delivery code.  Reviewed tip
`46c97477575ef70b6bb601b8c9cb04d6136a9e07` ("compute 02: close round-9
non-blocking conditions C1-C6; 100 tests") in the clean detached worktree
`/private/tmp/pb-review-20261213-02-j`.  All checks local.  No remote host,
scheduler, GPU, sealed input, seed, signed campaign, credential, release/gate/
C1/scoring path or sealed partition was touched.  Writes are this review,
`REVIEW-VERDICT-j.json`, and scratch probes under
`/private/tmp/pb-review-20261213-02-j-probes-j/`; no `r1/` file, `README.md` or
`SCHEMA.md` was modified and no branch was committed or pushed.

---

## 1. Delta and scope

`git diff --stat a9a693e06..HEAD` (round-9 review tip to this tip):

```
 docs/r1/reports/.../README.md                      |  16 +-
 docs/r1/reports/.../REVIEW-20261213-i-FINAL.md      | 255 +++++
 docs/r1/reports/.../REVIEW-VERDICT-i.json           |  59 +++
 docs/r1/reports/.../SCHEMA.md                      |  11 +-
 r1/batch/manifest.py                               |   4 +-
 r1/tests/test_batch_review_fixes.py                |  23 +-
```

The production-code delta is four lines of `manifest.py`: `-I` is added to
`SAFE_INTERPRETER_FLAGS` and a literal `--` is skipped before the script.  No
change was made to `wrapper.py`, `adapter.py` or `monitor.py` in this round;
C1, C3 and C4 are therefore documentation closures, which is the option the
round-i conditions explicitly allowed.

`grep` confirms the only production call site of `adapter.submit` is
`Monitor._refill` (`r1/batch/monitor.py:370`), and the only invocations of
`r1.batch.wrapper` are the two adapters (`adapter.py:278`, `adapter.py:466`).
The demo goes through `Monitor` (`r1/batch/demo.py:97`).

Key file hashes at the reviewed tip:

```
1f1631071e8fe4cd7f33a23ec42100862e83200ec4265b2b85b81e9ec960c64f  README.md
3b736c742a65fc58df6dad1c265fc77cababeed6060f4e05186b6328a73a085d  SCHEMA.md
ef34f2f97723bcbf9cb7dfbbd9a30abeaa19dc1ba602a46003cfcd261851f892  r1/batch/manifest.py
dad4270fbc5a0efd56b606e34564d2cff041bd7132428fe645d3ed244a9de449  r1/tests/test_batch_review_fixes.py
```

## 2. Methods and probes

- Read the round-i verdict/report, the round-9 delta, `manifest.py`,
  `wrapper.py`, `adapter.py`, `monitor._refill`/`_reconcile_unit`, the README
  §2/§5/§6/§7f/§8 text, `SCHEMA.md` §1/§5, and the changed tests.
- Ran the exact six-file batch set (below).
- Ran a fresh probe harness (`probe_j.py`) against this checkout for the
  production path `Monitor -> SubprocessAdapter -> r1.batch.wrapper`, plus a
  deterministic legitimate-run probe (`probe_legit.py`) that waits out the
  documented first-status-write window.
- Probed C1 (direct no-root wrapper), C2 (post-script paths), C3 (equivalent
  Local `Root` with default fields), C4 (bare executable), C5 (`--`/`-I`), and
  inspected the C6 tests for the specific variants the condition named.

## 3. C1–C6 closure table

| # | Round-i condition | Status at 46c974775 | Evidence |
|---|---|---|---|
| C1 | no-root wrapper fallback executes a tampered script | **CLOSED (documented fallback)** | README §6 lines 269–272 now say a direct `python -m r1.batch.wrapper` call without `--allowed-root` uses a compatibility/test fallback "not covered by the execution-time check; production code must come through the monitor". The behaviour is unchanged: probe `c1_no_root_wrapper` (nominal validate, then hardlink a foreign script, no `--allowed-root`) returned `rc=0`, `sentinel=true`, `state=done` — exactly the documented fallback. The production monitor always supplies roots, so it cannot reach this branch. No regression test pins the fallback; that is acceptable for a documentation-only closure but noted in §6. |
| C2 | dead post-script extra-path check vs stale README/test | **CLOSED (docs + test corrected)** | README §6 lines 262–267 now state that arguments after the script "are the script's own argv and may be path-valued"; the test is renamed `test_review_c_f1_module_is_refused_and_post_script_paths_are_data`. Probe `c2_extra_path` accepts `["python3", script, "/tmp/x.py"]` and `["python3", script, "x.py"]` as argv data (`script_index=1`). The now-unreachable branch still sits at `manifest.py:267-270`; it is dead code, not a safety claim (noted in §6). |
| C3 | `Root.script_index`/`script_sha256`/`executable_sha256` required, SCHEMA must say so | **CLOSED (SCHEMA states the requirement; adapter refuses pre-launch)** | `SCHEMA.md` §5 (lines 201–205) now says a replacement `StageManifest` "must supply `Root.script_index`, `Root.script_sha256` and, when `command[0]` is a path, a non-empty `Root.executable_sha256`" and that the adapter refuses to launch without them. Probe `c3_equivalent_local_root`: a `dataclasses.replace`d `Root` with the defaults gives `starts=0`, unit `failed`, monitor freeze `retry refused ... 'infrastructure_lost_ack' is not allowlisted`; the direct adapter raises `AdapterError: approved roots require the validated script index and digest`. The round-i condition offered "state that the fields are required **or** fail loudly in the monitor"; the SCHEMA route is satisfied. The monitor's downstream freeze wording is still obscure, noted in §6. |
| C4 | bare executable PATH-trust must be documented | **CLOSED** | README §6 lines 273–275: "**Bare executable names are PATH-trusted.** A path-valued `command[0]` is hashed and re-checked; a bare allowlisted name (`python3`) resolves from the inherited trusted PATH and is not content-bound." Probe `c4_bare_executable`: `executable_sha256 == ""` for bare `python3`, README bullet present. |
| C5 | `--`/`-I` pre-script forms narrowed without documentation | **CLOSED (allowed + documented)** | `manifest.py:222-223` skips `--`; `SAFE_INTERPRETER_FLAGS` now includes `-I`. Probe `c5_pre_script_flags`: `["python3", "--", script]` and `["python3", "-I", script]` both validate with `script_index=2`; `["python3", "-W", decoy, script]` is still refused. README §6 line 266 names "`--` and `-I` are accepted; `-c`, `-m`, `-W`, ... are refused". Test asserts both accepted forms. |
| C6 | test hardening: starts assertions and full H2 matrix | **PARTIAL** — starts assertions + `TmuxAdapter` added; missing-digest and wrapper cases not added | `test_batch_review_fixes.py:607` (`assert adapter.starts == 1`) and `:623` (`assert adapter2.starts == 1`) are present; `:662` adds `TmuxAdapter(_runner)` to the H2 test. But the H2 test still only calls `submit(..., allowed_roots=(root,))` with no `script_index` (`:656`, `:666`); `grep` finds no `script_sha256=`, `executable_sha256=`, or `--allowed-root` anywhere in `r1/tests/`. The code does refuse the missing-script-digest, missing-executable-digest and wrapper-without-index cases (probed: `AdapterError` for the first two; wrapper `rc=74`), but those regressions the condition asked for were not written. Non-blocking residual (`conditions` in the verdict JSON). |

## 4. Exact six-file test result

```
$ cd /private/tmp/pb-review-20261213-02-j
$ PYTHONPATH=$PWD /Users/wongdowling/anaconda3/bin/python3.11 -m pytest -q -p no:cacheprovider \
    r1/tests/test_batch_ledger.py r1/tests/test_batch_monitor.py \
    r1/tests/test_batch_isolation.py r1/tests/test_batch_admission.py \
    r1/tests/test_batch_review_fixes.py r1/tests/test_batch_demo.py
........................................................................ [ 72%]
............................                                             [100%]
100 passed in 5.30s
```

Exit 0.  Python 3.11.5, pytest 7.4.0.  Per-file runs:
`test_batch_ledger.py` 11 passed / `test_batch_monitor.py` 19 /
`test_batch_isolation.py` 6 / `test_batch_admission.py` 24 /
`test_batch_review_fixes.py` 39 / `test_batch_demo.py` 1
(`11 + 19 + 6 + 24 + 39 + 1 = 100`), matching the claimed 100.

Targeted re-runs of the changed regressions:
`test_review_h3_same_name_double_submit_claims_once`,
`test_review_h1_executable_hardlink_or_replace_after_validation_is_refused`,
`test_review_h2_adapter_refuses_roots_without_validation_digests` -> 3 passed.

## 5. Production-path probes that must stay closed

Each H1 scenario validates a benign stage manifest, plants the change after
validation, and runs the real `Monitor` + `SubprocessAdapter`.  The wrapper
refuses before writing `status.json`; the monitor then freezes read-only
(`acknowledged unit ... vanished from the adapter`) with no `verified` receipt.

| Probe | Launcher refusal (exact tail) | Sentinel | `starts` | Frozen |
|---|---|---|---|---|
| executable hardlinked to a foreign shell script | `REFUSE at execution time: executable .../run/python3 changed since validation` | absent | 1 | yes |
| executable replaced by `rename()` of a foreign regular file | `REFUSE at execution time: executable .../run/python3 changed since validation` | absent | 1 | yes |
| script hardlinked to a foreign file | `REFUSE at execution time: script .../run/unit.py changed since validation` | absent | 1 | yes |
| `code_root` parent-directory symlink | `REFUSE at execution time: script .../code/sub/later.py resolves outside the stage roots` | absent | 1 | yes |
| foreign module `python3 -m http.server` | validation refuses: `inline-code flag '-m' is refused` | n/a | 0 | n/a |
| foreign absolute script outside roots | validation refuses: `... is outside the stage run/code roots` | n/a | 0 | n/a |
| foreign executable named `python3` outside roots | validation refuses: `... is outside the stage run/code roots` | n/a | 0 | n/a |
| post-script foreign path (`["python3", script, "/tmp/evil.py"]`) | accepted as argv data (`script_index=1`), not executed | absent | n/a | n/a |

Legitimate absolute stage-script runs (`probe_legit.py`, which waits for the
wrapper's first status write to avoid the documented startup race) both verify:

```
bare python3, absolute script:  unit_state=verified status_state=done exit=0 starts=1 artifacts=[artifact.txt, console.log]
path-valued python3 (sha256-bound): unit_state=verified status_state=done exit=0 starts=1
  root.script_sha256 non-empty=True, root.executable_sha256 non-empty=True
```

The first probe pass also reproduced the README §6 "status read before the
wrapper's first write freezes read-only" window for a bare `python3` unit; the
deterministic wait removes that harness artefact.  It is the documented limit,
not a content-binding regression.

## 6. New findings and notes (non-blocking)

No new blocking defect was found: no production-path bypass, no duplicate live
submission, and no regression in the 100 tests.  The production chain still
enforces on every path that matters:

- `adapter.submit` is called only from `Monitor._refill`, which always passes
  `allowed_roots`, `script_index`, `script_sha256` and `executable_sha256`
  (`monitor.py:366-379`).
- A manifest from this tip's `manifest.validate` always has a non-empty
  `script_sha256` and, for a path-valued `command[0]`, a non-empty
  `executable_sha256`.
- The adapter refuses approved-roots submissions missing any field before it
  creates a claim or `Popen`; the wrapper re-checks both digests, the exact
  index, both roots and the executable/script before `Popen`.
- Same-name double submit is still fenced by the `O_EXCL` claim and the H3 test
  passes.

Non-blocking observations, recorded rather than raised as conditions beyond the
C6 residual:

1. **C6 residual (the one remaining condition).** Add regressions for
   `script_index` present with an empty script digest, a path-valued executable
   with an empty executable digest, and a direct wrapper invocation with
   `--allowed-root` but no index/digest (expect `rc=74`).  The code already
   behaves correctly in all three; the tests do not pin it.
2. **Dead branch remains.** `manifest.py:267-270` is unreachable after
   `script_index` is set; the docs/test were corrected instead of removing it.
   Harmless, but the code and the corrected contract no longer need it.
   Related wording: README line 264's "It refuses a second executable" is loose
   — a second path *after* the script is accepted as argv data and never
   executed (probe `c2_extra_path`), which the preceding sentence already says;
   a stricter phrasing would be "a second executable in the script slot".
3. **C3 monitor wording.** With a defaulted Local `Root`, the adapter raises a
   clear `AdapterError`, but the monitor catches it as an ambiguous submission
   and freezes with `'infrastructure_lost_ack' is not allowlisted`.  A
   `ManifestError`/`AdapterError`-specific message would be clearer; the SCHEMA
   now states the requirement, which is what the condition allowed.
4. **README §2 / SCHEMA §1 do not repeat the no-root wrapper caveat.** README
   §6 carries the fallback disclaimer; README §2 and SCHEMA §1 still phrase the
   wrapper re-check without the "when roots are supplied" qualification.  True
   for the production path, but a one-line qualifier would remove the last loose
   wording.
5. **No test pins the documented no-root fallback.** C1 is closed by
   documentation, so this is acceptable, but a test would prevent silent drift.

## 7. Limits of this review

- Tests were not run against a live tmux server; `TmuxAdapter` was exercised
  only through its pre-launch refusal and the existing injected runner tests.
- No GPU, remote host, scheduler, sealed input, credential, release/gate/C1/
  scoring path was touched.  Total GPU-hours: 0.
- The full `r1/tests` suite was **not** run (a separate final-tip capture is
  running), per instruction; only the six-file batch set and three targeted
  tests were run.
- The round-8 H5 check-then-`Popen` race remains a documented limit (README
  §7f) and was not re-raced; the deterministic post-validation plants above are
  all refused.
- The pre-validation/restart window (a file changed before the next
  `manifest.validate`) is outside this round's scope; the tip relies on
  `manifest.validate` as the trust boundary.

---

**Summary.**  C1, C2, C3, C4 and C5 are closed at `46c974775` (C1/C3/C4 by the
round-i-permitted documentation route, C2 by corrected docs/test, C5 by adding
`--`/`-I`).  C6 is partial: the `starts == 1` assertions and the `TmuxAdapter`
missing-index case were added, but the missing-script-digest,
missing-executable-digest and wrapper cases were not.  The six-file batch set is
**100 passed in 5.30s**.  Executable hardlink/rename, script hardlink,
`code_root` parent symlink and foreign module/script probes all stay closed with
the foreign sentinel absent, `starts == 1`, no `verified` unit and a read-only
freeze; legitimate bare and path-valued absolute stage-script runs verify.  No
new blocking defect was found; the one remaining C6 item is non-blocking test
hardening.
