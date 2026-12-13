CHANGES REQUIRED

# Independent review — `compute/20261213-02` batch host adapter (round 2)

Reviewer: `reviewer-batch`, fresh independent review. Delivery worktree `/private/tmp/pb-compute-274-code`,
branch `compute-20261213-02-batch-host-adapter`, HEAD `f34c392ab7011b979bc1cab3e0b127e6a6704a88`,
ahead of `origin/main` `66cd5088`. I read the card, `BATCH_EXECUTION.md` §§1–5, the runbook §7
"Bounded multi-root execution", `README.md`, `SCHEMA.md`, all ten `r1/batch/*.py` modules, the four new
test files, the round-1 review and every file under `evidence/`. The only deliverable write is this
review; probe scripts/temp dirs are under `/private/tmp/pb-review-probes/`. The requested pytest run
may have refreshed ignored `__pycache__` directories; no tracked source/test/evidence file or git
state was changed by me.

The worktree was already dirty when I started and changed further while I reviewed:
`M docs/.../README.md`, `M docs/.../evidence/suite-base.txt`, `?? docs/.../evidence/suite-env.txt`.
That is the delivery's in-progress suite-evidence update, not my edit. The code at HEAD is unchanged by it.

## 1. What I checked

Documented new-test command, run from the delivery worktree:

```
$ PYTHONPATH=$PWD python3.11 -m pytest -q -p no:cacheprovider \
    r1/tests/test_batch_ledger.py r1/tests/test_batch_monitor.py \
    r1/tests/test_batch_isolation.py r1/tests/test_batch_admission.py
............................................................             [100%]
60 passed in 3.80s
```

Interpreter `Python 3.11.5`; `pytest 7.4.0`. Three further full runs: `60 passed in 3.95s`, `4.03s`,
`4.14s`; the cancellation test alone ran `10/10` clean. So the round-1 flakiness is not reproduced here.

Independent probes (read-only apart from `/private/tmp`):

| Probe | Result |
|---|---|
| intent before submit (spy adapter inspects ledger at `submit`) | unit `reserved`, one `reserve`, zero `submitted`, `intent-1.json` present |
| charge default path, no independent report | `charge_ok=None`, verified-charge sum 0, `unverified_charges` has the unit estimate, receipt `charge_verified=false` |
| disk admission, 10 GiB free, two roots × 3 GiB reserved, concurrency 2 | **both submitted**, `starts=2` (combined 6 GiB + 5 GiB margin > 10 GiB) |
| GPU uuid `GPU-does-not-exist`, no probe (CLI/default path) | **submitted**, `starts=1`, no freeze |
| same stable name submitted twice, local subprocess backend | **command executed twice in 5/30 trials** |
| post-launch exception from `submit` | **two jobs a01+a02**, first unreconciled, then freeze |
| wrapper-only SIGKILL (not process group) | adapter says `failed / infrastructure_node`; **child still alive** |
| infra streak, r1 fail→successful retry, r2 success, r3 fail | retry of r3 refused: `infra_roots=['s1','s3']` |
| orphan run dir (data state `running`) | freeze works; **no `orphan` event and `counters.orphans=0`** |
| manifest exclusion probes | literal `r1.c3` refused; **`chr()`/base64/script-indirection accepted** |

Branch diff: `git diff --name-status origin/main...HEAD` shows only additions under
`docs/r1/reports/batch_adapter_20261213/`, the ten new `r1/batch/*.py` files and the four new
`r1/tests/test_batch_*.py` files. No existing source/test module is modified. No credential, sealed
content or `_to_delete` path appears in the diff.

## 2. Findings

### BLOCKING

**B1. The §1 exclusion scan is still bypassable (round-1 finding 4 is not closed).**
`r1/batch/manifest.py:31-46,110-133` is still a denylist over the normalised command/root/host text.
The literal and `+`-split spellings in `test_batch_admission.py:156-172` are refused, but a
trivial obfuscation is accepted before any ledger event:

```
ACCEPTED ['python3','-c',"import importlib; m=importlib.import_module('r1.'+chr(99)+'3'); m.main()"]
ACCEPTED ['python3','-c',"import base64;exec(base64.b64decode('aW1wb3J0IHIxLmMz')).main()"]
ACCEPTED ['bash','-lc','python3 /tmp/x.py']
ACCEPTED ['python3','-c',"import os;open(os.environ['P']).read()"]
```

Reproduction: `python3.11 /private/tmp/pb-review-probes/probe_manifest.py`. The monitor has no
allowlist, path confinement or import guard, so "no scheduler path to evidence" is not established.
The round-1 review asked for an allowlist/path confinement rather than another denylist; that has not
been done. The card requires that no release/gate/C1/scoring/sealed path be reachable.

**B2. Disk admission ignores in-flight reserved writes.**
`r1/batch/monitor.py:373-379` calls `receipts.disk_admission(free, root.reserved_bytes, root.peak_bytes)`
for the candidate only; `receipts.py:77-84` checks `reserved + peak + 5 GiB` with no contribution from
other `reserved`/`submitted`/`running`/`unknown` units. Probe: 10 GiB free, two roots each declaring
3 GiB `reserved_bytes`, `concurrency=2`, synthetic adapter → **both submitted** (`starts=2`). The
combined reservation is 6 GiB, so the policy's remaining-reserved-writes + candidate peak + 5 GiB test
(11 GiB > 10 GiB) would have blocked the second. This contradicts BATCH_EXECUTION §2.4 and card item 3.
`SCHEMA.md:158-159` documents the same narrower per-candidate formula, so the schema also needs
correcting. (Cap admission was fixed and now sums in-flight reservations; disk was not.)

### HIGH

**H1. A post-launch exception is retried as a failed submission, leaving a live job behind.**
`r1/batch/monitor.py:319-329`: only `adapters.LostAck` leaves the unit `unknown`; any other exception
is recorded as terminal `infrastructure_scheduler` and `_maybe_retry` is called. The adapter can raise
after the side effect (e.g. `SubprocessAdapter` has already `Popen`ed the wrapper and then
`atomic_write_json(launched.json)` fails at `adapter.py:251-254`). Probe with a synthetic adapter that
writes the job then raises: two jobs `…-a01` and `…-a02` were created, the first was never reconciled,
then the second failure froze the stage. BATCH §4 says uncertainty about whether a command ran is
ineligible for retry. This is a duplicate-submission path and a lost orphan.

**H2. Wrapper-only death leaves the child running; the monitor then treats the unit as a retryable
infrastructure failure.** `r1/batch/adapter.py:259-283` checks only the wrapper pid; `wrapper.py` is
the only writer of `status.json`, and the child is not killed. Probe: `SIGKILL` the wrapper only (the
existing test at `test_batch_isolation.py:164` kills the whole process group, which hides this), status
stays `running`, the adapter reports `failed / infrastructure_node`, and the child remains alive. If the
retry allowlist includes `infrastructure_node` the monitor resubmits; the old child continues computing
and its charge is never collected. The policy's "ambiguous job state" freeze/read-only handling is not
applied. New defect; the README §2 sentence about a killed wrapper describes only the status pointer.

**H3. Stable-name idempotency is a check-then-act race, not atomic.**
`r1/batch/adapter.py:212-257` (local) checks `status.json` and then `Popen`s; `wrapper.py:99-102`
checks and then writes status without an O_EXCL claim. Two immediate `submit` calls with the same
stable name executed the command twice in **5/30** trials
(`/private/tmp/pb-review-probes/probe_submit.py`). The monitor normally avoids a second submit because
the ledger state is `reserved/submitted/running`, but the fence is only checked inside
`Ledger.append`/`acquire` (`ledger.py:122-141,196-201,273-282`); the external `adapter.submit` side
effect is not fenced. A stale writer that has lost the lock can still reach it. This contradicts the
adapter docstring and README §2 "never duplicate a live attempt".

**H4. GPU visibility/occupancy is not wired into the production monitor.**
`monitor.py:380-385` only calls an optional `gpu_probe`; `monitor.main()` (`monitor.py:472-473`) and
`demo.py:83-84` never construct one, and there is no post-spawn occupancy check. Probe: a root with
`gpu_uuid="GPU-does-not-exist"` is submitted with `starts=1`, no freeze. The standalone `gpu.py` probe
(and `gpu-probe-b.json`) is not the monitor path. Card item 2 requires visibility before spawning a
server and actual occupancy after; `README.md:178-179` documents one probe/two-lane synthetic but not
that the monitor never calls it. New requirement gap.

### MEDIUM

**M1. Receipt verification is thinner than BATCH §3.4 and the pins/artifacts hooks are unreachable.**
`receipts.py:23-57` checks state/exit/token/unit_key, required-artifact presence and hash length, and
`expected_pins`; but `Monitor` defaults `required_artifacts=()` and `expected_pins=None`
(`monitor.py:67-68`) and the manifest/SCHEMA have no fields to supply them. The status's own artifact
hashes are not compared with an expected digest, and command/spec/seed/arm/repeat are not checked
against the ledger reserve (`spec_digest` is recorded but never compared to the status). The wrapper's
`status.json` contains the command but `_status_from_record` ignores it. SCHEMA §3 documents the
thinner check; BATCH §3.4 and the card's "independent checker matches … pins, run IDs, seed sets,
order, artifact checksums" are not met by this monitor alone (Local's validator is the other half).
This is a documented limitation in the schema but is not in README §6's non-claims.

**M2. The two-lane isolation demonstration does not cover request IDs, ports, caches or service
contexts.** `test_batch_isolation.py:35-73` covers distinct run dirs, tokens, unit keys, artifacts and a
sentinel. The card's item 2 and BATCH §2.2 also require request IDs, mutable caches, ports and service
contexts; the local tests have no service/port/cache fixture. This was a residual in the round-1 review
and is still absent from README §6.

**M3. The card's interruption scenario is only partly demonstrated.** `demo-b` kills the monitor
(`os._exit(9)`) and restarts it; the wrappers keep running to completion. The adapter/wrapper is not
killed mid-batch in the end-to-end demo, and the restart is from the same `/work/.../code-b` copy, not a
different checkout. `test_batch_monitor.py:215-230` uses a second `Ledger` in the same process;
`test_batch_monitor.py:354-388` is a clean `--once` handoff, not a kill/restart. The killed-wrapper
test covers only the status report. So "kill the monitor and the adapter mid-batch, restart from a
different checkout" is not shown. The monitor-only crash/restart does show zero duplicates.

**M4. The durable infrastructure streak never resets on a successful non-infrastructure root.**
`ledger.py:350-357` appends every root whose terminal carries an infrastructure reason and never
removes it; `monitor._infra_streak` (`monitor.py:278-282`) returns the lifetime list. Probe: r1 fails
with `infrastructure_node`, its retry succeeds, r2 succeeds, r3 then fails with `infrastructure_node`
→ r3's retry is refused because `infra_roots=['s1','s3']`. The policy's rule is about two *consecutive*
distinct roots; a success by r2 should break the streak. This over-stops (liveness, not a safety hole),
but it is a real behavioural deviation. `receipts.update_infra_streak` implements the reset semantics
but is never called by production; `test_batch_admission.py:101-105` tests only that dead helper, so
that test passes without exercising the ledger. The specific property "a successful retry does not
erase a streak" does pass (`test_batch_monitor.py:327-342`).

**M5. The demo was not run from the delivered code.** `README.md:111-114` says code was copied from
`f78af7237` and "the merge and later commits add documentation/evidence only, not adapter code". That is
false: `git diff --stat f78af7237..HEAD -- r1/batch` is `adapter.py +43/-1`, `monitor.py +4/-3`,
`wrapper.py +2/-2`. The demo-b evidence therefore exercises the f78 code (not the HEAD killed-wrapper,
cap-accounting and `OSError` changes), and there is no rerun at HEAD. The demo results are still useful
for the nominal path, but the provenance claim is wrong.

**M6. The A/A test is not the §2.1 restore.** `test_batch_monitor.py:233-247` manually appends a
`retry` event and compares only the charge; `test_batch_isolation.py:55-73` runs the same command twice
in two directories and compares artifacts/pins/charge. Neither snapshots the pre-action ledger, RNG,
configured seeds, model version, budgets or caches, nor restores them. This is a test/evidence gap
(round-1 finding 10, partially closed), not a production A/A implementation.

### MINOR

**m1. Orphan detection freezes but never records the `orphan` event.** `monitor.py:109-111` calls
`freeze` only; `record_orphan` exists (`ledger.py:500`) but is unused. `counters.orphans` stays 0 and
the SCHEMA §2 `orphan` event is never emitted, so the batch report cannot list orphan IDs from the
ledger (the freeze reason contains the names). Probe: frozen with events
`writer_acquired, stage_init, freeze` and `counters.orphans=0`.

**m2. Evidence claims not supported by the raw files.** README §4.1 "Two seconds later" does not match
the ledger: the first process's stale heartbeat is `01:58:47.412Z`, the second `writer_acquired` is
`01:59:04.879Z` (≈17.5 s). README §4.2 "64 MiB held ~4 s" and "0.0011 GPU-h" are not recorded in
`gpu-probe-b.json` (no `alloc_mb`/`hold_seconds`; only before/peak snapshots and timestamps), so only
the 394→852 MiB rise, PID 142638 at 450 MiB, expected UUID and `verdict.ok=true` are independently
supported. The "run directory is preserved" claim has no run directory in `evidence/` (only JSON/log).
The "byte-identical to tasl2" claim is not verifiable locally; the local sha256 does match the README
prefix `47fa422f…`. README §7 row 10 "complete suite logs" is false at HEAD (see §5 below).

**m3. `demo-b/ticks.jsonl` has two records with `"tick": 1`.** The restart resets the demo's tick
counter (`demo.py:87-90`), and `summary.json` contains only the second process's single tick. This is
the same class of issue round-1 finding 10 noted for `demo-a`; it is cosmetic but the raw tick stream
is ambiguous.

**m4. Narrow race / corruption paths.** `monitor.py:107,113-114` calls `ledger.frozen()` twice; an
operator clearing the freeze between the calls turns `.get` on `None` into an exception. A torn final
line in `ledger.jsonl` raises `ValueError` from `util.read_jsonl` rather than `LedgerCorrupt`, so the
monitor would traceback instead of freezing. Both are narrow, but the "ledger corruption is a stop"
claim only covers the snapshot-ahead case (`ledger.py:256-262`).

## 3. Round-1 findings 1–10

| # | Verdict | Basis |
|---|---|---|
| 1 stage not bound after first tick | **CLOSED** | `monitor.py:100-108` calls `init_stage` every tick; `ledger.py:531-556` compares id/digest/body; test; demo-b stage_id and recomputed body digest `beab34c5…` match. Caveat: `ledger.py:553-556` upgrades a legacy body-less ledger to the first supplied body, so a pre-binding ledger can be rebound once. |
| 2 cap ignored in-flight reservations | **CLOSED** | `monitor.py:342-370` sums reserved/charged/unverified; test passes; the 2×0.75 GPU-h probe starts only one. |
| 3 retry streak erased by retry | **CLOSED as stated** | `infra_roots` is durable; test passes. New over-stop: M4. |
| 4 exclusion scan bypassable | **NOT CLOSED** | B1: `chr()`, base64 and script indirection are accepted. |
| 5 cancellation racy/flaky | **CLOSED** | 10/10 cancellation and 4/4 full new-test runs; handlers installed before first status write, post-`Popen` re-check, process-group signal. The test does not exercise a signal before `Popen`; code reason is sound. |
| 6 charge self-comparison | **CLOSED** | Probe: no independent report → `ok=None`, unverified bucket, `charge_verified=false`; default `require_independent_charge=true` freezes. |
| 7 completed orphans invisible | **CLOSED for detection** | `scan_orphans` flags done/failed and next-attempt dirs; tests. Minor: no `orphan` event (m1); wrapper-only dead child not covered (H2). |
| 8 freeze stopped read-only reconciliation | **CLOSED** | `_reconcile` continues after freeze; `test_freeze_still_collects_a_running_sibling_read_only` passes. |
| 9 stale-fence check-then-act | **CLOSED for the ledger** | `writer.guard` flock around acquire/heartbeat/append/release; acquisition-race test. The external `submit` side effect is not fenced (H3). |
| 10 test/evidence gaps | **PARTIAL** | 60 tests, new-process restart, A/A pins/sentinel, stage/cap/streak/orphan, killed-wrapper. Still missing: adapter-kill/different-checkout interruption (M3), full A/A (M6), disk in-flight (B2), GPU post-occupancy (H4), exclusion obfuscation (B1); demo provenance stale (M5); committed suite logs truncated/pending (m2); duplicate tick id (m3). |

## 4. Passes and evidence verified

- **Intent before submission.** Spy adapter at `submit` saw unit state `reserved`, exactly one
  `reserve`, zero `submitted`, and `intent-1.json` present with the command/spec. `ledger.begin_attempt`
  appends and fsyncs the event and atomically writes/fsyncs the intent before `adapter.submit`
  (`ledger.py:406-457`, `util.py:53-76,88-95`); the monitor calls `begin_attempt` first
  (`monitor.py:308-320`). Demo-b ledger order is `writer_acquired, stage_init, reserve, submitted,
  reserve, submitted, …` with reserve before each submitted.
- **Charge accounting is independent or unverified.** Probe matches the README/SCHEMA claim:
  no report → `charge_ok=None`, verified sum 0, unverified sums recorded, receipt
  `charge_verified=false`; a probe mismatch freezes (`test_charge_mismatch_freezes_before_acceptance`);
  `require_independent_charge` defaults true (`manifest.py:280-282`).
- **Cap admission.** `test_cap_admission_reserves_in_flight_charge` passes; two 0.75 GPU-h roots
  against a 1.0 cap start one and record `blocked_cap`.
- **Stage/roster binding.** Test passes; `evidence/demo-b/manifest.json` recomputes to the ledger's
  `stage_body_digest` `beab34c58aaa8f6895bc3256af8d384d8843e05a6a1579307402734a4788f3b3`; stage_id
  `batch-adapter-demo-demo-b` matches the ledger.
- **Lost ack, vanished unit, orphans, freeze, second failure.** The four monitor tests pass; the
  subprocess lost-ack test exercises the real wrapper and does not duplicate. Running and completed
  orphans freeze; next-attempt dirs are not masked.
- **Cancellation.** 10/10 clean; wrong token refused, victim ends `failed`, sibling `done`.
- **Demo-b raw evidence.** 14 ledger events; counters `submitted=2, verified=2, retried=0, orphans=0`;
  both units attempt 1 with one `reserved` + one `done` attempt; two receipts with `verified_utc` and
  `charge_verified=false`; statuses exit 0, wall 5.072/5.073 s; artifact hashes match the receipt;
  stale lock `writer.stale.09cf7d9d…` preserved; unverified CPU `2.3e-05`; 0 GPU. This supports
  "2 submissions, 2 verifications, 0 duplicates" and the 2.3e-5 CPU figure.
- **GPU probe-b.** `gpu-probe-b.json` supports the expected UUID
  `GPU-4d623e76-7587-ee15-a633-46f60d220d94`, before 394 MiB at `02:01:14Z`, peak 852 MiB at
  `02:01:15Z` (+458 MiB), compute-app PID 142638 at 450 MiB on the expected UUID, no sibling GPU,
  `verdict.ok=true`; local sha256 `47fa422f64d1a622fba1ebc338056cc0881024008e8dbc23b2fa4001ff2b5205`,
  matching the README prefix. The 64 MiB/4 s/0.0011 GPU-h details are not in the file (m2).
- **Diff scope.** Only additions under `docs/r1/reports/batch_adapter_20261213/`, the ten new
  `r1/batch/*.py` and the four new `r1/tests/test_batch_*.py`; no existing module touched; no
  credential/sealed/`_to_delete` content.

## 5. Full suite status (pending; not the basis for this verdict)

- Base run, working-tree capture: **155 failed, 5564 passed, 183 skipped, 25 errors, 2 warnings in
  1990.80 s (0:33:10)**, Python 3.11.5 / pytest 7.4.0, `AR_HARNESS_ROOT=…/harness-0af0a49c`, the two
  documented ignores. The full log (8,862 lines) is in the worktree and contains no `test_batch_`
  tests (it is the pre-branch base). The committed HEAD `suite-base.txt` is only 58 lines (truncated).
- Branch tip: `/private/tmp/suite-tip-20261213c.txt` currently ends in
  `!!!!!!!!!!!!!!!!!!!! KeyboardInterrupt !!!!!!!!!!!!!!!!!!!!` after 107.98 s with **10 failed, 313
  passed, 13 skipped** (a partial run, not a completed full suite); the committed `suite-tip.txt` is one
  progress line. There is no completed matched base-vs-tip comparison. README §5's
  "_filled by the delivery run_" table and §7's "complete suite logs" are therefore not true at HEAD.
- **Is the suite necessary for acceptance?** Not for this verdict: the code findings above stand
  independently of it. A completed tip run plus a side-by-side failure-ID comparison **is** a
  necessary final gate before any future ACCEPT, because the base's 155 failures/25 errors have not
  been shown to be absent or unchanged on the tip. The 60 new tests pass under the harness interpreter
  (3.80 s), so a tip regression in the new code is unlikely, but it is unverified.

## 6. Residual risks and explicit non-claims

- `tmux-ssh` was not run against a remote host (unit test only); there is no HTCondor backend.
- One GPU probe on one card; no two live GPU lanes; the probe is standalone, not the monitor path.
- No independent charge backend on local/tmux; with the default `require_independent_charge=true` a
  production-style run freezes on the first completed unit. The demo deliberately sets it false.
- No production stage is enabled; no evidence input, test seed or signed-note campaign was touched.
  The Local schema confirmation/amendment remains open (`SCHEMA.md` §5).
- The A/A test is not a full pre-action restore; ports/caches/service contexts are untested; the
  `flock` guard is assumed reliable on the shared filesystem; a wrapper-only death, a post-launch
  submit exception and a stale-writer submit are duplicate/live-job paths (H1–H3).
- I did not verify the remote `tasl2` copy of the GPU JSON; I did not run the tip suite; I did not
  modify the repository. The worktree's dirty README/suite-base/suite-env are the delivery's
  in-progress evidence update.
