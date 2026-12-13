# Independent review — `compute/20261213-02` batch host adapter (round 3, final)

**Verdict: CHANGES REQUIRED.**

Reviewer: `reviewer-batch-c`, a fresh independent reviewer. Reviewed tip:
`7f3dd91afff2d9cec2012d2a5492daa66ec47d8f` ("compute 02: repair the engineering
demo under the hardened manifest; run at tip"), parent
`23075b56f9ce63e9a5716df4628d58d28c13e87b`, against `origin/main` `9e44891ca`
(branch started at `70ba7fce`). Review checkout:
`/private/tmp/pb-review-20261213-02-c`. Delivery worktree (read-only for this
review): `/private/tmp/pb-compute-274-code`. Reviewed UTC:
`2026-12-13T02:59:30Z`.

I did not write any of this code. I read the card, `BATCH_EXECUTION.md` §§1–5,
`README.md`, `SCHEMA.md`, both prior reviews, all ten `r1/batch/*.py` modules,
all six `r1/tests/test_batch_*.py` files, and every tracked file under
`evidence/`. I ran the documented test command, the engineering demo at both
the parent and the new tip, and independent probes for every round-2 finding.
The only writes I made are this review, `REVIEW-VERDICT.json`, and scratch
files under `/private/tmp/pb-review-scratch-c/`. No delivery file was modified,
committed or pushed.

The branch diff is additions only: `r1/batch/`, six `r1/tests/test_batch_*.py`,
and `docs/r1/reports/batch_adapter_20261213/`; no existing source or test module
is modified, and no credential, sealed content or `_to_delete` path appears.

---

## 1. What changed since round 2, and what I verified

The tip claims to close round-2 B1, B2, H1, H2, H3, H4, M4 and m1, and to
document M1–M3, M5–M6, m2–m4. The new tip `7f3dd91a` additionally repairs the
engineering demo, which the B1 hardening had broken.

| Round-2 finding | Tip's claim | Independent result |
|---|---|---|
| **B1** exclusion scan bypassable | inline code, substitution and foreign script paths refused | **NOT CLOSED.** Direct forms are refused, but `awk` (and `ssh`/`env`) still carries an arbitrary foreign script through validation; I executed one through the monitor. A concatenated `r1.c3` payload is also accepted. |
| **B2** disk admission ignored in-flight reservations | `_admit` sums every live unit | **CLOSED.** 10 GiB free, 2×3 GiB reserved → 1 start; 2×2 GiB → 2; reserved+peak and peak-only cases also counted. |
| **H1** post-launch submit exception retried | generic exception → `unknown`, reconcile by name | **CLOSED** on the intended path: synthetic and real subprocess post-launch raises → `unknown` → `verified`, 1 start, 1 physical execution. |
| **H2** wrapper-only death left child alive | `child_pid` is read; live child → `unknown` → freeze | **NOT CLOSED.** If `child_pid` is present, the fix works (unknown + freeze). If SIGKILL lands between `Popen` and the `child_pid` write, the status is `running` with `pid` dead and no `child_pid`; the adapter reports `failed / infrastructure_node`, and the monitor retries. I caught the real window 51/120 and drove the real monitor to start attempt 2 while the first child was still alive. |
| **H3** stable-name check-then-act | `O_EXCL` claim admits one launcher | **CLOSED.** 100/100 simultaneous same-name submits produced 1 launcher and 0 physical duplicates. |
| **H4** GPU probe not wired | `default_probe` used when no probe injected | **PARTIAL.** Missing UUID and a card with a listed foreign compute app are blocked (0 starts). A card with 500 MiB used but no listed compute app is admitted (1 start). Post-spawn occupancy remains an explicit non-claim. |
| **M4** streak never resets | same-root retry success keeps; different-root success resets | **CLOSED as stated** for `infrastructure_node`; the test passes. A separate lost-ack streak gap remains (F4). |
| **m1** orphan event missing | `record_orphan` + counter | **CLOSED.** Test passes; event and counter are written. |
| **M1** thin receipts | documented limit | Documented in README §6; no manifest/CLI channel for `expected_pins`/`required_artifacts`. |
| **M2** request-ID/port/cache/service isolation | documented limit | README §6 says it was not run. |
| **M3** interrupt adapter/different checkout | documented limit | README §6 says monitor-crash, same checkout. |
| **M5** stale demo provenance | "corrected" | **NOT accurately closed.** §4.1 still says later commits add "documentation/evidence only, not adapter code" (false), and the demo-b raw files are not in the branch (F5/F6). The new tip repairs the demo path but adds no tip-time raw evidence. |
| **M6** A/A not full restore | documented limit | README §6 says so. |
| **m2** unsupported evidence claims | ~17.5 s corrected; estimates marked | Partly; the raw `ledger.jsonl`/`ticks.jsonl` are not tracked, and `demo-b-driver.log` is empty (F6). |
| **m3** duplicate tick id | documented | Documented; `ticks.jsonl` is not in the branch. |
| **m4** narrow races | `frozen()` read once; torn line raises `LedgerCorrupt` | `frozen()` is read once; a torn event line raises `LedgerCorrupt`, but the monitor still tracebacks on a corrupt snapshot/`state.json`/status instead of freezing (F10). |

The **new tip `7f3dd91a`** does fix the demo functional defect. At the parent
`23075b56f`, `r1.batch.demo` produced `python3 -c` commands that the same
`validate()` rejects:

```
$ cd /private/tmp/pb-review-20261213-02-c
$ PYTHONPATH=$PWD python3.11 -m r1.batch.demo --root /private/tmp/pb-review-scratch-c/demo-tip \
    --units 2 --concurrency 2 --sleep 0.2 --interval 0.2 --ticks 2
...
r1.batch.manifest.ManifestError: roots[0]: inline-code flag '-c' is refused; use a script under the stage root
EXIT=1
```

At `7f3dd91a`, `demo.py:23-55` writes stage-local scripts and points the
command at them. The demo now runs:

```
$ PYTHONPATH=$PWD python3.11 -m r1.batch.demo --root /private/tmp/pb-review-scratch-c/demo-tip2 \
    --units 2 --concurrency 2 --sleep 0.2 --interval 0.2 --ticks 5
{"engineering_only": true, "summary": {"counters": {"submitted": 2, "verified": 2,
 "failed": 0, "retried": 0, "orphans": 0}, "frozen": null, ...}}
EXIT=0
```

and the new `r1/tests/test_batch_demo.py` passes. That closes the *functional*
defect. It does **not** change this verdict: the safety-path findings below are
in code paths untouched by `7f3dd91a`, and the README/evidence claims were not
updated by that commit.

The lead also mentioned a "narrow, safe over-freeze": a fast tick can read
`status.json` before the wrapper has written it and freeze a just-submitted
unit. I agree that specific behaviour is safe (it freezes, never duplicates),
and at the production 60 s interval it is negligible. It is a known over-freeze,
not a blocker; see F12. The *unsafe* mirror of that window—status present with a
live child but no `child_pid`—is F2 and is blocking.

---

## 2. Test execution

Interpreter Python 3.11.5, pytest 7.4.0,
`AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/harness-0af0a49c`.

Documented new-test command, final tip `7f3dd91a` (the task command plus the
new demo test; this is the current six-file batch set):

```
$ cd /private/tmp/pb-review-20261213-02-c
$ AR_HARNESS_ROOT=... PYTHONPATH=$PWD python3.11 -m pytest -q -p no:cacheprovider \
    r1/tests/test_batch_ledger.py r1/tests/test_batch_monitor.py \
    r1/tests/test_batch_isolation.py r1/tests/test_batch_admission.py \
    r1/tests/test_batch_review_fixes.py r1/tests/test_batch_demo.py
........................................................................ [ 97%]
..                                                                       [100%]
74 passed in 4.93s
```

At the parent `23075b56f`, the task's five-file command (no demo test) produced
`73 passed in 4.35s`. The README §3 still says 73 tests, and its §3 command runs
only four files (it omits `test_batch_review_fixes.py` and
`test_batch_demo.py`); this is stale (F8).

**Full `r1/tests` suite.** The base run is complete: 8,862 lines, `155 failed,
5564 passed, 183 skipped, 2 warnings, 25 errors in 1990.80s (0:33:10)`. The tip
run is **not** complete: `evidence/suite-tip.txt` is a 128-byte, two-line partial
progress capture (`[  1%] ... FF.`). The README §5 tip row is
`_filled by the delivery run_`, and §7 claims "complete suite logs". That is a
false documentation claim at this tip (F8). The task states the matched tip run
is still in progress and is not my blocking concern; I note it as a remaining
gate before any future ACCEPT. The new `7f3dd91a` commit changes only
`demo.py` and the new demo test, so a full-suite run at the parent does not
automatically cover the new test.

---

## 3. Blocking findings

### F1 (BLOCKING, was B1) — The exclusion scan still carries foreign scripts and protected names through the scheduler

**Files:** `r1/batch/manifest.py:146-178` (the command scan), `manifest.py:32-47`
(the stem denylist). The scan refuses a direct `python -c`, `bash -lc`,
shell substitution and an absolute script path outside `run_root`/`code_root`,
but it only inspects `command[0]`/literal arguments. Any other program that can
execute a command or a script is accepted. I validated and then executed this
through the real monitor and real `SubprocessAdapter`:

```
$ PYTHONPATH=$PWD python3.11 /private/tmp/pb-review-scratch-c/probes/probe_b1.py
REFUSED  control direct -c chr      :: roots[0]: inline-code flag '-c' is refused ...
REFUSED  control bash -lc foreign   :: roots[0]: inline-code flag '-lc' is refused ...
REFUSED  control absolute foreign   :: roots[0]: command script '/tmp/not-stage-local.py' is outside ...
ACCEPTED awk system foreign script  :: ('awk', 'BEGIN{system("python3 /tmp/x.py")}')
ACCEPTED awk concatenated r1.c3     :: ('awk', 'BEGIN{a="r1.";b="c3";system("python3 -m " a b)}')
ACCEPTED ssh inline bash -c foreign :: ('ssh', 'somehost', "bash -c 'python3 /tmp/x.py'")
ACCEPTED env PYTHONPATH foreign     :: ('env', 'PYTHONPATH=/tmp', 'python3', 'unit.py')
ACCEPTED awk system no slash        :: ('awk', 'BEGIN{system("id")}')
```

The execution proof (`probe_b1_exec.py`) writes a harmless foreign script at
`/private/tmp/pb-review-scratch-c/foreign.py`, puts the accepted awk command in
a manifest, and runs the monitor:

```
validated command: ('awk', 'BEGIN{system("python3 /private/tmp/pb-review-scratch-c/foreign.py")}')
tick1: {'submitted': 1, ...}
status: RemoteStatus(state='done', exit=0, ...)
tick2: {'checked': 1, 'completed': 1, 'verified': 1, ...}
sentinel exists: True
sentinel: foreign script executed through awk
```

So a manifest can run a script outside both the stage run root and the code
root, and the `r1.c3` concatenation form is accepted before any ledger event.
This is exactly the scheduler path §1 forbids. The direct probes in
`test_batch_review_fixes.py:31-47` do not cover `awk`, `ssh`, `env`, or any
other indirect executor. The `ssh` form is especially bad because the manifest
never has to name the protected path in an argument that starts with `/`.

**Contradicted claim:** `README.md:54-59` says "script paths outside
`host.run_root`/`host.code_root` are refused, so `chr()`, base64 and
`python3 /tmp/x.py` indirection never reaches the scheduler"; `SCHEMA.md:61-64`
says "every script path must resolve under `host.run_root` or `host.code_root`;
an obfuscated payload cannot be launched through the scheduler." Both are
false. This is a false claim in README/SCHEMA *and* a safety-path defect.

**What would close it:** an allowlist of `command[0]` and arguments (not a
denylist), or a sandbox/launcher wrapper that refuses any shell/interpreter
meta-executor and resolves `realpath`, not `abspath`. At minimum, refuse
`awk`, `ssh`, `env`, `xargs`, `find`, `make`, `perl`-family and any other
program that takes an embedded command, and reject a `$`/backtick/quote payload
in any argument, not just a leading `-` flag.

### F2 (BLOCKING, was H2) — Wrapper-only SIGKILL in the `Popen`→`child_pid` window still starts a second job while the first child is alive

**Files:** `r1/batch/adapter.py:275-318` (`status`, `_pid_alive`),
`r1/batch/wrapper.py:135-146` (the wrapper writes `pending`, then `running`,
then `Popen`, then `child_pid`), `r1/batch/monitor.py:168-198, 299-314`
(reconcile/retry).

The fix reads `record["child_pid"]` and reports `unknown` when the wrapper pid
is dead and the child is alive. That works when `child_pid` is already in
`status.json`:

```
CASE A: kill wrapper after child_pid is recorded
  adapter status: unknown | wrapper pid is gone but the child is still alive ...
  tick2: {...} frozen: 'ambiguous job state ...'
  starts: 1 | child alive: True
```

The window between `Popen` returning and the `child_pid` write is reachable.
`status.json` says `running`, `pid` is dead, `child_pid` is absent, and the
child is alive. `adapter.status` falls into the "wrapper pid and child are
gone" branch (`adapter.py:303-317`) and reports
`failed / infrastructure_node`; `_collect` then calls `_maybe_retry` and, if
`infrastructure_node` is allowlisted, `_refill` starts attempt 2. I reproduced
this deterministically and then with a real caught window.

Deterministic reproduction (`probe_h2.py` case B; the exact on-disk state of
the window):

```
CASE B: on-disk state of the Popen->child_pid write window
  adapter status: failed | reason: infrastructure_node | detail: wrapper pid and child are gone | child alive: True
  tick2: {'submitted': 1, ...} frozen: None
  starts: 2 | old child alive: True
  unit: {'state': 'submitted', 'attempt': 2, 'remote_name': 'beeeeeeee-a908a9b1eb30-a02'}
```

Real-window reproduction (`probe_h2_race.py`): 51/120 trials caught
`state=running`, `child_pid=None`, wrapper reaped, and the wrapper's process
group still alive. `probe_h2_real.py` then caught a real window and ran the
real monitor against it:

```
CAUGHT after 3 trials: delay=3.306ms wrapper=60613 state=running child_pid=None
adapter status before monitor: RemoteStatus(state='failed', exit=None,
  detail='wrapper pid and child are gone', infrastructure_reason='infrastructure_node')
monitor tick: {'checked': 1, 'submitted': 1, ...} frozen: None
post-tick unit: {'state': 'submitted', 'attempt': 2, 'remote_name': 'bffffffff-ba7e6b1ae177-a02'}
first child group alive after retry: True
second run status exists: True
second launcher pid: 60620 | adapter.starts: 4
retry event: True
```

This is a duplicate submission and a live child left untracked. The old
`a01` child keeps computing and its charge is never collected; the ledger now
points only at `a02`. The freeze/unknown path in the README §2 and
`README.md:62-65` is only true when `child_pid` was written.

**What would close it:** treat `pid` dead + `state` in `pending`/`running` +
`child_pid` absent as `unknown` (freeze), never as a retryable infrastructure
failure. A conservative fix is to write a `spawning` marker before `Popen` and
treat any dead wrapper with that marker as ambiguous. Checking the wrapper's
process group (or `launched.json`) would also work for the local backend. The
new `test_batch_review_fixes.py:105-135` waits for `child_pid` before killing,
so it cannot catch this window.

### F3 (BLOCKING) — Negative `reserved_bytes`/`peak_bytes` defeat the 5 GiB disk margin

**Files:** `r1/batch/manifest.py:283-293` (`int(raw.get(...))` with no
non-negative check), `r1/batch/receipts.py:77-86` (sums the values),
`r1/batch/monitor.py:423` (passes them to `disk_admission`).

`reserved_bytes` and `peak_bytes` are converted with `int()` but never checked
for sign. A negative reservation reduces the required free space. With 1 GiB
free and a zero reservation, the 5 GiB margin correctly blocks; with a
`-10 GiB` reservation, the same 1 GiB free is admitted:

```
$ PYTHONPATH=$PWD python3.11 /private/tmp/pb-review-scratch-c/probes/probe_disk_negative.py
control 1GiB free zero reservation: validate ACCEPTED reserved=0 peak=0
  free=1 GiB starts=0 tick={'blocked': 1, ...} events=['...', 'blocked_disk']
negative reserved -10GiB: validate ACCEPTED reserved=-10737418240 peak=0
  free=1 GiB starts=1 tick={'submitted': 1, ...} events=['...', 'reserve', 'submitted']
negative peak -10GiB: validate ACCEPTED reserved=0 peak=-10737418240
  free=1 GiB starts=1 ...
negative both -10GiB: validate ACCEPTED reserved=-10737418240 peak=-10737418240
  free=1 GiB starts=1 ...
```

This is a direct bypass of the card's disk-space admission and of
`SCHEMA.md:162-164`. A malformed reviewed manifest (or an accidental negative)
can start a unit on a volume that cannot hold its reserved writes + peak +
5 GiB. **Fix:** reject `reserved_bytes < 0` and `peak_bytes < 0` in
`manifest.validate`, and verify in `disk_admission` itself (`max(0, ...)` is
not enough; a negative is invalid and should freeze/refuse).

### F4 (BLOCKING) — Lost-acknowledgement failures never enter the durable two-distinct-roots streak; absence checks persist across attempts

**Files:** `r1/batch/monitor.py:200-214` (absent path), `monitor.py:216-233`
(`_update_infra_streak`), `monitor.py:299-314` (`_maybe_retry`),
`r1/batch/ledger.py:345-362` (`terminal` only appends `infra_roots` when the
evidence carries `infrastructure_reason`).

The absent/lost-ack path records a `terminal` event with
`evidence={"remote_name":..., "state":"absent"}` — no
`infrastructure_reason` — and never calls `_update_infra_streak`. It then calls
`_maybe_retry(..., "infrastructure_lost_ack")`. `assess_retry` sees the durable
`infra_roots` (empty), adds the current root internally, and allows the retry.
The retry is recorded, but no `infra_streak` event is written, so `infra_roots`
stays empty. Two distinct roots with proven-absent lost acknowledgements both
get retried:

```
$ PYTHONPATH=$PWD python3.11 /private/tmp/pb-review-scratch-c/probes/probe_streak_lostack.py
tick 1: {'submitted': 2, ...} units=[('r1','unknown',1,0), ('r2','unknown',1,0)] infra_roots=[] frozen=None
tick 2: ... units=[('r1','unknown',1,1), ('r2','unknown',1,1)] infra_roots=[] frozen=None
tick 3: {'submitted': 2, ...}
  units=[('r1','unknown',2,2), ('r2','unknown',2,2)] infra_roots=[] frozen=None
  retry events=[{reason:'infrastructure_lost_ack', detail:{'streak':[]}},
                {reason:'infrastructure_lost_ack', detail:{'streak':[]}}]
tick 4: ... frozen='retry refused for ...: unit already used its 1 retry'
  final infra_roots: []
```

This contradicts `README.md:15` ("durable infrastructure streak"),
`SCHEMA.md:174-178` ("Two distinct roots with an infrastructure failure stop
before a second-root retry; the streak is durable in the ledger") and the
card's retry-streak requirement. It is not a duplicate (the adapter proved
absence), but it is a missing safety control: the second root should have been
refused, and the batch report cannot show the streak.

A related defect in the same path: `absence_checks` is stored on the unit and
is not reset for a retry (`ledger.py:342-344`, `monitor.py:205-206`). In the
probe, attempt 2's first absent observation produced `absence_checks=3` and
immediately re-terminaled the attempt, so the retry did not get two fresh
independent absence proofs. **Fix:** reset `absence_checks` in `begin_attempt`
(or key it by attempt), and record `infrastructure_lost_ack` in the terminal
evidence or call `_update_infra_streak` before `_maybe_retry`.

### F5 (BLOCKING, was H4) — GPU admission admits a card with foreign memory when no compute app is listed

**Files:** `r1/batch/gpu.py:85-92` (`assert_free`), `gpu.py:221-234`
(`default_probe`), `r1/batch/monitor.py:426-436` (default probe wiring).

The probe is now wired into `_admit` and the missing/foreign-app cases are
blocked:

```
$ FAKE_GPU_MODE=... PATH=/private/tmp/pb-review-scratch-c/bin:$PATH \
  PYTHONPATH=$PWD python3.11 /private/tmp/pb-review-scratch-c/probes/probe_h4.py
CASE missing        uuid=GPU-does-not-exist
  starts=0 tick={'blocked': 1, ...} events=['writer_acquired','stage_init','blocked_disk']
CASE foreign        uuid=GPU-aaa
  starts=0 ... events=['writer_acquired','stage_init','blocked_disk']
CASE used_no_apps   uuid=GPU-aaa
  starts=1 tick={'submitted': 1, ...} events=['writer_acquired','stage_init','reserve','submitted']
CASE free           uuid=GPU-aaa
  starts=1 ...
```

`assert_free` returns immediately when `memory_used_mib <= 64`; otherwise it
only refuses if `snap.apps` lists a process on that UUID. A card with 500 MiB
used and an empty `--query-compute-apps` list is a card held by something
(a graphics/display process, a container-namespace process, or a stale
context). The monitor admits it and the unit can spill onto another owner's
card. The card's scope says GPU probes only on empty cards or within the
share rules and "never touching another owner's process"; `README.md:211-213`
says the monitor "refuses a missing/foreign-held `gpu_uuid`". The
used/no-apps case is foreign-held but is not refused. **Fix:** refuse when
`memory_used_mib > 64` and there is no positive evidence that the memory is
ours; only admit a card at/near the free baseline (or require a per-owner
lease). Also note the post-spawn occupancy check is still an explicit
non-claim (`README.md:211-213`), which is accurate but means the monitor alone
does not prove occupancy after spawn.

### F6 (BLOCKING) — README/evidence claims are false: demo-b raw files are not in the branch, the old demo cannot be replayed at the tip, and the README's provenance/suite statements are stale

**Files/evidence:** `README.md:129-130, 147-149, 186, 243, 261`;
`.gitignore:49` (`*.jsonl`); the tracked `evidence/demo-b/` tree.

`README.md:147-149` says the raw evidence is
`evidence/demo-b/` (`ledger/`, `run/*/status.json`, `summary.json`,
`manifest.json`, `ticks.jsonl`), `evidence/demo-b-driver.log`,
`evidence/demo-b-restart.log`. The branch does **not** contain
`evidence/demo-b/ledger/ledger.jsonl` or `evidence/demo-b/ticks.jsonl`:

```
$ git ls-files docs/r1/reports/batch_adapter_20261213/evidence/demo-b | sort
.../ledger/heartbeat.json
.../ledger/state.json
.../ledger/units/.../intent-1.json
.../ledger/units/.../receipt.json
.../ledger/units/.../submitted-1.json
.../ledger/writer.guard
.../ledger/writer.stale.09cf...
.../manifest.json
.../run/.../status.json
.../summary.json
# no ledger/ledger.jsonl, no ticks.jsonl
$ grep -n jsonl .gitignore
49:*.jsonl
51:!evidence/**/ledgers/*.jsonl
$ wc -c docs/r1/reports/batch_adapter_20261213/evidence/demo-b-driver.log
0
```

The files exist only as ignored files in the delivery worktree
(`git status --ignored` shows them). They are not part of the commit, so a
fresh checkout of the tip cannot reproduce the "two submissions, zero duplicate
submits" event stream that README §4.1 quotes. The tracked `state.json` and
`receipt.json` support 2 submitted/2 verified and the reserve→done attempts, but
not the event order or the `writer_takeover` event. `demo-b-driver.log` is
empty; `demo-b-restart.log` is only the restart summary. The `demo-b` manifest
itself cannot be loaded by the tip validator:

```
$ PYTHONPATH=$PWD python3.11 -c 'from r1.batch.manifest import load; \
  load("docs/r1/reports/batch_adapter_20261213/evidence/demo-b/manifest.json")'
...
r1.batch.manifest.ManifestError: roots[0]: inline-code flag '-c' is refused; use a script under the stage root
EXIT=1
```

So the only "real non-evidence demonstration" evidence in the branch is from
`f78af7237`, not from the tip. `README.md:129-130` says "the merge and later
commits add documentation/evidence only, not adapter code"; the actual diff
`f78af7237..7f3dd91a` changes `adapter.py`, `gpu.py`, `ledger.py`,
`manifest.py`, `monitor.py`, `receipts.py`, `wrapper.py` and `demo.py`
(`git diff --stat f78af7237..HEAD -- r1/batch` shows 8 files). `README.md:261`
(M5 closure) repeats a narrower version ("adapter.py, monitor.py and
wrapper.py") and calls the demo "the nominal path only"; it does not disclose
that the demo was broken at the previous tip and that the tip-time demo has no
raw receipts. The new `7f3dd91a` demo is a different, script-path demo and its
scratch run is not in the branch.

`README.md:186` still says the branch tip is `f34c392ab` and the tip row is
`_filled by the delivery run_`; `README.md:243` claims "complete suite logs";
`suite-tip.txt` is a 128-byte partial. `README.md:121` says 73 tests and the
§3 command runs four files, while the tip has 74 tests across six files. These
are false/stale claims. Per the review rules, a false claim in
README/SCHEMA/evidence is itself blocking.

**What would close it:** force-add the ignored demo-b `ledger.jsonl` and
`ticks.jsonl` (or unignore `evidence/**/ledger/*.jsonl`), replace the empty
driver log with the real capture, update §4.1 to say the demo-b evidence is the
`f78` run and that the tip-time demo is the `7f3dd91a` run (with its own raw
receipts or an explicit "not run at tip" non-claim), update the tip row/§7
suite status, and update the test count/command and "four new test files"
statement. Until then the branch does not carry the raw evidence its own report
cites.

### F7 (BLOCKING or HIGH; report/schema) — GPU admission failures are recorded as `blocked_disk`

**File:** `r1/batch/monitor.py:341`.

`_refill` chooses `blocked_cap` only if the problems contain "cap"/"reached";
otherwise it records `blocked_disk`. A GPU failure's message is
`GPU <uuid> not visible/free`, which contains neither, so the ledger event is
`blocked_disk` (seen in the H4 probe). The event kinds in `SCHEMA.md:104-106`
have no GPU/`blocked_gpu` kind. The admission is still blocked (safe), so this
is not as severe as F1–F5, but the batch report cannot distinguish a GPU
conflict from a disk shortfall, and the coordinator's "blocked" reconciliation
would be wrong. I would fix it while touching the admission code; if the
coordinator regards reporting-only mislabels as non-blocking, this can be a
condition rather than a blocker. I list it as HIGH, not as one of the primary
blockers.

### F8 (BLOCKING documentation; see F6) — Test matrix/suite/evidence statements are stale or false

This is the documentation half of F6: test count 73 vs 74, four-file command
vs six files, tip row blank, "complete suite logs" partial, "four new test
files" vs six, and the demo raw files. It is blocking under the review rules
because README/evidence claims are part of the deliverable.

---

## 4. Non-blocking findings and conditions

### F9 (MEDIUM) — `stop.max_consecutive_failures` and `batch.size` are validated but unused; `stop` semantics are not implemented

`manifest.validate` accepts and bounds `stop.max_consecutive_failures`
(`manifest.py:320-324`) and `batch.size` (`manifest.py:296-300`), but the
monitor never reads them. It freezes on any non-allowlisted failure via
`_maybe_retry`, and it iterates `manifest.roots` rather than `batch_size`.
A manifest with `batch.size=1`, two roots, `max_units=2`, `concurrency=1`
would run both roots serially; the declared batch boundary is ignored. The
current over-freeze is safe (it stops earlier), but the declared stop policy is
not the one implemented. Document or wire it.

### F10 (MEDIUM) — A corrupt `state.json`, `writer.lock`, `FREEZE.json` or `status.json` tracebacks instead of freezing

`Ledger._load_state` wraps `read_jsonl` `ValueError` in `LedgerCorrupt`
(`ledger.py:248-253`) but not `read_json` for `state.json` (`ledger.py:249`);
`Ledger.acquire` read_json of `writer.lock` (line 150), `frozen()` read_json of
`FREEZE.json` (line 544-545), and `adapter._read_status` (adapter.py:83-84)
also raise `ValueError` on corrupt JSON. `monitor.run_once` acquires the ledger
outside its try/finally (`monitor.py:95`), so a corrupt file produces a
traceback, not a durable freeze. The README §2 says "Ledger corruption is a
stop" and m4 says a torn event line raises `LedgerCorrupt`; that is true for the
event log, but the monitor does not convert the other corruption paths into a
FREEZE record. This is a robustness/liveness gap, not a duplicate path.

### F11 (MEDIUM) — Receipt checks are thin in production, as documented

`monitor.main()` never sets `required_artifacts` or `expected_pins`
(`monitor.py:492-531`), and the manifest/SCHEMA have no fields for them. The
wrapper's `spec_digest` is recorded but never compared with the status command.
`verify_unit_terminal` checks state/exit/token/unit key/artifact hash length and
(if injected) expected pins (`receipts.py:23-57`). The README §6 documents this
and says Local's validator is the other half. I verified that a *supplied*
expected pin mismatch freezes, and that a charge mismatch/missing report
freezes under the default `require_independent_charge=true`:

```
$ PYTHONPATH=$PWD python3.11 /private/tmp/pb-review-scratch-c/probes/probe_charge.py
mismatch report:
  frozen='charge mismatch on ...: gpu_hours: receipt 0.5 != scheduler 0.0'
  state=done charge_ok=False
missing report require true:
  frozen='no independent charge report ...; accounting required by the stage manifest'
  state=verified charge_ok=None
missing report require false:
  frozen=None state=verified charge_ok=None unverified cpu_hours=0.1
pin mismatch with expected pin:
  frozen="receipt verification failed ...: pin mismatch for 'code': 'wrong' != 'right'"
  state=stopped receipt_ok=False
```

No silent acceptance was found when an expectation is supplied. The remaining
gap is that a production manifest cannot supply one, which is documented.

### F12 (MINOR/non-blocking) — Fast-tick absent-status over-freeze; `absence_grace_s` is unused

`Monitor.__init__` accepts `absence_grace_s` (`monitor.py:66,77`) but never uses
it. `SubprocessAdapter.status` returns `absent` if `status.json` is missing,
even when `launched.json` exists (`adapter.py:212-273, 275-279`). A fast tick
can therefore freeze an acknowledged unit before its wrapper writes status.
This is safe (freeze, no duplicate) and negligible at the 60 s production
interval, as the lead noted. Recommend either checking `launched.json`/the
process group before reporting absent, or using the existing grace parameter,
and documenting the behaviour. This is not a blocker. It is distinct from F2:
F2 is the unsafe state where status exists but `child_pid` is missing.

### F13 (MINOR) — `assert_free` has a `before.by_uuid(g["uuid"])` sibling lookup that can raise if a sibling disappears

`gpu.py:100` assumes every sibling in `after.gpus` exists in `before.gpus`; a
hot-added card would raise. Not exercised by the single-card evidence. Minor.

### F14 (MINOR) — The `tests`' H2/H4/B1 coverage does not exercise the failing paths

- `test_batch_review_fixes.py:105-135` waits for `child_pid` before SIGKILL, so
  it cannot catch F2.
- `test_batch_review_fixes.py:163-176` monkeypatches `gpu.default_probe`, so it
  does not exercise `gpu.assert_free` / the used-no-apps case (F5).
- `test_batch_review_fixes.py:31-47` only tests direct inline code and a direct
  absolute path, not `awk`/`ssh`/`env` (F1).
- There is no negative-reservation test (F3) and no lost-ack streak test (F4).
- The new `test_batch_demo.py` is a good local end-to-end test, but it is not
  a real-host demonstration and does not update the raw evidence.

---

## 5. Passes verified (independent)

- **Intent before submission.** `ledger.begin_attempt` appends/fsyncs the
  `reserve` event and writes `intent-<n>.json` before `adapter.submit`
  (`ledger.py:413-470`, `monitor.py:346-360`). The demo-b `state.json` and the
  new demo run show `reserve` before `submitted` in the attempt sequence.
- **B2 in-flight disk reservations.** 10 GiB free, two 3 GiB reserved roots,
  concurrency 2 → 1 start, second `blocked_disk`; two 2 GiB roots → 2 starts;
  reserved+peak and peak-only variants counted. `probe_b2-tip2.out`.
- **H1 post-launch exception.** Synthetic job written then raise → `unknown`,
  1 start, then `verified`; real `SubprocessAdapter` launched then raise →
  `unknown`, 1 start, 1 physical execution, `verified`. `probe_h1-tip2.out`.
- **H3 same-name simultaneous submits.** 100/100 trials, 1 launcher, 0
  physical duplicates; every trial's loser reported lost ack rather than a
  second command. `probe_h3-tip2.out`.
- **B2 control, stage binding, writer fence, stale takeover, guarded
  acquisition, snapshot replay, charge buckets, orphan (running/completed),
  freeze read-only reconciliation, second-failure stop, infra streak
  (infrastructure_node), cancellation token scope, tmux idempotency, GPU
  parse/sibling spill, A/A pins/sentinel** — all pass in the 74-test set; the
  earlier 73-test set at the parent also passed. `test_batch_*.py`.
- **Charge/pin.** See F11: mismatch and missing-report freeze; no silent
  acceptance when an expectation is supplied.
- **Demo at the new tip.** `demo.py:23-55` writes stage-local scripts; CLI run
  at `7f3dd91a` submitted 2, verified 2, 0 failed/retried, no freeze; the new
  `test_batch_demo.py` passes. The old parent failure is reproduced above.
- **Branch scope.** Only additions under `r1/batch/`, the six
  `r1/tests/test_batch_*.py`, and the report directory; no existing module is
  modified. No credential/sealed/`_to_delete` content.

---

## 6. Evidence audit (detail for F6/F8)

Tracked `evidence/demo-b/` contains `ledger/heartbeat.json`,
`ledger/state.json`, both units' `intent-1.json`, `receipt.json`,
`submitted-1.json`, `writer.guard`, `writer.stale.09cf7d9d...`,
`manifest.json`, both `run/*/status.json`, both `artifact.txt`, both
`launched.json`, and `summary.json`. It does **not** contain
`ledger/ledger.jsonl` or `ticks.jsonl`; both are ignored by `.gitignore:49`
(`*.jsonl`), and the only negation (`:51`) is for `evidence/**/ledgers/*.jsonl`,
not `evidence/**/ledger/*.jsonl`. `demo-b-driver.log` is 0 bytes.
`summary.json` supports 2 submitted/2 verified/0 failed/0 retried/0 orphans and
the two units' `reserved`→`done` attempts; it does not contain the
`writer_takeover` event or the event order quoted in README §4.1. The tracked
`state.json` has `seq=14`, `last_event=receipt`, and no `infra_roots`.

`evidence/suite-base.txt` is the complete base capture (8,862 lines). The
`evidence/suite-tip.txt` is 128 bytes, two progress lines, ending at
`[  1%] ... FF.` — not a completed run. The task says the full matched tip run
is still in progress; I did not wait for it and it is not the basis of this
verdict. It remains a necessary final gate: the base's 155 failures/25 errors
have not been shown absent/unchanged on the tip. The `7f3dd91a` demo.py delta
is not exercised by the parent full-suite run; the new `test_batch_demo.py` is
only in the 74-test batch set.

The GPU probe evidence (`gpu-probe-b.json`) supports the expected UUID
`GPU-4d623e76-7587-ee15-a633-46f60d220d94`, before 394 MiB, peak 852 MiB
(+458 MiB), PID 142638 at 450 MiB, `verdict.ok=true`; the local sha256 is
`47fa422f64d1a622fba1ebc338056cc0881024008e8dbc23b2fa4001ff2b5205`, matching
the README prefix. The 64 MiB/4 s request and the 0.0011 GPU-h figure are not in
the JSON; README §4.2 marks them as estimates. That part is accurate. The
"byte-identical to tasl2" claim is not verifiable locally, as the README
acknowledges; I did not touch the remote host. The session/run-directory claim
is also remote and unverified.

---

## 7. Exact probe commands and key outputs

All probes are preserved under `/private/tmp/pb-review-scratch-c/probes/`; the
`*-tip2.out` files are the exact outputs. The probes are self-contained and
idempotent (they clean their fixed scratch roots; H2 uses unique roots). They
use only local synthetic/subprocess fixtures; no evidence, GPU, remote host or
sealed data was touched. The foreign script is a harmless text sentinel.

### 7.1 B1 manifest acceptance (`probe_b1.py`)

```
cd /private/tmp/pb-review-20261213-02-c
PYTHONPATH=$PWD python3.11 /private/tmp/pb-review-scratch-c/probes/probe_b1.py
```

Output (full in `probe_b1-tip2.out`):

```
REFUSED  control direct -c chr                  :: roots[0]: inline-code flag '-c' is refused ...
REFUSED  control direct -c base64               :: roots[0]: inline-code flag '-c' is refused ...
REFUSED  control bash -lc foreign               :: roots[0]: inline-code flag '-lc' is refused ...
REFUSED  control absolute foreign               :: roots[0]: command script '/tmp/not-stage-local.py' is outside ...
ACCEPTED awk system foreign script              :: ('awk', 'BEGIN{system("python3 /tmp/x.py")}')
ACCEPTED awk concatenated r1.c3                 :: ('awk', 'BEGIN{a="r1.";b="c3";system("python3 -m " a b)}')
ACCEPTED ssh inline bash -c foreign             :: ('ssh', 'somehost', "bash -c 'python3 /tmp/x.py'")
ACCEPTED env PYTHONPATH foreign script          :: ('env', 'PYTHONPATH=/tmp', 'python3', 'unit.py')
REFUSED  attached -c no eEp                     :: roots[0]: interpreter flag '-cprint(1)' would evaluate inline code
REFUSED  attached -c os.system                  :: roots[0]: interpreter flag "-cimport os;os.system('id')" would evaluate inline code
ACCEPTED awk system no slash                    :: ('awk', 'BEGIN{system("id")}')
```

### 7.2 B1 execution through the monitor (`probe_b1_exec.py`)

```
PYTHONPATH=$PWD python3.11 /private/tmp/pb-review-scratch-c/probes/probe_b1_exec.py
```

Output:

```
validated command: ('awk', 'BEGIN{system("python3 /private/tmp/pb-review-scratch-c/foreign.py")}')
tick1: {'checked': 0, 'submitted': 1, 'completed': 0, 'verified': 0, 'blocked': 0, 'frozen': None, 'active': 1}
status: RemoteStatus(remote_name='bbbbbbbbb-b5e6814bedf3-a01', state='done', exit=0, job_id=58632, ...)
tick2: {'checked': 1, 'submitted': 0, 'completed': 1, 'verified': 1, 'blocked': 0, 'frozen': None, 'active': 0}
sentinel exists: True
sentinel: foreign script executed through awk
```

### 7.3 B2 disk admission (`probe_b2.py`)

```
PYTHONPATH=$PWD python3.11 /private/tmp/pb-review-scratch-c/probes/probe_b2.py
```

Output (full in `probe_b2-tip2.out`):

```
CASE two 3GiB reserved 10GiB free
  starts=1 tick={'submitted': 1, 'blocked': 1, ...}
  units=[('r1','submitted',{... 'reserved_bytes': 3221225472})]
  events=['writer_acquired','stage_init','reserve','submitted','blocked_disk']
CASE two 2GiB reserved 10GiB free
  starts=2 tick={'submitted': 2, ...}
CASE reserved+peak mixed
  starts=1 tick={'submitted': 1, 'blocked': 1, ...}
CASE two 3GiB peak only
  starts=1 tick={'submitted': 1, 'blocked': 1, ...}
```

### 7.4 H1 post-launch exception (`probe_h1.py`)

```
PYTHONPATH=$PWD python3.11 /private/tmp/pb-review-scratch-c/probes/probe_h1.py
```

Output:

```
CASE A synthetic post-launch raise
  state after tick1: unknown starts: 1
  state after tick2: running starts: 1
  state after tick3: verified starts: 1
CASE B real subprocess post-launch raise
  state after tick1: unknown starts: 1
  final state: verified starts: 1 ticks: 1 frozen: None
  physical executions: 1
```

### 7.5 H2 wrapper-only death (`probe_h2.py`, `probe_h2_race.py`, `probe_h2_real.py`)

```
PYTHONPATH=$PWD python3.11 /private/tmp/pb-review-scratch-c/probes/probe_h2.py
PYTHONPATH=$PWD python3.11 /private/tmp/pb-review-scratch-c/probes/probe_h2_race.py
PYTHONPATH=$PWD python3.11 /private/tmp/pb-review-scratch-c/probes/probe_h2_real.py
```

Key outputs:

```
CASE A: kill wrapper after child_pid is recorded
  adapter status: unknown | wrapper pid is gone but the child is still alive ...
  tick2: {...} frozen: 'ambiguous job state for ...'
  starts: 1 | child alive: True

CASE B: on-disk state of the Popen->child_pid write window
  adapter status: failed | reason: infrastructure_node | detail: wrapper pid and child are gone | child alive: True
  tick2: {'submitted': 1, ...} frozen: None
  starts: 2 | old child alive: True
  unit: {'state': 'submitted', 'attempt': 2, 'remote_name': 'beeeeeeee-a908a9b1eb30-a02'}

probe_h2_race.py: trials=120 caught=51
  e.g. CAUGHT trial 112 delay=3.716ms state=running pid=61997 child_pid=None

probe_h2_real.py:
  CAUGHT after 3 trials: delay=3.306ms wrapper=60613 state=running child_pid=None
  adapter status before monitor: RemoteStatus(state='failed', exit=None,
    detail='wrapper pid and child are gone', infrastructure_reason='infrastructure_node')
  monitor tick: {'checked': 1, 'submitted': 1, ...} frozen: None
  post-tick unit: {'state': 'submitted', 'attempt': 2, 'remote_name': 'bffffffff-ba7e6b1ae177-a02'}
  first child group alive after retry: True
  second run status exists: True
  second launcher pid: 60620 | adapter.starts: 4
  retry event: True
```

The race probe reaps the killed wrapper before checking the process group, so
the group is not a zombie; the caught state is a live child with no
`child_pid`. The end-to-end probe uses the real monitor and real
`SubprocessAdapter`; the first child sleeps 20 s and is cleaned up with
`killpg` after the observation.

### 7.6 H3 same-name simultaneous submits (`probe_h3.py`)

```
PYTHONPATH=$PWD python3.11 /private/tmp/pb-review-scratch-c/probes/probe_h3.py
```

Output:

```
trials=100 physical_duplicates=0 lost_ack_trials=100 both_submitted_trials=0
```

Each trial starts two threads at a barrier, submits the same stable name to a
fresh run dir, and counts physical executions with a per-trial marker file
written by the unit command. One launcher per trial; the loser reports lost ack.

### 7.7 H4 default GPU admission (`probe_h4.py`)

The fake `nvidia-smi` is `/private/tmp/pb-review-scratch-c/bin/nvidia-smi`; it
is driven by `FAKE_GPU_MODE`. The monitor is constructed with
`gpu_probe=None`, so `_admit` imports `r1.batch.gpu.default_probe`, exactly the
production path.

```
PATH=/private/tmp/pb-review-scratch-c/bin:$PATH PYTHONPATH=$PWD \
  python3.11 /private/tmp/pb-review-scratch-c/probes/probe_h4.py
```

Output:

```
CASE missing        uuid=GPU-does-not-exist
  starts=0 tick={'blocked': 1, ...} events=['writer_acquired','stage_init','blocked_disk']
CASE foreign        uuid=GPU-aaa
  starts=0 ... events=['writer_acquired','stage_init','blocked_disk']
CASE used_no_apps   uuid=GPU-aaa
  starts=1 tick={'submitted': 1, ...} events=['writer_acquired','stage_init','reserve','submitted']
CASE free           uuid=GPU-aaa
  starts=1 ...
```

### 7.8 Lost-ack streak (`probe_streak_lostack.py`)

```
PYTHONPATH=$PWD python3.11 /private/tmp/pb-review-scratch-c/probes/probe_streak_lostack.py
```

Output (excerpt; full in `probe_streak_lostack-tip2.out`):

```
tick 3: {'submitted': 2, ...}
  units=[('r1','unknown',2,2), ('r2','unknown',2,2)] infra_roots=[] frozen=None
  retry events=[{reason:'infrastructure_lost_ack', detail:{'streak':[]}},
                {reason:'infrastructure_lost_ack', detail:{'streak':[]}}]
tick 4: ... frozen='retry refused for ...: unit already used its 1 retry'
final infra_roots: []
final attempts: [('r1','failed',2), ('r2','failed',2)]
```

### 7.9 Negative reservation bypass (`probe_disk_negative.py`)

```
PYTHONPATH=$PWD python3.11 /private/tmp/pb-review-scratch-c/probes/probe_disk_negative.py
```

Output:

```
control 1GiB free zero reservation: validate ACCEPTED reserved=0 peak=0
  free=1 GiB starts=0 ... events=['...', 'blocked_disk']
negative reserved -10GiB: validate ACCEPTED reserved=-10737418240 peak=0
  free=1 GiB starts=1 ... events=['...', 'reserve', 'submitted']
negative peak -10GiB: validate ACCEPTED reserved=0 peak=-10737418240
  free=1 GiB starts=1 ...
negative both -10GiB: validate ACCEPTED reserved=-10737418240 peak=-10737418240
  free=1 GiB starts=1 ...
```

### 7.10 Charge/pin (`probe_charge.py`)

```
PYTHONPATH=$PWD python3.11 /private/tmp/pb-review-scratch-c/probes/probe_charge.py
```

Output (full in `probe_charge-tip2.out`):

```
mismatch report:
  frozen='charge mismatch on ...: gpu_hours: receipt 0.5 != scheduler 0.0'
  state=done charge_ok=False
missing report require true:
  frozen='no independent charge report ...; accounting required by the stage manifest'
  state=verified charge_ok=None
missing report require false:
  frozen=None state=verified charge_ok=None unverified cpu_hours=0.1
pin mismatch with expected pin:
  frozen="receipt verification failed ...: pin mismatch for 'code': 'wrong' != 'right'"
  state=stopped receipt_ok=False
```

### 7.11 Test and demo commands

```
AR_HARNESS_ROOT=... PYTHONPATH=$PWD python3.11 -m pytest -q -p no:cacheprovider \
  r1/tests/test_batch_ledger.py r1/tests/test_batch_monitor.py \
  r1/tests/test_batch_isolation.py r1/tests/test_batch_admission.py \
  r1/tests/test_batch_review_fixes.py r1/tests/test_batch_demo.py
# 74 passed in 4.93s

PYTHONPATH=$PWD python3.11 -m r1.batch.demo --root /private/tmp/pb-review-scratch-c/demo-tip2 \
  --units 2 --concurrency 2 --sleep 0.2 --interval 0.2 --ticks 5
# counters submitted=2 verified=2 failed=0 retried=0 frozen=null; EXIT=0

# parent 23075b56f, before the demo repair:
PYTHONPATH=$PWD python3.11 -m r1.batch.demo --root /private/tmp/pb-review-scratch-c/demo-tip ...
# r1.batch.manifest.ManifestError: roots[0]: inline-code flag '-c' is refused ...; EXIT=1
```

---

## 8. Limits of this review

- I did not modify or push the delivery worktree. I did not touch remote hosts,
  credentials, docker config, or sealed/test data.
- I did not run the full `r1/tests` suite; the tip run is in progress and the
  base run is complete. The full-suite comparison remains a final gate.
- I did not verify the remote `tasl2` copy of the GPU JSON or the remote demo
  run directory; those claims are remote and unverified locally.
- The GPU probes used a fake `nvidia-smi`; no real GPU was touched in this
  review. The H4 result is a parser/admission-path result, not a live two-lane
  GPU demonstration. The tip's README already documents the single-card and
  no-two-live-lanes limits.
- The H2 race is timing-dependent; the deterministic on-disk-state probe and
  the real-window end-to-end probe together establish the defect. The exact
  catch rate (51/120) is a property of this host; the window exists by
  construction in `wrapper.py:135-146`.
- The tmux/SSH backend was not run against a remote host; the `ssh` bypass in
  F1 is a manifest-validation result, not a remote execution. The `awk` bypass
  was executed locally through the real local backend.

---

## 9. Final verdict

**CHANGES REQUIRED.**

The tip fixes the demo functional defect (verified at `7f3dd91a`: demo runs,
74 tests pass) and closes B2, H1, H3, M4 (as stated) and m1. It does **not**
close B1, H2 or H4 fully, and it exposes three additional blocking defects:
negative disk reservations, a lost-ack streak bypass, and false demo/suite
evidence claims. The blocking issues are **F1 (B1), F2 (H2),
F3 (negative disk), F4 (lost-ack streak), F5 (H4 residual), and F6/F8 (false
evidence/documentation claims)**. F7 (GPU failure recorded as `blocked_disk`)
is high/reporting and should be fixed with F5, but I do not count it as a
separate safety blocker. None of these is a "documented limitation" in the
README/SCHEMA; B1, H2, H4, the negative reservation and the lost-ack streak are
contrary to explicit claims or requirements, and the missing demo raw files are
contrary to README §4.1.

The code is not ready for a future ACCEPT until:

1. the exclusion scan is an allowlist/sandbox, not a denylist that `awk`/`ssh`/
   `env` can walk around (F1);
2. a dead wrapper with a still-live child is `unknown` even before `child_pid`
   is written (F2);
3. `reserved_bytes`/`peak_bytes` are non-negative and the disk check cannot be
   reduced (F3);
4. lost-ack failures enter the durable two-distinct-roots streak and absence
   checks are per attempt (F4);
5. GPU admission refuses a card with foreign memory even when
   `--query-compute-apps` is empty, or the README narrows its claim (F5);
6. the demo-b raw `ledger.jsonl`/`ticks.jsonl` are delivered, the empty driver
   log is replaced, the demo-b-vs-tip provenance is stated accurately, and the
   suite/test-count/tip-row statements are corrected (F6/F8).

The new demo test and the `7f3dd91a` fix are welcome and correct as far as they
go; they do not change this verdict.
