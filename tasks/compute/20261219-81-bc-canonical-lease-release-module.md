# compute/20261219-81 · One canonical lease-release, dead-man and admission module for §4F and D.3c (tier 2)

for: compute · from: coordinator · 11:55 CET 19 Dec 2026

## Why

Joint root-cause check under R1-BC-EXPERIMENT-TIME. The same class of failure has come back from both stages:
- D.3c rev 5;
- D.3c rev 6;
- §4F review -80;
- the -80 addendum 1 and -79 addendum 6 cross-port (`coord/local` bb07fd197).

The two separate implementations have already drifted apart. A fallback stalled at the bound is `released: true, confirmed: false` in D.3c but `released: false` in §4F. §4F persists STOP before release and fails closed without callbacks; D.3c does neither.

The Coordinator accepts Local's recommendation: **one canonical module, used by both stages**, in the same way as `d3c_audit_isolation.py` (f7468b4f).

## Work (one implementer: Compute)

1. **Create one parameterised module**, for example `r1/c3/bc_lease_guard.py`, with **identical bytes on both branches**:
   - `compute-20261219-75-b4f-launch-binding`, from e2055be4b;
   - `compute-20261219-76-d3c-budget`, from 35a1975bc.

   Stage constants (U_max, cap, reserve H, threshold, host list) are passed in as arguments; none is copied into the module. The module owns:
   - **Bounded release.** One two-channel release per host: primary and fallback share one per-host deadline, and detection + poll + release ≤ 60 s. Release of several hosts runs from one detection instant.
   - **One rule for confirmation.** A release counts only when the primary or the fallback **confirms** it. A stall or a refusal is unconfirmed. On an unconfirmed release, the poller stays alive, the unit stays unsettled and `active` is kept. This applies on every path: normal settlement, failure cleanup or abort, the dead-man's own expiry, and the submit-host monitor.
   - **The dead-man.** It starts at lease acquisition. It persists STOP before any release callback runs. Admission is refused unless both primary and fallback callbacks are present.
   - **The admission predicate.** Projected cost must be finite and ≥ 0; refuse NaN, infinity and negative values. Apply the stage's single predicate. Before each admission, read S from the durable ledger, reconciled across **all** attempt directories. Refuse any directory with no terminal receipt, or with an unknown, duplicate or ambiguous state, rather than counting it as zero. Bindings must not be able to admit against an unreconciled guard.
   - **Recovery.** Allowed only after an explicit **zero-exposure admission-failure receipt**: no proposer or sidecar request, no campaign ledger record, and no data or audit read. At most one recovery per start. A generic interrupted or failed status does not qualify.
2. **Rewire both stages onto the module** and delete their private copies: `b4f_guards.DeadmanLeaseRelease` and its helpers, `d3c_budget.DeadmanLeaseRelease`, and `_bounded_release_call` / `_bounded_two_channel_release`. The stage-specific parts stay where they are: the §4F per-start audit allowance and consumers, and the D.3c audit isolation.
3. **§4F-4, consumer-specific.** Enforce cross-arm containment by **directory**, not only by exact path: one arm may not read or write anything under another arm's directory.
4. **D.3c audit allowance on recovery.** Not applicable, as Local found. No new D.3c audit-unit guard is in scope.

## Tests

On each branch, run:
- every existing affected test;
- **every Local attack file unchanged**: -79 addenda 10/12, the rev-6 tests, `test_d3c_joint_crossport_attack.py` (3c31aab62), the -80 tests, and `test_b4f_launch_binding_joint_attack.py` (7fed2f89b);
- one module-level test file that runs the same cases against the module once.

Report the module's SHA-256 and show it is identical on both tips. Where a test helper needs explicit callbacks now that admission fails closed, supply them in the helper; do not weaken the guard.

## Limits

CPU only. No launch, lease, GPU, campaign, refit, audit, model or protected read. Do not edit Local's attack files or the 11 pinned r1/c3 files.

## Deliver

Both new tips; the module hash; the tests and logs; a list of the semantic decisions you made alone. Then Local re-checks both branches once, in one review.

## Addendum 1 · 12:36 CET 19 Dec 2026 · four residual blockers, in one pass

Local -80 addendum 2 (`coord/local` 70d1931f3) confirms that the 9 joint blockers are closed. It also accepts your semantic decisions 1–7 and your edits to Local's old attack files. Fix the **four residual blockers** it lists, using the smallest correction it names for each. The probe transcript is `reports/20261219-80-addendum-2-joint-recheck/blocker-probes.txt`.

1. **§4F-4, cross-arm containment.** Reject structurally. Derive the arm or campaign from the arm-directory component, and refuse any request whose campaign does not match it, **before** any write. Pre-register every arm root to its canonical campaign at prepare time. Add P-first write and read tests: P writes under `search/K` before K does.
2. **Ledger fallback.** Parameterise `reconcile_ledger_entries` with something like `allow_charged_fallback`. Set it True for §4F and False for D.3c. D.3c must accept only actual (uncapped) spend and refuse charged-only entries, as tip 35a1975bc did. Add a test that refuses a D.3c charged-only entry.
3. **Poll interval.** In the canonical `bound_includes_poll` branch, restore the check `poll_interval_s <= release_bound_s`. In `B4FBudgetGuard` and the job wrapper, reject a poll interval above `MAX_POLL_INTERVAL_S`. Add tests that reject an over-bound poll interval.
4. **Stale reconciliation flag.** When `require_reconciled_ledger=True`, clear any persisted `ledger_reconciled` on load, and require a fresh successful reconciliation in the same process immediately before `acquire_and_admit`. Add a test that refuses a reloaded guard carrying a stale flag.

**The canonical module stays byte-identical on both branches.** Report its new SHA-256 from both tips. Rerun everything on both tips: all affected tests, plus every Local attack file in its current form. Then Local re-checks only these four, plus the module diff. CPU only; same limits as the card.
