# local/20261216-06 — P0 · Fix the selector ranking before any real score (tier 2) · before -05, after -02

local/20261216-01 and -03 part C: technically ACCEPTED (20/20 focused tests reproduced by the Coordinator on the combined tree). -03 A (b9672e35d) is RETURNED with three corrections against runbook §4F:

1. **Common support.** §4F: "Use the common supported subset for the two rankings and give the wider RPS separately." `_scope_scores` gives every candidate and each selector its own scored rows, so means are compared over
   different edits and a candidate can win by losing its hard rows. Define ONE row set for the ranking (same rows for all candidates and both selectors), compute both scores and both bootstrap intervals on it, and report the wider RPS
   and per-candidate coverage as separate fields.
2. **Skip and discard.** With an audited increment for the edit, all three one-step outcomes are known: skip = 0 retained, 0 charged; run+discard = 0 retained, 1 charged; run+keep = audited increment, 1 charged. A row enters the common set when its
   increment is audited (or it is a forced no-op, which has known zero). The default `skip_known = noop` currently drops every ordinary skip and so rewards candidates that run. Without an audited increment the edit's gain is unknown and the row stays
   out for all candidates: never impute. Forced duplicates have identical actions under every candidate: keep them in the agreement denominator only when known, otherwise report them as coverage.
3. **Seeds.** §4F: aggregate seed replicates within a setting. The candidates are the settings (learning rate, step), not setting × seed. Average the score over the same seeds within a setting before ranking; a missing seed makes the setting incomplete and is reported.

Planted tests to add: (a) a candidate that skips a harmful edit must beat one that runs it; (b) coverage that differs between candidates must not change the order on the common set; (c) seed averaging, with a lucky single seed that must not win.
Also output skill over the training prior and over a history-only forecast when those vectors are supplied. Push as a follow-up commit on the same remote task branch; affected tests only.
The refit list in B is accepted as a planning estimate (27 fits, about 6–13 step GPU-h for Kev-4B). No refit is authorized by this card.
The §4A controllers (-04): start the synthetic-fixture part now; only the real-data part waits for the counts (compute/20261216-05).
