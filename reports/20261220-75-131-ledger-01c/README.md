# compute/20261219-75 add. 131 (add. 132 step 1) · ledger line B4F-01C-120

Owner decision `reports/20261220-owner/OWNER_DECISION_B4F_01C_120.md` (coord/coordinator 4f4bb5b7d; clarification
451b8f96f). One ledger line, written once. Bookkeeping only: no GPU, no Ada contact, no submission, no receipt
requested, no spending.

## Reconciliation before the line (jobs, intents, leases, receipts)

- **Compute journal** (`round.json`, verified link equal to the round's connection id): 815 records, **0 in status
  `intent`**. The last remote submission is `pbc-20261220-75-proof02b-4ad82f05` (12:59:04Z), already settled
  (FAIL/STOP 17/20, 107.989 GPU-s, coord/compute c6e69a7b2). Nothing has been submitted since.
- **Receipts** (coord/coordinator 54fa941c4 `reports/20261220-proof-receipts/`): proof-1 (+REVOKED), proof-1b,
  proof-2 (+REVOKED), proof-2b only. **No proof-1c and no proof-2c receipt exists**; none is requested here.
- **Leases and in-flight work:** no remote work since the 2b settlement (lease released at 1797771661.147 per the
  published 2b receipt); no Ada contact in this step; the ledger's `proof_debits` hold 1 (released, 0), 1b
  (101.265) and 2b (107.989) and nothing else.
- **In-flight local work:** the add. 129/130 code commit `01e23e4ccfa5002f765b8bd9b762d991933b9725` (task branch
  `compute-20261219-75-b4f-launch-binding`, inactive code) and its detached full b4f suite; neither charges anything.

## The line

`update_ledger.py` asserts the add. 120 starting state (cap 64.062778 GPU-h, increment 63,408, debited 209.254,
headroom 90.746, no B4F-01C-120 entry, no 01c anywhere) before writing, so it cannot be applied twice.

| Item | GPU-s |
|---|---|
| Increment after B4F-2B-180 | 63,408 |
| + B4F-01C-120 | 120 |
| = increment now | **63,528** |
| Charged against the increment (1b 101.265 + 2b 107.989) | 209.254 |
| Increment left | **63,318.746** |
| Remaining programme at R: 01c 120 + 02c 120 + 3b–6b 1,780 + long pair 61,208 | 63,228 |
| Headroom at R | **90.746** |
| Total §4F engineering charge (3,024 before the increment + 209.254) | 3,233.254 |
| Cap | 230,626 → **230,746** (displayed 64.062778 → **64.096111 GPU-h**) |
| Balance vs cap | 227,512.746 |

`proof-01c-t95-injob` (T 95 / R 120, in_job alone, zero retries) is inserted in the planned list **before**
`proof-02c-t95-external`. Its template is rendered on the final guarded launch path only after that code is
accepted. No receipt is requested.

## Unchanged blockers before 01c

(a) verified exclusive capacity (Ada request held unsent; no contact, no booking); (b) the pre-receipt
prerequisites: Local acceptance of the add. 129/130 code, L1 real readers, R1/R2, F6, A/S/δ on Ada; (c) this
line — now done.

Ledger: `reports/b4f-engineering-ledger/b4f-engineering-ledger.json` SHA-256
`33972d7b2a03d10d2a6708002267601f14850fdbd29fa574e5da81f55d2e01c1`, as of 2026-12-20T17:38:01Z.
