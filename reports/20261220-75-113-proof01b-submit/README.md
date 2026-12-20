# compute/20261219-75 add. 113 · idle-card probe and proof 1b SUBMITTED

Task: `compute/20261219-75` add. 113 (receipt `coord/coordinator:reports/20261220-proof-receipts/proof-1b.txt`, coordinator tip
de1b0b41b, re-fetched just before the intent and the submit; no revocation). Base `coord/compute` c259287ec.
Code `1efe727b82b3366eb6df3a1fd2e83624a8431195`, bundle `4f163556…` (read-only store on Ada), template `754cabd2…`.

## 1. Read-only idle-card probe (first after the receipts)

- One Ada contact at 11:50:38Z, 311 s after the previous contact (guard checked, then stamped).
- Producer: the pinned `r1/c3/b4f_busy_probe.sh` from the read-only bundle store; sha256 on Ada `3085c279…0aab` = the 1efe727b8 manifest entry. Run with `env -i PATH=/usr/bin:/bin LC_ALL=C`; rc 0.
- Parsed locally with the real `b4f_busy.parse` at 1efe727b8 (`parse_probe.py`). Result in frozen order:

| Card | mapping | processes | contexts | excess memory | leases | util | completely idle |
|---|---|---|---|---|---|---|---|
| 5 | verified | 0 | 0 | 0 | 0 | 0 | **yes** |
| 6 | verified | 0 | 0 | 0 | 0 | 0 | **yes** |
| 7 | verified | 1 | 1 | 21.7 GB | 0 | 100 | no |
| 4 | verified | 1 | 1 | 18.3 GB | 0 | 100 | no |

The lease registry is empty. Other users' executable paths are removed from `probe1_redacted.txt`; the full capture's sha256 is in its first line.
This probe only decides whether to submit. Isolation itself is decided by the binder's own pinned probe under the lane lock immediately before the lease.

## 2. Proof 1b submitted

| Field | Value |
|---|---|
| Remote job | tmux **`pbc-20261220-75-proof01b-754cabd2`**, pane pid **451954**, started 2026-12-20T11:55:56Z (epoch 1797767756) |
| Job dir | `b4f/pbc-20261220-75-proof01b-754cabd2/` (`run.log`, `rc`, `status`, `started`, `template_sha256.txt`) |
| Runner | published `proof01b.sh` (sha256 `63b75782…ce6f`), checked on Ada before start; wrapper writes `rc` and `status` |
| Journal | intent recorded before the contact; `submitted` recorded after, with `remote_id` `tmux:pbc-20261220-75-proof01b-754cabd2 451954` |
| Preconditions at submit | round.json phase work, verified_link = recovery_link = the round link; live health.json read directly (phase work, same link, no issues, age 7 s); guard 308 s since the previous contact, then stamped; no pending intent; no proof session or proof root before launch (launch guards `test ! -e`, `tmux has-session`) |
| Span | control_120: T 95 s, R 120 s; in_job (path 1) alone; card order 5 → 6 → 7 → 4 |
| Ledger | admission debit 120 s → charged 3,144 GPU-s; increment left 63,108 GPU-s (per receipt); the actual billed card-seconds come from the lease in the evidence |

The proof is short (R = 120 s). As the receipt requires, this turn ends after the submission with no in-turn wait.
Next Compute round: one read-only collection of the job dir and `b4f/proofs/proof-01b-t95-injob/`, then commit the full verdict
(including `hold_tree_alive_before_F`, `card_busy_before_F`, billing from the lease and the job rc). Proof 2b is submitted only after that.
A failure, an overrun past R or a retry is a STOP and is reported.

wait: proof 1b running (short; R = 120 s from t0)
