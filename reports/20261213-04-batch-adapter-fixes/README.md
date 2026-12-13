# Compute 20261213-04 — batch adapter tier-E B1–B6 fixes

**Task ID.** `compute/20261213-04` — fix tier-E blockers B1–B6, base `compute/20261213-02` `21a47d9e57a950e120a118b487a4549dbbe65db3`.
**Delivery branch.** `compute-20261213-04-batch-adapter-fixes`, tip `95722c4fc9ddcdf4b76463e9503f3bba04db3375` (not merged to main; production use is still not authorized).
**Report branch.** `coord/compute`, this file.

## Result (five lines)

- **B1–B6 are implemented with regression tests derived from the tier-E probes.** 122 batch tests pass at the final tip (`evidence/batch-tests-122.txt`).
- **The first independent review said CHANGES REQUIRED** on B1's gap semantics, B4's tmux fence and a B5 basename false positive; all three were fixed. The fresh delta reviewer then returned **ACCEPTED WITH CONDITIONS** at `bb4d6e539`; its three test-hardening conditions are closed and the final review is **ACCEPTED** at `95722c4fc` (`evidence/REVIEW-delta-final.md`). The initial findings are preserved in `evidence/REVIEW-initial.md`.
- **No production stage is enabled and nothing was submitted.** This round wrote no scheduler intent, started no tmux/HTCondor job, took no lease and read no sealed, test, label or score content.
- **The matched full suite is complete: 0 new and 0 missing failure/error IDs.** Base `21a47d9e` (ended `06:19:24Z`, rc=1) and tip `95722c4fc` (ended `06:49:54Z`, rc=1) each show 89 failed + 25 errors, the same 114 unique node IDs; the tip run has 22 more passes (5752 vs 5730) and the same 183 skips. The 114 failures/errors are pre-existing and environmental, shared with base. Captures: `evidence/suite-base.txt`, `evidence/suite-tip.txt`, `evidence/suite-compare.txt`.
- **Not claimed:** batch boundaries/receipts, M4 per-arm/worker/token/device/USD caps, accounting freshness, liveness timeout, and a remote GPU probe. These remain open from the prior review and are listed in `## Limits`. Also known and not claimed: a root without a `gpu_uuid` does not clear an inherited `CUDA_VISIBLE_DEVICES` (`wrapper.py:247-250`), and the GPU test does not assert the child environment.

## Fixes

| Finding | Fix | Regression test |
|---|---|---|
| **B1** streak followed completion order | Durable `first_attempt_outcomes`; roster-adjacent pair check; out-of-order gap **holds** the retry and later submissions rather than freezing the stage; late success of an earlier root cannot erase a pair | `test_b1_retry_is_held_for_an_earlier_roster_root`, `test_b1_late_success_of_an_earlier_root_cannot_erase_the_pair` |
| **B2** retry without reconciled charge/terminal evidence | `_maybe_retry` requires adapter-verified terminal evidence and `charge_ok is True` unless the manifest explicitly sets `accounting.require_independent_charge: false`; failed attempts get an attempt receipt | `test_b2_retry_refused_without_reconciled_charge_when_required`, `test_b2_explicit_waiver_allows_an_unverified_engineering_retry`, `test_b2_retry_refused_without_adapter_verified_terminal` |
| **B3** ssh failure read as absent | `RemoteStatus` gains `unknown`/`unreachable`; subprocess launch evidence without status is `unknown`; tmux uses `has-session` plus claim/launch/status evidence; ssh calls time out at 30 s | `test_b3_tmux_ssh_failure_is_unreachable_not_absent`, `test_b3_tmux_live_session_without_status_is_unknown_not_absent`, `test_b3_subprocess_launch_evidence_without_status_is_unknown` |
| **B4** fence not checked before submit; late attempt invisible | Heartbeat + fence re-assert immediately before submit; writer epoch passed to the local wrapper; local wrapper refuses a moved epoch; tmux re-checks the fence immediately before `new-session`; every earlier attempt is polled and a materialised duplicate freezes | `test_b4_writer_epoch_is_checked_immediately_before_submit`, `test_b4_late_first_attempt_after_retry_is_detected`, `test_b4_tmux_rechecks_the_fence_before_new_session` |
| **B5** lexical exclusions/pins/PYTHONPATH | Resolve roots and command paths; refuse symlink/broad roots (/, home, checkout/ancestor); token-based `gate`/`freeze`/`analysis` basename refusal; require and compare Coordinator `script_sha256` and path-executable `executable_sha256`; child environment drops `PYTHONPATH` | `test_b5_symlinked_code_root_is_refused`, `test_b5_filesystem_root_is_refused`, `test_b5_script_and_executable_pins_are_required_and_compared`, `test_b5_unrelated_basename_is_not_a_false_positive`, `test_b5_unit_child_does_not_inherit_the_repository_on_pythonpath` |
| **B6** cancel trusted a unit-writable PID | Adapter-written `.adapter/<name>.json` with pid/pgid/start marker/token; cancel verifies token, process-group identity and start marker before signalling | `test_b6_cancel_ignores_a_unit_writable_status_pid`, `test_b6_cancel_requires_the_launch_record_token` |
| **M1** conflicting receipts | Identical replay is a no-op; a differing receipt freezes the stage | `test_m1_a_conflicting_second_receipt_halts_the_stage` |
| **M3** scientific failure froze the stage | Adapter-verified non-zero exit with no infrastructure reason is retained as `failed` + `scientific` with an attempt receipt; no retry and no stage freeze | `test_m3_a_scientific_failure_is_retained_without_a_stage_freeze` |
| **GPU minor** | One in-flight unit per `gpu_uuid` per tick; lane refusal recorded as `blocked_cap`; wrapper pins `CUDA_VISIBLE_DEVICES` when the unit has a UUID. Known limit: no UUID means an inherited value is not cleared; not claimed as covered | `test_gpu_one_lane_per_card_per_tick` |

## Tests

- **Batch set:** `PYTHONPATH=. python3.11 -m pytest -q -p no:cacheprovider r1/tests/test_batch_*.py` → **122 passed** at `95722c4fc` (`evidence/batch-tests-122.txt`). The base `21a47d9e` had 100 batch tests; this branch adds 22 regression tests.
- **Base comparison of the new tests:** the reviewer copied the new tier-E file and the modified helper onto a base export; 16/17 of the first-round tests failed on base (the one pass was the explicit-waiver complement). The tier-E file now has 22 tests. The delta reviewer mutation-checked the conditions: the B1 C-held assertion fails when the refill hold is removed, the B2 guard test fails when `monitor.py:380-387` is removed, and the B5 test fails when the executable-pin block is removed.
- **Original tier-E probes:** 18/21 failed against the tip; the 3 passes are the property probes that should still hold, and 13 failures are the now-required manifest pins rather than a behaviour regression. The probe file asserted the old unsafe behaviour by design.
- **Matched full suite (collected):** base `21a47d9e` then tip `95722c4fc`, detached `tmux` session `pb-compute-04-suite-20261213`, same Python 3.11.5 / pytest 7.4.0 / `AR_HARNESS_ROOT=…/harness-0af0a49c`, two environment-dependent ignores as in the `compute/20261213-02` report, command `…/.compute-supervisor/run-suite-04.sh`. **Result: 0 new / 0 missing failure-or-error IDs** (114 unique on each side; base `89 failed, 5730 passed, 183 skipped, 2 warnings, 25 errors` in `2028.22s`; tip `89 failed, 5752 passed, 183 skipped, 2 warnings, 25 errors` in `1828.01s`). The `diff -u` of the sorted ID lists is empty. `suite-base.txt` sha256 `8584f920dcaee0e4568f9eeaf9799b02d2f821cd82a7423bd95914cfcef088db`; `suite-tip.txt` sha256 `87c6668619bd9e5ddab53c2e6526878da3321f3119d0f8435321dd251c397707`. See `evidence/suite-compare.txt` and `evidence/suite-status.md`.

## Independent review

- **Initial review:** `CHANGES REQUIRED` — B1 gap semantics, B4 tmux fence (blocking), B5 basename false positive and test gaps; B2/B3/B6 closed. Full text: `evidence/REVIEW-initial.md`.
- **Delta review, round 1:** `ACCEPTED WITH CONDITIONS` at `bb4d6e539` (no blocking findings; conditions: B1 refill-hold coverage, B2 adapter-verified terminal-guard coverage, B5 positive/reason assertions, stale coord report, GPU overclaim). Conditions 1–3 are closed by `95722c4fc`; condition 4 is this report update; condition 5 is recorded as a known limit above.
- **Delta review, final:** `ACCEPTED` at `95722c4fc` after re-review and mutation checks (`evidence/REVIEW-delta-final.md`). The coordinator must still run its own tier-E re-review before any production enablement (the task card says the coordinator re-runs the same reviewer).

## Hashes (tip `95722c4fc`)

The production modules are byte-identical to `1fccc1ca1`; only the tier-E test file and the in-repo README changed in the two delta commits. `evidence/code-sha256.txt` holds the `1fccc1ca1` set. Key production files:

```
adapter.py   1f715f0e884b0dff3d83b3836bebb626a1839590766d67d7136a08d02474d087
manifest.py  6c6a37ec1edb51211a10143c68c49e47c83d6d11ae2042f88c5799a5560a082b
monitor.py   718ab5fcc560c2fd54a19fdb282d3af69397e9e5ddbee8d983ad25d8e2ee58a8
ledger.py    2475a34aeedd7e87f9ac747027d7f26a06d0335c4486f7379335d3b07f014a03
wrapper.py   95a33fbe2b334c73a23e2c65127d493001938c40d6d17c81ea4bd2fbe9980136
```

These are the `1fccc1ca1` values and also hold at `95722c4fc` (the deltas touch no production file). At `95722c4fc`: `r1/tests/test_batch_tier_e_fixes.py` sha256 `7a3545037521a759aa12ae03d46be112dee64976c4064c922614e58e4dc6dac2`, `docs/r1/reports/batch_adapter_20261213/README.md` sha256 `9698b9e65f6f577d0e2d2202384294c2396b2ff340d32cc43dd114de560128f2`. `evidence/code-sha256.txt` also lists `util.py`, `demo.py`, the tier-E test file and the two docs.

## What was not done

- No scheduler intent, HTCondor/tmux job, lease, GPU/CPU run or remote process. No sealed/test/label/score read. No production enablement.
- No change to `main`; the coordinator publishes.
- No batch-boundary/batch-receipt implementation; no M4 caps, accounting freshness or liveness timeout; no CLI remote GPU probe. These are separate review items, not claimed as closed.
- The matched full-suite capture is closed (0 new/0 missing IDs); the only remaining limits are the unclaimed batch/caps items above and the GPU `CUDA_VISIBLE_DEVICES` residual. The independent delta review is closed at `95722c4fc`.

## What the next round should check

1. Matched-suite dependency is closed: 0 new/0 missing failure-or-error IDs at `95722c4fc` vs base `21a47d9e` (`evidence/suite-compare.txt`). No further suite run is needed.
2. Hand the branch to the coordinator for the tier-E re-review and Local schema confirmation (`script_sha256`/`executable_sha256` are now required; `accounting.require_independent_charge: false` is the only retry waiver).
3. Production enablement remains a separate coordinator step; do not merge this as authorization to run a stage.

## Decided alone

Kept the `compute/20261213-04` worktree the previous round created instead of re-cloning; fixed the three review findings rather than weakening their tests; added the two missing guard tests and strengthened B5 rather than only documenting the conditions; kept the stage freeze for two roster-adjacent infrastructure first attempts but changed the out-of-order gap to a hold; left the full suite in a detached session so it survives the worker round; did not start a remote host for a CPU-only code task; did not change production code for the GPU `CUDA_VISIBLE_DEVICES` residual (recorded as a known limit instead).
