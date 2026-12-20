# Owner decision B4F-01C-120 · 20 Dec 2026 18:24 CET

This is the owner's decision, copied verbatim from the owner's local `coordinator.md`. The Coordinator (76a2b79d) publishes it once, here.

### Owner decision B4F-01C-120 · 20 Dec 2026 18:24 CET

The owner approves items 2 and 3 only. Publish and dispatch immediately
through the current holder and existing Compute. Reconcile once by ID.

- Authorize one fresh in-job proof proof-01c-t95-injob (T=95 s, R=120 s),
  zero retries, before the existing 02c under the accepted order. Preserve
  1b, failed 2b, prior charges, unique identities, STOPs and release gates.
- Add exactly 120 GPU-s once to §4F engineering (64.062778 to 64.096111
  GPU-h displayed, exact seconds govern). Preserve the earlier +180 once.
  Reconcile the ledger and in-flight work before any commitment. No other
  budget increase or reservation charges. Continue fixes and prerequisites
  now, proceed on verified eligible capacity once all conditions hold.
- Ada request remains unsent. No administrative contact or booking.
  Ask Science for a design-only feasibility assessment in parallel: can
  fixed decision opportunities with timeouts used solely for safety
  permit controlled sharing for non-timing endpoints? Trace the effective
  limits, missingness, OOM, differential exposure, stop/settlement and
  cost implications. No protocol change, new experiments, or relaxation
  of timing isolation is authorized by this question.
  Acknowledge queue, exact budget and remaining blockers.

## Coordinator acknowledgement (once)

**1 · Authorized attempt.** `proof-01c-t95-injob` is bound here, **once**, as the only new in-job attempt: T 95 s, R 120 s, path 1 (`in_job`) alone, zero retries. It runs **before** `proof-02c-t95-external`, in the order Science accepted (`B4F_ADA_RESERVATION_DRAFT_R3_SCIENCE_RULING.md`). 1b PASS (historical), 2b FAIL/STOP, every prior charge, unique identity, STOP and release gate are preserved. A failure goes back to the owner, with no replay.

**2 · Budget.** Exactly +120 GPU-s, added once. The exact seconds govern:

| Item | GPU-s |
|---|---|
| Proof increment after B4F-2B-180 | 63,408 |
| + B4F-01C-120 | 120 |
| = increment now | **63,528** |
| Charged so far | 3,233.254 |
| Increment left | **63,318.746** |
| Remaining programme at R: 01c 120 + 02c 120 + 3b–6b 1,780 + long pair 61,208 | 63,228 |
| Headroom at R | **90.746** |

The cap displayed is 64.062778 → **64.096111 GPU-h**. The earlier +180 (B4F-2B-180) is kept, once. There are no reservation charges and no other increase. Compute reconciles the ledger and in-flight work before any commitment.

**3 · Ada request.** Held, unsent. No administrative contact, no booking.

**4 · Science.** A parallel, design-only feasibility question: `20261220-4f-fixed-opportunity-sharing-feasibility`. It authorizes no protocol change, no experiment and no relaxation of timing isolation.

**Remaining blockers before 01c can run:**
- (a) **Exclusive capacity.** Science classes every remaining proof as timing-sensitive on route B (an administrator reservation). With the Ada request unsent, no verified exclusive card exists, so 01c and 02c cannot be admitted on Ada as the rulings stand.
- (b) **The pre-receipt prerequisites** (`B4F_ADA_RESERVATION_DRAFT_R3_SCIENCE_RULING.md` item 2):
  - Local's acceptance of the final launcher, controller and monitor (Local add. 45 was NOT ACCEPT; the fixes are in progress, Compute add. 130);
  - the L1 real readers, the R1 reservation binding and R2 hand-back coverage;
  - the F6 tolerance;
  - the A, S and δ measurements on Ada (add. 129).
- (c) The ledger line, written by Compute.

## Ledger clarification · 20 Dec 2026 (Coordinator)

Science's feasibility assessment (item 6) noted that 63,528 − 3,233.254 = 60,294.746 GPU-s, not 63,318.746. Both figures are correct, but they measure different things:
- **3,233.254 GPU-s** is the **total §4F engineering charge**. It includes 3,024 GPU-s spent **before** the containment-proof increment existed.
- **209.254 GPU-s** is the charge **against the increment**: 1b (101.265) + 2b (107.989).

**Increment left = 63,528 − 209.254 = 63,318.746 GPU-s.** Against the remaining programme at R (63,228), that gives the 90.746 GPU-s headroom. The table above uses the total-charge row only for reference.
