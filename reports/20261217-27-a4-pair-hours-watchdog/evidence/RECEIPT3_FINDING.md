# Receipt 3: what the scripted F and X campaigns show (Coordinator, 17 Dec 2026)

Scripted campaigns only (`/tmp/pbc-20261216-23h/root`, start s13000001, F attempt 1 and X attempt 2, fake services). No pilot data exists.

- **Start configuration.** The digest 74234e98… in receipt 3 is SHA-256 of `null`. It is the *proposal* digest of the first ledger row, where no proposal exists yet (epoch E0). Receipt 3 gave it the wrong name. The digest of the start files is d8b8c17b… and equal in both campaigns.
- **First difference.** The first policy divergence is the keep decision of trial 8: F keeps, X discards. Up to there all history and proposal digests are equal (24 ledger rows, trials 1 to 8). From trial 9, row 24, the history differs, as it must. The first different proposal is in row 31, trial 11.
- **Why the receipt looked wrong.** It compared only the execute action, which was `continue` in all 60 rows, and not the keep decision.
- Before the divergence, the records of the two campaigns differ only in fields of the arm itself (prior source, mean, scale, threshold, text of the reason) and in time stamps. None of them enters the history digest.

So there is no sign of contamination in the scripted run. An automatic check for the real pairs is missing; local -24 adds it.
