# compute/20261219-75 add. 126 · reservation rev 3a (W1 variant, HELD) and the pre-receipt prerequisites

CPU only: no GPU, no Ada contact, no submission, no external contact, no spending. Prepared after Science ruling
`20261220-4f-ada-reservation-draft-r3` (ACCEPT for owner consideration). **The owner decides.**

## `ADA_RESERVATION_REQUEST_DRAFT.md` rev 3a (held, not sent)

- **Copy of rev 3** (`e53fee134`, sha256 `48e3ec6b…`) with **only the W1 table amended** (`rev3_to_rev3a.diff`):
  - 22 Dec, 08:00–14:00 UTC, **six serial hourly slots**: fresh in-job proof → 2c → 3b → 4b → 5b → 6b;
  - 3b–6b stay under their existing holds, and 2c runs only after a verified PASS of the fresh proof;
  - total R **2,020 s**, with **no spare hour**;
  - contact spacing, the per-proof checks, settlement and cleanup margins are kept.
- **A proposed latest t0 per slot** (slot end − R − 15 min) makes "missed deadline = no start; redating grants no
  retry" enforceable. A missed slot is not moved or reused.
- **A note that the amended table needs the administrator's written confirmation.**
- **W2 unchanged.**
- **Two marked lines outside W1:**
  - owner section: planned R becomes 63,228 GPU-s, so at least 29.254 GPU-s more plus overhead is needed;
  - Coordinator section: the fresh in-job proof is required, and every prerequisite applies before the first new
    receipt.

## `PRE_RECEIPT_PREREQUISITES.md`

25 prerequisites from ruling items 1–4, each with its owner, current status and evidence:
- **None of the external ones exists:** owner authority and allowance, charges and payer, deployed exclusion,
  denial evidence, failure arrangements, the policy.
- **Ready in code:** R1 binding (`render --reservation-*`), the guard's first-idle and STOP rule, and the
  acceptance criteria.
- **Due at the next Ada contact:** L1.
- **Blocked on the administrator's mechanism:** the final launcher, the placement of checks and monitor outside the
  kill subtree, the pinned bundle, and cgroup delegation and kill permissions.
- **Open for Science or Local:** monitor cadence, tolerances, and F6.
- **R2 note:** the guard enforces coverage only to t0 + R. Coverage through the idle check and the written
  hand-back is checked on the record. Enforcing it in code would be a guard change for Local.

## Files

| File | What |
|---|---|
| `ADA_RESERVATION_REQUEST_DRAFT.md` | rev 3a (held) |
| `rev3_to_rev3a.diff` | unified diff from the published rev 3 |
| `PRE_RECEIPT_PREREQUISITES.md` | the prerequisite table |
| `SHA256SUMS` | digests |

Preserved: the owner pause, historical 1b PASS, the consumed 2b FAIL/STOP, the unique 2c authority, later holds,
§4A protection and zero retries. No contact, commitment, execution, spending or protected read.
