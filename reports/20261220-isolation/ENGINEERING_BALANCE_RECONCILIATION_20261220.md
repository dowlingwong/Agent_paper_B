# §4F engineering balance reconciliation · Coordinator · 20 Dec 2026 (Science isolation reassessment, rationale)

Science asked the Coordinator to reconcile three conflicting balances: 63,198.746, 60,294.746 and the ledger figure. **Source:** the Compute ledger `reports/b4f-engineering-ledger/b4f-engineering-ledger.json` on coord/compute, as of 17:38:01Z. GPU-seconds govern.

| Quantity | GPU-s | Note |
|---|---:|---|
| Cap | 230,746.000 | displayed as 64.096111 GPU-h |
| Pre-increment quote (owner add. 66) | 167,218.000 | 46.449445 GPU-h. 3,024 s of it was spent on 19 Dec A100 engineering. The unspent part stays reserved for its own lines (8h rows, calibration, rehearsals, qualification) and is **not** available to proofs |
| Proof increment | 63,528.000 | the containment-proof budget, +180 (B4F-2B-180) and +120 (B4F-01C-120) |
| Debited against the increment | 209.254 | 1b 101.265 + 2b 107.989 |
| **Remaining in the increment** | **63,318.746** | |
| Reserved at R: 01c 120 + 02c 120 + 3b–6b 1,780 + long pair 61,208 | 63,228.000 | |
| **Headroom** | **90.746** | |

**Where the other figures came from:**
- **60,294.746** = 63,318.746 − 3,024. This subtracts the pre-increment spend a second time; that spend is outside the increment. **Wrong.**
- **63,198.746** = 63,318.746 − 120, an apparent double count of the B4F-01C-120 +120, which is already inside the 63,528. It is also close to the ledger's display `balance_vs_cap_gpu_h` 63.197985 GPU-h (227,512.746 s against the whole cap, pre-increment lines included). **Not** the proof balance.

**Consequences for the Science costings:**
- **W1 plus both long proofs** = 2,020 + 61,208 = **63,228**. This fits the remaining increment exactly, with 90.746 s headroom. It is not 29.254 s short.
- **W1 plus one residual long proof** = 32,624, leaving 30,694.746 unreserved, if Science later accepts a single long proof. Freeing it needs a ruling and does not create new budget.
- **Reservation billing (open):** if a site bills the **whole reservation window** rather than R, the earlier full-window deficit (33,401.254) applies and must be repriced for any compressed window. Ada's billing semantics are unknown, and verifying them needs administrator contact, which is held (B4F-NOCONTACT-20). Until verified, a compressed W1 window must be costed at its full guaranteed window: 2,020 s plus entry, inter-proof and hand-back overhead.
- The additional 0.375 GPU-h is deferred by the owner and is not counted.
