# compute/20261216-14 — after the start of card -13 · Lightning rescoring, GLiDE rows, fold refits (tier 1)

**-12 ACCEPTED so far:** fold bundle attempt 4 (72 roots, 5,055 edits, 2,141 label rows, equal to the L1 audit) and the GLiDE diagnosis: NaN from layer 3 or 24 on the split patched path, sound answers on CPU. The GLiDE rows of 16 Dec morning stay invalid.

1. **Kev fold fits (-06 D).** When the first fit ends: check calibration, held-out rows and time, report the cost, then run the other 26 without waiting, as long as the projected total stays within 20 GPU-h including the first. If the projection is higher, stop after the first and report. All 27 fits count; a failed fit is reported, not replaced.
2. **GLiDE on CPU:** deliver the 181 rows with coverage, the known-answer results and the check that vectors differ between rows.
3. **Lightning again.** Adapter from `local-20261216-13-lightning-readout` at a534a04e62a46f17d6f487366e7775d8f454c45b (technically accepted; on main with the next batch). Chat template with thinking off, as in Local's handoff. First `bind` and `known_answer_check` on the real model. If either refuses, report the observed vectors as a coverage result and stop; do not tune prefix, letters or prompts. If it passes, score the 181 rows with and without the edit, new directory, after GLiDE has released its CPUs.
4. The §4A pair (L40S 0 and 1) goes first as soon as the pilot is approved.
