# §4F engineering allowance · B4F-TOPAS-1350-20 · +1,350 GPU-s ONCE for A100-Q · 20 Dec 2026 21:59 CET

**Authority:** owner decision B4F-TOPAS-1350-20, item 2. **Recorded once.** GPU-seconds govern.

## Reconciliation before the increment (Compute ledger `reports/b4f-engineering-ledger/b4f-engineering-ledger.json`, coord/compute, as of 17:38:01Z)

- **Intents and actuals since 17:38Z:** none on a GPU. Every -75 job since then has been CPU-only: the Ada CPU A/S/δ attempts 1 and 2, both STOP with no card; the TASL-7 Coordinator read, with no GPU context; the Mac tests.
- **Open intents:** none. **Pending charges:** none.

| Quantity | GPU-s |
|---|---:|
| Cap before | 230,746.000 |
| Spent (19 Dec A100 engineering 3,024; proofs 1b 101.265, 2b 107.989) | 3,233.254 |
| Pre-increment quote (unspent part stays reserved for its lines) | 167,218.000 |
| Proof increment remaining | 63,318.746 |
| Reserved at R (01c 120, 02c 120, 3b–6b 1,780, long pair 61,208) | 63,228.000 |
| **Free before** | **90.746** |

## Increment and earmark

| Quantity | GPU-s |
|---|---:|
| Increment, once, under B4F-TOPAS-1350-20 | **+1,350.000** |
| **Cap after** | **232,096.000** (64.471111 GPU-h displayed) |
| Free after the increment | 1,440.746 |
| **A100-Q earmark**: single-use, stage ordered. `a100q-01-entry` 720, then `a100q-02-vacate` 720, the second only after the first passes | **1,440.000** |
| **Free after the earmark** | **0.746** |

**Rules:**
- Each A100-Q job reserves its 720 s worst case atomically before dispatch and debits its actual `RemoteWallClockTime × RequestGPUs` once at settlement. The unused part of a job's earmark returns to free only after settlement is reconciled.
- No double debit, borrowing, retry or release of the protected reserves (01c, 02c, 3b–6b, the long pair; the pre-increment quote lines).
- A failed or STOPped A100-Q job is not retried under this ID.

The facts match the owner's figures exactly (90.746 + 1,350 = 1,440.746; earmark 1,440; 0.746 left). **There is no gap.**
