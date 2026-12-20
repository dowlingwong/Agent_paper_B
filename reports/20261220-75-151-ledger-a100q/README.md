# Compute -75 add. 151 item 1: ledger line B4F-TOPAS-1350-20 (+1,350 GPU-s once for A100-Q)

- **Authority:** owner decision B4F-TOPAS-1350-20 (`reports/20261220-owner/OWNER_DECISION_B4F_TOPAS_1350_20.md`) and the allowance `reports/20261220-allowance/B4F_TOPAS_1350_ALLOWANCE.md` on coord/coordinator `f25c5ad89`.
- **Bookkeeping only.** No GPU was used, no host was contacted, nothing was submitted and no receipt was requested. This line has its own commit, as item 1 requires.

## Reconciliation first

- **Journal** (`round.json`, 817 intents: 799 submitted, 12 present, 6 absent): no entry is in status `intent`.
  - Since the add. 131 ledger (17:38:01Z) the journal has exactly two submissions: the Ada CPU A/S/δ attempts 1 (`pbc-20261220-75-r178-ladder-01e23e4cc`, 17:42:33Z) and 2 (`…-a2-01e23e4cc`, 18:24:56Z).
  - Both were CPU only, held no card and ended in a STOP.
  - **Neither is a GPU actual.**
- **Ledger before:** `ledger-before.json`, SHA-256 `33972d7b…5d2e01c1`. This is the add. 131 ledger, unchanged since.
  - Cap: 230,746.
  - Spent: 3,233.254 (3,024 + 1b 101.265 + 2b 107.989).
  - Proof increment remaining: 63,318.746.
  - Reserved at R: 63,228 (01c 120, 02c 120, 3b–6b 1,780, long pair 61,208).
  - **Free: 90.746.**
- **The values equal the allowance file exactly. There is no gap.**

## The line

| Quantity | GPU-s |
|---|---:|
| Cap before → after | 230,746 → **232,096** (64.471111 GPU-h displayed) |
| Increment, once | +1,350 |
| Free before → after the increment | 90.746 → 1,440.746 |
| Earmark `a100q-01-entry` (order 1) | 720 |
| Earmark `a100q-02-vacate` (order 2, only after 01 passes) | 720 |
| **Free after the earmark** | **0.746** |
| Balance vs cap | 228,862.746 |

- **Proof reserves are untouched.** The earmark is formed from the +1,350 plus 90.000 of the 90.746 proof headroom, recorded in `proof_increment` as `headroom_earmarked_to_a100q_s` and `headroom_at_R_free_s` = 0.746.
- **Under the rule:**
  - each A100-Q job reserves its 720 s atomically before dispatch and debits its actual `RemoteWallClockTime × RequestGPUs` once at settlement;
  - unused earmark returns to free only after settlement is reconciled;
  - there is no double debit, borrowing, retry, or release of protected reserves.
  - Submission waits for Science's acceptance of A100-Q plus every other check.
- `update_ledger.py` asserts the add. 131 starting state, including the before-file digest, so the line cannot be applied twice.
- **Ledger after:** SHA-256 `396f906c7a3f74b9f51d5edd1308c2fbbea369778d7fa8c2a63bda97a07937a2`.
