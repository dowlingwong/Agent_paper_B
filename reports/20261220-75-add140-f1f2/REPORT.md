# Compute -75 add. 140 — Local -80 add. 47 minors F1 and F2 fixed (CPU, INACTIVE)

- **Card:** `tasks/compute/20261219-75-h200-single-card-dual-service-test.md`, addendum 140 (coord c379812eb).
- **Review answered:** Local `2ced8f97b`, -80 add. 47 at `4e0aa53a7`, ACCEPT WITH MINORS.
- **Code branch:** `compute-20261219-75-b4f-launch-binding`.
  - Base `ccfb8f42e27ca9387cec94df74d3fa06bb0ac06b` (add. 139, which sits on top of the reviewed 4e0aa53a7).
  - New tip `7854f96b2dda26d08af2bad8d9cc8fea5732782a`, a fast-forward with no force.
- **Mode:** Tier 2, Mac CPU only. The work was done in the private clone `.compute-supervisor/work-rbc-75-add116` (not a worktree; no budget slot used, no local branch created).
- **No GPU, remote host, contact, submission or spending.** The round journal has no new intent.

## F1 — layer-3 hold checked against F + TAIL_S (`r1/c3/b4f_htcondor_limits.py`)

- The `periodic_hold` threshold must now satisfy `hold_after >= F + TAIL_S - t_acq`. Layer 2 already used this end. A small declared input transfer can therefore no longer put the hold inside layer 1's tail (termination, drain, confirm, settle).
- The violation text now reads "... precedes F + TAIL_S - t_acq ... (would pre-empt the in-job dead-man or its tail)".
- The docstring states the minimum HTCondor span slack: **R − T ≥ LEAD + TAIL + max(interval, X_in)**.
  - At the measured r4 transfer of 274 s it is **unchanged at 299 s**.
  - At zero transfer it is **85 s** (it was 64 s).
- N1 (rounding) needed no code change: the exact-value comparison still reports a fractional T that needs 1 s more, rather than hiding it.
- **Tests** (`r1/tests/test_b4f_htcondor_limits.py`):
  - A new parametrised test over X_in ∈ {0, 10, 38, 39, 60, 274, 600}. `need` passes and `need − 1` fails, and the hold is ≥ F + TAIL − t_acq.
  - A new test of Local probe P6: X_in = 0 and R − T = 64 now gives exactly one violation, and 85 s passes.
  - The layer-order test now asserts `kill_at_claim + TAIL_S <= hold`.
- The module stays **inactive**: no launch path imports it. The A100-Q modules from add. 139 do not import it either, so no A100-Q value changes.

## F2 — the accounting version on every settlement (`r1/c3/b4f_runner.py`, `r1/c3/b4f_guards.py`)

- **Runner admission (call site 2):** the admission evidence now carries `accounting_version`. It lands in the durable guard state, so a surviving controller can read it without the runner.
- **`abort_active_unit`:**
  - the settled record's evidence carries `accounting_version`;
  - the unconfirmed-release return record carries it at top level, as `settle()` already did.
- **`BudgetGuard.recover_dead_unit`** has a new optional keyword `accounting_version`. It records the version as follows:
  - the admitted version, with `accounting_version_source = "admission"`;
  - otherwise the caller's version, with source `"recovery_caller"` (for admissions written before add. 140);
  - otherwise `None`, with source `"unrecorded"`. Missing is stated, never guessed.
  - When the caller's version disagrees with the admitted one, the admitted version governs and `accounting_version_conflict` keeps both.
  - `recovery_charge_basis` names the charge: `through_confirmed_release` or `charge_bound_release_unconfirmed`.
- The controller's `recover_guard` call is unchanged. It reads the admitted version from the durable state.
- **No charge changes.**
  - Recovery still charges 7 card-s for 7 s held (P9) and the charge bound when the release is unconfirmed.
  - The abort keeps the guard's existing conservative charge for a stopped unit: 3,660 card-s by default, the ladder bound on the exclusive path. A first draft of my test wrongly expected 0.0 there; the code was right and the test was corrected.
- **Tests** (`r1/tests/test_b4f_accounting_version_140.py`, 19 cases):
  - admission evidence through the runner's real `admit` for v1, v2-t1 and the exclusive path, read back from the durable file;
  - abort settled (default and exclusive);
  - abort unconfirmed;
  - recovery in five version cases (admitted, both agree, conflict, caller only, none);
  - recovery with an unconfirmed release.

## Tests

| Run | Scope | Result | Log SHA-256 |
|---|---|---|---|
| new | `test_b4f_accounting_version_140` + `test_b4f_htcondor_limits` | 27 passed | `3380edc0…bd80` (t-new.log) |
| affected | the above + clock_map_138/133, ladder_r4, controller, launch_binding_joint_attack, a100q | 125 passed, 0 failed | `18d8eaad…7435` (t-aff.log) |
| **full b4f suite, once, on final code 7854f96b2** | `test_b4f*.py` + `test_bc_lease_guard.py` | **972 passed, 5 skipped, 0 failed** (450 s) | `553c665e…dcfc` (b4f-suite-final.log) |

- The 5 skips are the known host-only cases: 2 cgroup v2 delegation (Ada), 1 macOS subreaper, 1 Linux /proc format and 1 refused `ps`.
- The previous full run at 4e0aa53a7 had 919 passed and 5 skipped. The +53 are the add. 139 A100-Q tests, these new tests and `test_bc_lease_guard.py`. There are 0 failing IDs, so 0 new.
- The untracked Local add. 45 probe files in the clone (`local_80_add45_*`) were left as they are and not committed.

## Hashes at 7854f96b2

| Path | blob | SHA-256 |
|---|---|---|
| r1/c3/b4f_htcondor_limits.py | adfceae9b8ab4a3e6ddc5ad2ae690a6087cfb3ce | ffeffce936443a2b8cdb6e0f3948ab47242ed26b9a30fb5d9d281fbc3d6f1b85 |
| r1/c3/b4f_runner.py | 2d0b2c9143983086830ee7c59bafa840a1be448c | 7f00215a7bd9b9879abcb09a00f26effa7b2a9314a90d5b6fc1ebd4fb30371a3 |
| r1/c3/b4f_guards.py | ce176b0e74aa8f5e9199d41bc3d83b9d999931e5 | 4f9bcaaf7a7ef0eeadc921455fe104be71eba05705a6344f270a01e79b6520c5 |
| r1/tests/test_b4f_htcondor_limits.py | bfaa7d32044b70a2430a8285593e75d05da155fa | — |
| r1/tests/test_b4f_accounting_version_140.py | 035d95aa42e8eb7baa3e719f1132d58f6ec6764d | — |

The code diff `ccfb8f42e..7854f96b2 -- r1/c3` is in `code.diff` beside this report.

## Not done / notes

- **N2** (r3 rows lack `opportunities` and `final_config_sha256`): not changed. The card asks only for F1 and F2, and item 7 asked for the matched fields of the r1/r2 rows, not full key parity. Science or Local can ask for it if parity was meant.
- **O1** (`allowed_job_duration` vs `allowed_execute_duration` on the TOpAS HTCondor version) is still to be confirmed on the host. DeepThought/TOpAS is not reachable from this worker (G1). Under either reading the module's layer 2 never comes before layer 1.

## Next

- **Local:** the test-only re-check of F1/F2 at `7854f96b2` (add. 140).
- **Compute:** -75 add. 141 next (independent review of Local -83 at ce5cfafdc), then add. 142.
- **Unchanged:** no inherited temporary local name; no remote job; STOPs (Ada CPU A/S/δ, no attempt 3; D.3c deferred) kept.
