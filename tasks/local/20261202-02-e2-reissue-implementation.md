# local/20261202-02 — Paper C E2 a02: runner and cap changes for the hardened reissue (R1-PAPERC-E2-REISSUE-A)

Author decision R1-PAPERC-E2-REISSUE-A (`main` `2874868c`). Implement Local's part of `docs/r1/proposals/PAPERC_DIGITS_E2_ROUTE_HARDENING_20261201.md`: runner recovery
from a brief loss between operations (ambiguous calls and persistent loss still end the attempt), aggregate hard caps 4,387 calls / 12,516 CPU executions,
the a02 attempt id and paths, a01 preserved and not pooled; tests incl. synthetic failure injection; full suite base vs merge; independent tier-E review.
Then render the exact reissued note (from `PAPERC_DIGITS_E2_PILOT_REISSUE_DRAFT_20261201.md`) with the new code pin. **Paper B first:** start only after
`local/20261202-01`, and pause for any Paper B card.
