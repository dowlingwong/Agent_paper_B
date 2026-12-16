# Attempt ledger and provenance · LeadingOnes B fit

Answers the provenance part of the v3 ruling (ESCALATE). The authorization part is open: only the author can add an attempt.

## Author authority

**NOT yet given.** The cumulative allowance so far is one attempt (v2: one attempt, zero retries). It is spent. No existing allowance covers a second one, and the Coordinator does not claim one.
Proposed reply (NOT yet given): "I authorize one additional serial CPU attempt of the LeadingOnes B fit under manifest 70a1c238…, zero retries, everything else unchanged."

## Full pins

| Record | Commit | Path | SHA-256 |
|---|---|---|---|
| Linux host packet | `b12ad787ef188cac236b7a5186dcd1902bc394da` | `reports/20261216-03-leadingones-linux-packet.md` | `41e6ddf7abf3ef8ae1ef3bf563863d710c6be4319d348fe327fba89a75f3d099` |
| allowance and seed record | `b12ad787ef188cac236b7a5186dcd1902bc394da` | `reports/20261216-03-leadingones/REMAINING_ALLOWANCE_AND_SEEDS.md` | `776deca835d7bef7be313ee9627fa809c715895dbde7d72a1c7e450a5830b658` |
| v2 stop report | `8abd22ddf2d71be38c95fa3ded007e31dea25dc1` | `reports/20261216-07-leadingones-fit-stop.md` | `10a88ba95b5ea965e8f760c2d0db3556c74f238f172774444952a20b51b5deda` |
| v2 manifest (spent) | `1cc2cc015d98e23082a5ea9f99943cec0944f246` | `reports/20261216-leadingones-b-fit-stage-v2/manifest.json` | `6ee1dc7974b30c4262c57aa5d5c1591dbb433121c0f5d4a9d99c727aaff121c2` |
| v3 manifest (requested) | `1fa31f19f767f6f243e794ccb1658000ba0112a2` | `reports/20261216-leadingones-b-fit-stage-v3/manifest.json` | `70a1c23886e43001c2cf972d494655fa1dfff479e2ef5904ab7d2696a6943839` |
| v3 operator | `1fa31f19f767f6f243e794ccb1658000ba0112a2` | `reports/20261216-leadingones-b-fit-stage-v3/operator_fit.py.txt` | `807e0adc0e63af121624f67b1323b5bd43cccfe467144c4559e2a2cbe8e240bc` |

## Attempts and charges

| Manifest | Started | Result | CPU seconds | Bytes of study data | Offers, fits, forecasts |
|---|---|---|---:|---:|---|
| v1 `c03aa758…` | never | retired after REVISE | 0 | 0 | none |
| v2 `6ee1dc79…` | 2026-12-16T04:00:09Z | FAILED at the runtime check, rc 1 | 0.9306 | 0 | none |
| v3 `70a1c238…` | not started | needs author authority | 0 | 0 | none |

Operator starts with `PAPERB_ADMISSION_ONLY=1` (20) and runtime readings (21) are admission checks. They return before any directory, offer or fit exists and are not attempts. GPU, model calls and money: zero.

## Live state on deepthought2, 2026-12-16T04:40:28Z

Quota size 214,748,364,800 B, available 37,164,679,168 B, required 7,516,192,768 B. No fit process. One project tmux session runs, `pbc-20261216-06-m1-large-download`, which downloads M1 model weights to `/ceph/dwong/m1-models-20261216`, outside this quota. The v2 directory holds only `attempt-01.intent.json` and `attempt-01.terminal.json`. No directory exists for v3.
Storage reservations there: 1 GiB for unrelated reports, 1 GiB peak for this fit, 5 GiB margin. No other project job holds a reservation on this quota.
