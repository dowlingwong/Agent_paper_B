# Independent review round 14 — D.3c production driver (`local/20261215-02`)

- **Target branch:** `local/20261215-02-d3c-production-driver`
- **Target tip:** `575d3036837558a128de63529154231bbd5226c6`
- **Target tree:** `cba323f3cf5a1d010d8b078ffb75b5533ee2b841` (verified)
- **Parent:** `c65d43e0fd39702f7771df72edfdbd503fcc1e0e`
- **Base main:** `25c9355c9397dbaee27ee41f5073632fd9524faf` (code base `3ab5a3be`)
- **Review branch/worktree:** `review-20261215-02-d3c-production-driver-r14` at
  `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/review-20261215-02-d3c-production-driver-r14`
  (started at `575d30368`; this review adds only this document)
- **Review date:** 2026-12-15
- **Verdict:** **REVISE**
- **Reviewed inputs:** coordinator card `tasks/local/20261215-02-d3c-production-driver.md` (15 Dec ~17:25 narrow REVISE, items 1–5); integrated Tier-E review `reports/20261215-d3c-production-r3-review.md` F1–F5; unsigned R6 §8.3–§8.5 (`0b4afea59` / `90bee5d4a`); R13 review `D3C_PRODUCTION_DRIVER_REVIEW_R13_20261215.md`; full diff `c65d43e0f..575d30368`. **No production code was edited; no launch, lease, host, credential or protected path was touched.**

## Scope check

`git diff --name-status c65d43e0f..575d30368` shows exactly the five permitted files:

- `r1/c3/d3c_production.py` (+761/−39)
- `r1/tests/test_d3c_production.py` (+535/−58)
- `r1/tests/test_d3c_production_wrapper.py` (+103)
- `tools/d3c_production_wrapper.py` (+75/−19)
- `tools/d3c_proposer_heartbeat.py` (+3)

`git diff --check` is clean; `py_compile` passes for all five files. No 40/64-hex commit or digest literal was added by the diff (`git diff | grep '^+'` over hex literals: none). Pinned/smoke files are untouched: `r1/c3/d3c_runner.py` (`6ca8b0db…`), `r1/c3/d3c_smoke.py`, `r1/c3/d3c_audit.py`, `tools/d3c_proposer_release_watchdog.py` (`9f76088f…`) and `r1/tests/test_d3c_proposer_release_watchdog.py` (`80ce7de1…`) are byte-identical to the parent. No production launch path or smoke path was added or altered outside the driver/wrapper/heartbeat.

## Files and SHA-256 at the target tip

| File | SHA-256 |
|---|---|
| `r1/c3/d3c_production.py` | `9c8c4b4229f1aee31b49d3f808565905c76f3b986b3001b896b839e8b11ef855` |
| `r1/c3/d3c_runner.py` | `6ca8b0db2b70256d7dda8c25c0b30e5b333c30313ed8180862ce39622532110d` |
| `tools/d3c_production_wrapper.py` | `edfded1dde47edb815d7cd6d01402789822a845b8c7edd70c272ee1fdbc6807d` |
| `tools/d3c_proposer_heartbeat.py` | `2a525c21009d3cbcef767ed7fdab7ee5ade1e1f0f7f5c38ea6ae5815670ac862` |
| `tools/d3c_proposer_release_watchdog.py` | `9f76088f9613c79dc5d02e80ef4b4049f66239b20e3616c08025f30401b38f05` |
| `r1/tests/test_d3c_production.py` | `eb78b24e0d1f6287dbe6485b9ef8747dd9e9425c59aaf22a090d5b8efbe6c2fd` |
| `r1/tests/test_d3c_production_wrapper.py` | `b00f7a8412c5ff992e3787491b1c59b9e99f0ae419258fd03c27e57008d64095` |
| `r1/tests/test_d3c_proposer_release_watchdog.py` | `80ce7de15102e56cf00420f64dcbd76fb5bdffd92a03a99843cb142be8978a33` |

## Focused test lane

Ran exactly the specified command in the clean review worktree:

```
AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness \
PYTHONPATH=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness/src \
/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python -m pytest -q \
-p no:cacheprovider -rs r1/tests/test_d3c_production.py \
r1/tests/test_d3c_production_wrapper.py r1/tests/test_d3c_proposer_release_watchdog.py
```

→ **70 passed, 0 skipped, 0 failed in 224.57 s (exit 0)**. The matched full `r1/tests` suite, host Gate A and TASL-7 live checks were **not** run by this review.

## Verification table

| Requirement | Result | Evidence / notes |
|---|---|---|
| F1a SIGTERM/SIGINT/SIGHUP structured STOP | **PASS on main path; gap at startup** | `StructuredDriverLoss` + allowlisted `confirmed_kill_or_reset` (`d3c_production.py:214,242,257-284`); handler raises and exception path records `loss_source=signal`, `structured_loss_evidence` (`:4935-4948`); 3-way parametrized test `test_d3c_production.py:3269`. Handlers are installed only at `:4553`, after `out.mkdir` (`:4467`) and after up to 143 imported progress writes (`:4496-4541`) — see m1. |
| F1b operator reconciliation of unsealed dead root | **FAIL-CLOSED GAP (major)** | `reconcile_attempt_root` verifies progress chain, sealed campaign/audit and writes/seals `RECONCILIATION.json` (`:2291-2463`); recovery imports the prefix (`test_d3c_production.py:3591`, passes). But the target root is not bound/validated against the launch/binding (see M2). Kill -9 test covers a kill after ≥2 progress records only; see m2. |
| F2 first heartbeat failure → alert + freeze / resume / stop conditions | **PARTIAL (major)** | Wrapper writes `d3c_heartbeat_freeze/v1` marker, logs alerts, clears on `HEARTBEAT_OK`, stops driver only on sender exit or wrapper/driver identity change (`tools/d3c_production_wrapper.py:170-234,302-335,353-391`); wrapper test `:475`. Driver consumes marker only before a new campaign (`:292-305,4616`), not before worker runs or C6 audit runs — see M1. `r7` has no driver-level freeze/resume test (m5). |
| F3 second-loss escalation record | **PASS on inspection; test gap** | `ESCALATION_SCHEMA`/keys, file hash/binding check, note/addendum hash binding, prior_losses/authorized_attempt/campaign match (`:2173,2183-2250`); gate at `:4423-4456`; `plan_recovery` escalation flag (`:2840-2903`). Guarded end-to-end gate test monkeypatches real receipt validation (`test:3444`), see m4. |
| F4 two-host port/attestation/health binding | **PASS for validation; partial dispatch scope** | Port equality listener↔base URL (`:1350-1390`), explicit port/credentials/query rejection; TASL-7 watchdog attestation schema/sha/argv/paths/host/lease verified (`:1401-1435,1461-1470`) and remote paths not treated as local hashed paths (`:2604-2622,2692-2704`); `ReleaseGuard.check_health` checks pid/proposer_dir/lease_path, armed/count/silence (`:2952-2986`), called at arm/re-dispatch (`:1216-1226,4618,4723`). Identity/health check is still not per worker run (M1). |
| F5 `max_tokens == 4096`; mandatory `ledger_run_ids` | **PASS** | `:1478-1479`; mandatory sentinel at `:3250-3301`; tests `:3318` and resolver test `:2662-2722`; all production callers pass ledger IDs (`:2400-2404,4743-4748,4992-4997`). |
| Scope / no hard-coded commits / pinned files | **PASS** | Exactly five files; runner/watchdog/smoke unchanged; no 40/64-hex literals added; `diff --check` and compile clean. |

## Findings

### Blocking findings

None.

### Major findings

**M1 (F2/F4) — Heartbeat freeze and live `/health` dispatch checks stop at campaign/audit-block boundaries, not every campaign/run; no driver-side freeze/resume test.**

- `_wait_for_heartbeat_resume` is invoked only at the top of the outer campaign loop (`d3c_production.py:4616`, helper `:292-305`). `TimedRunner.run` (`:3666-3712`) and `_MonitoredAuditRunner.run` (`:4049-4143`) never consult the freeze marker, and the per-campaign health check at `:4618` and pre-audit-block health check at `:4723` are not applied before each worker run/audit run. While the wrapper's freeze marker is active (first failed heartbeat before `--max-failures` exit), an in-flight campaign continues dispatching new training/verification runs and its C6 audit runs. This conflicts with the 17:25 ruling "freeze dispatch (no new campaign/run)" and R6 §8.3 "freeze new dispatch", and `check_health` is not run "before every dispatch" as item 4 requests. The new test lane has no production-driver test that a marker blocks dispatch, clears without killing the driver, resumes, and records `heartbeat_freeze_events`; the only new check is the wrapper-level marker test (`test_d3c_production_wrapper.py:475`), whose stub driver never reads the marker.
- Recommendation: gate `TimedRunner.run` (and the audit runner / `run_production_audit` call) on the marker and `/health` with the same freeze-wait semantics, and add a driver-level synthetic test with a marker created mid-campaign and cleared to prove no new run starts while frozen and dispatch resumes afterwards.

**M2 (F1) — Operator reconciliation writes and seals any unsealed directory without binding/validating the target root to the launch attempt.**

- `reconcile_attempt_root` (`d3c_production.py:2291-2463`) requires only that `root` be a non-symlink directory, not already terminal/sealed (`:2301-2313`, `:2318-2322`). The CLI (`main`, `:5065-5072`) accepts `--launch`, `--launch-sha256`, `--operator`, `--evidence` and `--reconcile-root`; it does not load the note/binding and never checks that `--reconcile-root` equals the signed `launch_id_and_fresh_attempt_root` declaration (`binding["launch_id_and_fresh_attempt_root"]` / `spec.notes`). It also does not require any attempt artifact when the progress journal is absent.
- Independent probe (read-only worktree, temp directory): `reconcile_attempt_root(arbitrary_dir, spec, operator="op", evidence="wrong path")` **succeeded**, wrote `RECONCILIATION.json` into the directory, and ran `T.seal(root_path)` adding `SHA256SUMS` over the unrelated `important.txt`; the resulting record had `campaigns_done=[]`. A mistyped operator path therefore mutates/seals an unrelated tree and produces a signed `host_or_kill` reconciliation record for a non-attempt root.
- Recommendation: make the reconciliation CLI load/verify the signed note+binding (or at minimum compare `root.resolve()` to the signed fresh-attempt-root declaration) and refuse unless the path is the declared attempt root (and optionally that it carries attempt structure when progress is absent). Add a negative test for a wrong/mismatched root path, just as the run/launch path checks do.

### Minor findings

**m1 (F1 ordering) — Signal handlers are installed after root creation and prior-progress import.**
`_install_driver_signal_handlers()` runs at `d3c_production.py:4553`, after `out.mkdir` (`:4467`) and after the loop that writes one progress record per imported completed campaign (`:4496-4541`). For a late recovery attempt this loop can write up to 143 records with `fsync`, so SIGTERM/SIGINT/SIGHUP during that window terminates the driver unsealed instead of sealing a structured STOP. Operator reconciliation can still recover such a root, but the signal-handler requirement is not met for that window. Install handlers immediately after the root is created (before the import loop), and restore them in `finally`.

**m2 (F1 recovery edge) — Some kill -9 timing windows make the root unreconcilable by the tool.**
Probe: a `progress/` directory containing an orphaned `.000.json.tmp-<pid>` (left if SIGKILL lands inside `_write_completion_progress`) is refused with "completion progress records are not contiguous from 000.json" (`d3c_production.py:2323-2330`). Likewise a campaign+audit sealed beyond the last journal record is refused ("a sealed completed campaign/audit is not in the completion progress journal", `:2413-2416`), and a partially written `SHA256SUMS`/terminal makes `reconcile_attempt_root` refuse at `:2318-2322`. All are fail-closed, but they leave narrow kill -9 windows with no tool path; document the operator handling or tolerate/ignore clearly identified orphan temp files (while never importing unverified seals).

**m3 (F2 liveness) — Wrapper SIGKILL while a freeze marker is active leaves the driver waiting indefinitely.**
`_wait_for_heartbeat_resume` loops only on marker existence (`:292-305`). The sender exits cleanly when the wrapper disappears, the watchdog releases within its timeout, but the driver is still waiting on the marker (which the dead wrapper will never clear) and keeps its TASL-2 lease until an operator kills it. A wall-clock/parent-liveness bound in the wait loop (or checking sender/wrapper liveness via the marker owner) would avoid the stuck driver; Gate A should include wrapper-SIGKILL during a freeze.

**m4 (F3 test coverage) — Second-loss gate test bypasses real receipt validation.**
`test_production_r7_second_loss_accepted_with_escalation_before_dispatch` (`test_d3c_production.py:3444`) monkeypatches `PX._validate_prior_attempts_data` to return synthetic `attempts`/`receipt`, so it does not prove that a real `PRIOR_ATTEMPTS` receipt containing `recovery_escalations` (with real sealed STOP roots for attempts 1–2) passes validation and enters dispatch; the direct `verify_recovery_escalation` test (`:3396`) uses an empty `attempts` list. `_validate_prior_attempts_data` appears correct on inspection (`:2173`), but an end-to-end synthetic two-sealed-STOP + escalation attempt-3 test is needed.

**m5 (F2/F4 test coverage) — No production-lane tests for driver marker freeze/resume or dispatch-time health failure.**
As noted in M1, only the wrapper marker test exists. There is also no test that an armed `/health` identity/count mismatch at dispatch stops the sealed driver path (unit tests cover `check_health` raising; `test_d3c_production.py:3353`).

**m6 (carried R13/R6 §8.3 minors, unchanged by this commit).**
`walk_production_paths` still hashes every `argv_file_pins` entry before `_validate_argv_arguments` rejects a private-token path listed there (`d3c_production.py:2772-2781` before `:2702-2707`), contrary to R6 §8.3 "Exclude private token paths from digest maps before reading any file for hashing"; complete-vector/extra-positional-token enforcement (m1), per-flag placeholder mapping (m3) and audit `errors`/`run_id` strictness (m4) also remain as carried minors. The R6 §8.3 missing-remote-directory negative test is still absent (the new test mutates attestation argv, which fails at the attestation comparison rather than exercising remote-path handling with matching attestation). These are non-blocking and outside the narrow F1–F5 delta, but should be closed before integrated Tier-E acceptance.

## Disposition

- F1 signal STOP: main path works; startup ordering gap (m1) and reconciliation kill-window edges (m2).
- F1 operator reconciliation: functional recovery/import path works and is tested, but target-root validation is missing (M2, probe-confirmed).
- F2 heartbeat freeze: wrapper side works and is tested; driver-side freeze/health coverage is campaign/audit-block only, not per campaign/run, and lacks a driver test (M1, m5); wrapper-SIGKILL-during-freeze liveness gap (m3).
- F3 escalation: schema/verification/gating implemented; end-to-end test gap (m4).
- F4 two-host binding: port equality, TASL-7 attestation hash/path binding and `/health` identity checks implemented; dispatch granularity shares M1.
- F5 minors: both enforced with tests.
- No blocking finding, but M1 and M2 are major functional/fail-closed gaps that should be fixed and retested before acceptance.

`REVISE`
