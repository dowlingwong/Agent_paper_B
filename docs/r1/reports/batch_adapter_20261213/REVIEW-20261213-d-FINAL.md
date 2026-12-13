# Independent review — `compute/20261213-02` batch host adapter (round 4, final)

**Verdict: CHANGES REQUIRED.**

Reviewer: `reviewer-batch-d`, a fresh independent reviewer. Reviewed tip:
`d289cb405fa8723bc6bd06cedc9381f19382b5d1` ("compute 02: close round-3 review
F1-F6; 86 tests; matched tip suite"), parent `7f3dd91afff2d9cec2012d2a5492daa66ec47d8f`,
against `origin/main` `9e44891ca0d98675095dc4ad465e47160c8616fe`; branch started
at `70ba7fcee49eb864c6e2a22463c60bade2f50821`. Review checkout:
`/private/tmp/pb-review-20261213-02-d` (clean detached worktree). Reviewed UTC:
`2026-12-13T03:21:00Z`.

I did not write this code. I read the card (`tasks/compute/20261213-02-batch-host-adapter.md`
on `origin/coord/coordinator`), `BATCH_EXECUTION.md` §§1–5, `canon/README.md`
rules 7–8, the delivered `README.md`/`SCHEMA.md`, both prior reviews, and the
round-3 review/verdict. I ran the six-file batch set, the demo, repeated the
isolation tests, and wrote independent probes for F1–F5 and the F6/F8 evidence
claims. The only writes I made are this review, `REVIEW-VERDICT.json`, and
scratch fixtures under `/private/tmp/pb-review-20261213-02-d-probes/`. No
delivery file was edited, committed or pushed.

---

## 1. Scope audit

`git diff --name-status 9e44891ca..d289cb405` is 103 additions and one
modification. The additions are exactly `r1/batch/*.py`, the six
`r1/tests/test_batch_*.py`, and `docs/r1/reports/batch_adapter_20261213/`.
The one modification is the `papers/manuscript` gitlink:
`31a0483b0 -> 0e910ea0`. This is **not** a branch edit: the branch start
`70ba7fce` already has `0e910ea0`, and the newer `origin/main` (`9e44891ca`)
advanced the pin to `31a0483b0`; the branch is simply one main commit behind on
that submodule pin. No existing `r1` module is modified, and the base..tip diff
contains no sealed/credential/`_to_delete` path. `git diff 70ba7fce..tip` does
contain the published-main merge (planning docs), but those files are already in
the review base; relative to `9e44891ca` they are not delivery changes.

---

## 2. Test and demo execution

Interpreter Python 3.11.5, pytest 7.4.0,
`AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/harness-0af0a49c`.

The exact six-file command from the task:

```
$ AR_HARNESS_ROOT=... PYTHONPATH=$PWD python3.11 -m pytest -q -p no:cacheprovider \
    r1/tests/test_batch_ledger.py r1/tests/test_batch_monitor.py \
    r1/tests/test_batch_isolation.py r1/tests/test_batch_admission.py \
    r1/tests/test_batch_review_fixes.py r1/tests/test_batch_demo.py
........................................................................ [ 83%]
..............                                                           [100%]
86 passed in 5.51s
```

`--collect-only` confirms `86 tests collected`. The README §3 command (without
`AR_HARNESS_ROOT`) also gives `86 passed in 5.15s`, so the documented command is
valid. I repeated `r1/tests/test_batch_isolation.py` five times: `6 passed` each
run (2.8–3.0 s), so the cancellation/token tests are not flaky at this tip.

Demo on a scratch root:

```
$ PYTHONPATH=$PWD python3.11 -m r1.batch.demo --root /private/tmp/pb-review-20261213-02-d-demo2 \
    --units 2 --concurrency 2 --sleep 0.2 --interval 0.2 --ticks 5
{"engineering_only": true, "summary": {"counters": {"submitted": 2, "verified": 2,
 "failed": 0, "retried": 0, "orphans": 0}, "frozen": null, ...}}
EXIT=0
```

**Full `r1/tests` suite at the final tip.** The detached run at
`/private/tmp/pb-compute-02-suite.log` was still in progress when this review
was written: 14 lines, `[ 16%]`, no summary yet. I did not wait for it (per the
task). The branch's own full-suite capture is at `23075b56f`, not `d289cb405`.
The isolation argument is sound and I checked it: `grep -rn "r1\.batch" r1/tests`
finds it only in `r1/tests/test_batch_*.py`, and no non-test module imports it.
The final commit adds 12 cases to the batch set (parent `7f3dd91a`: `74 tests
collected`; tip: `86`; 74+12=86), all passing. Therefore the 23075 capture's
failure/error set cannot change at the final tip through those commits; the
final-tip six-file pass is sufficient for the isolation claim. It is not a
substitute for a final-tip full-suite capture, and the README should say so
explicitly rather than labelling 23075 as "tip" (§5, note below).

---

## 3. Per-finding closure

| Finding | Result at `d289cb405` |
|---|---|
| **F1** exclusion scan | **NOT CLOSED (BLOCKING).** Direct `python -c`, `bash -lc`, `python -m`, `awk`, `ssh`, `env`, `xargs`, `perl`, absolute foreign scripts and split `r1.c3` are refused. But a **relative script symlink to a foreign script is accepted and executed end-to-end**, and an **absolute foreign executable named `python3` is accepted and executed**. See §4.1. |
| **F2** wrapper-only SIGKILL window | **CLOSED for the safety property.** On-disk `state=running`, dead `pid`, no `child_pid`, live child → `SubprocessAdapter.status` = `unknown`; the real monitor freezes, writes no `retry`, submits nothing, and the first child stays alive. Non-blocking: the ledger unit stays `running` (not `unknown`), see §5.1. |
| **F3** negative reservations | **CLOSED.** `manifest.validate` refuses negative `reserved_bytes`/`peak_bytes`, negative `gpu_hours`/`cpu_hours`/`money_cny`, negative `caps.*`; `receipts.disk_admission` refuses negative `reserved`/`peak`/`pending`. See §4.3. |
| **F4** lost-ack streak / absence reset | **CLOSED.** Two distinct lost-ack roots produce `infra_roots=['r1','r2']`, exactly one retry, the second root refused and frozen; a new attempt starts at `absence_checks=0` and needs two fresh proofs. See §4.4. |
| **F5** GPU foreign memory | **PRIMARY CASE CLOSED; README STILL OVERCLAIMS (BLOCKING documentation, see §4.5).** `used>64 MiB`, no listed app → refused; missing UUID and a listed foreign app at `used=500` → refused. But a listed foreign app with total `used<=64 MiB` is **admitted** (`default_probe=True`, monitor `starts=1`), while README §6 (line 249) says "a card with a listed foreign compute app" is refused. |
| **F6/F8** evidence and documentation | **PARTIAL / STILL BLOCKING.** The demo-b `ledger.jsonl`/`ticks.jsonl` are now tracked; the demo-b provenance corrections and the six-file 86-test command are accurate; the cited hashes verify. But false/stale claims remain: `evidence/suite-env.txt:23` says `suite-tip.txt` is the `f34c392ab` run (it is the `23075b56f` part-A run); README §7c links `REVIEW-20261213-c-FINAL.md`, which is **not in the branch**; README §5's "20-minute invocation limit" is contradicted by the recorded 28:20 part-A and 33:10 base runs. See §4.6. |

---

## 4. Blocking findings (exact probes)

### 4.1 F1 is not closed — relative symlink and foreign executable still reach the scheduler

**Files:** `r1/batch/manifest.py:152-197` (`_check_command`), especially
`158-163` (executable allowlist by basename only) and `181-185` (relative
arguments are appended without `resolve()`); `r1/batch/wrapper.py:144`
(`Popen(command, cwd=run_dir)`).

Probe: `/private/tmp/pb-review-20261213-02-d-probes/probe_f1_exec.py`.

```
manifest.validate ACCEPTED command: ('python3', 'evil.py')
pre-created run_dir: .../f1exec/run/bbbbbbbbb-b5e6814bedf3-a01  evil.py -> .../f1exec/foreign.py
tick 1: {'submitted': 1, ...}
tick 2: {'checked': 1, 'completed': 1, 'verified': 1, ...}
SENTINEL EXISTS: True
SENTINEL: foreign script executed through a relative symlink
```

The validator only resolves **absolute** script arguments. `evil.py` is
relative; the wrapper runs it with `cwd=run_dir`, where it is a symlink to a
script outside `run_root`/`code_root`. This directly contradicts README.md:58
("exactly one non-flag argument must be a stage-local script that resolves
(symlinks included) under `host.run_root`/`host.code_root`") and SCHEMA.md:61-66
("resolves (symlinks included) ... an indirect executor cannot be launched
through the scheduler").

Second, independent bypass: the executable is allowlisted by **basename**, not
by path. Probe `/private/tmp/pb-review-20261213-02-d-probes/probe_f1f3f5.py`
and the inline `f1exe` probe:

```
ACCEPTED foreign executable basename python3: /private/tmp/.../f1exe/python3
sentinel: True foreign-executable
status: done 0
```

A manifest can name `/tmp/.../python3`, a foreign binary, and the wrapper runs
it with the stage-local `unit.py` argument. The allowlist therefore does not
ensure a real `python3`/`bash` is run. Together these are two independent
foreign-code paths through the scheduler; F1 as stated ("foreign script path",
"any indirect executor") is not closed.

**What would close it:** resolve `command[0]` (or require a bare name resolved
against a fixed trusted PATH, with any absolute path confined to the stage
roots/trusted interpreter prefixes); resolve relative script arguments against
`run_dir`/`run_root` with `Path.resolve()` and check the target, not just
`abspath`.

### 4.2 (supporting F1) The "exactly one script" rule over-refuses legitimate commands — HIGH, non-blocking

Same file, `167-196`. Every non-flag argument containing `/` or ending in a
script suffix is counted as a "script", so a legitimate command with a
path-valued argument is refused:

```
ACCEPTED  legit script + flag value no slash       :: ['python3', 'scripts/unit.py', '--seed', '7']
REFUSED   legit script + relative output path     :: exactly one stage-local script argument is required, found 2
REFUSED   legit abs script + abs output under run_root :: exactly one stage-local script argument is required, found 2
```

`python3 r1/train.py --out outputs/result.json` is a normal production shape
and is rejected. This is a safe-direction over-refusal (it cannot duplicate or
execute foreign code), but it makes the validator unusable for stage commands
that take path arguments. The rule should identify the script as the first
non-flag argument after the interpreter (or support `--`) and allow later data/
output arguments.

### 4.3 F3 closed

Probe `/private/tmp/pb-review-20261213-02-d-probes/probe_f1f3f5.py`:

```
REFUSED  reserved_bytes=-10GiB   :: roots[0]: reserved_bytes and peak_bytes must be non-negative
REFUSED  peak_bytes=-1           :: roots[0]: reserved_bytes and peak_bytes must be non-negative
REFUSED  gpu_hours=-0.1          :: roots[0]: 'gpu_hours' must not be negative
REFUSED  cpu_hours=-0.1          :: roots[0]: 'cpu_hours' must not be negative
REFUSED  money_cny=-0.1          :: roots[0]: 'money_cny' must not be negative
REFUSED  caps.gpu_hours=-1       :: caps.gpu_hours must be non-negative
REFUSED  caps.max_units=-1       :: caps.max_units must be positive
REFUSED  disk_admission reserved=-10GiB :: ('disk admission refused: reserved_bytes is negative ...',)
REFUSED  disk_admission peak=-1         :: ('disk admission refused: peak_bytes is negative ...',)
REFUSED  disk_admission pending=-1      :: ('disk admission refused: pending_bytes is negative ...',)
```

### 4.4 F4 closed

Probe `/private/tmp/pb-review-20261213-02-d-probes/probe_f4.py` (lost-ack
adapter, real monitor):

```
tick 1: submitted 2, units r1/r2 = unknown attempt 1
tick 2: r1/r2 each absence_checks=1, no terminal
tick 3: frozen='retry refused ...: two distinct roots with infrastructure failure: [\'r1\', \'r2\']'
        infra_roots=['r1','r2']  units={r1: retry_pending, r2: failed}
        retries=[('...', 'infrastructure_lost_ack', {'streak': ['r1']})]  adapter.starts=2
TWO-ROOT PASS
```

Absence reset: attempt 2 starts at `checks=0`, the next tick is `checks=1`
(no terminal), the following tick `checks=2` terminals, and the retry is then
refused (`unit already used its 1 retry`); total `proved_absent=4`, one retry.
`RESET PASS`.

### 4.5 F5 primary case closed, but README §6 still overclaims — BLOCKING documentation

Probe `/private/tmp/pb-review-20261213-02-d-probes/probe_f5.py` with a fake
`nvidia-smi`:

```
missing uuid (other card) -> False
used=500 no apps          -> False
used=500 foreign app      -> False
used=20  foreign app      -> True      <-- admitted
used=64  foreign app      -> True      <-- admitted
used=65  no apps          -> False
used=0   free             -> True

monitor admission with default_probe (no injected probe):
  used=500 no apps    -> starts=0
  used=20 foreign app -> starts=1
```

The round-3 F5 requirement (foreign used memory with **no** listed compute app)
is fixed. But `gpu.assert_free` returns at `used <= 64` before inspecting
`snap.apps` (`gpu.py:88`), so a listed foreign compute app is admitted while
the card is at/below 64 MiB. README.md:249 says the monitor refuses "a card
with a listed foreign compute app" without that qualification. That is a false
claim and a (small) violation of the card's "never touching another owner's
process". If the intent is the 64 MiB threshold, the README must say so; if the
claim is intended literally, the code must check `apps` before the early
return.

### 4.6 F6/F8 — false/stale evidence and documentation remain

1. **`evidence/suite-env.txt:23` is stale and false.** It says
   "`suite-tip.txt` is the capture of the tip run on `f34c392ab`." The actual
   `suite-tip.txt` summary is `155 failed, 5605 passed, 183 skipped, 25 errors
   in 1700.91s`; `5564 - 32 + 73 = 5605`, i.e. the **`23075b56f` part-A** run
   (README §5 itself says `23075b56f`). At `f34c392ab` the batch set was 60
   tests, which would give 5592 passes, not 5605. This is a false claim in a
   tracked evidence file; `suite-env.txt` was last touched by `23075b56f`
   (`git blame` line 23) and was not updated by the final commit.

2. **README §7c links a file that is not in the branch.** README.md:320-321
   says the round-3 review is "preserved as
   [`REVIEW-20261213-c-FINAL.md`](REVIEW-20261213-c-FINAL.md)". `git ls-files
   docs/r1/reports/batch_adapter_20261213/REVIEW-20261213-c-FINAL.md` returns
   nothing; `ls` of the report directory shows only `REVIEW-20261213-a` and
   `-b`. The file exists only in `/private/tmp/pb-review-20261213-02-c`, not in
   the delivery. The word "preserved" is false and the link is dead.

3. **README §5's split rationale is contradicted by its own numbers.**
   README.md:210-211 says "a single process exceeds the compute worker's
   20-minute invocation limit", so the tip was split into part A and part B.
   Part A itself is `1700.91s (0:28:20)` and the base whole-suite run is
   `1990.80s (0:33:10)`; neither is under 20 minutes. Either the limit claim or
   the split rationale is stale. (The split itself is harmless and the
   comparison passes.)

4. Minor stale/overbroad README statements in the same area: §1's file table
   (README.md:10-24) still lists only four test files and omits
   `test_batch_review_fixes.py` and `test_batch_demo.py`; §5 line 225 says "the
   final commit adds 13 more regression tests", but the final commit adds 12
   (74 at `7f3dd91a` -> 86 at `d289cb405`; the 13th is the `7f3dd91a` demo
   test). These are documentation-grade, but the rule is that stale claims are
   blocking.

---

## 5. Non-blocking findings

### 5.1 MEDIUM — Adapter `unknown` does not transition the ledger unit to `unknown`

`monitor.py:176-183` calls `record_poll(key, "unknown")`, but `ledger.py:334-341`
only updates `last_remote_state`; it sets `state="running"` only for a `running`
poll. My F2 probe shows the adapter status is `unknown`, the freeze is written,
and no retry/duplicate occurs, but the unit remains `state='running'` and
`absence_checks=[]` (`unit: {'state': 'running', ...}`). README §2 says "the
unit is `unknown` and the monitor freezes"; at the ledger/report level it is
still `running`. The safety property (freeze, no retry) holds; the batch
report's unknown-job accounting would be wrong. Either record an `unknown`
event/state or phrase the README as "adapter status unknown".

### 5.2 MEDIUM — The §4.2 GPU evidence predates the F5 hardening

`evidence/gpu-probe-b.json` has `before.memory_used_mib=394` with
`before.apps=[]`. Under the current `gpu.assert_free` (and therefore
`gpu.main`'s first `assert_free(before, ...)`), that card is now refused. So
the §4.2 real probe cannot be reproduced on the same host under the delivered
code, and it does not demonstrate the current admission path. The README marks
the post-spawn occupancy as a non-claim, but not this provenance point. Record
the probe as pre-F5 or re-run it on a card that the current code admits.

### 5.3 MINOR — Defense-in-depth gaps

- `receipts.cap_admission` accepts negative `used_*`/`unit_*`/`cap_*` values
  (`cap_admission(... used_gpu_hours=-100, cap_gpu_hours=0) -> True`). Not
  reachable from a validated manifest (validation refuses negative caps/
  charges), but the pure function should refuse negatives too.
- `manifest.validate` converts `reserved_bytes`/`peak_bytes` with bare `int()`;
  `reserved_bytes=1.5` is accepted as `1`, and a non-numeric string raises
  `ValueError` rather than `ManifestError`. Minor type/truncation hardening.
- `adapter._pid_alive(None)` returns `True`, so a `status.json` with
  `state=running` and a missing/zero `pid` is polled forever without a freeze.
  A missing pid should be ambiguous/unknown, not "alive".

### 5.4 MINOR — SCHEMA event list omits `infra_streak`

`SCHEMA.md:104-108` lists event kinds and does not include `infra_streak`, but
`ledger.py:387,514-515` writes it and the new demo-c evidence contains
`infra_streak` events (`seq 32, 36`). The Local interchange needs this kind.

### 5.5 MINOR — Regression-test coverage still misses the residual paths

- No test for a relative script symlink or a foreign executable named `python3`
  (F1 residual).
- `test_review_c_f2_dead_wrapper_without_child_pid_is_unknown_not_failed` only
  calls `adapter.status`; it does not run the monitor, so the freeze/no-retry
  half of F2 is not pinned by the suite (my probe covers it).
- The F5 test only calls `assert_free` on `used=500` and `used=20` with no app;
  it does not cover a listed foreign app at `used<=64`.
- No test for legitimate path-valued arguments (over-refusal).
- The §3 matrix (README.md:88-127) lists round-2 tests but not the new
  round-3 F1–F5 tests.

### 5.6 MINOR — Demo-c narrative is not fully evidenced

`evidence/demo-c/` verifies the body digest, job IDs 3059036/3059037, the
writer takeover and the 2/2 summary. The "monitor pid 3059032" is not present
in any tracked evidence, and the ledger does not record a checkout path, so
"two separate copies of the tip code, code-c/code-d" is narrative rather than
evidence. The tick stream does show two sessions (tick IDs restart), which
supports a restart.

---

## 6. Evidence audit (F6/F8 detail)

- `demo-b` ledger: 14 events, sequence
  `writer_acquired, stage_init, reserve, submitted, reserve, submitted,
  writer_acquired, writer_takeover, terminal, charge, receipt, terminal, charge,
  receipt`; 2 submitted/2 verified; `stage_body_digest` =
  `beab34c58aaa8f6895bc3256af8d384d8843e05a6a1579307402734a4788f3b3`; the
  tracked `writer.stale.09cf7d9d...` exists. The README §4.1 claims match.
- `demo-b/ledger/ledger.jsonl` and `demo-b/ticks.jsonl` are tracked
  (`git ls-files`), although `.gitignore:49` ignores `*.jsonl`; they were
  force-added. `demo-b-driver.log` is 0 bytes, as documented.
- `demo-b/manifest.json` does not load under the tip validator
  (`ManifestError: inline-code flag '-c' is refused`), as README §4.1 says.
- `demo-b` provenance: `git diff --name-only f78af7237..HEAD -- r1/batch`
  returns exactly 8 modules (`adapter, demo, gpu, ledger, manifest, monitor,
  receipts, wrapper`), so "eight modules changed" is accurate.
- `demo-c` ledger: 38 events, 2 submitted/2 verified/0 failed/0 retried/0
  orphans; body digest `ed6f2c81c80708cc60c528fef7aa7108df516a2d5485f6ce8be39debb857dcf2`;
  job IDs 3059036/3059037; `writer.stale.3cd43cdd...` tracked; `driver-b.log`
  carries the 2/2 summary; `driver-a.log` is 0 bytes. These match README
  §4.1b.
- GPU hash: `sha256sum evidence/gpu-probe-b.json` =
  `47fa422f64d1a622fba1ebc338056cc0881024008e8dbc23b2fa4001ff2b5205`, matching
  the README's `47fa422f…`.
- Suite logs: `suite-base.txt` is the complete whole-suite capture
  (`155 failed, 5564 passed, 183 skipped, 25 errors in 1990.80s`);
  `suite-tip.txt` is a complete part-A capture (`155 failed, 5605 passed, 183
  skipped, 25 errors in 1700.91s`); `suite-tip-a4.txt` is `32 passed`. Running
  `compare_suite.py suite-base.txt -- suite-tip.txt suite-tip-a4.txt` gives
  `NEW ON TIP (0)`, `ONLY ON BASE (0)`, `VERDICT: PASS`. The failure-ID
  comparison is accurate. `suite-tip.txt` is not a final-tip capture, and
  `suite-env.txt:23` mislabels it as `f34c392ab` (see §4.6).
- `REVIEW-20261213-c-FINAL.md` is not tracked in the branch (see §4.6).

---

## 7. Limits

- I did not run a final-tip full `r1/tests` suite; the detached run was at
  `[ 16%]` with no summary when I finished, and I did not wait. The isolation
  argument (no non-batch importer of `r1.batch`) plus the final-tip 86-test
  batch pass supports the "no new full-suite failure IDs" claim; it does not
  replace a final-tip capture.
- I did not touch the remote TASL-2 host; the GPU-probe byte-identity claim is
  unverified (the README acknowledges this).
- I did not rerun the real deepthought demo-c; I audited its tracked evidence.
- The F1 end-to-end probes used harmless local sentinels and scratch roots
  under `/private/tmp`; no evidence, GPU, sealed data or remote host was
  touched.

---

## 8. Verdict

**CHANGES REQUIRED.** F2, F3 and F4 are closed and independently reproduced.
F1 is not closed: a relative symlink to a foreign script and an absolute
foreign executable named `python3` both pass validation and execute through
the real monitor/`SubprocessAdapter`, contradicting README/SCHEMA. F5's primary
case is fixed but its README claim about a listed foreign app is false at
`used<=64 MiB`. F6/F8 fixed the demo-b raw files and most provenance, but
`evidence/suite-env.txt:23`, the missing `REVIEW-20261213-c-FINAL.md` link, and
the 20-minute split rationale are false/stale, which is blocking under the
review rules. The over-refusal of path-valued command arguments is a HIGH
functional regression to fix with F1.
