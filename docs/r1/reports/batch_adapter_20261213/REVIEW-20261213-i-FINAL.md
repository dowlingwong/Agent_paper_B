# Independent review — `compute/20261213-02` batch host adapter (round 9, final tip)

**Verdict: ACCEPTED WITH CONDITIONS.**

The tip does close the three residuals that round 8 returned CHANGES REQUIRED for.
The executable **content** is now bound: `manifest.validate` records a sha256 for a
path-valued `command[0]`, the monitor passes it with the script index and script
sha256, and `wrapper._verify_command` recomputes both immediately before `Popen`.
A hardlink, rename, or in-place content change of the executable or the script
after validation is refused at execution; the foreign sentinel is absent and the
unit never reaches `verified`.  Digest/index enforcement is no longer silent when
approved roots are supplied: `SubprocessAdapter` and `TmuxAdapter` raise
`AdapterError`, and the wrapper returns 74.  Options after the script are accepted
as unit data; a valued flag before the script (`-W`) is still refused.

No blocking finding was reproduced through the production path
`Monitor -> SubprocessAdapter/TmuxAdapter -> r1.batch.wrapper -> Popen`.  The
conditions below are reproducible residuals that should be fixed or documented
before the next production stage; none of them reopens H1/H3 through the monitor.

Reviewer: `reviewer-batch-i`, a fresh independent reviewer.  I did not write this
delivery code.  Reviewed tip `a9a693e06db90c11c6cca1c483dac6b144a8fef6`
("compute 02: close round-8 executable-digest and post-script argv findings;
100 tests") in the clean detached worktree
`/private/tmp/pb-review-20261213-02-i`.  Delta reviewed:
`git diff 310a76783..HEAD`.  All checks local; no remote host, scheduler, GPU,
sealed input, seed, signed campaign, credential, release/gate/C1/scoring path was
touched.  Writes are this review, `REVIEW-VERDICT-i.json`, and scratch under
`/private/tmp/pb-review-20261213-02-i-probes/`.  No `r1/` file, `README.md` or
`SCHEMA.md` was modified and no branch was pushed.

---

## 1. Delta and scope

The production delta is the four modules plus tests and docs:

- `r1/batch/manifest.py`: `CommandSpec`; `Root.script_index`, `script_sha256`,
  `executable_sha256`; a path-valued executable must be an existing regular
  non-symlink file that resolves under `host.run_root`/`host.code_root`, and is
  hashed at validation; the script is hashed at validation; interpreter/shell
  flags before the script are restricted to `SAFE_INTERPRETER_FLAGS` /
  `SAFE_SHELL_FLAGS`; arguments after the script are treated as data.
- `r1/batch/monitor.py`: passes both roots plus `script_index`, `script_sha256`
  and `executable_sha256` to `adapter.submit`.
- `r1/batch/adapter.py`: `submit` gains keyword-only approval parameters;
  `SubprocessAdapter` and `TmuxAdapter` refuse approved roots without the script
  index/digest (and without the executable digest when `command[0]` is
  path-valued), and forward all four to the wrapper (shell-quoted in tmux).
- `r1/batch/wrapper.py`: `_verify_command` re-checks the path-valued executable,
  the exact `script_index`, both roots and both digests immediately before
  `Popen`; the no-root compatibility branch keeps the old best-effort check.
- tests: +8 regressions relative to `310a76783` (five round-g, three round-8:
  H1 executable hardlink/rename, H2 adapter incomplete approval, H3 post-script
  argv); `test_batch_admission.py`/`test_batch_monitor.py` fixtures now create
  real stage-local scripts.
- docs: `README.md` §2/§7f and `SCHEMA.md` name the executable+script digest,
  exact index and both roots; the example no longer uses `-m`.

I read the current `manifest.py`, `adapter.py`, `wrapper.py`, `monitor.py`, the
four changed test files and the README §2/§3/§5/§6/§7e/§7f and SCHEMA text.  I
did not re-audit the ledger/receipt/cancellation machinery outside this delta.
Probe harnesses: `probe_i.py`, `probe_clean.py` and the inline wrapper matrix
under `/private/tmp/pb-review-20261213-02-i-probes/`.

## 2. Test result at the exact tip

```
$ cd /private/tmp/pb-review-20261213-02-i
$ PYTHONPATH=$PWD /Users/wongdowling/anaconda3/bin/python3.11 -m pytest -q -p no:cacheprovider \
    r1/tests/test_batch_ledger.py r1/tests/test_batch_monitor.py \
    r1/tests/test_batch_isolation.py r1/tests/test_batch_admission.py \
    r1/tests/test_batch_review_fixes.py r1/tests/test_batch_demo.py
........................................................................ [ 72%]
............................                                             [100%]
100 passed in 5.25s
```

Exit 0.  Python 3.11.5, pytest 7.4.0.  Per-file collection:
`11 + 19 + 6 + 24 + 39 + 1 = 100`, matching README §3/§7f.  The 39 in
`test_batch_review_fixes.py` includes the three new round-8 cases (the five
round-g cases were already present at the h tip `a72926502`).

## 3. H1 — executable content is now bound (closed)

Scenario: validate `<run_root>/python3` as a benign regular executable and a
benign `<run_root>/unit.py`, plant foreign content after validation, run the
**real** `Monitor` + `SubprocessAdapter`.  Each probe uses a unique sentinel
outside the stage roots.

| Probe | Launcher refusal | Sentinel | Unit state |
|---|---|---|---|
| executable hardlinked to a foreign shell script after validation | `executable ... changed since validation` | absent | `submitted`, frozen |
| executable replaced by `rename()` of a foreign regular file | `executable ... changed since validation` | absent | `submitted`, frozen |
| script hardlinked/replaced by rename after validation | `script ... changed since validation` | absent | `submitted`, frozen |
| path-valued executable replaced by a symlink (round-g probe) | `executable ... is a symlink at execution time` | absent | `submitted`, frozen |
| `code_root` parent-directory symlink (round-g probe) | `script ... resolves outside the stage roots` | absent | `submitted`, frozen |

The wrapper refuses before `status.json` is written, so the monitor sees an
acknowledged unit disappear and freezes read-only: no retry, no new submission,
no `verified` receipt.  `adapter.starts == 1` in each case.  This is a genuine
content binding: a regular, non-symlink, in-root file with different bytes is
rejected, which the round-8 review showed the previous tip accepted.

The legitimate absolute stage-script case still runs and verifies:

- `["<run_root>/python3", "<run_root>/unit.py"]` -> `verified`, exit 0,
  `starts=1`, artifact written.
- `["python3", "<run_root>/unit.py"]` (bare allowlisted name) -> `verified`,
  exit 0, `starts=1`.

## 4. H2 — roots now require the validated digests (closed for the adapters)

Direct calls with approved roots and incomplete approval are refused **before**
a claim/Popen:

| Call | Result |
|---|---|
| `SubprocessAdapter.submit(..., allowed_roots=(root,))` | `AdapterError: approved roots require the validated script index and digest` |
| `... allowed_roots=(root,), script_index=1` (no digest) | same `AdapterError` |
| `... allowed_roots=(root,), script_index=1, script_sha256=...` (no executable digest) | `AdapterError: approved roots require the validated executable digest` |
| `TmuxAdapter.submit(..., allowed_roots=(root,))` | same `AdapterError` |
| direct `r1.batch.wrapper --allowed-root <root> -- python3 <script>` (no index/digest) | exit 74, `REFUSE at execution time: the validated script index is missing or outside the command` |

A mismatched in-range index/digest and a forged executable digest are refused
by the wrapper (`script ... changed since validation`,
`executable ... changed since validation`; index 0/out-of-range refused).  A
direct caller that supplies a self-consistent digest for a different file is
accepted by the wrapper, as expected: the wrapper trusts the digest argument,
and in production that argument comes from `manifest.validate`.

## 5. H3 — options after the script are unit data (closed; two limits)

The flag allowlist now applies only before `script_index`:

| Command | Result |
|---|---|
| `["python3", "<run>/unit.py", "--config", "cfg.yaml"]` | accepted, `script_index=1` |
| `["python3", "<run>/unit.py", "-c", "payload", "-W", "x"]` | accepted, `script_index=1`; runs and verifies |
| `["python3", "-u", "<run>/unit.py", "--config", "cfg.yaml"]` | accepted, `script_index=2` |
| `["python3", "-W", "<run>/decoy", "<run>/unit.py", "payload"]` | refused: `flag '-W' is not an allowed boolean flag` |
| `["python3", "-c", "print(1)"]` / `["python3", "-m", "http.server"]` / `["bash", "-lc", "id"]` | refused |

A production command with a valued flag before the script is still refused by
design (the round-g `-W` decoy).  Two narrower limits are noted in §9.

## 6. Prior round-g probes remain closed

- absent script -> refused at validation;
- `-W` value occupying the script slot -> refused at validation;
- executable symlink planted after validation -> refused at execution;
- `code_root` parent-directory symlink -> refused against both roots;
- script hardlink/symlink/rename -> refused by the script digest.

## 7. Additional bypass attempts (all local)

| Attempt | Result |
|---|---|
| forged/omitted digests with approved roots | refused (adapter or wrapper, §4) |
| wrong script index (0, out of range, points at a flag) | refused by wrapper |
| in-range index pointing at a different file with its own digest | wrapper accepts; caller-supplied approval is self-consistent, no monitor path |
| bare executable name vs path | bare `python3` is accepted and verified; no executable digest is recorded for bare names (see C4) |
| hide a script behind a flag before/after the script | pre-script only reviewed boolean flags are accepted; post-script tokens are data and are not executed by the interpreter |
| path traversal in roots / `code_root` vs `run_root` | validation resolves the script/executable under either root; the wrapper re-resolves both roots and both files; no traversal bypass reproduced |
| `TmuxAdapter` quoting | end-to-end through a local `bash -c` runner with a root `we ird'root` and run dir `run dir's`: submit succeeded, wrapper ran, status `done`, artifact present |
| monitor/adapter disagreement | `SyntheticAdapter` accepts `allowed_roots` without digests, but executes nothing; the only production caller (`Monitor._refill`) always passes both roots and all three approval fields |
| direct `wrapper` invocation without `--allowed-root` | still uses the compatibility branch; a post-validation hardlinked foreign script ran (sentinel written, status `done`).  Reproduced, but not reachable through `Monitor`/the adapters (C1) |

## 8. No production path skips enforcement

`grep` shows `adapter.submit` is called only from `Monitor._refill`, and the
wrapper is started only by the two adapters.  The monitor always supplies
`host.run_root` (required) and `host.code_root` when present, plus the three
approval fields from the validated `Root`.  A `Root` produced by this tip's
`manifest.validate` always has a non-empty `script_sha256` and, for a
path-valued executable, a non-empty `executable_sha256`, so the adapter's
`if allowed_roots` branch cannot be tripped by a normal manifest.

## 9. Conditions (non-blocking, reproducible)

**C1 — the no-root wrapper fallback still executes a tampered script.**  A
direct `python -m r1.batch.wrapper --run-dir ... --name ... --unit-key ...
--token ... -- python3 <tampered-script>` (no `--allowed-root`) uses the legacy
branch at `wrapper.py:166-180`; after a nominal `validate`, replacing the script
with a hardlink to a foreign file wrote the sentinel and left `status.json` at
`done`/exit 0.  This is the H2 "opt-in" residual: enforcement is mandatory only
when roots are supplied.  It is not reachable through `Monitor` (which always
supplies roots) and a direct caller can already run arbitrary commands, so it is
not blocking, but `README.md` §2/SCHEMA currently state the wrapper re-checks
unconditionally.  Recommend requiring `--allowed-root` (with an explicit
test-only opt-out) and adding a direct-wrapper regression; at minimum document
the fallback.

**C2 — the post-script extra-path check is dead code and a doc/test claim is
stale.**  In `manifest._check_command`, once `script_index` is set the loop
`continue`s at the top, so the `if "/" in arg or arg.endswith(...)` branch at
`manifest.py:265` is unreachable.  `["python3", "<run>/unit.py", "/tmp/x.py"]`
and `["python3", "<run>/unit.py", "x.py"]` are accepted (they are passed to the
script as argv, so no foreign execution).  But `README.md:263-264` still says
the validator "refuses additional path-valued data/output arguments", and
`test_batch_review_fixes.py:339 test_review_c_f1_module_and_multiple_scripts_are_refused`
now asserts the opposite of its name (the second script path is accepted as
data).  Restore the check if the documented contract is intended, or remove the
stale claim and rename the test.

**C3 — the interchange contract `SCHEMA.md` §5 does not name the new required
fields.**  `Root.script_index`/`script_sha256`/`executable_sha256` default to
`1`/`""`/`""`.  A Local validator that returns an "equivalent object" (explicitly
allowed at `SCHEMA.md:201`) without the new fields causes the adapter to refuse
before launch; I reproduced this with a `StageManifest` whose `Root` has the
defaults: `starts=0`, unit `unknown` then `failed`, and a freeze with
`retry refused ... 'infrastructure_lost_ack' is not allowlisted`, rather than a
clear manifest error.  State that the fields are required (or make the monitor
raise a `ManifestError`/`AdapterError` that says so).

**C4 — only path-valued executables are content-bound.**  For
`command[0] == "python3"` `executable_sha256` is empty and the wrapper does not
hash the PATH-resolved interpreter.  That is fine if PATH is trusted; document
that a bare allowlisted name must resolve from a trusted PATH and that only
path-valued executables get the executable digest.

**C5 — the pre-script flag allowlist refuses two common no-value forms.**
`["python3", "--", "<run>/unit.py"]` and `["python3", "-I", "<run>/unit.py"]`
are valid invocations that the parent tip accepted and this tip refuses
(`flag '--'/-'I' is not an allowed boolean flag`).  This is a deliberate
narrowing but is not listed in README §6; add `--` (and reviewed no-value flags
such as `-I` if desired) or document the limit.

**C6 — test hardening.**  The new executable hardlink/rename regression asserts
`sentinel` absence and `state != verified` but not `adapter.starts == 1` (the
symlink test does); add that assertion.  The H2 regression covers only
`SubprocessAdapter` with a missing index; add the TmuxAdapter and
missing-script-digest/executable-digest/wrapper cases that the code now handles.

## 10. Limits of this review

- Tests were not run against a live tmux server; `TmuxAdapter` quoting was
  exercised with an injected local `bash -c` runner, not `tmux new-session`.
- The round-8 H5 check-then-`Popen` race remains documented in README §7f and was
  not re-raced; the deterministic post-validation plants are all refused.
- The full `r1/tests` suite was not run (a separate final-tip capture is
  running), per the task instruction.
- The pre-validation/restart window (a file changed before the next
  `manifest.validate`, e.g. across a monitor restart) is outside the
  post-validation scope of this round; the tip relies on `manifest.validate` as
  the trust boundary and on roots being writable only to the stage's own units.

---

**Summary.**  H1, H2 (as scoped to calls with approved roots) and H3 are closed
with reproducible evidence through the real monitor and adapters; the four
round-g probes stay closed and the legitimate absolute stage-script case still
runs and verifies.  Six-file batch set: **100 passed**.  The conditions above
are documentation, compatibility and test-hardening items plus the explicit
no-root wrapper fallback; none is a production-path bypass of the H1–H4 claims.
