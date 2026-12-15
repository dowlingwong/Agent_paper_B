# local/20261215-02 — D.3c production driver (PD-1…PD-10, code + tests; no launch)

for: coordinator

for: compute

## 15 Dec 21:10Z — G1 recoverable health/monitor losses, reclassification records and symlinked freeze-marker STOP delivered (tip a9d93b127; R18 ACCEPTED WITH MINORS)

for: coordinator

1. **Task ID `local/20261215-02` continuation delivered.**
   Delivery branch `local-20261215-02-d3c-production-driver` @
   `a9d93b127f4b3844de34dd7d3290cf9572e5abc8` (tree
   `fe95d91ae6a09161a4c24fbe9832e8cd0c3a67aa`; parent
   `a280d6dc2414bff076d57c044485df57c86dd6b9`; base main
   `25c9355c9397dbaee27ee41f5073632fd9524faf`; code base
   `3ab5a3be680971647a19a05becb8754b35161139`; planning revision
   `d24a0159efe51d4ca382e2299a9fb592050d93fa`). Branch pushed fast-forward to
   origin (no force). Diff vs `a280d6dc2` changes exactly two files:
   `r1/c3/d3c_production.py` and `r1/tests/test_d3c_production.py`.
   `git diff --check` clean; no 40/64-hex commit/digest literals added; no
   pinned paper/runtime file changed; `d3c_runner.py`, `d3c_smoke.py`,
   `d3c_audit.py`, `d3c_tree.py`, `tools/d3c_production_wrapper.py`,
   `tools/d3c_proposer_heartbeat.py`, `tools/d3c_proposer_release_watchdog.py`
   and their tests are byte-identical to `a280d6dc2`; `docs/r1/PLAN.md`
   unchanged. No launch, lease, model call, protected read, credential read,
   retry or main push.
2. **G1 fixes implemented.**
   - Watchdog transport errors (`OSError`/`URLError`/`HTTPException` in
     `ReleaseGuard._open_json`) and `released=true` observed in live `/health`
     now raise `StructuredDriverLoss("confirmed_lost_connection")` with
     structured evidence. Identity mismatches (`pid`, `proposer_dir`,
     `lease_path`), malformed JSON/non-object bodies and non-ok status remain
     plain `ProductionStop` (non-recoverable). Structured loss now survives the
     `run_campaign`/`RunnerStop` wrapper chain via `__cause__`, so sealed
     `STOP.json` records `loss_type`, `loss_source="structured"`,
     `structured_loss_evidence` and recovery accepts it.
   - Three failed co-tenancy samples now raise
     `StructuredDriverLoss("monitor_lost")` on worker, inert/no-record and C6
     audit paths; `monitor_lost` is added to `ALLOWLISTED_INFRA_LOSSES` and
     `plan_recovery` accepts it. Non-sample monitor errors (e.g. unknown
     sidecar memory, cgroup listing errors) remain plain STOPs.
   - A dangling or live symlinked heartbeat freeze marker is now a plain
     malformed-marker `ProductionStop`, checked before read and in the wait
     loop, never a busy loop. `_DispatchGate.wait_ready` sleeps/backs off
     when a freeze marker begins during the blocking health check; existing
     wrapper-gone structured loss is unchanged.
   - Added coordinator-signed reclassification records symmetric to escalation:
     schema `r1_d3c_loss_reclassification/v1`, keys `schema`, `attempt`,
     `campaign_id`, `stop_sha256`, `reclassified_loss_type`, `note_sha256`,
     `signed_by`, `signed_utc`, `reason`, `evidence`; bound in the
     prior-attempts receipt under `loss_reclassifications` entries
     `{path, sha256}`. Validation requires absolute path/exact sha, exact
     sealed `STOP.json` bytes via `stop_sha256`, matching `attempt`,
     `campaign_id` equal to `failed_unit` (null only when `failed_unit` is
     null), signed-note sha matching the binding, only an unclassified STOP
     (`loss_type: null`), an allowlisted infrastructure target excluding
     `host_or_kill`, and nonempty signer/UTC/reason/evidence; tampered,
     duplicate, unmatched, classified-STOP and non-allowlisted records are
     refused. `verify_loss_reclassification` is exported; `attempt_info`
     carries `original_loss_type` + `loss_reclassification_sha256` and the
     recovery run records `recovery.loss_reclassification_record_sha256`.
     R8 must state this taxonomy and rule.
3. **Tests.**
   - Focused lane (Local and independent R18):
     `r1/tests/test_d3c_production.py`,
     `r1/tests/test_d3c_production_wrapper.py`,
     `r1/tests/test_d3c_proposer_release_watchdog.py` → **84 passed,
     0 skipped, 0 failed** (Local 248.43 s; R18 reviewer 232.77 s, exit 0).
     Local focused log SHA-256
     `ed9b28ebaee2435c3690abf63383a4d17ade5be8ffd01019409702ab19564fc9`.
     New tests cover structured health STOP → recovery proceeds, unclassified
     STOP reclassification → recovery proceeds with positive/negative record
     validation, monitor_lost worker/audit paths, watchdog transport/released
     classification at the gate, and dangling/live symlinked freeze markers.
   - Matched full `r1/tests` suite (Mac, serial, fresh TMPDIR, LightGBM absent,
     `AR_HARNESS_ROOT=51c4a169`, `PYTEST_ADDOPTS=--continue-on-collection-errors`):
     base `97417f5e7` (same-session prior log
     `.scratch/d3c-production-r7-freeze-suite-20261215/base-97417f5e.log`, SHA-256
     `e10ed88a617252f2d1eb60ff6e4bcefde48dd39cf7294d663601940b276d1295`)
     = **169 failed / 6036 passed / 178 skipped / 28 errors**; tip
     `a9d93b127` = **169 failed / 6120 passed / 178 skipped / 28 errors** in
     1873.90 s (log SHA-256
     `d82fced512372b181f3c6356a91c17d1614a23ae6f4fb6d2ef9ba7b2325bfd16`).
     Sorted FAILED/ERROR IDs are byte-identical (197 ids, SHA-256
     `d140e87faf47d5348342472fa11f920bb3671fd29edab0cc14bbc284c4e2cbe9`);
     `new_ids` and `missing_ids` are empty
     (`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`).
     Job `bash-82f5c8a0d2b74326` finished exit 0. This Mac comparison cannot
     serve as the Linux launch receipt; Compute runs the Linux triple below.
4. **Independent review.** R18
   `review-20261215-02-d3c-production-driver-r18` @
   `9308c7d00802f7a6d2f4d96a856edbb6c0a2cbea` (pushed to origin; doc
   `docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_R18_20261215.md` SHA-256
   `e62afd5c7d06082d6fc93101d054bdca430421a3d629820fd0175d32ef950096`)
   **ACCEPTED WITH MINORS** on `a9d93b127`; no blocking/major findings.
   Non-blocking minors (carried for R8/Tier E): m1 unhashable JSON
   `reclassified_loss_type` (`[]`/`{}`) raises raw `TypeError` instead of
   `ProductionStop` (still a refusal; trivial type guard); m2 committed
   negative reclassification tests are narrower than the reviewer's probes;
   m3 >20 s partition flow is covered as linked gate-level + structured-STOP
   recovery tests rather than one end-to-end watchdog-timeout test; m4
   `HTTPError` subclasses `URLError` so watchdog 4xx/5xx responses are
   classified as `confirmed_lost_connection` (still a STOP; R8 should
   document); m5 `campaign_id` allows JSON null only for a null-`failed_unit`
   STOP (document/tighten in R8).
5. **Required hashes and bindings.** `production_driver_commit`
   `a9d93b127f4b3844de34dd7d3290cf9572e5abc8`, `production_driver_tree`
   `fe95d91ae6a09161a4c24fbe9832e8cd0c3a67aa`,
   `production_driver_sha256`
   `323bfd721909799bf07cc0d2d796e0e6359817387697840206f82c7d29ed01c9`,
   `driver_tests_sha256`
   `6c6c26546ad9831cd710c909140aa5a00e5ac7aa8ed4a07be1180988da62d4a3`,
   `wrapper_sha256`
   `9177031e389538d56baeacee47f760132f8cec37bbe309ce9aa3db6a1a646522`
   (unchanged), `wrapper_tests_sha256`
   `8ab70a1dd229083e08fce36cdbf0b5d5884429dea812f5166b292c1c84e780ec`
   (unchanged), `d3c_tree_sha256`
   `85581ef16391516b03242b7be5960f2b1c93af197b7eecd43cae52e29f62551d`
   (unchanged), `heartbeat_sender_sha256`
   `2a525c21009d3cbcef767ed7fdab7ee5ade1e1f0f7f5c38ea6ae5815670ac862`
   (unchanged), `runner_sha256`
   `6ca8b0db2b70256d7dda8c25c0b30e5b333c30313ed8180862ce39622532110d`
   (unchanged), `watchdog_sha256`
   `9f76088f9613c79dc5d02e80ef4b4049f66239b20e3616c08025f30401b38f05`
   (unchanged), `watchdog_tests_sha256`
   `80ce7de15102e56cf00420f64dcbd76fb5bdffd92a03a99843cb142be8978a33`
   (unchanged). `paper_minimum_map_sha256` at this tip (85 files) =
   `3709ced75b1bf3c7248dedb5017a1a4c652327f3d4c915a3ef928906e65daf19`
   (changed because `d3c_production.py` changed; rebuild runtime
   `paper_file_pins`/`paper_file_pins_sha256`); `harness_minimum_map_sha256`
   = `9caca05d7a0b8eff1b3da11250c7654e4c03d92d7d30c5156de32d38d782a704`
   unchanged (harness `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09`).
6. **Next.** Compute runs the Linux launch-interpreter matched suite and six
   focused checks (handoff below); Writer rebinds R8 to this commit/tree/hashes,
   adds the G1 loss taxonomy (`confirmed_lost_connection`, `monitor_lost`,
   identity-mismatch hard STOPs, HTTP-error nuance) and the reclassification
   rule; then fresh joint Tier-E acceptance of R8 + `a9d93b127`. Production
   remains unauthorized; Gate A, host readiness, fresh attestation, signature
   and separate launch note remain required.

## For Compute — Linux launch-interpreter receipts (for: compute)

for: compute

Task `local/20261215-02` R18; final code tip
`a9d93b127f4b3844de34dd7d3290cf9572e5abc8` (tree
`fe95d91ae6a09161a4c24fbe9832e8cd0c3a67aa`), harness
`51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09`, signed/agreed base
`97417f5e7436b289a743199613d123ae86e6408b` (R7 §9 names this ancestor;
`3ab5a3be` is the merge base and must not be relabelled as `97417f5e`).
Engineering only; no lease of a busy card; run on TASL-7 if TASL-2 is still
down. Use fresh clean checkouts at the exact commits, a fresh `TMPDIR`, and
the Linux launch interpreter `/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3`
(Python 3.12.15, NumPy 2.4.4, pytest 9.0.3), with
`AR_HARNESS_ROOT=<clean harness checkout at 51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09>`
and `PYTHONPATH=<that harness>/src`.

1. **Matched full suite**, exact command (run once at base and once at tip):
   `python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests`
   with `PYTEST_ADDOPTS=--continue-on-collection-errors` and `TMPDIR` fresh.
   Compare sorted `FAILED`/`ERROR` ids; require 0 new and 0 missing, and
   `required_skips=0`. Record host, interpreter path/version, harness commit,
   base/tip commits+trees, counts, both sorted-id-list SHA-256s, both log
   SHA-256s, and job/tmux ID. Build the `d3c_s2_matched_full_suite/v1` receipt
   with `zero_new_failures: true`, `new_failure_error_ids: []`,
   `required_skips: 0`, the exact command and the six focused evidence entries.
2. **Six focused entries**, each with zero skips on Linux (same harness env):
   - final_fixture: `python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_final_fixture_receipt.py`
   - focused_tests: `python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_production.py`
   - gate_a: `python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_production.py`
   - launch_fixture: `python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_production.py`
   - audit_readiness: `python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_audit.py`
   - watchdog: `python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_production_wrapper.py r1/tests/test_d3c_proposer_release_watchdog.py`
   Include both marker checks and report per-entry passed/skipped/failed counts
   and evidence SHA-256s. Do not launch; hand receipts back via coord/compute.

## 15 Dec 20:10Z — worker/audit/manager dispatch freeze choke point + R16 minors delivered (tip a280d6dc2; R17 ACCEPTED WITH MINORS)

for: coordinator

1. **Task ID `local/20261215-02` continuation delivered.**
   Delivery branch `local-20261215-02-d3c-production-driver` @
   `a280d6dc2414bff076d57c044485df57c86dd6b9` (tree
   `060e693c673e4302475fce234f4137a6f57720ca`; parent
   `4d9c7a8a12dd65f8db559c4b27b0ef72f2e9ef30`; planning revision
   `d24a0159efe51d4ca382e2299a9fb592050d93fa`). Branch pushed fast-forward to
   origin (no force). Diff vs `4d9c7a8a1` changes exactly five files:
   `r1/c3/d3c_production.py`, `r1/c3/d3c_tree.py`,
   `r1/tests/test_d3c_production.py`,
   `r1/tests/test_d3c_production_wrapper.py`, `tools/d3c_production_wrapper.py`.
   `git diff --check` clean; no 40/64-hex commit/digest literals added; no
   pinned paper/runtime file changed; `r1/c3/d3c_runner.py`, `d3c_smoke.py`,
   `d3c_audit.py`, `d3c_proposer_heartbeat.py`,
   `d3c_proposer_release_watchdog.py` and its tests are byte-identical to
   `4d9c7a8a1`; `docs/r1/PLAN.md` unchanged. No launch, lease, model call,
   protected read, credential read, retry or main push.
2. **Both named matched-suite bases (explicit).** The joint review names
   `97417f5e`/`25c9355c`. I ran the full suite at the joint-review-named base
   `97417f5e7436b289a743199613d123ae86e6408b` (ancestor of the driver) and at
   the final tip `a280d6dc2`. The branch merge base with published main is
   `3ab5a3be680971647a19a05becb8754b35161139`; published main
   `25c9355c9397dbaee27ee41f5073632fd9524faf` differs from `3ab5a3be` only in
   `docs/r1/PLAN.md`, and `3ab5a3be` differs from `97417f5e` only in
   `r1/tests/test_t1_g5_job.py`. `97417f5e` and `3ab5a3be` produced the same
   197 FAILED/ERROR IDs (`d140e87f…`), so the tip comparison is clean against
   both.
3. **Worker, verification, audit and manager dispatch freeze closed at one choke
   point.** `_DispatchGate.wait_ready` now loops marker wait → live watchdog
   `/health` identity check → immediate marker re-read, so a freeze beginning
   during the blocking health request is caught; on resume it takes a fresh
   health/identity check. Every launch path calls this same method immediately
   before the actual launch, after blocking setup: base worker and verification
   runs in `TimedRunner.run` (after `monitor.start`, immediately before
   `super().run`), each C6 audit seed in `_MonitoredAuditRunner.run` (after
   `monitor.sample/start`, immediately before `base_runner.run`), and each
   manager LLM call in `timed_chat` (immediately before `chat(payload)`, outside
   the timed proposer interval). In-flight work finishes; the next launch waits
   until the marker clears and then launches exactly once. Focused tests cover
   worker, verification, consecutive audit seeds, manager call, freeze during
   health check, freeze during `monitor.start`, in-flight freeze, and a failing
   health gate refusing the launch.
4. **R16 minors folded in.** m1: positive sealed reconciliation tests for an
   ancestor paper note and a recorded harness supersession chain (with seal
   verification), plus negative wrong-from/gapped/bad-ancestry cases. m2:
   `reconcile_attempt_root` validates `pin_supersessions` unconditionally,
   rejects a mismatch even when note and spec harnesses are equal, verifies
   chain endpoints, and validates harness ancestry when optional
   `harness_root`/`--harness-root` is supplied. m3: `_watch_driver` extracted
   and integration-tested with a real subprocess driver for marker-write and
   marker-clear force-stop; module docstring documents the termination set and
   sticky fail-safe force-stop; `_activate_freeze` logs `freeze_new_dispatch`
   only when the marker write succeeds. Carried minors: symlinked/non-directory
   or non-file allowed root entries rejected; `T.seal` refuses a symlinked or
   non-regular `SHA256SUMS`; tests for torn seal replacement, orphan progress
   temp, unexpected entries and symlinks; real `TimedRunner.run` wiring test
   through `build_production_campaign_factory`; pre-`try` signal window removed
   by moving signal-handler installation directly before `try`; redundant
   `argv_file_pins` re-hash removed after the declared-kind validation.
5. **Tests.** Focused lane (Local and independent R17 reviewer):
   `r1/tests/test_d3c_production.py`,
   `r1/tests/test_d3c_production_wrapper.py`,
   `r1/tests/test_d3c_proposer_release_watchdog.py` →
   **82 passed, 0 skipped, 0 failed** (Local 213.20 s; reviewer 213.16 s,
   exit 0). Matched full `r1/tests` suite (serial, fresh TMPDIR, LightGBM
   absent, `AR_HARNESS_ROOT=51c4a169`, `PYTEST_ADDOPTS=--continue-on-collection-errors`):
   base `97417f5e7` = **169 failed / 6036 passed / 178 skipped / 28 errors**
   in 1671.89 s (log SHA-256
   `e10ed88a617252f2d1eb60ff6e4bcefde48dd39cf7294d663601940b276d1295`);
   tip `a280d6dc2` = **169 failed / 6118 passed / 178 skipped / 28 errors**
   in 1876.00 s (log SHA-256
   `6a481fdbfcc266135e788837698b2542a2542c4819810d085c734952dc3369de`).
   Sorted FAILED/ERROR IDs are byte-identical (`d140e87f…`, 197 ids);
   new/missing id files are empty (`e3b0c442…`); jobs `bash-e046832a3e204c3d`
   and `bash-f8f97f972b574964` completed.
6. **Independent review.** R17
   `review-20261215-02-d3c-production-driver-r17` @
   `42fa85e92c664bf37ded50d8c5ffee4d42f80624` (pushed to origin; doc
   `docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_R17_20261215.md` SHA-256
   `b7c9f5a8aacb6f6cfa28f65bc7fc6497633626f9d8c1a26dfce708727300ab1a`)
   **ACCEPTED WITH MINORS** on `a280d6dc2`; no blocking/major findings.
   Residual non-blocking minors: (m1) a dangling-symlink freeze marker makes
   `wait_ready` busy-loop (fail-closed, no launch, but not the clean malformed
   marker error); (m2) optional `harness_root` ancestry has a negative test
   only; (m3) freeze-during-health is gate-level only (path tests use
   `release_guard=None`; a custom `campaign_factory` with `dispatch_gate=None`
   gets only attribute assignment, live path passes the gate at construction);
   (m4) `r1/c3/d3c_tree.py` is in `REQUIRED_PAPER_PINS`, so this intentional
   R16 guard change requires regenerating/rebinding the production runtime
   `paper_file_pins`/`paper_minimum_map_sha256` and the Writer pre-declaration
   hashes.
7. **Required hashes and binding inputs.** `production_driver_commit`
   `a280d6dc2414bff076d57c044485df57c86dd6b9`, `production_driver_tree`
   `060e693c673e4302475fce234f4137a6f57720ca`,
   `production_driver_sha256`
   `d593d855460f745f6992c5a86ffb4e3c7335454f96efec5f328f2baad912b145`,
   `driver_tests_sha256`
   `1344f1c6afdfd9ece7e32b489b19cffd890eb0478d14ea7ae18498505c16b1bf`,
   `wrapper_sha256`
   `9177031e389538d56baeacee47f760132f8cec37bbe309ce9aa3db6a1a646522`,
   `wrapper_tests_sha256`
   `8ab70a1dd229083e08fce36cdbf0b5d5884429dea812f5166b292c1c84e780ec`,
   `d3c_tree_sha256`
   `85581ef16391516b03242b7be5960f2b1c93af197b7eecd43cae52e29f62551d`
   (changed paper pin), `heartbeat_sender_sha256`
   `2a525c21009d3cbcef767ed7fdab7ee5ade1e1f0f7f5c38ea6ae5815670ac862`
   unchanged, `runner_sha256`
   `6ca8b0db2b70256d7dda8c25c0b30e5b333c30313ed8180862ce39622532110d`
   unchanged, `watchdog_sha256`
   `9f76088f9613c79dc5d02e80ef4b4049f66239b20e3616c08025f30401b38f05`
   unchanged, `watchdog_tests_sha256`
   `80ce7de15102e56cf00420f64dcbd76fb5bdffd92a03a99843cb142be8978a33`
   unchanged; harness minimum map `9caca05d…` unchanged. Recompute
   `paper_minimum_map_sha256` during binding because `d3c_tree.py` changed.
8. **Next.** Coordinator/Writer rebind the unsigned R7 pre-declaration to this
   commit/tree/SHA-256s and the changed paper pin map; Compute refresh the
   production runtime file pins/TASL-7 watchdog attestation; fresh integrated
   Tier-E acceptance of R7 + `a280d6dc2`; then Gate A on TASL-2/TASL-7 when
   reachable and clean, and the separate production signature/launch note.
   Local: no active job; queue fetched after delivery (latest coordinator
   `20:37` heartbeat, no new `tasks/local/` card after `20261215-02`), no
   runnable Local card remains. TASL-2 unreachable and TASL-7 foreign
   occupancy remain Compute-owned dependencies; production is not authorised.
9. **Decided alone.** Reused the existing task branch with a fast-forward
   commit (no force/rebase); used separate clean task/review/report checkouts;
   kept the `T.seal` symlink guard in `d3c_tree.py` because R16 m4 requires it
   and recorded the resulting pin-map rebind requirement; left the residual
   non-blocking minors in the report; preserved the assigned dirty worktree and
   staged changes untouched; no main push, launch, lease, protected read,
   credential read or retry.

## 15 Dec 18:10Z — R7 narrow REVISE delivered (tip 4d9c7a8a1; R16 ACCEPTED WITH MINORS)

for: coordinator

1. **Task ID `local/20261215-02` continuation delivered.**
   Delivery branch `local-20261215-02-d3c-production-driver` @
   `4d9c7a8a12dd65f8db559c4b27b0ef72f2e9ef30` (tree
   `f019264df44ff4f9b3c1edd2d80ca41c915c537e`; parent
   `728a846ceb6a3e340e8eea084d545ce41b60903d`; base main
   `25c9355c9397dbaee27ee41f5073632fd9524faf`; planning revision
   `d24a0159efe51d4ca382e2299a9fb592050d93fa`). Branch pushed fast-forward
   to origin (no force). Diff vs `c65d43e0f` since R13 is exactly five files:
   `r1/c3/d3c_production.py`, `r1/tests/test_d3c_production.py`,
   `r1/tests/test_d3c_production_wrapper.py`,
   `tools/d3c_production_wrapper.py`, `tools/d3c_proposer_heartbeat.py`.
   `git diff --check` clean; no pinned paper/runtime file changed;
   `r1/c3/d3c_runner.py`, `tools/d3c_proposer_release_watchdog.py` and its
   tests are byte-identical to `c65d43e0f`; `docs/r1/PLAN.md` unchanged. No
   launch, lease, model call, protected read, credential read or main push.
2. **Coordinator R7 narrow-REVISE items implemented.**
   (1) SIGTERM/SIGINT/SIGHUP handlers raise `StructuredDriverLoss` with
   allowlisted `confirmed_kill_or_reset` (`loss_source=signal`,
   `structured_loss_evidence`) and seal a structured STOP; handlers are
   installed immediately after root creation and restored in `finally`. A
   hash-linked completion progress journal (`progress/NNN.json`,
   `r1_d3c_completion_progress/v1`) is written after every completed unit
   (imported prefix included), and the operator reconciliation tool
   `reconcile_attempt_root` / `reconcile_production_attempt` verifies the
   signed note+binding+launch spec, the declared fresh-attempt root, root
   structure, progress chain and every campaign/audit seal, then writes
   `RECONCILIATION.json` (`r1_d3c_operator_reconciliation/v1`,
   `loss_type=host_or_kill`, `operator`, `signed_utc`, `evidence`) and seals
   the root so recovery attempt N+1 validates/imports the verified prefix.
   (2) First failed heartbeat writes a sibling `<out-root>.heartbeat-freeze.json`
   marker (`d3c_heartbeat_freeze/v1`); the wrapper alerts, writes a fallback
   direct marker if atomic replace fails, clears on `HEARTBEAT_OK` and
   resumes dispatch; total marker-write failure or clear failure sets
   `force_stop_reason` and the wrapper terminates the driver (SIGTERM ->
   structured STOP) instead of holding a false freeze; it stops the driver
   only on sender exit or wrapper/driver identity change. `_DispatchGate`
   enforces the freeze marker and live `/health` before every campaign
   dispatch, every worker run (`TimedRunner.run`) and every C6 audit run
   (`_MonitoredAuditRunner.run`), with wrapper-gone liveness raising a
   structured STOP instead of waiting forever.
   (3) A second loss on the same campaign requires a coordinator-signed
   escalation record (`r1_d3c_recovery_escalation/v1`: campaign_id,
   prior_losses, authorized_attempt, note_sha256, signed_by, signed_utc,
   reason, evidence) listed in the binding-pinned prior-attempts receipt
   under `recovery_escalations` [{path, sha256}]; absent/wrong records still
   STOP before dispatch; end-to-end two sealed-STOP + attempt-3 test passes.
   (4) Watchdog binding: client `base_url` port must equal watchdog
   `--port`; watchdog argv must bind `--bind`, `--port`, `--proposer-dir`,
   `--lease`, `--token-file`; TASL-7 paths are remote (never local-checked or
   in `argv_file_pins`) and must match the hash-bound TASL-7 watchdog
   attestation (`d3c_watchdog_attestation/v1`: host, pid, process_identity,
   exact argv, watchdog sha, proposer_dir, lease_path, token_file_path,
   observed_utc; lease matches proposer attestation). `ReleaseGuard` runs
   live `/health` before the first beat and before dispatch (pid,
   proposer_dir, lease_path, released=false, armed/count/silence).
   (5) `max_tokens == 4096` enforced; `ledger_run_ids` mandatory in
   `resolve_campaign_card_to_itself` (never exclusive without ledger IDs).
3. **Review trail (fresh agent each round).** R14
   `review-20261215-02-d3c-production-driver-r14` @
   `a1fd4f736abb43767ab615012b21d33bfef0740d` (doc SHA-256
   `4edd483145a75988e22c9747380b1378bd185149e525c1dafa2488e0aef3f376`)
   **REVISE** on `575d30368` (M1 per-run/audit dispatch gate; M2
   reconciliation root binding). Fixes delivered at `728a846ce`; R15
   `review-20261215-02-d3c-production-driver-r15` @
   `60f0a30a626ab1f6fe75a067e1b874f57d5cb6e1` (doc SHA-256
   `89ea80ba1319d9b35cb00b4692a32cd22a17628281d763d18781b380bc26827b`)
   **REVISE** on `728a846ce` (R15 M2-R1 note ancestor/harness supersession;
   R15 M1-R1 wrapper marker write/clear failure). Fixes delivered at
   `4d9c7a8a1`; R16
   `review-20261215-02-d3c-production-driver-r16` @
   `94dfc05bdc655a94c8daf8a7232999a35d24c088` (doc
   `docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_R16_20261215.md` SHA-256
   `853cbb0f5d59cda09bf875cb4548b0c0d94e2b20747aed4980d1d835693ad346`)
   **ACCEPTED WITH MINORS** on `4d9c7a8a1`; no blocking/major findings.
   Residual non-blocking minors for Coordinator/R6/R7 disposition: (r16-1)
   ancestor/supersession reconciliation positive test stops at the later
   root-declaration error rather than asserting a sealed reconciliation
   with base≠tip, and no wrong-from/malformed/multi-hop test; (r16-2)
   reconciliation skips pin-supersession checking when note and spec
   harness commits are equal and does not verify harness-repo ancestry like
   `effective_harness_commit`; (r16-3) wrapper force-stop run-loop path has
   no integration test, docstring/log wording still reflects old termination
   conditions and `force_stop_reason` is sticky after transient clear
   failure; (r16-4) carried non-blocking R13/R15 minors (symlink/type check
   in reconciliation `allowed_top`; tests for orphan-temp/torn-SHA/
   unexpected-entry/CLI; real `TimedRunner` wiring only inspected; tiny
   pre-`try` signal window; private-token double-hash in `walk` for valid
   runtimes; complete-vector/placeholder/audit strictness and Linux marker
   checks).
4. **Validation.** Focused lane at final tip (Local and R16 reviewer):
   `test_d3c_production.py`, `test_d3c_production_wrapper.py`,
   `test_d3c_proposer_release_watchdog.py` → **77 passed, 0 skipped,
   0 failed** (Local 195.26 s; reviewer 216.66 s; exit 0). Matched full
   `r1/tests` suite (serial, fresh TMPDIR, LightGBM absent,
   `AR_HARNESS_ROOT=51c4a169`, `PYTEST_ADDOPTS=--continue-on-collection-errors`):
   base `3ab5a3be` reused from the same-environment base log (SHA-256
   `395a8bce49ce6fee45921ed2824ba768185d8dfbcf42c465f492f645af13e493`) =
   169 failed / 6036 passed / 178 skipped / 28 errors in 1480.14 s; final
   tip `4d9c7a8a1` = 169 failed / 6113 passed / 178 skipped / 28 errors in
   1921.52 s (0:32:01; log SHA-256
   `5ca95a6736da1ad40f149dd9053887e3e84bd717ed9c63154d6c4cdf129dc9c1`;
   job `bash-605b70039b984c82` completed). Sorted FAILED/ERROR id lists are
   byte-identical (`d140e87faf47d5348342472fa11f920bb3671fd29edab0cc14bbc284c4e2cbe9`,
   197 ids), 0 new / 0 missing (empty files SHA-256 `e3b0c442…`).
5. **Required hashes and binding inputs for R6/R7.**
   `production_driver_commit`
   `4d9c7a8a12dd65f8db559c4b27b0ef72f2e9ef30`, `production_driver_tree`
   `f019264df44ff4f9b3c1edd2d80ca41c915c537e`, `production_driver_sha256`
   `31144979b3e5e02cbc78da730851c5df31888019f71c26d3388f5ac627ff041e`,
   `driver_tests_sha256`
   `f818c7e4afcacc9c6cf9bfe13f75ac790ce13f5d56e8901c82135f9fae6d7822`,
   `wrapper_sha256`
   `7c46e0997d6e76afb09735caa7a6d1b0e1e1eab46909289267d430864418b379`,
   `wrapper_tests_sha256`
   `6d38b8cf93a8724942645a33704d0583bec3921c2d0a752bc807d71e5e33aa3f`,
   `heartbeat_sender_sha256`
   `2a525c21009d3cbcef767ed7fdab7ee5ade1e1f0f7f5c38ea6ae5815670ac862`
   (unchanged from R13), `runner_sha256` `6ca8b0db…`,
   `watchdog_sha256` `9f76088f…`, `watchdog_tests_sha256` `80ce7de1…`
   unchanged, `paper_minimum_map_sha256`
   `e3272a26e5cda345dc90f9d27811f8a1c14963378a442e493a527e0e2656cc0d`
   (85 file pins at this tip; recompute during binding), harness minimum map
   `9caca05d…` unchanged. Writer R7/Compute binding changes: runtime adds
   `watchdog_attestation_path` and `watchdog_attestation_sha256` for the
   TASL-7 attestation (`d3c_watchdog_attestation/v1` keys exact in §2(4));
   watchdog argv must carry `--port` equal to `base_url` port, `--bind`,
   and absolute TASL-7 `--proposer-dir`, `--lease`, `--token-file` whose
   values equal the attestation and must not be in `argv_file_pins`; prior
   attempts receipt may carry optional top-level `recovery_escalations`
   `[{"path","sha256"}]` for a second-loss escalation record (schema
   `r1_d3c_recovery_escalation/v1`; `note_sha256` equals the signed
   note/addendum digest); operator reconciliation CLI is
   `python -m r1.c3.d3c_production --reconcile-root <root> --note <note>
   --note-sha256 <sha> --binding <binding> --binding-sha256 <sha> --launch
   <launch> --launch-sha256 <sha> --operator <name> --evidence <text>`
   and writes sealed `RECONCILIATION.json` (root must equal the signed
   `launch_id_and_fresh_attempt_root`; progress journal `progress/NNN.json`).
   Signal STOP loss type is `confirmed_kill_or_reset`; reconciliation loss
   type is `host_or_kill`.
6. **Next.** Coordinator/Writer rebind the unsigned R7 pre-declaration to
   the commit/tree/SHA-256s above and the new runtime/record interfaces;
   Compute refresh the production runtime, file maps and TASL-7 watchdog
   attestation (bound by hash); fresh integrated Tier-E acceptance of R7 +
   this exact commit; then Gate A on TASL-2/TASL-7 when reachable and clean
   (TASL-2 unreachable; TASL-7 had foreign GPU occupancy at last Compute
   reports), and the separate production signature/launch note. Local is
   idle: no runnable Local card remains after queue re-fetch; no Local job
   is active or submitted.
7. **Decided alone.** Used clean task and review/report checkouts; kept the
   operator reconciliation tool inside the hash-bound production driver
   rather than a new unbound file; used the existing prior-attempts receipt
   for escalation bindings to avoid widening the signed addendum key set;
   made freeze-marker write failure fall back to direct write and then
   force-stop the driver; added non-blocking residual minors to this report;
   no main push, launch, lease, protected read, credential read or retry.

## 15 Dec ~17:15 — argument-validation fix + R12 minors delivered (tip c65d43e0f)

for: coordinator

1. **Task ID `local/20261215-02` continuation delivered.**
   Delivery branch `local-20261215-02-d3c-production-driver` @
   `c65d43e0fd39702f7771df72edfdbd503fcc1e0e` (tree
   `9e3cea9055f46a8357c98fa2136bfb62e53840e8`; parent
   `bd38a5cef6a1986749e33da046dfb56b538a7983`; base main
   `25c9355c9397dbaee27ee41f5073632fd9524faf`; planning revision
   `d24a0159efe51d4ca382e2299a9fb592050d93fa`). Branch pushed fast-forward
   to origin (no force). Diff vs `bd38a5cef` is exactly five files:
   `r1/c3/d3c_production.py`, `r1/tests/test_d3c_production.py`,
   `r1/tests/test_d3c_production_wrapper.py`,
   `tools/d3c_production_wrapper.py`, `tools/d3c_proposer_heartbeat.py`
   (docstring only). `git diff --check` clean; no pinned paper/driver/runtime
   path changed; `r1/c3/d3c_runner.py` remains `6ca8b0db…`,
   `tools/d3c_proposer_release_watchdog.py` remains `9f76088f…`, watchdog
   tests remain `80ce7de1…`; `docs/r1/PLAN.md` unchanged. No launch, lease,
   model call, protected read, credential read, or main push occurred.
2. **Argument validation by declared kind (Writer R6 §8.3 conflict fixed).**
   Runtime now requires `argv_argument_kinds` aligned one-to-one with
   `pinned_argv` roles (`literal`, `file`, `launch_material`, `private_token`,
   `dir`, `url`, `fresh_root`, `pid_placeholder`, `identity_placeholder`,
   `digest_placeholder`) and rejects undeclared flags or kind/flag
   mismatches. `walk_production_paths` validates every token: `file` → absolute
   existing file with matching `argv_file_pins` digest; `dir` → absolute
   existing directory; `url` → parsed http(s) URL without credentials/query,
   matching the declared watchdog endpoint for wrapper/heartbeat or a declared
   service endpoint; `fresh_root` → absolute, absent (including no symlink),
   parent existing, matching the signed fresh-attempt declaration and launch
   `out_root`; `private_token` → absolute regular mode-0600 file, never read
   or hashed (and refused if present in `argv_file_pins`); `launch_material` →
   note/binding/launch/runtime paths matched to externally supplied context
   and verified against their bound digests, never self-pinned (no circular
   digest); PID/identity/digest placeholders exact. Full production argument
   vectors are now exercised end-to-end by the full 144-campaign synthetic
   loop and by a static full-argument rehearsal with substitutions for bad
   URL, existing fresh root, missing parent, missing directory, wrong token
   mode, hashed token path, wrong file pin, wrong launch-material digest and
   swapped digest placeholder; all complete arguments pass and each
   substitution STOPs.
3. **R12 minors fixed.** Non-audit-monitored prior attempts are refused on
   recovery and `audit_monitoring` must be true; `validate_audit_co_tenancy`
   now requires `run_card_to_itself`, concrete `audit_seed` on every record
   and cross-checks start/end observations against raw foreign samples;
   `inspect_stop_audit_slice` fails closed on monitor errors, malformed raw
   samples/flags/observations and missing seeds; `_MonitoredAuditRunner`
   requires campaign sharing state; wrapper release proof requires a JSON
   object with `status=RELEASED`, `lease_lock_free is True`,
   `remaining_pids == []` and `errors == []`; recovery summary and STOP
   payloads carry cumulative top-level worker `co_tenancy`; the manual
   recovery gate refuses a second loss on the same unit; non-executed
   proposal monitor errors still STOP; heartbeat docstring updated.
4. **Tests.** Focused lane at final tip (Local and independent R13 reviewer):
   `test_d3c_production.py`, `test_d3c_production_wrapper.py`,
   `test_d3c_proposer_release_watchdog.py`, `test_d3c_audit.py`,
   `test_d3c_final_fixture_receipt.py` → **75 passed, 0 skipped, 0 failed**
   (Local 165.96 s; reviewer 174.81 s; log SHA-256
   `526af2ebdffebe1adc58498aa74570136da170c41a79d99e5eca6e3f6415ad78`).
   Matched full `r1/tests` suite (serial, fresh TMPDIR, LightGBM absent,
   `AR_HARNESS_ROOT=51c4a169`, `PYTEST_ADDOPTS=--continue-on-collection-errors`):
   base `3ab5a3be` reused from the same-environment base log (SHA-256
   `395a8bce49ce6fee45921ed2824ba768185d8dfbcf42c465f492f645af13e493`) =
   169 failed / 6036 passed / 178 skipped / 28 errors in 1480.14 s;
   final tip `c65d43e0f` = 169 failed / 6097 passed / 178 skipped / 28 errors
   in 1682.11 s (log SHA-256
   `1f506d0a193913c21f60f46dff00362601394acb51c76efc31acb54a5b08b3cd`;
   job `bash-d6a64276836e4429` completed). Sorted FAILED/ERROR id lists are
   byte-identical (`d140e87faf47d5348342472fa11f920bb3671fd29edab0cc14bbc284c4e2cbe9`,
   197 ids); new and missing id files are empty (SHA-256 `e3b0c442…`).
5. **Independent review.** R13
   `review-20261215-02-d3c-production-driver-r13` @
   `ab7d3c677e59858cd915d87aaf8c4561bfa01f8e` (doc
   `docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_R13_20261215.md` SHA-256
   `6bcd7195b523ec42518a467a3c9f7d69e2cd150c3118e2655d48d94dbfe90237`)
   **ACCEPTED WITH MINORS** on `c65d43e0f`; no blocking/major findings.
   Residual non-blocking minors for Coordinator/R6 disposition: (m1) required
   per-role production flag sets and extra bare positional tokens are not
   rejected, so shortened two-file vectors are still accepted by validation
   although the full rehearsal and 144-campaign loop now cover the complete
   production vectors; (m2) on malformed input a `private_token` path listed
   illegally in `argv_file_pins` is hashed once before rejection (valid
   runtimes hash no token path); (m3) pid/identity placeholders can be
   swapped between flags and relative `launch_material` paths resolving from
   cwd are accepted; (m4) audit record `errors` must be a list and STOP-slice
   `run_id` presence/uniqueness are not checked.
6. **Required hashes for R6/launch rebind (Writer owns text).**
   `production_driver_commit` `c65d43e0fd39702f7771df72edfdbd503fcc1e0e`,
   `production_driver_tree` `9e3cea9055f46a8357c98fa2136bfb62e53840e8`,
   `production_driver_sha256`
   `e5df28b2693533256e3336501411a6b5f133a4dc6aaf81ea4ecb1c479f573b3b`,
   `driver_tests_sha256`
   `2b7525eda04f9b3a5ada8169fad3caf23dc4ea4ec37640d9b77b5b06ef201705`,
   `wrapper_sha256`
   `560270c300209e809497c47fe60f142ce49ca9c6506edd2d53df023f095b37e7`,
   `wrapper_tests_sha256`
   `4bc62eff32d7a7de65647f4f5af2b5b93d74e863799ea26d73e8c40caee3351e`,
   `heartbeat_sender_sha256`
   `b9c950f11292be8a56d94a981a23d2097bf3fe03f445ee4294dd5bcaffb99876`
   (rebind from `d6efa291…`; docstring-only change),
   `paper_minimum_map_sha256`
   `7432134221b9d662e80af3409cb6d3008357140b5c3bb77c45835c1d7426ba45`
   (85 file pins at this tip; recompute during binding), `runner_sha256`
   `6ca8b0db…`, watchdog `9f76088f…`, watchdog tests `80ce7de1…` unchanged,
   harness minimum map unchanged `9caca05d…`. Compute should refresh the
   runtime argument-kind table (`argv_argument_kinds`) and full argument
   templates when it builds the production runtime.
7. **Decided alone.** Kept the existing task branch without force/rebase;
   added the new `argv_argument_kinds` runtime key and placeholder template
   contract; used a separate clean worktree for the deliverable and a fresh
   independent reviewer worktree; preserved the assigned dirty worktree and
   staged changes untouched; no main push, launch, lease, protected read,
   credential read or retry.

## 15 Dec ~15:50 — integrated Tier-E REVISE + Writer R6 audit-sharing delivery

1. **Task ID `local/20261215-02` continuation delivered.**
   Delivery branch `local-20261215-02-d3c-production-driver` @
   `bd38a5cef6a1986749e33da046dfb56b538a7983` (tree
   `02843d9d136d768bf6261ea47d0ab2b9d65e255c`; parent chain `7be7d860b`,
   `3a8a6e36b`, earlier delivery `1e7ea0d32`; base main
   `25c9355c9397dbaee27ee41f5073632fd9524faf`, planning revision
   `d24a0159efe51d4ca382e2299a9fb592050d93fa` is an ancestor of main and the
   ICML plans/COMPUTE/local SOUL/runbooks are byte-identical to main;
   `canon/README.md` read from main). Branch pushed to origin (no force).
   Diff vs `1e7ea0d32` touches only seven files: `r1/c3/d3c_production.py`,
   `r1/tests/test_d3c_production.py`, `r1/tests/test_d3c_production_wrapper.py`,
   `r1/tests/test_d3c_proposer_release_watchdog.py`,
   `tools/d3c_production_wrapper.py`, `tools/d3c_proposer_heartbeat.py`,
   `tools/d3c_proposer_release_watchdog.py`; `r1/c3/d3c_runner.py` remains
   `6ca8b0db…`. No pinned paper file, launch, lease, model call, protected
   read, credential or main push occurred.
2. **Recovery run (coordinator ruling + R6 §8.4).** New attempt imports
   verified completed campaigns from prior attempt(s) as immutable inputs
   (campaign+audit seals, provenance, pins, identity, admissions, analysis
   rows and monitored audit co-tenancy), reruns only the interrupted campaign
   plus its audits from scratch in a fresh path and continues the roster,
   sealing exactly one completion per campaign in a 144-row analysis input.
   It refuses ineligible prior STOPs, duplicate/reopened campaigns, and
   tampered completed campaign/audit/STOP bytes; planner unit is
   `interrupted_campaign_and_audits`. Tests cover loss in campaign k (k only
   rerun, earlier campaigns/root byte-identical), tampered campaign/audit STOP
   and shared-audit recovery preserving the false flag and all 20 audit
   records.
3. **Sharing fails closed.** `resolve_campaign_card_to_itself` reconciles
   monitor run ids and counts against the sealed campaign ledger and factory
   `worker_intervals`, requires `runs_seen == ledger` count, recomputes foreign
   presence from raw samples, rejects missing/duplicate/contradictory records
   (including `co_tenancy_rows=None` and all four Writer probes), and never
   exports exclusive on bad input. `apply_production_resource_classification`
   uses raw-sample foreign presence; STOP `failed_unit` passes ledger/worker
   ids and fails closed on unreadable ledger; non-executed harness calls
   (`executed=False`) stay out of monitor/worker/`runs_seen` reconciliation.
4. **Audit co-tenancy (R6 §8.2 + Writer R6/R11 audit-sharing handoffs).**
   `_MonitoredAuditRunner` monitors every physical C6 audit run (including
   ten reused start=final runs, twenty for distinct trees), records
   start/intermediate/end observations/raw samples/errors, carries the
   campaign `card_to_itself` flag from search through the last audit (reset
   only at a new campaign attempt), and updates the flag after any audit
   sighting. Audit timeout/OOM on a shared card after an earlier search or
   audit sighting is classified `shared_card_resource_loss` infrastructure
   loss even when the foreign process has left; exclusive audit failure stays
   an evidence STOP. `validate_audit_co_tenancy` reconciles audit records
   against the C6 execution record (10/20 physical runs, unique ids, raw
   samples, run/cumulative flags, no mid-campaign reset, seeds when reported);
   summary/STOP carry `audit_monitoring` and `audit_co_tenancy`, and recovery
   preserves/revalidates monitored audit records. Five Writer cases,
   worker-sighting→audit-timeout, reused audits, missing/contradictory rows and
   audit-sharing recovery are tested.
5. **Integration.** One commit contains driver + watchdog/sender +
   production wrapper. The wrapper preserves the driver exit code, requests
   authenticated `/release` on exit/INT/TERM/HUP, observes first heartbeat
   failure independently of the sender's three-failure exit, freezes dispatch
   and alerts on heartbeat failure/watchdog death, injects the mode-0600 token
   without logging it, checks PID-reuse-resistant identity tokens for wrapper
   and driver (sender checks them before every beat; wrapper fails closed when
   identity is unavailable), and handles wrapper SIGKILL → sender stop →
   watchdog `heartbeat_timeout` release within 60 s, driver SIGKILL/loss,
   failed release and stalled clients. Focused watchdog lane now runs the real
   `test_d3c_production_wrapper.py` and `test_d3c_proposer_release_watchdog.py`.
6. **Validation.** Focused lane on the final tip (R12 independent run):
   `r1/tests/test_d3c_production.py`, `test_d3c_production_wrapper.py`,
   `test_d3c_proposer_release_watchdog.py`, `test_d3c_audit.py`,
   `test_d3c_final_fixture_receipt.py` → **71 passed, 0 skipped, 0 failed in
   182.12 s**. Matched full `r1/tests` suite (serial, fresh TMPDIR, LightGBM
   absent, `AR_HARNESS_ROOT=51c4a169`, `PYTEST_ADDOPTS=--continue-on-collection-errors`):
   base `3ab5a3be` = 169 failed / 6036 passed / 178 skipped / 28 errors in
   1480.14 s (log SHA-256
   `395a8bce49ce6fee45921ed2824ba768185d8dfbcf42c465f492f645af13e493`;
   identical tests to `25c9355c`, which differs only in PLAN.md);
   final tip `bd38a5cef` = 169 failed / 6093 passed / 178 skipped / 28 errors
   in 1565.35 s (log SHA-256
   `9f45f42e954850210d9b5f889873977ecfa854baa5e06a681fd5ada596188435`);
   sorted FAILED/ERROR id lists are byte-identical
   (`945e252e9ae026d3e4ce03245b4a3fac94bf2ca39fa1b809837f0829dd184308`, 197
   ids), 0 new and 0 missing (both comparison files SHA-256 e3b0c442…).
7. **Independent review trail.** R10
   `review-20261215-02-d3c-production-driver-r10` @
   `d4f99a266ddc0a048cb4d11d382214fc10705223` (doc SHA-256
   `9e97c84d470284b57984f9644243adca2ba0d3a3f7755a8537b3a35f6d8ad4e4`)
   **REVISE** on `3a8a6e36b` (B1/M1/M2/m1–m5); all blocking/major findings
   fixed. R11 `review-20261215-02-d3c-production-driver-r11` @
   `4a9557fe48558258c16cc1e149360bd2d9eca7ae` (doc SHA-256
   `d0f7092bfa8ef188428df91cebbff55ab1d29d85b54c7990da069d269d076fdc`)
   **ACCEPTED WITH MINORS** on `7be7d860b`. R12
   `review-20261215-02-d3c-production-driver-r12` @
   `6c47432bb9b6eae094266e9b581b5c0a1bea2998` (doc SHA-256
   `a3236f041531ec765e9e43b9b84be287798021dd47ba89b588aeec9a644bb475`)
   **ACCEPTED WITH MINORS** on final tip `bd38a5cef`; focused 71 passed.
   Residual non-blocking minors for R6/coordinator: prior terminal
   `audit_monitoring` missing defaults unmonitored; all-None audit seeds /
   optional run flag / observation cross-checks; STOP handler audit
   monitor-error/card flags; `_MonitoredAuditRunner` direct helper defaults
   exclusive without campaign state; wrapper `RELEASED` proof still accepts
   missing optional fields (R11 m1); recovery top-level worker `co_tenancy`
   current-attempt only; manual prior-loss gate; remaining test gaps. No
   blocking/major finding remains.
8. **Required hashes / next actions.** Final integration fields for R6/launch
   binding (Writer R6 owns the text): `production_driver_commit`
   `bd38a5cef6a1986749e33da046dfb56b538a7983`, `production_driver_tree`
   `02843d9d136d768bf6261ea47d0ab2b9d65e255c`, `production_driver_sha256`
   `5facdc1f4a5c2957875fe25349d2b2f3d8467cb8e8c4fa39d577a493a430c961`,
   `runner_sha256`
   `6ca8b0db2b70256d7dda8c25c0b30e5b333c30313ed8180862ce39622532110d`;
   `heartbeat_sender_sha256` must be rebound from `a0192dc4…` to
   `d6efa291844eff864b691b9768d5686eef4e6df016611b42044220f143d04c91`
   (identity flags on every beat; sender argv must include
   `--wrapper-identity`/`--driver-identity`); `watchdog_tests_sha256` rebound
   from `ce4c2fc7…` to
   `80ce7de15102e56cf00420f64dcbd76fb5bdffd92a03a99843cb142be8978a33`
   (Darwin-only test shim; Linux keeps both marker checks); watchdog stays
   exact `9f76088f9613c79dc5d02e80ef4b4049f66239b20e3616c08025f30401b38f05`;
   wrapper `6c63600b934c335df9a2f85cdfd5b4d129f64660065b74ecc374abde22a8ba9c`;
   wrapper tests `a17dcf8ea1e5ec8279ebc1b58e9a87ebed85f6aee6036b1423a2b41d12046873`;
   driver tests `39180beab44a69765fbaecb8d137330fd6c19220913cad55ffeec63242556cbc`.
   Coordinator: integrated Tier-E of R6 + driver/watchdog/wrapper at
   `bd38a5cef`, resolve or accept residual minors, then Gate A on TASL-2 and
   TASL-7 when reachable (Compute `08f4c87d8`: TASL-2 unreachable, TASL-7
   foreign occupancy), signature and separate launch note. No runnable Local
   card remains at latest coordinator `6336c4d48`: `tasks/local/` newest is
   `20261215-02`, and Writer's `for: local` reports
   `20261215-01-r6-audit-sharing.md` / `20261215-01-r11-audit-check.md` are
   addressed by this delivery. Local jobs: none active; old killed suite job
   `bash-d49eed…` no active job; final suite job finished.
9. **Decided alone.** Continued on the same task branch without force/rebase;
   used separate clean review checkouts; added a Darwin-only test shim in the
   watchdog test and an optional sender identity-token CLI (accepted by R11
   as required for R5 §8.3.2) while keeping the watchdog tool hash exact;
   classified shared-card audit timeout/OOM using cumulative campaign sharing;
   kept all tests synthetic; preserved assigned dirty worktree and staged
   files untouched; no main push, launch, lease, protected read or retry.

## Earlier delivery (tip 1e7ea0d32)

1. **Task ID `local/20261215-02` delivered (both Writer follow-ups complete).**
   Base `origin/main` `3ab5a3be680971647a19a05becb8754b35161139` (latest
   research main `25c9355c9397dbaee27ee41f5073632fd9524faf` adds only the
   PLAN §10 author-ruling row). Delivery branch
   `local-20261215-02-d3c-production-driver` @
   `1e7ea0d327cdccd4b3f71ec03997393aba5f33a1` (parent `39099775b`, which
   followed `512a10b7a`; R6-N1 accepted at R7) changes only
   `r1/c3/d3c_production.py` (SHA-256
   `25a4eab1a772e188c366aaef56ff672f03c9bbc0e971f139703161109ffe3c24`),
   `r1/c3/d3c_runner.py` unchanged from R7 (SHA-256
   `6ca8b0db2b70256d7dda8c25c0b30e5b333c30313ed8180862ce39622532110d`),
   and `r1/tests/test_d3c_production.py` (SHA-256
   `fd051712cd8c0ef91be8500c7b07671b36ad2f40f3dfaf4b0aefb7539757265d`).
   Full branch diff vs base touches only those three files; no pinned file
   changed, no commit hard-coded, no production launch, lease, model call,
   protected read or main push occurred.
2. **Writer fail-open edge 1 fixed — canonical campaign key everywhere.**
   `canonical_campaign_key(value)` maps both the production id
   (`d3c:A0:mlab_cifar10__s71001`) and the legacy exception-handler spelling
   (`A0:mlab_cifar10:71001`) to the single canonical key, and rejects
   whitespace/invalid/unrecognised identifiers. `plan_recovery` canonicalises
   `completed_campaigns`, `affected_unit` and `rerun_campaigns`; any recovery
   naming a completed campaign under either spelling STOPs, as does an invalid
   identifier. The handler passes canonical `current_unit["campaign_id"]`
   (`R.campaign_id`) and STOP `failed_unit` carries that canonical id; `done`
   /analysis ledger rows use the same key.
3. **Writer fail-open edge 2 fixed — sharing flag fails closed.**
   `resolve_campaign_card_to_itself` rejects missing/malformed `campaign_flags`,
   entries, `card_to_itself`/`campaign_card_to_itself`/`foreign_seen` fields and
   sharing records; a missing flag, non-boolean flag, missing/contradictory
   monitor evidence, duplicate/empty monitor run ids, `runs_seen` gap or
   `foreign_seen` conflict returns `(False, reason)` — never an exclusive row.
   Analysis/admission rows carry the conservative false plus a
   `card_to_itself_reason` and STOP when invalid; STOP-path `failed_unit` uses
   the same resolver with conservative false + reason for an incomplete record.
   `apply_production_resource_classification` requires explicit boolean
   campaign state and boolean `foreign_seen` (missing/malformed STOP). The
   completed-campaign loop now clears the previous target/monitor slice
   (R8-N2).
4. **Writer follow-up on the planner.** `production_loss_plan` and
   `plan_recovery` require literal `True` for all six reconciliation proof
   fields; strings such as `"false"` or integers are refused (STOP).
5. **Validation.** Focused lane:
   `AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness PYTHONPATH=<harness>/src /Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python -m pytest -q -p no:cacheprovider -rs r1/tests/test_d3c_production.py`
   → **28 passed in 67.91 s, 0 skipped** (reviewer R9: 28 passed in 74.25 s,
   0 skipped). Tests cover canonical/legacy spellings in planner and rerun,
   malformed/whitespace ids, all four injected factory-flag cases with a
   shared co-tenancy row, Writer's four monitor-evidence cases (consistent,
   missing row despite one run, contradictory/malformed
   `campaign_card_to_itself`), missing/malformed resolver inputs and strict
   classification state.
   Matched full `r1/tests` suite (serial, fresh TMPDIR, LightGBM absent,
   `AR_HARNESS_ROOT=51c4a169`, `PYTEST_ADDOPTS=--continue-on-collection-errors`):
   base `3ab5a3be` = 169 failed / 6036 passed / 178 skipped / 28 errors in
   1480.14 s (log SHA-256
   `395a8bce49ce6fee45921ed2824ba768185d8dfbcf42c465f492f645af13e493`);
   final tip `1e7ea0d32` = 169 failed / 6064 passed / 178 skipped / 28 errors in
   1572.88 s (0:26:12; log SHA-256
   `646f2f7fe0b9d57f3a5dda1443c22ce76f339149033d008511ee0411bd3b56a1`);
   sorted FAILED/ERROR id lists are byte-identical (SHA-256
   `945e252e9ae026d3e4ce03245b4a3fac94bf2ca39fa1b809837f0829dd184308`, 197
   ids), 0 new and 0 missing (comparison files SHA-256
   `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`).
6. **Independent review trail (fresh agent per round).** R8 at intermediate tip
   `39099775b`: `review-20261215-02-d3c-production-driver-r8` @
   `110762ff5ab1a518ace7deccda354d0c4ca0b933` **ACCEPTED WITH MINORS**
   (review doc SHA-256
   `e39bcf4a64fb49e8cb4dff23943f42dafe694884387d2c67e325a9d8e13ff107`).
   R9 at final tip `1e7ea0d32`: `review-20261215-02-d3c-production-driver-r9`
   @ `65935d83b9e2c425420813258d86f497d9a0800a` **ACCEPTED WITH MINORS**
   (review doc SHA-256
   `3ec6b332a2e7ad38353505ed5c35e0775c8eee5597d3374c5a65b2602ec4ddad`).
   All Writer findings fixed; probes confirm no exclusive export for any bad
   sharing input, no completed-campaign recovery under either spelling, and
   literal-true proof enforcement. Nonblocking minors: stale cosmetic test
   docstring/test name (carried R7-N1); optional earlier rejection of a
   synthetic `card_to_itself=true`/`foreign_seen=true` classification state
   (final resolver still fails closed); false-flag missing-row gaps remain
   conservative false without a reason; pre-existing EOF blank lines.
7. **Required hashes / next actions.** Coordinator: fresh Tier-E review of
   unsigned R5 plus the integrated driver, watchdog and R9 review; resolve
   the production focused-evidence/matched-suite schema change; keep
   production signature/launch note separate (no commit here is launch
   authority). No Local job is active or submitted. Running elsewhere:
   Compute has no runnable card and TASL-2 remained unreachable at the last
   reports; Writer R5 awaits the above. **Next round should check** the
   coordinator queue for a new Local card, TASL-2/TASL-7 host status reported
   by Compute, and the author's R5 rulings/tier-E disposition. Blocked for
   Local: nothing runnable in `tasks/local/` beyond this card (newest is
   `local/20261215-02`).
8. **Decided alone.** Used the existing clean task worktree on the same task
   branch (no force push, no rebase); normalised known canonical/legacy
   campaign-id spellings and rejected unrecognised ids fail-closed; made
   completed-campaign sharing validation STOP on invalid records while
   recording a conservative `card_to_itself=false` with reason on an
   incomplete STOP record; required monitor rows to reconcile with
   `runs_seen` and unique run ids; cleared previous target/monitor slice after
   each completed campaign; kept all test changes synthetic. Only this round's
   clean pushed worktrees are retired after delivery; the assigned worktree
   and its existing edits/untracked files were preserved untouched.
