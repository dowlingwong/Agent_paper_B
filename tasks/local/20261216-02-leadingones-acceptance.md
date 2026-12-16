# local/20261216-02 — P0 · LeadingOnes B CPU candidate: technical acceptance (tier 2; no fit, no score)

Source: docs/r1/proposals/DACBENCH_B_CPU_PREFLIGHT_20261216.md. Candidate 1f905999d76082e8bb3665b0b5aabed4e1c0f066, base b517f2e6. You own final code; you did not write this candidate, so check it independently.
1. Verify the four file SHA-256 values. Run the exact focused command from the preflight (expect 27 passed, 5 excluded by `-k`), `qualify` and `ledger` in an env with the listed versions.
2. Independent check, written without copying the candidate's helpers: lengths 6 and 8, every bit string and every nonempty mask through the SAME production step; bounded Fisher–Yates draws for every radius;
   ties, absorption, replay, seed allocation count 8,021,776 and digest 530546d9…. Confirm the informed and context predictions come from one fit and that price never enters a forecast.
3. Try to break it: can the CLI start a formal fit? Does `write_predictions` refuse drift, a second attempt and a partial directory? Any path that computes a validation gain before the prediction digest is published?
4. One matched full suite at the final candidate against base (final code only, R1-BC-THREE-TIERS). Compare failing ids; zero new.
Done when: ACCEPT or a precise defect list with the fix on a new commit (then rebind the hashes), plus the launch inputs list: exact command, manifest fields still empty, what Compute's packet must supply.
Forbidden: formal fit, validation map, price tags, scoring. Do not touch Paper C's case.

**Rules for this card.** R1-BC-THREE-TIERS: tier 1/2 work needs no Science review, no signature and no formal review loop; run the affected tests and
report. Anything meant to support a paper claim is tier 3 and waits for its Science stage. No new worktree (321/32, additions frozen) and no local branch:
use the slot named in STATE.md "Slots" after you confirm your own release and run `tools/worktree_budget.py --check-reuse`. Push detached HEAD to the remote
task branch. Deliver partial results as soon as they exist. If this card blocks, report the blocker once and take the next card in the same round.
