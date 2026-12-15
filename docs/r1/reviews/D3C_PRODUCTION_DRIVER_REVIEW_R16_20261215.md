# Independent review round 16 — D.3c production driver (`local/20261215-02`)

- **Target branch:** `local-20261215-02-d3c-production-driver`
- **Target tip:** `4d9c7a8a12dd65f8db559c4b27b0ef72f2e9ef30`
- **Target tree:** `f019264df44ff4f9b3c1edd2d80ca41c915c537e` (verified)
- **Parent:** `728a846ceb6a3e340e8eea084d545ce41b60903d` (round R15 target; tree `a312a0fb4075b511f3422514c0ebeb7430d982bc`)
- **Base main:** `25c9355c9397dbaee27ee41f5073632fd9524faf` (code base `3ab5a3be`)
- **Review branch/worktree:** `review-20261215-02-d3c-production-driver-r16` at
  `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/review-20261215-02-d3c-production-driver-r16`
  (started at `4d9c7a8a1`; this review adds only this document)
- **Review date:** 2026-12-15
- **Verdict:** **ACCEPTED WITH MINORS**
- **Reviewed inputs:** R15 review `D3C_PRODUCTION_DRIVER_REVIEW_R15_20261215.md` (`60f0a30a`);
  writer/20261215-01 R7 report `reports/20261215-01-r7-recovery.md` (item 2);
  coordinator card `tasks/local/20261215-02-d3c-production-driver.md` (15 Dec ~17:25 items 1–5);
  full delta `728a846ce..4d9c7a8a1`. **No production code was edited; no launch, lease, host,
  credential or protected path was touched.**

## Scope check

`git diff 728a846ce..4d9c7a8a1 --name-status` shows exactly the four permitted files:

- `r1/c3/d3c_production.py` (+18/−4)
- `r1/tests/test_d3c_production.py` (+44)
- `tools/d3c_production_wrapper.py` (+37/−7)
- `r1/tests/test_d3c_production_wrapper.py` (+44)

`git diff --check` is clean. No 40/64-hex commit or digest literal was added by the diff
(`git diff | grep '^+'` over hex literals: none). The pinned/smoke/audit/runner/watchdog/sender
files are byte-identical to `728a846ce`:
`r1/c3/d3c_runner.py` (`6ca8b0db…`), `r1/c3/d3c_smoke.py` (`5fdb5744…`),
`r1/c3/d3c_audit.py` (`dc7493f2…`), `tools/d3c_proposer_heartbeat.py` (`2a525c21…`),
`tools/d3c_proposer_release_watchdog.py` (`9f76088f…`) and
`r1/tests/test_d3c_proposer_release_watchdog.py` (`80ce7de1…`).

## Files and SHA-256 at the target tip

| File | SHA-256 |
|---|---|
| `r1/c3/d3c_production.py` | `31144979b3e5e02cbc78da730851c5df31888019f71c26d3388f5ac627ff041e` |
| `r1/tests/test_d3c_production.py` | `f818c7e4afcacc9c6cf9bfe13f75ac790ce13f5d56e8901c82135f9fae6d7822` |
| `tools/d3c_production_wrapper.py` | `7c46e0997d6e76afb09735caa7a6d1b0e1e1eab46909289267d430864418b379` |
| `r1/tests/test_d3c_production_wrapper.py` | `6d38b8cf93a8724942645a33704d0583bec3921c2d0a752bc807d71e5e33aa3f` |
| `r1/c3/d3c_runner.py` (unchanged) | `6ca8b0db2b70256d7dda8c25c0b30e5b333c30313ed8180862ce39622532110d` |
| `r1/c3/d3c_smoke.py` (unchanged) | `5fdb57445fe7dd15359174c0fe89b590a1e432aa27b6c9be334a5ace14082df5` |
| `r1/c3/d3c_audit.py` (unchanged) | `dc7493f26c53187a95248d14e0afed90bf1f7004bfd86f18481498c5c479825e` |
| `tools/d3c_proposer_heartbeat.py` (unchanged) | `2a525c21009d3cbcef767ed7fdab7ee5ade1e1f0f7f5c38ea6ae5815670ac862` |
| `tools/d3c_proposer_release_watchdog.py` (unchanged) | `9f76088f9613c79dc5d02e80ef4b4049f66239b20e3616c08025f30401b38f05` |
| `r1/tests/test_d3c_proposer_release_watchdog.py` (unchanged) | `80ce7de15102e56cf00420f64dcbd76fb5bdffd92a03a99843cb142be8978a33` |

## Focused test lane

Ran exactly the specified command in the clean review worktree:

```
AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness \
PYTHONPATH=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness/src \
/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python -m pytest -q \
-p no:cacheprovider -rs r1/tests/test_d3c_production.py \
r1/tests/test_d3c_production_wrapper.py r1/tests/test_d3c_proposer_release_watchdog.py
```

→ **77 passed, 0 skipped, 0 failed in 216.66 s (exit 0)**. The matched full `r1/tests` suite,
host Gate A and TASL-7 live checks were **not** run by this review.

Independent read-only probes (temp directories, target code unmodified) confirmed:

- `reconcile_attempt_root` accepts an ancestor note (`HEAD~1`) on a declared empty attempt root
  and writes/seals `RECONCILIATION.json` + `SHA256SUMS` (record `paper_commit` = spec tip);
  one-hop and two-hop `harness_commit` supersession chains are accepted; a chain whose
  `from_sha256` differs from the note harness and a non-ancestor note commit are rejected with
  the new `ProductionStop` messages.
- On wrapper marker write failure (marker path forced unwritable), `_activate_freeze` logs
  `freeze_marker_replace_failed` then `freeze_marker_write_failed`, sets
  `force_stop_reason="freeze_marker_write_failed"`, the run loop terminates the driver with
  SIGTERM (fake driver observed `sig:15`) in ~0.17 s, no `RESUME` is logged, and the wrapper
  exits after release fails. The existing driver test
  `test_production_signal_handlers_seal_structured_stop` covers SIGTERM → structured STOP.

## Verification table

| Requirement | Result | Evidence / notes |
|---|---|---|
| M2-R1: reconciliation accepts ancestor note and valid harness supersession; rejects non-ancestor / wrong harness without chain | **PASS** | `reconcile_attempt_root` (`:2371-2386`) now calls `S._git_ancestor(note paper_commit, spec.paper_commit)` and, when the note harness differs, validates `S._pin_supersessions`/`S._check_pin_supersessions` plus chain endpoints from note harness to spec harness. Probed positive ancestor acceptance and one-/two-hop chain acceptance with sealed records; non-ancestor and wrong-from/no-chain rejected. Test `test_d3c_production.py:4059` covers ancestor pass, non-ancestor reject, chain pass and no-chain reject, though its positive calls stop at the later root-declaration error rather than asserting full acceptance (minor m1). |
| M1-R1: wrapper marker write failure falls back to direct write; total write failure / no marker path sets `force_stop_reason` and terminates driver; clear failure sets `force_stop_reason` and stops driver | **PASS** | `tools/d3c_production_wrapper.py:171-240`: atomic replace failure logs `freeze_marker_replace_failed` and falls back to direct `open("w")` + flush + fsync (`freeze_marker_fallback_written`); failure of both, or `marker is None` (`freeze_marker_unavailable`), sets `force_stop_reason="freeze_marker_write_failed"`. Clear failure leaves `freeze_active=True` and sets `force_stop_reason="freeze_marker_clear_failed"`. Run loop (`:409-415`) converts either force-stop reason into SIGTERM to the driver and exits through release. Test `test_d3c_production_wrapper.py:578` covers replace fallback marker payload, clear failure flag/marker retention, and the no-marker path (`force_stop_reason`). Termination in the run loop is probe-verified but not asserted by the new unit test (minor m3). |
| Additive dispatch gate M1 remains closed | **PASS** | Delta does not touch the gate or callers: `_DispatchGate` (`:343`), campaign loop (`:4763`, `:4867`), `TimedRunner.run` (`:3801`), `_MonitoredAuditRunner.run` (`:4188`), pre-audit (`:4867`); `test_d3c_production.py` mid-campaign and audit-run gate tests remain in the passing 77-test lane. |
| Scope / no hard-coded commits / pinned files / diff check | **PASS** | Exactly the four permitted files changed; `diff --check` clean; no commit/digest literal added; runner/smoke/audit/watchdog/sender files unchanged by blob id. |

## Findings

### Blocking findings

None.

### Major findings

None. R15 M2-R1 and M1-R1 are closed.

### Minor findings (non-blocking)

**m1 — Reconciliation positive tests stop short of actual acceptance.**
`test_production_r7_reconciliation_accepts_ancestor_note_and_harness_supersession`
(`test_d3c_production.py:4059-4101`) calls `reconcile_attempt_root` with an `unrelated` root and
expects the later `"fresh-attempt-root declaration"` error for both the ancestor note and the
supersession chain. That proves the new commit/harness checks do not reject those inputs, but no
focused test asserts a successful sealed reconciliation with a base≠tip note or a supersession
chain (my probe did). The existing full killed-root reconciliation test could be extended to
mutate its note to the matched-suite base and/or add a harness chain, and negative cases for
wrong-from, malformed/gapped chain and multi-hop could be added.

**m2 — Harness-chain validation is skipped when note and spec harness commits are equal; no
harness-checkout ancestry verification.**
In `reconcile_attempt_root` (`:2377`), `_pin_supersessions`/`_check_pin_supersessions` run only
inside `if note.get("harness_commit") != spec.harness_commit`. A probe with
`note.harness_commit == spec.harness_commit` plus a binding `pin_supersessions.harness_commit`
chain whose `from_sha256` is a different commit was accepted by reconciliation, while
`validate_production_launch` would reject it (`effective_harness_commit` requires
`chain[0].from_sha256 == note.harness_commit`; `_check_pin_supersessions` runs unconditionally).
Reconciliation also does not check `merge-base --is-ancestor` for each harness chain link in the
harness checkout as `effective_harness_commit` does. Non-blocking because the binding is the
signed launch binding and this is an offline recovery tool, but mirroring the unconditional
chain check (and, if desired, ancestry once a harness root is available) would remove the
asymmetry.

**m3 — Wrapper force-stop run-loop path lacks an integration test; docstring/log wording.**
`test_wrapper_freeze_marker_replace_fallback_and_clear_failure` asserts the
`force_stop_reason` flags and marker behavior but never runs the wrapper loop to prove the
driver receives SIGTERM and is not left running for the marker-write-failure, no-marker or
clear-failure cases; my temp probe verified the write-failure run loop does terminate the
driver. The module docstring still says only sender exit or changed identity terminates the
driver, and `_activate_freeze` still logs `freeze_new_dispatch` even when no marker could be
written (the subsequent loop force-stops the driver). Also `force_stop_reason` is sticky even
if a later `_clear_freeze` succeeds (conservative fail-safe, but worth documenting).

**m4 — Carried R15 minors remain unchanged (outside this delta).**
R15 m1 (`allowed_top` skips symlinked allowed entries; `T.seal` follows a symlinked
`SHA256SUMS`), m2 (orphan progress temp / torn `SHA256SUMS` / `allowed_top` rejection branches
untested; partial terminal fails closed with no operator path), m3 (dispatch-time `/health`
failure and real `TimedRunner.run`/audit runner wiring only unit-tested), m4 (tiny pre-`try`
signal window `:4609-4635`) and m5 (carried R13/R6 §8.3 token/placeholder/audit strictness and
redundant argv pin hashing) are unchanged by this delta and remain non-blocking.

## Disposition

- **M2-R1 (reconciliation ancestor note + harness supersession semantics):** **closed** —
  implementation and probes accept ancestor paper commits and valid harness supersession chains,
  reject non-ancestors and wrong harness commits without a chain; focused tests added (m1).
- **M1-R1 (wrapper marker write/clear failures):** **closed** — replace fallback, total
  write-failure/no-marker force-stop, and clear-failure force-stop implemented; run-loop
  termination probed; driver SIGTERM structured STOP covered by existing test (m3).
- **M1 additive dispatch gate:** remains **closed**; unchanged and covered by the passing lane.
- Scope: exactly the four permitted files; diff clean; unchanged pinned files byte-identical.
- Focused lane: **77 passed, 0 skipped, 0 failed** in 216.66 s (exit 0).

**Verdict: `ACCEPTED WITH MINORS`** — both R15 blocking/major findings are closed on
inspection, targeted tests and independent probes; only the non-blocking minors m1–m4 remain.
