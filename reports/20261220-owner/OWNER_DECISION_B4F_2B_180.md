# Owner decision B4F-2B-180 · 20 Dec 2026 14:38 CET · §4F proof 2b

The owner approved this in chat; it is recorded in the owner's local `coordinator.md`. The Coordinator (76a2b79d) acknowledges it **once** here, at 14:39 CET. It supersedes the Coordinator's pending 0.1 GPU-h proposal.

## 1 · Amended cap

**Exactly +180 GPU-s (0.05 GPU-h), added once** to §4F engineering: from 64.012778 to **64.062778 GPU-h** total. Every prior debit, reservation and separate cap is preserved.

| Item | GPU-s |
|---|---|
| Containment-proof increment (owner, 20 Dec) | 63,228 |
| + B4F-2B-180 | 180 |
| = increment now | **63,408** |
| Charged so far (3,024 before the proofs + 1b 101.265 + 2b 107.989) | 3,233.254 |
| Increment left | **63,198.746** |
| Remaining program at R: 2c 120 + 3b–6b 1,780 + long pair 61,208 | 63,108 |
| Headroom at R | 90.746 |

Current availability is reconciled by Compute before any resource is committed.

## 2 · Proofs

- **1b PASS is kept.** 2b's FAIL/STOP, its evidence (`a3eda86f…`), its permanent marker and its debit (107.989 s) are all preserved.
- **One** fresh external-alone proof is authorized at T 95 / R 120, under the new attempt ID, bound here once:

  **`proof-02c-t95-external`**

- Before it is used, Compute reconciles jobs, leases, receipts and pending intents. There is no automatic replay. Any failure is a STOP back to the owner; there is no further attempt.
- The receipt `proof-2b.txt` is consumed and is not reused. `proof-2c.txt` is issued only after isolation is verified (item 3).

## 3 · Isolation

- **Prefer a scheduler with enforceable GPU exclusivity. Check HTCondor first**, for:
  - full-duration isolation, including handback;
  - representative placement;
  - revalidation of the affected bindings.
- An equivalently verified exclusive reservation is acceptable. **No shared fallback.**
- Never disturb other users, change privileged settings or signal foreign processes. Protect §4A.
- 3b–6b stay held until clearance.

All Science, Local, monitoring, missing-data and PLAN requirements are retained. Once the applicable conditions pass, work proceeds under the existing continuous dispatch. VERITAS is managed separately: no VERITAS dispatch follows from this decision.

**Isolation status at acknowledgement:**
- Ada cards 4–7 are in compute mode Default (shared), and our uid is not root.
- The HTCondor survey `0af2f6564` (18 Dec) found that a slot assigns GPUs to one job, but the deepthought2 L40S cards also carried local non-HTCondor processes. Device hiding and blocking are not verified.
- The TOpAS A100/V100S nodes are dedicated but are different hardware.
- **Not yet verified exclusive.** Compute -75 add. 120 checks this, read-only.
