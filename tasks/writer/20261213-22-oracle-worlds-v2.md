# writer/20261213-22 — Paper C oracle worlds v2 (review df47794e: accept with one required change)

Review `review-20261213-paperc-q2-claude` @ df47794efb "Oracle worlds review 13 Dec": DP and E2 world formula verified exactly; each world
isolates one channel; STOP wording and Q1/Q3 separation correct. Required: the "scientific criterion" is fixed by construction (predictor
given direction + active-channel flag + fixed magnitude 1/16 → mean gain exactly 1/136 in I, L, X; 0 at strength 1/4). Coordinator decision:
do BOTH — (a) relabel the current construction as an exact verification with frozen expected outputs requiring equality; (b) add a genuine
prediction test: magnitude and/or direction learned on training worlds and scored on held-out worlds WITHOUT the flags, including opposing
channels and noisy cues, with pass/fail criteria frozen before running and able to fail. Improvements: make the budget axis matter (w, n ≥ 2;
DP as the continuation); report gain, harms and misses vs the predicted/true magnitude ratio (2× overstatement at strength 1/4 erases the
gain); per-channel harm distribution; disclose the strict-tie asymmetry. Report; same reviewer re-checks; then Local implements (CPU).
