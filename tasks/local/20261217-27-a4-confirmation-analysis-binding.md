# local/20261217-27 · P0 · §4A confirmation analysis: bind it to the sealed audit (tier 2, after -26)

`r1/c3/a4_confirmation_analysis.py` was written on 16 Dec, before ruling v3. It has the gaps that Science found in the pilot summary. Fix them now, so that the confirmation stage does not lose a round. This is **not** part of the pilot: separate branch from main after -26; the pilot pins and files that the pilot runs do not change.

1. **Bound inputs** as in `a4_variance_summary.py`: audit records with their SHA256SUMS, audit plan and its digest, pinned constants and digest, pins. Start and final digests equal to the plan; sigma equal to the pinned constant; ten seeds, each with two finite metrics and delta recomputed; start measurements equal in all arms of a start (F and X, or F, X and L). Use the checks of the summary, do not write them twice; if a shared function must move, the summary's output on all existing tests stays byte-identical. If that is not possible without touching a file of the pilot, import from it.
2. **Refusals and stored errors** carry fixed codes and roster identities only; detail goes to a private file.
3. **The statistics do not change**: estimator, interval, margin, Holm family, sensitivities, missingness rule and decision language stay as accepted. Show it: the result on the existing synthetic checks is equal to the last digit before and after.
4. Planted cases: the same five as for the summary (final digest, sigma and Y rescaled, wrong delta, absent metric, different start measurement), in arm L as well; a pilot audit offered as confirmation is refused.

Also list in the report, without fixing: anything else in roster, batch, pair check and audit that works for two arms but not for three, with file and line.

Matched full suite, zero new failing IDs. No real audit record is opened; none exists.
